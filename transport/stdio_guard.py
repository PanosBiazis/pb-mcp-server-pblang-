#!/usr/bin/env python3
"""Temporary Linux pipe/process boundary; tool logic remains in PBLang.

No network listener, arbitrary command, environment forwarding, or tool dispatch.
One effect-denied PBLang worker is reused; cancellation destroys it, without replay.
"""

import hashlib
import json
import math
import os
import queue
import select
import signal
import stat
import subprocess
import sys
import threading
import time
from pathlib import Path

FRAME_BYTES = 2 * 1024 * 1024
OUTPUT_BYTES = 16 * 1024 * 1024
FRAME_SECONDS = 15.0
REQUEST_SECONDS = 30.0
WRITE_SECONDS = 5.0
FILES = {
    "pblang",
    "pblang.toml",
    "pblang.lock",
    "src/knowledge_compute_tools.sapp",
    "src/source_graph.sapp",
    "stdlib/compiler/tokenizer.sapp",
    "stdlib/compiler/parser.sapp",
    "src/neural_preprocess.sapp",
    "src/offline_protocol.sapp",
    "tools/offline_stdio.sapp",
    "transport/stdio_guard.py",
}
DENIALS = [
    "--deny-exec",
    "--deny-ffi",
    "--deny-net",
    "--deny-fs",
    "--deny-http",
    "--deny-sqlite",
    "--deny-spawn",
    "--deny-gfx",
    "--deny-env",
    "--allow-import",
]


class FrameError(Exception):
    pass


class Frames:
    def __init__(self):
        self.pending = bytearray()
        self.started = None

    def feed(self, chunk, now):
        """Chunks are at most 64 KiB; pending never grows past FRAME_BYTES."""
        if len(chunk) > 65536:
            raise FrameError()
        lines = []
        offset = 0
        while offset < len(chunk):
            end = chunk.find(b"\n", offset)
            stop = len(chunk) if end < 0 else end
            count = stop - offset
            if len(self.pending) + count > FRAME_BYTES:
                raise FrameError()
            if self.started is None:
                self.started = now
            self.pending.extend(chunk[offset:stop])
            if end < 0:
                break
            lines.append(bytes(self.pending))
            self.pending.clear()
            self.started = None
            offset = end + 1
        return lines

    def eof(self):
        last = [bytes(self.pending)] if self.pending else []
        self.pending.clear()
        self.started = None
        return last


def valid_id(value):
    if type(value) is str:
        return len(value) <= 128
    if type(value) is int:
        return -(2**53 - 1) <= value <= 2**53 - 1
    return (
        type(value) is float
        and math.isfinite(value)
        and -(2**53 - 1) <= value <= 2**53 - 1
        and int(value) == value
    )


def strict_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate property")
        out[key] = value
    return out


def decode(line):
    # The byte bound precedes UTF-8 decoding and JSON allocation.
    def invalid_constant(_):
        raise ValueError("nonfinite constant")

    def finite_float(text):
        value = float(text)
        if not math.isfinite(value):
            raise ValueError("nonfinite number")
        return value

    return json.loads(
        line.decode("utf-8"),
        object_pairs_hook=strict_object,
        parse_constant=invalid_constant,
        parse_float=finite_float,
    )


def error(identifier, code, message):
    return (
        json.dumps(
            {
                "jsonrpc": "2.0",
                "id": identifier,
                "error": {"code": code, "message": message},
            },
            ensure_ascii=True,
            separators=(",", ":"),
        ).encode()
        + b"\n"
    )


def write_frame(fd, body):
    if len(body) > OUTPUT_BYTES:
        raise FrameError()
    deadline = time.monotonic() + WRITE_SECONDS
    view = memoryview(body)
    while view:
        remaining = deadline - time.monotonic()
        if remaining <= 0 or not select.select([], [fd], [], remaining)[1]:
            raise OSError("output deadline")
        try:
            size = os.write(fd, view[:65536])
        except BlockingIOError:
            continue
        if size <= 0:
            raise OSError("output closed")
        view = view[size:]


def pinned_command(root):
    """Verify the owner-only installed release before starting its runtime."""
    if sys.platform != "linux":
        raise ValueError("Linux containment required")
    info = root.lstat()
    if (
        not stat.S_ISDIR(info.st_mode)
        or info.st_uid != os.getuid()
        or info.st_mode & 0o077
    ):
        raise ValueError("invalid release directory")
    manifest_path = root / "SHA256.json"
    manifest_info = manifest_path.lstat()
    if (
        not stat.S_ISREG(manifest_info.st_mode)
        or manifest_info.st_uid != os.getuid()
        or manifest_info.st_mode & 0o077
        or manifest_info.st_size > 16384
    ):
        raise ValueError("invalid release manifest")
    hashes = decode(manifest_path.read_bytes())
    if type(hashes) is not dict or set(hashes) != FILES:
        raise ValueError("invalid release inventory")
    for relative, expected in hashes.items():
        path = root / relative
        if any(
            part.is_symlink() for part in [path, *path.parents] if part != root.parent
        ):
            raise ValueError("release symlink")
        info = path.stat()
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_uid != os.getuid()
            or info.st_mode & 0o077
        ):
            raise ValueError("invalid release member")
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1048576), b""):
                digest.update(chunk)
        if type(expected) is not str or digest.hexdigest() != expected:
            raise ValueError("release digest mismatch")
    return [
        "/usr/bin/prlimit",
        "--as=536870912",
        "--nofile=64",
        "--core=0",
        "--",
        str(root / "pblang"),
        "run",
        str(root / "tools/offline_stdio.sapp"),
        *DENIALS,
    ]


class Job:
    def __init__(
        self, command, root, line, identifier, method, events, wake, process=None
    ):
        self.identifier = identifier
        self.method = method
        self.deadline = time.monotonic() + REQUEST_SECONDS
        self.ok = False
        self.process = process or subprocess.Popen(
            command,
            cwd=root,
            env={},
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        self.thread = threading.Thread(
            target=self.run, args=(line, events, wake), daemon=True
        )
        self.thread.start()

    def stop(self):
        if self.process.poll() is None:
            try:
                self.process.kill()
            except ProcessLookupError:
                pass
        self.process.wait(timeout=2)

    def dispose(self):
        self.stop()
        self.thread.join(timeout=2)
        for stream in (self.process.stdin, self.process.stdout):
            try:
                stream.close()
            except OSError:
                pass

    def exchange(self, line):
        self.process.stdin.write(line + b"\n")
        self.process.stdin.flush()
        return self.process.stdout.readline(OUTPUT_BYTES + 1)

    def run(self, line, events, wake):
        body = b""
        try:
            body = self.exchange(line)
            if len(body) > OUTPUT_BYTES or not body.endswith(b"\n"):
                raise FrameError()
            # Exactly one response to this request. No stderr or partial output.
            response = decode(bytes(body))
            if (
                type(response) is not dict
                or not valid_id(response.get("id"))
                or response.get("id") != self.identifier
            ):
                raise FrameError()
            self.ok = True
        except (
            OSError,
            ValueError,
            RecursionError,
            FrameError,
            subprocess.TimeoutExpired,
        ):
            self.stop()
            body = error(
                self.identifier, -32603, "Worker failed or response exceeded limits"
            )
        if not self.ok:
            for stream in (self.process.stdin, self.process.stdout):
                try:
                    stream.close()
                except OSError:
                    pass
        events.put((self, bytes(body)))
        try:
            os.write(wake, b"x")
        except OSError:
            pass


def serve(command, root, incoming=0, outgoing=1, *, job_factory=Job, cancel_on_eof=False, handle_signals=False):
    os.set_blocking(incoming, False)
    os.set_blocking(outgoing, False)
    wake_read, wake_write = os.pipe()
    os.set_blocking(wake_read, False)
    os.set_blocking(wake_write, False)
    events = queue.SimpleQueue()
    frames = Frames()
    active = None
    idle = None
    eof = False
    tokens = 16.0
    updated = time.monotonic()

    shutting_down = False
    previous_signals = {}

    def request_shutdown(signum, frame):
        nonlocal shutting_down
        shutting_down = True
        try: os.write(wake_write, b"x")
        except OSError: pass

    def emit(body):
        write_frame(outgoing, body)

    def completed():
        nonlocal active, idle
        while not events.empty():
            job, body = events.get()
            if job is active:
                emit(body)
                idle = job if job.ok and job.process.poll() is None else None
                if idle is None:
                    job.dispose()
                active = None

    def accept(line):
        nonlocal active, idle, tokens, updated
        completed()
        try:
            message = decode(line)
        except (ValueError, RecursionError, UnicodeError):
            emit(error(None, -32700, "Invalid JSON"))
            return
        if type(message) is not dict or message.get("jsonrpc") != "2.0":
            emit(error(None, -32600, "Invalid request"))
            return
        if "id" not in message:
            # Cancellation controls only this connection's active job.
            params = message.get("params")
            if (
                message.get("method") == "notifications/cancelled"
                and set(message) <= {"jsonrpc", "method", "params"}
                and type(params) is dict
                and set(params) <= {"requestId", "reason"}
                and ("reason" not in params or type(params["reason"]) is str)
                and valid_id(params.get("requestId"))
                and active is not None
                and active.method != "initialize"
                and params["requestId"] == active.identifier
            ):
                active.dispose()
                active = None
                completed()
            return
        identifier = message["id"]
        if not valid_id(identifier):
            emit(error(None, -32600, "Invalid request identifier"))
            return
        if active is not None:
            if identifier == active.identifier:
                # An ambiguous duplicate ID cannot get two matching responses.
                raise FrameError()
            emit(error(identifier, -32000, "One request is already running"))
            return
        now = time.monotonic()
        tokens = min(16.0, tokens + (now - updated) * 8.0)
        updated = now
        if tokens < 1:
            emit(error(identifier, -32000, "Request rate exceeded"))
            return
        tokens -= 1
        process = (
            idle.process if idle is not None and idle.process.poll() is None else None
        )
        if idle is not None and process is None:
            idle.dispose()
        idle = None
        active = job_factory(
            command,
            root,
            line,
            identifier,
            message.get("method"),
            events,
            wake_write,
            process,
        )

    try:
        if handle_signals:
            for number in (signal.SIGTERM, signal.SIGINT):
                previous_signals[number] = signal.signal(number, request_shutdown)
        while True:
            if shutting_down:
                return 0
            now = time.monotonic()
            if frames.started is not None and now - frames.started >= FRAME_SECONDS:
                raise FrameError()
            if active is not None and now >= active.deadline:
                active.dispose()
                emit(error(active.identifier, -32000, "Request deadline exceeded"))
                active = None
            completed()
            if eof and active is None:
                return 0
            deadlines = (
                [frames.started + FRAME_SECONDS] if frames.started is not None else []
            )
            if active is not None:
                deadlines.append(active.deadline)
            timeout = max(0, min(deadlines) - time.monotonic()) if deadlines else None
            readable = select.select(
                [wake_read] + ([] if eof else [incoming]), [], [], timeout
            )[0]
            if wake_read in readable:
                os.read(wake_read, 65536)
            if incoming in readable:
                chunk = os.read(incoming, 65536)
                if chunk:
                    for line in frames.feed(chunk, time.monotonic()):
                        accept(line)
                else:
                    if cancel_on_eof:
                        return 0
                    eof = True
                    for line in frames.eof():
                        accept(line)
    except FrameError:
        try:
            emit(error(None, -32600, "Transport bounds exceeded; connection closed"))
        except (FrameError, OSError):
            pass
        return 1
    except (OSError, ValueError, subprocess.SubprocessError):
        return 1
    finally:
        if active is not None:
            active.dispose()
        if idle is not None:
            idle.dispose()
        os.close(wake_read)
        os.close(wake_write)
        for number, previous in previous_signals.items():
            signal.signal(number, previous)


def main():
    try:
        root = Path(__file__).absolute().parent.parent
        command = pinned_command(root)
        return serve(command, root)
    except (OSError, ValueError, RecursionError, FrameError):
        # No paths, credentials, source text or low-level exception reflection.
        print("PB-MCP transport could not start", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Linux pipe/process boundary for one stateful PBLang desktop session.

The trusted local host provides the fixed worker and a distinct operator socket.
No network listener, CLI command selector, restart, replay or tool implementation.
MCP never selects the private envelope's channel. Policy and views are PBLang.
"""
import contextlib
import json
import math
import os
import select
import signal
import socket
import stat
import subprocess
import sys
import tempfile
import time


class GuardError(Exception):
    pass


def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise GuardError("duplicate JSON property")
            result[key] = value
        return result

    def number(value):
        parsed = float(value)
        if not math.isfinite(parsed):
            raise GuardError("nonfinite JSON number")
        return parsed

    def invalid(_):
        raise GuardError("nonfinite JSON constant")

    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                      parse_float=number, parse_constant=invalid)


def encode(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"),
                      allow_nan=False).encode() + b"\n"


def id_key(value):
    if type(value) is str and len(value) <= 128:
        return ("s", value)
    if type(value) in (int, float) and abs(value) <= 2**53 - 1 and math.isfinite(value) and int(value) == value:
        return ("n", int(value))
    return None


class Lines:
    def __init__(self, maximum):
        self.maximum = maximum
        self.pending = bytearray()
        self.started = None

    def feed(self, raw, now):
        result = []
        for part in raw.split(b"\n"):
            # Newline alone is the framing delimiter; CR remains JSON whitespace.
            if len(self.pending) + len(part) > self.maximum:
                raise GuardError("frame size exceeded")
            self.pending.extend(part)
            if self.started is None and self.pending:
                self.started = now
            result.append(bytes(self.pending))
            self.pending.clear()
        self.pending.extend(result.pop())
        if not self.pending:
            self.started = None
        elif result:
            self.started = now
        return result


def serve(command, root, environment, operator_fd, incoming=0, outgoing=1,
          request_seconds=30.0, heartbeat_seconds=5.0):
    """Embedding API. All launch arguments and descriptors are trusted-local.

    One request in flight, no deferred approval queue. UI heartbeats and Stop
    bypass a blocked worker. Missing UI, EOF, backpressure, malformed framing,
    active cancellation or timeout terminates the entire worker process group.
    """
    if sys.platform != "linux" or request_seconds <= 0 or heartbeat_seconds <= 0:
        raise ValueError("Linux bounded desktop transport required")
    identities = {(os.fstat(fd).st_dev, os.fstat(fd).st_ino) for fd in (operator_fd, incoming, outgoing)}
    if len(identities) != 3 or not stat.S_ISSOCK(os.fstat(operator_fd).st_mode):
        raise ValueError("a separate inherited operator socket is required")
    if not all(stat.S_ISFIFO(os.fstat(fd).st_mode) for fd in (incoming, outgoing)):
        raise ValueError("MCP requires dedicated input/output pipes")
    # A socket is inherited from the local host, never accepted from the network.
    with socket.socket(fileno=os.dup(operator_fd)) as check:
        if check.family != socket.AF_UNIX or check.type != socket.SOCK_STREAM:
            raise ValueError("operator channel must be a local stream socket")
    allowed = {"PATH", "HOME", "LANG", "TMPDIR", "DISPLAY", "XAUTHORITY",
               "WAYLAND_DISPLAY", "XDG_RUNTIME_DIR", "PB_MASTER_CONTROL_HOME",
               "PB_MASTER_CONTROL", "PB_MASTER_CONTROL_AUDIT", "PB_INPUT_CONTROL", "PB_INPUT_BACKEND"}
    if set(environment) - allowed:
        raise ValueError("unexpected worker environment")
    reason = "transport_failure"
    with tempfile.TemporaryDirectory(prefix="pb-desktop-session-") as private_tmp:
        process = subprocess.Popen(
            ["/usr/bin/prlimit", "--as=805306368", "--fsize=8388608", "--nofile=64",
             "--core=0", "--", *command], cwd=root, env=dict(environment, TMPDIR=private_tmp),
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            start_new_session=True, close_fds=True)
        try:
            reason = _session(process, operator_fd, incoming, outgoing, request_seconds, heartbeat_seconds)
        finally:
            # Keep the leader unreaped until its group is killed: this prevents
            # the process-group identifier from being reused for an unrelated job.
            with contextlib.suppress(ProcessLookupError):
                os.killpg(process.pid, signal.SIGKILL)
            process.wait(timeout=3)
            process.stdin.close(); process.stdout.close()
            with contextlib.suppress(OSError):
                os.write(operator_fd, encode({"event": "stopped", "reason": reason,
                         "effect_may_have_occurred": True, "restart_required": True}))
    return reason


def _session(process, operator_fd, incoming, outgoing, request_seconds, heartbeat_seconds):
    worker_in, worker_out = process.stdin.fileno(), process.stdout.fileno()
    readers = {incoming: Lines(32768), operator_fd: Lines(4096), worker_out: Lines(262144)}
    queues = {outgoing: bytearray(), operator_fd: bytearray(), worker_in: bytearray()}
    queued_at = {}
    for fd in {*readers, *queues}:
        os.set_blocking(fd, False)
    sequence = 0
    active = (0, "ready", None)
    active_action = ""
    deadline = time.monotonic() + request_seconds
    heartbeat = time.monotonic()
    reason = "session_closed"
    seen = set()
    after_notification = None

    def queue(fd, message):
        body = encode(message)
        maximum = 262144 if fd == outgoing else 65536
        if len(queues[fd]) + len(body) > maximum:
            raise GuardError("output backpressure")
        if not queues[fd]:
            queued_at[fd] = time.monotonic()
        queues[fd].extend(body)

    def busy(identifier):
        queue(outgoing, {"jsonrpc": "2.0", "id": identifier,
                         "error": {"code": -32000, "message": "Desktop worker busy; request was not executed"}})

    def dispatch(channel, message, identifier=None):
        nonlocal sequence, active, deadline, active_action
        sequence += 1
        active = (sequence, channel, identifier)
        active_action = message.get("action", "") if channel == "local" else ""
        deadline = time.monotonic() + request_seconds
        queue(worker_in, {"sequence": sequence, "channel": channel, "message": message})

    try:
        while True:
            now = time.monotonic()
            if now - heartbeat >= heartbeat_seconds:
                reason = "operator_disconnected"; break
            if active is not None and now >= deadline:
                reason = "request_timeout"; break
            if any(now - start >= 2 for start in queued_at.values()):
                reason = "output_timeout"; break
            if any(parser.started is not None and now - parser.started >= 5 for parser in readers.values()):
                reason = "frame_timeout"; break
            wait = min(.25, heartbeat_seconds - (now - heartbeat))
            if active is not None: wait = min(wait, deadline - now)
            ready, writable, _ = select.select(list(readers), [fd for fd, q in queues.items() if q], [], max(0, wait))
            # Read operator/remote cancellation before publishing worker output.
            for fd in (operator_fd, incoming, worker_out):
                if fd not in ready:
                    continue
                raw = os.read(fd, 4096)
                if not raw:
                    raise GuardError("channel closed")
                for line in readers[fd].feed(raw, now):
                    message = decode(line)
                    if type(message) is not dict:
                        raise GuardError("invalid message")
                    if fd == operator_fd:
                        if message == {"action": "heartbeat"}:
                            heartbeat = now
                        elif message in ({"action": "stop"}, {"action": "closed"}):
                            reason = "local_stop"; return reason
                        elif message == {"action": "deny"} or (set(message) == {"action", "enabled", "foreground"} and message["action"] == "share" and message["enabled"] is False and type(message["foreground"]) is bool):
                            # Revocation never waits for a blocked effect.
                            if active is not None:
                                reason = "local_revocation"; return reason
                            dispatch("local", message)
                        elif active is not None:
                            queue(operator_fd, {"event": "busy", "retry_requires_new_review": True})
                        else:
                            dispatch("local", message)
                    elif fd == incoming:
                        # Never interpret a client-supplied private channel.
                        valid = set(message) <= {"jsonrpc", "id", "method", "params"} and message.get("jsonrpc") == "2.0"
                        params = message.get("params", {})
                        method = message.get("method")
                        identifier = message.get("id")
                        key = id_key(identifier)
                        if not valid or type(method) is not str or type(params) is not dict or ("id" in message and key is None):
                            raise GuardError("invalid MCP frame")
                        if method == "notifications/cancelled" and "id" not in message:
                            if active is not None and active[1] == "mcp" and id_key(params.get("requestId")) == id_key(active[2]):
                                reason = "request_cancelled"; return reason
                            if after_notification is not None and id_key(params.get("requestId")) == id_key(after_notification.get("id")):
                                after_notification = None
                            continue
                        if method == "tools/call" and set(params) <= {"name", "arguments", "_meta"} and params.get("name") == "pbremote_desktop_stop" and params.get("arguments", {}) == {} and key is not None:
                            reason = "remote_stop"; return reason
                        if key is not None:
                            if key in seen:
                                queue(outgoing, {"jsonrpc": "2.0", "id": identifier,
                                    "error": {"code": -32600, "message": "Request identifier was already used; no replay"}})
                                continue
                            if len(seen) >= 4096:
                                raise GuardError("request capacity")
                            seen.add(key)
                        if active is not None:
                            # Startup and periodic local review must not race a
                            # client's initialize/call. Defer one request behind
                            # these non-effect operations or a notification ack.
                            # Never queue input behind an uncertain effect.
                            defer = active[1] == "ready" or (active[1] == "local" and active_action == "review") or (active[1] == "mcp" and active[2] is None)
                            if key is not None and defer and after_notification is None:
                                after_notification = message
                            elif key is not None: busy(identifier)
                            else: raise GuardError("notification arrived during an active request")
                        else:
                            dispatch("mcp", message, identifier)
                    else:
                        if active is None or set(message) != {"sequence", "channel", "response", "view"} or (message["sequence"], message["channel"]) != active[:2] or type(message["view"]) is not dict:
                            raise GuardError("unexpected worker response")
                        response = message["response"]
                        if active[1] == "mcp" and active[2] is not None:
                            if type(response) is not dict or id_key(response.get("id")) != id_key(active[2]):
                                raise GuardError("worker response identity")
                            queue(outgoing, response)
                        elif active[1] == "mcp" and response is not None:
                            raise GuardError("notification produced response")
                        queue(operator_fd, {"event": "view", "view": message["view"],
                                            "local_result": response if active[1] == "local" else None})
                        active = None
                        if after_notification is not None:
                            next_message = after_notification; after_notification = None
                            dispatch("mcp", next_message, next_message.get("id"))
            for fd in writable:
                if queues[fd]:
                    count = os.write(fd, queues[fd][:4096])
                    if count <= 0: raise GuardError("output closed")
                    del queues[fd][:count]
                    if not queues[fd]: queued_at.pop(fd, None)
    except (OSError, ValueError, RecursionError, OverflowError, GuardError):
        reason = "transport_failure"
    return reason

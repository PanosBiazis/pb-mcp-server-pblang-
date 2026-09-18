"""Fixed local documentation profile. Own both computation and HTTPS lifetimes.

PBLang validates and processes data with runtime effects denied. This adapter
accepts one private fixed-source request, never a caller-selected executable.
"""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import threading


def load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).absolute().with_name(name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


G = load("stdio_guard")
HTTPS = load("documentation_https")
FILES = {"pblang", "pblang.toml", "pblang.lock", "stdlib/sha256_pb.sapp",
         "src/documentation_core.sapp", "src/documentation_protocol.sapp", "tools/documentation_stdio.sapp",
         "transport/stdio_guard.py", "transport/documentation_guard.py",
         "transport/documentation_https.py", "transport/documentation_child.py"}
HELPER_BYTES = 800000


class DocumentationJob(G.Job):
    def __init__(self, command, root, line, identifier, method, events, wake, process=None):
        self.lock = threading.Lock()
        self.cancelled = False
        self.helper = None
        self.root = Path(root)
        super().__init__(command, root, line, identifier, method, events, wake, process)

    def stop(self):
        # Pair the cancellation flag with helper creation: no late helper can
        # escape a cancellation that arrived between validation and Popen.
        with self.lock:
            self.cancelled = True
            helper = self.helper
            if helper is not None and helper.poll() is None:
                try:
                    helper.kill()
                except ProcessLookupError:
                    pass
        if helper is not None:
            helper.wait(timeout=2)
        super().stop()

    def fetch(self, source_id):
        with self.lock:
            if self.cancelled:
                raise G.FrameError()
            helper = subprocess.Popen(["/usr/bin/python3", "-I", "-B",
                str(self.root / "transport/documentation_https.py"), source_id, str(os.getpid())],
                cwd=self.root, env={}, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL, start_new_session=True)
            self.helper = helper
        try:
            # One entire JSON line, followed by EOF; a second record is refused.
            body = helper.stdout.read(HELPER_BYTES + 1)
            if len(body) > HELPER_BYTES:
                raise G.FrameError()
            status = helper.wait(timeout=2)
            if status != 0 or not body.endswith(b"\n"):
                return b'{"ok":false}\n'
            response = G.decode(body)
            if type(response) is not dict:
                raise G.FrameError()
            return body
        finally:
            if helper.poll() is None:
                helper.kill()
            helper.wait(timeout=2)
            helper.stdout.close()
            with self.lock:
                self.helper = None

    def exchange(self, line):
        body = super().exchange(line)
        if len(body) > G.OUTPUT_BYTES or not body.endswith(b"\n"):
            raise G.FrameError()
        response = G.decode(body)
        if type(response) is dict and "kind" in response:
            original = G.decode(line)
            params = original.get("params")
            args = params.get("arguments") if type(params) is dict else None
            source_id = response.get("source_id")
            if (set(response) != {"kind", "id", "source_id"}
                or response["kind"] != "pb_mcp.documentation_request.v1"
                or not G.valid_id(response.get("id")) or response["id"] != self.identifier
                or original.get("method") != "tools/call" or type(params) is not dict
                or params.get("name") != "documentation_fetch" or type(args) is not dict
                or type(source_id) is not str or source_id not in HTTPS.SOURCES
                or args.get("source_id") != source_id):
                raise G.FrameError()
            reply = self.fetch(source_id)
            self.process.stdin.write(reply)
            self.process.stdin.flush()
            body = self.process.stdout.readline(G.OUTPUT_BYTES + 1)
            if len(body) > G.OUTPUT_BYTES or not body.endswith(b"\n"):
                raise G.FrameError()
            response = G.decode(body)
        if type(response) is not dict or "kind" in response or response.get("jsonrpc") != "2.0":
            raise G.FrameError()
        return body


def pinned_command(root, expected):
    if type(expected) is not str or len(expected) != 64 or any(c not in "0123456789abcdef" for c in expected):
        raise ValueError("manifest pin required")
    # Reuse the closed inventory/permissions/digest verifier, not its command.
    old_files = G.FILES
    try:
        G.FILES = FILES
        G.pinned_command(root)
    finally:
        G.FILES = old_files
    if hashlib.sha256((root / "SHA256.json").read_bytes()).hexdigest() != expected:
        raise ValueError("manifest pin mismatch")
    return ["/usr/bin/python3", "-I", "-B", str(root / "transport/documentation_child.py"), str(os.getpid())]


def main():
    try:
        if len(sys.argv) != 3 or sys.argv[1] != "--enable-fixed-documentation":
            raise ValueError("explicit local documentation grant required")
        root = Path(__file__).absolute().parent.parent
        command = pinned_command(root, sys.argv[2])
        return G.serve(command, root, job_factory=DocumentationJob, cancel_on_eof=True, handle_signals=True)
    except (OSError, ValueError, RecursionError, G.FrameError):
        print("PB-MCP documentation transport could not start", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

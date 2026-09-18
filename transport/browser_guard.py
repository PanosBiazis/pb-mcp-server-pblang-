"""Local isolated-browser MCP transport. No arbitrary target or CDP entry point."""
import functools
import hashlib
import importlib.util
import json
import os
import resource
from pathlib import Path
import sys
import threading


def load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).absolute().with_name(name + ".py"))
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


G = load("stdio_guard")
S = load("browser_scope")
E = load("browser_engine")
G.REQUEST_SECONDS = 20
G.OUTPUT_BYTES = 4194304
FILES = {"pblang", "pblang.toml", "pblang.lock", "src/browser_inspection.sapp", "src/browser_protocol.sapp",
    "tools/browser_stdio.sapp", "transport/stdio_guard.py", "transport/browser_guard.py", "transport/browser_scope.py",
    "transport/browser_engine.py", "transport/browser_frontend.py", "transport/browser_bootstrap.py",
    "transport/browser_worker.py", "transport/documentation_child.py"}


class BrowserJob(G.Job):
    def __init__(self, command, root, line, identifier, method, events, wake, process=None, *, engine, version):
        self.root = Path(root); self.engine = engine; self.version = version
        self.lock = threading.Lock(); self.cancelled = False; self.scope = None
        super().__init__(command, root, line, identifier, method, events, wake, process)

    def stop(self):
        with self.lock:
            self.cancelled = True
            scope = self.scope
        try:
            if scope is not None:
                scope.stop()
        finally:
            super().stop()

    def exchange(self, line):
        original = G.decode(line)
        body = super().exchange(line)
        try:
            while True:
                if len(body) > G.OUTPUT_BYTES or not body.endswith(b"\n"):
                    raise G.FrameError()
                frame = G.decode(body)
                if type(frame) is not dict:
                    raise G.FrameError()
                if "kind" not in frame:
                    if frame.get("jsonrpc") != "2.0":
                        raise G.FrameError()
                    if self.scope is not None and not self.scope.closed:
                        raise G.FrameError()
                    return body
                params = original.get("params")
                if (set(frame) != {"kind", "request_id", "seq", "command"}
                    or frame["kind"] != "pb_mcp.browser_cdp.v1"
                    or not G.valid_id(frame["request_id"]) or frame["request_id"] != self.identifier
                    or original.get("method") != "tools/call" or type(params) is not dict
                    or params.get("name") != "browser_inspect_html"):
                    raise G.FrameError()
                with self.lock:
                    if self.cancelled:
                        raise G.FrameError()
                    if self.scope is None:
                        self.scope = S.BrowserScope(self.root, self.engine, self.version, params.get("arguments"), self.deadline)
                result = self.scope.exchange(frame["command"], frame["seq"])
                reply = json.dumps({"seq": frame["seq"], "ok": True, "result": result}, separators=(",", ":")).encode() + b"\n"
                if len(reply) > G.OUTPUT_BYTES:
                    raise G.FrameError()
                self.process.stdin.write(reply); self.process.stdin.flush()
                body = self.process.stdout.readline(G.OUTPUT_BYTES + 1)
        finally:
            if self.scope is not None:
                self.scope.dispose()


def pinned_command(root, pin):
    if type(pin) is not str or len(pin) != 64 or any(c not in "0123456789abcdef" for c in pin):
        raise ValueError("browser package pin required")
    previous = G.FILES
    try:
        G.FILES = FILES; G.pinned_command(root)
    finally:
        G.FILES = previous
    if hashlib.sha256((root / "SHA256.json").read_bytes()).hexdigest() != pin:
        raise ValueError("browser package pin mismatch")
    return ["/usr/bin/python3", "-I", "-B", str(root / "transport/browser_worker.py"), str(os.getpid())]


def main():
    try:
        # Bound this parser without imposing a hard virtual-address limit on
        # Chromium. The contained engine uses an independently verified cgroup.
        soft, hard = resource.getrlimit(resource.RLIMIT_AS)
        if hard != resource.RLIM_INFINITY:
            raise ValueError("browser guard requires an unlimited hard address-space limit")
        resource.setrlimit(resource.RLIMIT_AS, (536870912, hard))
        if len(sys.argv) != 5 or sys.argv[1] != "--enable-isolated-browser":
            raise ValueError("explicit isolated-browser grant required")
        root = Path(__file__).absolute().parent.parent
        command = pinned_command(root, sys.argv[2])
        engine = Path(sys.argv[3]).absolute(); info = E.verify(engine, sys.argv[4])
        factory = functools.partial(BrowserJob, engine=engine, version=info["version"])
        return G.serve(command, root, job_factory=factory, cancel_on_eof=True, handle_signals=True)
    except (OSError, ValueError, RecursionError, G.FrameError):
        print("PB-MCP isolated browser transport could not start", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

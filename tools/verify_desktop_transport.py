#!/usr/bin/env python3
"""Isolated real PBLang worker/pipe tests; no personal display or network."""
import argparse
import contextlib
import importlib.util
import json
import os
from pathlib import Path
import select
import shutil
import socket
import statistics
import subprocess
import tempfile
import threading
import time
import types


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("transport_polyglot_builder", ROOT / "tools/build_browser_release.py")
POLY = importlib.util.module_from_spec(spec); spec.loader.exec_module(POLY)
guard = types.ModuleType("desktop_guard"); guard.__file__ = str(ROOT / "transport/desktop_guard.py")
exec(compile(POLY.extract_boundaries(profile="desktop")["desktop_guard"], guard.__file__, "exec"), guard.__dict__)


class Harness:
    def __init__(self, stage, mode="normal", timeout=10, await_ready=True):
        self.root = stage / "pb-mcp-server"
        self.binary = stage / "pblang/target/release/pblang"
        for name in ("fixture-effects", "fixture-started", "fixture-child", "fixture-temp"):
            (self.root / name).unlink(missing_ok=True)
        (self.root / "worker-fixture.json").write_text(json.dumps({"mode": mode}))
        control = stage / "control"
        control.mkdir(mode=0o700, exist_ok=True)
        (control / ".pb_master_control_unlock").write_text("transport-synthetic-nonce\n")
        self.in_read, self.in_write = os.pipe()
        self.out_read, self.out_write = os.pipe()
        self.operator, self.private = socket.socketpair()
        self.done = threading.Event()
        self.lock = threading.Lock()
        self.buffers = {}
        self.result = None
        self.error = None
        env = {"PATH": "/usr/bin:/bin", "HOME": str(stage), "LANG": "C.UTF-8",
               "PB_MASTER_CONTROL_HOME": str(control), "PB_MASTER_CONTROL": "1",
               "PB_INPUT_CONTROL": "1", "DISPLAY": "", "WAYLAND_DISPLAY": ""}

        def serve():
            try:
                self.result = guard.serve([str(self.binary), "run", "tests/integration/desktop_worker_fixture.sapp", "--allow-all"],
                    self.root, env, self.private.fileno(), self.in_read, self.out_write,
                    request_seconds=timeout, heartbeat_seconds=1.5)
            except BaseException as error:
                self.error = error
            finally:
                self.done.set()

        def heartbeat():
            while not self.done.wait(.2):
                if self.heartbeats:
                    with contextlib.suppress(OSError): self.local({"action": "heartbeat"})

        self.heartbeats = True
        self.thread = threading.Thread(target=serve)
        self.beats = threading.Thread(target=heartbeat)
        self.thread.start(); self.beats.start()
        try:
            if await_ready: self.view()
        except BaseException:
            self.close(); raise

    def read(self, fd, timeout=10):
        deadline = time.monotonic() + timeout
        pending = self.buffers.get(fd, b"")
        while b"\n" not in pending:
            if time.monotonic() >= deadline or not select.select([fd], [], [], max(0, deadline-time.monotonic()))[0]:
                raise AssertionError("fixture response timed out: " + str(self.result or self.error))
            part = os.read(fd, 4096)
            assert part, "fixture response channel closed"
            pending += part
            assert len(pending) <= 524288
        line, pending = pending.split(b"\n", 1)
        self.buffers[fd] = pending
        return json.loads(line)

    def local(self, message):
        with self.lock: self.operator.sendall(guard.encode(message))

    def view(self):
        result = self.read(self.operator.fileno())
        assert result["event"] == "view", result
        return result

    def send(self, message):
        os.write(self.in_write, guard.encode(message))

    def rpc(self, identifier, method, params=None):
        self.send({"jsonrpc": "2.0", "id": identifier, "method": method, "params": params or {}})
        response = self.read(self.out_read)
        self.view()
        return response

    def initialize(self):
        assert self.rpc(1, "initialize", {"protocolVersion": "2025-06-18"})["result"]
        # Exercise a real client's initialized + list pipeline in one write.
        os.write(self.in_write, guard.encode({"jsonrpc": "2.0", "method": "notifications/initialized"}) +
                 guard.encode({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}))
        assert len(self.read(self.out_read)["result"]["tools"]) == 6
        self.view(); self.view()

    def approve(self):
        self.send({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
            "name": "pbremote_control_request", "arguments": {"scopes": ["keyboard"], "max_events": 2}}})
        response = self.read(self.out_read)
        view = self.view()["view"]
        self.last_review = view["review_token"]
        assert not response["result"]["isError"] and view["review_token"]
        assert "review_token" not in json.dumps(response)
        self.local({"action": "approve", "review_token": view["review_token"],
                    "nonce": "transport-synthetic-nonce", "foreground": True})
        assert self.view()["local_result"]["ok"]

    def effect(self, identifier=4):
        self.send({"jsonrpc": "2.0", "id": identifier, "method": "tools/call", "params": {
            "name": "pbremote_desktop_input", "arguments": {"kind": "key", "payload": {"text": "synthetic"}}}})

    def wait_file(self, name):
        deadline = time.monotonic() + 8
        while not (self.root / name).exists():
            assert time.monotonic() < deadline and not self.done.is_set(), self.result
            time.sleep(.02)

    def terminal(self, expected, ceiling=2):
        assert self.done.wait(ceiling), "independent termination did not complete"
        assert self.error is None, repr(self.error)
        assert self.result == expected, self.result

    def close(self):
        if not self.done.is_set(): self.local({"action": "stop"})
        self.thread.join(4); self.beats.join(2)
        assert not self.thread.is_alive() and not self.beats.is_alive()
        self.operator.close(); self.private.close()
        for fd in (self.in_read, self.in_write, self.out_read, self.out_write):
            with contextlib.suppress(OSError): os.close(fd)
        assert self.error is None, repr(self.error)


@contextlib.contextmanager
def harness(stage, mode="normal", timeout=10):
    h = Harness(stage, mode, timeout)
    try: yield h
    finally: h.close()


def checks(stage):
    h=Harness(stage,await_ready=False)
    try:
        h.send({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18"}})
        assert h.read(h.out_read)["result"]["protocolVersion"]=="2025-06-18"
        h.view();h.view()
    finally:h.close()
    print("PASS initialize queued safely during worker startup",flush=True)
    with harness(stage) as h:
        h.initialize(); h.approve(); h.effect()
        response = h.read(h.out_read); h.view()
        assert response["result"]["structuredContent"]["effect_performed"]
        h.effect()  # Duplicate ID is rejected at the transport before the worker.
        assert h.read(h.out_read)["error"]["code"] == -32600
        assert (h.root / "fixture-effects").read_text() == "one\n"
        h.local({"action": "share", "enabled": True, "foreground": True}); h.view()
        assert h.rpc(5, "tools/call", {"name": "pbremote_desktop_capture", "arguments": {}})["result"]["content"][1]["type"] == "image"
        h.local({"action": "deny"}); assert h.view()["view"]["active_control"] == 0
        h.send({"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {
            "name": "pbremote_control_request", "arguments": {"scopes": ["pointer"]}}})
        assert not h.read(h.out_read)["result"]["isError"]
        pending = h.view()["view"]
        assert pending["review_token"] != h.last_review
        h.local({"action": "approve", "review_token": h.last_review,
                 "nonce": "transport-synthetic-nonce", "foreground": True})
        refused = h.view()
        assert not refused["local_result"]["ok"] and refused["view"]["pending_control"] == 1
    print("PASS stateful MCP: initialization pipeline, private approval, one input, duplicate rejection, PNG", flush=True)

    for mode, action, reason in (
        ("input-hang", "stop", "local_stop"),
        ("child-hang", "stop", "local_stop"),
        ("file-hang", "stop", "local_stop"),
        ("input-hang", "cancel", "request_cancelled"),
        ("input-hang", "remote-stop", "remote_stop"),
        ("input-hang", "deny", "local_revocation"),
        ("capture-hang", "withdraw", "local_revocation"),
    ):
        with harness(stage, mode) as h:
            h.initialize()
            if mode == "capture-hang":
                h.local({"action": "share", "enabled": True, "foreground": True}); h.view()
                h.send({"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "pbremote_desktop_capture", "arguments": {}}})
                h.wait_file("fixture-started")
            else:
                h.approve(); h.effect(); h.wait_file("fixture-child" if mode == "child-hang" else "fixture-temp" if mode == "file-hang" else "fixture-effects")
            start = time.monotonic()
            if action == "cancel": h.send({"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {"requestId": 4}})
            elif action == "remote-stop": h.send({"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "pbremote_desktop_stop"}})
            elif action == "withdraw": h.local({"action": "share", "enabled": False, "foreground": False})
            else: h.local({"action": action})
            h.terminal(reason)
            elapsed = time.monotonic()-start
            assert elapsed < 2
            assert not select.select([h.out_read], [], [], .05)[0], "late response escaped after Stop"
            if mode == "child-hang":
                pid = int((h.root / "fixture-child").read_text())
                status = Path(f"/proc/{pid}/status")
                assert not status.exists() or "State:\tZ" in status.read_text(), "descendant still executing"
            if mode == "file-hang":
                temporary = Path((h.root / "fixture-temp").read_text())
                assert not temporary.exists() and not temporary.parent.exists(), "partial capture file survived Stop"
            if mode != "capture-hang": assert (h.root / "fixture-effects").read_text() == "one\n"
            print(f"PASS {mode}/{action}: independent termination {elapsed*1000:.1f} ms, no replay/late result", flush=True)

    with harness(stage, "file-quota") as h:
        h.initialize(); h.approve(); h.effect()
        assert not h.read(h.out_read)["result"]["isError"]; h.view()
        temporary = Path((h.root / "fixture-temp").read_text())
        assert temporary.stat().st_size == 8388608
    assert not temporary.parent.exists(), "quota file directory survived session teardown"
    print("PASS inherited file quota: 9 MiB producer stopped at 8 MiB, partial file removed", flush=True)

    for case in ("timeout", "heartbeat", "eof", "spoof", "oversize", "duplicate-json"):
        with harness(stage, "input-hang", timeout=2 if case == "timeout" else 10) as h:
            h.initialize()
            if case == "timeout": h.approve(); h.effect(); h.wait_file("fixture-effects"); h.terminal("request_timeout", 4)
            elif case == "heartbeat": h.heartbeats = False; h.terminal("operator_disconnected", 3)
            elif case == "eof": os.close(h.in_write); h.terminal("transport_failure")
            elif case == "spoof":
                h.send({"sequence": 1, "channel": "local", "message": {"action": "approve"}})
                h.terminal("transport_failure")
            elif case == "oversize":
                # Chunked producer avoids blocking forever after rejection.
                os.set_blocking(h.in_write, False)
                sent = 0
                while sent < 33000 and not h.done.is_set():
                    if select.select([], [h.in_write], [], .1)[1]: sent += os.write(h.in_write, b"x"*min(4096,33000-sent))
                h.terminal("transport_failure")
            else:
                os.write(h.in_write, b'{"jsonrpc":"2.0","id":9,"id":10,"method":"ping"}\n')
                h.terminal("transport_failure")
            print("PASS fail-closed transport: " + case, flush=True)


def idle_measurements(stage):
    # Kernel scheduler CPU time for the supervisor thread, excluding staging,
    # the synthetic UI heartbeat thread, and the PBLang worker.
    with harness(stage) as h:
        h.initialize()
        counter = Path(f"/proc/self/task/{h.thread.native_id}/schedstat")
        values = []
        for iteration in range(7):
            before = int(counter.read_text().split()[0]); start = time.monotonic()
            time.sleep(1)
            elapsed = time.monotonic()-start
            used = (int(counter.read_text().split()[0])-before)/1000000
            if iteration >= 2: values.append({"cpu_ms": used, "wall_seconds": elapsed})
        print(json.dumps({"idle_guard_measurement": {"warmups": 2, "samples": values,
            "cpu_ms_median": statistics.median(v["cpu_ms"] for v in values),
            "cpu_ms_p95": max(v["cpu_ms"] for v in values),
            "scope": "supervisor thread only; heartbeat every 200 ms; excludes UI and worker; no RAM comparison"}}), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", help="reuse a trusted synthetic test workspace")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--idle-measurements", action="store_true")
    mode.add_argument("--operator-ui", action="store_true")
    args = parser.parse_args()
    def verify(stage):
        if args.operator_ui:
            import verify_desktop_operator
            verify_desktop_operator.run(stage)
        else:
            (idle_measurements if args.idle_measurements else checks)(stage)
    if args.stage:
        verify(Path(args.stage)); return
    products = ROOT.parent
    with tempfile.TemporaryDirectory(prefix="pb-desktop-transport-") as tmp:
        stage = Path(tmp)
        for name, folders in (("pblang", ["stdlib"]), ("pbremote", ["core"]), ("pb-mcp-server", ["src", "tests/integration"])):
            for folder in folders: shutil.copytree(products/name/folder, stage/name/folder)
            (stage/name/"tools").mkdir()
            shutil.copy2(products/"pblang/tools/pblock.sapp", stage/name/"tools/pblock.sapp")
            manifest = '[package]\nname="'+name+'"\nversion="0.1.0"\nentry="main.sapp"\n[dependencies]\nstdlib={path="../pblang/stdlib"}\n'
            if name == "pb-mcp-server": manifest += 'pbremote={path="../pbremote"}\n'
            (stage/name/"pblang.toml").write_text(manifest)
            (stage/name/"main.sapp").write_text('print "synthetic transport build";\n')
        binary = stage/"pblang/target/release/pblang"
        binary.parent.mkdir(parents=True); shutil.copy2(products/"pblang/target/release/pblang",binary)
        for name in ("pblang", "pbremote", "pb-mcp-server"):
            for command in (("build",), ("run", "tools/pblock.sapp", "--allow-all"), ("build",)):
                subprocess.run([str(binary),*command],cwd=stage/name,check=True,stdout=subprocess.DEVNULL,timeout=30)
        verify(stage)
    print("PASS temporary transport workspace removed", flush=True)


if __name__ == "__main__": main()

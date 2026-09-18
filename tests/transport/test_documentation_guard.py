"""Real owned-child lifecycle tests; fixtures never access a network."""
import hashlib
import importlib.util
from test_browser_polyglot import generated_transport
import json
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[2]
SOURCE = generated_transport() / "documentation_guard.py"
CHILD = generated_transport() / "documentation_child.py"
spec = importlib.util.spec_from_file_location("documentation_guard", SOURCE)
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)


def alive(pid):
    try:
        return Path(f"/proc/{pid}/stat").read_text().split(") ", 1)[1][0] != "Z"
    except FileNotFoundError:
        return False


class DocumentationGuardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="pb-documentation-guard-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "transport").mkdir()

    def wait_for(self, condition):
        until = time.monotonic() + 5
        while time.monotonic() < until:
            if condition():
                return
            time.sleep(.01)
        self.fail("fixture condition deadline")

    def launch(self, mode="normal", delay=0, deadline=3):
        bind = (f"import importlib.util; s=importlib.util.spec_from_file_location('child',{str(CHILD)!r});"
                "c=importlib.util.module_from_spec(s);s.loader.exec_module(c);c.bind_parent(sys.argv[-1]);")
        helper = ("import os,sys,time,json\nfrom pathlib import Path\n" + bind + "\n"
                  "Path('helper.pid').write_text(str(os.getpid()))\n"
                  f"time.sleep({delay!r})\n"
                  "print(json.dumps({'ok':True,'fixture':True}))\n")
        (self.root / "transport/documentation_https.py").write_text(helper)
        worker = ("import os,sys,json\nfrom pathlib import Path\n" + bind + "\n"
                  "Path('worker.pid').write_text(str(os.getpid()))\n"
                  "for line in sys.stdin:\n"
                  " m=json.loads(line)\n"
                  " if m.get('method')=='tools/call':\n"
                  "  frame={'kind':'pb_mcp.documentation_request.v1','id':m['id'],'source_id':'python-3.12-json'}\n"
                  + ("  frame['source_id']='vercel-mcp-current'\n" if mode == "mismatch" else "")
                  + ("  frame['id']=True\n" if mode == "bool_id" else "")
                  + ("  frame['url']='https://localhost'\n" if mode == "extra" else "")
                  + "  print(json.dumps(frame),flush=True)\n"
                  "  reply=sys.stdin.readline()\n"
                  "  if not reply:break\n"
                  + ("  print(json.dumps(frame),flush=True)\n" if mode == "twice" else "")
                  + " print(json.dumps({'jsonrpc':'2.0','id':m['id'],'result':{'fixture':True}}),flush=True)\n")
        launcher = ("import importlib.util,sys,os;"
                    f"s=importlib.util.spec_from_file_location('d',{str(SOURCE)!r});"
                    "d=importlib.util.module_from_spec(s);s.loader.exec_module(d);"
                    f"d.G.REQUEST_SECONDS={deadline!r};"
                    f"sys.exit(d.G.serve([sys.executable,'-I','-B','-c',{worker!r},str(os.getpid())],{str(self.root)!r},"
                    "job_factory=d.DocumentationJob,cancel_on_eof=True,handle_signals=True))")
        p = subprocess.Popen([sys.executable, "-I", "-B", "-c", launcher], env={}, stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.addCleanup(self.cleanup, p)
        return p

    def cleanup(self, p):
        if p.poll() is None:
            p.terminate()
        try:
            p.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            p.kill(); p.communicate(timeout=5)
        for name in ("helper.pid", "worker.pid"):
            path = self.root / name
            if path.exists():
                pid = int(path.read_text())
                if alive(pid):
                    os.kill(pid, signal.SIGKILL)
                    self.fail("live fixture child escaped cleanup")

    def send(self, p, message):
        p.stdin.write(json.dumps(message).encode() + b"\n"); p.stdin.flush()

    def call(self, p, identifier=1, name="documentation_fetch"):
        self.send(p, {"jsonrpc": "2.0", "id": identifier, "method": "tools/call",
                      "params": {"name": name, "arguments": {"source_id": "python-3.12-json"}}})

    def response(self, p):
        self.assertTrue(select.select([p.stdout], [], [], 5)[0])
        return json.loads(p.stdout.readline())

    def children(self):
        self.wait_for(lambda: (self.root / "helper.pid").exists())
        return [int((self.root / name).read_text()) for name in ("worker.pid", "helper.pid")]

    def test_success_hides_private_frame_and_reuses_worker(self):
        p = self.launch(); self.call(p)
        self.assertEqual(self.response(p), {"jsonrpc": "2.0", "id": 1, "result": {"fixture": True}})
        first = int((self.root / "worker.pid").read_text())
        self.send(p, {"jsonrpc": "2.0", "id": 2, "method": "ping"})
        self.assertEqual(self.response(p)["id"], 2)
        self.assertEqual(first, int((self.root / "worker.pid").read_text()))

    def test_private_frame_validation_no_helper(self):
        for mode in ("mismatch", "extra", "bool_id"):
            with self.subTest(mode=mode):
                p = self.launch(mode=mode); self.call(p)
                self.assertEqual(self.response(p)["error"]["code"], -32603)
                self.assertFalse((self.root / "helper.pid").exists())
                self.cleanup(p)

    def test_wrong_tool_cannot_trigger_helper(self):
        p = self.launch(); self.call(p, name="documentation_sources")
        self.assertIn("error", self.response(p))
        self.assertFalse((self.root / "helper.pid").exists())

    def test_second_private_phase_refused(self):
        p = self.launch(mode="twice"); self.call(p)
        self.assertIn("error", self.response(p))

    def test_cancel_stops_both_and_next_request_works(self):
        p = self.launch(delay=10); self.call(p)
        children = self.children()
        self.send(p, {"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {"requestId": 1}})
        self.wait_for(lambda: all(not alive(pid) for pid in children))
        self.send(p, {"jsonrpc": "2.0", "id": 2, "method": "ping"})
        self.assertEqual(self.response(p)["id"], 2)

    def test_deadline_stops_both(self):
        p = self.launch(delay=10, deadline=.5); self.call(p)
        children = self.children()
        self.assertIn("deadline", self.response(p)["error"]["message"])
        self.wait_for(lambda: all(not alive(pid) for pid in children))

    def test_disconnect_and_signals_stop_both(self):
        for how in ("eof", "term", "kill"):
            with self.subTest(how=how):
                for name in ("helper.pid", "worker.pid"):
                    (self.root / name).unlink(missing_ok=True)
                p = self.launch(delay=10); self.call(p)
                children = self.children()
                if how == "eof":
                    p.stdin.close(); p.stdin = None
                elif how == "term":
                    p.terminate()
                else:
                    p.kill()
                p.wait(timeout=5)
                self.wait_for(lambda: all(not alive(pid) for pid in children))
                self.cleanup(p)

    def test_missing_grant_and_pin_fail_closed(self):
        for args in ([], ["--enable-fixed-documentation", "bad"]):
            p = subprocess.run([sys.executable, "-I", "-B", str(SOURCE), *args], env={}, capture_output=True, timeout=5)
            self.assertEqual(p.returncode, 1)
            self.assertEqual(p.stdout, b"")
            self.assertNotIn(str(ROOT).encode(), p.stderr)

    def test_expected_parent_mismatch_exits(self):
        p = subprocess.run([sys.executable, "-I", "-B", str(CHILD), "1"], env={}, capture_output=True, timeout=5)
        self.assertEqual(p.returncode, 1)
        self.assertEqual(p.stdout + p.stderr, b"")


if __name__ == "__main__":
    unittest.main()

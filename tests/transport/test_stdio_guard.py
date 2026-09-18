#!/usr/bin/env python3
"""Tests for the temporary OS boundary; all workers below are test-owned."""

import hashlib
import importlib.util
from test_browser_polyglot import generated_transport
import json
import select
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SOURCE = generated_transport() / "stdio_guard.py"
spec = importlib.util.spec_from_file_location("stdio_guard", SOURCE)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


class GuardTests(unittest.TestCase):
    def test_fragmented_utf8_and_eof(self):
        reader = guard.Frames()
        self.assertEqual(reader.feed(b'"\xce', 1), [])
        self.assertEqual(reader.feed(b'\xb1"\r\n{}\n', 2), [b'"\xce\xb1"\r', b"{}"])
        self.assertEqual(reader.feed(b"123", 3), [])
        self.assertEqual(reader.eof(), [b"123"])

    def test_frame_bound_precedes_extension(self):
        reader = guard.Frames()
        for _ in range(32):
            reader.feed(b"x" * 65536, 1)
        self.assertEqual(len(reader.pending), guard.FRAME_BYTES)
        with self.assertRaises(guard.FrameError):
            reader.feed(b"x", 2)
        self.assertEqual(len(reader.pending), guard.FRAME_BYTES)
        self.assertEqual(len(reader.feed(b"\n", 3)[0]), guard.FRAME_BYTES)

    def test_partial_deadline_does_not_reset(self):
        reader = guard.Frames()
        reader.feed(b"a", 1)
        reader.feed(b"b", 12)
        self.assertEqual(reader.started, 1)
        reader.feed(b"\nc", 13)
        self.assertEqual(reader.started, 13)

    def test_strict_json(self):
        for raw in (b'{"id":1,"id":2}', b"NaN", b"Infinity", b'"\xff"', b"1e999"):
            with self.assertRaises((ValueError, UnicodeError)):
                guard.decode(raw)
        self.assertFalse(guard.valid_id(True))
        self.assertFalse(guard.valid_id(1.5))
        self.assertFalse(guard.valid_id(2**53))
        self.assertFalse(guard.valid_id(10**1000))
        self.assertTrue(guard.valid_id("0"))

    def launch(self, worker, **limits):
        source = (
            "import importlib.util,sys; "
            f"s=importlib.util.spec_from_file_location('g',{str(SOURCE)!r}); "
            "g=importlib.util.module_from_spec(s);s.loader.exec_module(g); "
            + "".join(f"g.{key}={value!r};" for key, value in limits.items())
            + f"sys.exit(g.serve([sys.executable,'-c',{worker!r}],'.'))"
        )
        child = subprocess.Popen(
            [sys.executable, "-I", "-c", source],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.addCleanup(self.cleanup, child)
        return child

    @staticmethod
    def cleanup(child):
        if child.poll() is None:
            child.kill()
        child.communicate(timeout=5)

    def send(self, child, value):
        child.stdin.write(json.dumps(value).encode() + b"\n")
        child.stdin.flush()

    def response(self, child):
        self.assertTrue(
            select.select([child.stdout], [], [], 5)[0], "response deadline"
        )
        return json.loads(child.stdout.readline())

    @staticmethod
    def request(identifier, method="ping"):
        return {"jsonrpc": "2.0", "id": identifier, "method": method}

    def test_real_child_response_and_clean_eof(self):
        child = self.launch(
            "import json,sys;m=json.loads(sys.stdin.readline());print(json.dumps({'jsonrpc':'2.0','id':m['id'],'result':{}}))"
        )
        self.send(child, self.request(1))
        self.assertEqual(self.response(child)["id"], 1)
        child.stdin.close()
        child.stdin = None
        out, err = child.communicate(timeout=5)
        self.assertEqual((child.returncode, out, err), (0, b"", b""))

    def test_timeout_then_next_request(self):
        worker = "import json,sys,time;m=json.loads(sys.stdin.readline());time.sleep(2 if m['id']==1 else 0);print(json.dumps({'id':m['id'],'result':{}}))"
        child = self.launch(worker, REQUEST_SECONDS=0.3)
        self.send(child, self.request(1))
        self.assertIn("deadline", self.response(child)["error"]["message"])
        self.send(child, self.request(2))
        self.assertEqual(self.response(child)["id"], 2)

    def test_cancel_stops_without_replay(self):
        worker = "import json,sys,time;m=json.loads(sys.stdin.readline());time.sleep(10 if m['id']==1 else 0);print(json.dumps({'id':m['id'],'result':{}}))"
        child = self.launch(worker)
        self.send(child, self.request(1))
        self.send(
            child,
            {
                "jsonrpc": "2.0",
                "method": "notifications/cancelled",
                "params": {"requestId": 1},
            },
        )
        self.send(child, self.request(2))
        self.assertEqual(self.response(child)["id"], 2)
        self.assertFalse(select.select([child.stdout], [], [], 0.1)[0])

    def test_busy_response(self):
        child = self.launch("import time;time.sleep(10)")
        self.send(child, self.request(1))
        self.send(child, self.request(2))
        self.assertEqual(self.response(child)["id"], 2)
        self.send(
            child,
            {
                "jsonrpc": "2.0",
                "method": "notifications/cancelled",
                "params": {"requestId": 1},
            },
        )

    def test_unterminated_frame_deadline(self):
        child = self.launch("pass", FRAME_SECONDS=0.2)
        child.stdin.write(b"{")
        child.stdin.flush()
        self.assertEqual(self.response(child)["error"]["code"], -32600)
        self.assertEqual(child.wait(timeout=5), 1)

    def test_output_limit_and_error_privacy(self):
        child = self.launch(
            "import sys;sys.stdin.readline();sys.stderr.write('private-marker');print('x'*10000)",
            OUTPUT_BYTES=1024,
        )
        self.send(child, self.request(1))
        response = self.response(child)
        self.assertEqual(response["error"]["code"], -32603)
        self.assertNotIn("private-marker", json.dumps(response))

    def test_duplicate_active_id_closes_connection(self):
        child = self.launch("import time;time.sleep(10)")
        self.send(child, self.request(1))
        self.send(child, self.request(1))
        self.assertEqual(self.response(child)["error"]["code"], -32600)
        self.assertEqual(child.wait(timeout=5), 1)

    def test_initialize_cannot_be_cancelled(self):
        child = self.launch("import time;time.sleep(10)", REQUEST_SECONDS=0.2)
        self.send(child, self.request(1, "initialize"))
        self.send(
            child,
            {
                "jsonrpc": "2.0",
                "method": "notifications/cancelled",
                "params": {"requestId": 1},
            },
        )
        self.assertIn("deadline", self.response(child)["error"]["message"])

    def test_wrong_worker_id_is_rejected(self):
        child = self.launch(
            'import sys;sys.stdin.readline();print(\'{"id":true,"result":{}}\')'
        )
        self.send(child, self.request(1))
        self.assertEqual(self.response(child)["error"]["code"], -32603)

    def test_pinned_release_rejects_modified_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            hashes = {}
            for name in guard.FILES:
                file = root / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(b"fixture")
                file.chmod(0o600)
                hashes[name] = hashlib.sha256(file.read_bytes()).hexdigest()
            (root / "SHA256.json").write_text(json.dumps(hashes))
            (root / "SHA256.json").chmod(0o600)
            self.assertEqual(guard.pinned_command(root)[0], "/usr/bin/prlimit")
            (root / "pblang").write_bytes(b"modified")
            with self.assertRaises(ValueError):
                guard.pinned_command(root)

    def test_slow_output_reader_has_deadline(self):
        child = self.launch(
            "import sys;sys.stdin.readline();print('{\"id\":1,\"result\":\"'+'x'*1000000+'\"}')",
            WRITE_SECONDS=0.2,
        )
        self.send(child, self.request(1))
        self.assertEqual(child.wait(timeout=5), 1)

    def test_oversized_frame_stops_before_newline(self):
        child = self.launch("pass", FRAME_BYTES=1024)
        child.stdin.write(b"x" * 1025)
        child.stdin.flush()
        self.assertEqual(self.response(child)["error"]["code"], -32600)
        self.assertEqual(child.wait(timeout=5), 1)

    def test_worker_reuse_and_replacement_after_cancel(self):
        worker = (
            "import json,sys,os,time\nfor line in sys.stdin:\n"
            " m=json.loads(line)\n"
            " if m['id']==99: time.sleep(10)\n"
            " print(json.dumps({'id':m['id'],'result':{'pid':os.getpid()}}),flush=True)\n"
        )
        child = self.launch(worker)
        pids = []
        for identifier in range(8):
            self.send(child, self.request(identifier))
            pids.append(self.response(child)["result"]["pid"])
        self.assertEqual(len(set(pids)), 1)
        self.send(child, self.request(99))
        self.send(
            child,
            {
                "jsonrpc": "2.0",
                "method": "notifications/cancelled",
                "params": {"requestId": 99},
            },
        )
        self.send(child, self.request(100))
        self.assertNotEqual(self.response(child)["result"]["pid"], pids[0])


if __name__ == "__main__":
    unittest.main()

"""Opaque local pipe forwarding; fixtures never start a desktop or systemd unit."""
import importlib.util
from test_browser_polyglot import generated_transport
import os
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch


MODULE = generated_transport() / "desktop_service.py"
spec = importlib.util.spec_from_file_location("relay_test_service", MODULE)
service = importlib.util.module_from_spec(spec); spec.loader.exec_module(service)


class RelayTests(unittest.TestCase):
    def setUp(self): self.processes = []

    def start(self, fixture):
        # Fixed trusted fixtures only; command selection is not a product API.
        runner = '''import importlib.util,sys,os
s=importlib.util.spec_from_file_location('fixture_relay',sys.argv[1]);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
try: code=m.relay([sys.executable,'-I','-B','-c',sys.argv[2]],{'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'})
except (OSError,ValueError): code=1
raise SystemExit(code if code>=0 else 1)'''
        p = subprocess.Popen([sys.executable, "-I", "-B", "-c", runner, str(MODULE), fixture],
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0)
        self.processes.append(p); return p

    def tearDown(self):
        for p in self.processes:
            p.stdin.close(); p.stdout.close()
            if p.poll() is None:
                p.terminate()
                try: p.wait(timeout=6)
                except subprocess.TimeoutExpired: p.kill(); p.wait(timeout=3)
            p.stderr.close()

    def read_bytes(self, process, count):
        result = bytearray(); end = time.monotonic()+15
        while len(result) < count:
            self.assertTrue(select.select([process.stdout], [], [], max(0, end-time.monotonic()))[0])
            part = os.read(process.stdout.fileno(), min(4096, count-len(result)))
            self.assertTrue(part); result.extend(part)
        return bytes(result)

    def test_binary_roundtrip_larger_than_queues(self):
        payload = bytes(range(256))*8192
        fixture = '''import os
left=2097152
while left:
 data=os.read(0,min(317,left))
 if not data:raise SystemExit(2)
 left-=len(data);os.write(1,data)'''
        p = self.start(fixture); errors=[]
        def send():
            try:
                offset=0
                while offset<len(payload): offset+=os.write(p.stdin.fileno(),payload[offset:offset+997])
            except BaseException as error:errors.append(error)
        sender=threading.Thread(target=send);sender.start()
        try:self.assertEqual(self.read_bytes(p,len(payload)),payload)
        finally:
            if sender.is_alive():p.stdin.close()
            sender.join(timeout=5)
        self.assertFalse(sender.is_alive());self.assertFalse(errors)
        self.assertEqual(p.wait(timeout=6),0)

    def test_final_output_drained_after_worker_exit(self):
        p=self.start("import os;os.write(1,b'final-result')")
        self.assertEqual(self.read_bytes(p,12),b'final-result')
        self.assertEqual(p.wait(timeout=6),0)

    def test_worker_failure_status_preserved(self):
        p=self.start("raise SystemExit(7)")
        self.assertEqual(p.wait(timeout=6),7)

    def test_client_eof_reaches_worker(self):
        p=self.start("import os;os.write(1,b'ready');data=os.read(0,1);raise SystemExit(0 if data==b'' else 9)")
        self.assertEqual(self.read_bytes(p,5),b'ready');p.stdin.close()
        self.assertEqual(p.wait(timeout=6),0)

    def test_output_close_is_terminal(self):
        p=self.start("import os;os.read(0,1);os.write(1,b'x'*65536)")
        p.stdout.close();os.write(p.stdin.fileno(),b'!')
        self.assertNotEqual(p.wait(timeout=8),0)

    def test_slow_consumer_stops_without_unbounded_buffering(self):
        p=self.start("import os;chunk=b'x'*4096\nwhile True:os.write(1,chunk)")
        self.assertNotEqual(p.wait(timeout=8),0)

    def test_nonpipe_and_same_pipe_rejected_before_spawn(self):
        rd,wr=os.pipe()
        try:
            with tempfile.TemporaryFile() as file, patch.object(service.subprocess,'Popen') as spawn:
                with self.assertRaises(ValueError):service.relay([],{},rd,file.fileno())
                with self.assertRaises(ValueError):service.relay([],{},rd,wr)
                spawn.assert_not_called()
        finally:os.close(rd);os.close(wr)


if __name__ == '__main__': unittest.main()

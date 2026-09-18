"""Synthetic local enrollment data only; never read a real user's local code."""
import concurrent.futures
import importlib.util
from test_browser_polyglot import generated_transport
import os
from pathlib import Path
import socket
import tempfile
import threading
import unittest
from unittest.mock import patch

spec=importlib.util.spec_from_file_location("enroll",generated_transport() / "desktop_enroll.py")
enroll=importlib.util.module_from_spec(spec);spec.loader.exec_module(enroll)
guard=enroll.load("desktop_guard")


class EnrollmentTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix="pb-enroll-unit-");self.root=Path(self.tmp.name);self.root.chmod(0o700)
        self.target=self.root/".pb_master_control_unlock"
    def tearDown(self):self.root.chmod(0o700);self.tmp.cleanup()
    def clean(self):self.assertEqual(list(self.root.iterdir()),[])
    def test_valid_and_owner_private(self):
        enroll.publish(self.root,"synthetic-code");self.assertEqual(self.target.read_bytes(),b"synthetic-code")
        self.assertEqual(self.target.stat().st_mode&0o777,0o600);self.assertEqual(self.target.stat().st_nlink,1)
        self.assertEqual(list(self.root.iterdir()),[self.target])
    def test_unicode_exact(self):
        enroll.publish(self.root,"ελληνικόςκωδικός");self.assertEqual(self.target.read_text(),"ελληνικόςκωδικός")
    def test_bounds_and_controls(self):
        for index,value in enumerate([None,False,8,"short"," padded-code","padded-code ","line\ncode","tab\tcode","zero\x00code","delete\x7fcode","α"*129,"x"*257,"\ud800"*8]):
            with self.subTest(case=index),self.assertRaises((ValueError,UnicodeError)):enroll.publish(self.root,value)
            self.clean()
    def test_byte_boundary(self):
        enroll.publish(self.root,"α"*128);self.assertEqual(len(self.target.read_bytes()),256)
    def test_existing_never_replaced(self):
        self.target.write_bytes(b"existing");self.target.chmod(0o600)
        with self.assertRaises(FileExistsError):enroll.publish(self.root,"synthetic-code")
        self.assertEqual(self.target.read_bytes(),b"existing");self.assertEqual(list(self.root.iterdir()),[self.target])
    def test_existing_symlink_never_followed(self):
        original=self.root/"original";original.write_bytes(b"existing");self.target.symlink_to(original)
        with self.assertRaises(FileExistsError):enroll.publish(self.root,"synthetic-code")
        self.assertTrue(self.target.is_symlink());self.assertEqual(original.read_bytes(),b"existing")
    def test_directory_permissions(self):
        self.root.chmod(0o755)
        with self.assertRaises(ValueError):enroll.publish(self.root,"synthetic-code")
        self.clean()
    def test_directory_symlink(self):
        with tempfile.TemporaryDirectory(prefix="pb-enroll-alias-") as tmp:
            alias=Path(tmp)/"alias";alias.symlink_to(self.root)
            with self.assertRaises(ValueError):enroll.publish(alias,"synthetic-code")
        self.clean()
    def test_restrictive_umask(self):
        old=os.umask(0o777)
        try:enroll.publish(self.root,"synthetic-code")
        finally:os.umask(old)
        self.assertEqual(self.target.stat().st_mode&0o777,0o600)
    def test_failed_write_has_no_publication(self):
        with patch.object(enroll.os,"write",side_effect=OSError("synthetic failure")),self.assertRaises(OSError):
            enroll.publish(self.root,"synthetic-code")
        self.clean()
    def test_failed_file_sync_has_no_publication(self):
        with patch.object(enroll.os,"fsync",side_effect=OSError("synthetic failure")),self.assertRaises(OSError):
            enroll.publish(self.root,"synthetic-code")
        self.clean()
    def test_failed_directory_sync_preserves_complete_code(self):
        with patch.object(enroll.os,"fsync",side_effect=[None,OSError("synthetic failure")]),self.assertRaises(OSError):
            enroll.publish(self.root,"synthetic-code")
        self.assertEqual(self.target.read_bytes(),b"synthetic-code");self.assertEqual(list(self.root.iterdir()),[self.target])
    def test_competing_creations(self):
        barrier=threading.Barrier(2)
        def attempt(value):
            barrier.wait()
            try:enroll.publish(self.root,value);return value
            except FileExistsError:return None
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(attempt,["synthetic-one","synthetic-two"]))
        saved=[x for x in results if x is not None];self.assertEqual(len(saved),1);self.assertEqual(self.target.read_text(),saved[0])
        self.assertEqual(list(self.root.iterdir()),[self.target])
    def exchange(self,body):
        left,right=socket.socketpair()
        try:
            right.sendall(body)
            result=enroll.session(left,self.root,guard,deadline_seconds=.1,heartbeat_seconds=.05)
            return result
        finally:left.close();right.close()
    def test_private_enroll_frame(self):
        self.assertEqual(self.exchange(guard.encode({"action":"enroll","secret":"synthetic-code","foreground":True})),"enrolled")
        self.assertEqual(self.target.read_bytes(),b"synthetic-code")
    def test_cancel_and_expiry(self):
        for body in [guard.encode({"action":"cancel"}),b""]:
            self.assertEqual(self.exchange(body),"cancelled");self.clean()
    def test_invalid_frames(self):
        for index,body in enumerate([b'{}\n',b'{"action":"cancel","action":"enroll"}\n',b'x'*4097+b'\n',
            guard.encode({"action":"enroll","secret":"synthetic-code","foreground":False}),
            guard.encode({"action":"enroll","secret":"synthetic-code","foreground":1}),
            guard.encode({"action":"enroll","secret":"synthetic-code","foreground":True,"extra":0})]):
            with self.subTest(case=index),self.assertRaises((ValueError,guard.GuardError)):self.exchange(body)
            self.clean()


if __name__=="__main__":unittest.main()

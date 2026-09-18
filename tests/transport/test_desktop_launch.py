"""Local release integrity tests. Fake package bytes are never executed."""
import hashlib
import importlib.util
from test_browser_polyglot import generated_transport
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("desktop_launch", generated_transport() / "desktop_launch.py")
launch = importlib.util.module_from_spec(spec); spec.loader.exec_module(launch)


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="pb-launch-unit-")
        self.root = Path(self.tmp.name)/"release"; self.root.mkdir()
        self.files = {}
        for name in launch.REQUIRED:
            p = self.root/name; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b"fixture")
            p.chmod(0o500 if name == "pblang/target/release/pblang" else 0o400)
            self.files[name] = {"bytes": 7, "sha256": hashlib.sha256(b"fixture").hexdigest()}
        self.manifest = {"format": "pb_mcp.desktop-release.v1", "files": self.files}
        self.publish()
        for p in self.root.rglob("*"):
            if p.is_dir(): p.chmod(0o500)
        self.root.chmod(0o500)

    def publish(self, raw=None):
        p = self.root/"SHA256.json"
        if p.exists(): p.chmod(0o600)
        raw = raw if raw is not None else json.dumps(self.manifest).encode()
        p.write_bytes(raw); p.chmod(0o400); self.pin = hashlib.sha256(raw).hexdigest()

    def tearDown(self):
        for base, dirs, files in os.walk(self.root):
            Path(base).chmod(0o700)
        self.tmp.cleanup()

    def rejects(self):
        with self.assertRaises((ValueError, OSError, launch.LaunchError)):
            launch.verify(self.root, self.pin)

    def test_exact_inventory(self): self.assertEqual(launch.verify(self.root, self.pin), self.root)
    def test_external_pin(self): self.pin = "0"*64; self.rejects()
    def test_invalid_pin(self): self.pin = "not-a-pin"; self.rejects()
    def test_changed_member(self):
        p=self.root/"pb-mcp-server/src/desktop_worker.sapp";p.chmod(0o600);p.write_bytes(b"changed");p.chmod(0o400);self.rejects()
    def test_extra_file(self):
        self.root.chmod(0o700);(self.root/"extra").write_bytes(b"x");self.root.chmod(0o500);self.rejects()
    def test_extra_directory(self):
        self.root.chmod(0o700);(self.root/"extra").mkdir();self.root.chmod(0o500);self.rejects()
    def test_writable_member(self): (self.root/"transport/desktop_guard.py").chmod(0o600);self.rejects()
    def test_readable_by_others(self): (self.root/"transport/desktop_guard.py").chmod(0o444);self.rejects()
    def test_writable_directory(self): (self.root/"transport").chmod(0o700);self.rejects()
    def test_symlink_member(self):
        p=self.root/"transport/desktop_guard.py";p.parent.chmod(0o700);p.unlink();p.symlink_to("desktop_launch.py");p.parent.chmod(0o500);self.rejects()
    def test_symlink_root(self):
        link=Path(self.tmp.name)/"alias";link.symlink_to(self.root)
        with self.assertRaises(launch.LaunchError):launch.verify(link,self.pin)
    def test_hardlink(self):
        os.link(self.root/"transport/desktop_guard.py",Path(self.tmp.name)/"alias");self.rejects()
    def test_fifo_member(self):
        p=self.root/"transport/desktop_guard.py";p.parent.chmod(0o700);p.unlink();os.mkfifo(p,0o400);p.parent.chmod(0o500);self.rejects()
    def test_empty_member(self):
        p=self.root/"transport/desktop_guard.py";p.chmod(0o600);p.write_bytes(b"");p.chmod(0o400)
        self.files["transport/desktop_guard.py"]={"bytes":0,"sha256":hashlib.sha256(b"").hexdigest()}
        self.publish();self.assertEqual(launch.verify(self.root,self.pin),self.root)
    def test_missing_required(self):
        del self.files["pb-mcp-server/tools/desktop_worker.sapp"];self.publish();self.rejects()
    def test_traversal(self): self.files["../escape"]={"bytes":0,"sha256":"0"*64};self.publish();self.rejects()
    def test_duplicate_json(self): self.publish(b'{"format":"x","format":"y","files":{}}');self.rejects()
    def test_sparse_oversize_rejected_before_read(self):
        p=self.root/"transport/desktop_guard.py";p.chmod(0o600)
        with p.open("wb") as f:f.truncate(1024**3)
        p.chmod(0o400);self.rejects()
    def test_nonfinite_size(self): self.files["transport/desktop_guard.py"]["bytes"]=float("inf");self.publish();self.rejects()
    def test_wrong_architecture(self):
        with patch.object(launch.platform,"machine",return_value="unverified"):self.rejects()
    def test_remote_display(self):
        for display in ["remote:0", "localhost:0", ":0;bad", "", ":0\n"]:
            with self.assertRaises(launch.LaunchError):launch._display({"DISPLAY":display})


if __name__ == "__main__": unittest.main()

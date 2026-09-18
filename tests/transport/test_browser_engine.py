"""Engine archive/path/integrity tests use only inert, test-owned ZIP data."""
import datetime
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import struct
import tempfile
import time
import signal
import unittest
import zipfile

from test_browser_polyglot import helper_path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("engine_installer", helper_path("install_browser_engine.py"))
I = importlib.util.module_from_spec(spec); spec.loader.exec_module(I)
E = I.ENGINE


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="pb-engine-test-")
        self.root = Path(self.temp.name)
        self.addCleanup(self.cleanup)

    def cleanup(self):
        for directory, folders, files in os.walk(self.root):
            Path(directory).chmod(0o700)
        self.temp.cleanup()

    def archive(self, extra=()):
        archive = self.root / "engine.zip"
        with zipfile.ZipFile(archive, "w") as z:
            for name, mode, body in [(I.PREFIX + "chrome-headless-shell", stat.S_IFREG | 0o755, b"inert fixture"), *extra]:
                info = zipfile.ZipInfo(name); info.create_system = 3; info.external_attr = mode << 16
                z.writestr(info, body)
        return archive

    def release(self):
        destination = self.root / "release"; destination.mkdir(mode=0o700)
        members = I.extract(self.archive(), destination)
        value = {"format": "pb_mcp.chrome_engine.v1", "version": "153.0.8010.52",
                 "source_url": "https://storage.googleapis.com/chrome-for-testing-public/153.0.8010.52/linux64/chrome-headless-shell-linux64.zip",
                 "archive_sha256": "0" * 64, "files": members}
        raw = json.dumps(value).encode(); (destination / "ENGINE.json").write_bytes(raw)
        (destination / "ENGINE.json").chmod(0o400); destination.chmod(0o500)
        return destination, hashlib.sha256(raw).hexdigest()

    def test_valid_archive_and_frozen_admission(self):
        root, pin = self.release()
        self.assertEqual(E.verify(root, pin)["bytes"], 13)
        with self.assertRaises(ValueError): E.verify(root, "0" * 64)
        root.chmod(0o700)
        with self.assertRaises(ValueError): E.verify(root, pin)

    def test_path_and_special_member_refusal(self):
        cases = [("../escape", stat.S_IFREG | 0o644), (I.PREFIX + "../escape", stat.S_IFREG | 0o644),
                 (I.PREFIX + "/absolute", stat.S_IFREG | 0o644), (I.PREFIX + "a//b", stat.S_IFREG | 0o644),
                 (I.PREFIX + "link", stat.S_IFLNK | 0o777), (I.PREFIX + "fifo", stat.S_IFIFO | 0o600),
                 (I.PREFIX + "ENGINE.json", stat.S_IFREG | 0o644), (I.PREFIX + "a\\b", stat.S_IFREG | 0o644),
                 (I.PREFIX + "chrome-headless-shell", stat.S_IFREG | 0o755)]
        for index, (name, mode) in enumerate(cases):
            with self.subTest(name=name):
                archive = self.archive([(name, mode, b"fixture")]); dest = self.root / str(index); dest.mkdir()
                with self.assertRaises((ValueError, FileExistsError)): I.extract(archive, dest)
        self.assertFalse((self.root / "escape").exists())

    def test_changed_and_undeclared_files_refused(self):
        root, pin = self.release()
        member = root / "chrome-headless-shell"
        member.chmod(0o700); member.write_bytes(b"changed bytes"); member.chmod(0o500)
        with self.assertRaises(ValueError): E.verify(root, pin)
        member.chmod(0o700); member.write_bytes(b"inert fixture"); member.chmod(0o500)
        root.chmod(0o700); (root / "extra").write_bytes(b"extra"); (root / "extra").chmod(0o400); root.chmod(0o500)
        with self.assertRaises(ValueError): E.verify(root, pin)

    def test_symlink_inventory_refused(self):
        root, pin = self.release(); root.chmod(0o700); (root / "extra").symlink_to("/tmp"); root.chmod(0o500)
        with self.assertRaises(ValueError): E.verify(root, pin)

    def test_size_bound_before_file_copy(self):
        original = E.MAX_BYTES
        try:
            E.MAX_BYTES = 12
            destination = self.root / "release"; destination.mkdir()
            with self.assertRaises(ValueError): I.extract(self.archive(), destination)
            self.assertFalse((destination / "chrome-headless-shell").exists())
        finally:
            E.MAX_BYTES = original

    def test_installer_deadline_is_restored(self):
        previous = signal.getsignal(signal.SIGALRM)
        with self.assertRaises(TimeoutError):
            with I.install_deadline(.01):
                time.sleep(.1)
        self.assertEqual(signal.getitimer(signal.ITIMER_REAL), (0.0, 0.0))
        self.assertEqual(signal.getsignal(signal.SIGALRM), previous)

    def test_directory_count_checked_before_zip_allocation(self):
        archive = self.archive(); raw = bytearray(archive.read_bytes())
        end = raw.rfind(b"PK\x05\x06")
        struct.pack_into("<H", raw, end + 8, 60000)
        struct.pack_into("<H", raw, end + 10, 60000)
        archive.write_bytes(raw)
        destination = self.root / "bounded"; destination.mkdir()
        with self.assertRaises(ValueError): I.extract(archive, destination)
        self.assertEqual(list(destination.iterdir()), [])

    def test_atomic_directory_publication_and_no_replacement(self):
        root, pin = self.release()
        destination = self.root / "published"
        I.publish_new_directory(root, destination)
        self.assertFalse(root.exists())
        self.assertEqual(E.verify(destination, pin)["files"], 1)
        another = self.root / "another"; another.mkdir(mode=0o500)
        with self.assertRaises(ValueError): I.publish_new_directory(another, destination)
        self.assertEqual(E.verify(destination, pin)["files"], 1)
        empty = self.root / "empty"; empty.mkdir()
        with self.assertRaises(ValueError): I.publish_new_directory(another, empty)
        self.assertTrue(another.exists())

    def test_metadata_exact_fresh_stable_target(self):
        now = datetime.datetime.now(datetime.timezone.utc)
        value = {"timestamp": now.isoformat(), "channels": {"Stable": {"channel": "Stable", "version": "153.0.8010.52",
                 "downloads": {"chrome-headless-shell": [{"platform": "linux64", "url": "https://storage.googleapis.com/chrome-for-testing-public/153.0.8010.52/linux64/chrome-headless-shell-linux64.zip"}]}}}}
        self.assertEqual(I.stable_metadata(json.dumps(value).encode())[0], "153.0.8010.52")
        value["timestamp"] = (now - datetime.timedelta(days=3)).isoformat()
        with self.assertRaises(ValueError): I.stable_metadata(json.dumps(value).encode())
        value["timestamp"] = now.isoformat()
        value["channels"]["Stable"]["downloads"]["chrome-headless-shell"][0]["url"] = "https://localhost/engine.zip"
        with self.assertRaises(ValueError): I.stable_metadata(json.dumps(value).encode())
        with self.assertRaises(ValueError): E.strict_json(b'{"files":{},"files":{}}')


if __name__ == "__main__":
    unittest.main()

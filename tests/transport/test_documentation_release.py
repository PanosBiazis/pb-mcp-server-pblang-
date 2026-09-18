"""Real fixed-closure builds: portable locks, repeatability and no replacement."""
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import tomllib
import unittest

from test_browser_polyglot import helper_path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("documentation_builder", helper_path("build_documentation_release.py"))
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class DocumentationReleaseTests(unittest.TestCase):
    def test_portable_repeatable_closure_and_existing_destination(self):
        with tempfile.TemporaryDirectory(prefix="pb-documentation-package-test-") as temporary:
            root = Path(temporary)
            try:
                first = builder.build(root / "first")
                second = builder.build(root / "second")
                self.assertEqual(first, second)
                release = root / "first"
                manifest = (release / "SHA256.json").read_bytes()
                guard_spec = importlib.util.spec_from_file_location("documentation_verify", release / "transport/documentation_guard.py")
                guard = importlib.util.module_from_spec(guard_spec); guard_spec.loader.exec_module(guard)
                guard.pinned_command(release, first["manifest_sha256"])
                with self.assertRaises(ValueError): guard.pinned_command(release, "0" * 64)
                inventory = json.loads(manifest)
                self.assertEqual(len(inventory), 11)
                self.assertEqual(set(inventory) | {"SHA256.json"},
                                 {p.relative_to(release).as_posix() for p in release.rglob("*") if p.is_file()})
                lock = tomllib.loads((release / "pblang.lock").read_text())
                self.assertEqual(lock["dependencies"]["stdlib"]["path"], "stdlib")
                self.assertNotIn(temporary, (release / "pblang.lock").read_text())
                with self.assertRaises(ValueError): builder.build(release)
                self.assertEqual((release / "SHA256.json").read_bytes(), manifest)
                link = root / "alias"
                link.symlink_to(release, target_is_directory=True)
                with self.assertRaises(ValueError): builder.build(link)
                self.assertEqual((release / "SHA256.json").read_bytes(), manifest)
                for path in release.rglob("*"):
                    self.assertFalse(path.is_symlink())
                    self.assertEqual(path.stat().st_mode & 0o077, 0)
                member = release / "src/documentation_core.sapp"
                member.chmod(0o600); member.write_bytes(member.read_bytes() + b"\n// altered\n")
                with self.assertRaises(ValueError): guard.pinned_command(release, first["manifest_sha256"])
            finally:
                for base, dirs, files in os.walk(root): Path(base).chmod(0o700)


if __name__ == "__main__": unittest.main()

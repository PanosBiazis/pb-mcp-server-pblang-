"""Actual PBLang extraction, inert fixtures and explicit refusal cases."""
import importlib.util
import hashlib
import json
import os
import re
import stat
import contextlib
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
_AUTOMATIC_HELPERS = None


def automatic_helpers():
    global _AUTOMATIC_HELPERS
    if _AUTOMATIC_HELPERS is None:
        temporary = tempfile.TemporaryDirectory(prefix='pb-maintenance-tests-')
        stage = Path(temporary.name); native = stage / 'native'; native.mkdir()
        try:
            subprocess.run([str(ROOT.parent / 'pblang/target/release/pblang'), 'build-polyglot',
                            str(ROOT / 'maintenance/bootstrap.sapp'), '--out-dir', str(native)],
                           cwd=ROOT, env={'PATH': '/usr/bin:/bin'}, capture_output=True, timeout=20, check=True)
            subprocess.run(['/usr/bin/python3', '-I', '-B', str(native / 'bootstrap_unnamed.py'), str(stage / 'helpers')],
                           cwd=ROOT, env={}, capture_output=True, timeout=90, check=True)
        except BaseException:
            temporary.cleanup(); raise
        _AUTOMATIC_HELPERS = temporary
    return str(Path(_AUTOMATIC_HELPERS.name) / 'helpers')


def helper_path(name):
    raw = os.environ.get("PB_MCP_MAINTENANCE_DIR", "")
    if not raw: raw = automatic_helpers()
    root = Path(raw)
    if not root.is_absolute() or root.resolve() != root or root.stat().st_uid != os.getuid() or root.stat().st_mode & 0o077:
        raise ValueError("private generated helper directory required")
    manifest_path = root / "SHA256.json"
    if manifest_path.is_symlink() or manifest_path.stat().st_size > 16384:
        raise ValueError("invalid generated helper manifest")
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("format") != "pb_mcp.maintenance-artifacts.v1" or manifest.get("foreign_code_executed") is not False:
        raise ValueError("unsupported generated helper manifest")
    files = manifest["files"]
    if type(files) is not dict or len(files) != 18 or name not in files:
        raise ValueError("unexpected generated helper inventory")
    for relative, digest in files.items():
        if not re.fullmatch(r"[a-z_]+\.py", relative): raise ValueError("invalid helper artifact name")
        path = root / relative; info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077 or info.st_size > 262144:
            raise ValueError("invalid helper artifact")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest: raise ValueError("helper artifact digest mismatch")
    return root / name


spec = importlib.util.spec_from_file_location('polyglot_builder', helper_path('build_browser_release.py'))
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)


_GENERATED = None


def generated_transport():
    """One private generated artifact tree shared by this test process."""
    global _GENERATED
    if _GENERATED is None:
        temporary = tempfile.TemporaryDirectory(prefix="pb-transport-artifacts-")
        root = Path(temporary.name); code = {}
        try:
            for profile in ("browser", "documentation", "desktop"):
                for name, source in B.extract_boundaries(profile=profile).items():
                    if name in code and code[name] != source: raise ValueError("shared boundary mismatch")
                    code[name] = source
            for name, source in code.items():
                path = root / (name + ".py"); path.write_text(source); path.chmod(0o400)
        except BaseException:
            temporary.cleanup(); raise
        _GENERATED = temporary
    return Path(_GENERATED.name)


class BrowserPolyglotTests(unittest.TestCase):
    def test_maintenance_bootstrap_and_output_preservation(self):
        with tempfile.TemporaryDirectory(prefix='pb-maintenance-contract-') as temporary:
            stage = Path(temporary); native = stage / 'native'; native.mkdir()
            subprocess.run([str(ROOT.parent / 'pblang/target/release/pblang'), 'build-polyglot',
                            str(ROOT / 'maintenance/bootstrap.sapp'), '--out-dir', str(native)],
                           env={'PATH': '/usr/bin:/bin'}, capture_output=True, timeout=20, check=True)
            spec = importlib.util.spec_from_file_location('maintenance_bootstrap', native / 'bootstrap_unnamed.py')
            bootstrap = importlib.util.module_from_spec(spec); spec.loader.exec_module(bootstrap)
            with contextlib.chdir(ROOT):
                output = stage / 'output'; result = bootstrap.prepare(output, True)
                self.assertEqual(result['files'], 18)
                self.assertFalse(result['foreign_code_executed'])
                original = (output / 'SHA256.json').read_bytes()
                self.assertEqual(original, (helper_path('build_browser_release.py').parent / 'SHA256.json').read_bytes())
                with self.assertRaises(ValueError): bootstrap.prepare(output)
                alias = stage / 'alias'; alias.symlink_to(output, target_is_directory=True)
                with self.assertRaises(ValueError): bootstrap.prepare(alias)
                self.assertEqual(original, (output / 'SHA256.json').read_bytes())
                fixture = stage / 'source'; fixture.mkdir()
                linked = fixture / 'linked.sapp'; linked.symlink_to(ROOT / 'tools/build_browser_release.sapp')
                with self.assertRaises(OSError): bootstrap.read_source(linked, 262144)
                fifo = fixture / 'pipe.sapp'; os.mkfifo(fifo)
                with self.assertRaises(ValueError): bootstrap.read_source(fifo, 262144)
                large = fixture / 'large.sapp'; large.write_bytes(b'x' * 33)
                with self.assertRaises(ValueError): bootstrap.read_source(large, 32)

    def test_maintenance_artifact_tampering_is_refused(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory(prefix='pb-helper-admission-') as temporary:
            root = Path(temporary) / 'artifacts'
            shutil.copytree(helper_path('build_browser_release.py').parent, root)
            root.chmod(0o700)
            with patch.dict(os.environ, {'PB_MCP_MAINTENANCE_DIR': str(root)}):
                member = helper_path('build_browser_release.py')
                member.write_text(member.read_text() + '\n# changed\n')
                with self.assertRaises(ValueError): helper_path('build_browser_release.py')
                member.unlink(); member.symlink_to(ROOT / 'tools/build_browser_release.sapp')
                with self.assertRaises(ValueError): helper_path('build_browser_release.py')

    def test_native_pblang_accepts_each_boundary_source(self):
        # Native masking and the self-hosted extractor are separate parsers.
        # In particular, the retained native masker does not skip Python #
        # comments before interpreting quotes inside a foreign block.
        for source in sorted((ROOT / 'transport').glob('*.sapp')):
            subprocess.run([str(ROOT.parent / 'pblang/target/release/pblang'), 'lint', str(source)],
                           capture_output=True, timeout=20, check=True)

    def test_reviewed_boundaries_are_valid_python_artifacts(self):
        sources = B.extract_boundaries()
        self.assertEqual(set(sources), set(B.BOUNDARIES))
        for name, code in sources.items():
            self.assertFalse((ROOT / 'transport' / (name + '.py')).exists())
            compile(code, name + '.py', 'exec')  # Syntax only; never import bootstrap.

    def test_explicit_profiles_and_native_abi(self):
        self.assertEqual(set(B.PROFILES), {"browser", "documentation", "offline", "desktop", "desktop_abi"})
        with self.assertRaises(ValueError): B.extract_boundaries(profile="unrestricted")
        for profile, names in B.PROFILES.items():
            code = B.extract_boundaries(profile=profile)
            self.assertEqual(set(code), set(names))
            if profile != "desktop_abi":
                for name, source in code.items(): compile(source, name + ".py", "exec")
            else:
                self.assertFalse((ROOT / 'transport/operator_gtk_abi.c').exists())
                subprocess.run(['/usr/bin/cc', '-x', 'c', '-fsyntax-only', '-Wall', '-Wextra', '-Werror', '-'],
                               input=code['operator_gtk_abi'].encode(), capture_output=True, timeout=10, check=True)

    def test_inert_extraction_and_invalid_source_refusal(self):
        with tempfile.TemporaryDirectory(prefix='pb-polyglot-test-') as temporary:
            products = Path(temporary)
            (products / 'pblang').symlink_to(ROOT.parent / 'pblang', target_is_directory=True)
            project = products / 'pb-mcp-server'; (project / 'src').mkdir(parents=True)
            (project / 'transport').mkdir()
            shutil.copy2(ROOT / 'src/transport_polyglot.sapp', project / 'src/transport_polyglot.sapp')
            code = 'raise RuntimeError("foreign source must not execute during extraction")\n'
            valid = 'let boundary_language="python";\n@python {\n' + code + '}\n'
            for name in B.BOUNDARIES: (project / 'transport' / (name + '.sapp')).write_text(valid)
            self.assertEqual(B.extract_boundaries(products), dict.fromkeys(B.BOUNDARIES, code))
            selected = project / 'transport/browser_scope.sapp'
            for malformed in (valid.replace('@python', '@ruby'), valid + '@python {\npass\n}\n',
                              'let x=1;\n@python {\npass\n'):
                selected.write_text(malformed)
                with self.assertRaises(subprocess.CalledProcessError): B.extract_boundaries(products)
            selected.write_text('x' * 262145)
            with self.assertRaises(ValueError): B.extract_boundaries(products)
            selected.unlink(); selected.symlink_to(project / 'transport/browser_guard.sapp')
            with self.assertRaises(ValueError): B.extract_boundaries(products)


if __name__ == '__main__': unittest.main()

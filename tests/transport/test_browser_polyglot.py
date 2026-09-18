"""Actual PBLang extraction, inert fixtures and explicit refusal cases."""
import importlib.util
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('polyglot_builder', ROOT / 'tools/build_browser_release.py')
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

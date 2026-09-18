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


class BrowserPolyglotTests(unittest.TestCase):
    def test_reviewed_boundaries_are_valid_python_artifacts(self):
        sources = B.extract_boundaries()
        self.assertEqual(set(sources), set(B.BOUNDARIES))
        for name, code in sources.items():
            self.assertFalse((ROOT / 'transport' / (name + '.py')).exists())
            compile(code, name + '.py', 'exec')  # Syntax only; never import bootstrap.

    def test_inert_extraction_and_invalid_source_refusal(self):
        with tempfile.TemporaryDirectory(prefix='pb-polyglot-test-') as temporary:
            products = Path(temporary)
            (products / 'pblang').symlink_to(ROOT.parent / 'pblang', target_is_directory=True)
            project = products / 'pb-mcp-server'; (project / 'src').mkdir(parents=True)
            (project / 'transport').mkdir()
            shutil.copy2(ROOT / 'src/browser_polyglot.sapp', project / 'src/browser_polyglot.sapp')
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

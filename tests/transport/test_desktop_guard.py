"""Boundary tests supplement the real PBLang/process integration supervisor."""
import importlib.util
from test_browser_polyglot import generated_transport
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("desktop_guard", generated_transport() / "desktop_guard.py")
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


class BoundaryTests(unittest.TestCase):
    def test_fragmented_unicode_and_crlf(self):
        reader = guard.Lines(32)
        self.assertEqual(reader.feed(b'{"x":"\xce', 1), [])
        self.assertEqual(reader.feed(b'\xb1"}\r\n{}\nlast', 2), [b'{"x":"\xce\xb1"}\r', b'{}'])
        self.assertEqual(reader.pending, b'last')
        self.assertEqual(reader.started, 2)

    def test_quota_before_allocation_and_slow_frame_deadline(self):
        reader = guard.Lines(8)
        reader.feed(b'1234', 1)
        reader.feed(b'5678', 4)
        self.assertEqual(reader.started, 1)
        with self.assertRaises(guard.GuardError): reader.feed(b'9', 5)
        self.assertEqual(reader.pending, b'12345678')
        self.assertEqual(reader.feed(b'\n', 6), [b'12345678'])
        self.assertIsNone(reader.started)

    def test_strict_json_and_identifier_identity(self):
        for value in [b'{"id":1,"id":2}', b'NaN', b'Infinity', b'1e999', b'"\xff"']:
            with self.assertRaises((ValueError, UnicodeError, guard.GuardError)): guard.decode(value)
        for value in [None, True, False, 1.5, float('inf'), float('nan'), 2**53, 10**1000, 'x'*129]:
            self.assertIsNone(guard.id_key(value))
        self.assertEqual(guard.id_key(1), guard.id_key(1.0))
        self.assertNotEqual(guard.id_key(1), guard.id_key('1'))


if __name__ == "__main__": unittest.main()

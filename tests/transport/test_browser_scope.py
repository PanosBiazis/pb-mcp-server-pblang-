"""Exact CDP admission policy tests; no browser is launched."""
import importlib.util
from pathlib import Path
import time
import threading
from unittest.mock import Mock, patch
import tempfile
import unittest
import types

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("browser_polyglot_builder", ROOT / "tools/build_browser_release.py")
builder = importlib.util.module_from_spec(spec); spec.loader.exec_module(builder)
S = types.ModuleType("browser_scope"); S.__file__ = str(ROOT / "transport/browser_scope.py")
exec(compile(builder.extract_boundaries()["browser_scope"], S.__file__, "exec"), S.__dict__)


class BrowserPolicyTests(unittest.TestCase):
    def test_strict_arguments(self):
        for args in (None, {}, {"html": "x", "url": "https://localhost"}, {"html": "x", "width": True},
                     {"html": "x", "width": 1}, {"html": "x", "height": 1081}, {"html": "x", "javascript": 1}, {"html": "x", "screenshot": 1},
                     {"html": "β" * 131073}):
            with self.assertRaises(ValueError): S.arguments(args)
        self.assertEqual(S.arguments({"html": "x"})["javascript"], False)
        self.assertEqual(S.arguments({"html": "x", "width": 640.0})["width"], 640)

    def test_equality_rejects_boolean_numeric_coercion(self):
        self.assertTrue(S.same_json({"width": 640.0}, {"width": 640}))
        self.assertFalse(S.same_json({"deviceScaleFactor": True}, {"deviceScaleFactor": 1}))
        self.assertFalse(S.same_json({"mobile": 0}, {"mobile": False}))
        self.assertFalse(S.same_json({"mobile": False, "extra": 1}, {"mobile": False}))

    def fake(self):
        scope = S.BrowserScope(ROOT, "/unused", "fixture", {"html": "<p>fixture</p>"}, time.monotonic() + 3)
        scope.started = 0; scope.sent = None
        def start(): scope.started += 1
        scope.start = start
        scope.send = lambda msg: setattr(scope, "sent", msg)
        scope.containment = lambda: None
        def response():
            method = scope.sent["method"]
            result = {"Browser.getVersion": {"protocolVersion": "1.3", "product": "HeadlessChrome/fixture"},
                      "Target.createTarget": {"targetId": "owned"}, "Target.attachToTarget": {"sessionId": "session"},
                      "Page.getFrameTree": {"frameTree": {"frame": {"id": "frame"}}},
                      "Target.closeTarget": {"success": True}}.get(method, {})
            out = {"id": scope.step, "result": result}
            if "sessionId" in scope.sent: out["sessionId"] = scope.sent["sessionId"]
            return out
        scope.receive = response
        return scope

    def test_unknown_or_out_of_order_command_never_starts(self):
        for command in ({"method": "Runtime.evaluate", "params": {"expression": "x"}},
                        {"method": "Target.createTarget", "params": {"url": "about:blank"}},
                        {"method": "Browser.getVersion", "params": {}, "sessionId": "foreign"},
                        {"method": "Browser.getVersion", "params": {"extra": True}}):
            scope = self.fake()
            with self.assertRaises(ValueError): scope.exchange(command, 1)
            self.assertEqual(scope.started, 0)

    def test_target_binding_and_early_close(self):
        scope = self.fake(); scope.exchange({"method": "Browser.getVersion", "params": {}}, 1)
        with self.assertRaises(ValueError): scope.exchange({"method": "Target.createTarget", "params": {"url": "https://localhost"}}, 2)
        scope.exchange({"method": "Target.createTarget", "params": {"url": "about:blank"}}, 2)
        with self.assertRaises(ValueError): scope.exchange({"method": "Target.closeTarget", "params": {"targetId": "foreign"}}, 3)
        scope.exchange({"method": "Target.closeTarget", "params": {"targetId": "owned"}}, 3)
        self.assertTrue(scope.closed)
        with self.assertRaises(ValueError): scope.exchange({"method": "Browser.getVersion", "params": {}}, 4)

    def test_session_and_content_cannot_be_substituted(self):
        scope = self.fake()
        commands = [({"method": "Browser.getVersion", "params": {}}, 1),
                    ({"method": "Target.createTarget", "params": {"url": "about:blank"}}, 2),
                    ({"method": "Target.attachToTarget", "params": {"targetId": "owned", "flatten": True}}, 3),
                    ({"method": "Emulation.setDeviceMetricsOverride", "sessionId": "session", "params": {"width": 1024, "height": 768, "deviceScaleFactor": 1, "mobile": False}}, 4),
                    ({"method": "Emulation.setScriptExecutionDisabled", "sessionId": "session", "params": {"value": True}}, 5),
                    ({"method": "Performance.enable", "sessionId": "session", "params": {}}, 6),
                    ({"method": "Page.getFrameTree", "sessionId": "session", "params": {}}, 7)]
        for command, seq in commands: scope.exchange(command, seq)
        for command in ({"method": "Page.setDocumentContent", "sessionId": "session", "params": {"frameId": "frame", "html": "changed"}},
                        {"method": "Page.setDocumentContent", "sessionId": "foreign", "params": {"frameId": "frame", "html": "<p>fixture</p>"}}):
            with self.assertRaises(ValueError): scope.exchange(command, 8)

    def test_response_id_and_version_mismatch(self):
        scope = self.fake(); scope.receive = lambda: {"id": True, "result": {}}
        with self.assertRaises(ValueError): scope.exchange({"method": "Browser.getVersion", "params": {}}, 1)
        scope = self.fake(); scope.receive = lambda: {"id": 1, "result": {"protocolVersion": "1.3", "product": "HeadlessChrome/other"}}
        with self.assertRaises(ValueError): scope.exchange({"method": "Browser.getVersion", "params": {}}, 1)

    def test_malformed_frame_tree_is_a_controlled_failure(self):
        for result in ({"frameTree": None}, {"frameTree": []}, {"frameTree": {"frame": None}}, {"frameTree": {"frame": {"id": []}}}):
            scope = self.fake(); scope.step = 6; scope.session = "session"
            scope.receive = lambda: {"id": 7, "sessionId": "session", "result": result}
            with self.assertRaises(ValueError):
                scope.exchange({"method": "Page.getFrameTree", "params": {}, "sessionId": "session"}, 7)

    def test_stop_is_serialized_and_idempotent(self):
        scope = self.fake(); calls = []
        def cleanup():
            calls.append(1); time.sleep(.02)
        scope._stop = cleanup
        threads = [threading.Thread(target=scope.stop) for _ in range(4)]
        for thread in threads: thread.start()
        for thread in threads: thread.join(1)
        self.assertEqual(calls, [1]); self.assertTrue(scope.stopped)

    def test_inactive_unit_with_populated_group_is_not_clean(self):
        scope = self.fake(); scope.process = Mock(); scope.process.poll.return_value = 0
        with tempfile.TemporaryDirectory() as temporary:
            scope.cgroup = Path(temporary)
            (scope.cgroup / "cgroup.events").write_text("populated 1\nfrozen 0\n")
            with patch.object(S.subprocess, "run", return_value=Mock(returncode=3)), patch.object(S.time, "monotonic", side_effect=[0, 3]):
                with self.assertRaisesRegex(ValueError, "still active"): scope.stop()
            self.assertFalse(scope.stopped)
            (scope.cgroup / "cgroup.events").write_text("populated 0\nfrozen 0\n")
            with patch.object(S.subprocess, "run", return_value=Mock(returncode=3)): scope.stop()
            self.assertTrue(scope.stopped)

    def test_screenshot_requires_explicit_grant_and_exact_viewport(self):
        command = {"method": "Page.captureScreenshot", "params": {"format": "png", "fromSurface": True,
                   "captureBeyondViewport": False, "clip": {"x": 0, "y": 0, "width": 1024, "height": 768, "scale": 1}}, "sessionId": "session"}
        scope = self.fake(); scope.step = 10; scope.session = "session"
        with self.assertRaises(ValueError): scope.exchange(command, 11)
        self.assertEqual(scope.started, 0)
        scope.args["screenshot"] = True
        scope.methods = S.METHODS[:-1] + ["Page.captureScreenshot"] + S.METHODS[-1:]
        for params in (dict(command["params"], captureBeyondViewport=True), dict(command["params"], format="jpeg"),
                       dict(command["params"], clip={"x": 0, "y": 0, "width": 1920, "height": 1080, "scale": 1})):
            with self.assertRaises(ValueError): scope.exchange(dict(command, params=params), 11)
        scope.exchange(command, 11)
        self.assertEqual(scope.step, 11)
        with self.assertRaises(ValueError): scope.exchange(command, 12)


if __name__ == "__main__": unittest.main()

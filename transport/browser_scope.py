"""Owned browser scope, bounded CDP channel and exact inspection command policy."""
import importlib.util
import json
import os
from pathlib import Path
import resource
import select
import subprocess
import threading
import time
import uuid

spec = importlib.util.spec_from_file_location("browser_json", Path(__file__).with_name("stdio_guard.py"))
G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
LIMIT = 4 * 1024 * 1024
METHODS = ["Browser.getVersion", "Target.createTarget", "Target.attachToTarget", "Emulation.setDeviceMetricsOverride",
    "Emulation.setScriptExecutionDisabled", "Performance.enable", "Page.getFrameTree", "Page.setDocumentContent",
    "Accessibility.getFullAXTree", "Performance.getMetrics", "Target.closeTarget"]


def arguments(value):
    if type(value) is not dict or not set(value) <= {"html", "width", "height", "javascript"}:
        raise ValueError("invalid browser arguments")
    if type(value.get("html")) is not str or len(value["html"].encode("utf-8")) > 262144:
        raise ValueError("invalid browser HTML")
    out = {"html": value["html"], "width": value.get("width", 1024), "height": value.get("height", 768),
           "javascript": value.get("javascript", False)}
    for name, upper in (("width", 1920), ("height", 1080)):
        number = out[name]
        if type(number) not in (int, float) or not 32 <= number <= upper or int(number) != number:
            raise ValueError("invalid browser dimension")
    if type(out["javascript"]) is not bool:
        raise ValueError("invalid browser script permission")
    return out


def same_json(actual, expected):
    if type(expected) is dict:
        return type(actual) is dict and set(actual) == set(expected) and all(same_json(actual[key], value) for key, value in expected.items())
    if type(expected) in (int, float):
        return type(actual) in (int, float) and actual == expected
    return type(actual) is type(expected) and actual == expected


class BrowserScope:
    def __init__(self, root, engine, version, args, deadline):
        self.root = Path(root); self.engine = Path(engine); self.version = version
        self.args = arguments(args); self.deadline = deadline
        self.unit = "pb-mcp-browser-" + uuid.uuid4().hex
        self.env = {"PATH": "/usr/bin:/bin", "XDG_RUNTIME_DIR": "/run/user/" + str(os.getuid())}
        self.process = None; self.cancelled = False; self.lock = threading.Lock()
        self.stop_lock = threading.Lock(); self.stopped = False; self.cgroup = None
        self.pending = bytearray(); self.received = 0; self.events = 0
        self.step = 0; self.target = None; self.session = None; self.frame = None; self.closed = False

    def start(self):
        with self.lock:
            if self.cancelled:
                raise ValueError("browser cancelled")
            if self.process is not None:
                return
            self.process = subprocess.Popen(["/usr/bin/python3", "-I", "-B", str(self.root / "transport/browser_frontend.py"),
                str(os.getpid()), str(self.engine), self.unit], env=self.env, stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True)
            os.set_blocking(self.process.stdin.fileno(), False)
            os.set_blocking(self.process.stdout.fileno(), False)

    def stop(self):
        with self.stop_lock:
            if self.stopped:
                return
            self._stop()
            self.stopped = True

    def _stop(self):
        with self.lock:
            self.cancelled = True
            process = self.process
        if process is None:
            return
        # Kill admission frontend first to prevent creating a scope after Stop.
        if process.poll() is None:
            try:
                process.kill()
            except ProcessLookupError:
                pass
        process.wait(timeout=2)
        subprocess.run(["/usr/bin/systemctl", "--user", "kill", "--signal=KILL", "--kill-whom=all", self.unit + ".scope"],
                       env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3)
        # Before containment admission finishes, recover the owned cgroup from
        # systemd. Later, keep the observed path even when the unit is collected.
        if self.cgroup is None:
            metadata = subprocess.run(["/usr/bin/systemctl", "--user", "show", self.unit + ".scope", "--property=ControlGroup", "--value"],
                                      env=self.env, capture_output=True, timeout=2)
            if len(metadata.stdout) > 4096:
                raise ValueError("browser cleanup metadata bound")
            group = metadata.stdout.decode().strip()
            if group:
                self.cgroup = self.group_path(group)
        until = time.monotonic() + 2
        while True:
            state = subprocess.run(["/usr/bin/systemctl", "--user", "is-active", "--quiet", self.unit + ".scope"],
                                   env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2)
            empty = True
            if self.cgroup is not None:
                try:
                    events = (self.cgroup / "cgroup.events").read_text()
                    empty = "populated 0" in events.splitlines()
                except FileNotFoundError:
                    pass
            if state.returncode in (3, 4) and empty:
                break
            if time.monotonic() >= until:
                raise ValueError("browser scope still active")
            time.sleep(.02)

    def group_path(self, group):
        if not group.startswith("/") or ".." in group.split("/") or not group.endswith("/" + self.unit + ".scope"):
            raise ValueError("browser scope identity mismatch")
        return Path("/sys/fs/cgroup") / group.lstrip("/")

    def dispose(self):
        try:
            self.stop()
        finally:
            if self.process is not None:
                self.process.stdin.close(); self.process.stdout.close()

    def send(self, message):
        raw = json.dumps(message, ensure_ascii=True, separators=(",", ":")).encode() + bytes([0])
        if len(raw) > LIMIT:
            raise ValueError("browser command bound")
        view = memoryview(raw)
        while view:
            remaining = self.deadline - time.monotonic()
            if self.cancelled or remaining <= 0 or not select.select([], [self.process.stdin], [], remaining)[1]:
                raise TimeoutError("browser write deadline")
            try:
                count = os.write(self.process.stdin.fileno(), view[:65536])
            except BlockingIOError:
                continue
            if count <= 0:
                raise OSError("browser input closed")
            view = view[count:]

    def receive(self):
        while True:
            end = self.pending.find(0)
            if end >= 0:
                raw = bytes(self.pending[:end]); del self.pending[:end + 1]
                return G.decode(raw)
            remaining = self.deadline - time.monotonic()
            if self.cancelled or remaining <= 0 or not select.select([self.process.stdout], [], [], remaining)[0]:
                raise TimeoutError("browser response deadline")
            try:
                chunk = os.read(self.process.stdout.fileno(), min(65536, LIMIT + 1 - len(self.pending)))
            except BlockingIOError:
                continue
            if not chunk:
                raise OSError("browser output closed")
            self.received += len(chunk); self.pending.extend(chunk)
            if len(self.pending) > LIMIT or self.received > 8 * LIMIT:
                raise ValueError("browser response bound")

    def containment(self):
        output = subprocess.run(["/usr/bin/systemctl", "--user", "show", self.unit + ".scope", "--property=MemoryMax",
            "--property=MemorySwapMax", "--property=TasksMax", "--property=CPUQuotaPerSecUSec", "--property=ControlGroup",
            "--property=RuntimeMaxUSec"], env=self.env, capture_output=True, timeout=3, check=True).stdout
        if len(output) > 4096:
            raise ValueError("browser scope metadata bound")
        values = dict(line.split("=", 1) for line in output.decode().splitlines() if "=" in line)
        if any(values.get(key) != value for key, value in {"MemoryMax": "805306368", "MemorySwapMax": "0",
                "TasksMax": "256", "CPUQuotaPerSecUSec": "1s", "RuntimeMaxUSec": "25s"}.items()):
            raise ValueError("browser scope limits unavailable")
        group = values.get("ControlGroup", "")
        cgroup = self.group_path(group)
        self.cgroup = cgroup
        if (cgroup / "memory.max").read_text().strip() != "805306368" or (cgroup / "memory.swap.max").read_text().strip() != "0":
            raise ValueError("browser memory limits unavailable")
        host_net = os.readlink("/proc/self/ns/net"); host_mount = os.readlink("/proc/self/ns/mnt"); found = 0
        for pid in (cgroup / "cgroup.procs").read_text().split():
            try:
                proc = Path("/proc") / pid
                if Path(os.readlink(proc / "exe")).name != "chrome-headless-shell":
                    continue
                if os.readlink(proc / "ns/net") == host_net or os.readlink(proc / "ns/mnt") == host_mount:
                    raise ValueError("browser namespace isolation unavailable")
                if resource.prlimit(int(pid), resource.RLIMIT_CORE) != (0, 0):
                    raise ValueError("browser core dumps enabled")
                found += 1
            except FileNotFoundError:
                continue
        if not found:
            raise ValueError("isolated browser not observed")

    def exchange(self, command, seq):
        if type(command) is not dict or type(seq) not in (int, float) or seq != self.step + 1 or self.closed:
            raise ValueError("invalid browser command sequence")
        method = command.get("method")
        closing = method == "Target.closeTarget" and self.target is not None
        if self.step >= len(METHODS) or (method != METHODS[self.step] and not closing):
            raise ValueError("browser command order mismatch")
        params = {"Browser.getVersion": {}, "Target.createTarget": {"url": "about:blank"},
            "Target.attachToTarget": {"targetId": self.target, "flatten": True},
            "Emulation.setDeviceMetricsOverride": {"width": self.args["width"], "height": self.args["height"], "deviceScaleFactor": 1, "mobile": False},
            "Emulation.setScriptExecutionDisabled": {"value": not self.args["javascript"]}, "Performance.enable": {},
            "Page.getFrameTree": {}, "Page.setDocumentContent": {"frameId": self.frame, "html": self.args["html"]},
            "Accessibility.getFullAXTree": {}, "Performance.getMetrics": {}, "Target.closeTarget": {"targetId": self.target}}[method]
        expected = {"method": method, "params": params}
        if method not in METHODS[:3] and method != "Target.closeTarget":
            expected["sessionId"] = self.session
        if not same_json(command, expected):
            raise ValueError("browser command arguments mismatch")
        self.start(); self.step += 1
        sent = dict(command, id=self.step); self.send(sent)
        while True:
            response = self.receive()
            if type(response) is not dict:
                raise ValueError("invalid browser response")
            if "id" in response:
                if type(response["id"]) is not int or response["id"] != self.step or "error" in response or type(response.get("result")) is not dict:
                    raise ValueError("browser response mismatch")
                if response.get("sessionId") != expected.get("sessionId"):
                    raise ValueError("browser response session mismatch")
                result = response["result"]; break
            self.events += 1
            if self.events > 1024 or type(response.get("method")) is not str:
                raise ValueError("browser event bound")
        def identifier(value):
            if type(value) is not str or not 1 <= len(value) <= 128:
                raise ValueError("invalid browser returned identifier")
            return value
        if method == "Browser.getVersion":
            if result.get("protocolVersion") != "1.3" or result.get("product") != "HeadlessChrome/" + self.version:
                raise ValueError("browser runtime version mismatch")
            self.containment()
        elif method == "Target.createTarget":
            self.target = identifier(result.get("targetId"))
        elif method == "Target.attachToTarget":
            self.session = identifier(result.get("sessionId"))
        elif method == "Page.getFrameTree":
            tree = result.get("frameTree")
            if type(tree) is not dict or type(tree.get("frame")) is not dict:
                raise ValueError("invalid browser frame tree")
            self.frame = identifier(tree["frame"].get("id"))
        elif closing:
            if result.get("success") is not True:
                raise ValueError("browser target close failed")
            self.closed = True
        return result

"""Explicit Linux acceptance of test-owned HTML only; not an MCP launcher.

Use a locally reviewed Chrome Headless Shell directory. No profile is installed,
no host browser is attached, and the browser has no network namespace route.
"""
import argparse
import json
import os
from pathlib import Path
import select
import resource
import shutil
import subprocess
import tempfile
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 4 * 1024 * 1024
DENIALS = ["--deny-exec", "--deny-ffi", "--deny-net", "--deny-fs", "--deny-http", "--deny-sqlite",
           "--deny-spawn", "--deny-gfx", "--deny-env", "--allow-import"]
METHODS = {"Browser.getVersion", "Target.createTarget", "Target.attachToTarget", "Emulation.setDeviceMetricsOverride",
           "Emulation.setScriptExecutionDisabled", "Performance.enable", "Page.getFrameTree", "Page.setDocumentContent",
           "Accessibility.getFullAXTree", "Performance.getMetrics", "Target.closeTarget"}


class Pipe:
    def __init__(self, stream, delimiter):
        self.stream = stream
        self.delimiter = delimiter
        self.pending = bytearray()

    def read(self, deadline):
        while True:
            end = self.pending.find(self.delimiter)
            if end >= 0:
                raw = bytes(self.pending[:end]); del self.pending[:end + 1]
                return json.loads(raw)
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not select.select([self.stream], [], [], remaining)[0]:
                raise TimeoutError("owned browser fixture deadline")
            chunk = os.read(self.stream.fileno(), min(65536, LIMIT + 1 - len(self.pending)))
            if not chunk:
                raise ValueError("owned browser fixture pipe closed")
            self.pending.extend(chunk)
            if len(self.pending) > LIMIT:
                raise ValueError("owned browser fixture output bound")


def run_case(stage, binary, engine, mode):
    unit = "pb-mcp-browser-test-" + uuid.uuid4().hex
    env = {"PATH": "/usr/bin:/bin", "XDG_RUNTIME_DIR": "/run/user/" + str(os.getuid())}
    # The browser speaks CDP on descriptors 3/4. Bubblewrap carries only normal
    # stdio into this bootstrap, which duplicates them and execs the fixed binary.
    bootstrap = ("import os;os.dup2(0,3);os.dup2(1,4);fd=os.open('/dev/null',os.O_RDWR);"
                 "os.dup2(fd,0);os.dup2(fd,1);os.execv('/app/chrome-headless-shell',"
                 "['/app/chrome-headless-shell','--remote-debugging-pipe','--disable-gpu',"
                 "'--no-first-run','--user-data-dir=/tmp/profile'])")
    command = ["/usr/bin/prlimit", "--core=0", "--nofile=1024", "--", "/usr/bin/systemd-run", "--user", "--scope", "--collect", "--quiet", "--unit=" + unit,
               "-p", "MemoryMax=805306368", "-p", "MemorySwapMax=0", "-p", "TasksMax=256", "-p", "CPUQuota=100%",
               "/usr/bin/bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--cap-drop", "ALL",
               "--ro-bind", "/usr", "/usr", "--ro-bind", "/lib", "/lib", "--ro-bind", "/lib64", "/lib64",
               "--ro-bind", str(engine), "/app", "--ro-bind", "/etc/fonts", "/etc/fonts",
               "--proc", "/proc", "--dev", "/dev", "--size", "134217728", "--tmpfs", "/tmp",
               "--clearenv", "--setenv", "HOME", "/tmp", "--", "/usr/bin/python3", "-I", "-B", "-c", bootstrap]
    browser = None; worker = None; start = time.perf_counter()
    try:
        browser = subprocess.Popen(command, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        worker = subprocess.Popen(["/usr/bin/prlimit", "--as=536870912", "--core=0", "--", str(binary),
            "run", "tests/integration/browser_inspection_fixture.sapp", *DENIALS], cwd=stage, env={},
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        worker.stdin.write(mode.encode() + b"\n"); worker.stdin.flush()
        worker_pipe = Pipe(worker.stdout, b"\n"); browser_pipe = Pipe(browser.stdout, bytes([0]))
        deadline = time.monotonic() + (4 if mode == "scripts-infinite" else 20)
        calls = 0; events = 0; containment = False
        while True:
            frame = worker_pipe.read(deadline)
            if frame.get("kind") == "result":
                result = frame["result"]
                assert result["target_closed"] and not result["form_values_returned"]
                assert "PRIVATE_FORM_VALUE" not in json.dumps(result)
                names = [node["name"] for node in result["nodes"] if node["role"] == "button"]
                expected = "After script" if mode == "scripts-enabled" else "Before script"
                assert names == [expected], names
                worker.stdin.close(); worker.stdin = None
                worker.wait(timeout=3)
                assert worker.returncode == 0
                return {"ok": True, "mode": mode, "cdp_commands": calls, "tree_nodes": len(result["nodes"]),
                        "metrics": result["metrics"], "browser_product": result["browser_product"],
                        "elapsed_seconds": time.perf_counter() - start, "containment_verified": containment}
            assert frame.get("kind") == "cdp" and type(frame.get("id")) in (int, float)
            command = frame["command"]; calls += 1
            assert calls <= 11 and command["method"] in METHODS
            command["id"] = frame["id"]
            browser.stdin.write(json.dumps(command).encode() + bytes([0])); browser.stdin.flush()
            while True:
                reply = browser_pipe.read(deadline)
                if reply.get("id") == frame["id"]:
                    assert "error" not in reply
                    if calls == 1:
                        checked = subprocess.run(["/usr/bin/systemctl", "--user", "show", unit + ".scope",
                            "--property=MemoryMax", "--property=MemorySwapMax", "--property=TasksMax",
                            "--property=CPUQuotaPerSecUSec", "--property=ControlGroup"], env=env,
                            capture_output=True, text=True, check=True, timeout=3)
                        properties = dict(line.split("=", 1) for line in checked.stdout.splitlines() if "=" in line)
                        assert properties["MemoryMax"] == "805306368" and properties["MemorySwapMax"] == "0"
                        assert properties["TasksMax"] == "256" and properties["CPUQuotaPerSecUSec"] == "1s"
                        cgroup = Path("/sys/fs/cgroup") / properties["ControlGroup"].lstrip("/")
                        assert (cgroup / "memory.max").read_text().strip() == "805306368"
                        assert (cgroup / "memory.swap.max").read_text().strip() == "0"
                        host_net = os.readlink("/proc/self/ns/net"); host_mount = os.readlink("/proc/self/ns/mnt")
                        isolated = 0
                        for pid in (cgroup / "cgroup.procs").read_text().split():
                            try:
                                if Path(os.readlink("/proc/" + pid + "/exe")).name != "chrome-headless-shell":
                                    continue
                                assert os.readlink("/proc/" + pid + "/ns/net") != host_net
                                assert os.readlink("/proc/" + pid + "/ns/mnt") != host_mount
                                assert resource.prlimit(int(pid), resource.RLIMIT_CORE) == (0, 0)
                                isolated += 1
                            except FileNotFoundError:
                                continue
                        assert isolated > 0
                        containment = True
                    worker.stdin.write(json.dumps({"id": frame["id"], "ok": True, "result": reply["result"]}).encode() + b"\n")
                    worker.stdin.flush(); break
                events += 1
                if events > 1024:
                    raise ValueError("owned browser fixture event bound")
    except TimeoutError:
        if mode != "scripts-infinite" or not containment or calls < 8:
            raise
        return {"ok": True, "mode": mode, "expected_timeout": True, "cdp_commands": calls,
                "containment_verified": containment, "elapsed_seconds": time.perf_counter() - start}
    finally:
        # Stop only the random unit created by this invocation, including the
        # browser's renderers/zygotes. Never find or terminate another browser.
        try:
            subprocess.run(["/usr/bin/systemctl", "--user", "stop", unit + ".scope"], env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3)
        except subprocess.TimeoutExpired:
            subprocess.run(["/usr/bin/systemctl", "--user", "kill", "--signal=KILL", "--kill-whom=all", unit + ".scope"],
                           env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3)
        finally:
            for process in (worker, browser):
                if process is None:
                    continue
                if process.poll() is None:
                    process.kill()
                process.communicate(timeout=5)
        active = subprocess.run(["/usr/bin/systemctl", "--user", "is-active", "--quiet", unit + ".scope"],
                                env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
        if active.returncode == 0:
            raise ValueError("owned browser scope remained active")


def verify(engine):
    engine = Path(engine).absolute()
    if engine.is_symlink() or not (engine / "chrome-headless-shell").is_file():
        raise ValueError("reviewed local Chrome Headless Shell directory required")
    binary = ROOT.parent / "pblang/target/release/pblang"
    with tempfile.TemporaryDirectory(prefix="pb-browser-inspection-test-") as temporary:
        stage = Path(temporary)
        for name in ("src/browser_inspection.sapp", "tests/integration/browser_inspection_fixture.sapp"):
            target = stage / name; target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, target)
        (stage / "pblang.toml").write_text('[package]\nname="browser-inspection-fixture"\nversion="0.1.0"\nentry="tests/integration/browser_inspection_fixture.sapp"\n')
        subprocess.run([str(binary), "build"], cwd=stage, env={}, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
        return [run_case(stage, binary, engine, mode) for mode in ("scripts-disabled", "scripts-enabled", "scripts-infinite")]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("engine", help="locally reviewed chrome-headless-shell directory")
    print(json.dumps(verify(parser.parse_args().engine), sort_keys=True))

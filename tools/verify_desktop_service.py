"""Authenticated synthetic-display checks for the fixed local service boundary."""
import contextlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import statistics
import subprocess
import time


UNIT = "pb-mcp-desktop-session.service"


def properties():
    result = subprocess.run(["/usr/bin/systemctl", "--user", "show", UNIT,
        "--property=MainPID,ControlGroup,ActiveState,LoadState,InvocationID"], capture_output=True, text=True, timeout=5)
    return dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)


def disconnects(argv, release, env, runtime, Client, owned_children, command, log):
    for event in ("SIGKILL", "SIGTERM", "input_eof", "output_closed"):
        process = None; invocation = None
        try:
            assert properties().get("LoadState") == "not-found"
            process = subprocess.Popen(argv, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                       stderr=log, start_new_session=True)
            client = Client(process)
            assert client.rpc(1, "initialize", {"protocolVersion": "2025-06-18"})["result"]
            state = properties(); main = int(state["MainPID"])
            assert os.fsencode(release / "transport/desktop_launch.py") in Path("/proc", str(main), "cmdline").read_bytes().split(b"\0")
            invocation = state["InvocationID"]
            children = owned_children(release); assert len(children) == 2
            if event == "SIGKILL":
                client.send({"jsonrpc": "2.0", "method": "notifications/initialized"})
                assert not client.call(2, "pbremote_control_request", {"scopes": ["keyboard"], "max_events": 1})["isError"]
                window = command(["/usr/bin/xdotool", "search", "--sync", "--name", "^PB-MCP Local Control$"], env).splitlines()[0]
                command(["/usr/bin/xdotool", "windowfocus", "--sync", window], env); time.sleep(.3)
                command(["/usr/bin/xdotool", "mousemove", "--window", window, "250", "166", "click", "1", "type", "--clearmodifiers", "launcher-synthetic-nonce"], env)
                command(["/usr/bin/xdotool", "mousemove", "--window", window, "250", "258", "click", "1"], env); time.sleep(.4)
                assert client.call(3, "pbremote_control_status")["structuredContent"]["state"] == "active"
                def ticks():
                    fields=Path("/proc",str(process.pid),"stat").read_text().split(") ",1)[1].split()
                    return int(fields[11])+int(fields[12])
                samples=[]
                for index in range(7):
                    before=ticks();time.sleep(.2);delta=(ticks()-before)*1000/os.sysconf("SC_CLK_TCK")
                    if index>=2:samples.append(delta)
                memory=dict(line.split(":",1) for line in Path("/proc",str(process.pid),"status").read_text().splitlines() if ":" in line)
                print(json.dumps({"relay_idle_cpu_ms_per_200ms":samples,"median_ms":statistics.median(samples),
                    "p95_ms":max(samples),"clock_resolution_ms":1000/os.sysconf("SC_CLK_TCK"),
                    "relay_rss_kib":int(memory["VmRSS"].split()[0]),"relay_peak_kib":int(memory["VmHWM"].split()[0]),
                    "scope":"wrapper only; excludes systemd client, UI and worker; no zero-cost or speedup claim"}),flush=True)
            start = time.monotonic()
            if event == "SIGKILL": process.kill()
            elif event == "SIGTERM": process.terminate()
            elif event == "input_eof": process.stdin.close()
            else:
                process.stdout.close()
                client.send({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
            deadline = time.monotonic() + 8
            while (owned_children(release) or runtime.exists()) and time.monotonic() < deadline: time.sleep(.05)
            assert not owned_children(release) and not runtime.exists(), event + " left a desktop session alive"
            process.wait(timeout=5)
            # SIGKILL/SIGTERM deliberately leave the outer client stdin open
            # until here. The service must not rely on that client closing it.
            print(f"PASS service client {event}: native children and runtime removed ({(time.monotonic()-start)*1000:.1f} ms)", flush=True)
        finally:
            if invocation is not None and properties().get("InvocationID") == invocation:
                subprocess.run(["/usr/bin/systemctl", "--user", "stop", UNIT], stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, timeout=8)
            if process is not None:
                process.stdin.close(); process.stdout.close()
                with contextlib.suppress(ProcessLookupError): process.terminate()
                try: process.wait(timeout=5)
                except subprocess.TimeoutExpired: process.kill(); process.wait(timeout=3)


def run(release, pin, stage, env, Client, owned_children, command):
    state = properties()
    if state.get("LoadState") != "not-found": raise RuntimeError("desktop unit already exists; test refused")
    env = dict(env, XDG_RUNTIME_DIR="/run/user/" + str(os.getuid()))
    control = stage / "control"
    argv = ["/usr/bin/python3", "-I", "-B", str(release / "transport/desktop_service.py"), pin, str(control)]
    process = None; owned = False
    runtime = Path(env["XDG_RUNTIME_DIR"]) / "pb-mcp-desktop-session"
    with (stage / "service-diagnostics").open("wb") as log:
        try:
            process = subprocess.Popen(argv, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                       stderr=log, start_new_session=True)
            client = Client(process)
            assert client.rpc(1, "initialize", {"protocolVersion": "2025-06-18"})["result"]
            client.send({"jsonrpc": "2.0", "method": "notifications/initialized"})
            state = properties(); main = int(state["MainPID"])
            # Establish ownership before any service signal/cleanup operation.
            assert os.fsencode(release / "transport/desktop_launch.py") in Path("/proc", str(main), "cmdline").read_bytes().split(b"\0")
            owned = True
            assert len(client.rpc(2, "tools/list")["result"]["tools"]) == 6
            assert client.call(3, "pbremote_desktop_capture")["isError"]
            children = owned_children(release); assert len(children) == 2
            group = state["ControlGroup"]
            for pid in [main, *children]:
                assert Path("/proc", str(pid), "cgroup").read_text().strip() == "0::" + group
            root = Path("/proc", str(main), "root")
            assert not (root / "run/user" / str(os.getuid()) / "bus").exists()
            assert os.readlink(Path("/proc", str(main), "ns/net")) != os.readlink("/proc/self/ns/net")
            assert runtime.is_dir()
            # A concurrent invocation must neither replace the service nor
            # create a second pair of native runtime processes.
            duplicate = subprocess.run(argv, env=env, input=b"", stdout=subprocess.PIPE,
                                       stderr=subprocess.PIPE, timeout=10)
            assert duplicate.returncode != 0 and int(properties()["MainPID"]) == main
            assert set(owned_children(release)) == set(children)
            window = command(["/usr/bin/xdotool", "search", "--sync", "--name", "^PB-MCP Local Control$"], env).splitlines()[0]
            assert not client.call(4, "pbremote_control_request", {"scopes": ["keyboard"], "max_events": 1})["isError"]
            command(["/usr/bin/xdotool", "windowfocus", "--sync", window], env); time.sleep(.3)
            command(["/usr/bin/xdotool", "mousemove", "--window", window, "250", "166", "click", "1", "type", "--clearmodifiers", "launcher-synthetic-nonce"], env)
            command(["/usr/bin/xdotool", "mousemove", "--window", window, "250", "258", "click", "1"], env); time.sleep(.4)
            assert client.call(5, "pbremote_control_status")["structuredContent"]["state"] == "active"
            target = command(["/usr/bin/xdotool", "search", "--sync", "--name", "^PB-MCP Synthetic Target$"], env).splitlines()[0]
            before = len((stage / "events").read_text())
            command(["/usr/bin/xdotool", "windowfocus", "--sync", target], env)
            assert not client.call(6, "pbremote_desktop_input", {"kind": "key", "payload": {"text": "contained"}})["isError"]
            time.sleep(.2)
            import re
            events = re.findall(r'keysym 0x[0-9a-f]+, ([a-z])\)', (stage / "events").read_text()[before:])
            assert "".join(events) == "".join(c*2 for c in "contained"), events
            assert client.call(7, "pbremote_desktop_input", {"kind": "key", "payload": {"text": "must-not-run"}})["isError"]
            command(["/usr/bin/xdotool", "windowfocus", "--sync", window], env); time.sleep(1.1)
            command(["/usr/bin/xdotool", "mousemove", "--window", window, "250", "212", "click", "1"], env); time.sleep(.3)
            image = client.call(8, "pbremote_desktop_capture")
            assert not image["isError"] and any(c.get("type") == "image" for c in image["content"]), image
            start = time.monotonic()
            os.kill(main, signal.SIGKILL)
            process.wait(timeout=8)
            assert process.returncode != 0
            deadline = time.monotonic() + 5
            while (owned_children(release) or runtime.exists()) and time.monotonic() < deadline: time.sleep(.05)
            assert not owned_children(release) and not runtime.exists()
            owned = False
            print(f"PASS contained desktop: actual input/capture, one-event quota, one-session admission, hidden user bus, private network; SIGKILL removes UI/worker/runtime ({(time.monotonic()-start)*1000:.1f} ms)", flush=True)
            # Run a trusted, synthetic probe under the identical OS properties.
            # Only this test replaces ExecStart; the product exposes no such API.
            spec = importlib.util.spec_from_file_location("service_profile", release / "transport/desktop_service.py")
            profile = importlib.util.module_from_spec(spec); spec.loader.exec_module(profile)
            args, manager_env = profile.command(release, pin, control, env, profile.launch_module())
            probe = '''import errno,json,os,pathlib,socket,sys
result={}
try:
 s=socket.socket(socket.AF_INET,socket.SOCK_STREAM);s.close();result['inet_denied']=False
except OSError:result['inet_denied']=True
p=pathlib.Path(sys.argv[1])/'.synthetic-write-probe'
try:
 fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd);p.unlink();result['control_read_only']=False
except OSError as e:result['control_read_only']=e.errno==errno.EROFS
result['cgroup_read_only']=bool(os.statvfs('/sys/fs/cgroup').f_flag & os.ST_RDONLY)
result['root_read_only']=bool(os.statvfs('/').f_flag & os.ST_RDONLY)
result['user_bus_hidden']=not pathlib.Path('/run/user',str(os.getuid()),'bus').exists()
try:
 pathlib.Path('/proc',sys.argv[2],'root').stat();result['host_proc_root_denied']=False
except OSError:result['host_proc_root_denied']=True
for folder in ['/tmp','/var/tmp']:
 st=os.statvfs(folder);result[folder+'_bounded']=st.f_blocks*st.f_frsize<=64*1024*1024
pathlib.Path(os.environ['TMPDIR'],'synthetic-write-probe').write_text('fixture')
result['runtime_write']=True
print(json.dumps(result))'''
            index = args.index("/usr/bin/python3")
            args = args[:index+3] + ["-c", probe, str(control), str(os.getpid())]
            checked = subprocess.run(args, env=manager_env, capture_output=True, text=True, timeout=15)
            assert checked.returncode == 0, checked.stderr
            result = json.loads(checked.stdout); assert len(result) == 9 and all(result.values()), result
            assert not runtime.exists()
            print("PASS effective service restrictions: denied IP sockets/control writes, read-only root/cgroups, hidden user bus, bounded temporary mounts and removable writable runtime", flush=True)
            disconnects(argv, release, env, runtime, Client, owned_children, command, log)
        except BaseException:
            log.flush(); print((stage / "service-diagnostics").read_text()[-2000:], flush=True); raise
        finally:
            if owned:
                subprocess.run(["/usr/bin/systemctl", "--user", "stop", UNIT], stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, timeout=8)
            if process is not None:
                with contextlib.suppress(ProcessLookupError): process.terminate()
                try: process.wait(timeout=5)
                except subprocess.TimeoutExpired: process.kill(); process.wait(timeout=3)
                process.stdin.close(); process.stdout.close()

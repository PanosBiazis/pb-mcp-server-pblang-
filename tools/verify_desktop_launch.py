"""Whole frozen launcher on an authenticated disposable X11 display only."""
import contextlib
import importlib.util
import json
import os
from pathlib import Path
import secrets
import select
import signal
import subprocess
import tempfile
import time
import statistics

from build_desktop_release import build
from verify_desktop_operator import command, kill


class Client:
    def __init__(self, process): self.process = process; self.pending = b""
    def send(self, value):
        self.process.stdin.write(json.dumps(value).encode()+b"\n");self.process.stdin.flush()
    def read(self):
        deadline = time.monotonic()+35
        while b"\n" not in self.pending:
            assert select.select([self.process.stdout],[],[],max(0,deadline-time.monotonic()))[0], "launcher response timeout"
            part=os.read(self.process.stdout.fileno(),4096);assert part,"launcher closed early"
            self.pending+=part;assert len(self.pending)<=262144
        line,self.pending=self.pending.split(b"\n",1);return json.loads(line)
    def rpc(self, identifier, method, params=None):
        self.send({"jsonrpc":"2.0","id":identifier,"method":method,"params":params or {}})
        response=self.read();assert response.get("id")==identifier,response
        return response
    def call(self, identifier, name, args=None):
        return self.rpc(identifier,"tools/call",{"name":name,"arguments":args or {}})["result"]


def owned_children(release):
    result={}
    for p in Path("/proc").iterdir():
        if not p.name.isdigit():continue
        try:
            args=(p/"cmdline").read_bytes().split(b"\0")
            if args[0] != os.fsencode(release/"pblang/target/release/pblang"):continue
            environment=dict(v.split(b"=",1) for v in (p/"environ").read_bytes().split(b"\0") if b"=" in v)
            result[int(p.name)]={"args":args,"env":environment}
        except (FileNotFoundError,ProcessLookupError,PermissionError):pass
    return result


def run():
    with tempfile.TemporaryDirectory(prefix="pb-launch-check-") as temporary:
        stage=Path(temporary);release=stage/"release";report=build(release)
        control=stage/"control";control.mkdir(mode=0o700)
        auth=stage/"x.auth";auth.touch(mode=0o600)
        env={"PATH":"/usr/bin:/bin","HOME":str(stage),"LANG":"C.UTF-8"}
        command(["/usr/bin/xauth","-f",str(auth),"add",":9999",".",secrets.token_hex(16)],env)
        rd,wr=os.pipe();server=launcher=target=None
        with (stage/"diagnostics").open("wb") as log, (stage/"events").open("wb") as events:
            try:
                server=subprocess.Popen(["/usr/bin/Xvfb","-displayfd",str(wr),"-screen","0","800x600x24","-nolisten","tcp","-auth",str(auth)],env=env,pass_fds=(wr,),stdout=log,stderr=log,start_new_session=True)
                os.close(wr);wr=None;assert select.select([rd],[],[],10)[0]
                number=os.read(rd,32).strip();assert number.isdigit() and number!=b"0"
                display=":"+number.decode();cookie=command(["/usr/bin/xauth","-f",str(auth),"list"],env).split()[-1]
                command(["/usr/bin/xauth","-f",str(auth),"add",display,".",cookie],env)
                env.update(DISPLAY=display,XAUTHORITY=str(auth))
                import verify_desktop_enrollment
                verify_desktop_enrollment.run(release,report["manifest_sha256"],stage,env,owned_children)
                target=subprocess.Popen(["/usr/bin/stdbuf","-oL","/usr/bin/xev","-event","keyboard","-name","PB-MCP Synthetic Target","-geometry","200x150+550+420"],env=env,stdout=events,stderr=log,start_new_session=True)
                target_window=command(["/usr/bin/xdotool","search","--sync","--name","^PB-MCP Synthetic Target$"],env).splitlines()[0]
                argv=["/usr/bin/python3","-I","-B",str(release/"transport/desktop_launch.py"),report["manifest_sha256"],str(control)]
                launcher=subprocess.Popen(argv,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=log,start_new_session=True)
                client=Client(launcher)
                assert client.rpc(1,"initialize",{"protocolVersion":"2025-06-18"})["result"]
                client.send({"jsonrpc":"2.0","method":"notifications/initialized"})
                assert len(client.rpc(2,"tools/list")["result"]["tools"])==6
                window=command(["/usr/bin/xdotool","search","--sync","--name","^PB-MCP Local Control$"],env).splitlines()[0]
                assert client.call(3,"pbremote_desktop_capture")["isError"] is True
                assert not client.call(4,"pbremote_control_request",{"scopes":["keyboard"],"max_events":1})["isError"]
                command(["/usr/bin/xdotool","windowfocus","--sync",window],env);time.sleep(.3)
                command(["/usr/bin/xdotool","mousemove","--window",window,"250","166","click","1","type","--clearmodifiers","launcher-synthetic-nonce"],env)
                command(["/usr/bin/xdotool","mousemove","--window",window,"250","258","click","1"],env);time.sleep(.4)
                assert client.call(5,"pbremote_control_status")["structuredContent"]["state"]=="active"
                command(["/usr/bin/xdotool","windowfocus","--sync",target_window],env)
                response=client.call(6,"pbremote_desktop_input",{"kind":"key","payload":{"text":"pblaunch"}})
                assert not response["isError"],response
                time.sleep(.2);events.flush();text=(stage/"events").read_text()
                import re
                key_events=re.findall(r'keysym 0x[0-9a-f]+, ([a-z])\)',text)
                assert "".join(key_events)=="ppbbllaauunncchh",key_events
                assert client.call(7,"pbremote_desktop_input",{"kind":"key","payload":{"text":"must-not-run"}})["isError"]
                children=owned_children(release);assert len(children)==2
                private=None
                for child in children.values():
                    if b"PB_MASTER_CONTROL_HOME" in child["env"]:
                        private=Path(os.fsdecode(child["env"][b"PB_MASTER_CONTROL_HOME"]))
                assert private is not None
                audit=(private/".pb_master_control_audit.log").read_text()
                # Lease input records the local master unlock; per-event
                # master execute() logging is covered by the audit-profile suite.
                assert "unlock" in audit and "pblaunch" not in audit and "launcher-synthetic-nonce" not in audit
                command(["/usr/bin/xdotool","windowfocus","--sync",window],env);time.sleep(1.1)
                command(["/usr/bin/xdotool","mousemove","--window",window,"250","212","click","1"],env);time.sleep(.3)
                image=client.call(8,"pbremote_desktop_capture")
                assert not image["isError"] and any(c.get("type")=="image" for c in image["content"]),image
                start=time.monotonic()
                command(["/usr/bin/xdotool","mousemove","--window",window,"250","350","click","1"],env)
                assert launcher.wait(timeout=5)==0
                launcher.stdin.close();launcher.stdout.close();launcher=None
                assert not private.parent.exists() and not owned_children(release)
                print(f"PASS frozen launcher: real X11 input/capture, one-event quota, redacted audit, Stop and cleanup ({(time.monotonic()-start)*1000:.1f} ms)",flush=True)
                # Parent signal must also clean the independent UI/worker groups.
                for termination in (signal.SIGTERM,signal.SIGHUP):
                    launcher=subprocess.Popen(argv,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=log,start_new_session=True)
                    client=Client(launcher);assert client.rpc(1,"initialize",{"protocolVersion":"2025-06-18"})["result"]
                    children=owned_children(release);assert len(children)==2
                    homes={os.fsdecode(v["env"][b"HOME"]) for v in children.values()}
                    launcher.send_signal(termination);assert launcher.wait(timeout=5)==1
                    launcher.stdin.close();launcher.stdout.close();launcher=None
                    assert not owned_children(release) and all(not Path(p).exists() for p in homes)
                    print(f"PASS launcher {termination.name} cleans both process groups and private session",flush=True)
                import verify_desktop_service
                verify_desktop_service.run(release,report["manifest_sha256"],stage,env,Client,owned_children,command)
                spec=importlib.util.spec_from_file_location("release_verify",release/"transport/desktop_launch.py")
                module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
                module.verify(release,report["manifest_sha256"])
                print(json.dumps({"verified_release":report,"unchanged_after_execution":True}),flush=True)
                measurement = '''import importlib.util,pathlib,sys,time,json
r=pathlib.Path(sys.argv[1]);s=importlib.util.spec_from_file_location('verify',r/'transport/desktop_launch.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
wall=time.monotonic();cpu=time.process_time();m.verify(r,sys.argv[2]);elapsed=(time.monotonic()-wall)*1000;cpu_ms=(time.process_time()-cpu)*1000
peak=int(next(line.split()[1] for line in pathlib.Path('/proc/self/status').read_text().splitlines() if line.startswith('VmHWM:')))
print(json.dumps({'wall_ms':elapsed,'cpu_ms':cpu_ms,'peak_rss_kib':peak}))'''
                samples=[]
                for index in range(7):
                    output=command(["/usr/bin/python3","-I","-B","-c",measurement,str(release),report["manifest_sha256"]],env)
                    if index>=2:samples.append(json.loads(output))
                print(json.dumps({"release_verification_samples":samples,
                    "median":{k:statistics.median(s[k] for s in samples) for k in samples[0]},
                    "p95":{k:max(s[k] for s in samples) for k in samples[0]},
                    "scope":"verification only; isolated verifier RSS; no whole-session or before/after claim"}),flush=True)
            except BaseException:
                log.flush();print((stage/"diagnostics").read_text()[-2000:],flush=True);raise
            finally:
                if launcher is not None:
                    with contextlib.suppress(ProcessLookupError):launcher.send_signal(signal.SIGTERM)
                    try:launcher.wait(timeout=5)
                    except subprocess.TimeoutExpired:kill(launcher)
                    launcher.stdin.close();launcher.stdout.close()
                kill(target);kill(server);os.close(rd)
                if wr is not None:os.close(wr)
        # TemporaryDirectory cannot remove the intentionally frozen package.
        for base,dirs,files in os.walk(release):Path(base).chmod(0o700)
    print("PASS launcher test artifacts removed",flush=True)


if __name__ == "__main__":run()

"""Compare an existing offline workload and measure the new AST graph workload."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import select
import statistics
import subprocess
import time


def measure(root, tool, arguments, repeats):
    started=time.monotonic()
    p=subprocess.Popen(["/usr/bin/python3","-I","-B",str(root/"transport/stdio_guard.py")],cwd=root,env={},
                       stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    pending=b"";digest=None
    def rpc(identifier,method,params):
        nonlocal pending
        p.stdin.write(json.dumps({"jsonrpc":"2.0","id":identifier,"method":method,"params":params},separators=(",",":")).encode()+b"\n");p.stdin.flush()
        end=time.monotonic()+35
        while b"\n" not in pending:
            assert select.select([p.stdout],[],[],max(0,end-time.monotonic()))[0]
            part=os.read(p.stdout.fileno(),65536);assert part
            pending+=part;assert len(pending)<=16*1024*1024
        line,pending=pending.split(b"\n",1);return json.loads(line)
    try:
        assert rpc(0,"initialize",{"protocolVersion":"2025-06-18"})["result"]
        for identifier in range(1,repeats+1):
            result=rpc(identifier,"tools/call",{"name":tool,"arguments":arguments})["result"]
            assert not result["isError"]
            hashed=hashlib.sha256(json.dumps(result["structuredContent"],sort_keys=True,separators=(",",":")).encode()).hexdigest()
            if digest is None:digest=hashed
            else:assert digest==hashed
        elapsed=(time.monotonic()-started)*1000
        children=set()
        for task in Path("/proc",str(p.pid),"task").iterdir():
            try:children.update(int(pid) for pid in (task/"children").read_text().split())
            except FileNotFoundError:pass
        cpu=0;rss=0;peaks={}
        for pid in [p.pid,*sorted(children)]:
            fields=Path("/proc",str(pid),"stat").read_text().split(") ",1)[1].split()
            cpu+=(int(fields[11])+int(fields[12]))*1000/os.sysconf("SC_CLK_TCK")
            status=dict(line.split(":",1) for line in Path("/proc",str(pid),"status").read_text().splitlines() if ":" in line)
            rss+=int(status["VmRSS"].split()[0]);peaks["guard" if pid==p.pid else "worker"]=int(status["VmHWM"].split()[0])
        assert len(children)==1
        return {"elapsed_ms":elapsed,"process_cpu_ms":cpu,"combined_current_rss_kib":rss,
                "guard_peak_kib":peaks["guard"],"worker_peak_kib":peaks["worker"],"result_sha256":digest}
    finally:
        p.stdin.close()
        try:p.wait(timeout=8)
        except subprocess.TimeoutExpired:p.kill();p.wait(timeout=3)
        p.stdout.close();p.stderr.close()


def summarize(samples):
    keys=[key for key in samples[0] if key!="result_sha256"]
    return {"samples":samples,"median":{k:statistics.median(s[k] for s in samples) for k in keys},
            "p95":{k:max(s[k] for s in samples) for k in keys}}


def run(previous,current):
    assert hashlib.sha256((previous/"pblang").read_bytes()).digest()==hashlib.sha256((current/"pblang").read_bytes()).digest(), "runtime mismatch"
    dense={"input":[.1]*256,"weights":[[.1]*256 for _ in range(256)],"bias":[0]*256,"activation":"sigmoid"}
    profiles={"previous":[],"current":[]};expected=None
    for index in range(7):
        for name,root in [("previous",previous),("current",current)]:
            sample=measure(root,"neural_dense_forward",dense,8)
            if expected is None:expected=sample["result_sha256"]
            assert expected==sample["result_sha256"]
            if index>=2:profiles[name].append(sample)
    modules=[]
    for index in range(16):
        source='let Next=import("m'+str((index+1)%16)+'.sapp");\n'
        source+='\n'.join('fn f'+str(n)+'(x) { return Next.f0(x); }' for n in range(25))
        modules.append({"id":"m"+str(index)+".sapp","source":source})
    graph=[]
    for index in range(7):
        sample=measure(current,"pblang_source_graph",{"modules":modules},1)
        if index>=2:graph.append(sample)
    print(json.dumps({"existing_eight_dense_requests":{k:summarize(v) for k,v in profiles.items()},
        "new_graph_16_modules_400_functions":summarize(graph),
        "scope":"fresh processes; two warmups/five samples; elapsed includes client startup/JSON; CPU covers guard and worker at 10ms-class resolution; RSS snapshot is not simultaneous peak"}),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("previous",type=Path);parser.add_argument("current",type=Path)
    args=parser.parse_args();run(args.previous.absolute(),args.current.absolute())

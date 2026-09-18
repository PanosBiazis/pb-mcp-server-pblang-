"""Frozen offline MCP/Graphify verification using synthetic source only."""
import json
import importlib.util
import os
from pathlib import Path
import random
import select
import shutil
import subprocess
import tempfile
import time

from build_offline_release import build, ROOT


def thaw(root):
    for base, dirs, files in os.walk(root): Path(base).chmod(0o700)


class Client:
    def __init__(self, release):
        self.process = subprocess.Popen(["/usr/bin/python3", "-I", "-B", str(release / "transport/stdio_guard.py")],
            cwd=release, env={}, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.pending = b""; self.identifier = 0; self.last_sent = 0

    def rpc(self, method, params):
        # Respect the deployed eight-request/second admission profile. Never
        # turn a rejected request into an automatic retry.
        delay=.13-(time.monotonic()-self.last_sent)
        if delay>0:time.sleep(delay)
        self.last_sent=time.monotonic()
        self.identifier += 1
        self.process.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.identifier, "method": method, "params": params}).encode()+b"\n")
        self.process.stdin.flush(); end = time.monotonic()+35
        while b"\n" not in self.pending:
            assert select.select([self.process.stdout], [], [], max(0, end-time.monotonic()))[0], "MCP timeout"
            part=os.read(self.process.stdout.fileno(),65536);assert part,"MCP closed early"
            self.pending+=part;assert len(self.pending)<=16*1024*1024
        line,self.pending=self.pending.split(b"\n",1);result=json.loads(line)
        assert result.get("id")==self.identifier
        return result

    def call(self, name, args): return self.rpc("tools/call", {"name":name,"arguments":args})["result"]

    def close(self):
        self.process.stdin.close()
        try:self.process.wait(timeout=8)
        except subprocess.TimeoutExpired:self.process.kill();self.process.wait(timeout=3)
        self.process.stdout.close();error=self.process.stderr.read();self.process.stderr.close()
        assert self.process.returncode==0 and not error,"MCP did not close cleanly"


def run():
    with tempfile.TemporaryDirectory(prefix="pb-source-graph-check-") as temporary:
        stage=Path(temporary);release=stage/"release";report=build(release)
        try:
            tests=stage/"direct";shutil.copytree(release,tests);thaw(tests);(tests/"tests").mkdir()
            flags=["--deny-exec","--deny-ffi","--deny-net","--deny-fs","--deny-http","--deny-sqlite","--deny-spawn","--deny-gfx","--deny-env","--allow-import"]
            for name in ["pb_mcp_source_graph_test.sapp","pb_mcp_knowledge_compute_test.sapp","pb_mcp_neural_preprocess_test.sapp"]:
                shutil.copy2(ROOT/"tests/semantics"/name,tests/"tests"/name)
                subprocess.run(["/usr/bin/prlimit","--as=536870912","--core=0","--",str(tests/"pblang"),"run","tests/"+name,*flags],cwd=tests,env={},check=True,timeout=35)
            # Independent positive control: a writable directory, but the same
            # worker capability flags reject an actual file write.
            (tests/"denied.sapp").write_text('fs_write("effect-marker", "fixture");\n')
            denied=subprocess.run([str(tests/"pblang"),"run","denied.sapp",*flags],cwd=tests,env={},capture_output=True,timeout=10)
            assert denied.returncode!=0 and not (tests/"effect-marker").exists()
            client=Client(release)
            try:
                assert client.rpc("initialize",{"protocolVersion":"2025-06-18"})["result"]
                listed=client.rpc("tools/list",{})["result"]["tools"]
                assert len(listed)==8 and "pblang_source_graph" in [entry["name"] for entry in listed]
                assert all(entry["annotations"]["readOnlyHint"] for entry in listed)
                rng=random.Random(471);cases=0
                for case in range(25):
                    count=rng.randint(1,8);names=["f"+str(i) for i in range(count)]
                    code='// fn comment_fake() { ignored(); }\nlet literal="fn string_fake() {}";\n'
                    code+='\n'.join('fn '+name+'() { return '+('0' if i==0 else names[i-1]+'()')+'; }' for i,name in enumerate(names))
                    result=client.call("pblang_source_graph",{"modules":[{"id":"generated.sapp","source":code}]})
                    assert not result["isError"]
                    graph=result["structuredContent"]["graph"]
                    assert [n["label"] for n in graph["nodes"] if n["kind"]=="callable_ast"]==names
                    assert [n["label"] for n in graph["nodes"] if n["kind"]=="call_syntax"]==names[:-1]
                    assert len(graph["links"])==2*count-1
                    cases+=1
                fixture={"modules":[{"id":"main.sapp","source":"let Lib=import(\"lib.sapp\"); fn outer() { return Lib.inner(); }"},
                                    {"id":"lib.sapp","source":"fn inner() { return 42; } export inner;"}]}
                result=client.call("pblang_source_graph",fixture);assert not result["isError"]
                graph=result["structuredContent"]["graph"]
                projection={"nodes":[n["id"] for n in graph["nodes"]],"edges":[{"source":e["source"],"target":e["target"]} for e in graph["links"]],"start":"m0","end":"m1"}
                assert client.call("knowledge_graph_path",projection)["structuredContent"]["distance"]==2
                hostile={"modules":[{"id":"main.sapp","source":"fs_write(\"PRIVATE_WRITE_MARKER\",\"PRIVATE_VALUE\"); let M=import(\"PRIVATE_IMPORT_MARKER\");"}]}
                inert=client.call("pblang_source_graph",hostile)
                assert not inert["isError"] and "PRIVATE_" not in json.dumps(inert)
                assert inert["structuredContent"]["unresolved_imports"]==1
                assert not (release/"PRIVATE_WRITE_MARKER").exists()
                bad=client.call("pblang_source_graph",{"modules":[{"id":"main.sapp","source":"fn PRIVATE_PARSE_MARKER("}]})
                assert bad["isError"] and "PRIVATE_PARSE_MARKER" not in json.dumps(bad)
                assert not client.call("pblang_source_graph",fixture)["isError"],"failed request poisoned parser state"
                # No delimiter nesting here: exercise parser recursion and
                # guarded recovery without executing the supplied expression.
                deep=client.rpc("tools/call", {"name":"pblang_source_graph", "arguments":{
                    "modules":[{"id":"deep.sapp", "source":"let x = "+"not "*2048+"true;"}]}})
                assert "error" in deep or "result" in deep
                assert not client.call("pblang_source_graph",fixture)["isError"],"deep parser input poisoned session"
                exported=stage/"graph-export";folder=exported/"graphify-out";folder.mkdir(parents=True)
                (folder/"graph.json").write_text(json.dumps(graph))
                graphify=shutil.which("graphify");assert graphify,"Graphify required for interoperability check"
                package=importlib.util.find_spec("graphify");assert package and package.origin
                # Keep user config/API credentials out of the Graphify process,
                # while resolving its already-installed Python dependencies.
                query_env={"PATH":"/usr/bin:/bin","HOME":str(stage),"LANG":"C.UTF-8",
                           "PYTHONPATH":str(Path(package.origin).parent.parent)}
                queried=subprocess.run([graphify,"query","outer"],cwd=exported,env=query_env,capture_output=True,text=True,timeout=15)
                assert queried.returncode==0 and "outer" in queried.stdout,queried.stderr
                print(f"PASS {cases} generated source references, real eight-tool MCP, fixed errors, source inertness, path projection and Graphify query",flush=True)
            finally:client.close()
            print(json.dumps({"release":report,"filesystem_capability_positive_control":"denied"}),flush=True)
        finally:thaw(release)
    print("PASS source graph test artifacts removed",flush=True)


if __name__=="__main__":run()

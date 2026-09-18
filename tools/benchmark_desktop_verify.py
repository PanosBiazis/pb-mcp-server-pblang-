"""Compare buffered/streaming verification on one identical trusted release.

The buffered baseline restores the previous read-all-then-hash behavior only
inside fresh measurement processes. Never used by the product launcher.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import statistics
import subprocess
import sys
import time


def one(root, pin, profile):
    source = Path(__file__).resolve().parents[1]/"transport/desktop_launch.py"
    spec=importlib.util.spec_from_file_location("verify",source)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    if profile=="buffered":
        read=module._read
        def buffered(path, maximum, mode=0o400, hash_only=False):
            body=read(path,maximum,mode)
            return (hashlib.sha256(body).hexdigest(),len(body)) if hash_only else body
        module._read=buffered
    wall=time.monotonic();cpu=time.process_time();module.verify(root,pin)
    elapsed=(time.monotonic()-wall)*1000;cpu_ms=(time.process_time()-cpu)*1000
    # VmHWM describes the post-exec address space. ru_maxrss can retain a
    # fork-time high-water floor from a larger parent before the Python exec.
    peak=int(next(line.split()[1] for line in Path('/proc/self/status').read_text().splitlines() if line.startswith('VmHWM:')))
    return {"wall_ms":elapsed,"cpu_ms":cpu_ms,"peak_rss_kib":peak}


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("release");parser.add_argument("pin")
    parser.add_argument("--sample",choices=("buffered","streaming"));args=parser.parse_args()
    if args.sample:print(json.dumps(one(Path(args.release),args.pin,args.sample)))
    else:
        rows={"buffered":[],"streaming":[]}
        for index in range(7):
            for mode in (("buffered","streaming") if index%2==0 else ("streaming","buffered")):
                output=subprocess.check_output([sys.executable,"-I","-B",str(Path(__file__).resolve()),args.release,args.pin,"--sample",mode],
                    env={"PATH":"/usr/bin:/bin","LANG":"C.UTF-8"},timeout=15)
                if index>=2:rows[mode].append(json.loads(output))
        print(json.dumps({"samples":rows,"summary":{name:{
            "median":{key:statistics.median(s[key] for s in samples) for key in samples[0]},
            "p95":{key:max(s[key] for s in samples) for key in samples[0]}}
            for name,samples in rows.items()},"scope":"same frozen input and external pin; verifier only; two warmups per profile; fresh alternating processes"}))

#!/usr/bin/env python3
"""Local test supervisor; product behavior lives in PBLang.

Stages sibling sources without changing their locks. Optional --x11 creates an
authenticated Xvfb server and sends only synthetic input to an owned xev window.
No inherited desktop, SSH connection, network listener or external API is used.
"""
import argparse
import contextlib
import os
from pathlib import Path
import secrets
import selectors
import shutil
import signal
import subprocess
import tempfile
import json
import math
import statistics


def run(argv, cwd, env, timeout=60):
    with tempfile.TemporaryFile() as output:
        p = subprocess.Popen(argv, cwd=cwd, env=env, stdout=output,
                             stderr=subprocess.STDOUT, start_new_session=True)
        try:
            p.wait(timeout=timeout)
        finally:
            # Also reap descendants if a failed test left a child running.
            with contextlib.suppress(ProcessLookupError):
                os.killpg(p.pid, signal.SIGKILL)
            p.wait()
        size = output.tell()
        output.seek(0)
        result = output.read(65536).decode("utf-8", "replace")
        if p.returncode or size > 65536:
            raise RuntimeError("test command failed: " + result)
        return result


def kill(p):
    if p is None:
        return
    with contextlib.suppress(ProcessLookupError):
        os.killpg(p.pid, signal.SIGTERM)
    try:
        p.wait(timeout=3)
    except subprocess.TimeoutExpired:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(p.pid, signal.SIGKILL)
        p.wait(timeout=3)


def capture_read_trace(stage, binary, env):
    """Check the actual read boundary, with a positive tracing control."""
    if not Path("/usr/bin/strace").is_file():
        print("SKIP capture syscall trace: strace unavailable", flush=True)
        return
    trace = stage / "capture.trace"
    flags = ["/usr/bin/strace", "-f", "-s", "0", "-yy", "-o", str(trace), "-e", "trace=read,sendfile,memfd_create"]
    positive = stage / "trace-positive"
    positive.mkdir()
    source = positive / "source.png"
    source.write_bytes(b"X" * 16)
    run(flags + ["/usr/bin/python3", "-I", "-B", "-c",
                 "import sys; f=open(sys.argv[1], 'rb'); assert f.read(1)==b'X'; f.close()", str(source)], stage, env)
    lines = trace.read_text().splitlines()
    if not any("read(" in line and "/source.png>" in line for line in lines):
        raise RuntimeError("capture read tracing positive control failed")
    run(flags + ["/usr/bin/prlimit", "--as=536870912", "--core=0", "--",
                 str(binary), "run", "tests/fixtures/capture_file_active.sapp", "--allow-all"],
        stage / "pbremote", dict(env, PB_CAPTURE_FIXTURE_CASE="oversized"))
    if trace.stat().st_size > 16777216:
        raise RuntimeError("unexpected capture trace size: " + str(trace.stat().st_size))
    lines = trace.read_text().splitlines()
    if any("read(" in line and "/source.png>" in line for line in lines):
        raise RuntimeError("source image was read directly into userspace")
    copies = [line for line in lines if "sendfile(" in line and "/source.png>" in line]
    import re
    observed = [re.search(r", (\d+)\)\s+= (\d+)$", line) for line in copies]
    if not observed or any(m is None or int(m.group(1)) > 65537 for m in observed):
        raise RuntimeError("bounded capture snapshot copy was not observed")
    if sum(int(m.group(2)) for m in observed) != 65537:
        raise RuntimeError("unexpected oversized snapshot byte count")
    print("PASS capture syscall trace: positive control, no direct source reads, 65537-byte rejection snapshot", flush=True)


def x11(stage, binary, env):
    for tool in ("Xvfb", "xauth", "xev", "xdotool", "stdbuf", "import", "xwininfo"):
        if not Path("/usr/bin", tool).is_file():
            raise RuntimeError("missing isolated X11 test dependency: " + tool)
    cookie = secrets.token_hex(16)
    server_auth = stage / "server.auth"
    server_auth.touch(mode=0o600)
    run(["/usr/bin/xauth", "-f", str(server_auth), "add", ":9999", ".", cookie], stage, env)
    read_fd, write_fd = os.pipe()
    server = observer = None
    try:
        with tempfile.TemporaryFile() as server_log, tempfile.TemporaryFile() as events:
            server = subprocess.Popen([
                "/usr/bin/Xvfb", "-displayfd", str(write_fd), "-screen", "0", "640x480x24",
                "-nolisten", "tcp", "-auth", str(server_auth)
            ], pass_fds=(write_fd,), env=env, stdout=server_log, stderr=server_log,
                start_new_session=True)
            os.close(write_fd)
            write_fd = None
            with selectors.DefaultSelector() as selector:
                selector.register(read_fd, selectors.EVENT_READ)
                if not selector.select(timeout=10):
                    raise RuntimeError("isolated X11 startup timed out")
                number = os.read(read_fd, 32).strip()
            if not number.isdigit() or number == b"0":
                raise RuntimeError("isolated display allocation failed")
            display = ":" + number.decode("ascii")
            client_auth = stage / "client.auth"
            client_auth.touch(mode=0o600)
            run(["/usr/bin/xauth", "-f", str(client_auth), "add", display, ".", cookie], stage, env)
            isolated = dict(env, DISPLAY=display, XAUTHORITY=str(client_auth),
                            PBREMOTE_TEST_ISOLATED_X11="1", PB_INPUT_BACKEND="xdotool")
            # Deliberately independent observer: the PBLang result alone is not
            # sufficient evidence that X11 received the intended events.
            observer = subprocess.Popen([
                "/usr/bin/stdbuf", "-oL", "/usr/bin/xev", "-geometry", "320x240+0+0",
                "-name", "PB-MCP synthetic validation"
            ], env=isolated, stdout=events, stderr=events, start_new_session=True)
            # xev does not publish _NET_WM_PID. This authenticated disposable
            # display contains only our observer, selected by its exact title.
            window = run(["/usr/bin/xdotool", "search", "--sync", "--name", "^PB-MCP synthetic validation$"], stage, isolated, 10).splitlines()[0]
            if not window.isdigit():
                raise RuntimeError("invalid test window")
            run(["/usr/bin/xdotool", "windowfocus", "--sync", window], stage, isolated, 10)
            out = run([str(binary), "run", "tests/integration/pbremote_desktop_x11_test.sapp", "--allow-all"], stage / "pb-mcp-server", isolated)
            if "pbremote_desktop_x11_pass" not in out:
                raise RuntimeError("X11 fixture did not complete")
            position = run(["/usr/bin/xdotool", "getmouselocation", "--shell"], stage, isolated)
            if "X=120\n" not in position or "Y=130\n" not in position:
                raise RuntimeError("independent pointer position mismatch")
            # Round trip ensures the X server processed previous requests.
            run(["/usr/bin/xdotool", "getwindowfocus"], stage, isolated)
            kill(observer)
            observer = None
            events.seek(0)
            observed = events.read(65537).decode("utf-8", "replace")
            if len(observed) > 65536 or "ButtonPress" not in observed or "KeyPress" not in observed:
                raise RuntimeError("independent X11 event evidence missing")
            expected = list("pbmcptest")
            key_events = [line for line in observed.splitlines() if "keysym" in line]
            # Every synthetic letter must be observed; the duplicate string must
            # not be typed. Key press/release produce two keysym lines per letter.
            import re
            letters = [m.group(1) for line in key_events if (m := re.search(r"keysym 0x[0-9a-f]+, ([a-z])\)", line))]
            if letters != [letter for letter in expected for _ in range(2)]:
                raise RuntimeError("independent keyboard sequence mismatch")
            print("PASS isolated X11: MCP PNG, exact keyboard sequence, pointer/click, duplicate rejection, disconnect")
    finally:
        kill(observer)
        kill(server)
        os.close(read_fd)
        if write_fd is not None:
            os.close(write_fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--x11", action="store_true")
    parser.add_argument("--only", choices=("all", "png", "capture-file"), default="all")
    parser.add_argument("--benchmark-only", action="store_true",
                        help="measure the lease APIs with synthetic input instead of running suites")
    parser.add_argument("--png-benchmark-only", action="store_true",
                        help="measure full PNG validation and identical-frame reuse")
    parser.add_argument("--png-benchmark-case", choices=("all", "rgba8", "rgba16", "palette8", "palette1"), default="all")
    args = parser.parse_args()
    if args.benchmark_only and args.png_benchmark_only:
        parser.error("select one benchmark")
    benchmarking = args.benchmark_only or args.png_benchmark_only
    root = Path(__file__).resolve().parents[1]
    products = root.parent
    with tempfile.TemporaryDirectory(prefix="pb-desktop-check-") as tmp:
        stage = Path(tmp)
        for name, directories in (("pblang", ("stdlib",)), ("pbremote", ("core", "transports", "apps", "tests")),
                                  ("pb-mcp-server", ("src", "tests", "bench"))):
            for directory in directories:
                shutil.copytree(products / name / directory, stage / name / directory)
            project = stage / name
            (project / "tools").mkdir()
            shutil.copy2(products / "pblang/tools/pblock.sapp", project / "tools/pblock.sapp")
            manifest = '[package]\nname="' + name + '"\nversion="0.1.0"\nentry="main.sapp"\n[dependencies]\nstdlib={path="../pblang/stdlib"}\n'
            if name == "pb-mcp-server":
                manifest += 'pbremote={path="../pbremote"}\n'
            (project / "pblang.toml").write_text(manifest)
            (project / "main.sapp").write_text('print "isolated validation";\n')
        binary = stage / "pblang/target/release/pblang"
        binary.parent.mkdir(parents=True)
        shutil.copy2(products / "pblang/target/release/pblang", binary)
        home = stage / "control"
        home.mkdir(mode=0o700)
        capture_tmp = stage / "capture-temp"
        capture_tmp.mkdir(mode=0o700)
        env = {"PATH": "/usr/bin:/bin", "HOME": str(stage), "LANG": "C.UTF-8",
               "TMPDIR": str(capture_tmp),
               "PB_MASTER_CONTROL_HOME": str(home), "PB_MASTER_CONTROL": "1", "PB_INPUT_CONTROL": "1",
               "DISPLAY": "", "WAYLAND_DISPLAY": ""}
        for name in ("pblang", "pbremote", "pb-mcp-server"):
            for command in (("build",), ("run", "tools/pblock.sapp", "--allow-all"), ("build",)):
                run([str(binary), *command], stage / name, env)
        suites = [
            ("pbremote", "tests/capture_file_bound_test.sapp", "capture_file_bound_pass"),
            ("pbremote", "tests/control_lease_test.sapp", "control_lease_pass"),
            ("pbremote", "tests/control_lease_strict_test.sapp", "control_lease_strict_pass"),
            ("pbremote", "tests/desktop_capture_provider_test.sapp", "6 checks passed"),
            ("pbremote", "tests/desktop_pointer_stream_test.sapp", "desktop_pointer_stream"),
            ("pbremote", "tests/desktop_local_consent_test.sapp", "desktop_local_consent"),
            ("pbremote", "tests/desktop_png_stream_contract_test.sapp", "desktop_png_stream_contract"),
            ("pbremote", "tests/desktop_x11_backend_test.sapp", "desktop_x11_backend"),
            ("pb-mcp-server", "tests/semantics/pb_mcp_desktop_protocol_test.sapp", "pb_mcp_desktop_protocol_pass"),
            ("pb-mcp-server", "tests/integration/pbremote_desktop_bridge_test.sapp", "pbremote_desktop_bridge_pass"),
        ]
        if not benchmarking and args.only in ("all", "png"):
            import desktop_png_fixtures
            vectors = desktop_png_fixtures.prepare(stage / "pb-mcp-server")
            out = run([str(binary), "run", "tests/integration/desktop_png_test.sapp", "--allow-all"],
                      stage / "pb-mcp-server", env)
            if "desktop_png_pass" not in out:
                raise RuntimeError("PNG test did not finish")
            desktop_png_fixtures.verify(stage / "pb-mcp-server", vectors)
        if args.benchmark_only:
            samples = {mode: [] for mode in ("existing", "strict")}
            timing = stage / "timing.txt"
            for iteration in range(9):
                modes = ("existing", "strict") if iteration % 2 == 0 else ("strict", "existing")
                for mode in modes:
                    out = run(["/usr/bin/time", "-o", str(timing), "-f", "%U %S %M %e",
                               str(binary), "run", "bench/pbremote_lease_bench.sapp", "--allow-all"],
                              stage / "pb-mcp-server", dict(env, PB_DESKTOP_BENCH_MODE=mode))
                    data = json.loads(out)
                    if data["effects"] != 16384:
                        raise RuntimeError("benchmark workload mismatch")
                    user, system, rss, elapsed = map(float, timing.read_text().split())
                    if iteration >= 2:
                        samples[mode].append({"loop_ms": data["elapsed_ms"], "cpu_s": user + system,
                                              "rss_kib": rss, "elapsed_s": elapsed})
            summary = {}
            for mode, rows in samples.items():
                summary[mode] = {key: {"median": statistics.median(row[key] for row in rows),
                                      "p95": sorted(row[key] for row in rows)[math.ceil(.95 * len(rows)) - 1]}
                                 for key in rows[0]}
            print(json.dumps({"warmups_per_mode": 2, "samples_per_mode": 7,
                              "effects_per_process": 16384, "summary": summary, "samples": samples}))
        if args.png_benchmark_only:
            import desktop_png_fixtures
            report = {}
            timing = stage / "png-timing.txt"
            for vector in desktop_png_fixtures.benchmark_cases():
                if args.png_benchmark_case != "all" and args.png_benchmark_case != vector["name"]:
                    continue
                (stage / "pb-mcp-server/png_bench_input.json").write_text(json.dumps(vector))
                samples = {mode: [] for mode in ("cold", "warm")}
                for iteration in range(7):
                    modes = ("cold", "warm") if iteration % 2 == 0 else ("warm", "cold")
                    for mode in modes:
                        out = run(["/usr/bin/time", "-o", str(timing), "-f", "%U %S %M %e",
                                   "/usr/bin/prlimit", "--as=805306368", "--core=0", "--",
                                   str(binary), "run", "bench/desktop_png_bench.sapp", "--allow-all"],
                                  stage / "pb-mcp-server", dict(env, PB_PNG_BENCH_MODE=mode))
                        measured = json.loads(out)
                        if measured["captures"] != 3:
                            raise RuntimeError("PNG workload mismatch")
                        user, system, rss, elapsed = map(float, timing.read_text().split())
                        if iteration >= 2:
                            samples[mode].append(dict(loop_ms=measured["elapsed_ms"], cpu_s=user+system,
                                                      rss_kib=rss, elapsed_s=elapsed))
                summary = {mode: {key: {"median": statistics.median(row[key] for row in rows),
                                       "p95": sorted(row[key] for row in rows)[math.ceil(.95*len(rows))-1]}
                                  for key in rows[0]} for mode, rows in samples.items()}
                report[vector["name"]] = dict(summary=summary, samples=samples, decoded_bytes=vector["decoded_bytes"])
                print("PNG benchmark completed: " + vector["name"], flush=True)
            print(json.dumps(dict(warmups=2, samples=5, captures=3, results=report)), flush=True)
        selected = suites if args.only == "all" else [s for s in suites if args.only == "capture-file" and s[1] == "tests/capture_file_bound_test.sapp"]
        for name, test, marker in ([] if benchmarking else selected):
            out = run([str(binary), "run", test, "--allow-all"], stage / name, env)
            if marker not in out:
                raise RuntimeError("missing test completion marker: " + test)
            print("PASS " + name + "/" + test, flush=True)
            if list(capture_tmp.glob("pbremote-frame-*")):
                raise RuntimeError("capture staging directory was not cleaned")
        if not benchmarking and args.only in ("all", "capture-file"):
            capture_read_trace(stage, binary, env)
            if list(capture_tmp.glob("pbremote-frame-*")):
                raise RuntimeError("traced capture staging directory was not cleaned")
        if args.x11:
            x11(stage, binary, env)
            if list(capture_tmp.glob("pbremote-frame-*")):
                raise RuntimeError("X11 capture staging directory was not cleaned")
    print("Temporary workspace and owned processes cleaned up")


if __name__ == "__main__":
    main()

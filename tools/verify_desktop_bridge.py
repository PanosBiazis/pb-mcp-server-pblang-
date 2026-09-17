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
    parser.add_argument("--benchmark-only", action="store_true",
                        help="measure the lease APIs with synthetic input instead of running suites")
    args = parser.parse_args()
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
        env = {"PATH": "/usr/bin:/bin", "HOME": str(stage), "LANG": "C.UTF-8",
               "PB_MASTER_CONTROL_HOME": str(home), "PB_MASTER_CONTROL": "1", "PB_INPUT_CONTROL": "1",
               "DISPLAY": "", "WAYLAND_DISPLAY": ""}
        for name in ("pblang", "pbremote", "pb-mcp-server"):
            for command in (("build",), ("run", "tools/pblock.sapp", "--allow-all"), ("build",)):
                run([str(binary), *command], stage / name, env)
        suites = [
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
        for name, test, marker in ([] if args.benchmark_only else suites):
            out = run([str(binary), "run", test, "--allow-all"], stage / name, env)
            if marker not in out:
                raise RuntimeError("missing test completion marker: " + test)
            print("PASS " + name + "/" + test, flush=True)
        if args.x11:
            x11(stage, binary, env)
    print("Temporary workspace and owned processes cleaned up")


if __name__ == "__main__":
    main()

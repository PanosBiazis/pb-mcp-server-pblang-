"""Fixed local systemd boundary for the PBLang desktop session.

No service, executable, shell fragment or property is accepted over MCP. The
installed account pins the release and supplies only its local control path.
"""
import importlib.util
import contextlib
import os
from pathlib import Path
import re
import select
import signal
import stat
import subprocess
import sys
import time


UNIT = "pb-mcp-desktop-session.service"
RUNTIME = "pb-mcp-desktop-session"
QUEUE_BYTES = 65536


def launch_module():
    spec = importlib.util.spec_from_file_location("pb_service_launch", Path(__file__).absolute().with_name("desktop_launch.py"))
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


def quoted_path(path):
    # systemd property lists use quoting and % specifiers, not shell escaping.
    text = str(path)
    if not text.startswith("/") or any(ord(c) < 32 or ord(c) == 127 for c in text) or ":" in text:
        raise ValueError("unsupported local mount path")
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"').replace("%", "%%") + '"'


def command(root, pin, control, environment, launch):
    root = launch.verify(root, pin)
    display = launch._display(environment)
    control = Path(control).absolute()
    if control != control.resolve(): raise ValueError("invalid control directory")
    launch._directory(control, 0o700)
    runtime = Path(environment.get("XDG_RUNTIME_DIR", ""))
    if not runtime.is_absolute() or runtime != runtime.resolve(): raise ValueError("local runtime required")
    launch._directory(runtime, 0o700)
    # Require the owning account's conventional user manager/runtime, never a
    # caller-provided D-Bus endpoint or another host's manager.
    if runtime != Path("/run/user") / str(os.getuid()): raise ValueError("unsupported local runtime")
    number = re.fullmatch(r":([0-9]{1,5})(?:\.[0-9]{1,3})?", display["DISPLAY"]).group(1)
    x_socket = Path("/tmp/.X11-unix") / ("X" + str(int(number)))
    import stat
    if not stat.S_ISSOCK(x_socket.lstat().st_mode): raise ValueError("local display socket required")
    properties = [
        "ExitType=main", "KillMode=control-group", "SendSIGKILL=yes", "TimeoutStopSec=2s",
        "Restart=no", "RuntimeDirectory=" + RUNTIME, "RuntimeDirectoryMode=0700",
        "RuntimeDirectoryPreserve=no", "PrivateNetwork=yes", "PrivateUsers=yes",
        "TemporaryFileSystem=/tmp:size=64M,mode=1777 /var/tmp:size=64M,mode=1777",
        "ProtectHome=tmpfs", "ProtectSystem=strict", "ProtectControlGroups=yes",
        "NoNewPrivileges=yes", "RestrictSUIDSGID=yes", "RestrictNamespaces=yes",
        "RestrictAddressFamilies=AF_UNIX", "TasksMax=64", "MemoryMax=2G", "MemorySwapMax=0", "OOMPolicy=kill",
        "LimitCORE=0", "LimitFSIZE=8M", "UMask=0077",
        "BindReadOnlyPaths=" + " ".join(quoted_path(p) for p in (root, control, display["XAUTHORITY"], x_socket)),
    ]
    args = ["/usr/bin/systemd-run", "--user", "--quiet", "--wait", "--collect", "--pipe",
            "--service-type=exec", "--unit=" + UNIT, "--expand-environment=no"]
    args += ["--property=" + value for value in properties]
    # Reset the user manager's inherited environment before loading Python or
    # the product. No credential, model API key or operator approval is passed.
    args += ["--", "/usr/bin/env", "-i", "PATH=/usr/bin:/bin", "LANG=C.UTF-8",
             "HOME=" + str(runtime / RUNTIME), "TMPDIR=" + str(runtime / RUNTIME),
             "DISPLAY=" + display["DISPLAY"], "XAUTHORITY=" + display["XAUTHORITY"],
             "/usr/bin/python3", "-I", "-B", str(root / "transport/desktop_launch.py"), pin, str(control)]
    manager_env = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "XDG_RUNTIME_DIR": str(runtime),
                   "DBUS_SESSION_BUS_ADDRESS": "unix:path=" + str(runtime / "bus")}
    return args, manager_env


def relay(args, environment, incoming=0, outgoing=1):
    """Own both service pipes so wrapper death becomes service EOF/EPIPE.

    Forward opaque bytes with bounded queues. Only the existing guard decodes
    MCP frames or makes cancellation/approval decisions; this never replays.
    """
    infos = [os.fstat(fd) for fd in (incoming, outgoing)]
    if not all(stat.S_ISFIFO(info.st_mode) for info in infos) or \
       (infos[0].st_dev, infos[0].st_ino) == (infos[1].st_dev, infos[1].st_ino):
        raise ValueError("distinct local client pipes required")
    original = {fd: os.get_blocking(fd) for fd in (incoming, outgoing)}
    process = None
    try:
        for fd in original: os.set_blocking(fd, False)
        process = subprocess.Popen(args, env=environment, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.DEVNULL, start_new_session=True, close_fds=True, bufsize=0)
        upstream = process.stdin.fileno(); downstream = process.stdout.fileno()
        os.set_blocking(upstream, False); os.set_blocking(downstream, False)
        pending_in = bytearray(); pending_out = bytearray()
        progress_in = progress_out = time.monotonic(); source_open = True
        while True:
            now = time.monotonic()
            if (pending_in and now-progress_in >= 5) or (pending_out and now-progress_out >= 5):
                raise OSError("client relay stalled")
            if not source_open and not pending_out: return process.wait(timeout=5)
            reads = []
            if source_open and len(pending_in) < QUEUE_BYTES: reads.append(incoming)
            if source_open and len(pending_out) < QUEUE_BYTES: reads.append(downstream)
            writes = []
            if pending_in: writes.append(upstream)
            if pending_out: writes.append(outgoing)
            ready, writable, _ = select.select(reads, writes, [], .25)
            # Client EOF takes precedence over queued commands: discard them.
            if incoming in ready:
                try: data = os.read(incoming, min(16384, QUEUE_BYTES-len(pending_in)))
                except BlockingIOError: data = None
                if data == b"":
                    pending_in.clear(); process.stdin.close()
                    return process.wait(timeout=5)
                if data:
                    if not pending_in: progress_in = now
                    pending_in.extend(data)
            if downstream in ready:
                try: data = os.read(downstream, min(16384, QUEUE_BYTES-len(pending_out)))
                except BlockingIOError: data = None
                if data == b"":
                    source_open = False; pending_in.clear(); process.stdin.close()
                elif data:
                    if not pending_out: progress_out = now
                    pending_out.extend(data)
            for fd, pending in ((upstream, pending_in), (outgoing, pending_out)):
                if fd not in writable or not pending: continue
                try: count = os.write(fd, pending)
                except BlockingIOError: continue
                if count <= 0: raise OSError("client relay closed")
                del pending[:count]
                if fd == upstream: progress_in = time.monotonic()
                else: progress_out = time.monotonic()
    finally:
        if process is not None:
            process.stdin.close(); process.stdout.close()
            # Closing the sole service-input writer happens before waiting for
            # systemd-run. Never stop a unit by name: a rejected duplicate must
            # not terminate another caller's admitted session.
            try: process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                with contextlib.suppress(ProcessLookupError): os.killpg(process.pid, signal.SIGKILL)
                process.wait(timeout=3)
        for fd, blocking in original.items(): os.set_blocking(fd, blocking)


def main():
    launch = launch_module()
    try:
        if len(sys.argv) != 3: raise ValueError("release pin and control directory required")
        launch.configure_process()
        args, env = command(Path(__file__).absolute().parent.parent, sys.argv[1], sys.argv[2], os.environ, launch)
        # The fixed transient unit name atomically admits one session per user.
        # A competing start fails; it cannot replace or stop the existing unit.
        result = relay(args, env)
        if result != 0: raise ValueError("service closed with failure")
    except (OSError, ValueError, RecursionError, subprocess.TimeoutExpired, launch.LaunchError, launch.LaunchInterrupted):
        print("PB-MCP contained desktop session could not start; check the local installation and user manager.", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__": main()

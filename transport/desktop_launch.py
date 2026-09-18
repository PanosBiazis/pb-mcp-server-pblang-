"""Fixed Linux release/pipe/process boundary; product UI and policy are PBLang.

The local client pins SHA256.json outside this release. No shell, endpoint,
command choice, credential on argv, auto-approval or reconnect is offered.
"""
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import resource
import signal
import socket
import stat
import subprocess
import sys
import tempfile


REQUIRED = {
    "transport/desktop_launch.py", "transport/desktop_guard.py", "transport/desktop_service.py",
    "pblang/target/release/pblang",
    "pb-mcp-server/tools/desktop_worker.sapp",
    "pb-mcp-server/tools/desktop_operator.sapp",
    "pb-mcp-server/src/desktop_worker.sapp",
    "pb-mcp-server/src/desktop_operator.sapp",
    "pb-mcp-server/src/desktop_operator_gtk.sapp",
    "pb-mcp-server/transport/operator_gtk_abi.so",
    "pb-mcp-server/pblang.toml", "pb-mcp-server/pblang.lock",
    "pbremote/pblang.toml", "pbremote/pblang.lock",
    "pblang/stdlib/master_control.sapp",
    "transport/desktop_enroll.py", "pb-mcp-server/tools/desktop_enrollment.sapp",
    "pb-mcp-server/src/desktop_enrollment.sapp", "pb-mcp-server/src/desktop_enrollment_gtk.sapp",
    "pb-mcp-server/src/desktop_gtk.sapp",
}
MAX_TOTAL = 256 * 1024 * 1024


class LaunchError(Exception):
    pass


class LaunchInterrupted(BaseException):
    # A local termination signal must unwind through the guard's cleanup, not
    # be mistaken for a recoverable pipe OSError inside its event loop.
    pass


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result: raise LaunchError("duplicate release property")
        result[key] = value
    return result


def _directory(path, mode=0o500):
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != mode:
        raise LaunchError("invalid private directory")


def _read(path, maximum, mode=0o400, hash_only=False):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    try:
        before = os.fstat(fd)
        if (not stat.S_ISREG(before.st_mode) or before.st_uid != os.getuid()
                or stat.S_IMODE(before.st_mode) != mode or before.st_nlink != 1
                or before.st_size > maximum):
            raise LaunchError("invalid private file")
        parts = []; remaining = maximum + 1
        digest = hashlib.sha256() if hash_only else None
        while remaining:
            chunk = os.read(fd, min(65536, remaining))
            if not chunk: break
            remaining -= len(chunk)
            if hash_only: digest.update(chunk)
            else: parts.append(chunk)
        after = os.fstat(fd)
        if not remaining or (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (after.st_size, after.st_mtime_ns, after.st_ctime_ns):
            raise LaunchError("file changed while reading")
        if hash_only: return digest.hexdigest(), maximum + 1 - remaining
        return b"".join(parts)
    finally:
        os.close(fd)


def verify(root, expected):
    """No release module/native library is loaded until the entire inventory passes."""
    if sys.platform != "linux" or platform.machine() != "x86_64":
        raise LaunchError("verified desktop release requires Linux x86_64")
    if not re.fullmatch(r"[0-9a-f]{64}", expected): raise LaunchError("invalid external release pin")
    root = Path(root).absolute()
    if root != root.resolve(): raise LaunchError("release path contains a symlink")
    _directory(root)
    raw = _read(root / "SHA256.json", 1048576)
    if hashlib.sha256(raw).hexdigest() != expected: raise LaunchError("release pin mismatch")
    manifest = json.loads(raw, object_pairs_hook=_object)
    if type(manifest) is not dict or set(manifest) != {"format", "files"} or manifest["format"] != "pb_mcp.desktop-release.v1":
        raise LaunchError("invalid release manifest")
    files = manifest["files"]
    if type(files) is not dict or not REQUIRED <= set(files) or len(files) > 4096:
        raise LaunchError("incomplete release inventory")
    expected_dirs = set(); total = 0
    for relative, entry in files.items():
        p = PurePosixPath(relative)
        if (type(relative) is not str or p.is_absolute() or str(p) != relative
                or ".." in p.parts or "\\" in relative or relative == "SHA256.json"
                or not re.fullmatch(r"[A-Za-z0-9_./-]+", relative)):
            raise LaunchError("invalid release member name")
        if type(entry) is not dict or set(entry) != {"bytes", "sha256"} or type(entry["bytes"]) is not int or not 0 <= entry["bytes"] <= 134217728 or type(entry["sha256"]) is not str or not re.fullmatch(r"[0-9a-f]{64}", entry["sha256"]):
            raise LaunchError("invalid release member digest")
        total += entry["bytes"]
        if total > MAX_TOTAL: raise LaunchError("release size exceeded")
        for parent in p.parents:
            if str(parent) != ".": expected_dirs.add(str(parent))
    actual_files = set(); actual_dirs = set()
    def walk(base, prefix=""):
        for child in base.iterdir():
            relative = prefix + child.name; info = child.lstat()
            if stat.S_ISDIR(info.st_mode):
                if relative not in expected_dirs: raise LaunchError("unexpected release directory")
                _directory(child); actual_dirs.add(relative); walk(child, relative + "/")
            else:
                if relative != "SHA256.json" and relative not in files: raise LaunchError("unexpected release file")
                actual_files.add(relative)
    walk(root)
    if actual_files != set(files) | {"SHA256.json"} or actual_dirs != expected_dirs:
        raise LaunchError("release inventory mismatch")
    for relative, entry in files.items():
        mode = 0o500 if relative == "pblang/target/release/pblang" else 0o400
        digest, size = _read(root / relative, entry["bytes"], mode, hash_only=True)
        if size != entry["bytes"] or digest != entry["sha256"]:
            raise LaunchError("release member changed")
    return root


def _kill(process):
    if process is None: return
    # Do not poll/reap the group leader before killing its owned process group.
    with contextlib.suppress(ProcessLookupError): os.killpg(process.pid, signal.SIGKILL)
    process.wait(timeout=3)


def _display(environment):
    display = environment.get("DISPLAY", "")
    if not re.fullmatch(r":[0-9]{1,5}(?:\.[0-9]{1,3})?", display):
        raise LaunchError("local X11 display required")
    auth = Path(environment.get("XAUTHORITY", ""))
    if not auth.is_absolute() or auth != auth.resolve(): raise LaunchError("private X11 authority required")
    # Read only to verify metadata/bounds; no credential content is logged.
    _read(auth, 1048576, 0o600, hash_only=True)
    return {"DISPLAY": display, "XAUTHORITY": str(auth)}



def ui_environment(private, display, environment):
    ui_env = {"PATH": "/usr/bin:/bin", "HOME": str(private), "LANG": "C.UTF-8", **display,
              "TMPDIR": str(private), "GDK_BACKEND": "x11", "GSK_RENDERER": "cairo", "LP_NUM_THREADS": "1"}
    # Use only a local owner-private runtime directory. Never autolaunch a
    # session bus, connect to TCP D-Bus, or inherit arbitrary GTK modules.
    runtime = environment.get("XDG_RUNTIME_DIR", "")
    if runtime:
        runtime = Path(runtime)
        if not runtime.is_absolute() or runtime != runtime.resolve(): raise LaunchError("invalid runtime directory")
        _directory(runtime, 0o700)
        ui_env["XDG_RUNTIME_DIR"] = str(runtime)
        ui_env["DBUS_SESSION_BUS_ADDRESS"] = "unix:path=" + str(runtime / "bus")
    else:
        ui_env["DBUS_SESSION_BUS_ADDRESS"] = "unix:path=" + str(private / "no-bus")
    return ui_env

def run(root, expected, control, environment, incoming=0, outgoing=1):
    root = verify(root, expected)
    if not all(stat.S_ISFIFO(os.fstat(fd).st_mode) for fd in (incoming, outgoing)):
        raise LaunchError("local MCP input/output pipes required")
    display = _display(environment)
    control = Path(control).absolute()
    if control != control.resolve(): raise LaunchError("control path contains a symlink")
    _directory(control, 0o700)
    credential = _read(control / ".pb_master_control_unlock", 257, 0o600)
    try: token = credential.decode("utf-8").strip()
    except UnicodeError: raise LaunchError("invalid local enrollment") from None
    if not 8 <= len(token) <= 256 or any(ord(c) < 32 or ord(c) == 127 for c in token):
        raise LaunchError("local enrollment required")
    module = root / "transport/desktop_guard.py"
    spec = importlib.util.spec_from_file_location("pb_desktop_guard", module)
    guard = importlib.util.module_from_spec(spec); spec.loader.exec_module(guard)
    ui = None; left = right = None
    with tempfile.TemporaryDirectory(prefix="pb-desktop-launch-") as temporary:
        private = Path(temporary); session_control = private / "control"; session_control.mkdir(mode=0o700)
        fd = os.open(session_control / ".pb_master_control_unlock", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as out: out.write(credential)
        credential = None; token = None
        # A fixed private session HOME avoids arbitrary package/cache discovery.
        env = {"PATH": "/usr/bin:/bin", "HOME": str(private), "LANG": "C.UTF-8", **display,
               "PB_MASTER_CONTROL_HOME": str(session_control), "PB_MASTER_CONTROL": "1",
               "PB_MASTER_CONTROL_AUDIT": "events", "PB_INPUT_CONTROL": "1", "PB_INPUT_BACKEND": "x11"}
        ui_env = ui_environment(private, display, environment)
        binary = str(root / "pblang/target/release/pblang"); package = root / "pb-mcp-server"
        left, right = socket.socketpair()
        try:
            ui = subprocess.Popen(["/usr/bin/prlimit", "--as=1610612736", "--nofile=128", "--core=0", "--",
                binary, "run", "tools/desktop_operator.sapp", "--allow-all"], cwd=package, env=ui_env,
                stdin=right.fileno(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                start_new_session=True, close_fds=True)
            right.close(); right = None
            return guard.serve([binary, "run", "tools/desktop_worker.sapp", "--allow-all"],
                               package, env, left.fileno(), incoming, outgoing)
        finally:
            _kill(ui)
            if left is not None: left.close()
            if right is not None: right.close()



def configure_process():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    # The supervisor's soft ceiling is 512 MiB. The hard ceiling leaves room for
    # the fixed GTK child profile; otherwise prlimit cannot start that child.
    resource.setrlimit(resource.RLIMIT_AS, (536870912, 1610612736))
    resource.setrlimit(resource.RLIMIT_NOFILE, (128, 128))
    def terminated(signum, frame): raise LaunchInterrupted()
    signal.signal(signal.SIGTERM, terminated); signal.signal(signal.SIGINT, terminated)
    signal.signal(signal.SIGHUP, terminated)


def main():
    # Two trusted local arguments only. No worker, module or tool selection.
    if len(sys.argv) != 3: raise LaunchError("release pin and enrollment directory required")
    configure_process()
    root = Path(__file__).absolute().parent.parent
    run(root, sys.argv[1], sys.argv[2], os.environ)


if __name__ == "__main__":
    try: main()
    except (OSError, ValueError, RecursionError, LaunchError, LaunchInterrupted):
        # Avoid private paths, content and credentials in client-facing errors.
        print("PB-MCP desktop could not start or was closed; check local enrollment, display and release integrity.", file=sys.stderr)
        raise SystemExit(1)

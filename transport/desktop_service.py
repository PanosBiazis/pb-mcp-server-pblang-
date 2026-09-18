"""Fixed local systemd boundary for the PBLang desktop session.

No service, executable, shell fragment or property is accepted over MCP. The
installed account pins the release and supplies only its local control path.
"""
import importlib.util
import os
from pathlib import Path
import re
import sys


UNIT = "pb-mcp-desktop-session.service"
RUNTIME = "pb-mcp-desktop-session"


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


def main():
    launch = launch_module()
    try:
        if len(sys.argv) != 3: raise ValueError("release pin and control directory required")
        args, env = command(Path(__file__).absolute().parent.parent, sys.argv[1], sys.argv[2], os.environ, launch)
        # The fixed transient unit name atomically admits one session per user.
        # A competing start fails; it cannot replace or stop the existing unit.
        os.execve(args[0], args, env)
    except (OSError, ValueError, RecursionError, launch.LaunchError):
        print("PB-MCP contained desktop session could not start; check the local installation and user manager.", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__": main()

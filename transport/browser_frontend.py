"""Fixed Linux browser containment frontend; arguments come only from guard."""
import importlib.util
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).absolute().parent


def main():
    if len(sys.argv) != 4 or not re.fullmatch(r"pb-mcp-browser-[0-9a-f]{32}", sys.argv[3]):
        return 1
    spec = importlib.util.spec_from_file_location("parent_binding", ROOT / "documentation_child.py")
    binding = importlib.util.module_from_spec(spec); spec.loader.exec_module(binding)
    binding.bind_parent(sys.argv[1])
    engine = Path(sys.argv[2])
    if not engine.is_absolute():
        return 1
    command = ["/usr/bin/prlimit", "--core=0", "--nofile=1024", "--", "/usr/bin/systemd-run", "--user",
        "--scope", "--collect", "--quiet", "--unit=" + sys.argv[3], "-p", "MemoryMax=805306368",
        "-p", "MemorySwapMax=0", "-p", "TasksMax=256", "-p", "CPUQuota=100%", "-p", "RuntimeMaxSec=25s",
        "/usr/bin/bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--cap-drop", "ALL",
        "--ro-bind", "/usr", "/usr", "--ro-bind", "/lib", "/lib", "--ro-bind", "/lib64", "/lib64",
        "--ro-bind", str(engine), "/app", "--ro-bind", "/etc/fonts", "/etc/fonts",
        "--ro-bind", str(ROOT / "browser_bootstrap.py"), "/browser_bootstrap.py",
        "--proc", "/proc", "--dev", "/dev", "--size", "134217728", "--tmpfs", "/tmp",
        "--clearenv", "--setenv", "HOME", "/tmp", "--", "/usr/bin/python3", "-I", "-B", "/browser_bootstrap.py"]
    os.execv(command[0], command)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError):
        sys.exit(1)

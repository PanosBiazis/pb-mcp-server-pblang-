"""Linux parent lifetime boundary. Exec the fixed effect-denied PBLang worker."""
import ctypes
import os
from pathlib import Path
import signal
import sys


def bind_parent(expected):
    if sys.platform != "linux" or not expected.isascii() or not expected.isdecimal():
        raise ValueError("expected local parent required")
    parent = int(expected)
    if parent <= 1 or os.getppid() != parent:
        raise ValueError("parent no longer present")
    libc = ctypes.CDLL(None, use_errno=True)
    libc.prctl.argtypes = [ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong]
    libc.prctl.restype = ctypes.c_int
    if libc.prctl(1, signal.SIGKILL, 0, 0, 0) != 0 or os.getppid() != parent:
        raise ValueError("parent lifetime binding failed")


def main():
    try:
        if len(sys.argv) != 2:
            raise ValueError("expected parent required")
        bind_parent(sys.argv[1])
        root = Path(__file__).absolute().parent.parent
        os.execv("/usr/bin/prlimit", ["/usr/bin/prlimit", "--as=536870912", "--nofile=64", "--core=0", "--",
            str(root / "pblang"), "run", str(root / "tools/documentation_stdio.sapp"),
            "--deny-exec", "--deny-ffi", "--deny-net", "--deny-fs", "--deny-http", "--deny-sqlite",
            "--deny-spawn", "--deny-gfx", "--deny-env", "--allow-import"])
    except (OSError, ValueError):
        return 1


if __name__ == "__main__":
    sys.exit(main())

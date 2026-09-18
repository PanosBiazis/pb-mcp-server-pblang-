"""Expected-parent binding for the fixed effect-denied PBLang worker."""
import importlib.util
import os
from pathlib import Path
import sys


def main():
    if len(sys.argv) != 2:
        return 1
    root = Path(__file__).absolute().parent.parent
    spec = importlib.util.spec_from_file_location("parent_binding", root / "transport/documentation_child.py")
    binding = importlib.util.module_from_spec(spec); spec.loader.exec_module(binding)
    binding.bind_parent(sys.argv[1])
    command = ["/usr/bin/prlimit", "--as=536870912", "--nofile=64", "--core=0", "--", str(root / "pblang"),
        "run", str(root / "tools/browser_stdio.sapp"), "--deny-exec", "--deny-ffi", "--deny-net", "--deny-fs",
        "--deny-http", "--deny-sqlite", "--deny-spawn", "--deny-gfx", "--deny-env", "--allow-import"]
    os.execv(command[0], command)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError):
        sys.exit(1)

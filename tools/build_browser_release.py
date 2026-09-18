"""Build the isolated-browser MCP code closure; engine is admitted separately."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ("src/browser_inspection.sapp", "src/browser_protocol.sapp", "tools/browser_stdio.sapp",
    "transport/stdio_guard.py", "transport/browser_guard.py", "transport/browser_scope.py", "transport/browser_engine.py",
    "transport/browser_frontend.py", "transport/browser_bootstrap.py", "transport/browser_worker.py", "transport/documentation_child.py")


def build(destination, products=None):
    products = Path(products) if products is not None else ROOT.parent
    destination = Path(destination).absolute()
    if destination.exists() or destination.is_symlink():
        raise ValueError("new browser release directory required")
    with tempfile.TemporaryDirectory(prefix="pb-browser-build-", dir=destination.parent) as temporary:
        release = Path(temporary) / "release"; release.mkdir(mode=0o700)
        for name in SOURCES:
            target = release / name; target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(products / "pb-mcp-server" / name, target)
        binary = release / "pblang"; shutil.copy2(products / "pblang/target/release/pblang", binary); binary.chmod(0o700)
        (release / "pblang.toml").write_text('[package]\nname="pb-mcp-browser-pblang"\nversion="0.1.0"\nentry="tools/browser_stdio.sapp"\n')
        subprocess.run([str(binary), "build"], cwd=release, env={}, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
        # This closure has no dependencies: no local dependency paths exist to
        # publish. Refuse any machine root if retained lock behavior changes.
        lock = (release / "pblang.lock").read_text()
        if str(temporary) in lock or "/home/" in lock or "/media/" in lock:
            raise ValueError("nonportable browser fixture lock")
        shutil.rmtree(release / "target", ignore_errors=True)
        spec = importlib.util.spec_from_file_location("browser_release_guard", release / "transport/browser_guard.py")
        guard = importlib.util.module_from_spec(spec); spec.loader.exec_module(guard)
        actual = {p.relative_to(release).as_posix() for p in release.rglob("*") if p.is_file()}
        if actual != guard.FILES:
            raise ValueError("browser release inventory mismatch")
        hashes = {}
        for name in sorted(actual):
            path = release / name; hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
            path.chmod(0o500 if name == "pblang" else 0o400)
        raw = json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()
        (release / "SHA256.json").write_bytes(raw); (release / "SHA256.json").chmod(0o400)
        for base, folders, files in os.walk(release):
            Path(base).chmod(0o500)
        pin = hashlib.sha256(raw).hexdigest(); guard.pinned_command(release, pin)
        spec = importlib.util.spec_from_file_location("browser_publisher", ROOT / "tools/install_browser_engine.py")
        publisher = importlib.util.module_from_spec(spec); spec.loader.exec_module(publisher)
        try:
            publisher.publish_new_directory(release, destination)
        finally:
            if release.exists():
                for base, folders, files in os.walk(release):
                    Path(base).chmod(0o700)
        return {"manifest_sha256": pin, "files": len(hashes), "bytes": sum((destination / name).stat().st_size for name in hashes)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("destination")
    print(json.dumps(build(parser.parse_args().destination), sort_keys=True))

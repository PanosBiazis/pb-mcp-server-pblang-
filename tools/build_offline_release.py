"""Assemble the fixed offline tool/AST-parser closure; never install or connect."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("transport_polyglot_builder", ROOT / "tools/build_browser_release.py")
POLY = importlib.util.module_from_spec(spec); spec.loader.exec_module(POLY)
SOURCES = ("src/knowledge_compute_tools.sapp", "src/neural_preprocess.sapp", "src/source_graph.sapp",
           "src/offline_protocol.sapp", "tools/offline_stdio.sapp")


def build(destination, products=None):
    products = Path(products) if products is not None else ROOT.parent
    destination = Path(destination).absolute()
    if destination.exists() or destination.is_symlink(): raise ValueError("new release directory required")
    with tempfile.TemporaryDirectory(prefix="pb-offline-build-", dir=destination.parent) as temporary:
        temporary = Path(temporary); release = temporary / "release"; release.mkdir(mode=0o700)
        (release / "transport").mkdir()
        for name, source in POLY.extract_boundaries(products, "offline").items():
            (release / "transport" / (name + ".py")).write_text(source)
        for name in SOURCES:
            target = release / name; target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(products / "pb-mcp-server" / name, target)
        for name in ("tokenizer.sapp", "parser.sapp"):
            target = release / "stdlib/compiler" / name; target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(products / "pblang/stdlib/compiler" / name, target)
        binary = release / "pblang"; shutil.copy2(products / "pblang/target/release/pblang", binary); binary.chmod(0o700)
        (release / "pblang.toml").write_text('[package]\nname="pb-mcp-offline-pblang"\nversion="0.3.0"\nentry="tools/offline_stdio.sapp"\n[dependencies]\nstdlib={path="./stdlib"}\n')
        env = {"PATH": "/usr/bin:/bin", "HOME": str(temporary), "LANG": "C.UTF-8"}
        subprocess.run([str(binary), "build"], cwd=release, env=env, check=True, stdout=subprocess.DEVNULL, timeout=60)
        # Use PBLang's canonical publisher in a separate build-only package.
        # Its OS dependencies never become imports in the offline deployment.
        publisher = temporary / "publisher"; publisher.mkdir()
        copied = set()
        def publish_dependency(name):
            if name in copied: return
            path = Path(name)
            if path.is_absolute() or ".." in path.parts or path.suffix != ".sapp": raise ValueError("invalid publisher dependency")
            text = (products / "pblang/stdlib" / path).read_text()
            target = publisher / "stdlib" / path; target.parent.mkdir(parents=True, exist_ok=True); target.write_text(text)
            copied.add(name)
            for entry in re.findall(r'\bimport\s*\(\s*"([^"\n]+)"\s*\)', text):
                if not entry.startswith(("stdlib:", "stdlib/")): raise ValueError("unsupported publisher dependency")
                publish_dependency(entry[7:])
        publish_dependency("portable_lock.sapp")
        (publisher / "pblang.toml").write_text('[package]\nname="offline-lock-publisher"\nversion="0.1.0"\nentry="main.sapp"\n[dependencies]\nstdlib={path="./stdlib"}\n')
        (publisher / "main.sapp").write_text('let L=import("stdlib:portable_lock.sapp"); L.publish("."); L.publish(env_get("PB_OFFLINE_BUILD"));\n')
        subprocess.run([str(binary), "build"], cwd=publisher, env=env, check=True, stdout=subprocess.DEVNULL, timeout=60)
        subprocess.run([str(binary), "run", "main.sapp", "--allow-all"], cwd=publisher,
                       env=dict(env, PB_OFFLINE_BUILD=str(release)), check=True, stdout=subprocess.DEVNULL, timeout=30)
        shutil.rmtree(release / "target", ignore_errors=True)
        spec = importlib.util.spec_from_file_location("offline_guard_verify", release / "transport/stdio_guard.py")
        guard = importlib.util.module_from_spec(spec); spec.loader.exec_module(guard)
        actual = {p.relative_to(release).as_posix() for p in release.rglob("*") if p.is_file()}
        if actual != guard.FILES: raise ValueError("offline release inventory differs from the fixed closure")
        hashes = {}
        for name in sorted(actual):
            path = release / name
            if name.endswith((".lock", ".toml")) and str(temporary).encode() in path.read_bytes():
                raise ValueError("nonportable build metadata")
            hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
            path.chmod(0o500 if name == "pblang" else 0o400)
        raw = json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()
        (release / "SHA256.json").write_bytes(raw); (release / "SHA256.json").chmod(0o400)
        for p in release.rglob("*"):
            if p.is_dir(): p.chmod(0o500)
        guard.pinned_command(release)
        destination.mkdir(mode=0o700); os.rename(release, destination); destination.chmod(0o500)
        return {"manifest_sha256": hashlib.sha256(raw).hexdigest(), "files": len(hashes),
                "bytes": sum((destination / name).stat().st_size for name in hashes)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("destination")
    print(json.dumps(build(parser.parse_args().destination), sort_keys=True))

"""Build the isolated-browser MCP code closure; engine is admitted separately."""
import argparse
import hashlib
import importlib.util
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ("src/browser_inspection.sapp", "src/browser_protocol.sapp", "src/browser_image.sapp", "src/desktop_png.sapp", "tools/browser_stdio.sapp")


PROFILES = {'browser': ('browser_guard', 'browser_scope', 'browser_frontend', 'browser_bootstrap', 'browser_worker', 'browser_engine', 'stdio_guard', 'documentation_child'), 'documentation': ('stdio_guard', 'documentation_guard', 'documentation_https', 'documentation_child'), 'offline': ('stdio_guard',), 'desktop': ('desktop_launch', 'desktop_guard', 'desktop_enroll', 'desktop_service')}
PROFILES["desktop_abi"] = ("operator_gtk_abi",)
BOUNDARIES = PROFILES["browser"]

def extract_boundaries(products=None, profile="browser"):
    """Use PBLang's polyglot extractor, without executing the foreign blocks."""
    products = Path(products) if products is not None else ROOT.parent
    if profile not in PROFILES: raise ValueError("unknown transport profile")
    selected = PROFILES[profile]
    sources = {}
    for name in selected:
        path = products / "pb-mcp-server/transport" / (name + ".sapp")
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 262144:
            raise ValueError("invalid polyglot boundary source")
        sources[name] = path.read_text()
    with tempfile.TemporaryDirectory(prefix="pb-browser-polyglot-") as temporary:
        stage = Path(temporary); copied = set()
        def copy(name):
            if name in copied: return
            relative = Path(name)
            if relative.is_absolute() or ".." in relative.parts or relative.suffix != ".sapp":
                raise ValueError("invalid extraction dependency")
            source = (products / "pblang/stdlib" / relative).read_text()
            target = stage / "stdlib" / relative; target.parent.mkdir(parents=True, exist_ok=True); target.write_text(source)
            copied.add(name)
            for entry in re.findall(r'\bimport\s*\(\s*"([^"\n]+)"\s*\)', source):
                if not entry.startswith(("stdlib:", "stdlib/")): raise ValueError("unsupported extraction dependency")
                copy(entry[7:])
        copy("polyglot_build.sapp"); copy("portable_lock.sapp")
        shutil.copy2(products / "pb-mcp-server/src/transport_polyglot.sapp", stage / "extract.sapp")
        shutil.copy2(products / "pblang/tools/pblock.sapp", stage / "pblock.sapp")
        (stage / "pblang.toml").write_text('[package]\nname="browser-polyglot-extraction"\nversion="0.1.0"\nentry="main.sapp"\n[dependencies]\nstdlib={path="./stdlib"}\n')
        (stage / "main.sapp").write_text('let E=import("extract.sapp"); let request=json_parse(read_line()); print json_stringify(E.extract(request.sources, request.profile));\n')
        binary = products / "pblang/target/release/pblang"
        subprocess.run([str(binary), "build"], cwd=stage, env={}, check=True, capture_output=True, timeout=30)
        subprocess.run([str(binary), "run", "pblock.sapp", "--allow-all"], cwd=stage, env={}, check=True, capture_output=True, timeout=30)
        denials = ["--deny-" + item for item in ("exec", "ffi", "net", "fs", "http", "sqlite", "spawn", "gfx", "env")]
        result = subprocess.run([str(binary), "run", "main.sapp", *denials, "--allow-import"], cwd=stage, env={},
                                input=json.dumps({"sources": sources, "profile": profile}).encode() + b"\n", capture_output=True, timeout=30, check=True)
        if len(result.stdout) > 2097152:
            raise ValueError("polyglot extraction output bound")
        decoded = json.loads(result.stdout)
        if type(decoded) is not dict or set(decoded) != set(selected) or any(type(v) is not str for v in decoded.values()):
            raise ValueError("invalid polyglot extraction result")
        return decoded


def build(destination, products=None):
    products = Path(products) if products is not None else ROOT.parent
    destination = Path(destination).absolute()
    if destination.exists() or destination.is_symlink():
        raise ValueError("new browser release directory required")
    boundaries = extract_boundaries(products)
    with tempfile.TemporaryDirectory(prefix="pb-browser-build-", dir=destination.parent) as temporary:
        release = Path(temporary) / "release"; release.mkdir(mode=0o700)
        for name in SOURCES:
            target = release / name; target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(products / "pb-mcp-server" / name, target)
        (release / "transport").mkdir()
        for name, source in boundaries.items():
            (release / "transport" / (name + ".py")).write_text(source)
        (release / "stdlib").mkdir()
        shutil.copy2(products / "pblang/stdlib/flate.sapp", release / "stdlib/flate.sapp")
        binary = release / "pblang"; shutil.copy2(products / "pblang/target/release/pblang", binary); binary.chmod(0o700)
        (release / "pblang.toml").write_text('[package]\nname="pb-mcp-browser-pblang"\nversion="0.1.0"\nentry="tools/browser_stdio.sapp"\n[dependencies]\nstdlib={path="./stdlib"}\n')
        subprocess.run([str(binary), "build"], cwd=release, env={}, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
        env = {"PATH": "/usr/bin:/bin", "HOME": str(temporary), "LANG": "C.UTF-8"}
        publisher = Path(temporary) / "publisher"; publisher.mkdir()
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
        (publisher / "pblang.toml").write_text('[package]\nname="browser-lock-publisher"\nversion="0.1.0"\nentry="main.sapp"\n[dependencies]\nstdlib={path="./stdlib"}\n')
        (publisher / "main.sapp").write_text('let L=import("stdlib:portable_lock.sapp"); L.publish("."); L.publish(env_get("PB_BROWSER_BUILD"));\n')
        subprocess.run([str(binary), "build"], cwd=publisher, env=env, check=True, stdout=subprocess.DEVNULL, timeout=60)
        subprocess.run([str(binary), "run", "main.sapp", "--allow-all"], cwd=publisher,
                       env=dict(env, PB_BROWSER_BUILD=str(release)), check=True, stdout=subprocess.DEVNULL, timeout=30)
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

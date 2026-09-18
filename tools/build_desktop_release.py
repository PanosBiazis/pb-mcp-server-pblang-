"""Local release assembly only; PBLang owns all tool/UI/approval behavior.

Read trusted source trees, follow literal imports, compile the fixed OS ABI shim,
publish portable locks using PBLang, then freeze and hash the exact inventory.
No installation, client reconfiguration, secret creation or network operation.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("transport_polyglot_builder", ROOT / "tools/build_browser_release.py")
POLY = importlib.util.module_from_spec(spec); spec.loader.exec_module(POLY)


def build(destination, products=None):
    products = Path(products) if products else ROOT.parent
    destination = Path(destination).absolute()
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise ValueError("verified desktop build requires Linux x86_64")
    if destination.exists() or destination.is_symlink(): raise ValueError("new release directory required")
    with tempfile.TemporaryDirectory(prefix="pb-desktop-build-", dir=destination.parent) as temporary:
        stage = Path(temporary) / "release"; stage.mkdir(mode=0o700)
        copied = set()
        def copy(package, name):
            relative = PurePosixPath(name)
            if relative.is_absolute() or ".." in relative.parts or str(relative) != name or not name.endswith(".sapp"):
                raise ValueError("unsupported dependency path")
            key = package + "/" + name
            if key in copied: return
            source = products / key
            if source != source.resolve() or not source.is_file(): raise ValueError("literal dependency unavailable")
            text = source.read_text()
            target = stage / key; target.parent.mkdir(parents=True, exist_ok=True); target.write_text(text)
            copied.add(key)
            imports = re.findall(r'\bimport\s*\(\s*"([^"\n]+)"\s*\)', text)
            # A computed import cannot be guessed into an attested bundle.
            if len(imports) != len(re.findall(r'\bimport\s*\(', text)):
                raise ValueError("computed import requires explicit bundle support")
            for entry in imports:
                if entry.startswith("stdlib:"): copy("pblang", "stdlib/" + entry[7:])
                elif entry.startswith("pbremote:"): copy("pbremote", entry[9:])
                elif ":" in entry: raise ValueError("undeclared dependency")
                else: copy(package, entry)
        for entry in ("tools/desktop_worker.sapp", "tools/desktop_operator.sapp", "tools/desktop_enrollment.sapp"):
            copy("pb-mcp-server", entry)
        copy("pblang", "tools/pblock.sapp")
        binary = stage / "pblang/target/release/pblang"; binary.parent.mkdir(parents=True)
        shutil.copy2(products / "pblang/target/release/pblang", binary)
        binary.chmod(0o700)
        for name in ("pblang", "pbremote", "pb-mcp-server"):
            project = stage / name; project.mkdir(exist_ok=True)
            (project / "tools").mkdir(exist_ok=True)
            if name != "pblang":
                shutil.copy2(stage / "pblang/tools/pblock.sapp", project / "tools/pblock.sapp")
            manifest = '[package]\nname="' + name + '"\nversion="0.1.0"\nentry="main.sapp"\n[dependencies]\nstdlib={path="../pblang/stdlib"}\n'
            if name == "pb-mcp-server": manifest += 'pbremote={path="../pbremote"}\n'
            (project / "pblang.toml").write_text(manifest)
            (project / "main.sapp").write_text('print "desktop release build";\n')
        # The bootstrap manifest validator is also an explicit build dependency.
        copy("pblang", "stdlib/manifest_validate.sapp")
        env = {"PATH": "/usr/bin:/bin", "HOME": str(Path(temporary)), "LANG": "C.UTF-8"}
        for name in ("pblang", "pbremote", "pb-mcp-server"):
            project = stage / name
            for command in (("build",), ("run", "tools/pblock.sapp", "--allow-all")):
                subprocess.run([str(binary), *command], cwd=project, env=env, check=True,
                               stdout=subprocess.DEVNULL, timeout=60)
        native = stage / "pb-mcp-server/transport/operator_gtk_abi.so"; native.parent.mkdir()
        native_source = Path(temporary) / "operator_gtk_abi.c"
        native_source.write_text(POLY.extract_boundaries(products, "desktop_abi")["operator_gtk_abi"])
        subprocess.run(["/usr/bin/cc", "-shared", "-fPIC", "-O2", "-Wall", "-Wextra", "-Werror",
            "-Wl,-z,relro,-z,now", str(native_source),
            "-Wl,--no-as-needed", "-l:libgtk-4.so.1", "-o", str(native)], env=env, check=True, timeout=30)
        (stage / "transport").mkdir()
        for name, source in POLY.extract_boundaries(products, "desktop").items():
            (stage / "transport" / (name + ".py")).write_text(source)
        # Build outputs other than the retained runtime are not launch inputs.
        for name in ("pbremote", "pb-mcp-server"):
            shutil.rmtree(stage / name / "target", ignore_errors=True)
        files = {}
        for path in sorted(stage.rglob("*")):
            if path.is_file():
                relative = path.relative_to(stage).as_posix()
                data = path.read_bytes()
                if b"/tmp/pb-desktop-build-" in data and path.suffix in (".lock", ".toml"):
                    raise ValueError("nonportable build metadata")
                files[relative] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
                path.chmod(0o500 if path == binary else 0o400)
        raw = json.dumps({"format": "pb_mcp.desktop-release.v1", "files": files}, sort_keys=True, separators=(",", ":")).encode()
        (stage / "SHA256.json").write_bytes(raw); (stage / "SHA256.json").chmod(0o400)
        for path in sorted(stage.rglob("*"), reverse=True):
            if path.is_dir(): path.chmod(0o500)
        # Atomically reserve the name: never replace a pre-existing directory.
        destination.mkdir(mode=0o700)
        os.rename(stage, destination)
        destination.chmod(0o500)
        return {"manifest_sha256": hashlib.sha256(raw).hexdigest(), "files": len(files),
                "bytes": sum(value["bytes"] for value in files.values())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("destination")
    arguments = parser.parse_args()
    print(json.dumps(build(arguments.destination), sort_keys=True))

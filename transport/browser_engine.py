"""Local frozen Chrome engine admission; no download or process execution."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat

MAX_FILES = 512
MAX_BYTES = 536870912


def member_path(value):
    if type(value) is not str or len(value) > 240 or not re.fullmatch(r"[A-Za-z0-9_./-]+", value):
        raise ValueError("invalid engine member")
    parts = value.split("/")
    if any(p in ("", ".", "..") for p in parts) or value == "ENGINE.json":
        raise ValueError("invalid engine member")
    return PurePosixPath(value)


def strict_json(raw):
    def pairs(values):
        result = {}
        for key, value in values:
            if key in result:
                raise ValueError("duplicate engine property")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs)


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):
            value.update(chunk)
    return value.hexdigest()


def verify(root, pin):
    root = Path(root).absolute()
    if type(pin) is not str or re.fullmatch(r"[0-9a-f]{64}", pin) is None:
        raise ValueError("engine pin required")
    for parent in [root, *root.parents]:
        if parent.is_symlink():
            raise ValueError("engine symlink")
    info = root.stat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o500:
        raise ValueError("frozen owner-only engine directory required")
    manifest = root / "ENGINE.json"
    info = manifest.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o400 or info.st_size > 65536:
        raise ValueError("invalid engine manifest")
    raw = manifest.read_bytes()
    if hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError("engine pin mismatch")
    value = strict_json(raw)
    if type(value) is not dict or set(value) != {"format", "version", "source_url", "archive_sha256", "files"}:
        raise ValueError("invalid engine manifest fields")
    version = value["version"]
    if type(version) is not str or re.fullmatch(r"[0-9]{1,4}(\.[0-9]{1,6}){3}", version) is None:
        raise ValueError("invalid engine version")
    expected_url = "https://storage.googleapis.com/chrome-for-testing-public/" + version + "/linux64/chrome-headless-shell-linux64.zip"
    if value["format"] != "pb_mcp.chrome_engine.v1" or value["source_url"] != expected_url:
        raise ValueError("invalid engine provenance")
    if type(value["archive_sha256"]) is not str or not re.fullmatch(r"[0-9a-f]{64}", value["archive_sha256"]):
        raise ValueError("invalid archive digest")
    members = value["files"]
    if type(members) is not dict or not 1 <= len(members) <= MAX_FILES or "chrome-headless-shell" not in members:
        raise ValueError("invalid engine inventory")
    total = 0
    for name, entry in members.items():
        relative = member_path(name)
        if type(entry) is not dict or set(entry) != {"sha256", "bytes", "executable"} or type(entry["executable"]) is not bool:
            raise ValueError("invalid engine member record")
        if type(entry["bytes"]) is not int or entry["bytes"] < 0 or entry["bytes"] > MAX_BYTES:
            raise ValueError("invalid engine member size")
        total += entry["bytes"]
        if total > MAX_BYTES:
            raise ValueError("engine total size bound")
        path = root / relative
        for ancestor in [path, *path.parents]:
            if ancestor == root:
                break
            info = ancestor.lstat()
            if stat.S_ISLNK(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
                raise ValueError("invalid engine member ownership")
        info = path.lstat()
        expected_mode = 0o500 if entry["executable"] else 0o400
        if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != expected_mode or info.st_size != entry["bytes"]:
            raise ValueError("engine member changed")
        if type(entry["sha256"]) is not str or digest(path) != entry["sha256"]:
            raise ValueError("engine member digest mismatch")
    # All files are declared; directory symlinks and special files are refused
    # even when empty or not present in the manifest.
    actual = set()
    for directory, folders, files in os.walk(root, followlinks=False):
        for name in folders + files:
            path = Path(directory) / name
            info = path.lstat()
            if stat.S_ISLNK(info.st_mode) or not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
                raise ValueError("undeclared engine special member")
            if info.st_uid != os.getuid() or info.st_mode & 0o077:
                raise ValueError("invalid engine inventory ownership")
            if stat.S_ISDIR(info.st_mode) and stat.S_IMODE(info.st_mode) != 0o500:
                raise ValueError("engine directory is not frozen")
            if stat.S_ISREG(info.st_mode):
                actual.add(path.relative_to(root).as_posix())
    if actual != set(members) | {"ENGINE.json"} or not members["chrome-headless-shell"]["executable"]:
        raise ValueError("engine inventory mismatch")
    return {"version": version, "files": len(members), "bytes": total, "manifest_sha256": pin}

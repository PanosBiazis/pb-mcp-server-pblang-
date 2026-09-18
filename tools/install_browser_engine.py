"""Stage the official current Stable Linux64 headless engine; never run it."""
import argparse
import ctypes
import contextlib
import errno
import datetime
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import signal
import resource
import struct
import ssl
import stat
import tempfile
import time
import types
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("browser_polyglot_builder", ROOT / "tools/build_browser_release.py")
BUILDER = importlib.util.module_from_spec(spec); spec.loader.exec_module(BUILDER)
ENGINE = types.ModuleType("browser_engine"); ENGINE.__file__ = str(ROOT / "transport/browser_engine.py")
exec(compile(BUILDER.extract_boundaries()["browser_engine"], ENGINE.__file__, "exec"), ENGINE.__dict__)
METADATA = "https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions-with-downloads.json"
MAX_ARCHIVE = 268435456
PREFIX = "chrome-headless-shell-linux64/"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("engine redirects refused")


def download(url, output, limit, seconds):
    # Only the fixed metadata URL and the exact validated Stable artifact reach
    # this internal function. No caller URL, proxy, cookie or credential input.
    context = ssl.create_default_context(); context.minimum_version = ssl.TLSVersion.TLSv1_2
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect(), urllib.request.HTTPSHandler(context=context))
    deadline = time.monotonic() + seconds
    request = urllib.request.Request(url, headers={"Accept-Encoding": "identity", "User-Agent": "PB-MCP-engine-admission/1.0"})
    with opener.open(request, timeout=15) as response:
        if response.status != 200 or response.geturl() != url or response.headers.get("Content-Encoding", "identity") != "identity":
            raise ValueError("invalid engine HTTP response")
        lengths = response.headers.get_all("Content-Length", [])
        if len(lengths) > 1 or (lengths and (not lengths[0].isascii() or not lengths[0].isdigit() or int(lengths[0]) > limit)):
            raise ValueError("engine download size bound")
        total = 0
        with output.open("xb") as stream:
            while True:
                if time.monotonic() >= deadline:
                    raise TimeoutError("engine download deadline")
                chunk = response.read(min(65536, limit + 1 - total))
                if not chunk:
                    break
                total += len(chunk)
                if total > limit:
                    raise ValueError("engine download size bound")
                stream.write(chunk)
        if lengths and total != int(lengths[0]):
            raise ValueError("incomplete engine download")


def stable_metadata(raw):
    value = ENGINE.strict_json(raw)
    timestamp = datetime.datetime.fromisoformat(value["timestamp"].replace("Z", "+00:00"))
    now = datetime.datetime.now(datetime.timezone.utc)
    if timestamp.tzinfo is None or not -300 <= (now - timestamp).total_seconds() <= 172800:
        raise ValueError("fresh Stable metadata required")
    stable = value["channels"]["Stable"]
    version = stable["version"]
    if stable["channel"] != "Stable" or type(version) is not str or not re.fullmatch(r"[0-9]{1,4}(\.[0-9]{1,6}){3}", version):
        raise ValueError("invalid Stable version")
    matches = [entry for entry in stable["downloads"]["chrome-headless-shell"] if entry["platform"] == "linux64"]
    expected = "https://storage.googleapis.com/chrome-for-testing-public/" + version + "/linux64/chrome-headless-shell-linux64.zip"
    if len(matches) != 1 or matches[0]["url"] != expected:
        raise ValueError("invalid Stable artifact URL")
    return version, expected


def archive_preflight(archive):
    # Bound central-directory parsing before ZipFile allocates its member list.
    with archive.open("rb") as stream:
        stream.seek(0, 2); size = stream.tell()
        if size > MAX_ARCHIVE or size < 22:
            raise ValueError("engine archive size bound")
        stream.seek(max(0, size - 65557)); tail = stream.read(65557)
    offset = tail.rfind(b"PK\x05\x06")
    if offset < 0 or len(tail) - offset < 22:
        raise ValueError("engine archive directory missing")
    signature, disk, central_disk, disk_count, count, directory_bytes, directory_offset, comment = struct.unpack_from("<4s4H2LH", tail, offset)
    absolute = size - len(tail) + offset
    if (disk != 0 or central_disk != 0 or disk_count != count or not 1 <= count <= ENGINE.MAX_FILES + 64
        or directory_bytes > 1048576 or directory_offset + directory_bytes != absolute
        or offset + 22 + comment != len(tail)):
        raise ValueError("engine archive directory bound")


def extract(archive, destination):
    archive_preflight(archive)
    members = {}; seen = set(); total = 0
    with zipfile.ZipFile(archive) as zipped:
        entries = zipped.infolist()
        if not 1 <= len(entries) <= ENGINE.MAX_FILES + 64:
            raise ValueError("engine archive entry count")
        for entry in entries:
            if entry.flag_bits & 1 or entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                raise ValueError("unsupported engine archive member")
            if not entry.filename.startswith(PREFIX) or entry.filename != entry.orig_filename:
                raise ValueError("engine archive path refused")
            name = entry.filename[len(PREFIX):]
            if entry.is_dir():
                name = name[:-1]
            if not name and entry.is_dir():
                continue
            relative = ENGINE.member_path(name)
            if name in seen:
                raise ValueError("duplicate engine archive member")
            seen.add(name)
            mode = (entry.external_attr >> 16) & 0xFFFF
            kind = stat.S_IFMT(mode)
            if entry.is_dir():
                if kind not in (0, stat.S_IFDIR) or entry.file_size != 0:
                    raise ValueError("invalid engine archive directory")
                (destination / relative).mkdir(parents=True, exist_ok=True)
                continue
            if kind not in (0, stat.S_IFREG) or entry.file_size < 0:
                raise ValueError("engine archive special file refused")
            total += entry.file_size
            if total > ENGINE.MAX_BYTES or len(members) >= ENGINE.MAX_FILES:
                raise ValueError("engine archive expanded size bound")
            path = destination / relative; path.parent.mkdir(parents=True, exist_ok=True)
            count = 0; digest = hashlib.sha256()
            with zipped.open(entry) as incoming, path.open("xb") as outgoing:
                while True:
                    chunk = incoming.read(min(1048576, entry.file_size + 1 - count))
                    if not chunk:
                        break
                    count += len(chunk)
                    if count > entry.file_size:
                        raise ValueError("engine archive member expansion mismatch")
                    outgoing.write(chunk); digest.update(chunk)
            if count != entry.file_size:
                raise ValueError("engine archive member truncated")
            executable = bool(mode & 0o111)
            members[name] = {"sha256": digest.hexdigest(), "bytes": count, "executable": executable}
            path.chmod(0o500 if executable else 0o400)
    if "chrome-headless-shell" not in members or not members["chrome-headless-shell"]["executable"]:
        raise ValueError("engine executable missing")
    return members


def publish_new_directory(source, destination):
    # Linux atomic no-replace publication. A frozen directory needs owner write
    # permission while its parent link changes; freeze it again before return.
    libc = ctypes.CDLL(None, use_errno=True)
    rename = libc.renameat2
    rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    rename.restype = ctypes.c_int
    source.chmod(0o700)
    if rename(-100, os.fsencode(source), -100, os.fsencode(destination), 1) != 0:
        number = ctypes.get_errno()
        source.chmod(0o500)
        if number == errno.EEXIST:
            raise ValueError("engine destination already exists")
        raise OSError(number, "engine publication failed")
    destination.chmod(0o500)


def _install(destination):
    destination = Path(destination).absolute()
    if destination.exists() or destination.is_symlink():
        raise ValueError("new engine directory required")
    with tempfile.TemporaryDirectory(prefix=".pb-engine-stage-", dir=destination.parent) as temporary:
        temporary = Path(temporary)
        metadata = temporary / "stable.json"; archive = temporary / "engine.zip"; release = temporary / "release"
        download(METADATA, metadata, 262144, 30)
        version, url = stable_metadata(metadata.read_bytes())
        download(url, archive, MAX_ARCHIVE, 180)
        release.mkdir(mode=0o700)
        try:
            members = extract(archive, release)
            manifest = {"format": "pb_mcp.chrome_engine.v1", "version": version, "source_url": url,
                        "archive_sha256": ENGINE.digest(archive), "files": members}
            raw = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
            (release / "ENGINE.json").write_bytes(raw); (release / "ENGINE.json").chmod(0o400)
            for base, folders, files in os.walk(release):
                Path(base).chmod(0o500)
            pin = hashlib.sha256(raw).hexdigest()
            result = ENGINE.verify(release, pin)
            publish_new_directory(release, destination)
            ENGINE.verify(destination, pin)
            return result
        finally:
            if release.exists():
                for base, folders, files in os.walk(release):
                    Path(base).chmod(0o700)


@contextlib.contextmanager
def install_deadline(seconds=300):
    # Main-thread Linux installer only. This also bounds blocking libc DNS and
    # ZIP parsing; it does not rely only on per-socket read timeouts.
    if signal.getitimer(signal.ITIMER_REAL) != (0.0, 0.0):
        raise ValueError("installer cannot replace an active process deadline")
    def expired(signum, frame):
        raise TimeoutError("engine installation deadline")
    previous = signal.signal(signal.SIGALRM, expired)
    try:
        signal.setitimer(signal.ITIMER_REAL, seconds)
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def install(destination):
    with install_deadline():
        return _install(destination)


if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_AS, (536870912, 536870912))
    parser = argparse.ArgumentParser(); parser.add_argument("destination")
    print(json.dumps(install(parser.parse_args().destination), sort_keys=True))

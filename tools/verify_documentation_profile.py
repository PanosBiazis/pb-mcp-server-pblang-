"""Verify a frozen local profile. --live opts into five fixed public GETs."""
import argparse
import hashlib
import json
from pathlib import Path
import select
import subprocess
import time


def verify(root, pin, live=False):
    root = Path(root).absolute()
    if hashlib.sha256((root / "SHA256.json").read_bytes()).hexdigest() != pin:
        raise ValueError("manifest mismatch")
    command = ["/usr/bin/python3", "-I", "-B", str(root / "transport/documentation_guard.py"),
               "--enable-fixed-documentation", pin]
    process = subprocess.Popen(command, cwd=root, env={}, stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    identifier = 0
    timings = []

    def call(method, params):
        nonlocal identifier
        identifier += 1
        start = time.perf_counter()
        process.stdin.write(json.dumps({"jsonrpc": "2.0", "id": identifier, "method": method, "params": params}).encode() + b"\n")
        process.stdin.flush()
        if not select.select([process.stdout], [], [], 35)[0]:
            raise ValueError("profile response deadline")
        raw = process.stdout.readline(2097153)
        if len(raw) > 2097152 or not raw.endswith(b"\n"):
            raise ValueError("profile output bounds")
        reply = json.loads(raw)
        assert reply.get("jsonrpc") == "2.0" and reply.get("id") == identifier and "kind" not in reply
        timings.append(time.perf_counter() - start)
        return reply

    try:
        init = call("initialize", {"protocolVersion": "2025-06-18"})
        assert init["result"]["serverInfo"]["name"] == "pb-mcp-documentation-pblang"
        listing = call("tools/list", {})["result"]["tools"]
        assert [tool["name"] for tool in listing] == ["documentation_sources", "documentation_fetch"]
        assert not listing[0]["annotations"]["openWorldHint"] and listing[1]["annotations"]["openWorldHint"]
        catalog = call("tools/call", {"name": "documentation_sources", "arguments": {}})["result"]["structuredContent"]
        assert len(catalog["sources"]) == 5 and not catalog["network_used"]
        invalid = call("tools/call", {"name": "documentation_fetch", "arguments": {"source_id": "https://localhost/"}})
        assert invalid["result"]["isError"]
        unavailable = call("tools/call", {"name": "execute_command", "arguments": {}})
        assert unavailable["error"]["code"] == -32601
        reports = []
        if live:
            for source in catalog["sources"]:
                response = call("tools/call", {"name": "documentation_fetch", "arguments": {"source_id": source["id"], "max_chars": 100}})
                result = response["result"]["structuredContent"]
                assert not response["result"]["isError"] and result["network_used"]
                assert result["source_url"] == source["url"] and len(result["document"]["text"]) == 100
                assert not result["credentials_sent"] and not result["content_executed"]
                reports.append({key: result[key] for key in ("source_id", "response_bytes", "sha256")})
            first = reports[0]
            continuation = call("tools/call", {"name": "documentation_fetch", "arguments": {
                "source_id": first["source_id"], "offset": 100, "max_chars": 100, "expected_sha256": first["sha256"]}})
            page = continuation["result"]["structuredContent"]
            assert page["offset"] == 100 and page["sha256"] == first["sha256"] and len(page["document"]["text"]) == 100
        assert call("ping", {})["result"] == {}
        process.stdin.close(); process.stdin = None
        extra, diagnostics = process.communicate(timeout=5)
        assert process.returncode == 0 and extra == b"" and diagnostics == b""
        return {"ok": True, "requests": identifier, "fixed_https_gets": 6 if live else 0,
                "elapsed_seconds": timings, "documents": reports, "manifest_sha256": pin}
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill(); process.communicate(timeout=5)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("release"); parser.add_argument("manifest_sha256")
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    print(json.dumps(verify(args.release, args.manifest_sha256, args.live), sort_keys=True))

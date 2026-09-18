"""Fixed public-document HTTPS boundary; no model, account, cache or file input.

PBLang owns selection/pagination/results. This temporary Linux OS boundary is
needed while the retained runtime cannot verify the directory/FFI contract of
the general network executor. It deliberately does not weaken that executor.
"""
import http.client
import importlib.util
from pathlib import Path
import ipaddress
import json
import resource
import socket
import ssl
import sys
import time

SOURCES = {
    "python-3.12-json": ("docs.python.org", "/3.12/_sources/library/json.rst.txt"),
    "python-3.12-sqlite3": ("docs.python.org", "/3.12/_sources/library/sqlite3.rst.txt"),
    "mcp-2025-06-18-transports": ("modelcontextprotocol.io", "/specification/2025-06-18/basic/transports.md"),
    "supabase-mcp-main": ("raw.githubusercontent.com", "/supabase/mcp/main/README.md"),
    "vercel-mcp-current": ("vercel.com", "/docs/agent-resources/vercel-mcp.md"),
}
MAX_BYTES = 131072


def public_addresses(host):
    answers = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM, proto=socket.IPPROTO_TCP)
    if not answers or len(answers) > 32:
        raise ValueError("DNS answer bound")
    out = []
    for family, kind, protocol, _, address in answers:
        ip = ipaddress.ip_address(address[0])
        if family not in (socket.AF_INET, socket.AF_INET6) or not ip.is_global or ip.is_multicast or ip.is_reserved:
            raise ValueError("public address required")
        if family == socket.AF_INET6 and (address[2] != 0 or address[3] != 0):
            raise ValueError("scoped address refused")
        if (family, address) not in out:
            out.append((family, address))
    if len(out) > 16:
        raise ValueError("DNS address bound")
    return out


def fetch(source_id):
    if type(source_id) is not str or source_id not in SOURCES:
        raise ValueError("unknown source")
    host, path = SOURCES[source_id]
    deadline = time.monotonic() + 15
    family, address = public_addresses(host)[0]
    context = ssl.create_default_context()
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    raw = socket.socket(family, socket.SOCK_STREAM, socket.IPPROTO_TCP)
    connection = None
    tls = None

    def remaining():
        value = deadline - time.monotonic()
        if value <= 0:
            raise TimeoutError("document deadline")
        return value

    try:
        raw.settimeout(min(5, remaining()))
        raw.connect(address)
        raw.settimeout(remaining())
        tls = context.wrap_socket(raw, server_hostname=host)
        if ipaddress.ip_address(tls.getpeername()[0]) != ipaddress.ip_address(address[0]):
            raise ValueError("peer mismatch")
        # The connected socket is already pinned and hostname-verified; no
        # automatic resolver, proxy, redirect or cookie jar is involved.
        connection = http.client.HTTPConnection(host, 443, timeout=remaining())
        connection.sock = tls
        tls.settimeout(remaining())
        connection.request("GET", path, headers={"Accept": "text/plain, text/markdown", "Accept-Encoding": "identity",
                                               "User-Agent": "PB-MCP-documentation/1.0", "Connection": "close"})
        tls.settimeout(remaining())
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError("document status")
        if response.getheader("Content-Encoding", "identity").strip().lower() not in ("", "identity"):
            raise ValueError("compressed response refused")
        if response.getheader("Content-Type", "").split(";", 1)[0].strip().lower() not in ("text/plain", "text/markdown", "text/x-rst"):
            raise ValueError("text response required")
        sizes = response.headers.get_all("Content-Length", [])
        transfers = response.headers.get_all("Transfer-Encoding", [])
        if len(sizes) > 1 or len(transfers) > 1 or (sizes and transfers):
            raise ValueError("ambiguous response framing")
        if sizes and (not sizes[0].isascii() or not sizes[0].isdigit() or int(sizes[0]) > MAX_BYTES):
            raise ValueError("response size bound")
        if transfers and transfers[0].strip().lower() != "chunked":
            raise ValueError("unsupported transfer encoding")
        body = bytearray()
        while not response.isclosed():
            tls.settimeout(remaining())
            chunk = response.read1(min(16384, MAX_BYTES + 1 - len(body)))
            if not chunk:
                break
            body.extend(chunk)
            if len(body) > MAX_BYTES:
                raise ValueError("response size bound")
        if sizes and len(body) != int(sizes[0]):
            raise ValueError("incomplete response")
        text = body.decode("utf-8", errors="strict")
        return {"ok": True, "transport_ok": True, "status": 200, "body_text": text, "body_bytes": len(body),
                "body_encoding": "utf-8", "tls_verification": True, "dns_pinned": True, "redirects_followed": False}
    finally:
        if connection is not None:
            connection.close()
        if tls is not None:
            tls.close()
        raw.close()


def main():
    # Run under the fixed external timeout command as well: libc DNS lookup
    # cannot be given a portable Python socket timeout.
    resource.setrlimit(resource.RLIMIT_AS, (134217728, 134217728))
    resource.setrlimit(resource.RLIMIT_CPU, (15, 15))
    resource.setrlimit(resource.RLIMIT_NOFILE, (32, 32))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    http.client._MAXLINE = 8192
    http.client._MAXHEADERS = 64
    try:
        if len(sys.argv) not in (2, 3):
            raise ValueError("one source identifier and optional parent required")
        if len(sys.argv) == 3:
            spec = importlib.util.spec_from_file_location("documentation_child", Path(__file__).absolute().with_name("documentation_child.py"))
            child = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(child)
            child.bind_parent(sys.argv[2])
        result = fetch(sys.argv[1])
    except (OSError, ValueError, TimeoutError, http.client.HTTPException):
        result = {"ok": False, "error": "fixed documentation HTTPS request failed"}
    sys.stdout.write(json.dumps(result, ensure_ascii=True, separators=(",", ":")) + "\n")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

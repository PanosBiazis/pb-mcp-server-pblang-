"""Fixed-target DNS policy and real test-owned TLS/HTTP behavior."""
import http.client
import importlib.util
from test_browser_polyglot import generated_transport
import json
from pathlib import Path
import socket
import socketserver
import ssl
import subprocess
import tempfile
import threading
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("documentation_https", generated_transport() / "documentation_https.py")
https = importlib.util.module_from_spec(spec)
spec.loader.exec_module(https)


class PolicyTests(unittest.TestCase):
    def answers(self, addresses):
        return [(socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", (ip, 443)) for ip in addresses]

    def test_unknown_source_never_resolves(self):
        with patch.object(https.socket, "getaddrinfo", side_effect=AssertionError("DNS forbidden")):
            for value in [None, "https://localhost/", "../file", "python-3.12-json\n", "--help"]:
                with self.assertRaises(ValueError): https.fetch(value)

    def test_dns_nonpublic_and_mixed_answers(self):
        for addresses in [["127.0.0.1"], ["10.0.0.1"], ["169.254.169.254"], ["100.64.0.1"],
                          ["224.0.0.1"], ["8.8.8.8", "192.168.1.1"], [], ["8.8.8.8"]*33]:
            with patch.object(https.socket, "getaddrinfo", return_value=self.answers(addresses)):
                with self.assertRaises(ValueError): https.public_addresses("fixture.invalid")
        with patch.object(https.socket, "getaddrinfo", return_value=self.answers(["8.8.8.8", "8.8.8.8"])):
            self.assertEqual(len(https.public_addresses("fixture.invalid")), 1)
        for ip, scope in [("::1", 0), ("fc00::1", 0), ("2001:db8::1", 0), ("2606:4700:4700::1111", 1)]:
            answer = [(socket.AF_INET6, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", (ip, 443, 0, scope))]
            with patch.object(https.socket, "getaddrinfo", return_value=answer):
                with self.assertRaises(ValueError): https.public_addresses("fixture.invalid")

    def test_cli_unknown_id_fixed_failure(self):
        ran = subprocess.run(["/usr/bin/python3", "-I", "-B", str(generated_transport() / "documentation_https.py"), "PRIVATE_MARKER"],
                             env={}, capture_output=True, timeout=5)
        self.assertEqual(ran.returncode, 1)
        self.assertFalse(json.loads(ran.stdout)["ok"])
        self.assertNotIn(b"PRIVATE_MARKER", ran.stdout + ran.stderr)


class LocalTLSTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="pb-document-tls-test-")
        root = Path(cls.temporary.name)
        cls.cert = root / "fixture-cert.pem"
        key = root / "fixture-key.pem"
        subprocess.run(["/usr/bin/openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
                        "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost",
                        "-keyout", str(key), "-out", str(cls.cert)], check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=10)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(cls.cert, key)
        cls.payload = b""
        cls.requests = []

        class Handler(socketserver.StreamRequestHandler):
            def handle(self):
                lines = []
                while True:
                    line = self.rfile.readline(8193)
                    if len(line) > 8192: return
                    lines.append(line)
                    if line in (b"\r\n", b"", b"\n"): break
                cls.requests.append(b"".join(lines))
                try: self.wfile.write(cls.payload)
                except (BrokenPipeError, ssl.SSLError): pass

        class Server(socketserver.ThreadingTCPServer):
            daemon_threads = True
            def get_request(self):
                sock, address = super().get_request()
                sock.settimeout(2)
                try: return context.wrap_socket(sock, server_side=True), address
                except Exception: sock.close(); raise
            def handle_error(self, request, client_address): pass

        cls.server = Server(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join(3)
        assert not cls.thread.is_alive()
        cls.temporary.cleanup()

    def run_fetch(self, response, trusted=True, host="localhost"):
        type(self).payload = response
        context = ssl.create_default_context(cafile=str(self.cert) if trusted else None)
        with patch.dict(https.SOURCES, {"fixture": (host, "/doc")}), \
             patch.object(https, "public_addresses", return_value=[(socket.AF_INET, self.server.server_address)]), \
             patch.object(https.ssl, "create_default_context", return_value=context):
            return https.fetch("fixture")

    def test_real_tls_text_no_credentials(self):
        body = "test β documentation".encode()
        result = self.run_fetch(b"HTTP/1.1 200 OK\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Length: " +
                                str(len(body)).encode() + b"\r\nConnection: close\r\n\r\n" + body)
        self.assertEqual(result["body_text"], body.decode())
        self.assertEqual(result["body_bytes"], len(body))
        self.assertTrue(result["tls_verification"] and result["dns_pinned"])
        request = self.requests[-1].lower()
        self.assertTrue(request.startswith(b"get /doc http/1.1\r\n"))
        self.assertNotIn(b"authorization:", request)
        self.assertNotIn(b"cookie:", request)

    def test_cert_and_hostname_verification(self):
        for options in [{"trusted": False}, {"host": "wrong.invalid"}]:
            with self.assertRaises(ssl.SSLCertVerificationError): self.run_fetch(b"", **options)

    def test_refused_status_redirect_and_framing(self):
        responses = [
            b"HTTP/1.1 302 Found\r\nLocation: https://127.0.0.1/private\r\nContent-Length: 0\r\n\r\n",
            b"HTTP/1.1 500 Error\r\nContent-Length: 0\r\n\r\n",
            b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: 0\r\n\r\n",
            b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Encoding: gzip\r\nContent-Length: 0\r\n\r\n",
            b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 1\r\nContent-Length: 2\r\n\r\nx",
            b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 1\r\nTransfer-Encoding: chunked\r\n\r\nx",
            b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 131073\r\n\r\n",
            b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 9\r\n\r\nx",
            b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 1\r\n\r\n\xff",
            b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\n" + b"x"*131073,
        ]
        for response in responses:
            before = len(self.requests)
            with self.assertRaises((ValueError, OSError, http.client.HTTPException)):
                self.run_fetch(response)
            self.assertEqual(len(self.requests), before + 1, "no redirect or retry")

    def test_valid_chunked_response(self):
        result = self.run_fetch(b"HTTP/1.1 200 OK\r\nContent-Type: text/markdown\r\nTransfer-Encoding: chunked\r\n\r\n4\r\ndocs\r\n0\r\n\r\n")
        self.assertEqual(result["body_text"], "docs")


if __name__ == "__main__": unittest.main()

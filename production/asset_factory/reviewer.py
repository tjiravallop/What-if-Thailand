"""Local review only. No routes execute a generation or arbitrary filesystem operations."""

import base64
import hmac
import ipaddress
import json
import os
import re
import sqlite3
import ssl
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from common import HERE, HOME, lock, require
from queue_store import connect, decide, records


def server(root, host, port, token=None):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, body, typ="application/json", code=200):
            self.send_response(code)
            self.send_header("Content-Type", typ)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; frame-ancestors 'none'; base-uri 'none'",
            )
            self.end_headers()
            self.wfile.write(body)

        def authorize(self):
            if self.headers.get("Host") != f"{host}:{self.server.server_port}":
                self.send_error(403)
                return False
            if token:
                expected = (
                    "Basic " + base64.b64encode(("owner:" + token).encode()).decode()
                )
                if not hmac.compare_digest(
                    self.headers.get("Authorization", ""), expected
                ):
                    self.send_response(401)
                    self.send_header("WWW-Authenticate", 'Basic realm="F3 review"')
                    self.end_headers()
                    return False
            return True

        def do_GET(self):
            if not self.authorize():
                return
            for route, file, typ in [
                ("/", "review.html", "text/html; charset=utf-8"),
                ("/review.js", "review.js", "text/javascript"),
                ("/review.css", "review.css", "text/css"),
            ]:
                if self.path == route:
                    return self.reply((HERE / file).read_bytes(), typ)
            with closing(connect(root)) as db:
                if self.path == "/decisions.json":
                    return self.reply(
                        json.dumps(records(db), ensure_ascii=False).encode()
                    )
                match = re.fullmatch(
                    r"/art/([0-9a-f]{64})/(image|black|white|alpha|reference).png",
                    self.path,
                )
                if match:
                    key, name = match.groups()
                    r = db.execute(
                        "select choice from jobs where key=?", (key,)
                    ).fetchone()
                    if r:
                        path = root / r["choice"] / key / (name + ".png")
                        if path.is_file():
                            return self.reply(path.read_bytes(), "image/png")
            self.send_error(404)

        def do_POST(self):
            if not self.authorize():
                return
            try:
                require(
                    self.path == "/decide" and self.headers.get("X-F3") == "review",
                    "Invalid action",
                )
                size = int(self.headers["Content-Length"])
                require(0 < size <= 4096, "Request too large")
                data = json.loads(self.rfile.read(size))
                with lock(HOME), closing(connect(root)) as db:
                    decide(
                        db,
                        root,
                        data["key"],
                        data["action"],
                        float(data["minutes"]),
                        data["leakage"],
                    )
                self.reply(b"{}")
            except (KeyError, TypeError, ValueError, OSError, sqlite3.Error) as e:
                self.reply(json.dumps(str(e)).encode(), code=409)

    return ThreadingHTTPServer((host, port), Handler)


def serve(root, lan, port):
    host = lan or "127.0.0.1"
    token = None
    if lan:
        addr = ipaddress.IPv4Address(lan)
        require(
            any(
                addr in ipaddress.ip_network(net)
                for net in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")
            ),
            "Private LAN only",
        )
        token = os.environ.get("F3_REVIEW_PASSWORD", "")
        require(
            len(token) >= 16 and token.isascii(),
            "Set random F3_REVIEW_PASSWORD (16+ ASCII)",
        )
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.load_cert_chain(os.environ["F3_CERT"], os.environ["F3_KEY"])
    with server(root, host, port, token) as http:
        if lan:
            http.socket = tls.wrap_socket(http.socket, server_side=True)
        print(
            ("https" if lan else "http") + "://" + host + ":" + str(http.server_port),
            flush=True,
        )
        http.serve_forever()

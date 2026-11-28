"""Observe only the bundled read-only fixture. No destination arguments."""
import errno
import hashlib
import json
import socket
import sqlite3
import sys
import threading
import time
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROUTES = {"/health": (200, b'{"status":"ok"}'), "/config": (200, b'{"mode":"read-only"}')}
MISSING = (404, b'{"status":"missing"}')
ROOT = Path(__file__).resolve().parent


def headers(body):
    return {"Content-Type": "application/json", "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff", "Content-Length": str(len(body))}


class Fixture(BaseHTTPRequestHandler):
    def do_GET(self):
        code, body = ROUTES.get(self.path, MISSING)
        self.send_response_only(code)
        for key, value in headers(body).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def observe():
    start = time.monotonic()
    observations = []
    with HTTPServer(("127.0.0.1", 0), Fixture) as service:
        host, port = service.socket.getsockname()
        if host != "127.0.0.1" or not port:
            raise ValueError("unexpected bind")
        worker = threading.Thread(target=service.serve_forever)
        worker.start()
        try:
            for path in (*ROUTES, "/expected-missing"):
                expected, body = ROUTES.get(path, MISSING)
                client = HTTPConnection(host, port, timeout=3)
                try:
                    client.request("GET", path)
                    response = client.getresponse()
                    raw = response.read()
                    if (response.status != expected or raw != body or
                            sorted(response.getheaders()) != sorted(headers(body).items())):
                        raise ValueError("unexpected response")
                    observations.append(dict(path=path, status=response.status,
                                             headers=dict(response.getheaders()), body=raw.decode()))
                finally:
                    client.close()
        finally:
            service.shutdown()
            worker.join()
    with socket.socket() as probe:
        probe.settimeout(2)
        closed = probe.connect_ex((host, port))
    if closed != errno.ECONNREFUSED:
        raise ValueError("close not confirmed")
    return dict(bind=[host, port], observations=observations, close_errno=closed,
                seconds=round(time.monotonic()-start, 6))


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("run", "restore"):
        sys.exit("usage: observe.py {run|restore} local-db-path")
    action, filename = sys.argv[1:]
    path = Path(filename).resolve()
    if path.is_relative_to(ROOT.parents[2]):
        sys.exit("database must be outside repository")
    mode = "rwc" if action == "run" else "ro"
    with sqlite3.connect(path.as_uri() + "?mode=" + mode, uri=True) as db:
        if action == "run":
            record = observe()
            record["baseline_sha256"] = hashlib.sha256((ROOT.parent / "report.json").read_bytes()).hexdigest()
            db.execute("CREATE TABLE IF NOT EXISTS web_observations (payload TEXT NOT NULL)")
            db.execute("INSERT INTO web_observations VALUES (?)", (json.dumps(record),))
        else:
            if db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                sys.exit("database integrity error")
            record = json.loads(db.execute("SELECT payload FROM web_observations ORDER BY rowid DESC LIMIT 1").fetchone()[0])
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()

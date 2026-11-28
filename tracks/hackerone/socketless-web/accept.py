"""Defensive smoke acceptance for a synthetic Unix-socket Web app."""
import ast
import base64
from http.client import HTTPResponse
from io import BytesIO
from collections import Counter
from contextlib import closing
import errno
from hashlib import sha256
from html import escape
from http.server import BaseHTTPRequestHandler
import json
import os
from pathlib import Path
import socket
import sqlite3
import stat
from types import SimpleNamespace
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

SOURCE = Path(__file__).resolve()
LO = "127.0.0.1"
HEADERS = {"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
           "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'"}

class App(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def respond(self, status, body, kind="application/json"):
        raw = body.encode()
        self.send_response(status)
        for key, value in (HEADERS | {"Content-Type": kind, "Content-Length": str(len(raw))}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(raw)
        with self.server.audit.open("a") as out:
            print(json.dumps({"method": self.command, "route": self.path if self.path in {"/","/inventory","/config","/expected-missing"} else "/[other]", "status": status}), file=out)

    def do_GET(self):
        if self.path in {"/", "/inventory"}:
            with closing(sqlite3.connect(self.server.db)) as db:
                rows = db.execute("SELECT label,count FROM inventory ORDER BY label").fetchall()
            if self.path == "/":
                items = "".join(f"<li>{escape(label)}: {count}</li>" for label, count in rows)
                return self.respond(200, f"<!doctype html><title>Fictional inventory</title><ul>{items}</ul>", "text/html; charset=utf-8")
            return self.respond(200, json.dumps(rows))
        if self.path == "/config":
            return self.respond(200, '{"transport":"pipe","debug":false,"data":"synthetic-only"}')
        return self.respond(404, '{"state":"expected-absent"}' if self.path == "/expected-missing" else '{"state":"unknown-route"}')

    def do_POST(self):
        if self.path != "/inventory" or self.headers.get("Content-Type") != "application/json":
            return self.respond(400, '{"state":"unsupported-application-request"}')
        try:
            n = int(self.headers.get("Content-Length", ""))
            if not 1 <= n <= 256:
                raise ValueError("bad size")
            row = json.loads(self.rfile.read(n))
            if (not isinstance(row, dict) or set(row) != {"label", "count"}
                or row["label"] not in ("Demo pens", "Demo clips") or type(row["count"]) is not int
                or not 0 <= row["count"] <= 100):
                raise ValueError("bad inventory record")
        except (ValueError, TypeError):
            return self.respond(422, '{"state":"invalid-form"}')
        try:
            with closing(sqlite3.connect(self.server.db)) as db, db:
                db.execute("INSERT INTO inventory(label,count) VALUES (?,?)", (row["label"], row["count"]))
        except sqlite3.IntegrityError:
            return self.respond(409, '{"state":"existing-record"}')
        return self.respond(201, '{"state":"stored"}')

class PipeHTTP:
    """A bounded standard-I/O adapter; no socket or host listener is created."""
    def __init__(self, raw):
        self.raw = raw

    def makefile(self, _mode, *_args):
        return BytesIO(self.raw)

    def sendall(self, block):
        self.output.write(block)

def serve(root):
    os.umask(0o077)
    dbpath = root / "inventory.db"
    with closing(sqlite3.connect(dbpath)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS inventory(label TEXT PRIMARY KEY,count INTEGER NOT NULL)")
    app = SimpleNamespace(db=dbpath, audit=root / "audit.jsonl")
    for line in sys.stdin.buffer:
        raw = base64.b64decode(line.strip(), validate=True)
        if len(raw) > 2048:
            raise ValueError("request exceeds fixture budget")
        transport = PipeHTTP(raw)
        transport.output = BytesIO()
        App(transport, None, app)
        print(base64.b64encode(transport.output.getvalue()).decode(), flush=True)

def exchange(server, method, route, body):
    text = f"{method} {route} HTTP/1.0\r\nHost: fixture.invalid\r\n"
    if body is not None:
        text += f"Content-Type: application/json\r\nContent-Length: {len(body.encode())}\r\n"
    raw = (text + "\r\n" + (body or "")).encode()
    server.stdin.write(base64.b64encode(raw) + b"\n")
    server.stdin.flush()
    response = HTTPResponse(PipeHTTP(base64.b64decode(server.stdout.readline())))
    response.begin()
    headers = {k.lower():v for k,v in response.getheaders()}
    return response.status, headers, response.read().decode()

def static_controls():
    tree = ast.parse(SOURCE.read_text())
    app = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "App")
    write = next(n for n in ast.walk(app) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                 and n.func.attr == "execute" and isinstance(n.args[0], ast.Constant)
                 and str(n.args[0].value).startswith("INSERT "))
    return {"bound_sql_write": "VALUES (?,?)" in write.args[0].value and len(write.args) == 2 and isinstance(write.args[1], ast.Tuple),
            "escaped_html_call_present": any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "escape" for n in ast.walk(app)),
            "pipe_serve_has_no_socket_construction": not any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in {"socket","bind","listen"} for n in ast.walk(next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "serve")))}

def child(parent_net, parent_port):
    begin = time.monotonic()
    assert os.readlink("/proc/self/ns/net") != parent_net and os.getpid() == 1
    ifaces = [line.split(":", 1)[0].strip() for line in Path("/proc/net/dev").read_text().splitlines()[2:]]
    ipv4 = Path("/proc/net/route").read_text().splitlines()[1:]
    v6 = Path("/proc/net/ipv6_route")
    ipv6 = [line for line in v6.read_text().splitlines() if line.split()[-1] != "lo"] if v6.exists() else []
    assert ifaces == ["lo"] and not ipv4 and not ipv6
    with socket.socket() as canary:
        canary.settimeout(1)
        blocked = canary.connect_ex((LO, parent_port))
    assert blocked in {errno.ENETUNREACH, errno.ECONNREFUSED, errno.EHOSTUNREACH}
    with TemporaryDirectory(prefix="h1app-", dir="/tmp") as name:
        root = Path(name)
        assert stat.S_IMODE(root.stat().st_mode) == 0o700
        server = subprocess.Popen([sys.executable, "-B", str(SOURCE), "_serve", name],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        try:
            form = '{"label":"Demo pens","count":4}'
            invalid = '{"label":"Demo pens","count":-1}'
            cases = [("GET","/",None,200),("GET","/inventory",None,200),
                     ("POST","/inventory",form,201),("POST","/inventory",form,409),
                     ("POST","/inventory",invalid,422),("GET","/inventory",None,200),
                     ("GET","/",None,200),("GET","/config",None,200),("GET","/expected-missing",None,404)]
            observations = []
            for i,(method,route,payload,expect) in enumerate(cases):
                status,headers,body = exchange(server,method,route,payload)
                assert status == expect
                assert all(headers[k.lower()] == v for k,v in HEADERS.items())
                assert headers["content-type"] == ("text/html; charset=utf-8" if route == "/" else "application/json")
                if route == "/":
                    assert ("Demo pens: 4" in body) == (i == 6)
                if i in (1,5):
                    assert json.loads(body) == ([] if i == 1 else [["Demo pens",4]])
                if route == "/config":
                    assert json.loads(body) == {"transport":"pipe","debug":False,"data":"synthetic-only"}
                if route == "/expected-missing":
                    assert json.loads(body) == {"state":"expected-absent"}
                observations.append({"method":method,"route":route,"status":status})
            audit = root / "audit.jsonl"
            for _ in range(30):
                if audit.exists() and len(audit.read_text().splitlines()) == len(observations):
                    break
                time.sleep(.02)
            logs = json.loads(subprocess.check_output(["jq","-s",".",str(audit)]))
            assert logs == observations
            assert Counter(x["status"] for x in logs) == Counter({200:5,201:1,409:1,422:1,404:1})
            with closing(sqlite3.connect(root / "inventory.db")) as src, closing(sqlite3.connect(root / "backup.db")) as dst:
                src.backup(dst)
            with closing(sqlite3.connect((root / "backup.db").as_uri() + "?mode=ro", uri=True)) as db:
                assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
                assert db.execute("SELECT label,count FROM inventory").fetchall() == [("Demo pens",4)]
            code = static_controls()
            assert all(code.values())
        finally:
            server.stdin.close()
            server.stdout.close()
            try:
                assert server.wait(timeout=3) == 0
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()
                raise
    assert not root.exists()
    result = {"scope":"synthetic-owned-defensive-lab", "tests":"passed", "transport":"HTTP parsing over standard I/O; no listener",
              "isolation":{"netns_distinct":True,"pid_namespace_init":True,"ipv6_table_present":v6.exists(),"interfaces":ifaces,"ipv4_routes":len(ipv4),
                           "ipv6_non_loopback_routes":len(ipv6),"parent_canary_positive":True,
                           "parent_canary_from_child":errno.errorcode[blocked], "dir_mode":"0700",
                           "server_exit":0,"scratch_removed":True},
              "http":observations,"server_logs":logs,"classification":{"normal":6,"expected_business_rejections":2,"expected_404_false_alert":1},
              "targeted_ast_controls":code,"sqlite":{"rows_restored":1,"integrity":"ok"},
              "tool_versions":{"python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version,
                               "http_client":"Python http.client",
                               "jq":subprocess.check_output(["jq","--version"],text=True).strip()},
              "wall_seconds":round(time.monotonic()-begin,6),"billing":"unknown; existing tools only",
              "source_sha256":sha256(SOURCE.read_bytes()).hexdigest()}
    print(json.dumps(result,indent=2,sort_keys=True))

def main():
    if len(sys.argv) == 3 and sys.argv[1] == "_serve":
        return serve(Path(sys.argv[2]))
    if len(sys.argv) == 4 and sys.argv[1] == "_child":
        return child(sys.argv[2],int(sys.argv[3]))
    if len(sys.argv) != 1:
        raise SystemExit("No target accepted")
    with socket.socket() as marker:
        marker.bind((LO,0))
        marker.listen(1)
        with socket.create_connection(marker.getsockname(),timeout=1), closing(marker.accept()[0]):
            pass
        subprocess.run(["unshare","--user","--map-root-user","--net","--pid","--fork","--kill-child",sys.executable,"-B",str(SOURCE),
                        "_child",os.readlink("/proc/self/ns/net"),str(marker.getsockname()[1])],check=True,timeout=20)

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Acceptance requires enabled assertions")
    main()

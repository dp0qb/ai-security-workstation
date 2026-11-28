import hashlib
import http.client
import io
import json
import os
import subprocess
import sys


def app():
    incoming = sys.stdin.buffer.readline().decode("ascii").strip().split()
    assert len(incoming) == 3 and incoming[0] == "GET" and incoming[2] == "HTTP/1.1"
    headers = http.client.parse_headers(sys.stdin.buffer)
    batch, request = (headers[x] for x in ("X-Synthetic-Batch", "X-Synthetic-Request"))
    routes = {"/health": (204, "No Content", b""), "/absent": (404, "Not Found", b"absent")}
    status, phrase, body = routes[incoming[1]]
    line = f"HTTP/1.1 {status} {phrase}\r\n".encode("ascii")
    response = line + f"X-Synthetic-Batch: {batch}\r\nX-Synthetic-Request: {request}\r\n".encode("ascii")
    if status != 204:
        response += f"Content-Length: {len(body)}\r\n".encode("ascii")
    sys.stdout.buffer.write(response + b"\r\n" + body)
    sys.stdout.buffer.flush()
    print(json.dumps(row(batch, request, "origin", int(line.split()[1]))), file=sys.stderr, flush=True)


def row(batch, request, source, status):
    event = json.dumps([source, "final", batch, request], separators=(",", ":"))
    return dict(batch=batch, request=request, source=source, phase="final", status=status, event=event)


class PipeResponse:
    def __init__(self, contents):
        self.contents = contents

    def makefile(self, mode):
        assert mode == "rb"
        return io.BytesIO(self.contents)


def driver():
    namespaces = {name: os.readlink(f"/proc/self/ns/{name}") for name in ("net", "pid")}
    assert os.getpid() == 1
    assert all(namespaces[name] != host for name, host in zip(("net", "pid"), sys.argv[1:]))
    routes = [("control-health", "shared-id", "/health"), ("control-missing", "shared-id", "/absent")]
    roster = [dict(batch=b, request=r) for b, r, _ in routes]
    observations = []
    for batch, request, path in routes:
        payload = (f"GET {path} HTTP/1.1\r\nHost: synthetic.invalid\r\n"
                   f"X-Synthetic-Batch: {batch}\r\nX-Synthetic-Request: {request}\r\n\r\n")
        proc = subprocess.run([sys.executable, __file__, "app"], input=payload.encode("ascii"),
                              capture_output=True, check=True, timeout=3)
        parsed = http.client.HTTPResponse(PipeResponse(proc.stdout), method="GET")
        parsed.begin()
        assert tuple(parsed.getheader(n) for n in ("X-Synthetic-Batch", "X-Synthetic-Request")) == (batch, request)
        parsed.read()
        observations.extend([row(batch, request, "client", parsed.status), json.loads(proc.stderr)])
        print(json.dumps(dict(batch=batch, request=request, path=path,
                              response_sha256=hashlib.sha256(proc.stdout).hexdigest())), file=sys.stderr)
    print(json.dumps(namespaces, sort_keys=True), file=sys.stderr)
    print(json.dumps(dict(schema=1, synthetic=True, roster=roster,
                          expectedStreamRoles=[["client", "final"], ["origin", "final"]],
                          cases=[dict(caseId="stdio-controls", observations=observations)]),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    app() if sys.argv[1:] == ["app"] else driver()

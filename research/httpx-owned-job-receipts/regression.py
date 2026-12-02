"""Run from any directory with the repository checkout and installed HTTPX."""
import json
import platform
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx

ROOT = Path(__file__).resolve().parents[2]


class Fixture:
    def __init__(self, path):
        self.path = path
        self.status_available = True

    def cli(self, *args):
        raw = subprocess.check_output(
            [sys.executable, "kev_digest.py", "--db", str(self.path), *args], cwd=ROOT
        )
        return json.loads(raw)

    def __call__(self, env, respond):
        path = env["PATH_INFO"]
        if env["REQUEST_METHOD"] == "POST" and path == "/jobs":
            job = self.cli("enqueue", "--file", "tests/fixtures/baseline.json")
            status, body = "202 Accepted", dict(job=job["queue_id"], state=job["outcome"])
        elif env["REQUEST_METHOD"] == "GET" and path.startswith("/jobs/") and path[6:].isdigit():
            job = int(path[6:])
            if not self.status_available:
                status, body = "503 Service Unavailable", dict(job=job, state="unknown")
            else:
                record = self.cli("status")
                states = {key: state for key, state, _ in record["queue"]}
                receipts = [r for r in record["history"] if r[0] == job and r[2] == "imported" and r[4]]
                if states.get(job) == "done" and receipts:
                    status = "200 OK"
                    body = dict(job=job, state="completed", snapshot=receipts[-1][4])
                elif states.get(job) == "pending":
                    status, body = "202 Accepted", dict(job=job, state="pending")
                else:
                    status, body = "404 Not Found", dict(job=job, state="unknown")
        else:
            status, body = "404 Not Found", dict(state="unknown")
        respond(status, [("Content-Type", "application/json")])
        return [json.dumps(body).encode()]


def observe(client, path, method, route, code, job, state, persisted, snapshot=None):
    response = client.request(method, route)
    body = response.json()
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as reader:
        row = reader.execute("""
            SELECT q.status, r.outcome, s.id FROM queue q
            LEFT JOIN runs r ON r.queue_id = q.id
            LEFT JOIN snapshots s ON s.id = r.snapshot WHERE q.id = ?
        """, (job,)).fetchall()
    print(json.dumps(dict(method=method, route=route, status=response.status_code,
                          receipt=body, database=row)), flush=True)
    expected = dict(job=job, state=state)
    if state == "completed":
        expected["snapshot"] = snapshot
    assert response.status_code == code and body == expected
    assert row == [(persisted, "imported" if snapshot else None, snapshot)]


def main():
    assert __debug__
    print(platform.python_version(), httpx.__version__, sqlite3.sqlite_version)
    with TemporaryDirectory() as directory:
        path = Path(directory) / "sample.sqlite"
        app = Fixture(path)
        with httpx.Client(transport=httpx.WSGITransport(app=app),
                          base_url="http://fixture.invalid", trust_env=False) as client:
            for job in (1, 2):
                observe(client, path, "POST", "/jobs", 202, job, "pending", "pending")
            result = app.cli("run")
            print(json.dumps(result))
            assert result["queue_id"] == 1 and result["outcome"] == "imported"
            snapshot = result["snapshot"]
            app.status_available = False
            observe(client, path, "GET", "/jobs/1", 503, 1, "unknown", "done", snapshot)
            app.status_available = True
            observe(client, path, "GET", "/jobs/2", 202, 2, "pending", "pending")
            observe(client, path, "GET", "/jobs/1", 200, 1, "completed", "done", snapshot)
    print("PASS")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    main()

#!/usr/bin/env python3
"""Exercise the offline writer through its public CLI. Run with Python 3."""
import json
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def readback(path):
    with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as db:
        tables = ("queue", "current", "snapshots", "runs", "live_release", "sqlite_sequence")
        state = {t: db.execute(f"SELECT * FROM {t} ORDER BY rowid").fetchall() for t in tables}
        state["integrity"] = db.execute("PRAGMA integrity_check").fetchall()
        state["foreign_keys"] = db.execute("PRAGMA foreign_key_check").fetchall()
        return state


def study(directory):
    def invoke(args, expected=0):
        p = subprocess.run([sys.executable, *map(str, args)], cwd=ROOT, capture_output=True, text=True)
        print(json.dumps(dict(args=list(map(str, args)), stdout=p.stdout, stderr=p.stderr,
                              exit=p.returncode)), flush=True)
        if p.returncode != expected:
            raise RuntimeError("unexpected process exit")
        return json.loads(p.stdout)

    db = directory / "owned.sqlite"

    def cli(*args, expected=0):
        return invoke(["kev_digest.py", "--db", db, *args], expected)

    def observe():
        state = invoke([Path(__file__).resolve(), "--read", db])
        assert state["integrity"] == [["ok"]] and not state["foreign_keys"]
        return state

    def enqueue(fixture):
        return cli("enqueue", "--file", f"tests/fixtures/{fixture}.json")["queue_id"]

    assert enqueue("baseline") == 1
    baseline = cli("run")
    assert baseline["outcome"] == "imported"
    assert enqueue("comparison") == 2
    before = observe()
    assert before["current"] == [[1, baseline["snapshot"]]]
    with sqlite3.connect(db) as conn:
        conn.execute("""CREATE TRIGGER fail_completion BEFORE UPDATE OF status ON queue
                        WHEN NEW.id=2 AND NEW.status='done' AND
                        EXISTS (SELECT 1 FROM runs JOIN current ON current.snapshot=runs.snapshot
                                WHERE queue_id=2 AND outcome='imported')
                        BEGIN SELECT RAISE(ABORT,'injected completion failure'); END""")
    assert cli("run", expected=1) == {"outcome": "failed", "error": "local_operation_failed"}
    assert observe() == before
    with sqlite3.connect(db) as conn:
        conn.execute("DROP TRIGGER fail_completion")
    retry = cli("run")
    assert retry["queue_id"] == 2 and retry["attempt"] == 1 and retry["outcome"] == "imported"
    assert [retry[k] for k in ("count", "new", "removed", "changed")] == [2, 1, 1, 1]
    final = observe()
    assert final["current"] == [[1, retry["snapshot"]]]
    entries = {key: json.loads(value) for key, value in final["snapshots"]}
    assert len(entries) == len(final["snapshots"]) == 2
    assert set(entries[retry["snapshot"]]) == {"CVE-2099-1001", "CVE-2099-1003"}
    assert [(r[0], r[3], r[4]) for r in final["queue"]] == [(1, "done", 1), (2, "done", 1)]
    assert [r[:4] for r in final["runs"]] == [[1, 1, "offline", "imported"], [2, 1, "offline", "imported"]]
    assert cli("run") == {"outcome": "idle"}
    assert observe() == final


if __name__ == "__main__":
    if sys.argv[1:2] == ["--read"]:
        print(json.dumps(readback(Path(sys.argv[2]))))
    else:
        if not __debug__:
            raise RuntimeError("assertions must be enabled")
        print(sys.version, sqlite3.sqlite_version, flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            study(Path(tmp))
        print("PASS; temporary database removed")

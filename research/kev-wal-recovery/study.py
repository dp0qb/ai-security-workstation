import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TABLES = ("queue", "snapshots", "current", "runs", "live_release", "sqlite_sequence")


def read(db):
    return {t: db.execute(f'SELECT * FROM "{t}" ORDER BY rowid').fetchall() for t in TABLES}


def command(*args):
    argv = [sys.executable, *map(str, args)]
    p = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True)
    print(json.dumps(dict(argv=argv, stdout=p.stdout, stderr=p.stderr, exit=p.returncode)), flush=True)
    p.check_returncode()
    return json.loads(p.stdout)


def inspect(path):
    db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    print(json.dumps(dict(rows=read(db), integrity=db.execute("PRAGMA integrity_check").fetchall(),
                          foreign_keys=db.execute("PRAGMA foreign_key_check").fetchall())))
    db.close()


def experiment(d):
    source = d / "source.db"
    def cli(*args):
        return command("kev_digest.py", "--db", source, *args)

    def enqueue(name):
        return cli("enqueue", "--file", f"tests/fixtures/{name}.json")

    enqueue("baseline")
    first = cli("run")
    enqueue("comparison")
    db = sqlite3.connect(source)
    assert db.execute("PRAGMA journal_mode=WAL").fetchone() == ("wal",)
    before = read(db)
    second = cli("run")
    at_backup = read(db)
    saved = d / "backup.db"
    recovered = d / "restored.db"
    control = d / "main-only.db"
    print(json.dumps(dict(sqlite=sqlite3.sqlite_version, python=sys.version,
                          wal_bytes=Path(str(source)+"-wal").stat().st_size)), flush=True)
    dest = sqlite3.connect(saved)
    db.backup(dest)
    dest.close()
    shutil.copyfile(source, control)
    enqueue("baseline")
    third = cli("run")
    db.close()
    src = sqlite3.connect(saved.as_uri()+"?mode=ro", uri=True)
    dest = sqlite3.connect(recovered)
    src.backup(dest)
    dest.close()
    src.close()
    def verify(path):
        out = command(__file__, "inspect", path)
        assert out["integrity"] == [["ok"]] and out["foreign_keys"] == []
        return out["rows"]

    actual = verify(recovered)
    assert actual == json.loads(json.dumps(at_backup))
    assert verify(control) == json.loads(json.dumps(before))
    later = verify(source)
    assert later["current"] == [[1, first["snapshot"]]] and len(later["runs"]) == 3
    assert third["queue_id"] == 3 and third["outcome"] == "imported"
    assert actual["current"] == [[1, second["snapshot"]]]
    entries = dict(actual["snapshots"])
    assert sorted(json.loads(entries[second["snapshot"]])) == ["CVE-2099-1001", "CVE-2099-1003"]
    assert [r[3:] for r in actual["queue"]] == [["done", 1], ["done", 1]]
    assert [r[:7] for r in actual["runs"]] == [
        [1, 1, "offline", "imported", None, first["snapshot"], None],
        [2, 1, "offline", "imported", None, second["snapshot"], first["snapshot"]]]
    delta = json.loads(actual["runs"][1][7])
    print(json.dumps(dict(verified=True, recovery_point=second, delta=delta, later=third)))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "inspect":
        inspect(Path(sys.argv[2]))
    else:
        with tempfile.TemporaryDirectory() as tmp:
            experiment(Path(tmp))

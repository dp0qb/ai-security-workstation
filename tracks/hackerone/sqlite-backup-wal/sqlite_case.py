import json
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

def open_ro(p):
    return sqlite3.connect(p.as_uri()+"?mode=ro",uri=True,timeout=2)

def snapshot(p):
    with closing(open_ro(p)) as conn:
        return {"rows":[r[0] for r in conn.execute("SELECT label FROM jobs ORDER BY rowid")],
                "revision":conn.execute("PRAGMA user_version").fetchone()[0],
                "integrity":conn.execute("PRAGMA integrity_check").fetchone()[0],
                "fk_violations":list(conn.execute("PRAGMA foreign_key_check"))}

def copy(source,target):
    progress=[]
    with closing(open_ro(source)) as reader, closing(sqlite3.connect(target,timeout=2)) as writer:
        reader.backup(writer,pages=1,sleep=0.01,progress=lambda s,r,t:progress.append([s,r,t]))
    assert progress and progress[-1][0]==sqlite3.SQLITE_DONE and progress[-1][1]==0
    return {"final_status":progress[-1][0],"final_remaining":progress[-1][1],"steps":len(progress)}

with TemporaryDirectory(prefix="sqlite-snapshot-") as tmp:
    root=Path(tmp)
    source=root/"source.db"
    a,b,restore_a,restore_b=(root/(k+".db") for k in ("before","after","restore-a","restore-b"))
    with closing(sqlite3.connect(source,timeout=2)) as writer:
        assert writer.execute("PRAGMA journal_mode=WAL").fetchone()[0]=="wal"
        writer.execute("CREATE TABLE customers(id INTEGER PRIMARY KEY)")
        writer.execute("CREATE TABLE jobs(label TEXT, customer INTEGER REFERENCES customers(id))")
        writer.execute("PRAGMA foreign_keys=ON")
        writer.execute("INSERT INTO customers VALUES (1)")
        writer.execute("INSERT INTO jobs VALUES ('committed',1)")
        writer.execute("PRAGMA user_version=1")
        writer.commit()
        writer.execute("BEGIN")
        writer.execute("INSERT INTO jobs VALUES ('subsequent',1)")
        writer.execute("PRAGMA user_version=2")
        assert writer.in_transaction
        pre=copy(source,a)
        writer.commit()
        post=copy(source,b)
    restore_pre=copy(a,restore_a)
    restore_post=copy(b,restore_b)
    views={k:snapshot(p) for k,p in {"before":a,"after":b,"restore_before":restore_a,"restore_after":restore_b,"source":source}.items()}
    s1={"rows":["committed"],"revision":1,"integrity":"ok","fk_violations":[]}
    s2={"rows":["committed","subsequent"],"revision":2,"integrity":"ok","fk_violations":[]}
    assert views["before"]==views["restore_before"]==s1
    assert views["after"]==views["restore_after"]==views["source"]==s2
assert not Path(tmp).exists()
print(json.dumps({"sqlite":sqlite3.sqlite_version,"mode":"WAL","controlled_order":"first snapshot while a writer transaction is open, second after commit","copies":[pre,post,restore_pre,restore_post],"views":views,"cleanup":True},indent=2))

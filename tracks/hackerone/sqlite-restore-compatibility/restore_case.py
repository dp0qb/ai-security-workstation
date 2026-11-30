from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def ro(p):
    return sqlite3.connect(p.as_uri()+"?mode=ro",uri=True)

def make(p,version,label,fields=("id","status")):
    with closing(sqlite3.connect(p)) as db:
        db.execute("CREATE TABLE jobs (id INTEGER PRIMARY KEY, "+fields[1]+" TEXT NOT NULL)")
        db.execute("INSERT INTO jobs VALUES (?,?)",(1,label))
        db.execute("PRAGMA user_version="+str(version))
        db.commit()

def view(p):
    with closing(ro(p)) as db:
        health=db.execute("PRAGMA integrity_check").fetchone()[0]
        rev=db.execute("PRAGMA user_version").fetchone()[0]
        cols=tuple(x[1] for x in db.execute("PRAGMA table_info(jobs)"))
        return {"integrity":health,"revision":rev,"columns":cols,
                "rows":db.execute("SELECT id,status FROM jobs").fetchall() if cols==("id","status") else []}

def inspect(meta):
    if meta["integrity"]!="ok":
        return "integrity"
    if meta["revision"]!=2:
        return "unsupported_version"
    if meta["columns"]!=("id","status"):
        return "wrong_schema"
    return "accepted"

def stage(candidate,live):
    stage_path=live.with_suffix(".staging")
    try:
        try:
            verified=inspect(view(candidate))
        except sqlite3.DatabaseError:
            return "invalid_database"
        if verified!="accepted":
            return verified
        with closing(ro(candidate)) as c, closing(sqlite3.connect(stage_path)) as dest:
            c.backup(dest)
        assert inspect(view(stage_path))=="accepted"
        stage_path.replace(live)
        return "accepted"
    finally:
        if stage_path.exists():
            stage_path.unlink()

with TemporaryDirectory(prefix="owned-recovery-admission-") as tmp:
    d=Path(tmp); live=d/"live.sqlite"
    make(live,2,"original")
    good_sig=digest(live)
    fixtures=[("legacy",1,"unsupported_version"),("future",3,"unsupported_version"),
             ("shape",2,"wrong_schema"),("bad",0,"invalid_database"),("compatible",2,"accepted")]
    cases={}
    for name,v,expected in fixtures:
        p=d/(name+".sqlite")
        if name=="bad":
            p.write_bytes(b"not a SQLite database")
        else:
            make(p,v,"restored" if name=="compatible" else name,
                 fields=("id","legacy_field") if name=="shape" else ("id","status"))
        before=digest(p)
        result=stage(p,live)
        assert result==expected and before==digest(p)
        assert not live.with_suffix(".staging").exists()
        seen=view(live)
        if result=="accepted":
            assert seen["rows"]==[(1,"restored")] and digest(live)!=good_sig
        else:
            assert seen["rows"]==[(1,"original")] and digest(live)==good_sig
        assert inspect(seen)=="accepted"
        cases[name]={"decision":result,"destination":seen,"input_hash_unchanged":True,
                     "old_destination_bytes_kept":digest(live)==good_sig}
assert not Path(tmp).exists()
print(json.dumps({"sqlite":sqlite3.sqlite_version,"cases":cases,"local_fixture_cleanup":True},indent=2))

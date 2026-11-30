"""Compare SQLite's independent integrity contracts using a local fixture."""
import json,sqlite3,sys,time
from contextlib import closing
from pathlib import Path
base=Path(sys.argv[1]);base.mkdir()
db=base/"witness.sqlite3"
start=time.perf_counter()
with closing(sqlite3.connect(db,isolation_level=None)) as imported:
    imported.execute("PRAGMA foreign_keys=OFF")
    imported.executescript("CREATE TABLE parent (id INTEGER PRIMARY KEY); CREATE TABLE child (id INTEGER PRIMARY KEY, parent_id INTEGER NOT NULL REFERENCES parent(id)); INSERT INTO parent VALUES (1); INSERT INTO child VALUES (10,1),(11,2);")
    before=[r[0] for r in imported.execute("PRAGMA integrity_check")]
    violations=imported.execute("PRAGMA foreign_key_check").fetchall()
    assert before==["ok"] and violations==[("child",11,"parent",0)]
    imported.execute("BEGIN")
    imported.execute("PRAGMA foreign_keys=ON")
    inside=imported.execute("PRAGMA foreign_keys").fetchone()[0]
    imported.execute("ROLLBACK")
    assert inside==0
    with closing(sqlite3.connect(db,isolation_level=None)) as writer:
        writer.execute("PRAGMA foreign_keys=ON")
        states=[imported.execute("PRAGMA foreign_keys").fetchone()[0],writer.execute("PRAGMA foreign_keys").fetchone()[0]]
        assert states==[0,1]
        invalid_code=None
        try:
            writer.execute("INSERT INTO child VALUES (?,?)",(12,3))
        except sqlite3.IntegrityError as err:
            invalid_code=err.sqlite_errorname
        assert invalid_code=="SQLITE_CONSTRAINT_FOREIGNKEY"
        retained=writer.execute("PRAGMA foreign_key_check").fetchall()
        assert retained==violations
        writer.execute("BEGIN")
        writer.execute("INSERT INTO parent VALUES (?)",(2,))
        writer.execute("INSERT INTO child VALUES (?,?)",(13,2))
        writer.execute("COMMIT")
with closing(sqlite3.connect(db.as_uri()+"?mode=ro",uri=True)) as reader:
    after=[r[0] for r in reader.execute("PRAGMA integrity_check")]
    final_fk=reader.execute("PRAGMA foreign_key_check").fetchall()
    rows=reader.execute("SELECT id,parent_id FROM child ORDER BY id").fetchall()
assert after==["ok"] and not final_fk and rows==[(10,1),(11,2),(13,2)]
print(json.dumps(dict(sqlite=sqlite3.sqlite_version,connection_settings=states,enable_within_transaction=inside,initial_structure=before,initial_reference_errors=violations,reference_errors_after_enabling=retained,new_invalid_write=invalid_code,final_structure=after,final_reference_errors=final_fk,final_child_rows=rows,elapsed_seconds=round(time.perf_counter()-start,6)),indent=2))

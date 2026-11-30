import json, sqlite3, sys
from pathlib import Path
from contextlib import closing
db=Path(sys.argv[1]).resolve()/"witness.sqlite3"
record=json.loads(Path(sys.argv[2]).read_text())
with closing(sqlite3.connect(db.as_uri()+"?mode=ro",uri=True)) as c:
    rows=c.execute("select child.id,parent.id from child join parent on parent.id=child.parent_id order by child.id").fetchall()
    assert rows==[(10,1),(11,2),(13,2)]
    assert c.execute("select count(*) from child").fetchone()==(3,)
    assert not c.execute("pragma foreign_key_check").fetchall()
assert record["connection_settings"]==[0,1] and len(record["initial_reference_errors"])==1
assert record["initial_structure"]==["ok"]
assert record["new_invalid_write"]=="SQLITE_CONSTRAINT_FOREIGNKEY"
print(json.dumps({"separate_process":True,"verified_rows":len(rows),"independent_probe":"join + counts + foreign_key_check"}))

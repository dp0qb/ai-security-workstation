import json, sqlite3, sys
from pathlib import Path
p=Path(sys.argv[1]).resolve()
with sqlite3.connect((p/"state"/"owned.sqlite3").as_uri()+"?mode=ro",uri=True) as db:
    durable=db.execute("select name,published from core_book order by name").fetchall()
    integrity=db.execute("pragma integrity_check").fetchone()[0]
expected=[("Kept One","2026-01-01"),("Kept Two","2026-01-02")]
r=json.loads((p/"run.stdout").read_text())
assert durable==expected
assert integrity=="ok"
assert r["after_positive"]==r["after_mixed"]==[list(x) for x in expected]
assert r["response_codes"]==[200,302,200] and r["mixed_validation_error"]
print(json.dumps({"durable_rows":durable,"integrity":integrity,"mixed_batch_new_rows":0,"independent_process":True},indent=2))

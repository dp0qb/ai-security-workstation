import json,sqlite3,sys
from pathlib import Path
from contextlib import closing
out=Path(sys.argv[1])
record=json.loads(Path(sys.argv[2]).read_text())
with closing(sqlite3.connect((out/"owned.sqlite3").as_uri()+"?mode=ro",uri=True)) as db:
    actual=db.execute("select event from witness order by rowid").fetchall()
assert actual==[("accepted_view",)]
e={m["phase"]:m for m in record["events"]}
assert e["view_after_insert"]["visible"]==[] and e["view_after_insert"]["atomic"]
assert e["client_before_iteration"]["visible"]==["accepted_view"]
assert not e["generator_enter"]["atomic"] and not e["generator_end"]["atomic"]
assert record["expected_view_exception"] and "unexpected_callback" not in e
print(json.dumps({"readback_rows":actual,"checked_phases":len(e),"independent_process":True}))

import json,sqlite3,sys
from contextlib import closing
from pathlib import Path
root=Path(sys.argv[1]).resolve()
r=json.loads(Path(sys.argv[2]).read_text())
with closing(sqlite3.connect((root/"owned.sqlite3").as_uri()+"?mode=ro",uri=True)) as c:
    actual=c.execute("select name,published from core_book order by name").fetchall()
assert actual==[("Owned One","2026-01-01"),("Owned Two","2026-01-02")]
assert r["after_preview"]==[] and r["after_confirmation"]==r["after_invalid_preview"]
assert r["invalid_preview_error"] and not r["invalid_confirmation_offered"]
print(json.dumps({"independent_readback":True,"row_count":len(actual),"preview_no_rows":True,"invalid_no_rows_added":True}))

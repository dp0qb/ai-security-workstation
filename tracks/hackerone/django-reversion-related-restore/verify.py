import json, sqlite3, sys
from contextlib import closing
from pathlib import Path
p=Path(sys.argv[1]).resolve()
with closing(sqlite3.connect((p/"owned.sqlite3").as_uri()+"?mode=ro",uri=True)) as c:
    result={"sheets":c.execute("SELECT id,name FROM ledger_sheet ORDER BY id").fetchall(),
            "lines":c.execute("SELECT id,sheet_id,name FROM ledger_line ORDER BY id").fetchall(),
            "revisions":c.execute("SELECT count(*) FROM reversion_revision").fetchone()[0]}
    assert not c.execute("PRAGMA foreign_key_check").fetchall()
    assert c.execute("PRAGMA integrity_check").fetchone()==("ok",)
assert result=={"sheets":[(1,"Original Sheet"),(2,"Other Sheet")],
                "lines":[(1,1,"Original Line"),(2,2,"Outside Line")],"revisions":1}
print(json.dumps({"read_only_second_process":result,"foreign_key_check":"ok","integrity_check":"ok"},indent=2))

from contextlib import closing
from pathlib import Path
import json,sqlite3,sys
root=Path(sys.argv[1]).resolve()
r=json.loads(Path(sys.argv[2]).read_text())
exact={"default":"default-commit","business":"explicit-commit"}
for alias,key in exact.items():
    with closing(sqlite3.connect((root/(alias+".sqlite3")).as_uri()+"?mode=ro",uri=True)) as c:
        assert c.execute("select key from owned_orders").fetchall()==[(key,)]
        assert c.execute("select key from owned_receipts").fetchall()==[(key,)]
assert all(p["visible_at_publish"] and exact[p["alias"]]==p["key"] for p in r["publish"])
assert len(r["publish"])==len({p["id"] for p in r["publish"]})==2 and r["rollback_publications"]==0
assert all(c["proof"]["saw_commit"] and exact[c["proof"]["alias"]]==c["proof"]["key"] for c in r["commits"])
print(json.dumps({"separate_readback_process":True,"committed_key_matches":2,"rolled_back_key_absent":True,"broker_network":False}))

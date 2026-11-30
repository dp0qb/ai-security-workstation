from pathlib import Path
from contextlib import closing
import json,sqlite3,sys
root=Path(sys.argv[1]).resolve()
r=json.loads(Path(sys.argv[2]).read_text())
with closing(sqlite3.connect((root/"owned.sqlite3").as_uri()+"?mode=ro",uri=True)) as c:
    rows=[a[0] for a in c.execute("select label from receipt order by label")]
assert rows==["child","parent"]==r["independent_rows"]
child,parent=r["child"],r["parent_owner"]
assert child["owner"][0]==child["pid"]!=parent[0] and r["parent_same_pool"]
assert len([a for a in r["parent_events"] if a[0]=="connect"])==1
assert [a[2] for a in r["parent_events"] if a[0]=="checkout"]==[parent,parent]
assert [a[0] for a in child["events_in_child"]]==["connect","checkout"]
print(json.dumps({"separate_process":True,"owned_rows":rows,"confirmed_distinct_connection_owner":True}))

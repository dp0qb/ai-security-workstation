import json
from pathlib import Path
p=Path("out")
for task in ("asgi","django"):
    r=p/task
    assert (r/"exit.txt").read_text()=="0\n" and not (r/"stderr.txt").stat().st_size
a=json.loads((p/"asgi/receipt.json").read_text())["tests"]
assert len(a)==3 and a["normal"]["events"][-1]=="lifespan.shutdown.complete"
assert a["startup_stop"]["state_received"]=={} and a["startup_stop"]["events"][-1]=="lifespan.startup.failed"
assert sum(sum(x["verified_closed"]) for x in a.values())==5
assert a["shutdown_stop"]["events"][-1]=="lifespan.shutdown.failed"
d=json.loads((p/"django/receipt.json").read_text())
assert [x["db_rows"] for x in d["omitted_and_explicit"]]==[[],["one"]]
assert d["rows_after"]=={"work":["one","inner"],"default":[]}
assert d["work_rollback_callback_count"]==0
print("All raw protocol, close and cross-connection durability controls checked")

import json
from pathlib import Path
r=json.loads(Path("out/receipt.json").read_text())
a,b=(r["cases"][k] for k in ("legacy","explicit"))
assert r["fixtures_cleaned"]
assert Path("out/exit.txt").read_text()=="0\n" and not Path("out/stderr.txt").stat().st_size
assert a["before"]["revision"]==a["readback"]["revision"]==b["readback"]["revision"]
assert "note" not in a["before"]["columns"] and "note" in a["readback"]["columns"]
assert a["before"]["rows"][0][1]==a["readback"]["rows"][0][1]
assert b["before"]==b["readback"]
x=b["rerun"]["readback"]
assert x["revision"]=="note02" and x["columns"][-1]=="note" and x["rows"]==[[1,"reconciled","reviewed"]]
print("exit, revision, schema, row, rerun and cleanup receipt checks passed")

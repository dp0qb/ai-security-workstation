from collections import Counter
import json,sys
from pathlib import Path
r=json.loads(Path(sys.argv[1]).read_text())
lines=Path(sys.argv[2]).read_text().splitlines()
names=("alpha","beta")
expected=[f"{n}:{i}" for n in names for i in range(1,4)]
seen=[f"{n}:diagnostic" for n in names]+expected
assert Counter(r["received"])==Counter(seen)
assert r["producer_exits"]==[0,0] and r["handler_closed"]
assert all(l.startswith("WARNING|") for l in lines)
ids=[l.split("|",1)[1] for l in lines]
assert Counter(ids)==Counter(expected)
for n in names:
    assert [k for k in ids if k.startswith(n+":")]==[f"{n}:{i}" for i in range(1,4)]
print(json.dumps(dict(reader_separate_process=True,queued=len(seen),persisted=len(ids),intentional_level_filtered=len(seen)-len(ids),unexpected_missing=0,unexpected_duplicate=0)))

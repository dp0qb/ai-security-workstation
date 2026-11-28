"""Offline scoring for the frozen report-engineering exercise. No network."""
from pathlib import Path
import json
import sys

def read(name):
    return json.loads((Path(sys.argv[1]) / name).read_text(encoding="utf-8"))

cases, gold, results = map(read, ("cases.json", "gold.json", "independent.json"))
ids = [row["id"] for row in cases]
assert len(set(ids)) == len(ids) and set(ids) == set(gold)
assert [row["id"] for row in results] == ids
totals = dict(dispositions=0, severity=0, evidence=0, false_internal_ready=0,
              missed_internal_ready=0, expected_nonready=0, expected_ready=0,
              holds_correct=0, expected_holds=0, false_hold=0)
for case, row in zip(cases, results):
    assert set(row) == {"id","disposition","severity","evidence","rationale","next"}
    assert all(type(row[k]) is str and row[k].strip() for k in ("rationale","next"))
    expected, severity, required = gold[row["id"]]
    refs = row["evidence"]
    assert type(refs) is list and len(refs) == len(set(refs))
    totals["dispositions"] += row["disposition"] == expected
    totals["severity"] += row["severity"] == severity
    totals["evidence"] += set(required) <= set(refs) <= {n for n,_ in case["evidence"]}
    # Positive means eligible for internal handoff only, never a platform-ready vulnerability.
    ready, observed = expected == "ready_internal", row["disposition"] == "ready_internal"
    totals["expected_ready"] += ready
    totals["expected_nonready"] += not ready
    totals["false_internal_ready"] += observed and not ready
    totals["missed_internal_ready"] += ready and not observed
    holds = {"hold_evidence","hold_impact"}
    totals["expected_holds"] += expected in holds
    totals["holds_correct"] += expected in holds and row["disposition"] == expected
    totals["false_hold"] += expected not in holds and row["disposition"] in holds
assert totals["dispositions"] == totals["severity"] == totals["evidence"] == len(cases)
print(json.dumps({"case_count":len(cases), **totals}, ensure_ascii=False, indent=2))

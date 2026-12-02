"""Run from candidate repository root with a fresh output directory argument."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import kev_digest as kd

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)
def save(name, value):
    (out / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")

target = "CVE-2026-136716"
component = "composer:drupal/core"
row = dict(cveID=target, vendorProject="Drupal", product="Core",
           vulnerabilityName="Synthetic CLI transport", shortDescription="Synthetic one-entry catalog",
           requiredAction="Fixture only", notes="Not an official catalog snapshot",
           dateAdded="2026-11-27", dueDate="2026-12-18", knownRansomwareCampaignUse="Unknown")
catalog = dict(count=1, vulnerabilities=[row])
save("synthetic-catalog.json", catalog)
entries = kd.normalize(catalog)
snapshot = kd.digest(entries)
stamp = "2026-12-02T00:00:00.000000+00:00"
proof = dict(source=kd.CURRENT, catalog_version="2026.12.02", released_utc=stamp,
             fetched_utc=stamp, raw_sha256=hashlib.sha256((out/"synthetic-catalog.json").read_bytes()).hexdigest(),
             snapshot=snapshot, source_count=1)
run = dict(queue_id=1, attempt=1, source=kd.CURRENT, outcome="imported", snapshot=snapshot,
           previous=None, changes=kd.compare({}, entries))
save("synthetic-checkpoint.json", dict(version=3, queue_cursor=1, jobs=[], run=run,
                                      snapshots={snapshot:entries}, provenance=proof))
def observation(record, version):
    return dict(record=record, component=component, version=version, line="10.6", channel="upstream")

def ticket(inst):
    return dict(record="TKT-103", advisory=target, component=component, version=inst["version"],
                installation=inst["record"], step="vendor-update-completion", completed=True)

def asset(inst, **fields):
    return dict(asset="虚构仓储站", vendor="Drupal", product="Core", installed=inst, **fields)

a = observation("WEST-primary", "10.6.24")
b = observation("WEST-secondary", "10.6.21")
earlier = observation("WEST-before-change", "10.6.23")
cases = {
    "parallel-ab":[asset(a, completion=ticket(a)), asset(b)],
    "parallel-ba":[asset(b), asset(a, completion=ticket(a))],
    "partial-inventory":[asset(a, completion=ticket(a), inventory_complete=False)],
    "previous-completion":[asset(a, completion=ticket(earlier))],
    "rollback":[asset(b, completion=ticket(a))],
    "conflicting-versions":[asset(a, completion=ticket(a), upstream_version=b["version"])],
    "conflicting-completion":[asset(a, completion=ticket(a), update_completed=False)],
}
results = []
for name, inventory in cases.items():
    save(name+".json", inventory)
    report = out / (name+".md")
    cmd = [sys.executable, "patch_decisions.py", "--catalog", str(out/"synthetic-catalog.json"),
           "--checkpoint", str(out/"synthetic-checkpoint.json"), "--evidence-inventory",
           str(out/(name+".json")), "--output", str(report)]
    proc = subprocess.run(cmd, capture_output=True)
    (out/(name+".stdout")).write_bytes(proc.stdout)
    (out/(name+".stderr")).write_bytes(proc.stderr)
    lines = [s for s in report.read_text().splitlines() if target in s] if report.exists() else []
    results.append(dict(case=name, argv=cmd, exit_code=proc.returncode, report_created=report.exists(), rows=lines))
save("results.json", dict(python=sys.version, results=results))

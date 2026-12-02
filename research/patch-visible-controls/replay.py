"""Replay with an offline copy of the catalog pinned in docs/patch-decisions.md."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CATALOG = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
CVE = "CVE-2026-136716"
ID = "LAB-纸鹤"
FACTS = json.loads((ROOT / "docs/a8-comparator/evidence-prototype/approved-facts.json").read_text())
assert FACTS["advisories"][CVE]["release_lines"]["10.6"] == "10.6.23"

# Independent expectations for this advisory and this single-component inventory.
controls = [
    ("old", "Drupal", "Core", "10.6.22", False, "candidate"),
    ("fixed", "Drupal", "Core", "10.6.23", True, "floor_met"),
    ("missing-version", "Drupal", "Core", None, True, "unknown"),
    ("missing-completion", "Drupal", "Core", "10.6.23", None, "unknown"),
    ("uncovered-line", "Drupal", "Core", "9.5.0", True, "unknown"),
    ("different-component", "Example Fixture", "Paper Ledger", "1.0.0", True, "inapplicable"),
]
results = []
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    fixture = root / "tests/fixtures/synthetic-inventory.json"
    fixture.parent.mkdir(parents=True)
    for name in ["patch_decisions.py", "kev_digest.py"]:
        shutil.copyfile(ROOT / name, root / name)
    for name, vendor, product, version, completion, expected in controls:
        inventory = [dict(asset=ID, vendor=vendor, product=product, upstream_version=version,
                          upstream_channel="upstream", update_completed=completion,
                          inventory_complete=True, bundled_components=[])]
        fixture.write_text(json.dumps(inventory, ensure_ascii=False))
        shutil.copyfile(fixture, OUT / (name + ".input.json"))
        report = OUT / (name + ".md")
        run = subprocess.run([sys.executable, str(root / "patch_decisions.py"),
                              "--catalog", str(CATALOG), "--checkpoint",
                              str(ROOT / "checkpoints/live-pilot.json"), "--output", str(report)],
                             capture_output=True)
        (OUT / (name + ".stdout")).write_bytes(run.stdout)
        (OUT / (name + ".stderr")).write_bytes(run.stderr)
        run.check_returncode()
        rows = [line for line in report.read_text().splitlines() if ID in line and
                (CVE in line or line.startswith("- "))]
        assert len(rows) == 1, (name, rows)
        row = rows[0]
        observed = "unclassified"
        if "未評估／未評估／未評估" in row or "適用性與修補均未評估" in row:
            observed = "unknown"
        results.append(dict(case=name, expected=expected, observed=observed,
                            passed=observed == expected, exit=run.returncode, row=row))
(OUT / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
print(sum(r["passed"] for r in results), "passed of", len(results))

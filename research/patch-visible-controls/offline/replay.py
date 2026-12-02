"""Run from any directory: python replay.py CATALOG OUTPUT_DIR."""
import json
from pathlib import Path
import subprocess
import sys

here = Path(__file__).resolve().parent
root = here.parents[2]
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
base = [sys.executable, str(root / "patch_decisions.py"), "--catalog", sys.argv[1],
        "--checkpoint", str(root / "checkpoints/live-pilot.json")]
target = "CVE-2026-136716"
component = "composer:drupal/core"
cases = {
    "old": "低於此公告修補下限",
    "fixed": "已達此歷史公告下限",
    "missing-version": "待核實：核對現行套件",
    "missing-completion": "待核實：核對對應本次安裝",
    "uncovered-line": "待核實：核對此發行通道",
    "different-component": "不適用於受檢範圍",
    "bare-flag": "待核實：核對有記錄編號",
    "ordinary-unmatched": "待核實：核對含內嵌",
    "embedded": "待核實：核對含內嵌",
    "wrong-install": "待核實：核對對應本次安裝",
}
for name, expected in cases.items():
    original = {"bare-flag": "fixed", "ordinary-unmatched": "different-component",
                "embedded": "different-component", "wrong-install": "fixed"}.get(name, name)
    asset, = json.loads((here.parent / "raw" / (original + ".input.json")).read_bytes())
    version = asset["upstream_version"]
    if name != "bare-flag":
        asset["installed"] = dict(record="LAB-install-1", component=component, version=version,
                                  line=version.rsplit(".", 1)[0] if version else None,
                                  channel="upstream")
    if original == "different-component":
        asset.pop("installed")
        if name != "ordinary-unmatched":
            components = ["fixture:paper-ledger"]
            if name == "embedded":
                components.append(component)
            asset["scope"] = dict(record="LAB-scope-1", verified_complete=True,
                                  canonical_components_including_bundled=components)
    if name in ("fixed", "wrong-install"):
        asset["completion"] = dict(record="LAB-update-1", advisory=target, component=component,
                                   version=version, installation="LAB-other" if name == "wrong-install"
                                   else "LAB-install-1", step="vendor-update-completion", completed=True)
    inventory = out / (name + ".json")
    report = out / (name + ".md")
    inventory.write_text(json.dumps([asset], ensure_ascii=False, indent=2) + "\n")
    run = subprocess.run(base + ["--evidence-inventory", str(inventory), "--output", str(report)],
                         capture_output=True)
    (out / (name + ".stdout")).write_bytes(run.stdout)
    (out / (name + ".stderr")).write_bytes(run.stderr)
    run.check_returncode()
    row, = [line for line in report.read_text().splitlines() if target in line and asset["asset"] in line]
    assert expected in row, (name, row)
    print(name, row)

legacy = out / "legacy.md"
subprocess.run(base + ["--output", str(legacy)], check=True)
assert legacy.read_bytes() == (root / "reports/patch-decisions.zh-TW.md").read_bytes()

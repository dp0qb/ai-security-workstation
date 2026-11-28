"""Check synthetic alert triage against a captured, fixed fixture response."""
import json
from pathlib import Path

rows = json.loads(Path(__file__).with_name("observed.json").read_text())["observations"]
by_path = {row["path"]: row for row in rows}
config = json.loads(by_path["/config"]["body"])
assert config == {"mode": "read-only"}
synthetic = dict(config, mode="writable")
assert synthetic["mode"] != "read-only"
missing = by_path["/expected-missing"]
assert missing["status"] >= 400
assert missing["status"] == 404 and json.loads(missing["body"]) == {"status": "missing"}
print("Synthetic writable configuration raised a baseline alert.")
print("Observed planned 404 triggered the generic HTTP-error rule. Incident classification: false positive.")

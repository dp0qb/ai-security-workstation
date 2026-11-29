import json
from pathlib import Path

from resolution import resolved, restrictive_mode

root = Path(__file__).parent
policy = json.loads((root / "defaults.json").read_text())
samples = json.loads((root / "samples.json").read_text())


def decide(manifest):
    active = resolved(policy["defaults"], manifest)
    if not restrictive_mode(active.get("mode")) or active.get("owner") not in policy["allowed_owners"]:
        return "hold"
    return "ready"


if __name__ == "__main__":
    print(json.dumps({row["id"]: decide(row["manifest"]) for row in samples}, sort_keys=True))

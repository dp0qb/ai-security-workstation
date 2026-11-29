import json
from pathlib import Path

from evidence import evidence_ready, time_eligible

root = Path(__file__).parent
policy = json.loads((root / "policy.json").read_text())
samples = json.loads((root / "samples.json").read_text())


def decide(sample):
    if not time_eligible(sample["age_days"], policy["maximum_age_days"]):
        return "hold"
    return "eligible" if evidence_ready(sample["checks"], policy["required_checks"]) else "hold"


if __name__ == "__main__":
    print(json.dumps({row["id"]: decide(row) for row in samples}, sort_keys=True))

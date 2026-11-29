import json
from pathlib import Path

from clock_check import utc_order

root = Path(__file__).parent
policy = json.loads((root / "policy.json").read_text())
samples = json.loads((root / "samples.json").read_text())


def decide(record):
    if set(record) != set(policy["allowed_fields"]) or record["type"] not in policy["allowed_types"]:
        return "hold"
    return "accept" if utc_order(record["observed_at"], record["review_cutoff"]) else "hold"


if __name__ == "__main__":
    print(json.dumps({item["id"]: decide(item["record"]) for item in samples}, sort_keys=True))

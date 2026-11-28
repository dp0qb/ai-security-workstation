"""Offline paired KEV triage. Run from any directory with Python 3."""
import argparse
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from patch_decisions import CISA, product_key


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--view", choices=["rss", "pack", "score"], default="score")
    mode = parser.parse_args().view
    rows = read("cases.csv")
    key = {row["id"]: int(row["expected"]) for row in read("key.csv")}
    proof = json.loads((ROOT / "checkpoints/public.json").read_text())
    snapshot = proof["snapshots"][proof["run"]["snapshot"]]
    if len(rows) != 20 or len(key) != 20 or {r["id"] for r in rows} != set(key):
        raise ValueError("case/key mismatch")
    totals = {}
    for arm in ("rss", "pack"):
        counts = dict(covered=0, sourced=0, nominated=0, valid=0, false_match=0,
                      missed=0, unknown_applicability=0, review_queue=0)
        for row in rows:
            cve = row["cve"]
            entry = snapshot[cve]
            if ((entry["added"], entry["due"]) != (row["added"], row["due"])
                    or row["source"] != f"{CISA}?search_api_fulltext={cve}"):
                raise ValueError(cve)
            candidate = arm == "rss" or product_key(row["vendor"], row["product"]) == product_key(
                row["asset_vendor"], row["asset_product"])
            expected = key[row["id"]]
            counts["covered"] += 1
            counts["sourced"] += 1
            counts["nominated"] += candidate
            counts["valid"] += candidate and expected
            counts["false_match"] += candidate and not expected
            counts["missed"] += not candidate and expected
            counts["unknown_applicability"] += expected
            counts["review_queue"] += candidate
            if mode == arm:
                print(json.dumps(dict(row, queue="待核对" if candidate else "无精确匹配"),
                                 ensure_ascii=False))
        totals[arm] = counts
    if mode == "score":
        print(json.dumps(totals, indent=2))


if __name__ == "__main__":
    main()

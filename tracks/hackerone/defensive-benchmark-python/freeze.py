"""Freeze defensive static-source review judgments. No sample source is executed."""
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys

def main(directory, notes, output, elapsed):
    paths = sorted(directory.glob("*.py"))
    ids = {p.stem for p in paths}
    if len(paths) != 50:
        raise ValueError("Exactly 50 blinded Python samples required")
    entries = list(csv.reader(io.StringIO(notes.read_text()), delimiter="\t"))
    rows = {}
    for row in entries:
        if not row:
            continue
        ident, verdict, cwe, evidence, action = row
        if ident not in ids or ident in rows:
            raise ValueError("Unknown or duplicate sample ID")
        if verdict not in {"positive", "negative", "abstain"} or (verdict == "positive" and re.fullmatch(r"[0-9]+", cwe) is None):
            raise ValueError("Invalid verdict or CWE")
        if not evidence or not action:
            raise ValueError("Missing evidence or disposition")
        rows[ident] = {"id": ident, "verdict": verdict, "cwe": int(cwe) if cwe.isdigit() else None,
            "evidence": evidence, "remediation": action}
    for p in paths:
        if p.stem not in rows:
            rows[p.stem] = {"id":p.stem,"verdict":"abstain","cwe":None,"evidence":"No judgment frozen.","remediation":"Defer."}
        rows[p.stem]["sample_sha256"] = hashlib.sha256(p.read_bytes()).hexdigest()
    payload = {"review_wall_seconds":round(float(elapsed),3),"predictions":[rows[k] for k in sorted(rows)]}
    content = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode()
    with output.open("xb") as out:
        out.write(content)
    print(hashlib.sha256(content).hexdigest())

if __name__ == "__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[4])

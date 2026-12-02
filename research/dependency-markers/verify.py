"""Run from this directory on the recorded Linux/Python 3.12 environment."""
import json
import subprocess
import sys
from pathlib import Path

evidence = Path("evidence")
base = {"exceptiongroup": "inapplicable_here", "idna": "satisfied",
        "typing_extensions": "satisfied", "trio": "unselected_extra"}
control = {"study-absent-base": "missing", "study-absent-extra": "unselected_extra",
           "study-windows": "inapplicable_here", "idna": "version_mismatch", "packaging": "satisfied"}
cases = [
    ("default", ["--package", "anyio"], base),
    ("trio", ["--package", "anyio", "--extra", "trio"], dict(base, trio="missing")),
    ("control", ["--dist-info", "control-1.dist-info"], control),
    ("control-extra", ["--dist-info", "control-1.dist-info", "--extra", "Test_Group"],
     control | {"study-absent-extra": "missing"}),
    ("unknown", ["--package", "anyio", "--extra", "typo"], None),
]
for label, args, expected in cases:
    command = [sys.executable, "inventory.py", *args]
    run = subprocess.run(command, capture_output=True)
    for suffix, data in (("stdout", run.stdout), ("stderr", run.stderr),
                         ("exit", f"{run.returncode}\n".encode())):
        (evidence / f"{label}.{suffix}").write_bytes(data)
    assert run.returncode == (2 if expected is None else 0), label
    if expected is not None:
        rows = json.loads(run.stdout)["rows"]
        observed = {r["name"]: r["status"] if r["scope"] == "required" else r["scope"] for r in rows}
        assert len(rows) == len(expected) and observed == expected, (label, observed)
    else:
        assert b"undeclared extra" in run.stderr
    print("PASS", *command, "exit", run.returncode)

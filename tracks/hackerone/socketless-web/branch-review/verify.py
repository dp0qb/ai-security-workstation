"""Run new bounded cases and the only affected C2 source regression."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

ROOT=Path(__file__).resolve().parent
PRE="779546f3d1391847701064dfc088ac9a88ebe573139911a1110dd6584c722e17"
OLD="3843597f678fa13deab93c955bf0ba88ec695d67ecb012d9bdce29cc19bde5fb"
C3_PINNED="59bd57a2cd26b77d7ff71026396f5b12242c680d"
C3_SCRIPT="59959399148bda5cb20d713a36d9ea9a033a4de4c5495032dc1412afa9096b4e"
SITE_SAFE={"audit_field_policy","literal_policy_match","invalid_python","unsupported_record_shape","unsupported_control_flow",
           "nonliteral_keys","input_budget","unsupported_two_return_shape","nonliteral_branch_keys",
           "two_return_branch_field_policy","both_literal_branches_match"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def run_group(target,paths,wd):
    seen={}
    for case in paths:
        raw=case.read_bytes()
        cp=subprocess.run([sys.executable,"-I","-B",str(target)],input=raw,capture_output=True,cwd=wd,timeout=3)
        entry=json.loads(cp.stdout)
        assert cp.returncode==0 and not cp.stderr and set(entry)=={"reason","verdict"}
        assert entry["reason"] in SITE_SAFE
        seen[case.stem]={**entry,"input_sha256":sha(raw),"exit":cp.returncode,"stdout_sha256":sha(cp.stdout)}
    return seen


def main():
    if not __debug__ or len(sys.argv)!=1:
        raise SystemExit("Assertions enabled; no arguments")
    begin=time.monotonic()
    before=(ROOT/"FROZEN-SHA256SUMS").read_bytes()
    assert sha(before)==PRE
    for line in before.decode().splitlines():
        digest,path=line.split("  ",1)
        assert sha((ROOT/path).read_bytes())==digest
    current=(ROOT/"evaluator.py").read_bytes()
    c2=ROOT.parent/"review-fixtures"
    old=(c2/"evaluator.py").read_bytes()
    c3=(ROOT.parent/"workflow/accept-workflow.py").read_bytes()
    assert sha(old)==OLD and sha(c3)==C3_SCRIPT and f'"review-fixtures/evaluator.py":"{OLD}"'.encode() in c3
    with TemporaryDirectory(prefix="h1branches-") as d:
        wd=Path(d)
        (wd/"branch-review").mkdir()
        (wd/"review-fixtures").mkdir()
        target=wd/"branch-review/evaluator.py"
        target.write_bytes(current)
        (wd/"review-fixtures/evaluator.py").write_bytes(old)
        cases=run_group(target,sorted((ROOT/"cases").glob("*.txt")),wd)
        prior=run_group(target,sorted((c2/"source").glob("*.txt")),wd)
    assert not wd.exists()
    expected=json.loads((ROOT/"expected.json").read_bytes())
    old_expected=json.loads((c2/"expected.json").read_bytes())["source"]
    assert {k:v["verdict"] for k,v in cases.items()}==expected
    assert {k:v["verdict"] for k,v in prior.items()}=={k:v[0] for k,v in old_expected.items()}
    new_counts={kind:sum(o["verdict"]==kind for o in cases.values()) for kind in ("conforming","nonconforming","indeterminate")}
    data={"new_verdict_counts":new_counts,"new_cases":cases,"c2_affected_source_cases":prior,
          "scope":"static_owned_source_two_return_only","source_executed":False,
          "frozen_manifest_sha256":PRE,"evaluator_sha256":sha(current),
          "historical_c3_pin":{"verified":True,"commit":C3_PINNED,"expected_current_c2_evaluator_sha256":OLD,
                               "workflow_script_sha256":sha(c3),"historical_c3_reexecuted":False},
          "cost":"no new spend; metered resource usage unknown",
          "tools":{"python":sys.version.split()[0],"analysis":"Python AST","hash":"SHA-256"},
          "elapsed_s":round(time.monotonic()-begin,6)}
    print(json.dumps(data,indent=2,sort_keys=True))


if __name__=="__main__":
    main()

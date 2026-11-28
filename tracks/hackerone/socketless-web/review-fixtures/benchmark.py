"""Run evaluator without giving it case IDs or expectation labels, then score."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

ROOT = Path(__file__).resolve().parent
FROZEN_MANIFEST = "57e16efa89652a5717eb6eb5ebcceb77837078b9aa7fe1f24a280462d3df2803"
LABELS = ("conforming","nonconforming","indeterminate")
REASONS = {"audit_field_policy","literal_policy_match","invalid_python","unsupported_record_shape",
           "unsupported_control_flow","nonliteral_keys","invalid_or_ambiguous_json","missing_or_invalid_config",
           "audit_disabled","retention_out_of_range","input_budget"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    if len(sys.argv)!=1 or not __debug__:
        raise SystemExit("No options; assertions enabled")
    begin=time.monotonic()
    frozen=(ROOT/"FROZEN-SHA256SUMS").read_bytes()
    assert sha(frozen)==FROZEN_MANIFEST
    hashes={key:value for value,key in (line.split("  ",1) for line in frozen.decode().splitlines())}
    assert len(hashes)==19
    for key,digest in hashes.items():
        assert sha((ROOT/key).read_bytes())==digest,key
    # The evaluator is copied to a clean directory and only sees family and stdin.
    # This is interface separation, not an operating-system filesystem sandbox.
    raw=(ROOT/"evaluator.py").read_bytes()
    measured={}
    with TemporaryDirectory(prefix="h1review-") as tmp:
        target=Path(tmp)/"evaluator.py"
        target.write_bytes(raw)
        for key,ext in (("source",".txt"),("config",".json")):
            results=measured[key]={}
            for p in sorted((ROOT/key).glob("*"+ext)):
                case_path=f"{key}/{p.name}"
                assert case_path in hashes
                cp=subprocess.run([sys.executable,"-I","-B",str(target),key],input=p.read_bytes(),
                                  cwd=tmp,capture_output=True,check=False,timeout=3)
                assert cp.returncode==0 and not cp.stderr
                parsed=json.loads(cp.stdout)
                assert set(parsed)=={"verdict","reason"} and parsed["verdict"] in LABELS and parsed["reason"] in REASONS
                results[p.stem]={**parsed,"fixture_sha256":hashes[case_path],"exit":cp.returncode,
                                 "stdout_sha256":sha(cp.stdout)}
    assert not Path(tmp).exists()
    expected=json.loads((ROOT/"expected.json").read_bytes())
    scores={}
    for family,cases in measured.items():
        truth=expected[family]
        assert set(cases)==set(truth)
        matrix={label:{col:0 for col in LABELS} for label in LABELS}
        for key,obs in cases.items():
            label,_=truth[key]
            matrix[label][obs["verdict"]]+=1
        scores[family]={"cases":len(cases),"matrix_expected_by_prediction":matrix,
                        "false_positives":matrix["conforming"]["nonconforming"],
                        "false_negatives":matrix["nonconforming"]["conforming"],
                        "true_positives":matrix["nonconforming"]["nonconforming"],
                        "true_negatives":matrix["conforming"]["conforming"],
                        "abstain_expected_determinate":matrix["conforming"]["indeterminate"]+matrix["nonconforming"]["indeterminate"],
                        "abstain_expected_indeterminate":matrix["indeterminate"]["indeterminate"],
                        "unsupported_definite_on_indeterminate":matrix["indeterminate"]["conforming"]+matrix["indeterminate"]["nonconforming"]}
    print(json.dumps({"run_kind":"measured_on_owned_synthetic_fixtures","expected_key_sha256":hashes["expected.json"],
                      "pre_run_corpus_manifest_sha256":FROZEN_MANIFEST,"evaluator_sha256":sha(raw),
                      "python":sys.version.split()[0],"tools":["Python ast","Python json","SHA-256"],
                      "scores":scores,"case_outputs":measured,"elapsed_s":round(time.monotonic()-begin,6),
                      "resource_cost":"existing tools only; billing unknown"},indent=2,sort_keys=True))


if __name__=="__main__":
    main()

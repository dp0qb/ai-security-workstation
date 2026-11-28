"""Replay a bounded owned defensive workflow; never contacts a network."""
from contextlib import closing
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

LAB = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve()
PIN = {
    "encoding-observed.json":"b726029984370222d7dda1714d4ae7a23711bf4cb19aa4146f26bcb4cd4b9d4d",
    "encoding-proof.py":"798df6012aadbf0b49873dcb66e65ed48ce83a39c3ba91a21601e64f96b7e5ca",
    "accept.py":"32a3630ed126d26996b294e1ff62e593a7579f3a068dfe025a6e2f47d2818d72",
    "review-fixtures/config/c03.json":"e1606f0c75854512abb2fef6ef33bfa5aae487f46eda04ad64a01171332b36dd",
    "review-fixtures/evaluator.py":"3843597f678fa13deab93c955bf0ba88ec695d67ecb012d9bdce29cc19bde5fb",
}
KEY = "asvs-5.0.0-1.2.1-inventory-html-text"
SCOPE = "owned-synthetic-defensive"
CASE = "approved-owned-case"
PINNED_C1 = "be0a64965bc188492b98d03fe512fa0630bd9626"
PINNED_C2 = "abe78e491a9deee9baed4e7e3e4a95b0019f7e8d"


def digest(raw):
    return sha256(raw).hexdigest()


def canonical(obj):
    return (json.dumps(obj,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode()


def pinned(path):
    raw=(LAB/path).read_bytes()
    if digest(raw)!=PIN[path]:
        raise ValueError("asset hash mismatch")
    return raw


def schema(db):
    db.executescript("""
        CREATE TABLE approvals(id TEXT PRIMARY KEY, scope TEXT NOT NULL, approved INTEGER NOT NULL CHECK(approved IN (0,1)));
        CREATE TABLE events(seq INTEGER PRIMARY KEY, id TEXT NOT NULL, step TEXT NOT NULL, result TEXT NOT NULL);
        CREATE TABLE outputs(id TEXT PRIMARY KEY, body BLOB NOT NULL, digest TEXT NOT NULL);
    """)


def approvals(db):
    entries=[("unapproved-case",SCOPE,0),("wrong-scope-case","out-of-scope-fixture",1),
             ("missing-evidence-case",SCOPE,1),("wrong-evidence-case",SCOPE,1),(CASE,SCOPE,1)]
    db.executemany("INSERT INTO approvals VALUES (?,?,?)",entries)


def log(db, case, step, value):
    db.execute("INSERT INTO events(id,step,result) VALUES (?,?,?)",(case,step,value))


def load_gate():
    pinned("encoding-proof.py")
    pinned("accept.py")
    sys.path.insert(0,str(LAB))
    spec=importlib.util.spec_from_file_location("owned_encoding_gate",LAB/"encoding-proof.py")
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.gate


def assess(db, case, artifact_status):
    row=db.execute("SELECT scope,approved FROM approvals WHERE id=?",(case,)).fetchone()
    if row != (SCOPE,1):
        log(db,case,"scope_and_approval","denied")
        return 10
    log(db,case,"scope_and_approval","approved_synthetic_only")
    claim={"kind":"runtime_observation","key":KEY,"sha256":PIN["encoding-observed.json"]}
    raw=None if artifact_status=="missing" else pinned("encoding-observed.json")
    if artifact_status=="modified":
        raw+=b" "
    gate_verdict=load_gate()(claim,raw)
    log(db,case,"artifact_gate",gate_verdict)
    if not gate_verdict.startswith("measured:"):
        return 11
    observed=json.loads(raw)
    if observed.get("app_source_sha256")!=PIN["accept.py"] or claim["key"]!=observed.get("key"):
        raise RuntimeError("source reconciliation failed")
    log(db,case,"source_reconciliation","app_and_observation_hash_match")
    config=pinned("review-fixtures/config/c03.json")
    pinned("review-fixtures/evaluator.py")
    run=subprocess.run([sys.executable,"-I","-B",str(LAB/"review-fixtures/evaluator.py"),"config"],
                       input=config,check=False,capture_output=True,timeout=3)
    parsed=json.loads(run.stdout)
    assert run.returncode==0 and not run.stderr and parsed=={"reason":"audit_disabled","verdict":"nonconforming"}
    log(db,case,"offline_evaluator","exit_0_policy_nonconforming")
    report={"case":case,"scope":SCOPE,"approval_kind":"simulation_for_owned_fixtures",
            "runtime_reuse":{"key":KEY,"gate":gate_verdict,"artifact_sha256":digest(raw),
                             "app_sha256":PIN["accept.py"],"pinned_commit":PINNED_C1,
                             "fresh_http_requests_in_this_stage":0},
            "offline_evaluation":{**parsed,"exit":run.returncode,
                                  "fixture_sha256":digest(config),"evaluator_sha256":PIN["review-fixtures/evaluator.py"],
                                  "pinned_commit":PINNED_C2},
            "bounded_impact":{"if_applied":"audit events would not be recorded under the reviewed fixture policy",
                              "observed_runtime_impact":False,"live_target":False,"vulnerability_established":False},
            "handoff":{"status":"review_ready_not_submittable","recipient":"internal defensive reviewer",
                       "human_authorization_for_live_work":False,"external_submission":False}}
    path=canonical(report)
    markdown=render(report)
    db.executemany("INSERT INTO outputs VALUES (?,?,?)",
                   [(name,body,digest(body)) for name,body in (("handoff.json",path),("HANDOFF.md",markdown))])
    log(db,case,"handoff","review_ready_not_submittable")
    return 0


def render(report):
    return f"""# 合成防御研究交接 / Synthetic defensive research handoff

Scope: owned synthetic lab only. Authorization was a local workflow fixture, not consent to test a real target.

- 已核对的既有实测 / Bound prior measurement: `{report['runtime_reuse']['key']}`, `{report['runtime_reuse']['artifact_sha256']}`. 该结论只针对 HTML 文本编码，本阶段未重复发送 HTTP 请求。 / Prior HTML text observation only; no fresh HTTP requests in this stage.
- 本次实际离线检查 / Newly executed offline review: disabled audit policy in synthetic config, exit {report['offline_evaluation']['exit']}, fixture SHA-256 `{report['offline_evaluation']['fixture_sha256']}`. / 合成配置关闭审计，不符合本地策略。
- 有界影响 / Bounded impact: 若将该合成配置用于对应策略，审计事件将不会记录。未证明真实运行影响或漏洞。 / Under the stated fixture policy, deploying that configuration would leave no audit events. No runtime impact or vulnerability was established.
- 人工交接 / Handoff: 可供内部核对，不可提交。先核对固定证据、范围及本地政策；这不是外部测试授权。 / Internal review-ready only, not a submission. Check pins and scope before reusing the result.
""".encode()


def dump(db):
    records={}
    for name,raw,expected in db.execute("SELECT id,body,digest FROM outputs ORDER BY id"):
        if digest(raw)!=expected:
            raise ValueError("persisted artifact hash mismatch")
        records[name]=raw.decode()
    return canonical({"records":records,"events":db.execute("SELECT id,step,result FROM events ORDER BY seq").fetchall(),
                      "approvals":db.execute("SELECT * FROM approvals ORDER BY id").fetchall()})


def run():
    begin=time.monotonic()
    cases={"unapproved-case":"correct","wrong-scope-case":"correct","missing-evidence-case":"missing",
           "wrong-evidence-case":"modified",CASE:"correct"}
    expected=dict(zip(cases,[10,10,11,11,0]))
    with TemporaryDirectory(prefix="h1handoff-") as name:
        root=Path(name)
        dbpath=root/"working.sqlite"
        with closing(sqlite3.connect(dbpath)) as db:
            schema(db)
            approvals(db)
            actual={case:assess(db,case,sample) for case,sample in cases.items()}
            assert actual==expected
            for case in cases:
                stages=[x[0] for x in db.execute("SELECT step FROM events WHERE id=? ORDER BY seq",(case,))]
                assert stages==(["scope_and_approval"] if actual[case]==10 else
                                ["scope_and_approval","artifact_gate"] if actual[case]==11 else
                                ["scope_and_approval","artifact_gate","source_reconciliation","offline_evaluator","handoff"])
            db.commit()
            original=dump(db)
            assert set(json.loads(original)["records"])=={"handoff.json","HANDOFF.md"}
            bkp=root/"restore.sqlite"
            with closing(sqlite3.connect(bkp)) as dest:
                db.backup(dest)
            with closing(sqlite3.connect(root/"working.sqlite")) as connection:
                assert connection.execute("SELECT COUNT(*) FROM events WHERE step='offline_evaluator'").fetchone()==(1,)
        rest=subprocess.run([sys.executable,"-B",str(HERE),"_restore",str(bkp)],
                             check=False,capture_output=True,timeout=4)
        assert rest.returncode==0 and not rest.stderr and rest.stdout==original
        for fname,value in json.loads(original)["records"].items():
            (HERE.parent/fname).write_text(value,encoding="utf-8")
        (HERE.parent/"workflow-ledger.json").write_bytes(original)
    assert not Path(name).exists()
    proof={"case_return_codes":actual,"actual_child_exits":{"offline_evaluator":0,"sqlite_restore":rest.returncode},
           "downstream_evaluator_invocations":1,"exact_restored_ledger_and_bilingual_report":True,
           "original_sha256":digest(original),"restored_sha256":digest(rest.stdout),"temporary_removed":True,
           "tools":{"python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version,"sha256":"Python hashlib"},
           "elapsed_s":round(time.monotonic()-begin,6),"billing":"existing tools only; exact usage unknown"}
    print(canonical(proof).decode(),end="")


def main():
    if not __debug__:
        raise SystemExit("Assertions required")
    if len(sys.argv)==3 and sys.argv[1]=="_restore":
        uri=Path(sys.argv[2]).resolve().as_uri()+"?mode=ro"
        with closing(sqlite3.connect(uri,uri=True)) as db:
            assert db.execute("PRAGMA integrity_check").fetchone()==("ok",)
            sys.stdout.buffer.write(dump(db))
        return
    if len(sys.argv)!=1:
        raise SystemExit("No target accepted")
    run()


if __name__=="__main__":
    main()

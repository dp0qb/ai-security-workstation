import json
from pathlib import Path
import subprocess, sys

def run(data):
    p = subprocess.run([sys.executable, "-I", "-B", sys.argv[1]], input=json.dumps(data), text=True, capture_output=True, check=True)
    return json.loads(p.stdout)

def ident(batch, request): return {"batch":batch,"request":request}
def req(case,batch,request): return next(r for r in case["requests"] if r["identity"]==ident(batch,request))
def byid(out): return {c["caseId"]:c for c in out["cases"]}
a=ident("a","02")
doc=json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
out=run(doc)
c=byid(out)
assert list(c)==[f"K{i:02d}" for i in range(1,9)]
assert all(len(x["requests"])==3 for x in c.values())
tests={
"K01": c["K01"]["overallClean"] and all(x["label"]=="clean" and len(x["evidence"])==3 and all(e["replayCount"]==0 for e in x["evidence"]) for x in c["K01"]["requests"]),
"K02": not c["K02"]["overallClean"] and req(c["K02"],"a","02")["label"]=="insufficient" and c["K02"]["missingRequestIdentities"]==[a],
"K03": not c["K03"]["overallClean"] and c["K03"]["missingRequestIdentities"]==[a] and c["K03"]["unexpectedRequestIdentities"]==[ident("a","xx")] and len(c["K03"]["quarantined"])==3,
"K04": c["K04"]["overallClean"] and sum(e["replayCount"] for x in c["K04"]["requests"] for e in x["evidence"])==1,
"K05": not c["K05"]["overallClean"] and (row:=req(c["K05"],"a","01"))["label"]=="insufficient" and {e["status"] for e in row["evidence"] if e["event"]=="a-01-origin"}=={200,503},
"K06": not c["K06"]["overallClean"] and req(c["K06"],"a","02")["label"]=="insufficient" and req(c["K06"],"a","02")["missingStreamRoles"]==[["origin","final"]] and len(c["K06"]["quarantined"])==1,
"K07": not c["K07"]["overallClean"] and (row:=req(c["K07"],"a","01"))["label"]=="discrepancy" and row["reasons"]==["early_final_status_mismatch"] and {e["event"] for e in row["evidence"]}=={"a-01-client","a-01-origin","a-01-native"},
"K08": not c["K08"]["overallClean"] and all(req(c["K08"],"a",i)["label"]=="insufficient" and any(f["reason"]=="event_reused_across_identities" and f["event"]=="a-02-client" for f in req(c["K08"],"a",i)["conflicts"]) for i in ("01","02")),
}
assert all(tests.values()),tests
for case in doc["cases"]: case["observations"].reverse()
doc["cases"].reverse()
assert run(doc)==out
bad=json.dumps({**doc,"cases":[]})
p=subprocess.run([sys.executable,"-I","-B",sys.argv[1]],input=bad,text=True,capture_output=True)
assert p.returncode==2 and not p.stdout
Path(sys.argv[3]).write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"passed":tests,"reverse_order_identical":True,"empty_cases_exit":p.returncode},sort_keys=True))

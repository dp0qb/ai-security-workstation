import base64,hashlib,json,pathlib
from collections import Counter
p=pathlib.Path(".")
q=json.loads((p/"coverage.json").read_bytes())
known={r["name"]:r for r in q["rows"] if r["status"] is not None}
locked=json.loads((p/"locked.json").read_bytes())["recorded_official_pypi_wheels"]
locks={x["url"].rsplit("/",1)[1]:x["sha256"] for x in locked}
assert len(q["rows"])==len(locks)==26 and all(locks[r["file"]]==r["wheel_sha256"] for r in q["rows"])
assert {x.stem for x in (p/"raw").glob("*.json")}==set(known)
count=Counter();types=Counter();matched=0
for name,r in known.items():
 b=(p/"raw"/(name+".json")).read_bytes()
 assert len(b)==r["response_bytes"] and hashlib.sha256(b).hexdigest()==r["response_sha256"]
 j=json.loads(b); count[str(r["status"])]+=1
 if r["status"]==404:
  assert isinstance(j["message"],str)
  continue
 for bundle in j["attestation_bundles"]:
  for a in bundle["attestations"]:
   s=json.loads(base64.b64decode(a["envelope"]["statement"],validate=True))
   types[s["predicateType"]]+=1
   assert any(z.get("name")==r["file"] and z["digest"]["sha256"]==locks[r["file"]] for z in s["subject"])
   matched+=1
assert dict(count)=={"200":10,"404":6}
assert types=={"https://docs.pypi.org/attestations/publish/v1":10} and matched==10
print(json.dumps({"fixed_wheel_filenames":len(locks),"raw_http_bodies_synced":len(known),"status_counts":dict(count),"claim_subject_match_count":matched,"predicate_counts":dict(types),"transport_unknown":len(locks)-len(known),"cryptography_verified":False},sort_keys=True))

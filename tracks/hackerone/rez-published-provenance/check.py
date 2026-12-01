import base64, hashlib, json, urllib.parse, urllib.request
from pathlib import Path
file="rez-3.5.0-py3-none-any.whl"
def get(url,limit):
    with urllib.request.urlopen(url,timeout=12) as f:
        assert urllib.parse.urlparse(f.url).hostname==urllib.parse.urlparse(url).hostname
        b=f.read(limit+1)
    assert len(b)<=limit
    return b
data=json.loads(get("https://pypi.org/pypi/rez/3.5.0/json",2_000_000))
entry=next(q for q in data["urls"] if q["filename"]==file)
assert urllib.parse.urlparse(entry["url"]).hostname=="files.pythonhosted.org"
artifact=get(entry["url"],4_000_000)
actual=hashlib.sha256(artifact).hexdigest()
assert actual==entry["digests"]["sha256"]=="44b291558f48fea61cc59d32cd72633599f6d07a24b586abe42ef432851d50ec"
url="https://pypi.org/integrity/rez/3.5.0/"+file+"/provenance"
rd=get(url,2_000_000)
Path("public-provenance.json").write_bytes(rd)
doc=json.loads(rd)
report=[]
for b in doc["attestation_bundles"]:
    for a in b["attestations"]:
        raw=base64.b64decode(a["envelope"]["statement"],validate=True)
        statement=json.loads(raw)
        subject=statement["subject"]
        assert any(x["name"]==file and x["digest"]["sha256"]==actual for x in subject)
        pred=statement.get("predicate") or {}
        build=pred.get("buildDefinition") or {}
        details=pred.get("runDetails") or {}
        deps=build.get("resolvedDependencies") or []
        report.append({"predicate_type":statement["predicateType"],"publisher":b["publisher"],
            "subject_digest":actual,"builder_id":(details.get("builder") or {}).get("id"),
            "resolved_materials_count":len(deps),"build_frontend_material":[x for x in deps if "/build/" in str(x.get("uri","")) or "pkg:pypi/build@" in str(x.get("uri",""))]})
assert len(report)==2 and any("slsa" in p["predicate_type"] for p in report)
print(json.dumps({"wheel_sha256":actual,"wheel_bytes":len(artifact),"public_provenance_sha256":hashlib.sha256(rd).hexdigest(),"statements":report,"signature_verified":False,"wheel_executed":False},indent=2))

import hashlib,json,urllib.parse
from pathlib import Path
root=Path.cwd()
upstream=[{"path":"test/assets/bundle_v3.txt","sha":"f1d260a0f4372dd42bf228069dceb44f4618f16f","size":109},{"path":"test/assets/bundle_v3.txt.sigstore","sha":"1e383848135c6a48b8a02dd46866cf3b601cf607","size":5760}] 
for x in upstream:
    b=(root/Path(x["path"]).name).read_bytes()
    assert len(b)==x["size"]
    git=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\x00'+b).hexdigest()
    assert git==x["sha"]
    x["sha256"]=hashlib.sha256(b).hexdigest()
deps=[]
for x in json.loads((root/"install.json").read_text())["install"]:
    d=x["download_info"]; u=urllib.parse.urlparse(d["url"])
    h=d["archive_info"]["hashes"]["sha256"]
    assert u.scheme=="https" and u.netloc=="files.pythonhosted.org" and u.path.endswith(".whl")
    deps.append({"name":x["metadata"]["name"],"version":x["metadata"]["version"],"sha256":h,"url":d["url"]})
out={"python_sigstore_version":"4.6.0","source_commit":"c2e3f93e0cbc27afdc2a52ed002e16a164c03c48","source":"sigstore/sigstore-python","fixtures":upstream,"recorded_official_pypi_wheels":deps}
(root/"source-and-dependency-lock.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps({"upstream_git_blob_checks":len(upstream),"locked_dependencies":len(deps),"hash_provenance":"pip install --report official PyPI index Host; raw wheel bytes not independently retained"}))

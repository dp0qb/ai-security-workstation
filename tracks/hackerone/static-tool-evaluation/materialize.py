"""Materialize resolver-selected published wheels; validate before offline install."""
import concurrent.futures, hashlib, json, pathlib, sys, urllib.parse, urllib.request
tag=sys.argv[1]
resolve=json.loads(pathlib.Path(tag+'-resolve.json').read_text())["install"]
out=pathlib.Path(tag+'-wheels');out.mkdir(exist_ok=True)
def grab(entry):
    meta=entry["metadata"]; u=entry["download_info"]["url"]
    name=urllib.parse.urlparse(u).path.split('/')[-1]
    assert urllib.parse.urlparse(u).hostname=="files.pythonhosted.org" and u.startswith("https:") and name.endswith(".whl")
    sha=entry["download_info"]["archive_info"]["hashes"]["sha256"]
    with urllib.request.urlopen(u,timeout=20) as r: body=r.read(50_000_001)
    assert len(body)<=50_000_000 and hashlib.sha256(body).hexdigest()==sha
    (out/name).write_bytes(body)
    return {"name":meta["name"],"version":meta["version"],"url":u,"sha256":sha,"bytes":len(body)}
with concurrent.futures.ThreadPoolExecutor(7) as x: rows=list(x.map(grab,resolve))
pathlib.Path(tag+'-wheels.json').write_text(json.dumps(rows,indent=2)+'\n')
pathlib.Path(tag+'-requirements.lock').write_text(''.join(f"{r['name']}=={r['version']} --hash=sha256:{r['sha256']}\n" for r in rows))

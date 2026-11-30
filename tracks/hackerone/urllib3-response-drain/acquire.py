import urllib.request,json,hashlib,zipfile,io,pathlib
meta=json.load(urllib.request.urlopen("https://pypi.org/pypi/urllib3/2.6.3/json",timeout=15))
w=next(x for x in meta["urls"] if x["filename"].endswith("py3-none-any.whl"))
raw=urllib.request.urlopen(w["url"],timeout=15).read()
assert len(raw)==w["size"] and hashlib.sha256(raw).hexdigest()==w["digests"]["sha256"]
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    for f in ["response.py","connectionpool.py","poolmanager.py"]:
        assert z.read("urllib3/"+f)==pathlib.Path("urllib3/src/urllib3",f).read_bytes()
    z.extractall("wheel")
print(json.dumps({"filename":w["filename"],"sha256":w["digests"]["sha256"],"url":w["url"],"size":w["size"],"source_matches_wheel":["response.py","connectionpool.py","poolmanager.py"]},indent=2))

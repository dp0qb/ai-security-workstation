import hashlib,json,pathlib,urllib.request,zipfile
p=pathlib.Path.cwd()
q=json.loads((p/"source-lock.json").read_text())
with urllib.request.urlopen(q["url"],timeout=12) as f:
    b=f.read()
assert len(b)==q["size"] and hashlib.sha256(b).hexdigest()==q["sha256"]
w=p/q["url"].rsplit("/",1)[1]; w.write_bytes(b)
with zipfile.ZipFile(w) as a:
    installed=a.read("reversion/models.py")
for prefix in ("reversion","src/reversion"):
    try:
        url="https://raw.githubusercontent.com/etianen/django-reversion/"+q["publicCommit"]+"/"+prefix+"/models.py"
        with urllib.request.urlopen(url,timeout=10) as f:
            upstream=f.read()
    except urllib.error.HTTPError as e:
        if e.code!=404: raise
    else:
        assert installed==upstream
        print(json.dumps({"wheel_size":len(b),"wheel_sha256":q["sha256"],"source_file":url,"crosscheck":"byte_identical"}))
        break
else:
    raise AssertionError("No source found at pinned upstream commit")

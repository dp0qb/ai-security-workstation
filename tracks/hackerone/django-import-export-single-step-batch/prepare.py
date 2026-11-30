import concurrent.futures, hashlib, json, pathlib, tarfile, urllib.request
root=pathlib.Path.cwd()
w=root/"wheels"; w.mkdir()
def fetch(row):
    with urllib.request.urlopen(row["url"], timeout=12) as response:
        data=response.read()
    assert len(data)==row["size"] and hashlib.sha256(data).hexdigest()==row["sha256"]
    (w/row["url"].rsplit("/",1)[1]).write_bytes(data)
    return row["name"]
rows=json.loads((root/"lock.json").read_text())
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
    print("verified:",", ".join(ex.map(fetch,rows)))
commit="7422d0e388332adcdd965993d42621d742677f84"
with urllib.request.urlopen("https://codeload.github.com/django-import-export/django-import-export/tar.gz/"+commit,timeout=12) as r:
    data=r.read()
assert hashlib.sha256(data).hexdigest()=="6f167cc0d96b82bf589d205deb32a8014c0f03251859b2423326332ae5b3958c"
archive=root/"upstream.tar.gz"; archive.write_bytes(data)
with tarfile.open(archive) as t:
    t.extractall(root, members=[m for m in t if any(m.name.startswith("django-import-export-"+commit+"/"+x) for x in ("tests/core/","import_export/"))],filter="data")
print("verified upstream archive",commit)

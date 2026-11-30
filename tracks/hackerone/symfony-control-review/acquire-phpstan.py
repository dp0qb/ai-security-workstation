import urllib.request,json,hashlib,pathlib
v="2.1.33"
r=json.load(urllib.request.urlopen("https://api.github.com/repos/phpstan/phpstan/releases/tags/"+v,timeout=12))
a=next(a for a in r["assets"] if a["name"]=="phpstan.phar")
assert a["digest"] and a["digest"].startswith("sha256:")
raw=urllib.request.urlopen(a["browser_download_url"],timeout=25).read()
assert len(raw)==a["size"] and "sha256:"+hashlib.sha256(raw).hexdigest()==a["digest"]
pathlib.Path("phpstan.phar").write_bytes(raw)
print(json.dumps({k:a[k] for k in ("name","digest","size","browser_download_url")},indent=2))

from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request
from urllib.parse import urlparse

p=Path("out/pip")
url="https://files.pythonhosted.org/packages/04/4b/29cac41a4d98d144bf5f6d33995617b185d14b22401f75ca86f384e87ff1/h11-0.16.0-py3-none-any.whl"
expected="63cf8bbe7522de3bf65932fda1d9c2772064ffb3dae62d55932da54b31cb6c86"
assert urlparse(url).hostname=="files.pythonhosted.org" and re.fullmatch("[0-9a-f]{64}",expected)
raw=urllib.request.urlopen(url,timeout=15).read(300_000)
assert hashlib.sha256(raw).hexdigest()==expected
with TemporaryDirectory(prefix="owned-wheel-gate-") as tmp:
    root=Path(tmp)
    stash=root/"wh"
    stash.mkdir()
    (stash/url.rsplit("/",1)[1]).write_bytes(raw)
    results={}
    for mode,h in [("valid",expected),("mismatch","0"*64)]:
        req=root/"requirements.txt"
        req.write_text(f"h11==0.16.0 --hash=sha256:{h}\n")
        dest=root/mode
        dest.mkdir()
        cmd=[sys.executable,"-m","pip","--isolated","--disable-pip-version-check","install","--no-cache-dir",
             "--no-index","--only-binary=:all:","--require-hashes","--no-deps","--find-links",str(stash),
             "--target",str(dest),"-r",str(req)]
        env={"PATH":os.environ["PATH"],"HOME":str(root),"LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1"}
        result=subprocess.run(cmd,env=env,capture_output=True,timeout=30)
        (p/(mode+".stdout")).write_bytes(result.stdout)
        (p/(mode+".stderr")).write_bytes(result.stderr)
        files=sum(f.is_file() for f in dest.rglob("*"))
        mismatch=b"DO NOT MATCH THE HASHES" in result.stderr
        if mode=="valid":
            assert result.returncode==0 and (dest/"h11/__init__.py").is_file() and files>0
        else:
            assert result.returncode!=0 and files==0 and mismatch
        results[mode]={"exit":result.returncode,"installed_files":files,"hash_error":mismatch}
assert not Path(tmp).exists()
print(json.dumps({"source_url":url,"verified_sha256":expected,"wheel_bytes":len(raw),
                 "pip_install_network_index_enabled":False,"results":results,"cleanup":True},indent=2))

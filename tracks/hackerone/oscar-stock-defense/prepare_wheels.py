"""Verify and privately extract the explicit stock-test wheel subset, no installations."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path,PurePosixPath
import re
import stat
import subprocess
import sys
import zipfile
from urllib.parse import urlsplit

PIN={"django-oscar":"4.2.1","django-treebeard":"4.7.1","babel":"2.17.0","phonenumbers":"9.0.18",
     "django-phonenumber-field":"8.3.0"}
CACHED={"django-5.2.8-py3-none-any.whl":"37e687f7bd73ddf043e2b6b97cfe02fcbb11f2dbb3adccc6a2b18c6daa054d7f",
        "asgiref-3.11.0-py3-none-any.whl":"1db9021efadb0d9512ce8ffaf72fcef601c7b73a8807a1bb2ef143dc6b14846d",
        "sqlparse-0.5.4-py3-none-any.whl":"99a9f0314977b76d776a0fcb8554de91b9bb8a18560631d6bc48721d07023dcb"}
OSCAR_STOCK_BLOB="e9f8955221b129b5d925a2ac2d51baf59541861f"


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def get(url,cap,host,dest=None):
    q=urlsplit(url)
    assert q.scheme=='https' and q.netloc==host and not q.query and not q.fragment
    a=['curl','-q','--fail','--silent','--show-error','--proto','=https','--max-time','30','--max-filesize',str(cap)]
    if dest is not None:
        a+=['--output',str(dest)]
    return subprocess.run([*a,url],capture_output=dest is None,check=True,timeout=32).stdout


def remote(item,target):
    name,ver=item
    meta=json.loads(get(f"https://pypi.org/pypi/{name}/{ver}/json",300_000,"pypi.org"))
    normalize=lambda n: re.sub(r"[-_.]+","-",n).lower()
    assert normalize(meta["info"]["name"])==name and meta["info"]["version"]==ver
    universal=[x for x in meta['urls'] if x['filename'].endswith('-none-any.whl')]
    assert len(universal)==1
    wheel=universal[0]
    path=target/wheel['filename']
    assert path.parent==target
    get(wheel['url'],wheel['size'],"files.pythonhosted.org",path)
    assert wheel['size']==path.stat().st_size and sha(path)==wheel['digests']['sha256']
    return path,{"kind":"authenticated_https_pypi","name":name,"version":ver,
                 "wheel":wheel['filename'],"size":wheel['size'],"sha256":sha(path),"url":wheel['url']}


def stage(path,root):
    with zipfile.ZipFile(path) as z:
        size=0
        seen=set()
        for entry in z.infolist():
            name=PurePosixPath(entry.filename)
            assert not name.is_absolute() and '..' not in name.parts and name.parts
            if entry.is_dir():
                continue
            assert entry.filename not in seen and stat.S_IFMT(entry.external_attr>>16) in (0,stat.S_IFREG)
            assert not entry.filename.endswith(('.pth','.so'))
            seen.add(entry.filename)
            size+=entry.file_size
            assert size<70_000_000
            dest=root/Path(*name.parts)
            assert not dest.exists()
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(z.read(entry))
    return len(seen)


def main(tmp,old):
    receipt=[]
    with ThreadPoolExecutor(7) as pool:
        fetched=list(pool.map(lambda p:remote(p,tmp/'wheels'),PIN.items()))
    for name,digest in CACHED.items():
        path=old/name
        assert sha(path)==digest
        fetched.append((path,{"kind":"verified_prior_official_wheel","wheel":name,"size":path.stat().st_size,"sha256":digest}))
    for path,info in fetched:
        receipt.append(info|{'safe_regular_members':stage(path,tmp/'vendor')})
    partner=(tmp/'vendor/oscar/apps/partner/abstract_models.py').read_bytes()
    assert hashlib.sha1(f"blob {len(partner)}\0".encode()+partner).hexdigest()==OSCAR_STOCK_BLOB
    print(json.dumps({"assets":receipt,"oscar_partner_model_git_blob":OSCAR_STOCK_BLOB,
                      "installed_into_system":False},sort_keys=True,indent=2))


if __name__=='__main__':
    assert len(sys.argv)==3 and __debug__
    main(*map(Path,sys.argv[1:]))

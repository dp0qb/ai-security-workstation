#!/usr/bin/env python3
"""Restore exactly the recorded native PHP prefix from trusted, verified package bytes."""
import argparse, hashlib, os, subprocess
from pathlib import Path
FILES={
 "php8.4-cli.deb": (1878524,"6baa58c1d7f6ab44ebafc8810db669d07d8a469e156dd5a2e114537dcd7b72f2","debian-security/pool/updates/main/p/php8.4/php8.4-cli_8.4.28-1~deb13u1_amd64.deb"),
 "libargon2-1.deb": (21432,"a54a6640be69c29c1e43b14ee464484a6f20e33fe73200c02949cfeb03228547","debian/pool/main/a/argon2/libargon2-1_0~20190702+dfsg-4+b2_amd64.deb"),
}
PHP_SHA="17e0140bb4d405893952f4ad016533a1a8fde974ab4197204f003b7561f51d09"
ARGON_SHA="94b5c0be9d7f09f1b4550ff15422d2ac8a6392c3471c88b93ee0370698388097"
def sha(path):
 with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def run(args,**kw):
 return subprocess.run(args,check=True,**kw)
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("new_dir",type=Path); p.add_argument("--offline-cache",type=Path)
a=p.parse_args()
if os.geteuid()==0 or os.uname().machine!="x86_64": raise SystemExit("requires ordinary amd64 Linux")
os.umask(0o077); a.new_dir.mkdir(mode=0o700)
root=a.new_dir.resolve(); pkg=root/"packages"; pkg.mkdir(); prefix=root/"prefix"
for name,(size,digest,url) in FILES.items():
 dst=pkg/name
 if a.offline_cache:
  with (a.offline_cache/name).open("rb") as f: dst.write_bytes(f.read(size+1))
 else:
  run(["curl","--fail","--silent","--show-error","--proto","=https","--max-time","30","--max-filesize",str(size),"--output",str(dst),"https://deb.debian.org/"+url])
 if dst.stat().st_size!=size or sha(dst)!=digest:raise SystemExit("package identity differs: "+name)
 run(["dpkg-deb","-x",str(dst),str(prefix)])
bin=prefix/"usr/bin/php8.4"; lib=prefix/"usr/lib/x86_64-linux-gnu"
if sha(bin)!=PHP_SHA or sha(lib/"libargon2.so.1")!=ARGON_SHA:raise SystemExit("restored executable or library mismatch")
env={"PATH":"/usr/bin:/bin","HOME":str(root),"LC_ALL":"C","LD_LIBRARY_PATH":str(lib)}
run([str(bin),"-n","-v"],env=env,cwd=root,timeout=5)

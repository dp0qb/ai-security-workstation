#!/usr/bin/env python3
"""Fetch and verify Debian trixie packages into a user-owned runtime directory."""
import argparse, datetime as dt, email.utils, hashlib, json, lzma, os, re, subprocess, tempfile
from pathlib import Path
MIRROR="https://deb.debian.org/"
KEYS=Path("/usr/share/keyrings")
SOURCES={
 "stable":("debian","trixie",["debian-archive-trixie-automatic.pgp","debian-archive-trixie-stable.pgp"]),
 "security":("debian-security","trixie-security",["debian-archive-trixie-security-automatic.pgp"])}
IDX="main/binary-amd64/Packages.xz"
def run(*a,**kw):
 return subprocess.run(a,check=True,**kw)
def sha(p):
 return hashlib.file_digest(p.open("rb"),"sha256").hexdigest()
def curl(url,out,bound):
 run("curl","--fail","--silent","--show-error","--proto","=https","--max-time","30","--max-filesize",str(bound),"--output",str(out),url)
def fields(s):
 return dict(line.split(": ",1) for line in s.splitlines() if ": " in line and not line.startswith((" ","\t")))
def records(data, names):
 for block in data.split("\n\n"):
  if block.startswith("Package: ") and block.splitlines()[0][9:] in names:
   yield fields(block)
def install(root,names):
 available={}
 for tag, (base,code,keyfiles) in SOURCES.items():
  rel=root/(tag+".InRelease"); plain=root/(tag+".Release")
  url=MIRROR+base+"/dists/"+code
  curl(url+"/InRelease",rel,1024*1024)
  verify=run("sqv",*(v for k in keyfiles for v in ("--keyring",str(KEYS/k))),"--output",str(plain),"--cleartext",str(rel),text=True,capture_output=True)
  key_ids=[l for l in verify.stdout.splitlines() if re.fullmatch(r"[0-9A-F]{40}",l)]
  if not key_ids: raise ValueError("missing signer output")
  msg=plain.read_text(); headers=fields(msg); now=dt.datetime.now(dt.timezone.utc)
  published=email.utils.parsedate_to_datetime(headers["Date"])
  if headers["Origin"]!="Debian" or headers["Codename"]!=code or not dt.timedelta(0)<=now-published<=dt.timedelta(days=60):
   raise ValueError("signed metadata identity/freshness rejected")
  until=headers.get("Valid-Until")
  if (tag=="security" and not until) or (until and now>=email.utils.parsedate_to_datetime(until)):
   raise ValueError("signed repository expiry failed")
  section=msg.split("\nSHA256:\n",1)[1]
  row=re.search(r"(?m)^ ([0-9a-f]{64}) +(\d+) "+re.escape(IDX)+r"$",section)
  h,n=row[1],int(row[2]); dest=root/(tag+".Packages.xz")
  curl(url+"/main/binary-amd64/by-hash/SHA256/"+h,dest,n)
  if dest.stat().st_size!=n or sha(dest)!=h: raise ValueError("package index checksum mismatch")
  with lzma.open(dest,"rt",encoding="utf-8",errors="strict") as idx:
   entries=list(records(idx.read(100_000_000),names))
  for p in entries: available.setdefault(p["Package"],[]).append((base,p))
  print(json.dumps(dict(feed=code,signers=key_ids,release_date=headers["Date"],valid_until=until,release_sha256=sha(rel),index_sha256=h,index_bytes=n)),flush=True)
 for name in names:
  choices=available.get(name,[])
  if not choices:raise ValueError("missing package "+name)
  base,p=choices[0]
  for b,i in choices[1:]:
   if subprocess.run(["dpkg","--compare-versions",i["Version"],"gt",p["Version"]],check=False).returncode==0:base,p=b,i
  filename=p["Filename"]
  if not re.fullmatch(r"(?:pool|updates/pool)/[A-Za-z0-9_./+~%-]+\.deb",filename) or ".." in filename or p["Architecture"] not in {"amd64","all"}:raise ValueError("unexpected package path or arch")
  dest=root/(name+".deb"); size=int(p["Size"]); h=p["SHA256"]
  curl(MIRROR+base+"/"+filename,dest,size)
  if dest.stat().st_size!=size or sha(dest)!=h: raise ValueError("package SHA256 mismatch")
  run("dpkg-deb","-x",str(dest),str(root/"prefix"))
  print(json.dumps(dict(package=name,version=p["Version"],bytes=size,sha256=h,filename=filename,archive=base)),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("output",type=Path);p.add_argument("packages",nargs="+")
 args=p.parse_args();os.umask(0o077)
 if os.geteuid()==0 or not all(re.fullmatch("[a-z0-9.+-]+",n) for n in args.packages):raise SystemExit("invalid scope")
 args.output.mkdir(mode=0o700)
 if set(args.packages)!={'php8.4-cli','libargon2-1'}: raise SystemExit('only the two smoke runtime packages are supported')
 install(args.output,tuple(dict.fromkeys(args.packages)))

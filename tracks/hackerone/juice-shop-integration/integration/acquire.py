"""Acquire exact Express + MarsDB lock closure from the npm registry; no scripts run."""
import base64
import concurrent.futures
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tarfile
import time
from urllib.parse import quote,urlsplit

LOCK_SHA="c3975955ea781a66dea0f1392846c8e116875d6875fa5ae49b1c569df864cdc7"
REGISTRY="https://registry.npmjs.org/"
SCOPE=re.compile(r"(?:@[a-z0-9._-]+/)?[a-z0-9._-]+")
VERSION=re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:[-+][a-zA-Z0-9.-]+)?")


def need(value,message):
    if not value:
        raise ValueError(message)


def curl(url,limit):
    host=urlsplit(url)
    need(host.scheme=="https" and host.netloc=="registry.npmjs.org" and not host.query and not host.fragment,
         "outside official npm registry")
    cp=subprocess.run(["curl","-q","--proto","=https","--fail","--silent","--show-error",
                       "--max-time","22","--max-filesize",str(limit),url],
                      capture_output=True,check=True,stdin=subprocess.DEVNULL,timeout=24)
    need(len(cp.stdout)<=limit,"registry response exceed bound")
    return cp.stdout


def dependency_path(owner,dep,lock):
    p=owner
    while p:
        child=p+"/node_modules/"+dep
        if child in lock:
            return child
        cut=p.rfind("/node_modules/")
        if cut < 0:
            break
        p=p[:cut]
    root="node_modules/"+dep
    need(root in lock,"closure dependency absent from lock")
    return root


def closure(path):
    raw=path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==LOCK_SHA,"pinned lock hash mismatch")
    lock=json.loads(raw)["packages"]
    todo=["node_modules/express","node_modules/marsdb"]
    found={}
    while todo:
        loc=todo.pop()
        if loc in found:
            continue
        ent=lock[loc]
        name=loc.split("node_modules/")[-1]
        need(SCOPE.fullmatch(name) and VERSION.fullmatch(ent["version"]) and not ent.get("link"),"unexpected lock reference")
        need(not ent.get("peerDependencies"),"peer dependency requires manual review")
        found[loc]=(name,ent["version"],ent.get("integrity"))
        for dep in ent.get("dependencies",{}):
            todo.append(dependency_path(loc,dep,lock))
    return found


def metadata(item):
    name,version,lock_sri=item
    result=json.loads(curl(REGISTRY+quote(name,safe="@")+"/"+version,2_000_000))
    need(result["name"]==name and result["version"]==version,"registry identity mismatch")
    dist=result["dist"]
    sri=dist.get("integrity")
    need(re.fullmatch(r"sha512-[A-Za-z0-9+/=]+",sri or "") is not None,"sha512 unavailable")
    need(not lock_sri or lock_sri==sri,"lock/registry digest conflict")
    return {"name":name,"version":version,"registry_integrity":sri,"tarball":dist["tarball"],"original_lock_integrity":lock_sri}


def extract(record,stage,locations):
    payload=curl(record["tarball"],5_000_000)
    got="sha512-"+base64.b64encode(hashlib.sha512(payload).digest()).decode()
    need(got==record["registry_integrity"],"tarball digest mismatch")
    decompressed=0
    with tarfile.open(fileobj=io.BytesIO(payload),mode="r:gz") as archive:
        for member in archive:
            p=PurePosixPath(member.name)
            need(len(p.parts)>=1 and p.parts[0]=="package" and ".." not in p.parts,"bad archive path")
            if member.isdir():
                continue
            need(member.isfile() and len(p.parts)>1,"nonregular archive member")
            decompressed+=member.size
            need(decompressed<=12_000_000,"uncompressed budget")
            f=archive.extractfile(member)
            content=f.read(member.size+1)
            need(len(content)==member.size,"archive entry size differs")
            for where in locations:
                dest=stage/where/Path(*p.parts[1:])
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(content)
    for where in locations:
        meta=json.loads((stage/where/"package.json").read_bytes())
        need(meta["name"]==record["name"] and meta["version"]==record["version"],"extracted identity mismatch")
    return len(payload)


def main():
    source,prefix,output=map(Path,sys.argv[1:])
    start=time.monotonic()
    found=closure(source)
    groups={}
    for location,item in found.items():
        groups.setdefault(item,[]).append(location)
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        metadata_map=dict(zip(groups,pool.map(metadata,groups,timeout=240),strict=True))
        source_records=[metadata_map[item]|{"locations":locations} for item,locations in groups.items()]
        manifest={"lock_sha256":LOCK_SHA,"source_packages":source_records,
                  "locations":len(found),"packages":len(source_records),
                  "original_lock_integrity_entries":sum(v[2] is not None for v in found.values()),
                  "lifecycle_scripts_executed":0,"acquisition_only_endpoint":"https://registry.npmjs.org/"}
        output.write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
        for size_result, record in zip(pool.map(lambda r:extract(r,prefix,r["locations"]),source_records,timeout=240),
                                      source_records,strict=True):
            record["compressed_size"]=size_result
            record["tarball_bytes_verified"]=True
        manifest["seconds"]=round(time.monotonic()-start,6)
        output.write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
    print(f"verified_locations={len(found)} registry_artifacts={len(source_records)} lifecycle_scripts_executed=0")


if __name__=="__main__":
    main()

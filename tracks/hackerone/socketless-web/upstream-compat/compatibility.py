"""Run a pinned upstream tutorial app through an in-process, isolated ASGI client."""
import asyncio
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import subprocess
import sys
import time

PROJECT=Path(__file__).resolve().parent
EXPECTED_SOURCE="8e11a925865ef6e1ba9e8a748f3f1d22f5549551a492e473291be0590d3c9785"
UPSTREAM="95f8322ee1dcda7ceace7b1c4f6c9915b36d748f"
PATH_CASES={
    "root":("/","/",200),
    "self":("/users/me","/users/me",200),
    "items":("/items/","/items/",200),
    "ordinary_absent":("/items/sample-absent","/items/{item_id}",404),
    "schema":("/openapi.json","/openapi.json",200),
}
# These are synthetic parameters documented and shipped in this tutorial, not credentials.
QUERY={"token":"jessica"}
HEADERS={"X-Token":"fake-super-secret-token"}


def encode(data):
    return json.dumps(data,sort_keys=True,indent=2,ensure_ascii=False)


def check_source(path):
    manifest=(PROJECT/"UPSTREAM-SHA256SUMS").read_bytes()
    assert hashlib.sha256(manifest).hexdigest()==EXPECTED_SOURCE
    files={}
    for line in manifest.decode().splitlines():
        sha, relative=line.split("  ",1)
        file=path/relative
        assert file.resolve().is_relative_to(path) and not file.is_symlink()
        assert hashlib.sha256(file.read_bytes()).hexdigest()==sha
        files[relative]=sha
    inventory={str(f.relative_to(path)) for f in (path/"app").rglob("*") if f.is_file()}
    assert len(files)==8 and inventory==set(files)
    return files


class AllowlistedAudit:
    """A harness-layer observer, not an upstream native access logger."""
    def __init__(self,upstream, out):
        self.app=upstream
        self.out=out
        self.path=None
        self.case=None

    async def __call__(self,scope,receive,send):
        fixed, template, _=PATH_CASES[self.case]
        assert scope["type"]=="http" and scope["method"]=="GET" and scope["path"]==fixed==self.path
        async def forward(message):
            if message["type"]=="http.response.start":
                self.out.append({"case":self.case,"method":"GET","route":template,"status":message["status"]})
            await send(message)
        await self.app(scope,receive,forward)


async def evaluate(upstream):
    from httpx import ASGITransport, AsyncClient
    logs=[]
    observed=[]
    wrapper=AllowlistedAudit(upstream,logs)
    transport=ASGITransport(app=wrapper,raise_app_exceptions=True)
    async with AsyncClient(transport=transport,base_url="http://test.invalid",trust_env=False,follow_redirects=False,timeout=2) as client:
        for case,(path,template,expected) in PATH_CASES.items():
            wrapper.case,wrapper.path=case,path
            response=await client.get(path,params=QUERY if case!="schema" else None,
                                      headers=HEADERS if case in ("items","ordinary_absent") else None)
            assert response.status_code==expected and response.headers["content-type"].startswith("application/json")
            body=response.json()
            if case=="root":
                assert body=={"message":"Hello Bigger Applications!"}
            elif case=="self":
                assert body=={"username":"fakecurrentuser"}
            elif case=="items":
                assert isinstance(body,dict) and set(body)=={"plumbus","gun"}
            elif case=="ordinary_absent":
                assert body=={"detail":"Item not found"}
            elif case=="schema":
                assert {"/","/users/me","/items/","/items/{item_id}","/admin/"} <= body["paths"].keys()
            observed.append({"case":case,"method":"GET","route":template,"status":response.status_code})
    filtered=json.loads(subprocess.check_output(["jq","-c","."],input=encode(logs).encode()))
    assert filtered==observed and len({r["case"] for r in filtered})==len(PATH_CASES)
    retained=encode(filtered)
    assert all(s not in retained for s in ("x-token","X-Token","fake-super-secret-token","jessica","?token","sample-absent"))
    return {"responses":observed,"observer_log":filtered,"client_log_matched":True,
            "synthetic_token_or_raw_query_in_retained_log":False}


def child(path,parent_net,parent_pid):
    assert os.getpid()==1 and os.readlink("/proc/self/ns/net")!=parent_net and os.readlink("/proc/self/ns/pid")!=parent_pid
    interfaces=[x.split(":",1)[0].strip() for x in Path("/proc/net/dev").read_text().splitlines()[2:]]
    ipv4=Path("/proc/net/route").read_text().splitlines()[1:]
    ipv6=[x for x in Path("/proc/net/ipv6_route").read_text().splitlines() if x.split()[-1]!="lo"]
    assert interfaces==["lo"] and not ipv4 and not ipv6
    files=check_source(path)
    sys.path.insert(0,str(path))
    from app.main import app
    assert app.debug is False and app.docs_url=="/docs" and app.redoc_url=="/redoc" and app.openapi_url=="/openapi.json"
    info=asyncio.run(evaluate(app))
    assert check_source(path)==files
    return {**info,"upstream_commit":UPSTREAM,"upstream_ref":"0.141.1","upstream_files_sha256":files,
            "effective_configuration":{"debug":app.debug,"docs_url":app.docs_url,"redoc_url":app.redoc_url,
                                       "openapi_url":app.openapi_url,"browser_docs_opened":False},
            "isolation":{"network_namespace_distinct":True,"pid_namespace_distinct":True,"interfaces":interfaces,
                         "ipv4_routes":len(ipv4),"ipv6_non_loopback_routes":len(ipv6),"listener":False,
                         "transport":"in-process HTTPX ASGI only"},
            "versions":{n:importlib.metadata.version(n) for n in ("fastapi","starlette","httpx")}|
             {"python":sys.version.split()[0],"jq":subprocess.check_output(["jq","--version"],text=True).strip()}}


def cli():
    if not __debug__:
        raise SystemExit("Assertions required")
    if len(sys.argv)==5 and sys.argv[1]=="_isolated":
        print(encode(child(Path(sys.argv[2]).resolve(),sys.argv[3],sys.argv[4])))
        return
    if len(sys.argv)!=2:
        raise SystemExit("Supply only the local directory holding a verified upstream app package")
    start=time.monotonic()
    path=Path(sys.argv[1]).resolve()
    check_source(path)
    p=subprocess.run(["unshare","--user","--map-root-user","--net","--pid","--fork","--kill-child",
                      sys.executable,"-B",str(Path(__file__).resolve()),"_isolated",str(path),
                      os.readlink("/proc/self/ns/net"),os.readlink("/proc/self/ns/pid")],
                     cwd=PROJECT,capture_output=True,timeout=10)
    if p.returncode or p.stderr:
        raise RuntimeError(p.stderr.decode(errors="replace"))
    print(encode({**json.loads(p.stdout),"isolated_process_exit":p.returncode,
                  "elapsed_s":round(time.monotonic()-start,6),"fees":"no new paid component; measured billing unknown"}))


if __name__=="__main__":
    cli()

"""Test only a fixed upstream Starlette CORS release with ordinary local ASGI calls."""
import asyncio
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path,PurePosixPath
import stat
import sys
from tempfile import TemporaryDirectory
import time
import zipfile

WHEEL_SHA="67f8e99895493dd2911a03f11314af6ceebeae4e704bb9f43dfc6a9db151c93e"
CORS_BLOB="fe4c234950d8906be6f58326ec8877d0d3057115"
UPSTREAM="2269e9a08c1edd3dfdea865710f40f84c857b623"
ORIGIN="https://reader.example.invalid"
OTHER="https://not-listed.example.invalid"
PREFLIGHT_VARY={"origin","access-control-request-method","access-control-request-headers",
                "access-control-request-private-network"}


def gate():
    uid=os.getuid()
    interfaces=[row.split(":",1)[0].strip() for row in Path("/proc/net/dev").read_text().splitlines()[2:]]
    ipv4=[x for x in Path("/proc/net/route").read_text().splitlines() if x and not x.startswith("Iface")]
    ipv6=[x for x in Path("/proc/net/ipv6_route").read_text().splitlines() if x and x.split()[-1]!="lo"]
    cap=int(next(l.split()[1] for l in Path("/proc/self/status").read_text().splitlines() if l.startswith("CapEff:")),16)
    if not uid or interfaces!=["lo"] or ipv4 or ipv6 or cap:
        raise ValueError("requires previously approved isolated cloud with ordinary UID, only lo, and zero routes out")
    return {"ordinary_uid":True,"interfaces":interfaces,"routes_out":len(ipv4)+len(ipv6),"effective_capabilities":cap}


def stage(wheel,root):
    with wheel.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==WHEEL_SHA
    with zipfile.ZipFile(wheel) as z:
        names=set()
        total=0
        for info in z.infolist():
            p=PurePosixPath(info.filename)
            assert p.parts and not p.is_absolute() and ".." not in p.parts and all(p.parts)
            assert p.parts[0] in ("starlette","starlette-1.7.0.dist-info")
            assert info.filename not in names
            names.add(info.filename)
            if info.is_dir():
                continue
            mode=(info.external_attr>>16)&0xffff
            assert stat.S_IFMT(mode) in (0,stat.S_IFREG)
            total+=info.file_size
            assert total<=4_000_000
            dest=root/Path(*p.parts)
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(z.read(info))
    raw=(root/"starlette/middleware/cors.py").read_bytes()
    assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==CORS_BLOB
    return len(names),hashlib.sha256(raw).hexdigest()


async def check(root):
    assert not any(k=="starlette" or k.startswith("starlette.") for k in sys.modules)
    sys.path.insert(0,str(root))
    from starlette.middleware.cors import CORSMiddleware
    from starlette.responses import JSONResponse
    import httpx
    import starlette
    import starlette.middleware.cors as cors_module
    assert starlette.__version__=="1.7.0"
    assert Path(cors_module.__file__).resolve().is_relative_to(root)
    sink_calls=[]
    async def app(scope,receive,send):
        assert scope["method"]=="GET" and scope["path"]=="/catalog"
        sink_calls.append(scope["method"])
        await JSONResponse({"kind":"synthetic catalog"},headers={"Vary":"Accept-Encoding"})(scope,receive,send)
    fixed=CORSMiddleware(app,allow_origins=[ORIGIN],allow_methods=["GET"],allow_headers=["X-Catalog-Scope"],
                         allow_credentials=False)
    cases=[
        ("plain","GET",{},200,False,{"origin","accept-encoding"}),
        ("allow_get","GET",{"Origin":ORIGIN},200,True,{"origin","accept-encoding"}),
        ("allow_preflight","OPTIONS",{"Origin":ORIGIN,"Access-Control-Request-Method":"GET",
                                        "Access-Control-Request-Headers":"X-Catalog-Scope"},200,True,PREFLIGHT_VARY),
        ("deny_unlisted_origin","OPTIONS",{"Origin":OTHER,"Access-Control-Request-Method":"GET",
                                            "Access-Control-Request-Headers":"X-Catalog-Scope"},400,False,PREFLIGHT_VARY),
    ]
    out={}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=fixed),base_url="http://catalog.example.invalid",
                                 follow_redirects=False,trust_env=False,timeout=2) as client:
        for name,method,headers,code,allow,vary in cases:
            before=len(sink_calls)
            res=await client.request(method,"/catalog",headers=headers)
            hit=len(sink_calls)-before
            vary_observed={key.strip().lower() for line in res.headers.get_list("vary") for key in line.split(",")}
            assert vary_observed==vary and res.status_code==code
            assert res.headers.get("access-control-allow-origin")== (ORIGIN if allow else None)
            assert "access-control-allow-credentials" not in res.headers
            if method=="GET":
                assert hit==1 and res.json()=={"kind":"synthetic catalog"}
            else:
                assert hit==0
            out[name]={"http_status":res.status_code,"vary":sorted(vary_observed),"origin_explicitly_allowed":allow,
                       "synthetic_handler_called":bool(hit)}
    return out,{"python":sys.version.split()[0],"starlette":starlette.__version__,
                "httpx":version("httpx"),"anyio":version("anyio")}


def main():
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Provide only the pinned local wheel (assertions required).")
    started=time.monotonic()
    boundary=gate()
    with TemporaryDirectory(prefix="starlette-fixed-owned-") as temp:
        root=Path(temp)
        count,source=stage(Path(sys.argv[1]),root)
        rows,versions=asyncio.run(check(root))
        assert gate()==boundary
    assert not root.exists()
    print(json.dumps({"source_commit":UPSTREAM,"pypi_wheel_sha256":WHEEL_SHA,"cors_git_blob":CORS_BLOB,
                      "cors_sha256":source,"versions":versions,"case_count":len(rows),"cases":rows,
                      "archive_members_verified":count,"environment":boundary,
                      "transport":"HTTPX ASGI in memory; no listener, browser, DNS or proxy",
                      "elapsed_seconds":round(time.monotonic()-started,6),"temporary_files_removed":True,
                      "pre_fix_executed":False,"billing":"no new service or install; exact metering unknown"},
                     indent=2,sort_keys=True))


if __name__=="__main__":
    main()

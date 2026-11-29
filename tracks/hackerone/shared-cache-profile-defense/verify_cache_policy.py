"""Verify normal public/private/no-store response policy through an owned real shared cache."""
from collections import Counter
import hashlib
import http.client
import importlib.util
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import time

BASE=Path(__file__).resolve().parent
PRIOR_SHA="51bfa530a0bba2ee3f14b18e2475abb04c51051d2959519dac20fd8c982b2d38"
NGINX_SHA="6e333f8e647e2369fb2c6ef6c7bd114109351fd00e02344a8043321e8570f4ed"
PROFILES={"one":"synthetic profile amber","two":"synthetic profile cedar"}
SESSIONS={"fixture-session-one":"one","fixture-session-two":"two"}
PUBLIC="fictional public catalog"


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def tcp_is_live(addr):
    assert addr[0]=='127.0.0.1'
    try:
        with socket.create_connection(addr,timeout=.2):
            return True
    except OSError:
        return False


def await_start(ready,alive):
    until=time.monotonic()+3
    while not ready():
        if not alive() or time.monotonic()>=until:
            raise RuntimeError("owned loopback readiness not established")
        time.sleep(.02)


def request(addr,path,role):
    assert addr[0]=='127.0.0.1' and path in ('/catalog','/summary','/detail')
    conn=http.client.HTTPConnection(*addr,timeout=2)
    try:
        headers={'Cookie':f'lab_session=fixture-session-{role}'} if role else {}
        conn.request('GET',path,headers=headers)
        res=conn.getresponse()
        raw=res.read(8193)
        assert len(raw)<=8192
        assert res.getheader('Set-Cookie') is None and res.getheader('Vary') is None
        return res.status,res.getheader('Cache-Control'),res.getheader('X-Lab-Cache'),json.loads(raw)
    finally:
        conn.close()


def test(root,nginx,wheel,prior):
    assert digest(nginx)==NGINX_SHA and digest(prior)==PRIOR_SHA
    spec=importlib.util.spec_from_file_location('previous_verified_starlette',prior)
    previous=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    boundary=previous.gate()
    vendor=root/'starlette-fixed';vendor.mkdir()
    wheel_members,cors_sha=previous.stage(wheel,vendor)
    assert 'starlette' not in sys.modules
    sys.path.insert(0,str(vendor))
    import starlette
    from starlette.applications import Starlette
    from starlette.authentication import AuthCredentials, AuthenticationBackend, SimpleUser
    from starlette.middleware import Middleware
    from starlette.middleware.authentication import AuthenticationMiddleware
    from starlette.responses import JSONResponse
    from starlette.routing import Route
    import uvicorn
    assert starlette.__version__=='1.7.0' and Path(starlette.__file__).is_relative_to(vendor)

    class FixtureIdentity(AuthenticationBackend):
        async def authenticate(self,conn):
            role=SESSIONS.get(conn.cookies.get("lab_session"))
            if role is not None:
                return AuthCredentials(["authenticated"]),SimpleUser(role)
            return None

    upstream=Counter()
    serial=0
    async def handler(req):
        nonlocal serial
        serial+=1
        path=req.url.path
        upstream[path]+=1
        if path=='/catalog':
            return JSONResponse({"catalog":PUBLIC,"origin_sequence":serial},headers={"Cache-Control":"public, max-age=60"})
        if not req.user.is_authenticated:
            return JSONResponse({"result":"identity required"},status_code=401,headers={"Cache-Control":"no-store"})
        assert req.user.display_name in PROFILES
        policy="private, max-age=60" if path=='/summary' else "no-store"
        return JSONResponse({"profile":PROFILES[req.user.display_name],"origin_sequence":serial},
                            headers={"Cache-Control":policy})

    routes=('/catalog','/summary','/detail')
    app=Starlette(routes=[Route(path,handler,methods=['GET']) for path in routes],
                  middleware=[Middleware(AuthenticationMiddleware,backend=FixtureIdentity())])
    origin_sock=socket.socket()
    origin_sock.bind(('127.0.0.1',0))
    origin=origin_sock.getsockname()
    server=uvicorn.Server(uvicorn.Config(app,host='127.0.0.1',port=origin[1],loop='asyncio',http='h11',ws='none',
                                        lifespan='off',access_log=False,proxy_headers=False,log_level='warning'))
    thread=threading.Thread(target=server.run,kwargs={'sockets':[origin_sock]},daemon=True)
    thread.start()
    proxy=None
    launch=None
    try:
        await_start(lambda:server.started,thread.is_alive)
        with socket.socket() as probe:
            probe.bind(('127.0.0.1',0)); proxy=probe.getsockname()
        config=root/'nginx.conf'
        config.write_text((BASE/'nginx.conf.template').read_text().replace('@ROOT@',str(root))
                          .replace('@PROXY@',str(proxy[1])).replace('@ORIGIN@',str(origin[1])))
        args=[str(nginx),'-p',str(root)+'/', '-c',str(config),'-e',str(root/'startup.log')]
        env={'PATH':'/usr/bin:/bin','HOME':str(root),'LC_ALL':'C'}
        subprocess.run(args+['-t'],cwd=root,env=env,capture_output=True,timeout=4,check=True)
        with (root/'launcher.log').open('wb') as log:
            launch=subprocess.Popen(args,cwd=root,env=env,stdout=log,stderr=log)
        await_start(lambda:tcp_is_live(proxy),lambda:launch.poll() is None)
        matrix=[('/catalog','one','MISS'),('/catalog','two','HIT'),('/catalog',None,'HIT'),
                ('/summary','one','MISS'),('/summary','one','MISS'),('/summary','two','MISS'),('/summary','two','MISS'),
                ('/detail','one','MISS'),('/detail','one','MISS'),('/detail','two','MISS'),('/detail','two','MISS'),
                ('/summary',None,'MISS'),('/detail',None,'MISS'),('/catalog','one','HIT')]
        evidence=[]
        seen=set()
        for path,role,expected_cache in matrix:
            before=upstream[path]
            code,policy,status,body=request(proxy,path,role)
            assert status==expected_cache,(path,role,code,policy,status)
            assert upstream[path]-before==(status=='MISS')
            if path=='/catalog':
                assert code==200 and body=={"catalog":PUBLIC,"origin_sequence":1}
                assert policy=='public, max-age=60'
            elif role is None:
                assert code==401 and policy=='no-store' and body=={"result":"identity required"}
            else:
                assert code==200 and body.get('profile')==PROFILES[role]
                assert policy==('private, max-age=60' if path=='/summary' else 'no-store')
                seq=body['origin_sequence']
                assert seq not in seen
                seen.add(seq)
            evidence.append({"case":len(evidence)+1,"path":path[1:],"fictional_identity":"none" if role is None else role,
                             "status":code,"cache":status,"cache_control":policy,"origin_delta":upstream[path]-before,
                             "body_matches_expected_profile_or_public_scope":True})
        cache_files=[p for p in (root/'cache').rglob('*') if p.is_file()]
        payloads=[p.read_bytes() for p in cache_files]
        assert len(payloads)==1 and PUBLIC.encode() in payloads[0]
        assert all(all(x.encode() not in body for x in PROFILES.values()) for body in payloads)
        assert dict(upstream)=={'/catalog':1,'/summary':5,'/detail':5}
        assert boundary==previous.gate()
    finally:
        if launch is not None:
            launch.terminate()
            try:
                exit=launch.wait(timeout=3)
            except subprocess.TimeoutExpired:
                launch.kill(); launch.wait(); raise
            assert exit==0
        server.should_exit=True
        thread.join(4)
        origin_sock.close()
        assert not thread.is_alive()
    assert not tcp_is_live(origin) and not tcp_is_live(proxy)
    return {"cases":evidence,"upstream_counts":dict(upstream),"hits":sum(r['cache']=='HIT' for r in evidence),
            "misses":sum(r['cache']=='MISS' for r in evidence),
            "cache_disk_files":len(payloads),"cache_disk_contains_only_public_fixture":True,
            "cache_disk_contains_profile_fixture":False,"listeners_removed":True,
            "nginx_config_exit":0,"nginx_exit":exit,"wheel_members_checked":wheel_members,"cors_source_sha256":cors_sha,
            "versions":{"python":sys.version.split()[0],"starlette":starlette.__version__,"uvicorn":uvicorn.__version__},
            "boundary":boundary,"auth_provenance":"real Starlette AuthenticationMiddleware with synthetic cookie identity backend"}


def main():
    assert __debug__ and len(sys.argv)==4
    before=time.monotonic()
    nginx,wheel,prior=[Path(p).resolve() for p in sys.argv[1:]]
    with tempfile.TemporaryDirectory(prefix='private-shared-cache-policy-') as d:
        out=test(Path(d),nginx,wheel,prior)
    assert not Path(d).exists()
    print(json.dumps({**out,"seconds":round(time.monotonic()-before,6),"temporary_run_removed":True,
                      "cost":"no new services or installs; metering unknown"},sort_keys=True,indent=2))


if __name__=='__main__':
    main()

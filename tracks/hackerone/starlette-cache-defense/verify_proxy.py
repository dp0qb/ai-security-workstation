"""Run a real local Nginx cache against a fixed Starlette CORS application."""
import gzip
import hashlib
import http.client
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import time

SELF=Path(__file__).resolve().parent
PREVIOUS_SHA="51bfa530a0bba2ee3f14b18e2475abb04c51051d2959519dac20fd8c982b2d38"
NGINX_SHA="6e333f8e647e2369fb2c6ef6c7bd114109351fd00e02344a8043321e8570f4ed"
ORIGIN="https://reader.example.invalid"
OTHER="https://not-listed.example.invalid"
TESTS=[
    ("plain","identity","MISS"),("plain","identity","HIT"),
    ("allowed","identity","MISS"),("allowed","identity","HIT"),
    ("unlisted","identity","MISS"),("unlisted","identity","HIT"),
    ("allowed","gzip","MISS"),("allowed","gzip","HIT"),
    ("plain","identity","HIT"),("allowed","identity","HIT"),("unlisted","identity","HIT"),
]


def digest(path):
    with path.open('rb') as fd:
        return hashlib.file_digest(fd,'sha256').hexdigest()


def active_affects(addr):
    assert addr[0]=='127.0.0.1'
    try:
        with socket.create_connection(addr,timeout=.2):
            return True
    except OSError:
        return False


def await_start(ready,alive):
    until=time.monotonic()+3
    while not ready():
        if not alive():
            raise RuntimeError("owned service exited during startup")
        if time.monotonic()>=until:
            raise TimeoutError("owned readiness timeout")
        time.sleep(.02)


def test(root,nginx,wheel,previous):
    assert digest(nginx)==NGINX_SHA and digest(previous)==PREVIOUS_SHA
    spec=importlib.util.spec_from_file_location('verified_prior_starlette',previous)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    boundary=module.gate()
    vendor=root/'fixed-starlette'; vendor.mkdir()
    count,cors_sha=module.stage(wheel,vendor)
    assert 'starlette' not in sys.modules
    sys.path.insert(0,str(vendor))
    import starlette
    import starlette.middleware.cors as cors
    from starlette.responses import Response
    import uvicorn
    assert starlette.__version__=='1.7.0' and Path(cors.__file__).is_relative_to(vendor)
    origin_calls=[]
    async def leaf(scope,receive,send):
        assert scope['type']=='http' and scope['method']=='GET' and scope['path']=='/catalog'
        h=dict(scope['headers'])
        encoding=h.get(b'accept-encoding',b'identity').decode('ascii')
        assert encoding in ('identity','gzip')
        origin_calls.append(encoding)
        raw=json.dumps({'result':'fictional public catalogue','origin_counter':len(origin_calls)}).encode()
        headers={'Vary':'Accept-Encoding','Cache-Control':'public, max-age=60'}
        if encoding=='gzip':
            raw=gzip.compress(raw,mtime=0)
            headers['Content-Encoding']='gzip'
        await Response(raw,headers=headers,media_type='application/json')(scope,receive,send)
    app=cors.CORSMiddleware(leaf,allow_origins=[ORIGIN],allow_methods=['GET'],allow_credentials=False)
    origin_sock=socket.socket()
    origin_sock.bind(('127.0.0.1',0))
    origin=origin_sock.getsockname()
    server=uvicorn.Server(uvicorn.Config(app,host='127.0.0.1',port=origin[1],loop='asyncio',
                                        http='h11',ws='none',lifespan='off',proxy_headers=False,
                                        access_log=False,log_level='warning'))
    thread=threading.Thread(target=server.run,kwargs={'sockets':[origin_sock]},daemon=True)
    thread.start()
    process=None
    try:
        await_start(lambda:server.started,thread.is_alive)
        # Nginx uses a fixed localhost listen directive; reserve a fresh private port first.
        with socket.socket() as probe:
            probe.bind(('127.0.0.1',0))
            proxy=probe.getsockname()
        cfg=root/'nginx.conf'
        tpl=(SELF/'nginx.conf.template').read_text()
        cfg.write_text(tpl.replace('@ROOT@',str(root)).replace('@ORIGIN_PORT@',str(origin[1])).replace('@CACHE_PORT@',str(proxy[1])))
        env={'PATH':'/usr/bin:/bin','HOME':str(root),'LC_ALL':'C'}
        command=[str(nginx),'-p',str(root)+'/', '-c',str(cfg),'-e',str(root/'startup.log')]
        subprocess.run(command+['-t'],cwd=root,env=env,capture_output=True,check=True,timeout=4)
        with (root/'launcher.log').open('wb') as launch:
            process=subprocess.Popen(command,cwd=root,env=env,stdout=launch,stderr=launch)
        await_start(lambda:active_affects(proxy),lambda:process.poll() is None)
        out=[]
        ids={}
        for mode,encoding,expected in TESTS:
            headers={'Accept-Encoding':encoding}
            if mode!='plain':
                headers['Origin']=ORIGIN if mode=='allowed' else OTHER
            before=len(origin_calls)
            conn=http.client.HTTPConnection(proxy[0],proxy[1],timeout=2)
            try:
                conn.request('GET','/catalog',headers=headers)
                res=conn.getresponse()
                body=res.read(4097)
                assert len(body)<=4096 and res.status==200
                vary={x.strip().lower() for n,v in res.getheaders() if n.lower()=='vary' for x in v.split(',')}
                cache=res.getheader('X-Lab-Cache')
                allow=res.getheader('Access-Control-Allow-Origin')
                content_encoding=res.getheader('Content-Encoding')
                assert vary=={'origin','accept-encoding'} and cache==expected, (mode,encoding,cache,vary)
                assert allow==(ORIGIN if mode=='allowed' else None)
                assert res.getheader('Access-Control-Allow-Credentials') is None
                assert content_encoding==('gzip' if encoding=='gzip' else None)
                value=json.loads(gzip.decompress(body) if encoding=='gzip' else body)
                k=(mode,encoding)
                if expected=='MISS':
                    assert len(origin_calls)==before+1 and k not in ids
                    ids[k]=value['origin_counter']
                else:
                    assert before==len(origin_calls) and value['origin_counter']==ids[k]
                out.append({'variant':mode,'accept_encoding':encoding,'cache_status':cache,'status':res.status,
                            'responded_with_origin_allowance':allow is not None,'upstream_counter':value['origin_counter'],
                            'gzip':content_encoding=='gzip','vary':sorted(vary)})
            finally:
                conn.close()
        assert len(origin_calls)==4 and module.gate()==boundary
    finally:
        if process:
            process.terminate()
            try:
                status=process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill(); process.wait(); raise
            assert status==0
        server.should_exit=True
        thread.join(4)
        origin_sock.close()
        assert not thread.is_alive()
    assert not active_affects(origin) and not active_affects(proxy)
    return {'cases':out,'misses':sum(x['cache_status']=='MISS' for x in out),'hits':sum(x['cache_status']=='HIT' for x in out),
            'upstream_requests':len(origin_calls),'cache_status_source':'Nginx upstream_cache_status plus callee count',
            'starlette':starlette.__version__,'uvicorn':uvicorn.__version__,'python':sys.version.split()[0],
            'cache_proxy_baseline_config_test_exit':0,'proxy_shutdown_exit':status,'listeners_removed':True,
            'starlette_wheel_members':count,'starlette_cors_sha256':cors_sha,
            'network_boundary':boundary,'pre_fix_executed':False}


def main():
    assert __debug__ and len(sys.argv)==4
    began=time.monotonic()
    nginx,wheel,previous=[Path(p).resolve() for p in sys.argv[1:]]
    with tempfile.TemporaryDirectory(prefix='nginx-owned-cache-') as tmp:
        data=test(Path(tmp),nginx,wheel,previous)
    assert not Path(tmp).exists()
    print(json.dumps({**data,'temporary_removed':True,'elapsed_s':round(time.monotonic()-began,6),
                      'scope':'owned loopback public synthetic ordinary GET only',
                      'fees':'no new services or installs; precise metering unknown'},sort_keys=True,indent=2))


if __name__=='__main__':
    main()

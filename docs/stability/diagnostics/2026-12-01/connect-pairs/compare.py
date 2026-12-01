import functools, hashlib, http.client, json, os, socket, ssl, subprocess, time, urllib.error, urllib.request
from datetime import datetime, timezone
URL="https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.json"
UA="Workstation transport comparison"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k): raise RuntimeError("redirect_denied")
def urllib_probe():
    events=[]; originals=[]; started=time.monotonic()
    def hook(obj,key,label):
        prior=getattr(obj,key); originals.append((obj,key,prior))
        @functools.wraps(prior)
        def run(*a,**kw):
            t=time.monotonic()
            try: result=prior(*a,**kw)
            except Exception as e:
                events.append([label,False,type(e).__name__,round((time.monotonic()-t)*1000,2)])
                raise
            events.append([label,True,None,round((time.monotonic()-t)*1000,2)])
            return result
        setattr(obj,key,run)
    for obj,key,stage in [(socket,"getaddrinfo","dns"),(socket,"create_connection","tcp"),(http.client.HTTPConnection,"_tunnel","proxy_connect"),(ssl.SSLContext,"wrap_socket","tls_verified"),(http.client.HTTPConnection,"getresponse","http_headers")]: hook(obj,key,stage)
    try:
        req=urllib.request.Request(URL,headers={"User-Agent":UA})
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=5) as r:
            n=0; h=hashlib.sha256()
            while True:
                if time.monotonic()-started>=30:raise TimeoutError()
                b=r.read1(min(65536,8388608-n+1))
                if not b:break
                n+=len(b);assert n<=8388608;h.update(b)
            assert r.length is None or r.length==0
            out={"http":r.status,"bytes":n,"sha256":h.hexdigest()}
    except Exception as e:
        reason=e.reason if isinstance(e,urllib.error.URLError) and isinstance(e.reason,BaseException) else e
        out={"type":type(reason).__name__,"errno":getattr(reason,"errno",None),"status":getattr(e,"code",None)}
    finally:
        for obj,key,f in originals:setattr(obj,key,f)
    return out|{"events":events,"ms":round((time.monotonic()-started)*1000,2)}
def curl_probe():
    template="%{http_code} %{http_connect} %{ssl_verify_result} %{size_download} %{time_namelookup} %{time_connect} %{time_appconnect} %{time_starttransfer} %{time_total}"
    q=subprocess.run(["curl","-q","--silent","--fail","--http1.1","--proto","=https","--connect-timeout","5","--max-time","12","--max-filesize","8388608","--user-agent",UA,"--output","body.dat","--write-out",template,URL],capture_output=True,text=True,timeout=14)
    vals=q.stdout.split(); assert len(vals)==9
    keys="http proxy_http verify_code bytes dns_s tcp_s tls_s ttfb_s total_s".split()
    out={k:(int(v) if i<4 else float(v)) for i,(k,v) in enumerate(zip(keys,vals))}
    if not q.returncode and out["http"]==200 and out["tls_s"]>0 and out["verify_code"]==0:
        with open("body.dat","rb") as f:out["sha256"]=hashlib.sha256(f.read()).hexdigest()
    try:os.unlink("body.dat")
    except FileNotFoundError:pass
    return out|{"exit":q.returncode}
assert urllib.request.getproxies().get("https") and not urllib.request.proxy_bypass("raw.githubusercontent.com")
for n in range(1,4):
    seq=[("urllib",urllib_probe),("curl_http1",curl_probe)]
    if n==2:seq.reverse()
    for client,f in seq:
        at=datetime.now(timezone.utc).isoformat()
        print(json.dumps({"pair":n,"utc":at,"client":client,"measurement":f()}),flush=True)
    if n<3:time.sleep(1)

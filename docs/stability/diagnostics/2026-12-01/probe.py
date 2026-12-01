import hashlib,http.client,json,os,socket,ssl,subprocess,time,urllib.error,urllib.request
HOST="raw.githubusercontent.com"
URL="https://"+HOST+"/cisagov/kev-data/develop/known_exploited_vulnerabilities.json"
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs): raise urllib.error.HTTPError(URL,302,"redirect denied",{},None)
def run(name,func):
 t=time.monotonic()
 try: out={"ok":True,**func()}
 except Exception as e:
  cause=e.reason if isinstance(e,urllib.error.URLError) and isinstance(e.reason,BaseException) else e
  out={"ok":False,"category":type(e).__name__,"cause":type(cause).__name__}
  for k in ("errno","code","verify_code"):
   x=getattr(cause,k,None)
   if isinstance(x,int):out[k]=x
 return {"stage":name,"elapsed_ms":round((time.monotonic()-t)*1000,2),**out}
px={k:bool(os.environ.get(k)) for k in ("HTTPS_PROXY","https_proxy","HTTP_PROXY","http_proxy","ALL_PROXY","all_proxy","NO_PROXY","no_proxy")}
p=urllib.request.getproxies()
direct=not p.get("https") or urllib.request.proxy_bypass(HOST)
def dns(): return {"families":sorted(set(int(a[0]) for a in socket.getaddrinfo(HOST,443,type=socket.SOCK_STREAM)))}
def tcp():
 with socket.create_connection((HOST,443),4) as sock: return {"family":int(sock.family)}
def tls():
 with socket.create_connection((HOST,443),4) as sock:
  with ssl.create_default_context().wrap_socket(sock,server_hostname=HOST) as t:return {"protocol":t.version(),"cert_verified":True}
def get():
 with urllib.request.build_opener(NoRedirect()).open(URL,timeout=5) as r:
  l=r.length; data=r.read(8*1024*1024+1)
  assert len(data)<=8*1024*1024 and (l is None or l==len(data))
  return {"status":r.status,"content_type":r.headers.get_content_type(),"content_length":l,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
def curl():
 fmt='status=%{http_code} verify_code=%{ssl_verify_result} bytes=%{size_download} dns_s=%{time_namelookup} connect_s=%{time_connect} tls_s=%{time_appconnect} first_byte_s=%{time_starttransfer} total_s=%{time_total}'
 q=subprocess.run(["curl","-q","--silent","--fail","--proto","=https","--connect-timeout","5","--max-time","14","--max-filesize","8388608","--output",os.devnull,"--write-out",fmt,URL],capture_output=True,text=True,timeout=16)
 return {"exit":q.returncode,"metrics":q.stdout}
print(json.dumps({"proxy_env_present":px,"urllib_uses_direct_route":direct,"checks":[run("dns",dns)]+([run("tcp",tcp),run("tls",tls)] if direct else [{"stage":"tcp_tls_direct","skipped":"configured proxy route preserved"}])+[run("urllib_http_body",get),run("curl_https",curl)]},indent=2))

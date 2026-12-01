import functools, hashlib, http.client, json, socket, ssl, time, urllib.error, urllib.request
URL="https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.json"
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs): raise urllib.error.HTTPError(URL,302,"redirect denied",{},None)
events=[]
def decorate(obj,name,stage):
 prior=getattr(obj,name)
 @functools.wraps(prior)
 def wrapper(*a,**kw):
  t=time.monotonic()
  try: result=prior(*a,**kw)
  except Exception as e:
   events.append({"phase":stage,"ok":False,"class":type(e).__name__,"errno":getattr(e,"errno",None),"elapsed_ms":round((time.monotonic()-t)*1000,2)})
   raise
  events.append({"phase":stage,"ok":True,"elapsed_ms":round((time.monotonic()-t)*1000,2)})
  return result
 setattr(obj,name,wrapper)
decorate(socket,"getaddrinfo","resolver_on_configured_route")
decorate(socket,"create_connection","tcp_on_configured_route")
decorate(http.client.HTTPConnection,"_tunnel","proxy_connect")
decorate(ssl.SSLContext,"wrap_socket","verified_tls")
decorate(http.client.HTTPConnection,"getresponse","http_response_headers")
t=time.monotonic()
with_out={}
try:
 with urllib.request.build_opener(NoRedirect()).open(URL,timeout=5) as x:
  l=x.length; n=0; hh=hashlib.sha256()
  while time.monotonic()-t<30:
   b=x.read1(min(65536,8388608-n+1))
   if not b: break
   n+=len(b); assert n<=8388608
   hh.update(b)
  assert l is None or l==n
  with_out={"status":x.status,"content_type":x.headers.get_content_type(),"content_length":l,"body_bytes":n,"sha256":hh.hexdigest()}
except Exception as ex:
 e=ex.reason if isinstance(ex,urllib.error.URLError) and isinstance(ex.reason,BaseException) else ex
 with_out={"outer":type(ex).__name__,"inner":type(e).__name__,"errno":getattr(e,"errno",None)}
print(json.dumps({"elapsed_ms":round((time.monotonic()-t)*1000,2),"stages":events,"result":with_out},indent=2))

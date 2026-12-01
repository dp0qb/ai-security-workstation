"""Public registry metadata only; no wheel execution or cryptographic verification."""
import base64, concurrent.futures, hashlib, json, re, time, urllib.error, urllib.request
from pathlib import Path
from urllib.parse import quote
root=Path("raw");root.mkdir()
def sha(b): return hashlib.sha256(b).hexdigest()
def digest_names(d):
 return [(s.get("name"),s.get("digest",{}).get("sha256")) for s in d.get("subject",[])]
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs): return None
def check(x):
 name=re.sub(r"[-_.]+","-",x["name"].lower()); version=x["version"]; file=x["url"].split("/")[-1]
 url="https://pypi.org/integrity/"+"/".join(quote(s,safe="") for s in (name,version,file))+"/provenance"
 start=time.monotonic()
 row={"name":name,"version":version,"file":file,"wheel_sha256":x["sha256"],"url":url}
 try:
  with urllib.request.build_opener(NoRedirect()).open(urllib.request.Request(url,headers={"Accept":"application/json","User-Agent":"public-release-metadata-check/1"}),timeout=7) as f:
   status=f.status;b=f.read(600001)
 except urllib.error.HTTPError as e:
  status=e.code;b=e.read(600001)
 except Exception as e:
  return row|{"status":None,"result":"transport_unknown","error_class":type(e).__name__,"reason_type":type(getattr(e,"reason",None)).__name__,"seconds":round(time.monotonic()-start,4)}
 row|={"status":status,"seconds":round(time.monotonic()-start,4),"response_bytes":len(b)}
 if len(b)>600000: return row|{"result":"oversize_unknown"}
 (root/(name+".json")).write_bytes(b)
 row["response_sha256"]=sha(b)
 if status==404: return row|{"result":"metadata_not_returned_404"}
 if status!=200: return row|{"result":"http_unknown"}
 try:
  doc=json.loads(b)
  att=[]
  for bundle in doc["attestation_bundles"]:
   pub=bundle["publisher"]
   for a in bundle["attestations"]:
    statement=json.loads(base64.b64decode(a["envelope"]["statement"],validate=True))
    att.append({"predicate_type":statement.get("predicateType"),"claims_locked_filename_and_digest":(file,x["sha256"]) in digest_names(statement),"public_publisher":pub})
  if not att: return row|{"result":"malformed_or_empty"}
  return row|{"result":"metadata_present","attestations":att}
 except (KeyError,ValueError,TypeError): return row|{"result":"malformed_or_empty"}
xs=json.loads(Path("locked.json").read_bytes())["recorded_official_pypi_wheels"]
start=time.monotonic()
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as p:
 rows=list(p.map(check,xs))
print(json.dumps({"rows":rows,"stats":{k:sum(r["result"]==k for r in rows) for k in sorted({r["result"] for r in rows})},"seconds":round(time.monotonic()-start,4),"cryptographic_verification":False},indent=2))

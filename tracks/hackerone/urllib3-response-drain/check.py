import gzip, io, json
from urllib3.response import HTTPResponse
plain = b"ordinary inventory receipt"
encoded = gzip.compress(plain, mtime=0)
def response(body, headers):
    return HTTPResponse(body=io.BytesIO(body),headers=headers,preload_content=False)
a=response(encoded,{"Content-Encoding":"gzip"})
a.drain_conn()
assert not a._has_decoded_content and a.tell()==len(encoded)
b=response(encoded,{"Content-Encoding":"gzip"})
assert b.read(6)==plain[:6] and b.read()==plain[6:]
c=response(plain,{})
assert c.read()==plain
print(json.dumps({"discard_without_decoder":True,"normal_partial_read_matches":True,"plain_control_matches":True,"plain_bytes":len(plain)}))

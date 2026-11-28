"""Interoperability proof: host loopback curl to socketless isolated child."""
from contextlib import closing
import errno
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import select
from pathlib import Path
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import time

from accept import exchange

# Never accept mutable network destinations or forward request bodies/headers.
ROUTES = {"/", "/config"}
SCRIPT = """
import errno, json, os, socket, sys
from pathlib import Path
import accept
assert os.getpid()==1 and os.readlink('/proc/self/ns/net') != sys.argv[2]
assert [x.split(':',1)[0].strip() for x in Path('/proc/net/dev').read_text().splitlines()[2:]] == ['lo']
assert not Path('/proc/net/route').read_text().splitlines()[1:]
p=Path('/proc/net/ipv6_route')
assert p.exists() and all(x.split()[-1]=='lo' for x in p.read_text().splitlines())
with socket.socket() as a:
    a.settimeout(1)
    error=a.connect_ex(('127.0.0.1',int(sys.argv[3])))
assert error==errno.ENETUNREACH, error
print(json.dumps({'network_namespace_distinct':True,'pid_one':True,'parent_loopback':errno.errorcode[error],'non_loopback_routes':0}),flush=True)
accept.serve(Path(sys.argv[1]))
"""

class Adapter(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        if self.path not in ROUTES or self.headers.get("Content-Length") not in (None,"0") or "Transfer-Encoding" in self.headers:
            self.send_error(404)
            return
        status, headers, body = exchange(self.server.app,"GET",self.path,None)
        self.send_response(status)
        for key in ("content-type","content-length","cache-control","x-content-type-options","content-security-policy"):
            self.send_header(key,headers[key])
        self.end_headers()
        self.wfile.write(body.encode())
        self.server.served.append({"route":self.path,"status":status})

class FixedHTTP(HTTPServer):
    def get_request(self):
        conn, peer = super().get_request()
        conn.settimeout(1)
        return conn, peer

def main():
    if len(sys.argv)!=1 or not __debug__:
        raise SystemExit("No target or options accepted; assertions required")
    start=time.monotonic()
    with TemporaryDirectory(prefix="h1adapter-") as d, FixedHTTP(("127.0.0.1",0),Adapter) as http:
        http.timeout=2
        http.served=[]
        port=http.server_address[1]
        ns=os.readlink("/proc/self/ns/net")
        args=["unshare","--user","--map-root-user","--net","--pid","--fork","--kill-child",
              sys.executable,"-B","-c",SCRIPT,d,ns,str(port)]
        worker=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,cwd=Path(__file__).resolve().parent)
        http.app=worker
        try:
            ready, _, _ = select.select([worker.stdout], [], [], 3)
            if not ready:
                raise TimeoutError("isolation evidence unavailable")
            isolation=json.loads(worker.stdout.readline())
            for route in ("/","/config"):
                th=Thread(target=http.handle_request,daemon=True)
                th.start()
                cmd=["curl","-q","--noproxy","*","--proto","=http","--max-time","2","--silent","--show-error","--fail",
                     "--write-out","\n%{http_code}","http://127.0.0.1:"+str(port)+route]
                payload, code=subprocess.check_output(cmd,text=True).rsplit("\n",1)
                th.join(3)
                assert not th.is_alive() and code=="200"
                if route=="/":
                    assert payload.startswith("<!doctype html><title>Fictional inventory")
                else:
                    assert json.loads(payload)=={"transport":"pipe","debug":False,"data":"synthetic-only"}
            assert len(http.served)==2
            served=http.served
            audit=[json.loads(x) for x in (Path(d)/"audit.jsonl").read_text().splitlines()]
            assert audit==[{"method":"GET",**x} for x in served]
        finally:
            worker.stdin.close()
            worker.stdout.close()
            try:
                assert worker.wait(timeout=3)==0
            except subprocess.TimeoutExpired:
                worker.kill()
                worker.wait()
                raise
    with closing(socket.socket()) as after:
        after.settimeout(1)
        assert after.connect_ex(("127.0.0.1",port))==errno.ECONNREFUSED
    assert not Path(d).exists()
    print(json.dumps({"transport":"curl HTTP to parent-owned loopback adapter to isolated socketless app",
                      "curl":subprocess.check_output(["curl","--version"],text=True).splitlines()[0].split()[1],
                      "isolated_child":isolation,"served":served,"audit_matches":True,"teardown_refused":True,
                      "private_directory_removed":True,"wall_seconds":round(time.monotonic()-start,6)},indent=2,sort_keys=True))

if __name__=="__main__":
    main()

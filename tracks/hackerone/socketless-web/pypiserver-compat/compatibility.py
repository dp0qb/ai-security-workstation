"""Run an official package index WSGI app locally without a network listener."""
import hashlib
import importlib.metadata as metadata
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import tomllib

BASE=Path(__file__).resolve().parent
MANIFEST="c86040c21d5698df438c9bfeb192a54b6ae082b2e3dfe2c6ec67b8b13295d35f"
APP_COMMIT="14d1e994dc4160ffb1cd36191a72dc5005cb9aef"
DEP_COMMIT="ebff1b493751e2f0775314bdd4188d64f07ea184"
EXPECTED={"/":200,"/health":200,"/simple/":200,"/packages/":200,"/simple/fixture-absent/":404}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def json_text(doc):
    return json.dumps(doc,indent=2,sort_keys=True,ensure_ascii=False)


def verify(root):
    check=(BASE/"UPSTREAM-SHA256SUMS").read_bytes()
    assert sha(check)==MANIFEST
    out={}
    for line in check.decode().splitlines():
        checksum,base=line.split("  ",1)
        path=root/base
        assert not path.is_symlink() and path.resolve().is_relative_to(root)
        assert sha(path.read_bytes())==checksum
        out[base]=checksum
    actual={"./"+str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}
    assert len(out)==25 and actual==set(out)
    return out


class NativeAudit(logging.Handler):
    """Accept only predefined synthetic GET paths and native status lines."""
    def __init__(self):
        super().__init__(logging.INFO)
        self.events=[]
        self.omitted=0

    def emit(self,record):
        msg=record.getMessage()
        parts=msg.split("|")
        if len(parts)==3 and parts[:2]==["REQ","GET"] and parts[2] in EXPECTED:
            self.events.append({"log":"request","method":"GET","path":parts[2]})
        elif len(parts)==2 and parts[0]=="RES" and parts[1].split(" ",1)[0] in ("200","404"):
            self.events.append({"log":"response","status":int(parts[1].split(" ",1)[0])})
        elif msg=="ERR":
            self.events.append({"log":"error_event"})
        else:
            self.omitted+=1


def run_app(root):
    import defusedxml
    from packaging.requirements import Requirement
    import pypiserver
    from pypiserver.bottle_wrapper import bottle
    from httpx import Client,WSGITransport

    versions={"pypiserver":pypiserver.__version__,"defusedxml":defusedxml.__version__,
              "pip":metadata.version("pip"),"packaging":metadata.version("packaging"),
              "httpx":metadata.version("httpx"),"bottle_vendored":bottle.__version__,
              "python":sys.version.split()[0],"jq":subprocess.check_output(["jq","--version"],text=True).strip()}
    assert Path(pypiserver.__file__).is_relative_to(root) and Path(defusedxml.__file__).is_relative_to(root)
    assert versions["pypiserver"]=="2.4.3" and versions["defusedxml"]=="0.7.1"
    declared=tomllib.loads((root/"pyproject.toml").read_text())["project"]["dependencies"]
    applicable={}
    for text in declared:
        req=Requirement(text)
        if req.marker is None or req.marker.evaluate():
            assert req.specifier.contains(versions[req.name])
            applicable[req.name]={"requirement":str(req.specifier),"actual":versions[req.name]}

    with TemporaryDirectory(prefix="h1catalog-") as d:
        catalog=Path(d)
        app=pypiserver.app(roots=[catalog],host="127.0.0.1",disable_fallback=True,overwrite=False,
                          authenticate=["update"],password_file=None,health_endpoint="/health",
                          log_req_frmt="REQ|%(REQUEST_METHOD)s|%(PATH_INFO)s",
                          log_res_frmt="RES|%(status)s",log_err_frmt="ERR")
        config=app._pypiserver_config
        assert config.disable_fallback is True and config.overwrite is False and config.roots==[catalog]
        assert config.host=="127.0.0.1"
        assert config.authenticate==["update"] and config.health_endpoint=="/health" and config.password_file is None
        logger=logging.getLogger("pypiserver._app")
        native=NativeAudit()
        logger.handlers=[native]
        logger.setLevel(logging.INFO)
        logger.propagate=False
        client=[]
        boundary=[]
        pairs=[]

        def wrapped(environ,response):
            method,path=environ["REQUEST_METHOD"],environ["PATH_INFO"]
            if method!="GET" or path not in EXPECTED or environ["QUERY_STRING"]:
                raise ValueError("outside the owned read-only fixture")
            def status_line(status,headers,exc_info=None):
                boundary.append({"method":"GET","path":path,"status":int(status.split(" ",1)[0])})
                return response(status,headers,exc_info)
            return app(environ,status_line)

        with Client(base_url="http://fixture.invalid",transport=WSGITransport(app=wrapped),
                    follow_redirects=False,trust_env=False,timeout=2) as http:
            for route,status in EXPECTED.items():
                previous=len(native.events)
                ans=http.get(route)
                assert len(ans.content)<20000 and ans.status_code==status and "location" not in ans.headers
                if route=="/health":
                    assert ans.text=="Ok"
                elif route=="/simple/":
                    assert "<title>Simple Index</title>" in ans.text and "<a href=" not in ans.text
                elif route=="/packages/":
                    assert "<title>Index of packages</title>" in ans.text and "<a href=" not in ans.text
                elif route=="/simple/fixture-absent/":
                    assert "fixture-absent" in ans.text
                else:
                    assert "pypiserver" in ans.text.lower()
                client.append({"method":"GET","path":route,"status":status})
                segment=native.events[previous:]
                requests=[x for x in segment if x["log"]=="request"]
                responses=[x for x in segment if x["log"]=="response"]
                request_match=requests==[{"log":"request","method":"GET","path":route}]
                response_match=responses==[{"log":"response","status":status}]
                pairs.append({"path":route,"request_match":request_match,"response_match":response_match,
                              "native_statuses":[e["status"] for e in responses],"wsgi_status":status,
                              "native_error_events":sum(e["log"]=="error_event" for e in segment)})
                assert request_match
        assert list(catalog.iterdir())==[] and client==boundary
        as_jq=json.loads(subprocess.check_output(["jq","-c","."],input=json_text(native.events).encode()))
        assert as_jq==native.events
    assert not Path(d).exists()
    return {
        "versions":versions,"applicable_required_versions":applicable,
        "configuration":{"fallback_disabled":True,"overwrite_disabled":True,"update_auth_configured":True,
                         "password_file_configured":False,"configured_host":"127.0.0.1","health_path":"/health","empty_package_catalog":True,
                         "write_or_upload_requests":0,"wrapper_has_exact_read_allowlist":True},
        "client":client,"boundary":boundary,"client_boundary_all_match":True,"native_log":as_jq,
        "native_vs_boundary":pairs,"native_discarded_nonallowlisted_lines":native.omitted,
        "native_requests_matching":sum(x["request_match"] for x in pairs),
        "native_responses_matching":sum(x["response_match"] for x in pairs),
        "private_catalog_removed":True}


def child(root,p_net,p_pid):
    assert os.getpid()==1 and os.readlink("/proc/self/ns/net")!=p_net and os.readlink("/proc/self/ns/pid")!=p_pid
    n=[l.split(":",1)[0].strip() for l in Path("/proc/net/dev").read_text().splitlines()[2:]]
    v4=Path("/proc/net/route").read_text().splitlines()[1:]
    v6=[l for l in Path("/proc/net/ipv6_route").read_text().splitlines() if l.split()[-1]!="lo"]
    assert n==["lo"] and not v4 and not v6
    assets=verify(root)
    sys.path.insert(0,str(root))
    result=run_app(root)
    assert verify(root)==assets
    return {**result,"pinned_sources":{"pypiserver":APP_COMMIT,"defusedxml":DEP_COMMIT,
                                      "manifest_sha256":MANIFEST,"verified_files":len(assets)},
            "isolation":{"pid_and_network_namespaces_distinct":True,"only_lo":True,"ipv4_routes":0,
                         "ipv6_non_loopback_routes":0,"no_listener":True,"transport":"HTTPX WSGI direct"}}


def main():
    if not __debug__:
        raise SystemExit("Assertions required")
    if len(sys.argv)==5 and sys.argv[1]=="_isolated":
        print(json_text(child(Path(sys.argv[2]).resolve(),sys.argv[3],sys.argv[4])))
        return
    if len(sys.argv)!=2:
        raise SystemExit("Provide only a local source scratch root")
    started=time.monotonic()
    root=Path(sys.argv[1]).resolve()
    verify(root)
    command=["unshare","--user","--map-root-user","--net","--pid","--fork","--kill-child",
             sys.executable,"-B",str(Path(__file__).resolve()),"_isolated",str(root),
             os.readlink("/proc/self/ns/net"),os.readlink("/proc/self/ns/pid")]
    with TemporaryDirectory(prefix="h1pypihome-") as home:
        env={"HOME":home,"PATH":os.environ["PATH"],"LC_ALL":"C.UTF-8"}
        p=subprocess.run(command,env=env,capture_output=True,timeout=15)
    if p.returncode:
        raise RuntimeError(p.stderr.decode(errors="replace"))
    assert not p.stderr
    proof={**json.loads(p.stdout),"subprocess_exit":p.returncode,"elapsed_s":round(time.monotonic()-started,6),
           "billing":"no new service or installation; exact usage unknown"}
    print(json_text(proof))


if __name__=="__main__":
    main()

"""Defensive verification of one owned HTML text rendering context."""
from contextlib import closing
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import select
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

import accept

KEY = "asvs-5.0.0-1.2.1-inventory-html-text"
LABEL = "R&D — 研發"
ROOT = Path(__file__).resolve().parent
EXPECTED = {"database_exact": True, "json_exact": True, "html_encoded_text": True,
            "html_decoded_text": True, "http_statuses": [200, 200], "stored_rows": 1}


class ListText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.active = False
        self.entries = []
        self.buffer = []

    def handle_starttag(self, tag, _attrs):
        if tag == "li":
            self.buffer = []
            self.active = True

    def handle_endtag(self, tag):
        if tag == "li" and self.active:
            self.entries.append("".join(self.buffer))
            self.active = False

    def handle_data(self, data):
        if self.active:
            self.buffer.append(data)


def child(parent_net, parent_pid):
    assert os.getpid() == 1
    assert os.readlink("/proc/self/ns/net") != parent_net
    assert os.readlink("/proc/self/ns/pid") != parent_pid
    assert [row.split(":", 1)[0].strip() for row in Path("/proc/net/dev").read_text().splitlines()[2:]] == ["lo"]
    assert not Path("/proc/net/route").read_text().splitlines()[1:]
    with TemporaryDirectory(prefix="h1text-") as d:
        dbpath = Path(d) / "inventory.db"
        with closing(sqlite3.connect(dbpath)) as db, db:
            db.execute("CREATE TABLE inventory(label TEXT PRIMARY KEY,count INTEGER NOT NULL)")
            db.execute("INSERT INTO inventory(label,count) VALUES (?,?)", (LABEL, 3))
            rows = db.execute("SELECT label,count FROM inventory").fetchall()
        worker = subprocess.Popen([sys.executable, "-B", str(ROOT / "accept.py"), "_serve", d],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        try:
            j_status,j_headers, j_text = bounded_response(worker, "/inventory")
            h_status,h_headers, h_text = bounded_response(worker, "/")
            assert j_headers["content-type"] == "application/json"
            assert h_headers["content-type"] == "text/html; charset=utf-8"
            assert all(j_headers[k.lower()] == v and h_headers[k.lower()] == v for k,v in accept.HEADERS.items())
        finally:
            worker.stdin.close()
            worker.stdout.close()
            try:
                assert worker.wait(timeout=3) == 0
            except subprocess.TimeoutExpired:
                worker.kill()
                worker.wait()
                raise
        parser = ListText()
        parser.feed(h_text.decode("utf-8"))
        parser.close()
        encoded = "<li>R&amp;D — 研發: 3</li>"
        checks = {"database_exact": rows == [(LABEL,3)], "json_exact": json.loads(j_text) == [[LABEL,3]],
                  "html_encoded_text": encoded.encode("utf-8") in h_text and LABEL.encode("utf-8") not in h_text,
                  "html_decoded_text": parser.entries == [LABEL + ": 3"],
                  "http_statuses": [j_status,h_status], "stored_rows": len(rows)}
        assert checks == EXPECTED
        data = {"kind":"runtime_observation","key":KEY,"checks":checks,
                "sanitized_evidence":{"sqlite_row":[LABEL,3],"json_row":json.loads(j_text)[0],
                                      "html_utf8_hex":encoded.encode("utf-8").hex(),"html_decoded_list":parser.entries},
                "environment":{"distinct_network_namespace":True,"distinct_pid_namespace":True,"only_lo":True,
                               "ipv4_routes":0,"transport":"stdio_http_no_listener"},
                "tools":{"python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version,"http":"stdlib"},
                "app_source_sha256":hashlib.sha256((ROOT / "accept.py").read_bytes()).hexdigest()}
    assert not Path(d).exists()
    data["environment"]["scratch_removed"] = True
    return data


def bounded_response(worker, route):
    # Same fixed HTTP framing used by the application, with a capped readiness wait.
    import base64
    from http.client import HTTPResponse
    raw = f"GET {route} HTTP/1.0\r\nHost: fixture.invalid\r\n\r\n".encode()
    worker.stdin.write(base64.b64encode(raw) + b"\n")
    worker.stdin.flush()
    ready,_,_ = select.select([worker.stdout],[],[],2)
    if not ready:
        raise TimeoutError("app response missing")
    response = HTTPResponse(accept.PipeHTTP(base64.b64decode(worker.stdout.readline(4096).rstrip(b"\n"),validate=True)))
    response.begin()
    headers = {k.lower():v for k,v in response.getheaders()}
    return response.status,headers,response.read()


def gate(claim, artifact):
    """Require a typed, keyed runtime artifact with exact bytes before saying measured."""
    category = claim.get("kind")
    if category != "runtime_observation":
        return "withheld:" + (category if category in ("ast","config","simulated") else "unrecognized-kind")
    if artifact is None:
        return "withheld:missing-artifact"
    if hashlib.sha256(artifact).hexdigest() != claim.get("sha256"):
        return "withheld:hash-mismatch"
    try:
        data = json.loads(artifact)
    except (UnicodeDecodeError, ValueError):
        return "withheld:invalid-artifact"
    if not isinstance(data,dict) or data.get("kind") != "runtime_observation":
        return "withheld:wrong-artifact-kind"
    if claim.get("key") != KEY or data.get("key") != KEY:
        return "withheld:key-mismatch"
    env = data.get("environment")
    evidence = data.get("sanitized_evidence")
    expected_evidence = {"sqlite_row":[LABEL,3],"json_row":[LABEL,3],
                         "html_utf8_hex":"<li>R&amp;D — 研發: 3</li>".encode().hex(),
                         "html_decoded_list":[LABEL+": 3"]}
    if (data.get("checks") != EXPECTED or not isinstance(env,dict)
        or not all(env.get(k) is True for k in ("distinct_network_namespace", "distinct_pid_namespace", "only_lo", "scratch_removed"))
        or env.get("transport") != "stdio_http_no_listener" or env.get("ipv4_routes") != 0
        or evidence != expected_evidence):
        return "withheld:incomplete-checks"
    return "measured:owned-html-text-only"


def main():
    if not __debug__:
        raise SystemExit("Acceptance requires enabled assertions")
    if len(sys.argv)==4 and sys.argv[1]=="_child":
        print(json.dumps(child(sys.argv[2],sys.argv[3]),sort_keys=True,ensure_ascii=False))
        return
    if len(sys.argv)!=1:
        raise SystemExit("No target accepted")
    started=time.monotonic()
    result=subprocess.run(["unshare","--user","--map-root-user","--net","--pid","--fork","--kill-child",
                           sys.executable,"-B",str(Path(__file__).resolve()),"_child",os.readlink("/proc/self/ns/net"),
                           os.readlink("/proc/self/ns/pid")],check=True,capture_output=True,timeout=12)
    artifact=result.stdout
    claim={"kind":"runtime_observation","key":KEY,"sha256":hashlib.sha256(artifact).hexdigest()}
    # Mutations apply only to the report evidence, never to the application/source.
    incomplete=json.loads(artifact)
    incomplete["checks"]["html_encoded_text"]=False
    altered=json.dumps(incomplete).encode()
    wrong_env=json.loads(artifact)
    wrong_env["environment"]=[]
    malformed=json.dumps(wrong_env).encode()
    cases={"correct":gate(claim,artifact),"missing":gate(claim,None),"wrong_sha":gate(claim,artifact+b" "),
           "wrong_key":gate(dict(claim,key="another-observation"),artifact),
           "incomplete_checks":gate(dict(claim,sha256=hashlib.sha256(altered).hexdigest()),altered),
           "malformed_environment":gate(dict(claim,sha256=hashlib.sha256(malformed).hexdigest()),malformed),
           "ast_only":gate(dict(claim,kind="ast"),artifact),"config_only":gate(dict(claim,kind="config"),artifact),
           "simulation":gate(dict(claim,kind="simulated"),artifact)}
    assert cases=={"correct":"measured:owned-html-text-only","missing":"withheld:missing-artifact",
                   "wrong_sha":"withheld:hash-mismatch","wrong_key":"withheld:key-mismatch",
                   "incomplete_checks":"withheld:incomplete-checks","malformed_environment":"withheld:incomplete-checks","ast_only":"withheld:ast",
                   "config_only":"withheld:config","simulation":"withheld:simulated"}
    Path("encoding-observed.json").write_bytes(artifact)
    print(json.dumps({"runtime_exit":result.returncode,"evidence_claim":claim,"gate_cases":cases,
                      "gate_assertions_passed":len(cases),"elapsed_s":round(time.monotonic()-started,6)},indent=2,sort_keys=True))


if __name__=="__main__":
    main()

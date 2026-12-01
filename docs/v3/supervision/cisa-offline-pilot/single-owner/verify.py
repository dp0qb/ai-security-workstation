"""Exercise the caller as __main__, using shared in-memory SQLite and fake I/O."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import runpy
import sqlite3
import ssl
import sys
import time
import urllib.request
from unittest.mock import patch
from urllib.error import HTTPError, URLError

HERE = Path(__file__).resolve().parent
FIXED = HERE.parent / "fixed-input"
sys.path[:0] = [str(FIXED), str(FIXED / "tests")]
import kev_digest as kev
from test_proxy_connect_retry import connect_timeout, response


def deny_network(event, args):
    if event.startswith("socket."):
        raise AssertionError(event)


def invoke(script, *args):
    output, diagnostics = io.StringIO(), io.StringIO()
    with patch.object(sys, "argv", [str(script), *args]), contextlib.redirect_stdout(output), contextlib.redirect_stderr(diagnostics):
        try:
            runpy.run_path(str(script), run_name="__main__")
        except SystemExit as stop:
            return stop.code, json.loads(output.getvalue()), [json.loads(line) for line in diagnostics.getvalue().splitlines()]
    raise AssertionError("CLI did not return an exit status")


def good_state(db):
    return tuple(db.execute("SELECT * FROM " + table + " ORDER BY 1").fetchall()
                 for table in ("current", "snapshots", "live_release"))


def check(case, expected_opens, expected_error):
    uri = "file:policy-" + case + "?mode=memory&cache=shared"
    original = sqlite3.connect
    def memory_connect(path, **kwargs):
        assert path == uri
        return original(path, uri=True, **kwargs)

    row = dict.fromkeys(kev.FIELDS, "fixture")
    row.update(cveID="CVE-2000-0001", knownRansomwareCampaignUse="Unknown",
               dateAdded="2000-01-01", dueDate="2000-01-02")
    raw = json.dumps(dict(count=1, vulnerabilities=[row], catalogVersion="2000.01.01",
                          dateReleased="2000-01-01T00:00:00Z")).encode()
    def enqueue():
        rc, job, _ = invoke(FIXED / "kev_digest.py", "--db", uri, "enqueue", "--public", "current")
        assert rc == 0
        return job["queue_id"]

    def run():
        return invoke(HERE / "run_one.py", "--db", uri)

    with patch.object(sqlite3, "connect", side_effect=memory_connect), contextlib.closing(kev.connect(uri)) as db, patch.object(urllib.request, "build_opener") as factory:
        opener = factory.return_value.open
        opener.return_value = response([raw, b""], length=len(raw))
        assert enqueue() == 1
        rc, result, _ = run()
        assert rc == 0 and result["outcome"] == "imported"
        before = good_state(db)
        assert all(before)
        job = enqueue()
        opener.reset_mock()
        clock = [0.0]
        def attempt(*args, **kwargs):
            assert kwargs["timeout"] == 5
            if case == "tls":
                raise URLError(ssl.SSLCertVerificationError(1, "fixture"))
            if case == "http503":
                raise HTTPError(kev.CURRENT, 503, "fixture", {}, None)
            if case == "redirect":
                return factory.call_args.args[0].redirect_request(None, None, 302, "", {}, "")
            if case == "late" and opener.call_count == 2:
                clock[0] = 30.1
                return response([raw, b""], length=len(raw))
            clock[0] = 25.0 if case == "short_budget" else 5.0
            connect_timeout()

        opener.side_effect = attempt
        with patch.object(time, "monotonic", side_effect=lambda: clock[0]), patch.object(time, "sleep", side_effect=lambda seconds: clock.__setitem__(0, clock[0]+seconds)):
            rc, result, diagnostics = run()
        assert rc == 1 and result["error"] == expected_error and result["attempt"] == 1
        assert opener.call_count == expected_opens and good_state(db) == before
        assert db.execute("SELECT status, attempts FROM queue WHERE id=?", (job,)).fetchone() == ("failed", 1)
        assert db.execute("SELECT count(*) FROM runs WHERE queue_id=?", (job,)).fetchone() == (1,)
        print(case, "opens="+str(opener.call_count), "exit="+str(rc), "attempt=1", "error="+result["error"], "stage="+diagnostics[-1]["stage"], "last_good_equal=true")


if __name__ == "__main__":
    assert sys.flags.optimize == 0
    sys.addaudithook(deny_network)
    assert hashlib.sha256((FIXED / "kev_digest.py").read_bytes()).hexdigest() == "ed5d465164f6ae1591947644572a2191c5c741d5cedcb6a8880e89c13e3b2066"
    for case, count, error in [
        ("double_connect", 2, "download_failed"), ("tls", 1, "download_failed"),
        ("http503", 1, "http_503"), ("redirect", 1, "redirect_denied"),
        ("short_budget", 1, "download_failed"), ("late", 2, "download_timeout"),
    ]:
        check(case, count, error)

"""Offline demonstration, never connected to official state or network."""
import contextlib, hashlib, io, json, pathlib, sqlite3, subprocess, sys, tempfile
from unittest.mock import patch
import kev_digest as k
import test_proxy_connect_retry as fixtures
P=pathlib.Path
source=P("last-good.json").resolve()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def guard(event,args):
    if event.startswith("socket."):raise AssertionError("network attempted")
sys.addaudithook(guard)
def cli(db,argv,code):
    out=io.StringIO()
    with patch.object(sys,"argv",["kev_digest.py","--db",str(db),*argv]),contextlib.redirect_stdout(out):
        assert k.main()==code
    return json.loads(out.getvalue())
def state(db):
    with contextlib.closing(sqlite3.connect(db)) as c:
        return [c.execute("SELECT * FROM "+t+" ORDER BY 1").fetchall() for t in ("current","snapshots","live_release")]
def worker(folder,ledger,date,interrupt):
    db=P(folder)/"private.sqlite"
    cli(db,["restore",str(source)],0); before=state(db)
    job=cli(db,["enqueue","--public","current"],0)["queue_id"]
    with contextlib.closing(sqlite3.connect(ledger)) as c:
        receipt=c.execute("INSERT OR IGNORE INTO admissions VALUES(?, 'reserved')",(date,)).rowcount
        c.commit()
    result={"date":date,"job":job,"admitted":bool(receipt),"opens":0,"last_good_equal":before==state(db)}
    if receipt:
        with patch.object(k,"build_opener") as make,patch.object(k.time,"sleep"),patch.object(k.time,"monotonic",return_value=0):
            op=make.return_value.open;op.side_effect=lambda *a,**kw:fixtures.connect_timeout()
            result["failed"]=cli(db,["run","--proxy-connect-retry"],1)["error"]
            result["opens"]=op.call_count
        result["last_good_equal"]=before==state(db)
    print(json.dumps(result,sort_keys=True),flush=True)
    if interrupt:sys.exit(17)
    if receipt:
        with contextlib.closing(sqlite3.connect(ledger)) as c:
            c.execute("UPDATE admissions SET phase='terminal' WHERE date=?",(date,));c.commit()
if len(sys.argv)>1:
    worker(*sys.argv[1:4],sys.argv[4]=="interrupt");sys.exit(0)
with tempfile.TemporaryDirectory() as d:
    root=P(d);ledger=root/"admission.sqlite"
    with contextlib.closing(sqlite3.connect(ledger)) as c:
        c.execute("CREATE TABLE admissions(date TEXT PRIMARY KEY, phase TEXT NOT NULL)");c.commit()
    digest=h(source);cases=[]
    for i,date,arg in ((1,"2026-12-01","interrupt"),(2,"2026-12-01","normal"),(3,"2026-12-02","normal")):
        w=root/str(i);w.mkdir()
        r=subprocess.run([sys.executable,__file__,str(w),str(ledger),date,arg],capture_output=True,timeout=10)
        got=json.loads(r.stdout)
        assert not r.stderr
        cases.append(got|{"process_exit":r.returncode})
    assert [a["job"] for a in cases]==[8,8,8]
    assert [a["opens"] for a in cases]==[2,0,2]
    assert [a["process_exit"] for a in cases]==[17,0,0]
    assert all(a["last_good_equal"] for a in cases) and h(source)==digest
    with contextlib.closing(sqlite3.connect(ledger)) as c:
        final=c.execute("SELECT * FROM admissions ORDER BY date").fetchall()
    assert final==[("2026-12-01","reserved"),("2026-12-02","terminal")]
    print(json.dumps({"cases":cases,"admissions":final,"last_good_source_sha256":digest,"real_network_calls":0,"mode":"offline local boundary control, not production two-worker evidence"},indent=2))

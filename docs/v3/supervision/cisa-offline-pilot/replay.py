import sys,unittest,io,json,contextlib
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
sys.path.insert(0,str(Path.cwd()/'tests'))
def guard(event,args):
 if event.startswith('socket.'): raise AssertionError(event)
sys.addaudithook(guard)
import kev_digest as k,test_proxy_connect_retry as t
suite=unittest.defaultTestLoader.loadTestsFromModule(t)
res=unittest.TestResult();suite.run(res)
assert res.wasSuccessful(),(res.errors,res.failures)
print("candidate_tests",res.testsRun,"passed")
def cli(args,rc):
 out=io.StringIO()
 with patch.object(sys,"argv",["kev_digest.py","--db",uri]+args.split()),contextlib.redirect_stdout(out):
  assert k.main()==rc,(args,out.getvalue())
 return json.loads(out.getvalue())
def state():
 return [anchor.execute("SELECT * FROM "+table+" ORDER BY 1").fetchall() for table in ("current","snapshots","live_release")]
for enabled in (False,True):
 uri="file:pilot"+str(int(enabled))+"?mode=memory&cache=shared"
 original_connect=k.sqlite3.connect
 uri_cap=patch.object(k.sqlite3,"connect",side_effect=lambda path,**kw:original_connect(path,uri=True,**kw));uri_cap.start()
 anchor=k.connect(uri)
 with patch.object(k,"build_opener") as make,patch.object(k.time,"sleep"),patch.object(k.time,"monotonic",return_value=0):
  row=dict.fromkeys(k.FIELDS,"fixture");row.update(cveID="CVE-2000-0001",knownRansomwareCampaignUse="Unknown",dateAdded="2000-01-01",dueDate="2000-01-02")
  raw=json.dumps(dict(count=1,vulnerabilities=[row],catalogVersion="2000.01.01",dateReleased="2000-01-01T00:00:00Z")).encode()
  op=make.return_value.open
  op.return_value=t.response([raw,b""],length=len(raw))
  cli("enqueue --public current",0);assert cli("run",0)["outcome"]=="imported"
  before=state();assert all(before)
  op.reset_mock();op.side_effect=lambda *a,**kw:t.connect_timeout()
  assert cli("enqueue --public current",0)["queue_id"]==2
  cmd="run"+(" --proxy-connect-retry" if enabled else "")
  counts=[]
  for attempt in (1,2):
   if attempt==2: cli("retry 2",0)
   prev=op.call_count
   item=cli(cmd,1);assert item["attempt"]==attempt and item["error"]=="download_failed"
   counts.append(op.call_count-prev);assert before==state()
  status=cli("status",0);assert status["queue"][-1]==[2,"failed",2]
  assert counts==([2,1] if enabled else [1,1])
  print("opt_in",int(enabled),"opens",*counts,"total",sum(counts),"run_exits 1 1","last_good_equal true")
 anchor.close();uri_cap.stop()

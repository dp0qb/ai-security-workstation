"""Run and adjudicate the fixed business cases without a real HTTP listener."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import os
import subprocess
import sys
import time

home=Path(__file__).resolve().parent
vendor=Path(sys.argv[1]).resolve()
events={}
t0=time.monotonic()
trace=[]
with TemporaryDirectory(prefix="django-retire-run.",dir="/tmp") as d:
    def step(key,mode,rc=0):
        start=time.monotonic()
        p=subprocess.run([sys.executable,"-B","-s",str(home/"check.py"),d,mode],
            env={"PATH":os.defpath,"LC_ALL":"C.UTF-8","PYTHONPATH":str(vendor)},
            capture_output=True,timeout=15)
        assert p.returncode==rc and not p.stderr,(key,p.returncode,p.stderr.decode())
        data=json.loads(p.stdout)
        assert not Path(f"/proc/{data['pid']}").exists(), key
        e={"case":key,"exit":p.returncode,"seconds":round(time.monotonic()-start,6),"stderr_bytes":len(p.stderr),"result":data}
        trace.append(e)
        events[key]=data
    step("seed","seed")
    step("initial","observe")
    step("rollback_request","request_abort")
    step("after_rollback","observe")
    step("normal_request","request_done")
    step("duplicate_request","request_done")
    step("after_commit","observe")
    step("unexpected_worker_exit","worker_interrupt",72)
    step("after_exit","observe")
    step("retry","worker_done")
    step("duplicate_worker_delivery","worker_done")
    step("final","observe")
sha=lambda b:hashlib.sha256(b).hexdigest()
subject="retire-me.txt"; neighbor="neighbor.txt"
subject_sha=sha(b"synthetic record for ordinary retirement\n")
neighbor_sha=sha(b"independent synthetic control record\n")
def witness(name,retired,intents,file_hash):
    v=events[name]
    assert v["independent_read_only"] and v["docs"]=={subject:retired,neighbor:False}
    assert v["intents"]==intents and v["files"]=={subject:file_hash,neighbor:neighbor_sha}
witness("initial",False,[],subject_sha)
witness("after_rollback",False,[],subject_sha)
witness("after_commit",True,[[subject,False]],subject_sha)
witness("after_exit",True,[[subject,False]],None)
witness("final",True,[[subject,True]],None)
assert (events["rollback_request"]["status"],events["normal_request"]["status"])==(409,202)
assert events["normal_request"]["response"]["new_intent"] and not events["duplicate_request"]["response"]["new_intent"]
assert events["unexpected_worker_exit"]["file_existed_before"] and not events["unexpected_worker_exit"]["file_exists_after"]
assert not events["retry"]["file_existed_before"] and events["retry"]["handled"]=="receipt_committed"
assert events["duplicate_worker_delivery"]["handled"]=="skip_completed"
assert not Path(d).exists()
print(json.dumps({"actual_program_seconds":round(time.monotonic()-t0,6),"python":sys.version.split()[0],
 "processes":len(trace),"five_independent_observations":True,"temporary_root_removed":True,"results":trace},ensure_ascii=False,indent=2))

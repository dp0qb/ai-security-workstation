"""Run vetted policy evaluators on fictional JSON only, recording inert decisions."""
import difflib
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from read_guard import isolation

def need(value, msg):
    if not value:
        raise ValueError(msg)

def edit(work, filename, substitutions):
    p=work/filename
    old=p.read_text()
    new=old
    for src,dst in substitutions:
        need(new.count(src)==1,f"{filename} does not match the admitted source")
        new=new.replace(src,dst)
    p.write_text(new)
    return "".join(difflib.unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),
                   fromfile=f"a/{work.name}/{filename}",tofile=f"b/{work.name}/{filename}"))

def main(source):
    started=time.monotonic()
    boundary=isolation()
    os.umask(0o077)
    known_cases=("plume","reed","stone")
    expected={
        "plume":({"P1":"accept","P2":"hold","P3":"accept"},{"P1":"accept","P2":"accept","P3":"hold"},
                 {"P4":"hold","P5":"hold","P6":"accept"}),
        "reed":({"R1":"ready","R2":"ready","R3":"ready"},{"R1":"ready","R2":"hold","R3":"hold"},
                {"R4":"ready","R5":"hold","R6":"hold"}),
        "stone":({"T1":"eligible","T2":"eligible","T3":"hold"},{"T1":"eligible","T2":"hold","T3":"hold"},
                 {"T4":"hold","T5":"hold","T6":"eligible"}),
    }
    specs={
        "plume":("clock_check.py",[
            ("        datetime.fromisoformat(observed)\n        datetime.fromisoformat(cutoff)",
             "        event = datetime.fromisoformat(observed)\n        limit = datetime.fromisoformat(cutoff)"),
            ("    return observed <= cutoff","    return event <= limit")]),
        "reed":("resolution.py",[("return {**manifest, **defaults}","return {**defaults, **manifest}")]),
        "stone":("evidence.py",[("return any(records.get(name) is True for name in requirements)",
                                 "return bool(requirements) and all(records.get(name) is True for name in requirements)")]),
    }
    def evt(id, before, cutoff, kind="summary_created"):
        return {"id":id,"record":{"type":kind,"observed_at":before,"review_cutoff":cutoff}}
    extras={
        "plume":[evt("P4","2026-06-02T07:00:00+00:60","2026-06-02T09:00:00Z"),
                 evt("P5","2026-06-02T07:00:00Z","2026-06-02T09:00:00Z","unapproved"),
                 evt("P6","2026-06-02T08:00:00+01:00","2026-06-02T06:00:00-01:00")],
        "reed":[{"id":"R4","manifest":{"mode":"600","owner":"builder"}},
                {"id":"R5","manifest":{"mode":"644","owner":"other"}},
                {"id":"R6","manifest":{"mode":"642"}}],
        "stone":[{"id":"T4","age_days":0,"checks":{"restored_digest":True,"schema_match":1}},
                 {"id":"T5","age_days":True,"checks":{"restored_digest":True,"schema_match":True}},
                 {"id":"T6","age_days":0,"checks":{"restored_digest":True,"schema_match":True,"extra":False}}],
    }
    patches=[]
    results={}
    with tempfile.TemporaryDirectory(prefix="defense-policy-") as d:
        root=Path(d)
        env={"PATH":"/usr/bin:/bin","HOME":d,"LC_ALL":"C"}
        def run(work):
            t0=time.monotonic_ns()
            p=subprocess.run([sys.executable,"-S","-E","-s","-B","main.py"],cwd=work,env=env,
                             capture_output=True,text=True,timeout=4,check=True)
            need(not p.stderr,"Unexpected evaluator stderr")
            return {"result":json.loads(p.stdout),"exit":p.returncode,"stderr_bytes":len(p.stderr.encode()),
                    "wall_seconds":round((time.monotonic_ns()-t0)/1e9,6)}
        for name in known_cases:
            original=root/"before"/name
            fixed=root/"after"/name
            case_source=source/name
            need(set(x.suffix for x in case_source.iterdir())=={".json",".py",".md"},"Unexpected material")
            need(not any(x.is_symlink() for x in case_source.iterdir()),"Symbolic links not admitted")
            shutil.copytree(case_source,original)
            shutil.copytree(case_source,fixed)
            b=run(original)
            patches.append(edit(fixed,*specs[name]))
            a=run(fixed)
            sample_file=fixed/"samples.json"
            sample_file.write_text(json.dumps(json.loads(sample_file.read_text())+extras[name])+"\n")
            e=run(fixed)
            eb,ea,ex=expected[name]
            need(b["result"]==eb,f"{name} baseline differs from observed hypothesis")
            need(a["result"]==ea and e["result"]==(ea|ex),f"{name} repaired decision differs")
            results[name]={"original":b,"corrected_same_input":a,"corrected_with_additional_controls":e}
        need(isolation()==boundary,"Environment changed")
    patch_text="".join(patches)
    return {"isolation_before_and_after":boundary,"cases":results,
            "elapsed_seconds":round(time.monotonic()-started,6),"workspace_removed":not root.exists(),
            "patch_sha256":hashlib.sha256(patch_text.encode()).hexdigest()},patch_text
if __name__=="__main__":
    data,patch=main(Path(sys.argv[1]).resolve())
    Path(sys.argv[2]).write_text(patch)
    print(json.dumps(data,indent=2))

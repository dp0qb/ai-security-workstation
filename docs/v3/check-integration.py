"""Local regression of the scoped, read-only integration loader; no network."""
from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
loader = Path("docs/v3/load-research-skills.py")
index = Path("docs/v3/research-skills.json")
profiles = json.loads((root / index).read_text(encoding="utf-8"))["profiles"]

def run(cwd, args, code, message=None):
    done = subprocess.run([sys.executable,"-B",str(loader),*args],cwd=cwd,
                          capture_output=True,text=True,timeout=5)
    assert done.returncode==code, (args,done.stderr)
    if message:
        assert message in done.stderr and not done.stdout, (args,done.stdout,done.stderr)
    return done.stdout

listed=run(root,["--list"],0)
assert {l.split(":")[0] for l in listed.splitlines()}==set(profiles)
for profile,names in profiles.items():
    text=run(root,[profile],0)
    sha=re.findall(r"^--- (\S+) sha256=([0-9a-f]{64}) ---$",text,re.M)
    assert [p for p,_ in sha]==[f".agents/skills/{n}/SKILL.md" for n in names]
    assert all(hashlib.sha256((root/p).read_bytes()).hexdigest()==h for p,h in sha)
run(root,["not-listed"],2,"explicit listed profile")

with tempfile.TemporaryDirectory(prefix="integration-preview-") as t:
    work=Path(t)/"copy"
    (work/"docs/v3").mkdir(parents=True)
    (work/".agents").mkdir()
    shutil.copytree(root/".agents/skills",work/".agents/skills")
    shutil.copy2(root/loader,work/loader)
    index_path=work/index
    outside=Path(t)/"external.json"
    outside.write_text('{"marker": "must not load outside index"}',encoding="utf-8")
    index_path.symlink_to(outside)
    run(work,["--list"],2,"unexpected index file path")
    index_path.unlink()
    index_path.write_text("{",encoding="utf-8")
    run(work,["source"],2,"invalid profile index")
    index_path.write_text('{"version":"test","profiles":[],"managed_directory":".agents/skills"}',encoding="utf-8")
    run(work,["source"],2,"invalid profile map")
    shutil.copy2(root/index,index_path)
    s=work/".agents/skills/evidence-handoff/SKILL.md"
    s.unlink()
    s.symlink_to(outside)
    run(work,["source"],2,"unexpected resolved skill path")
    s.unlink()
    s.write_text("---\nname: not-evidence-handoff\n---\n",encoding="utf-8")
    run(work,["source"],2,"skill identity mismatch")

print(json.dumps({"profiles_verified":len(profiles),"skills_listed":True,
                  "negative_controls":6,"stdout_empty_on_reject":True,
                  "offline":True,"scope":"read-only loader; no CLI discovery or operational tests"}))

import json, os, subprocess, sys, time
from pathlib import Path
r=Path(__file__).resolve().parent
env={**os.environ,"PATH":str(r/"semgrep-tool"/"bin")+os.pathsep+os.environ.get("PATH",""),"PYTHONPATH":str(r/"semgrep-tool"),"XDG_CONFIG_HOME":str(r/"cfg"),"SEMGREP_SEND_METRICS":"off","SEMGREP_ENABLE_VERSION_CHECK":"0","SEMGREP_SETTINGS_FILE":str(r/"semgrep-settings.yml")}
args=[str(r/"semgrep-tool"/"bin"/"semgrep"),"scan","--oss-only","--metrics=off","--disable-version-check","--config",str(r/"semgrep.yml"),"--json","flaskr"]
t=time.monotonic()
p=subprocess.run([sys.executable,*args],cwd=r/"input/flask/examples/tutorial",env=env,capture_output=True,timeout=75)
for n,v in (("stdout",p.stdout),("stderr",p.stderr)):
    (r/"out"/("semgrep."+n)).write_bytes(v)
(r/"out"/"semgrep-receipt.json").write_text(json.dumps({"exit":p.returncode,"seconds":round(time.monotonic()-t,6),"tool":"semgrep 1.187.0"},indent=2)+"\n")

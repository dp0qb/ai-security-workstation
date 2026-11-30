import json, os, subprocess, sys, time
from pathlib import Path
from importlib.metadata import distributions
root=Path(__file__).resolve().parent
src=root/"input/flask/examples/tutorial"
target=root/"tooling"
out=root/"out"
env={**os.environ,"PYTHONPATH":str(target),"PYTEST_DISABLE_PLUGIN_AUTOLOAD":"1","PYTHONDONTWRITEBYTECODE":"1"}
runs=[]
for name,args in [
 ("bandit",["bandit","-r","flaskr","-f","json"]),
 ("upstream-pytest",["pytest","-q","-rA","-p","no:cacheprovider","tests"]),
]:
 t=time.monotonic()
 x=subprocess.run([sys.executable,"-m",*args],cwd=src,env=env,capture_output=True,timeout=60)
 (out/(name+".stdout")).write_bytes(x.stdout)
 (out/(name+".stderr")).write_bytes(x.stderr)
 runs.append({"name":name,"args":args,"exit":x.returncode,"seconds":round(time.monotonic()-t,6),"stdout_bytes":len(x.stdout),"stderr_bytes":len(x.stderr)})
(out/"receipt.json").write_text(json.dumps({"python":sys.version.split()[0],"pypi_resolved":sorted({d.metadata["Name"]:d.version for d in distributions(path=[str(target)])}.items()),"runs":runs},indent=2)+"\n")

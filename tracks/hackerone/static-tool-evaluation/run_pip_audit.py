"""Compare two public pinned release identifiers; do not install the audited software."""
import json, pathlib, subprocess, sys, tempfile, time
target="CVE-2024-45231"
rows=[]
with tempfile.TemporaryDirectory(prefix="public-version-audit-") as d:
    for ver in ("5.1","5.1.1"):
        p=pathlib.Path(d)/"pinned.txt"
        p.write_text(f"Django=={ver}\n")
        t=time.monotonic()
        r=subprocess.run([sys.executable,"-m","pip_audit","--no-deps","--disable-pip","--progress-spinner","off",
                          "--timeout","8","--cache-dir",str(pathlib.Path(d)/"cache"),"-s","pypi","-f","json","-r",str(p)],capture_output=True,timeout=26,text=True)
        assert r.returncode in (0,1), r.stderr
        assert r.stdout, r.stderr
        v=json.loads(r.stdout); deps=v["dependencies"]
        assert len(deps)==1 and deps[0]["name"].lower()=="django" and "vulns" in deps[0]
        found=deps[0]["vulns"]
        ids=[x["id"] for x in found if target==x["id"] or target in x.get("aliases",[])]
        rows.append(dict(version=deps[0]["version"],seconds=round(time.monotonic()-t,6),exit_code=r.returncode,
                         total_advisories=len(found),target_matches=ids))
assert bool(rows[0]["target_matches"]) and not rows[1]["target_matches"]
print(json.dumps(dict(tool="pip-audit 2.10.1",source="PyPI advisory API",target=target,rows=rows),indent=2))

"""Run Bandit's built-in AST rules on an explicit blind source set; never execute samples."""
import hashlib, json, os, pathlib, subprocess, sys, time
root=pathlib.Path.cwd()
target=root/'blind'/'samples'
assert len(list(target.glob('BK_*.py')))==12
before=time.monotonic()
proc=subprocess.run([sys.executable,'-m','bandit','-q','-r','blind/samples','-f','json'],capture_output=True,text=True,
                    env={'PATH':'/usr/bin:/bin','HOME':str(root/'scan-home'),'LC_ALL':'C.UTF-8','PYTHONNOUSERSITE':'1'},
                    check=False,timeout=15)
t=round(time.monotonic()-before,6)
assert proc.returncode in (0,1), proc.stderr
raw=json.loads(proc.stdout)
assert raw['errors']==[]
per_file=sorted(x for x in raw['metrics'] if x!='_totals')
assert len(per_file)==12 and all((root/x).resolve().parent==target for x in per_file)
hits=[]
for r in raw['results']:
    hits.append({'id':pathlib.Path(r['filename']).stem,'rule':r['test_id'],'name':r['test_name'],
                 'cwe':r.get('issue_cwe',{}).get('id'),'line':r['line_number'],
                 'lines':r['line_range'],'severity':r['issue_severity'],'confidence':r['issue_confidence']})
data=dict(tool='Bandit 1.9.2',seconds=t,exit_code=proc.returncode,files=[pathlib.Path(x).stem for x in per_file],
          manifest_sha256=hashlib.sha256((root/'blind/manifest.json').read_bytes()).hexdigest(),
          parsed_source_lines=raw['metrics']['_totals']['loc'],parse_errors=0,hits=hits)
(root/'bandit-hits.json').write_text(json.dumps(data,indent=2)+'\n')
print(t,proc.returncode,len(per_file),len(hits),raw['metrics']['_totals']['loc'])

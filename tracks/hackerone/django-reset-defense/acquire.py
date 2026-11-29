"""Compile a wheel manifest from official metadata and verify each downloaded wheel."""
import hashlib,json,pathlib,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
versions={'Django':'5.2.8','asgiref':'3.10.0','sqlparse':'0.5.3'}
def grab(item):
 n,v=item
 with urllib.request.urlopen(f"https://pypi.org/pypi/{n}/{v}/json",timeout=16) as sp:
  data=json.load(sp)
 dest=next(x for x in data['urls'] if x['filename'].endswith("-none-any.whl"))
 url=dest['url']
 assert urllib.parse.urlsplit(url).scheme=='https' and urllib.parse.urlsplit(url).hostname=='files.pythonhosted.org'
 with urllib.request.urlopen(url,timeout=24) as f:
  b=f.read()
 h=hashlib.sha256(b).hexdigest()
 assert h==dest['digests']['sha256'] and len(b)==dest['size'] and not dest['yanked']
 pathlib.Path('wheels',dest['filename']).write_bytes(b)
 return {'n':n,'version':v,'filename':dest['filename'],'sha256':h,'size':len(b),'source':url}
pathlib.Path('wheels').mkdir(exist_ok=True)
with ThreadPoolExecutor(max_workers=3) as pool: out=list(pool.map(grab,versions.items()))
pathlib.Path('wheel-manifest.json').write_text(json.dumps(out,indent=2)+'\n')
pathlib.Path('requirements.txt').write_text(''.join(f"{x['n']}=={x['version']} --hash=sha256:{x['sha256']}\n" for x in out))

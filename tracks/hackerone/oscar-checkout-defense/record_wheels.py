"""Hash all wheels against the corresponding exact HTTPS PyPI release metadata."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys

def check(wheel):
    dist,version,*_=wheel.name.split('-')
    if not dist.replace('_','').isalnum() or not version.replace('.','').isalnum():
        raise ValueError(wheel.name)
    raw=subprocess.check_output(['curl','-q','-fsS','--proto','=https','--max-time','12','--max-filesize','600000',
                                 f'https://pypi.org/pypi/{dist}/{version}/json'],timeout=15)
    info=json.loads(raw)
    [asset]=[item for item in info['urls'] if item['filename']==wheel.name]
    digest=hashlib.sha256(wheel.read_bytes()).hexdigest()
    if digest!=asset['digests']['sha256'] or wheel.stat().st_size!=asset['size']:
        raise ValueError(f'bad wheel {wheel.name}')
    return {'name':wheel.name,'sha256':digest,'size':asset['size'],'url':asset['url']}

if __name__=='__main__':
    with ThreadPoolExecutor(8) as pool:
        out=list(pool.map(check,sorted(Path(sys.argv[1]).glob('*.whl'))))
    if not out:
        raise SystemExit('empty wheel directory')
    print(json.dumps(out,indent=2,sort_keys=True))

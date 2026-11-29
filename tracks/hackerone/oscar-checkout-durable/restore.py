"""Rehydrate checksum-pinned official wheels and upstream archive."""
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,subprocess,sys
from pathlib import Path
from urllib.parse import urlparse
root=Path(sys.argv[1])
data=Path(sys.argv[2])
meta=json.loads((data/'source-provenance.json').read_text())
assets=json.loads((data/'wheel-provenance.json').read_text())
if len(assets)!=41:
    raise SystemExit('unexpected wheel count')
assets.append(dict(name='upstream.tar.gz',url=meta['source_archive_url'],sha256=meta['source_archive_sha256'],size=None))
(root/'wheels').mkdir()
def fetch(a):
    host=urlparse(a['url'])
    if host.scheme!='https' or host.netloc not in ('files.pythonhosted.org','codeload.github.com') or Path(a['name']).name!=a['name']:
        raise RuntimeError('invalid asset metadata')
    out=(root if a['size'] is None else root/'wheels')/a['name']
    subprocess.run(['curl','-q','-fsS','--retry','1','--retry-delay','1','--proto','=https','--max-time','18',
          '--max-filesize',str(a['size'] or 80000000),'-o',str(out),a['url']],check=True,timeout=40)
    if hashlib.sha256(out.read_bytes()).hexdigest()!=a['sha256'] or (a['size'] is not None and out.stat().st_size!=a['size']):
        raise RuntimeError(a['name'])
with ThreadPoolExecutor(12) as pool:
    list(pool.map(fetch,assets))
print(f'{len(assets)} hashes verified')

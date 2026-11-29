import concurrent.futures, hashlib, json, pathlib, urllib.request
pins = dict(Django="5.2.8", asgiref="3.11.0", sqlparse="0.5.4", celery="5.6.2", kombu="5.6.2", amqp="5.3.1", vine="5.1.0", billiard="4.2.4", click="8.3.1", click_didyoumean="0.3.1", click_plugins="1.1.1.2", click_repl="0.3.0", prompt_toolkit="3.0.52", wcwidth="0.2.14", python_dateutil="2.9.0.post0", six="1.17.0", tzlocal="5.3.1", tzdata="2025.3", packaging="25.0")
out=pathlib.Path('wheels');out.mkdir(exist_ok=True)
def read(url):
    with urllib.request.urlopen(url, timeout=12) as r: return r.read()
def grab(item):
    name,version=item
    p=json.loads(read(f'https://pypi.org/pypi/{name}/{version}/json'))
    w=next(x for x in p['urls'] if x['filename'].endswith(('-none-any.whl',)))
    assert w['url'].startswith('https://files.pythonhosted.org/')
    raw=read(w['url'])
    sha=hashlib.sha256(raw).hexdigest()
    assert sha==w['digests']['sha256'] and len(raw)==w['size']
    (out/w['filename']).write_bytes(raw)
    return dict(name=name,version=version,wheel=w['filename'],bytes=len(raw),url=w['url'],sha256=sha)
with concurrent.futures.ThreadPoolExecutor(8) as p:
    rows=list(p.map(grab,pins.items()))
pathlib.Path('wheel-lock.json').write_text(json.dumps(rows,indent=2)+'\n')

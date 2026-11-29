"""Reverify official cached index signatures and acquire matching Debian Redis archives."""
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from hashlib import file_digest
import json
import lzma
from pathlib import Path
import re
import subprocess
import sys

KEY=Path('/usr/share/keyrings')
ARCHES={
'stable':('debian','trixie',('debian-archive-trixie-automatic.pgp','debian-archive-trixie-stable.pgp')),
'security':('debian-security','trixie-security',('debian-archive-trixie-security-automatic.pgp',))
}
INDEX='main/binary-amd64/Packages.xz'


def sha(p):
    with p.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()


def fields(text):
    return dict(l.split(': ',1) for l in text.splitlines() if ': ' in l and not l[0].isspace())


def main(cache,tmp):
    evidence={}
    packages=('redis-server','redis-tools','liblzf1')
    picks={name:[] for name in packages}
    assert tmp.stat().st_mode & 0o777 == 0o700
    now=datetime.now(timezone.utc)
    for label,(base,codename,keys) in ARCHES.items():
        signed=cache/(label+'.InRelease')
        plain=tmp/(label+'.Release')
        verify=subprocess.run(['sqv',*(v for k in keys for v in ('--keyring',str(KEY/k))),
                               '--output',str(plain),'--cleartext',str(signed)],check=True,capture_output=True,text=True)
        signers=[x for x in verify.stdout.splitlines() if re.fullmatch(r'[0-9A-F]{40}',x)]
        assert signers
        raw=plain.read_text()
        header=fields(raw)
        assert header['Origin']=='Debian' and header['Codename']==codename
        assert timedelta(0)<=now-parsedate_to_datetime(header['Date'])<=timedelta(days=60)
        assert 'Valid-Until' in header or label=='stable'
        if 'Valid-Until' in header:
            assert now<parsedate_to_datetime(header['Valid-Until'])
        section=raw.split('\nSHA256:\n',1)[1]
        m=re.search(r'(?m)^ ([0-9a-f]{64}) +(\d+) '+re.escape(INDEX)+r'$',section)
        index=cache/(label+'.Packages.xz')
        assert index.stat().st_size==int(m[2]) and sha(index)==m[1]
        with lzma.open(index,'rt') as fd:
            blocks=fd.read(100_000_000).split('\n\n')
        for name in packages:
            hit=[fields(b) for b in blocks if b.startswith('Package: '+name+'\n')]
            assert len(hit)<=1
            if hit:
                picks[name].append((base,hit[0]))
        evidence[label]={"release_sha256":sha(signed),"date":header['Date'],"valid_until":header.get('Valid-Until'),
                         "index_sha256":m[1],"index_bytes":int(m[2]),"signers":signers}
    receipt=[]
    for name,choice in picks.items():
        assert choice
        base,pkg=choice[0]
        for b,p in choice[1:]:
            if subprocess.run(['dpkg','--compare-versions',p['Version'],'gt',pkg['Version']]).returncode==0:
                base,pkg=b,p
        assert pkg['Architecture']=='amd64'
        f=pkg['Filename']
        assert re.fullmatch(r'(?:pool|updates/pool)/[A-Za-z0-9_./+~%-]+\.deb',f) and '..' not in f
        url='https://deb.debian.org/'+base+'/'+f
        out=tmp/(name+'.deb')
        subprocess.run(['curl','-q','--proto','=https','--fail','--silent','--show-error','--max-time','15',
                        '--max-filesize',pkg['Size'],'--output',str(out),url],check=True)
        assert int(pkg['Size'])==out.stat().st_size and pkg['SHA256']==sha(out)
        subprocess.run(['dpkg-deb','-x',str(out),str(tmp/'prefix')],check=True)
        receipt.append({'name':name,'version':pkg['Version'],'sha256':pkg['SHA256'],'url':url,
                        'bytes':int(pkg['Size'])})
    print(json.dumps({'authenticated_repositories':evidence,'packages':receipt,'system_install':False},indent=2,sort_keys=True))



if __name__=='__main__':
    if len(sys.argv)!=3 or not __debug__:
        raise SystemExit('two local directory arguments required')
    main(*map(Path,sys.argv[1:]))

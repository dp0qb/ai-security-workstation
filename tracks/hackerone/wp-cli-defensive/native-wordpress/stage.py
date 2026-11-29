#!/usr/bin/env python3
import hashlib,json,stat,subprocess,tarfile,zipfile
from pathlib import Path, PurePosixPath
EXPECTED={
 'wp-cli.phar':'ce34ddd838f7351d6759068d09793f26755463b4a4610a5a5c0a97b68220d85c',
 'wp.1':'9c2f9d93968d68ad2a8fa60eaf8f916f163740977be031b38d9ca6202e82b5be',
 'wp.2':'69b4633330b4a4bc7ac4de4981b43d3e60d9a3438a2d5246b8e3a0899000dc7c',
 'wordpress.tar.gz':'786bf2fc7b2dfa0e2cc5d7833b1e360bfec304d56bae841626b5bb9863e5ac8c',
 'sqlite.zip':'f6ce35e8419d0b9326221a907627d905e25c2a5ba2afc86492811f14c851efe0',
 'sqlite-checksums.json':'5ddeed9e1a874f0e23e328edac69b3ca0d53e8dda537749eb3db05bfce179ad8',
 'php8.4-common.deb':'63eddb32417e655e405b62fb5bc95dad5180814e2c7ece2e245d98a899652347',
 'php8.4-sqlite3.deb':'8b8ab11a81ff24f4aac41b6d369dbb604a30fabe17ab526b89bbde6de351c70c',
}
def sha(file,algorithm):
 with open(file,'rb') as f:return hashlib.file_digest(f,algorithm).hexdigest()
def need(x,msg):
 if not x: raise SystemExit(msg)
for p,h in EXPECTED.items(): need(sha(p,'sha256')==h,'sha256 mismatch: '+p)
need(sha('wordpress.tar.gz','sha1')=='c4a877ac1fe1c831d98516854ad17909388581b4','WordPress published sha1 mismatch')
v=subprocess.run(['sqv','--keyring','wp.2','--signature-file','wp.1','wp-cli.phar'],text=True,capture_output=True,check=True)
need(v.stdout.strip()=='63AF7AA15067C05616FDDD88A3A2E8F226F0BC06','unexpected signer')
print('wp_cli_signer='+v.stdout.strip())
site=Path('site-input'); site.mkdir(mode=0o700)
ext=Path('ext');ext.mkdir(mode=0o700)
for p in ('php8.4-common.deb','php8.4-sqlite3.deb'):
 subprocess.run(['dpkg-deb','-x',p,str(ext)],check=True)
with tarfile.open('wordpress.tar.gz') as t:
 members=t.getmembers()
 need(len(members)==4401 and all((z.isfile() or z.isdir()) and PurePosixPath(z.name).parts[:1]==('wordpress',) and '..' not in PurePosixPath(z.name).parts for z in members),'unexpected WordPress tar layout')
 t.extractall(site,filter='data')
 print('core_archive_regular_entries='+str(len(members)))
d=json.loads(Path('sqlite-checksums.json').read_bytes())
need(d['plugin']=='sqlite-database-integration' and d['version']=='3.1.3','wrong plugin identity')
with zipfile.ZipFile('sqlite.zip') as z:
 a={}
 for i in z.infolist():
  p=PurePosixPath(i.filename)
  need(p.parts[:1]==('sqlite-database-integration',) and '..' not in p.parts and not stat.S_ISLNK(i.external_attr>>16),'unexpected plugin file')
  if not i.is_dir():
   name=str(PurePosixPath(*p.parts[1:]))
   need(i.file_size<10**7 and name not in a,'duplicate or oversize plugin file')
   a[name]=hashlib.sha256(z.read(i)).hexdigest()
 need(a=={k:v['sha256'] for k,v in d['files'].items()},'plugin file manifest mismatch')
 z.extractall(site/'wordpress/wp-content/plugins')
 print('plugin_files_sha256='+str(len(a)))

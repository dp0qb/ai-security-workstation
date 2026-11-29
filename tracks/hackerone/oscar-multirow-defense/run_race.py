"""Run owned Oscar allocation, real Redis Streams replay, and fresh SQL readbacks."""
from contextlib import closing
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import socket
import select
import secrets
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE=Path(__file__).resolve().parent
APP_SHA="b747f74364ce61350ce4d2cd0e38ca2eacbfa7fe6f3a2560483ab6403a2e8573"
CLI_SHA="50a6ba7f206edb3a2e6f52d08c673bb7bf2d06260589b6ed38322982abf63786"
OSCAR_COMMIT="d0a70850abf8e4229d4971aa7e8f4643326ec9f3"
STOCK_BLOB="e9f8955221b129b5d925a2ac2d51baf59541861f"
STOCK_SOURCE_SHA='02a3c3fd08a4c6a6e3d488acecc26ca74f10db61ec817d98d945d51d6e1dd10b'


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def guard():
    cap=int(next(l.split()[1] for l in Path('/proc/self/status').read_text().splitlines() if l.startswith('CapEff:')),16)
    devices=[l.split(':')[0].strip() for l in Path('/proc/net/dev').read_text().splitlines()[2:]]
    v4=[l for l in Path('/proc/net/route').read_text().splitlines() if l and not l.startswith('Iface')]
    v6=[l for l in Path('/proc/net/ipv6_route').read_text().splitlines() if l and l.split()[-1]!='lo']
    assert os.getuid()!=0 and cap==0 and devices==['lo'] and not v4 and not v6
    return {'ordinary_uid':True,'effective_capabilities':cap,'network_interfaces':devices,'routes_out':len(v4)+len(v6)}


PG_PINS={'postgres':'d017c9d01498f3dcb99a9d8c277cdd727764237ccaf2e1cdb5ee7dca51a2c67f',
         'initdb':'4d3244364a5767e9dfea44907c9ffa796d522688721804b39522a7fcdc177bc8',
         'pg_ctl':'c1e0e48b8bdba6bcfb9d7ec69968b760eae6ec96805340bc3428416e523d48c0'}

def line(proc):
    assert select.select([proc.stdout],[],[],8)[0], 'worker did not reach checkpoint'
    value=proc.stdout.readline()
    assert value,proc.stderr.read().decode()
    return json.loads(value)

def main(ready,pg):
    began=time.monotonic()
    boundary=guard()
    assert {name:sha(pg/name) for name in PG_PINS}==PG_PINS
    vendor=ready/'vendor'
    server=ready/'redis/prefix/usr/bin/redis-server'
    cli=ready/'redis/prefix/usr/bin/redis-cli'
    lib=ready/'redis/prefix/usr/lib/x86_64-linux-gnu'
    assert sha(server)==APP_SHA and sha(cli)==CLI_SHA
    raw=(vendor/'oscar/apps/partner/abstract_models.py').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=STOCK_SOURCE_SHA:
        raise RuntimeError('Oscar model source hash does not match expected pinned release')
    sys.path.insert(0,str(vendor))
    import psycopg2
    from app_setup import initialise
    from broker import GROUP,STREAM,redis
    results=[]
    with TemporaryDirectory(prefix='oscar-pg-race-') as work:
        d=Path(work)
        data=d/'redis';data.mkdir()
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0)); port=sock.getsockname()[1]
            with socket.socket() as ps:
                ps.bind(('127.0.0.1',0)); pgport=ps.getsockname()[1]
        values={'HOME':str(d),'PATH':'/usr/bin:/bin','LC_ALL':'C','LAB_VENDOR':str(vendor),
                'LAB_REDIS_CLI':str(cli),'LAB_REDIS_LIB':str(lib),'LAB_REDIS_PORT':str(port)}
        values['LAB_PG_PASSWORD']=secrets.token_urlsafe(32)
        passfile=d/'init-only-secret'
        passfile.touch(mode=0o600)
        passfile.write_text(values['LAB_PG_PASSWORD']+'\n')
        os.environ.update(values)
        def local(args):
            return subprocess.run(list(map(str,args)),cwd=d,env=values,stdin=subprocess.DEVNULL,
                                  check=True,capture_output=True,text=True,timeout=20)
        init=local([pg/'initdb','-D',d/'pg','-A','scram-sha-256','--pwfile',passfile,'--no-locale','-E','UTF8'])
        passfile.unlink()
        pgp=rp=None
        workers=[]
        def query(sql,params=()):
            with closing(psycopg2.connect(dbname='postgres',host='127.0.0.1',port=pgport,password=values['LAB_PG_PASSWORD'],connect_timeout=2)) as db:
                db.set_session(readonly=True,autocommit=True)
                with db.cursor() as cur:
                    cur.execute(sql,params)
                    return cur.fetchall()
        def state():
            return {'inventory':query('SELECT id,num_in_stock,num_allocated FROM partner_stockrecord ORDER BY id'),
                    'receipts':query('SELECT job,quantity FROM lab_receipt ORDER BY job'),
                    'pending':redis('XPENDING',STREAM,GROUP)[0]}
        def spawn(name,mode):
            p=subprocess.Popen([sys.executable,'-B',str(HERE/'worker_race.py'),str(pgport),name,
                                mode],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE,env=values,cwd=d,bufsize=0)
            workers.append(p)
            return p
        def collect(p):
            out,err=p.communicate(timeout=10)
            assert p.returncode==0 and not err,(p.returncode,err)
            return json.loads(out)|{'exit':p.returncode}
        try:
            with (d/'pg.log').open('w') as log:
                pgp=subprocess.Popen([str(pg/'postgres'),'-D',str(d/'pg'),'-h','127.0.0.1','-k','','-p',str(pgport)],stdout=log,stderr=log,env=values,cwd=d)
            with (d/'redis.log').open('w') as log:
                rp=subprocess.Popen([str(server),'--bind','127.0.0.1','--port',str(port),'--protected-mode','yes',
                                     '--save','','--appendonly','yes','--appendfsync','always','--dir',str(data)],
                                     stdout=log,stderr=log,env=values|{'LD_LIBRARY_PATH':str(lib)},cwd=d)
            deadline=time.monotonic()+8
            while True:
                try:
                    assert query('SELECT 1')==[(1,)] and redis('PING')=='PONG'
                    break
                except (psycopg2.OperationalError,subprocess.CalledProcessError):
                    assert pgp.poll() is None and rp.poll() is None and time.monotonic()<deadline,(d/'pg.log').read_text()
                    time.sleep(.03)
            pgsettings={key:query('SHOW '+key)[0][0] for key in ('server_version','listen_addresses','fsync',
                           'synchronous_commit','unix_socket_directories','default_transaction_isolation')}
            assert pgsettings['listen_addresses']=='127.0.0.1' and pgsettings['unix_socket_directories']==''
            assert pgsettings['default_transaction_isolation']=='read committed'
            assert pgsettings['fsync']==pgsettings['synchronous_commit']=='on'
            assert initialise(pgport)==1
            assert redis('XGROUP','CREATE',STREAM,GROUP,0,'MKSTREAM')=='OK'
            item1=redis('XADD',STREAM,'*','job','multi-a','first',1,'second',2)
            p1=spawn('owner-a','hold')
            one,hold=line(p1),line(p1)
            assert one['item']==item1 and one['incoming']==[1,2] and hold['locks']==[1,2]
            item2=redis('XADD',STREAM,'*','job','multi-b','first',2,'second',1)
            p2=spawn('owner-b','go')
            two=line(p2)
            assert two['item']==item2 and two['incoming']==[2,1] and p1.pid!=p2.pid
            observed=None
            deadline=time.monotonic()+4
            while time.monotonic()<deadline:
                match=query('SELECT pg_blocking_pids(pid), wait_event_type, state FROM pg_stat_activity WHERE pid=%s',(two['pid'],))
                if match==[([one['pid']],'Lock','active')]:
                    observed=match[0]
                    break
                time.sleep(.02)
            assert observed and p1.poll() is None and p2.poll() is None
            during=state()
            assert during=={'inventory':[(1,12,0),(2,12,0)],'receipts':[],'pending':2},during
            p1.stdin.write(b'release\n');p1.stdin.flush()
            ar,br=collect(p1),collect(p2)
            assert ar['locks']==br['locks']==[1,2]
            after=state()
            assert after=={'inventory':[(1,12,2),(2,12,2)],'receipts':[('multi-a',2),('multi-b',2)],'pending':0},after
            results.append({'scenario':'oscar_identical_lock_order','worker_processes':[p1.pid,p2.pid],
                            'first':one,'second':two,'observed_blocking':observed,
                            'during':during,'after':after,'worker_results':[ar,br]})
            with closing(psycopg2.connect(dbname='postgres',host='127.0.0.1',port=pgport,
                                      password=values['LAB_PG_PASSWORD'],connect_timeout=2)) as db:
                with db,db.cursor() as cur:
                    cur.execute('CREATE TABLE retry_counter(id integer PRIMARY KEY,total integer NOT NULL)')
                    cur.execute('INSERT INTO retry_counter VALUES (1,0),(2,0)')
                    cur.execute('CREATE TABLE retry_receipt(job text PRIMARY KEY)')
            def retry_state():
                return {'counts':query('SELECT * FROM retry_counter ORDER BY id'),
                        'receipts':query('SELECT * FROM retry_receipt ORDER BY job')}
            f1,f2=spawn('retry-a','retry'),spawn('retry-b','retry')
            cp1,cp2=line(f1),line(f2)
            assert (cp1['row'],cp2['row'])==(1,2) and f1.poll() is None and f2.poll() is None and f1.pid!=f2.pid
            dbbefore=retry_state()
            assert dbbefore=={'counts':[(1,0),(2,0)],'receipts':[]}
            for f in (f1,f2):
                f.stdin.write(b'release\n');f.stdin.flush()
            rr=[collect(f1),collect(f2)]
            assert sorted(x['attempts'] for x in rr)==[1,2] and sorted(x['errors'] for x in rr)==[[],['40P01']]
            for first,result in zip((cp1,cp2),rr,strict=True):
                assert (first['transaction']!=result['transaction'])==(result['attempts']==2)
            dbafter=retry_state()
            assert dbafter=={'counts':[(1,2),(2,2)],'receipts':[('retry-a',),('retry-b',)]},dbafter
            assert state()==after and redis('XLEN',STREAM)==2 and guard()==boundary
            results.append({'scenario':'separate_postgres_retry_fixture','worker_processes':[f1.pid,f2.pid],
                            'first':cp1,'second':cp2,'during':dbbefore,'after':dbafter,'worker_results':rr,
                            'oscar_and_redis_unchanged':True})
        finally:
            for p in workers:
                if p.poll() is None:
                    p.kill()
                    p.wait(timeout=5)
            if rp:
                rp.terminate()
                re=rp.wait(timeout=5)
            if pgp and pgp.poll() is None:
                stop=local([pg/'pg_ctl','-D',d/'pg','-m','fast','-w','stop'])
                pe=pgp.wait(timeout=5)
        assert re==pe==0
        with socket.socket() as check:
            check.settimeout(.2)
            assert check.connect_ex(('127.0.0.1',port))!=0
        with socket.socket() as check:
            check.settimeout(.2)
            assert check.connect_ex(('127.0.0.1',pgport))!=0
    assert not d.exists()
    print(json.dumps({'boundary':boundary,'postgres':pgsettings,'postgres_executable_hashes':PG_PINS,
        'redis_server_sha256':APP_SHA,'redis_version':'8.0.2','stock_blob':STOCK_BLOB,'stock_source_sha256':STOCK_SOURCE_SHA,'oscar_commit':OSCAR_COMMIT,
        'python':sys.version.split()[0],'django':importlib.metadata.version('django'),
        'psycopg':psycopg2.__version__,'scenarios':results,'postgres_init_exit':init.returncode,
        'exit_postgres':pe,'exit_pg_ctl':stop.returncode,'exit_redis':re,'temporary_removed':True,
        'postgres_listener_closed':True,'redis_listener_closed':True,'elapsed_s':round(time.monotonic()-began,6)},
        indent=2,sort_keys=True))

if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=3:
        raise SystemExit('run normally with PREPARED_OSCAR_REDIS_ROOT PREPARED_POSTGRES_BIN')
    main(*[Path(s).resolve() for s in sys.argv[1:]])

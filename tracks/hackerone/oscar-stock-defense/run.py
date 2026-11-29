"""Run owned Oscar allocation, real Redis Streams replay, and fresh SQL readbacks."""
from contextlib import closing
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import socket
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE=Path(__file__).resolve().parent
APP_SHA="b747f74364ce61350ce4d2cd0e38ca2eacbfa7fe6f3a2560483ab6403a2e8573"
CLI_SHA="50a6ba7f206edb3a2e6f52d08c673bb7bf2d06260589b6ed38322982abf63786"
OSCAR_COMMIT="d0a70850abf8e4229d4971aa7e8f4643326ec9f3"
STOCK_BLOB="e9f8955221b129b5d925a2ac2d51baf59541861f"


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


def inspect_db(database):
    with closing(sqlite3.connect(database.as_uri()+'?mode=ro',uri=True)) as db:
        row=db.execute('SELECT num_in_stock, num_allocated FROM partner_stockrecord WHERE id=1').fetchone()
        ledger=db.execute('SELECT job,quantity FROM lab_receipt ORDER BY job').fetchall()
        valid=db.execute('PRAGMA integrity_check').fetchone()
    assert valid==('ok',)
    return {"actual_stock":row[0],"allocated":row[1],"available":row[0]-row[1],
            "lab_receipt_count":len(ledger),"lab_receipt_quantities":dict(ledger),
            "integrity_check":valid[0]}


def main(ready):
    boundary=guard()
    vendor=ready/'vendor'
    server=ready/'redis/prefix/usr/bin/redis-server'
    cli=ready/'redis/prefix/usr/bin/redis-cli'
    lib=ready/'redis/prefix/usr/lib/x86_64-linux-gnu'
    assert sha(server)==APP_SHA and sha(cli)==CLI_SHA
    raw=(vendor/'oscar/apps/partner/abstract_models.py').read_bytes()
    assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==STOCK_BLOB
    sys.path.insert(0,str(vendor))
    from app_setup import initialise
    from broker import GROUP,STREAM,redis
    began=time.monotonic()
    with TemporaryDirectory(prefix='owned-oscar-queue-run-') as name:
        d=Path(name)
        data=d/'broker';data.mkdir()
        database=d/'stock.sqlite'
        assert initialise(database)==1
        capture=[{"stage":"baseline","database":inspect_db(database)}]
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0)); port=sock.getsockname()[1]
        values={'HOME':str(d),'PATH':'/usr/bin:/bin','LC_ALL':'C','LAB_VENDOR':str(vendor),
                'LAB_REDIS_CLI':str(cli),'LAB_REDIS_LIB':str(lib),'LAB_REDIS_PORT':str(port)}
        os.environ.update(values)
        runtime_env={**values,'LD_LIBRARY_PATH':str(lib)}
        # Redis has no authentication secrets here: it is owned, synthetic, and loopback-only.
        args=[str(server),'--bind','127.0.0.1','--port',str(port),'--protected-mode','yes','--save','',
              '--appendonly','yes','--appendfsync','always','--dir',str(data),'--loglevel','warning']
        proc=None
        broker_exits=[]
        def start():
            with (d/'broker-stderr.log').open('ab') as log:
                p=subprocess.Popen(args,env=runtime_env,cwd=d,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
            end=time.monotonic()+4
            while time.monotonic()<end and p.poll() is None:
                try:
                    if redis('PING')=='PONG':
                        return p
                except subprocess.CalledProcessError:
                    pass
                time.sleep(.02)
            if p.poll() is None:p.terminate();p.wait(timeout=3)
            raise RuntimeError('owned broker readiness failed')
        def stop(p):
            p.terminate()
            status=p.wait(timeout=3)
            assert status==0
            broker_exits.append(status)
        def pending():
            return redis('XPENDING',STREAM,GROUP)[0]
        def worker(phase,consumer,expected):
            cp=subprocess.run([sys.executable,'-B',str(HERE/'worker.py'),str(database),phase,consumer],
                              env=values,cwd=d,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=10)
            if cp.returncode!=expected or cp.stderr:
                raise RuntimeError(f'worker checkpoint {phase}: exit {cp.returncode}: {cp.stderr}')
            return json.loads(cp.stdout)|{'process_exit':cp.returncode}
        def add(job,quantity):
            return redis('XADD',STREAM,'*','job',job,'quantity',quantity,'stock',1)
        def record(stage,res,allocation,receipts,count):
            current=inspect_db(database)
            assert current['allocated']==allocation and current['lab_receipt_count']==receipts and pending()==count
            capture.append({'stage':stage,'worker':res,'database':current,'broker_pending':count})
        try:
            proc=start()
            assert redis('CONFIG','GET','appendonly')=={'appendonly':'yes'}
            assert redis('XGROUP','CREATE',STREAM,GROUP,'0','MKSTREAM')=='OK'
            first=add('job-A',2)
            pre=worker('before-commit','owned-first',81)
            assert pre['stream_id']==first and pre['allocated']==2 and pre['action']=='oscar_allocated'
            record('worker_abrupt_exit_before_commit',pre,0,0,1)
            stop(proc);proc=None
            assert any((data/'appendonlydir').glob('*.aof'))
            proc=start()
            assert pending()==1
            capture.append({'stage':'same_broker_data_after_graceful_restart',
                            'pending_messages':pending(),'appendonly_persistence':True})
            done=worker('reclaim','owned-restarted',0)
            assert done['stream_id']==first and done['action']=='oscar_allocated'
            record('same_pending_job_claimed_and_committed',done,2,1,0)
            second=add('job-B',3)
            post=worker('after-commit','owned-second',82)
            assert post['stream_id']==second and post['action']=='oscar_allocated'
            record('worker_abrupt_exit_after_commit_before_ack',post,5,2,1)
            replay=worker('reclaim','owned-replayed',0)
            assert replay['stream_id']==second and replay['action']=='lab_receipt_duplicate_skipped'
            record('same_pending_delivery_skipped_by_receipt',replay,5,2,0)
            copy=add('job-A',2)
            assert copy!=first
            same=worker('normal','owned-duplicate',0)
            assert same['stream_id']==copy and same['action']=='lab_receipt_duplicate_skipped'
            record('duplicate_publish_new_stream_id_skipped',same,5,2,0)
            third=add('job-C',1)
            normal=worker('normal','owned-final',0)
            assert normal['stream_id']==third and normal['action']=='oscar_allocated'
            record('normal_unrelated_job_still_works',normal,6,3,0)
            length=redis('XLEN',STREAM)
            assert length==4 and guard()==boundary
        finally:
            if proc:
                stop(proc)
        with socket.socket() as check:
            check.settimeout(.2)
            assert check.connect_ex(('127.0.0.1',port))!=0
    assert not d.exists()
    print(json.dumps({'scope':'owned Oscar inventory allocation and Redis Streams; no webshop server',
                      'oscar_source_commit':OSCAR_COMMIT,'partner_model_git_blob':STOCK_BLOB,
                      'stages':capture,'broker_shutdown_exits':broker_exits,'stream_enqueued':length,
                      'boundary':boundary,'temporary_removed':True,'listener_closed':True,
                      'versions':{'python':sys.version.split()[0],'django':importlib.metadata.version('django'),
                                  'oscar':importlib.metadata.version('django-oscar'),'sqlite':sqlite3.sqlite_version},
                      'elapsed_s':round(time.monotonic()-began,6)},sort_keys=True,indent=2))


if __name__=='__main__':
    assert __debug__ and len(sys.argv)==2
    main(Path(sys.argv[1]).resolve())

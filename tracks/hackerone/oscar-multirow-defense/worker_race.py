"""Owned normal Oscar jobs, or independent generic PostgreSQL retry test records."""
import json
import os
import sys
sys.path.insert(0,os.environ['LAB_VENDOR'])
from django.db import connection,transaction
from app_setup import open_models
from broker import GROUP,STREAM,read,redis

def emit(**event):
    print(json.dumps(event),flush=True)

def proceed():
    assert sys.stdin.readline()=='release\n'

def oscar(port,consumer,hold):
    _,_,_,Stock=open_models(port)
    item,fields=read(consumer,False)
    assert set(fields)=={'job','first','second'}
    job=fields['job']
    incoming=[int(fields['first']),int(fields['second'])]
    assert job in ('multi-a','multi-b') and sorted(incoming)==[1,2]
    with transaction.atomic(), connection.cursor() as cur:
        cur.execute("SET LOCAL statement_timeout='10s'")
        cur.execute("SELECT pg_backend_pid()")
        emit(stage='before_stock_lock',pid=cur.fetchone()[0],item=item,incoming=incoming)
        taken=[]
        for pk in sorted(incoming):
            stock=Stock.objects.select_for_update().get(pk=pk)
            assert stock.net_stock_level>=1
            stock.allocate(1)
            taken.append(pk)
        cur.execute('INSERT INTO lab_receipt VALUES (%s,%s,%s)',[job,2,1])
        if hold:
            emit(stage='holding_uncommitted',locks=taken)
            proceed()
    assert redis('XACK',STREAM,GROUP,item)==1
    emit(stage='ack_after_commit',locks=taken)
    connection.close()

def db_retry(port,job):
    import psycopg2
    order={'retry-a':[1,2],'retry-b':[2,1]}[job]
    db=psycopg2.connect(dbname='postgres',host='127.0.0.1',port=port,
                       password=os.environ['LAB_PG_PASSWORD'],connect_timeout=2)
    errors=[]
    try:
        for attempt in range(1,3):
            try:
                with db,db.cursor() as cur:
                    cur.execute("SET LOCAL statement_timeout='8s'")
                    cur.execute('SELECT pg_backend_pid(), txid_current()')
                    pid,xid=cur.fetchone()
                    cur.execute('INSERT INTO retry_receipt VALUES (%s)',[job])
                    for i,pk in enumerate(order if attempt==1 else sorted(order)):
                        cur.execute('UPDATE retry_counter SET total=total+1 WHERE id=%s',[pk])
                        assert cur.rowcount==1
                        if not i and attempt==1:
                            emit(stage='holding_first_row',pid=pid,transaction=xid,row=pk)
                            proceed()
                emit(stage='committed',attempts=attempt,errors=errors,transaction=xid)
                return
            except psycopg2.Error as exc:
                # Connection context has already rolled back the entire failed transaction.
                if exc.pgcode!='40P01' or attempt==2:
                    raise
                errors.append(exc.pgcode)
    finally:
        db.close()

if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=4 or sys.argv[3] not in ('hold','go','retry'):
        raise SystemExit('invalid worker invocation')
    port,name,mode=int(sys.argv[1]),sys.argv[2],sys.argv[3]
    if mode=='retry':
        db_retry(port,name)
    else:
        oscar(port,name,mode=='hold')

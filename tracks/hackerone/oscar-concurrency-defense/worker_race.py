"""Owned normal allocation fixture: lock genuine stock row, then inspect receipt/capacity."""
import json
import os
import sys

sys.path.insert(0,os.environ['LAB_VENDOR'])
from django.db import connection,transaction
from app_setup import open_models
from broker import GROUP,STREAM,read,redis

def emit(**event):
    print(json.dumps(event),flush=True)

def main(socket,consumer,hold):
    _,_,_,Stock=open_models(socket)
    item,fields=read(consumer,False)
    assert set(fields)=={'job','quantity','stock'}
    job,qty,stock_id=fields['job'],int(fields['quantity']),int(fields['stock'])
    assert (job,qty) in {('shared-duplicate',2),('normal-first',6),('normal-second',5)} and stock_id==1
    with transaction.atomic(), connection.cursor() as cur:
        cur.execute("SET LOCAL statement_timeout='10s'")
        cur.execute("SELECT pg_backend_pid()")
        pid=cur.fetchone()[0]
        emit(stage='before_stock_lock',pid=pid,item=item,job=job)
        stock=Stock.objects.select_for_update().get(pk=stock_id)
        cur.execute('SELECT quantity, stock_id FROM lab_receipt WHERE job=%s',[job])
        existing=cur.fetchone()
        if existing:
            assert existing==(qty,stock_id)
            result='duplicate'
        elif stock.net_stock_level<qty:
            result='insufficient'
        else:
            stock.allocate(qty)
            cur.execute('INSERT INTO lab_receipt VALUES (%s,%s,%s)',[job,qty,stock_id])
            result='allocated'
        if hold:
            emit(stage='holding_uncommitted',allocated=stock.num_allocated)
            assert sys.stdin.readline()=='release\n'
    assert redis('XACK',STREAM,GROUP,item)==1
    emit(stage='ack_after_commit',decision=result,allocated=stock.num_allocated)
    connection.close()

if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=4 or sys.argv[3] not in ('hold','go'):
        raise SystemExit('invalid worker invocation')
    main(int(sys.argv[1]),sys.argv[2],sys.argv[3]=='hold')

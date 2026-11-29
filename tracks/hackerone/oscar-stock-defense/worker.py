"""Single-message owned test worker; explicit crash points, no external actions."""
import json
import os
from pathlib import Path
import sys

sys.path.insert(0,os.environ['LAB_VENDOR'])
from django.db import connection,transaction
from app_setup import open_models
from broker import GROUP,STREAM,read,redis

FIXTURES={'job-A':2,'job-B':3,'job-C':1}


def main(db,phase,consumer):
    assert phase in ('before-commit','after-commit','reclaim','normal')
    _,_,_,StockRecord=open_models(db)
    item,fields=read(consumer,phase=='reclaim')
    assert set(fields)=={'job','quantity','stock'}
    qty,stock_id,job=int(fields['quantity']),int(fields['stock']),fields['job']
    assert FIXTURES[job]==qty and stock_id==1
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute("SELECT quantity,stock_id FROM lab_receipt WHERE job=%s",[job])
            recorded=cursor.fetchone()
        stock=StockRecord.objects.get(pk=stock_id)
        if not recorded:
            assert stock.net_stock_level>=qty
            stock.allocate(qty)  # Genuine pinned Oscar framework business method.
            with connection.cursor() as cursor:
                cursor.execute("INSERT INTO lab_receipt(job,quantity,stock_id) VALUES (%s,%s,%s)",[job,qty,stock_id])
            action='oscar_allocated'
        else:
            assert recorded==(qty,stock_id)
            action='lab_receipt_duplicate_skipped'
        event={"job":job,"stream_id":item,"allocated":stock.num_allocated,"phase":phase,"action":action}
        if phase=='before-commit':
            print(json.dumps(event|{'checkpoint':'inside_sql_transaction_before_commit'}),flush=True)
            os._exit(81)
    if phase=='after-commit':
        print(json.dumps(event|{'checkpoint':'database_committed_before_ack'}),flush=True)
        os._exit(82)
    assert redis('XACK',STREAM,GROUP,item)==1
    print(json.dumps(event|{'checkpoint':'acknowledged','ack':1}),flush=True)
    connection.close()


if __name__=='__main__':
    assert __debug__ and len(sys.argv)==4
    main(Path(sys.argv[1]),sys.argv[2],sys.argv[3])

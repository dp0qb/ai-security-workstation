"""Independent sqlite3 read-only process, once the writer has exited."""
import json,os,sqlite3,sys
from pathlib import Path
from decimal import Decimal

def main(root):
    r=json.loads((root/'writer-receipt.json').read_text())
    if os.getpid()==r['writer_pid'] or Path(f"/proc/{r['writer_pid']}").exists():
        raise RuntimeError('writer must have exited before a separate observer starts')
    db=sqlite3.connect((root/'owned.sqlite3').as_uri()+'?mode=ro',uri=True)
    db.execute('PRAGMA query_only=ON')
    order=db.execute('SELECT basket_id,shipping_address_id,total_incl_tax,currency FROM order_order WHERE id=?',(r['order_pk'],)).fetchone()
    line=db.execute('SELECT stockrecord_id,quantity,line_price_incl_tax FROM order_line WHERE order_id=?',(r['order_pk'],)).fetchone()
    basket=db.execute('SELECT status FROM basket_basket WHERE id=?',(r['basket_pk'],)).fetchone()
    stock=db.execute('SELECT num_in_stock,num_allocated FROM partner_stockrecord WHERE id=?',(r['stock_pk'],)).fetchone()
    payment=db.execute('SELECT COUNT(*) FROM payment_source').fetchone()
    integrity=db.execute('PRAGMA quick_check').fetchone()
    counts=[db.execute(q).fetchone()[0] for q in ('SELECT COUNT(*) FROM order_order','SELECT COUNT(*) FROM order_line')]
    db.close()
    if not (order[0]==r['basket_pk'] and order[1] is not None and Decimal(str(order[2]))==Decimal('34.00')
            and order[3]=='GBP' and line[:2]==(r['stock_pk'],1) and Decimal(str(line[2]))==Decimal('12.00')
            and basket==('Submitted',) and stock==(10,1) and counts==[1,1] and payment==(0,) and integrity==('ok',)):
        raise RuntimeError('committed database assertions failed')
    print(json.dumps({'writer':r,'observer_pid':os.getpid(),'writer_process_absent':True,
         'database_mode':'mode=ro/query_only','sqlite':sqlite3.sqlite_version,'sqlite_quick_check':integrity[0],
         'order_count':counts[0],'order_line_count':counts[1],'basket_status':basket[0],
         'inventory_physical':stock[0],'inventory_allocated':stock[1],'payment_source_count':payment[0],
         'line_price':f'{line[2]:.2f}','total':f'{order[2]:.2f}','currency':order[3]},indent=2,sort_keys=True))
if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2: raise SystemExit('invalid invocation')
    main(Path(sys.argv[1]).resolve())

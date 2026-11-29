"""Inspect committed checkout state through an entirely separate read-only process."""
import json,os,sqlite3,sys
from pathlib import Path

def inspect(root,phase):
    r=json.loads((root/f'{phase}-writer.json').read_text())
    if os.getpid()==r['writer_pid'] or Path(f"/proc/{r['writer_pid']}").exists():
        raise RuntimeError('writer still exists')
    with sqlite3.connect((root/'owned.sqlite3').as_uri()+'?mode=ro',uri=True) as db:
        db.execute('PRAGMA query_only=ON')
        def val(sql,*args): return db.execute(sql,args).fetchone()[0]
        results={'orders':val('SELECT count(*) FROM order_order'),
                 'lines':val('SELECT count(*) FROM order_line'),
                 'payment_sources':val('SELECT count(*) FROM payment_source'),
                 'physical':val('SELECT num_in_stock FROM partner_stockrecord WHERE id=?',r['stock_pk']),
                 'allocated':val('SELECT num_allocated FROM partner_stockrecord WHERE id=?',r['stock_pk']),
                 'basket':val('SELECT status FROM basket_basket WHERE id=?',r['basket_pk']),
                 'basket_quantity':val('SELECT quantity FROM basket_line WHERE basket_id=?',r['basket_pk']),
                 'quick_check':val('PRAGMA quick_check')}
        if phase=='retry':
            results['order_basket_matches']=bool(val('SELECT basket_id=? FROM order_order',r['basket_pk']))
            results['order_line_stock_matches']=bool(val('SELECT stockrecord_id=? FROM order_line',r['stock_pk']))
        expected={'orders':0,'lines':0,'payment_sources':0,'physical':10,'allocated':0,
                  'basket':'Open','basket_quantity':1,'quick_check':'ok'}
        if phase=='retry':
            expected|={'orders':1,'lines':1,'allocated':1,'basket':'Submitted',
                       'order_basket_matches':True,'order_line_stock_matches':True}
        if results!=expected:
            print(json.dumps({'phase':phase,'verified':False,'writer':r,'read_only_observation':results},indent=2))
            raise RuntimeError('persistent state not accepted; do not retry an unsafe basket')
    print(json.dumps({'phase':phase,'verified':True,'sqlite':sqlite3.sqlite_version,
                      'observer_pid':os.getpid(),'writer':r,'writer_process_absent':True,
                      'database_mode':'read-only/query-only','read_only_observation':results},indent=2,sort_keys=True))

if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=3 or sys.argv[2] not in ('fail','retry'): raise SystemExit('invalid invocation')
    inspect(Path(sys.argv[1]).resolve(),sys.argv[2])

"""Read-back in a new process, after the prior Oscar writer no longer exists."""
import json,os,sqlite3,sys
from pathlib import Path

def inspect(root,phase):
    writer=json.loads((root/f'{phase}-writer.json').read_text())
    if os.getpid()==writer['writer_pid'] or Path(f"/proc/{writer['writer_pid']}").exists():
        raise RuntimeError('writer still exists')
    with sqlite3.connect((root/'owned.sqlite3').as_uri()+'?mode=ro',uri=True) as db:
        db.execute('PRAGMA query_only=ON')
        def q(sql): return db.execute(sql).fetchall()
        result={
            'order_line':q("""SELECT o.number,o.status,l.status,l.quantity,l.num_allocated,
                                     l.allocation_cancelled,l.stockrecord_id FROM order_order o
                                     JOIN order_line l ON l.order_id=o.id ORDER BY o.number"""),
            'stock':q('SELECT id,num_in_stock,num_allocated FROM partner_stockrecord'),
            'status_audit':q("""SELECT o.number,a.old_status,a.new_status FROM order_orderstatuschange a
                                          JOIN order_order o ON a.order_id=o.id"""),
            'actor_note':q("""SELECT o.number,n.note_type,u.username FROM order_ordernote n
                                     JOIN order_order o ON n.order_id=o.id JOIN myauth_user u ON n.user_id=u.id"""),
            'payment_activity':[q('SELECT COUNT(*) FROM payment_source')[0][0],
                                q('SELECT COUNT(*) FROM order_paymentevent')[0][0]],
            'integrity':q('PRAGMA quick_check')[0][0]}
    expected={
        'order_line':[('owned-cancel','Placed' if phase=='seed' else 'Cancelled',
                       'Reserved' if phase=='seed' else 'Cancelled',2,0 if phase=='release' else 2,
                       1 if phase=='release' else 0,1),('owned-control','Placed','Reserved',3,3,0,1)],
        'stock':[(1,10,3 if phase=='release' else 5)],
        'status_audit':[] if phase=='seed' else [('owned-cancel','Placed','Cancelled')],
        'actor_note':[] if phase=='seed' else [('owned-cancel','System','owned-staff')],
        'payment_activity':[0,0],'integrity':'ok'}
    matched=result==expected
    print(json.dumps({'phase':phase,'writer':writer,'observer_pid':os.getpid(),'writer_absent':True,
                      'read_only':True,'sqlite':sqlite3.sqlite_version,'verified':matched,'sql':result},indent=2,sort_keys=True))
    if not matched:
        raise RuntimeError('observed stage did not match business contract')

if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=3 or sys.argv[2] not in ('seed','status','release'):
        raise SystemExit('invalid invocation')
    inspect(Path(sys.argv[1]).resolve(),sys.argv[2])

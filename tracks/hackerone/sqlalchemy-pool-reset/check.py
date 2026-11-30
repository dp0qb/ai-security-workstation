"""Ordinary SQLite pool-control test, owned fixtures only."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from time import monotonic
from sqlalchemy import create_engine, event, __version__
from sqlalchemy.pool import QueuePool

with TemporaryDirectory() as tmp:
    path=Path(tmp)/'fixture.sqlite'
    engine=create_engine('sqlite:///'+str(path),poolclass=QueuePool,pool_size=1,
                         max_overflow=0,pool_reset_on_return='rollback')
    events=[]
    physical=[]
    stage='setup'
    def mark(kind,**facts):
        events.append({'event':kind,'stage':stage,**facts})

    @event.listens_for(engine, 'checkout')
    def on_checkout(raw, rec, proxy):
        physical.append(raw)
        mark('checkout', dbapi_in_transaction=raw.in_transaction)
    @event.listens_for(engine, 'reset')
    def on_reset(raw, rec, state):
        mark('reset', dbapi_in_transaction=raw.in_transaction,
             transaction_was_reset=state.transaction_was_reset)
    @event.listens_for(engine, 'checkin')
    def on_checkin(raw, rec):
        mark('checkin', dbapi_in_transaction=raw.in_transaction)

    def fresh_rows():
        with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as other:
            return [r[0] for r in other.execute("SELECT label FROM items ORDER BY rowid")]
    def rows(conn):
        return list(conn.exec_driver_sql("SELECT label FROM items ORDER BY rowid").scalars())
    begin=monotonic()
    try:
        with engine.begin() as c:
            c.exec_driver_sql("CREATE TABLE items(label TEXT NOT NULL)")
            c.exec_driver_sql("INSERT INTO items VALUES ('initial')")
            c.exec_driver_sql("CREATE TEMP TABLE owned_scratch(label TEXT NOT NULL)")
            c.exec_driver_sql("INSERT INTO owned_scratch VALUES ('fixture-metadata')")
        assert fresh_rows()==['initial']
        stage='uncommitted'
        with engine.connect() as c:
            c.exec_driver_sql("INSERT INTO items VALUES ('discarded')")
            inside=rows(c)
            during=fresh_rows()
            assert inside==['initial','discarded'] and during==['initial']
        after=fresh_rows()
        assert after==['initial']
        stage='reborrow'
        with engine.connect() as c:
            observed=rows(c)
            temp_row=c.exec_driver_sql('SELECT label FROM temp.owned_scratch').scalar_one()
            assert observed==['initial'] and temp_row=='fixture-metadata'
            c.exec_driver_sql('DROP TABLE temp.owned_scratch')
            c.exec_driver_sql("INSERT INTO items VALUES ('committed')")
            c.commit()
        stage='confirm'
        with engine.connect() as c:
            persisted=rows(c)
            scratch_count=c.exec_driver_sql("SELECT COUNT(*) FROM sqlite_temp_schema WHERE name='owned_scratch'").scalar_one()
        final=fresh_rows()
        assert persisted==final==['initial','committed'] and scratch_count==0
        assert len(physical)==4 and all(x is physical[0] for x in physical)
        target=[x for x in events if x['stage']=='uncommitted']
        assert [x['event'] for x in target]==['checkout','reset','checkin']
        assert target[1]['transaction_was_reset'] and not target[-1]['dbapi_in_transaction']
        assert all(not x['dbapi_in_transaction'] for x in events if x['event']=='checkout')
    finally:
        engine.dispose()
assert not Path(tmp).exists()
print(json.dumps({'sqlalchemy':__version__,'sqlite':sqlite3.sqlite_version,'physical_connection_reused':True,
 'leases':len(physical),'inside_uncommitted':inside,'independent_read_during':during,
 'independent_read_after_return':after,'next_borrow_rows':observed,
 'committed_temp_state_survived_rollback_reset':temp_row=='fixture-metadata',
 'temp_state_absent_after_explicit_cleanup':scratch_count==0,'independent_final_rows':final,
 'pool_events':events,'fixture_cleanup':True,'seconds':round(monotonic()-begin,6)},indent=2))

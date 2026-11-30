"""Supported child-pool initialization; only an owned temp SQLite file."""
from contextlib import closing
import json
import multiprocessing
import os
from pathlib import Path
import sqlite3
import sys
import time
from sqlalchemy import create_engine, event
import sqlalchemy
from sqlalchemy.pool import QueuePool

def main(root):
    root.mkdir()
    db_file=root/"owned.sqlite3"
    engine=create_engine("sqlite:///"+str(db_file),poolclass=QueuePool,pool_size=1,max_overflow=0)
    events=[]
    serial=0
    @event.listens_for(engine,"connect")
    def connected(dbapi, record):
        nonlocal serial
        serial+=1
        record.info["owner"]=[os.getpid(),serial]
        events.append(["connect",os.getpid(),record.info["owner"]])
    @event.listens_for(engine,"checkout")
    def checkout(dbapi,record,proxy):
        owner=record.info["owner"]
        assert owner[0]==os.getpid(),"unexpected owner; no SQL issued"
        events.append(["checkout",os.getpid(),owner])
    start=time.perf_counter()
    with engine.begin() as connection:
        connection.exec_driver_sql("create table receipt (label TEXT PRIMARY KEY)")
        connection.exec_driver_sql("insert into receipt values (?)",("parent",))
        parent_owner=connection.info["owner"]
    parent_pool=engine.pool
    def child():
        old_pool=engine.pool
        engine.dispose(close=False)
        assert engine.pool is not old_pool
        with engine.begin() as connection:
            child_owner=connection.info["owner"]
            assert child_owner[0]==os.getpid() and child_owner!=parent_owner
            assert connection.exec_driver_sql("select count(*) from receipt").scalar_one()==1
            connection.exec_driver_sql("insert into receipt values (?)",("child",))
        engine.dispose()
        (root/"child.json").write_text(json.dumps({"pid":os.getpid(),"owner":child_owner,"pool_replaced":True,"events_in_child":[e for e in events if e[1]==os.getpid()]}))
    worker=multiprocessing.get_context("fork").Process(target=child)
    worker.start()
    worker.join(6)
    if worker.is_alive():
        worker.terminate()
        worker.join(2)
        raise RuntimeError("owned test worker timed out")
    assert worker.exitcode==0
    output=json.loads((root/"child.json").read_text())
    assert output["pid"]==worker.pid and output["owner"][0]==worker.pid
    assert engine.pool is parent_pool
    with engine.connect() as connection:
        assert connection.info["owner"]==parent_owner
        assert list(connection.exec_driver_sql("select label from receipt order by label").scalars())==["child","parent"]
    engine.dispose()
    with closing(sqlite3.connect(db_file.as_uri()+"?mode=ro",uri=True)) as db:
        rows=[e[0] for e in db.execute("select label from receipt order by label")]
    assert rows==["child","parent"]
    print(json.dumps({"sqlalchemy":sqlalchemy.__version__,"sqlite":sqlite3.sqlite_version,"child":output,"child_exit":worker.exitcode,"parent_owner":parent_owner,"parent_same_pool":True,"parent_events":events,"independent_rows":rows,"elapsed_seconds":round(time.perf_counter()-start,6)},indent=2))

if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())

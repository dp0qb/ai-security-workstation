import json
from pathlib import Path
import sqlite3
import tempfile
import time

from alembic import __version__ as alembic_version, command
from alembic.config import Config
from sqlalchemy import __version__ as sqlalchemy_version

ENV = r"""
from alembic import context
from sqlalchemy import create_engine, event
import sqlite3
a = context.config.attributes
engine = create_engine("sqlite:///" + a["db"],
                       connect_args={"autocommit": sqlite3.LEGACY_TRANSACTION_CONTROL})
if a["explicit_begin"]:
    @event.listens_for(engine, "connect")
    def prepare_driver(conn, record):
        conn.isolation_level = None
    @event.listens_for(engine, "begin")
    def begin(conn):
        conn.exec_driver_sql("BEGIN")
try:
    with engine.connect() as conn:
        context.configure(connection=conn, transactional_ddl=a["explicit_begin"])
        with context.begin_transaction():
            context.run_migrations()
finally:
    engine.dispose()
"""
R1 = r"""
from alembic import op
from sqlalchemy import Column, Integer, Text
revision = "base01"
down_revision = None
def upgrade():
    op.create_table("seats", Column("id", Integer, primary_key=True),
                    Column("label", Text, nullable=False))
    op.execute("INSERT INTO seats VALUES (1, 'assigned')")
"""
R2 = r"""
from alembic import context, op
from sqlalchemy import Column, Text
revision = "note02"
down_revision = "base01"
def upgrade():
    a = context.config.attributes
    conn = op.get_bind()
    actual = conn.connection.driver_connection
    a["inside"] = {"before_ddl_transaction": actual.in_transaction}
    op.add_column("seats", Column("note", Text, nullable=True))
    a["inside"]["after_ddl_transaction"] = actual.in_transaction
    op.execute("UPDATE seats SET label='reconciled', note='reviewed' WHERE id=1")
    a["inside"]["after_dml_transaction"] = actual.in_transaction
    if a["fixture_stop"]:
        raise RuntimeError("fixture: proposed migration withheld")
"""
def observe(db):
    with sqlite3.connect(db.as_uri()+"?mode=ro",uri=True) as conn:
        return {
            "revision": conn.execute("SELECT version_num FROM alembic_version").fetchone()[0],
            "columns": [r[1] for r in conn.execute("PRAGMA table_info(seats)")],
            "rows": conn.execute("SELECT * FROM seats ORDER BY id").fetchall(),
            "integrity": conn.execute("PRAGMA integrity_check").fetchone()[0],
        }

def perform(cfg, rev, fail):
    cfg.attributes["fixture_stop"]=fail
    cfg.attributes.pop("inside",None)
    t=time.monotonic()
    try:
        command.upgrade(cfg,rev)
    except RuntimeError as e:
        if not fail or str(e) != "fixture: proposed migration withheld":
            raise
        outcome="expected fixture stop"
    else:
        assert not fail
        outcome="committed"
    return {"outcome":outcome,"seconds":round(time.monotonic()-t,6),
            **cfg.attributes.get("inside",{})}

with tempfile.TemporaryDirectory(prefix="owned-migration-") as temp:
    d=Path(temp)
    files=d/"migration"
    (files/"versions").mkdir(parents=True)
    (files/"env.py").write_text(ENV)
    (files/"versions/base01.py").write_text(R1)
    (files/"versions/note02.py").write_text(R2)
    result={}
    for name in ("legacy", "explicit"):
        p=d/(name+".sqlite")
        c=Config()
        c.set_main_option("script_location",str(files))
        c.attributes.update(db=str(p),explicit_begin=name=="explicit")
        seed=perform(c,"base01",False)
        before=observe(p)
        interrupted=perform(c,"note02",True)
        after=observe(p)
        assert before=={"revision":"base01","columns":["id","label"],
                        "rows":[(1,"assigned")],"integrity":"ok"}
        assert after["revision"]=="base01" and after["integrity"]=="ok"
        if name=="legacy":
            assert after["columns"]==["id","label","note"] and after["rows"]==[(1,"assigned",None)]
            assert interrupted["before_ddl_transaction"]==interrupted["after_ddl_transaction"]==False
        else:
            assert before==after
            assert interrupted["before_ddl_transaction"]==interrupted["after_ddl_transaction"]==True
        assert interrupted["after_dml_transaction"]==True
        result[name]={"baseline":seed,"before":before,"interrupted":interrupted,"readback":after}
        if name=="explicit":
            resumed=perform(c,"note02",False)
            stable=observe(p)
            assert stable=={"revision":"note02","columns":["id","label","note"],
                            "rows":[(1,"reconciled","reviewed")],"integrity":"ok"}
            result[name]["rerun"]={"execution":resumed,"readback":stable}
assert not Path(temp).exists()
print(json.dumps({"tool_versions":{"alembic":alembic_version,"sqlalchemy":sqlalchemy_version,"sqlite":sqlite3.sqlite_version},"rows_are_fictional":True,"independent_readback":"new read-only sqlite connection after writer closes","fixtures_cleaned":True,"cases":result},indent=2))

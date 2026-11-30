from pathlib import Path
from tempfile import TemporaryDirectory
from sqlalchemy import create_engine, inspect, Column, String
from alembic.runtime.migration import MigrationContext
from alembic.operations import Operations
import json
with TemporaryDirectory() as d:
    e=create_engine("sqlite:///"+str(Path(d)/"local.db"))
    with e.connect() as c:
        c.exec_driver_sql("PRAGMA foreign_keys=ON")
        c.exec_driver_sql("CREATE TABLE teams (id INTEGER PRIMARY KEY)")
        c.exec_driver_sql("CREATE TABLE seats (id INTEGER PRIMARY KEY, team_id INTEGER NOT NULL, label TEXT NOT NULL, CONSTRAINT fk_seat_team FOREIGN KEY (team_id) REFERENCES teams(id), CONSTRAINT uq_seat_label UNIQUE (team_id,label))")
        c.exec_driver_sql("INSERT INTO teams VALUES (1)")
        c.exec_driver_sql("INSERT INTO seats VALUES (1,1,'assigned')")
        c.commit()
        with c.begin():
            with Operations(MigrationContext.configure(c)).batch_alter_table("seats",recreate="always") as op:
                op.add_column(Column("note",String(40),nullable=True))
        i=inspect(c)
        assert [v["name"] for v in i.get_foreign_keys("seats")]==["fk_seat_team"]
        assert [v["name"] for v in i.get_unique_constraints("seats")]==["uq_seat_label"]
        assert c.exec_driver_sql("PRAGMA foreign_key_check").fetchall()==[]
        assert c.exec_driver_sql("PRAGMA foreign_keys").scalar()==1
        assert c.exec_driver_sql("SELECT id,team_id,label,note FROM seats").one()==(1,1,"assigned",None)
        print(json.dumps({"row_retained":True,"fk_retained":True,"unique_retained":True,"fk_check_clean":True,"foreign_keys_enabled":True,"recreate":"always"}))

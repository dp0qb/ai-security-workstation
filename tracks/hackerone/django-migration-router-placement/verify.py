import sqlite3,sys
from contextlib import closing
from pathlib import Path
import json
work=Path(sys.argv[1]).resolve()
result={}
for alias in ("default","intake"):
    with closing(sqlite3.connect((work/(alias+".sqlite3")).as_uri()+"?mode=ro",uri=True)) as r:
        owns=r.execute("select count(*) from sqlite_schema where name='placement_intake'").fetchone()[0]
        history=r.execute("select count(*) from django_migrations where app='placement' and name='0001_initial'").fetchone()[0]
        rows=r.execute("select label from placement_intake").fetchall() if owns else []
        result[alias]={"business_table":owns,"migration_rows":history,"business_rows":[i[0] for i in rows]}
assert result=={"default":{"business_table":0,"migration_rows":1,"business_rows":[]},"intake":{"business_table":1,"migration_rows":1,"business_rows":["owned-seed"]}}
print(json.dumps({"separate_process":True,"actual":result}))

"""Run actual migrate commands and witness business/schema state on both aliases."""
from contextlib import closing
from io import StringIO
from pathlib import Path
import json, sqlite3, sys, time
from django.conf import settings
work=Path(sys.argv[1]).resolve(); work.mkdir()
paths={alias:work/(alias+".sqlite3") for alias in ("default","intake")}
routes=[]
class Placement:
    def allow_migrate(self,db,app_label,model_name=None,**hints):
        if app_label!="placement": return None
        allow=db=="intake"
        routes.append({"alias":db,"model":model_name,"allow":allow})
        return allow
settings.configure(DATABASES={n:{"ENGINE":"django.db.backends.sqlite3","NAME":p} for n,p in paths.items()},
                   DATABASE_ROUTERS=[Placement()],INSTALLED_APPS=["placement"],DEFAULT_AUTO_FIELD="django.db.models.AutoField")
import django
django.setup()
from django.core.management import call_command
from django.db import connections
from placement.models import Intake
def read(alias):
    with closing(sqlite3.connect(paths[alias].as_uri()+"?mode=ro",uri=True)) as db:
        tables=[r[0] for r in db.execute("select name from sqlite_schema where type='table' order by name")]
        history=db.execute("select name from django_migrations where app='placement' order by name").fetchall()
        rows=[r[0] for r in db.execute("select label from placement_intake order by id")] if "placement_intake" in tables else None
    return dict(tables=tables,history=[r[0] for r in history],rows=rows)
start=time.perf_counter()
stdout={}
for alias in paths:
    buffer=StringIO()
    call_command("migrate","placement",database=alias,verbosity=1,interactive=False,stdout=buffer)
    stdout[alias]=buffer.getvalue()
setup={alias:read(alias) for alias in paths}
assert setup["default"]["history"]==setup["intake"]["history"]==["0001_initial"]
assert setup["default"]["rows"] is None and setup["intake"]["rows"]==[]
assert {tuple((x["alias"],x["allow"])) for x in routes if x["model"]=="intake"}=={("default",False),("intake",True)}
obj=Intake.objects.using("intake").create(label="owned-seed")
assert obj.pk and list(Intake.objects.using("intake").values_list("label",flat=True))==["owned-seed"]
connections.close_all()
actual={alias:read(alias) for alias in paths}
assert actual["default"]==setup["default"] and actual["intake"]["rows"]==["owned-seed"]
print(json.dumps(dict(django=django.get_version(),sqlite=sqlite3.sqlite_version,stdout=stdout,routes=routes,setup=setup,final=actual,elapsed_seconds=round(time.perf_counter()-start,6)),indent=2))

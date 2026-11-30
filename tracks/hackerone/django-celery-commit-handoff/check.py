"""Owned workflow: verify a business commit is visible before real local task handling."""
from contextlib import closing
import functools,json,sqlite3,sys,threading,time
from pathlib import Path
import celery
from celery import Celery
from celery.contrib.django.task import DjangoTask
from celery.contrib.testing.worker import start_worker
from celery.signals import after_task_publish
from django.conf import settings
root=Path(sys.argv[1]).resolve(); root.mkdir()
dbs={alias:root/(alias+".sqlite3") for alias in ("default","business")}
settings.configure(DATABASES={a:{"ENGINE":"django.db.backends.sqlite3","NAME":p} for a,p in dbs.items()},INSTALLED_APPS=[])
import django
django.setup()
from django.db import connections,models,transaction
class Order(models.Model):
    key=models.CharField(max_length=48,primary_key=True)
    class Meta:
        app_label="owned"
        db_table="owned_orders"
class Receipt(models.Model):
    key=models.CharField(max_length=48,primary_key=True)
    class Meta:
        app_label="owned"
        db_table="owned_receipts"
for alias in dbs:
    with connections[alias].schema_editor() as editor:
        editor.create_model(Order); editor.create_model(Receipt)

def read(alias,table):
    assert table in ("owned_orders","owned_receipts")
    with closing(sqlite3.connect(dbs[alias].as_uri()+"?mode=ro",uri=True)) as c:
        return [a[0] for a in c.execute("SELECT key FROM "+table+" ORDER BY key")]
pubs=[]
def published(sender=None,headers=None,body=None,**kwargs):
    if sender=="owned.process":
        assert body[0] and headers and headers["id"]
        alias,key=body[0]
        pubs.append({"alias":alias,"key":key,"id":headers["id"],"visible_at_publish":key in read(alias,"owned_orders")})
after_task_publish.connect(published,weak=False)
app=Celery("owned_handoff",broker="memory://",backend="cache+memory://")
app.conf.update(task_always_eager=False,task_serializer="json",accept_content=["json"],result_serializer="json")
@app.task(base=DjangoTask,name="owned.process")
def work(alias,key):
    with closing(sqlite3.connect(dbs[alias].as_uri()+"?mode=ro",uri=True)) as c:
        visible=c.execute("SELECT count(*) FROM owned_orders WHERE key=?",(key,)).fetchone()[0]==1
    assert visible
    with transaction.atomic(using=alias):
        Receipt.objects.using(alias).create(key=key)
    connections[alias].close()
    return {"alias":alias,"key":key,"saw_commit":visible,"worker_thread":threading.get_ident()}
start=time.perf_counter()
commits=[]
with start_worker(app,perform_ping_check=False,pool="solo"):
    for alias,key in (("default","default-commit"),("business","explicit-commit")):
        n=len(pubs)
        with transaction.atomic(using=alias):
            Order.objects.using(alias).create(key=key)
            if alias=="default":
                assert work.delay_on_commit(alias,key) is None
            else:
                assert transaction.on_commit(functools.partial(work.delay,alias,key),using=alias) is None
            assert key not in read(alias,"owned_orders") and len(pubs)==n
        assert len(pubs)==n+1 and pubs[-1]["visible_at_publish"]
        seen=app.AsyncResult(pubs[-1]["id"]).get(timeout=6)
        assert seen["key"]==key and seen["alias"]==alias and seen["saw_commit"]
        assert seen["worker_thread"]!=threading.get_ident()
        assert key in read(alias,"owned_receipts")
        commits.append({"proof":seen,"received_actual_task_result":True})
    n=len(pubs)
    with transaction.atomic(using="business"):
        Order.objects.using("business").create(key="explicit-rollback")
        transaction.on_commit(functools.partial(work.delay,"business","explicit-rollback"),using="business")
        assert len(pubs)==n
        transaction.set_rollback(True,using="business")
    assert len(pubs)==n and "explicit-rollback" not in read("business","owned_orders")
    assert "explicit-rollback" not in read("business","owned_receipts")
connections.close_all()
persist={a:{"orders":read(a,"owned_orders"),"receipts":read(a,"owned_receipts")} for a in dbs}
assert persist=={"default":{"orders":["default-commit"],"receipts":["default-commit"]},"business":{"orders":["explicit-commit"],"receipts":["explicit-commit"]}}
print(json.dumps({"django":django.get_version(),"celery":celery.__version__,"sqlite":sqlite3.sqlite_version,"worker":"solo in separate thread, same process","broker":"memory://","result_backend":"cache+memory://","publish":pubs,"commits":commits,"rollback_publications":len(pubs)-n,"persist":persist,"elapsed_seconds":round(time.perf_counter()-start,6)},indent=2))

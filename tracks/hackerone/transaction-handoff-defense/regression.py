"""Owned offline Django workflow: actual ORM, request stack and Celery worker."""
import json, os, pathlib, sqlite3, subprocess, sys, tempfile, time
from django.conf import settings

ROOT = pathlib.Path(os.environ.get("OWNED_DB_DIR", ".")).resolve()
settings.configure(
    SECRET_KEY="fixture-only-not-a-deployment-key",
    DEBUG=False, ALLOWED_HOSTS=["testserver"], ROOT_URLCONF=__name__,
    INSTALLED_APPS=["django.contrib.contenttypes", "django.contrib.auth"],
    MIDDLEWARE=["django.contrib.sessions.middleware.SessionMiddleware",
                "django.contrib.auth.middleware.AuthenticationMiddleware"],
    SESSION_ENGINE="django.contrib.sessions.backends.signed_cookies",
    DATABASES={"default":{"ENGINE":"django.db.backends.sqlite3","NAME":ROOT/"records.sqlite"}},
    USE_TZ=True,
)
import django
django.setup()
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import connection, models, transaction
from django.http import JsonResponse
from django.urls import path
from django.views.decorators.http import require_POST
from celery import Celery
from celery.exceptions import OperationalError
from celery.contrib.django.task import DjangoTask
from kombu.exceptions import ChannelError

app=Celery("ownedworkflow",broker="filesystem://")
app.conf.update(broker_transport_options={
    "data_folder_in":str(ROOT/"queue"),"data_folder_out":str(ROOT/"queue"),
    "control_folder":str(ROOT/"control"),"polling_interval":0.05},
    task_serializer="json",accept_content=["json"],task_ignore_result=True,
    worker_prefetch_multiplier=1, worker_enable_remote_control=False)

class Publication(models.Model):
    slug=models.CharField(max_length=40,unique=True)
    state=models.CharField(max_length=12,default="pending")
    class Meta: app_label="owned"

class Pending(models.Model):
    publication=models.OneToOneField(Publication,on_delete=models.CASCADE)
    class Meta: app_label="owned"

class Receipt(models.Model):
    publication=models.OneToOneField(Publication,on_delete=models.CASCADE)
    class Meta: app_label="owned"

class Attempt(models.Model):
    publication=models.ForeignKey(Publication,on_delete=models.CASCADE)
    changed=models.BooleanField()
    class Meta: app_label="owned"

@app.task(name="owned.publication",base=DjangoTask)
def publish(pk):
    with transaction.atomic():
        changed=Publication.objects.filter(pk=pk,state="pending").update(state="published")
        if changed:
            Receipt.objects.create(publication_id=pk)
        Pending.objects.filter(publication_id=pk).delete()
        Attempt.objects.create(publication_id=pk,changed=bool(changed))

class RollbackFixture(Exception): pass

def schedule(slug, stop=False):
    with transaction.atomic():
        item=Publication.objects.create(slug=slug)
        Pending.objects.create(publication=item)
        publish.apply_async_on_commit(args=(item.pk,),retry=False)
        if stop:
            raise RollbackFixture
    return item.pk

@require_POST
def request_publication(request, slug):
    if not request.user.is_staff:
        return JsonResponse({"state":"denied"},status=403)
    try:
        schedule(slug)
    except (OperationalError,ChannelError) as exc:
        chain = []
        while exc is not None:
            chain.append(type(exc).__name__)
            exc = exc.__cause__
        transport_errors.append(chain)
        # The intent is already durable; a replay worker can finish it.
        return JsonResponse({"state":"queued-for-recovery"},status=202)
    return JsonResponse({"state":"queued"},status=202)

transport_errors=[]
urlpatterns=[path("publish/<slug:slug>/",request_publication)]

def wire_count():
    return len(list((ROOT/"queue").glob("*.msg")))

def read_state(slug):
    obj=Publication.objects.get(slug=slug)
    return {"state":obj.state,"intents":Pending.objects.filter(publication=obj).count(),
            "receipts":Receipt.objects.filter(publication=obj).count(),
            "deliveries":Attempt.objects.filter(publication=obj).count()}

def recover():
    ids=list(Pending.objects.order_by("pk").values_list("publication_id",flat=True))
    for pk in ids:
        publish.apply_async(args=(pk,),retry=False)
    return len(ids)

def run_worker():
    app.worker_main(["worker","--pool=solo","-l","WARNING","--without-gossip",
                     "--without-mingle","--without-heartbeat","--hostname=offline-workflow@local"])

def work_until(predicate):
    connection.close()
    path=ROOT/"worker.log"
    with path.open("wb") as log:
        worker=subprocess.Popen([sys.executable,__file__,"worker"],stdout=log,stderr=log,cwd=ROOT)
        try:
            deadline=time.monotonic()+12
            while not predicate(path.read_text()):
                if worker.poll() is not None or time.monotonic()>deadline:
                    raise RuntimeError(path.read_text())
                time.sleep(.08)
        finally:
            worker.terminate()
            try: exit_code=worker.wait(9)
            except subprocess.TimeoutExpired:
                worker.kill();worker.wait();raise
    assert exit_code==0
    return exit_code,path.read_text()

def exercise():
    from django.test import Client
    import celery, kombu
    began=time.monotonic()
    (ROOT/"queue").mkdir()
    (ROOT/"control").mkdir()
    call_command("migrate",verbosity=0)
    with connection.schema_editor() as schema:
        for model in (Publication,Pending,Receipt,Attempt):
            schema.create_model(model)
    plain=Client()
    regular=Client()
    regular.force_login(get_user_model().objects.create_user("regular-fixture"))
    regular_response=regular.post("/publish/regular-denied/")
    assert regular_response.status_code==403 and not Publication.objects.exists() and wire_count()==0
    staff=Client()
    staff.force_login(get_user_model().objects.create_user("fixture",is_staff=True))
    denied=plain.post("/publish/denied/")
    assert denied.status_code==403 and not Publication.objects.exists() and wire_count()==0
    with transaction.atomic():
        normal=staff.post("/publish/normal/")
        assert normal.status_code==202 and normal.json()=={"state":"queued"} and wire_count()==0
        assert read_state("normal")==dict(state="pending",intents=1,receipts=0,deliveries=0)
        with sqlite3.connect(ROOT/"records.sqlite") as other:
            assert other.execute("SELECT count(*) FROM owned_publication").fetchone()[0]==0
        try:
            schedule("rolled-back",True)
        except RollbackFixture:
            pass
        assert not Publication.objects.filter(slug="rolled-back").exists() and wire_count()==0
    assert wire_count()==1
    try:
        schedule("outer-rollback",True)
    except RollbackFixture:
        pass
    assert wire_count()==1 and not Publication.objects.filter(slug="outer-rollback").exists()
    # Fault only against the owned transport path; database stays available.
    queue=ROOT/"queue"
    queue.rename(ROOT/"parked")
    try:
        fault=staff.post("/publish/recover/")
        assert fault.status_code==202 and fault.json()=={"state":"queued-for-recovery"}
        assert len(transport_errors)==1 and transport_errors[0][-2:]==["ChannelError","FileNotFoundError"], transport_errors
        assert read_state("recover")==dict(state="pending",intents=1,receipts=0,deliveries=0)
    finally:
        (ROOT/"parked").rename(queue)
    # Reconciliation deliberately repeats an already published intent to model
    # routine retry; the business effect, not the number of deliveries, is unique.
    assert recover()==2 and wire_count()==3
    worker_exit, _ = work_until(lambda log: Attempt.objects.count()==3)
    assert read_state("normal")==dict(state="published",intents=0,receipts=1,deliveries=2)
    assert read_state("recover")==dict(state="published",intents=0,receipts=1,deliveries=1)
    assert recover()==0 and wire_count()==0 and Receipt.objects.count()==2
    assert Attempt.objects.filter(changed=False).count()==1
    # A real database constraint failure inside the worker transaction, after its
    # state update but before the receipt; run the next worker after removing it.
    worker_fixture=staff.post("/publish/worker-recover/")
    assert worker_fixture.status_code==202 and wire_count()==1
    with connection.cursor() as cur:
        cur.execute("CREATE TRIGGER fixture_receipt_failure BEFORE INSERT ON owned_receipt "
                    "BEGIN SELECT RAISE(ABORT, 'fixture receipt failure'); END")
    failure_exit, failure_log = work_until(lambda log: wire_count()==0 and "fixture receipt failure" in log)
    failed_worker_state=read_state("worker-recover")
    assert failed_worker_state==dict(state="pending",intents=1,receipts=0,deliveries=0)
    assert "IntegrityError" in failure_log
    with connection.cursor() as cur:
        cur.execute("DROP TRIGGER fixture_receipt_failure")
    assert recover()==1 and wire_count()==1
    restarted_exit,_=work_until(lambda log: read_state("worker-recover")["state"]=="published")
    assert read_state("worker-recover")==dict(state="published",intents=0,receipts=1,deliveries=1)
    assert recover()==0 and wire_count()==0 and Receipt.objects.count()==3
    assert set(Publication.objects.values_list("slug",flat=True))=={"normal","recover","worker-recover"}
    print(json.dumps(dict(versions=dict(django=django.__version__,celery=celery.__version__,
            kombu=kombu.__version__,sqlite=sqlite3.sqlite_version),denied_http=403,nonstaff_http=403,normal_http=202,
            failed_publish_http=202,queued_before_commit=0,external_sqlite_reader_before_commit=0,
            queued_after_commit=1,savepoint_cancelled=True,outer_rollback_cancelled=True,
            pending_after_publish_error=1,transport_error_chain=transport_errors,queued_before_worker=3,normal=read_state("normal"),
            recovery=read_state("recover"),queue_after=0,intents_after=0,worker_exit=worker_exit,
            worker_transaction_failed_with="IntegrityError",failed_worker_state=failed_worker_state,
            worker_restart_state=read_state("worker-recover"),failure_worker_exit=failure_exit,
            restarted_worker_exit=restarted_exit,
            seconds=round(time.monotonic()-began,3)),indent=2))

if __name__=="__main__":
    assert __debug__, "Assertions must remain enabled"
    if len(sys.argv)>1 and sys.argv[1]=="worker":
        run_worker()
    elif len(sys.argv)>1 and sys.argv[1]=="run":
        exercise()
    else:
        with tempfile.TemporaryDirectory(prefix="owned-django-celery-") as d:
            result=subprocess.run([sys.executable,str(pathlib.Path(__file__).resolve()),"run"],
                                  env={**os.environ,"OWNED_DB_DIR":d},check=True)
        assert not pathlib.Path(d).exists()
        print("workspace_removed=true")

"""Owned synthetic Django document retirement: durable intent + local file cleanup."""
import hashlib
import http
import json
import os
from pathlib import Path
import socket
import sys

if not __debug__ or len(sys.argv) != 3:
    raise SystemExit(44)
root = Path(sys.argv[1]).resolve(strict=True)
if root.parent != Path("/tmp") or not root.name.startswith("django-retire-run."):
    raise SystemExit(45)
mode = sys.argv[2]
db_file = root / "docs.sqlite3"
media = root / "media"
hash_bytes = lambda b: hashlib.sha256(b).hexdigest()
fixtures = {
    "retire-me.txt": b"synthetic record for ordinary retirement\n",
    "neighbor.txt": b"independent synthetic control record\n",
}

def check(ok, label):
    if not ok:
        raise RuntimeError(label)

def audit(event, _):
    if event.startswith("socket.") or event in {"os.system", "os.exec", "os.posix_spawn", "subprocess.Popen"}:
        raise RuntimeError("fixture network and children disabled")

sys.addaudithook(audit)
try:
    socket.socket()
except RuntimeError as e:
    check(str(e) == "fixture network and children disabled", "guard wrong")
else:
    raise RuntimeError("guard not active")

from django.conf import settings
settings.configure(SECRET_KEY="fictional-local-test-only-key", INSTALLED_APPS=[], ROOT_URLCONF=__name__,
                   ALLOWED_HOSTS=["testserver"], DATABASES={"default":{"ENGINE":"django.db.backends.sqlite3",
                                                                       "NAME":str(db_file)}},
                   MIDDLEWARE=[], DEFAULT_AUTO_FIELD="django.db.models.AutoField")
import django
django.setup()
from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage
from django.db import connection, models, transaction
from django.http import JsonResponse
from django.test import Client
from django.urls import path
from django.views.decorators.http import require_POST

storage = FileSystemStorage(location=media, file_permissions_mode=0o600, directory_permissions_mode=0o700)

class Document(models.Model):
    file_name = models.CharField(max_length=80, unique=True)
    retired = models.BooleanField(default=False)
    class Meta:
        app_label = "retirement"
        db_table = "document"

class DeleteIntent(models.Model):
    doc = models.OneToOneField(Document, on_delete=models.PROTECT)
    done = models.BooleanField(default=False)
    class Meta:
        app_label = "retirement"
        db_table = "delete_intent"

class FixtureAbort(RuntimeError):
    pass

@require_POST
def retire(request):
    try:
        with transaction.atomic():
            doc = Document.objects.get(file_name="retire-me.txt")
            doc.retired = True
            doc.save(update_fields=["retired"])
            _, added = DeleteIntent.objects.get_or_create(doc=doc)
            if mode == "request_abort":
                raise FixtureAbort()  # process-selected, not from HTTP input
    except FixtureAbort:
        return JsonResponse({"retired": False}, status=http.HTTPStatus.CONFLICT)
    return JsonResponse({"accepted": True, "new_intent": added}, status=http.HTTPStatus.ACCEPTED)

urlpatterns = [path("local-fixture/retire/", retire)]

out = {"phase":mode,"pid":os.getpid(),"django":django.get_version()}
if mode == "seed":
    with connection.schema_editor() as editor:
        editor.create_model(Document)
        editor.create_model(DeleteIntent)
    for label,payload in fixtures.items():
        observed = storage.save(label,ContentFile(payload))
        check(observed == label,"fixture name")
        Document.objects.create(file_name=observed)
    out["seeded_documents"] = Document.objects.count()
elif mode.startswith("request_"):
    r = Client().post("/local-fixture/retire/")
    out.update(status=r.status_code, response=r.json())
elif mode.startswith("worker_"):
    entry = DeleteIntent.objects.select_related("doc").get()
    check(entry.doc.retired and entry.doc.file_name == "retire-me.txt", "intent scope")
    out["initial_done"]=entry.done
    out["file_existed_before"]=storage.exists(entry.doc.file_name)
    if entry.done:
        out["handled"]="skip_completed"
    else:
        storage.delete(entry.doc.file_name)
        out["file_exists_after"]=storage.exists(entry.doc.file_name)
        check(not out["file_exists_after"],"delete failed")
        if mode == "worker_interrupt":
            out["handled"]="stopped_before_receipt"
            print(json.dumps(out,sort_keys=True),flush=True)
            os._exit(72)
        with transaction.atomic():
            updated=DeleteIntent.objects.filter(pk=entry.pk,done=False).update(done=True)
        check(updated==1,"one receipt expected")
        out["handled"]="receipt_committed"
elif mode == "observe":
    with connection.cursor() as c:
        c.execute("PRAGMA query_only=ON")
        c.execute("PRAGMA query_only")
        check(c.fetchone()[0]==1,"observation must be read-only")
    out["docs"]={d.file_name:d.retired for d in Document.objects.all()}
    out["intents"]=list(DeleteIntent.objects.order_by("pk").values_list("doc__file_name","done"))
    out["files"]={}
    for name in fixtures:
        if storage.exists(name):
            with storage.open(name,"rb") as f:
                out["files"][name]=hash_bytes(f.read())
        else:
            out["files"][name]=None
    out["independent_read_only"]=True
else:
    raise SystemExit(46)
connection.close()
print(json.dumps(out,sort_keys=True),flush=True)

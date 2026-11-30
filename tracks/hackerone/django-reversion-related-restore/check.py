import json, sys, time
from pathlib import Path
from django.conf import settings
p=Path(sys.argv[1]).resolve()
settings.configure(
    SECRET_KEY="local-fixture-only", USE_TZ=True, DEFAULT_AUTO_FIELD="django.db.models.AutoField",
    ROOT_URLCONF=__name__, INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes","reversion","ledger"],
    DATABASES={"default":{"ENGINE":"django.db.backends.sqlite3","NAME":p}},
)
import django
django.setup()
import reversion
from django.core.management import call_command
from django.db import connections
from ledger.models import Sheet, Line
from reversion.models import Revision
call_command("migrate", interactive=False, verbosity=0, run_syncdb=True)
reversion.register(Sheet, follow=("entries",)); reversion.register(Line)
with reversion.create_revision():
    owned=Sheet.objects.create(name="Original Sheet")
    old=Line.objects.create(sheet=owned,name="Original Line")
revision=Revision.objects.get()
recorded=sorted((v.content_type.model,v.object_id) for v in revision.version_set.all())
assert recorded==[("line",str(old.pk)),("sheet",str(owned.pk))]
other=Sheet.objects.create(name="Other Sheet")
outside=Line.objects.create(sheet=other,name="Outside Line")
late=Line.objects.create(sheet=owned,name="Late Line")
def mutate():
    Sheet.objects.filter(pk=owned.pk).update(name="Updated Sheet")
    Line.objects.filter(pk=old.pk).update(name="Updated Line")
def snapshot():
    return {"sheets":list(Sheet.objects.order_by("pk").values_list("id","name")),
            "lines":list(Line.objects.order_by("pk").values_list("id","sheet_id","name")),
            "revisions":Revision.objects.count()}
t=time.perf_counter()
mutate()
before=snapshot()
assert before["sheets"]==[(owned.pk,"Updated Sheet"),(other.pk,"Other Sheet")]
revision.revert()
normal=snapshot()
assert normal=={"sheets":[(owned.pk,"Original Sheet"),(other.pk,"Other Sheet")],
                "lines":[(old.pk,owned.pk,"Original Line"),(outside.pk,other.pk,"Outside Line"),(late.pk,owned.pk,"Late Line")],"revisions":1}
mutate()
revision.revert(delete=True)
explicit=snapshot()
assert explicit["sheets"]==normal["sheets"] and explicit["lines"]==normal["lines"][:2] and explicit["revisions"]==1
connections.close_all()
print(json.dumps({"recorded":recorded,"before":before,"default_restore":normal,"explicit_restore":explicit,"elapsed_seconds":round(time.perf_counter()-t,6)},indent=2))

"""Verify the real upstream example Book admin in a bounded SQLite/CSV scope."""
import json,sqlite3,sys,time
from contextlib import closing
from pathlib import Path
from django.conf import settings
root=Path(sys.argv[1]).resolve(); root.mkdir()
db=root/"owned.sqlite3"
settings.configure(SECRET_KEY="owned-isolated-fixture-marker",ALLOWED_HOSTS=["testserver"],
    ROOT_URLCONF=__name__,SITE_ID=1,DEBUG=False,STATIC_URL="/static/",
    DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
    DATABASES={"default":{"ENGINE":"django.db.backends.sqlite3","NAME":db}},
    INSTALLED_APPS=["django.contrib.admin","django.contrib.auth","django.contrib.contenttypes",
                 "django.contrib.sessions","django.contrib.messages","django.contrib.sites","import_export","core"],
    MIDDLEWARE=["django.contrib.sessions.middleware.SessionMiddleware",
                "django.contrib.auth.middleware.AuthenticationMiddleware",
                "django.contrib.messages.middleware.MessageMiddleware"],
    TEMPLATES=[{"BACKEND":"django.template.backends.django.DjangoTemplates","APP_DIRS":True,
                "OPTIONS":{"context_processors":["django.template.context_processors.request",
                   "django.contrib.auth.context_processors.auth","django.contrib.messages.context_processors.messages"]}}],
    IMPORT_EXPORT_USE_TRANSACTIONS=True,
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
    USE_TZ=True)
import django
django.setup()
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connections
from django.test import Client
from django.test.utils import setup_test_environment
from django.urls import path
from core.admin import BookAdmin, BookResource
from core.models import Book
from import_export.formats.base_formats import CSV

urlpatterns=[path("admin/",admin.site.urls)]
setup_test_environment()
call_command("migrate",verbosity=0,interactive=False,run_syncdb=True)
u=get_user_model().objects.create_user(username="owned-admin",password=None,is_staff=True,is_superuser=True)
client=Client()
client.force_login(u)
app=admin.site._registry[Book]
assert type(app) is BookAdmin
formats=app.get_import_formats()
csv_index=next(i for i,x in enumerate(formats) if x is CSV)
def rows():
    with closing(sqlite3.connect(db.as_uri()+"?mode=ro",uri=True)) as c:
        return c.execute("select name,published from core_book order by name").fetchall()

def upload(data):
    return client.post("/admin/core/book/import/",{"format":str(csv_index),"resource":"0",
        "import_file":SimpleUploadedFile("owned.csv",data.encode(),content_type="text/csv")})
start=time.perf_counter()
view=client.get("/admin/core/book/import/")
assert view.status_code==200
resource=app.get_import_resource_classes(view.wsgi_request)[0]
assert resource is BookResource
assert rows()==[]
preview=upload("id,name,published\n,Owned One,2026-01-01\n,Owned Two,2026-01-02\n")
assert preview.status_code==200 and preview.context and "confirm_form" in preview.context
assert not preview.context["result"].has_errors() and not preview.context["result"].has_validation_errors()
after_preview=rows(); assert after_preview==[]
confirmation=client.post("/admin/core/book/process_import/",preview.context["confirm_form"].initial)
assert confirmation.status_code==302
after_confirm=rows()
assert after_confirm==[("Owned One","2026-01-01"),("Owned Two","2026-01-02")]
invalid=upload("id,name,published\n,Would Not Persist,2026-01-03\n,Invalid Date Control,not-a-date\n")
assert invalid.status_code==200 and invalid.context and invalid.context["result"].has_validation_errors()
assert invalid.context.get("confirm_form") is None
after_invalid=rows(); assert after_invalid==after_confirm
connections.close_all()
print(json.dumps(dict(django=django.get_version(),sqlite=sqlite3.sqlite_version,
                     registered_admin=type(app).__name__,resource=resource.__name__,
                     response_codes=[view.status_code,preview.status_code,confirmation.status_code,invalid.status_code],
                     after_preview=after_preview,after_confirmation=after_confirm,after_invalid_preview=after_invalid,
                     invalid_preview_error=True,invalid_confirmation_offered=False,elapsed_seconds=round(time.perf_counter()-start,6)),indent=2))

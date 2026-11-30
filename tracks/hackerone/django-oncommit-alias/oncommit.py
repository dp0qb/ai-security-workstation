import json
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import django
from django.conf import settings

class FixtureStop(RuntimeError):
    pass

with TemporaryDirectory() as root:
    names=["default","work"]
    files={k:Path(root)/(k+".sqlite") for k in names}
    settings.configure(INSTALLED_APPS=[],DATABASES={k:{"ENGINE":"django.db.backends.sqlite3","NAME":str(v)} for k,v in files.items()})
    django.setup()
    from django.db import models, connections, transaction

    class Item(models.Model):
        label=models.CharField(max_length=32)
        class Meta:
            app_label="owned_app"

    for name in names:
        with connections[name].schema_editor() as s:
            s.create_model(Item)

    def read(alias):
        with closing(sqlite3.connect(files[alias].as_uri()+"?mode=ro", uri=True)) as conn:
            rows=conn.execute("SELECT label FROM owned_app_item ORDER BY id").fetchall()
        return [r[0] for r in rows]

    events=[]
    def callback(mark, observed_alias):
        events.append({"marker":mark,"db_rows":read(observed_alias)})

    with transaction.atomic(using="work"):
        Item.objects.using("work").create(label="one")
        transaction.on_commit(lambda:callback("omitted","work"))
        transaction.on_commit(lambda:callback("explicit","work"),using="work")
        assert events==[{"marker":"omitted","db_rows":[]}]
    assert events==[{"marker":"omitted","db_rows":[]},{"marker":"explicit","db_rows":["one"]}]
    first=list(events)
    events.clear()

    try:
        with transaction.atomic(using="default"):
            Item.objects.using("default").create(label="outer")
            transaction.on_commit(lambda:callback("default_outer","default"))
            with transaction.atomic(using="work"):
                Item.objects.using("work").create(label="inner")
                transaction.on_commit(lambda:callback("work_inner","work"),using="work")
                assert not events
            assert events==[{"marker":"work_inner","db_rows":["one","inner"]}]
            raise FixtureStop("rollback default")
    except FixtureStop:
        pass
    assert read("default")==[] and read("work")==["one","inner"]
    second=list(events)
    events.clear()

    try:
        with transaction.atomic(using="work"):
            Item.objects.using("work").create(label="discarded")
            transaction.on_commit(lambda:callback("work_rollback","work"),using="work")
            raise FixtureStop("rollback work")
    except FixtureStop:
        pass
    assert not events and read("work")==["one","inner"]
    receipt={"django":django.get_version(),"sqlite":sqlite3.sqlite_version,
             "omitted_and_explicit":first,"commit_secondary_rollback_default":second,
             "work_rollback_callback_count":len(events),
             "rows_after":{"work":read("work"),"default":read("default")}}
    connections.close_all()
assert not Path(root).exists()
receipt["cleanup"]=True
print(json.dumps(receipt,indent=2))

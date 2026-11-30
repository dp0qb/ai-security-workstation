"""Owned transaction-phase fixture; no socket or externally sourced input."""
import json, sqlite3, sys, time
from pathlib import Path
from contextlib import closing
from django.conf import settings
root=Path(sys.argv[1]); root.mkdir()
db=root/"owned.sqlite3"
settings.configure(SECRET_KEY="public-fixture-marker",ROOT_URLCONF=__name__,ALLOWED_HOSTS=["testserver"],DATABASES={"default":{"ENGINE":"django.db.backends.sqlite3","NAME":db,"ATOMIC_REQUESTS":True}},MIDDLEWARE=[__name__+".Observe"])
import django
django.setup()
from django.db import connection,transaction
from django.http import StreamingHttpResponse
from django.test import Client
from django.urls import path
events=[]
def independent():
    with closing(sqlite3.connect(db.as_uri()+"?mode=ro",uri=True)) as r:
        return [row[0] for row in r.execute("select event from witness order by rowid")]
def note(label):
    events.append({"phase":label,"atomic":connection.in_atomic_block,"autocommit":connection.get_autocommit(),"visible":independent()})
def insert(label):
    with connection.cursor() as c:
        c.execute("insert into witness values (%s)",[label])
class Observe:
    def __init__(self,next_handler): self.next_handler=next_handler
    def __call__(self,request):
        note("middleware_enter")
        answer=self.next_handler(request)
        note("middleware_leave")
        return answer
def stream(request):
    insert("accepted_view")
    note("view_after_insert")
    transaction.on_commit(lambda:note("view_commit"))
    def generate():
        note("generator_enter")
        yield b"owned-report"
        note("generator_end")
    return StreamingHttpResponse(generate(),content_type="text/plain")
def rejected(request):
    insert("rolled_back")
    note("failing_view_after_insert")
    transaction.on_commit(lambda:note("unexpected_callback"))
    raise RuntimeError("fixture rollback")
urlpatterns=[path("stream/",stream),path("rollback/",rejected)]
with connection.cursor() as cur: cur.execute("create table witness (event text not null)")
start=time.perf_counter()
client=Client()
response=client.get("/stream/")
note("client_before_iteration")
assert response.status_code==200 and response.streaming
assert [e["phase"] for e in events]==["middleware_enter","view_after_insert","view_commit","middleware_leave","client_before_iteration"]
assert independent()==["accepted_view"]
body=b"".join(response.streaming_content); response.close()
assert body==b"owned-report"
assert events[-2]["phase"]=="generator_enter" and events[-1]["phase"]=="generator_end"
assert all(not e["atomic"] and e["autocommit"] for e in events if e["phase"]!="view_after_insert")
assert events[1]=={"phase":"view_after_insert","atomic":True,"autocommit":False,"visible":[]}
assert all(e["visible"]==["accepted_view"] for e in events[2:])
expected_error=False
try: client.get("/rollback/")
except RuntimeError as exc:
    expected_error=str(exc)=="fixture rollback"
assert expected_error and events[-2]["phase"]=="failing_view_after_insert" and events[-2]["atomic"]
assert not any(e["phase"]=="unexpected_callback" for e in events)
connection.close()
assert independent()==["accepted_view"]
print(json.dumps({"django":django.get_version(),"sqlite":sqlite3.sqlite_version,"stream_status":response.status_code,"stream_body":body.decode(),"events":events,"expected_view_exception":expected_error,"persisted":independent(),"elapsed_seconds":round(time.perf_counter()-start,6)},ensure_ascii=False,indent=2))

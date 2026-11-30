import json, sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from celery import Celery
from celery.contrib.testing.worker import start_worker
with TemporaryDirectory() as td:
    root=Path(td)
    db=root/"business.sqlite"
    with sqlite3.connect(db) as c:
        c.execute("CREATE TABLE receipts (business_key TEXT PRIMARY KEY)")
    app=Celery("receipt_controls",broker="memory://",backend="db+sqlite:///"+str(root/"results.sqlite"))
    app.conf.update(task_acks_late=True,task_serializer="json",accept_content=["json"])
    @app.task
    def apply_receipt(key):
        with sqlite3.connect(db) as c:
            changed=c.execute("INSERT OR IGNORE INTO receipts VALUES (?)",(key,)).rowcount
        return changed
    with start_worker(app,perform_ping_check=False,pool="solo"):
        a=apply_receipt.delay("demo-order")
        assert a.get(timeout=15)==1 and a.successful()
        b=apply_receipt.delay("demo-order")
        assert b.get(timeout=15)==0 and b.successful()
        assert a.id!=b.id
    with sqlite3.connect(db) as c:
        count=c.execute("SELECT COUNT(*) FROM receipts").fetchone()[0]
    with sqlite3.connect(root/"results.sqlite") as c:
        stored=c.execute("SELECT count(*) FROM celery_taskmeta WHERE status='SUCCESS'").fetchone()[0]
    assert count==1 and stored==2
    print(json.dumps({"worker":"solo/eager false","broker":"memory://","result_backend":"real SQLite","business_db":"different SQLite","delivery_tasks":2,"business_receipts":count,"backend_success_rows":stored,"first_changed":1,"second_changed":0,"broker_ack_directly_observed":False}))

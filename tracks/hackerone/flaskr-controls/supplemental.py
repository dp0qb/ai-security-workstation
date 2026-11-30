from pathlib import Path
from tempfile import TemporaryDirectory
from flaskr import create_app
from flaskr.db import get_db, init_db
from werkzeug.security import check_password_hash
with TemporaryDirectory(prefix="flaskr-local-") as tmp:
    app=create_app({"TESTING":True,"DATABASE":str(Path(tmp)/"doc.sqlite")})
    with app.app_context():
        init_db()
    client=app.test_client()
    assert client.post("/auth/register",data={"username":"fixture-one","password":"fictional text"}).status_code==302
    with app.app_context():
        record=get_db().execute("SELECT id,password FROM user WHERE username=?",("fixture-one",)).fetchone()
        assert record["password"]!="fictional text" and check_password_hash(record["password"],"fictional text")
        author_id=record["id"]
    assert client.post("/auth/login",data={"username":"fixture-one","password":"fictional text"}).status_code==302
    assert client.post("/create",data={"title":"fixture article","body":"normal test"}).status_code==302
    with app.app_context():
        row=get_db().execute("SELECT author_id FROM post WHERE title=?",("fixture article",)).fetchone()
        assert row["author_id"]==author_id
    print("A4 password storage verified without printing any credentials")
    print("A5 persisted author equals authenticated fixture user")

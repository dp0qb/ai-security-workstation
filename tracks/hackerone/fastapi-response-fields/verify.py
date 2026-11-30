from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlmodel import Session, SQLModel
from tempfile import TemporaryDirectory
from pathlib import Path
from app.models import User, UserPublic, UsersPublic
import json
exact={"email","full_name","is_active","is_superuser","id","created_at"}
with TemporaryDirectory() as d:
    engine=create_engine("sqlite:///"+str(Path(d)/"case.db"))
    SQLModel.metadata.create_all(engine)
    with Session(engine) as s:
        u=User(email="person@example.com",full_name="Demo Reader",hashed_password="fictional value not a credential")
        s.add(u)
        s.commit()
        s.refresh(u)
        assert "hashed_password" in u.model_dump()
        app=FastAPI()
        @app.get("/me",response_model=UserPublic)
        def read_me():
            return u
        @app.get("/review-list",response_model=UsersPublic)
        def read_list():
            return {"data":[u],"count":1}
        with TestClient(app) as client:
            a=client.get("/me")
            b=client.get("/review-list")
            assert a.status_code==b.status_code==200
            item=a.json()
            lst=b.json()
            assert set(item)==exact and set(lst["data"][0])==exact and lst["count"]==1
            assert item==lst["data"][0] and item["id"]==str(u.id)
        print(json.dumps({"orm_field_present":True,"single_filtered":True,"list_filtered":True,"same_id_and_public_values":True,"keys":sorted(exact)}))

import asyncio
from contextlib import AsyncExitStack, asynccontextmanager
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from importlib.metadata import version
from starlette.routing import Router

class FixtureStop(RuntimeError):
    pass

def gone(conn):
    try:
        conn.execute("SELECT 1")
    except sqlite3.ProgrammingError:
        return True
    return False

async def run(tmp,mode):
    events=[]
    resources=[]
    @asynccontextmanager
    async def acquire(name):
        if name=="second" and mode=="startup_stop":
            events.append("second acquisition stopped")
            raise FixtureStop(mode)
        db=sqlite3.connect(tmp/(mode+"-"+name+".db"))
        resources.append(db)
        db.execute("CREATE TABLE receipt (done INTEGER)")
        db.execute("INSERT INTO receipt VALUES (1)")
        db.commit()
        events.append("opened "+name)
        try:
            yield db
        finally:
            db.close()
            events.append("closed "+name)
            if name=="second" and mode=="shutdown_stop":
                raise FixtureStop(mode)

    @asynccontextmanager
    async def owned_lifespan(app):
        async with AsyncExitStack() as sessions:
            first=await sessions.enter_async_context(acquire("first"))
            await sessions.enter_async_context(acquire("second"))
            assert first.execute("SELECT done FROM receipt").fetchone()==(1,)
            yield {"ready":True}

    scope={"type":"lifespan","asgi":{"version":"3.0","spec_version":"2.0"},"state":{}}
    incoming=iter(["lifespan.startup","lifespan.shutdown"])
    async def receive():
        return {"type":next(incoming)}
    async def send(msg):
        typ=msg["type"]
        events.append(typ)
        if typ=="lifespan.startup.complete":
            assert scope["state"]["ready"] and not any(gone(x) for x in resources)

    try:
        await Router(routes=[],lifespan=owned_lifespan)(scope,receive,send)
    except FixtureStop as e:
        assert mode==str(e)
        raised=True
    else:
        raised=False
    closed=[gone(x) for x in resources]
    assert all(closed)
    return {"events":events,"raised_fixture_stop":raised,"state_received":scope["state"],"verified_closed":closed}

with TemporaryDirectory() as tmp:
    d=Path(tmp)
    a,b,c=(asyncio.run(run(d,k)) for k in ("normal","startup_stop","shutdown_stop"))
    assert a=={"events":["opened first","opened second","lifespan.startup.complete","closed second","closed first","lifespan.shutdown.complete"],"raised_fixture_stop":False,"state_received":{"ready":True},"verified_closed":[True,True]}
    assert b=={"events":["opened first","second acquisition stopped","closed first","lifespan.startup.failed"],"raised_fixture_stop":True,"state_received":{},"verified_closed":[True]}
    assert c=={"events":["opened first","opened second","lifespan.startup.complete","closed second","closed first","lifespan.shutdown.failed"],"raised_fixture_stop":True,"state_received":{"ready":True},"verified_closed":[True,True]}
assert not Path(tmp).exists()
print(json.dumps({"fixed_starlette":version("starlette"),"sqlite":sqlite3.sqlite_version,"tests":{"normal":a,"startup_stop":b,"shutdown_stop":c},"cleanup":True,"network_listener":False},indent=2))

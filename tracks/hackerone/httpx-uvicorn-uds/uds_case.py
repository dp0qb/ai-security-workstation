import asyncio
from contextlib import asynccontextmanager
from importlib.metadata import version
import json
from pathlib import Path
import socket
from tempfile import TemporaryDirectory, TemporaryFile
import httpx
from starlette.applications import Starlette
from starlette.responses import StreamingResponse
from starlette.routing import Route
import uvicorn

async def verification(root):
    status={"starts":0,"stops":0}
    event_closed={k:asyncio.Event() for k in ("regular","early")}
    observed={}
    @asynccontextmanager
    async def lifespan(app):
        status["starts"]+=1
        yield
        status["stops"]+=1

    async def serve(request):
        mode=request.path_params["scenario"]
        async def chunks():
            f=TemporaryFile(dir=root)
            f.write(b"sample payload")
            f.seek(0)
            delivered=0
            try:
                first=f.read(6)
                delivered+=1
                yield first
                if mode=="early":
                    await asyncio.Event().wait()
                delivered+=1
                yield f.read()
            finally:
                f.close()
                observed[mode]={"closed_file":f.closed,"generated_chunks":delivered}
                event_closed[mode].set()
        return StreamingResponse(chunks(),media_type="application/octet-stream")

    sock=root/"owned.sock"
    app=Starlette(routes=[Route("/{scenario}",serve)],lifespan=lifespan)
    cfg=uvicorn.Config(app,uds=str(sock),lifespan="on",http="h11",loop="asyncio",access_log=False,
                       log_config=None,log_level="critical",timeout_graceful_shutdown=1)
    server=uvicorn.Server(cfg)
    runner=asyncio.create_task(server.serve())
    try:
        for _ in range(200):
            if server.started:
                break
            if runner.done():
                await runner
            await asyncio.sleep(0.01)
        assert server.started and sock.is_socket()
        families=[b.family for endpoint in server.servers for b in endpoint.sockets]
        assert families and set(families)=={socket.AF_UNIX}
        transport=httpx.AsyncHTTPTransport(uds=str(sock))
        async with httpx.AsyncClient(transport=transport,base_url="http://local-fixture.invalid",trust_env=False,timeout=2.0) as cli:
            async with cli.stream("GET","/regular") as response:
                complete=await response.aread()
                assert response.status_code==200 and complete==b"sample payload"
            await asyncio.wait_for(event_closed["regular"].wait(),2)
            async with cli.stream("GET","/early") as response:
                async for chunk in response.aiter_raw():
                    assert chunk==b"sample" and not event_closed["early"].is_set()
                    break
            await asyncio.wait_for(event_closed["early"].wait(),2)
        assert observed=={"regular":{"closed_file":True,"generated_chunks":2},"early":{"closed_file":True,"generated_chunks":1}}
    finally:
        server.should_exit=True
        await asyncio.wait_for(runner,4)
    assert status=={"starts":1,"stops":1}
    return {"socket_family":"AF_UNIX","tcp_listener":False,"true_http_server":True,
            "early_resource_closed_before_server_shutdown":True,"lifespan":status,"server_files":observed}

with TemporaryDirectory(prefix="owned-http-") as temp:
    r=asyncio.run(verification(Path(temp)))
assert not Path(temp).exists()
r.update({"versions":{n:version(n) for n in ("starlette","uvicorn","httpx","httpcore","h11")},"cleanup":True})
print(json.dumps(r,indent=2))

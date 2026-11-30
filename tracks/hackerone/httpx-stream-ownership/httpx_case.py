import asyncio
import json
import tempfile
from importlib.metadata import version
import httpx

class StopConsumer(RuntimeError):
    pass

class Source(httpx.AsyncByteStream):
    def __init__(self):
        self.file=tempfile.TemporaryFile()
        self.file.write(b"two ordinary chunks")
        self.file.seek(0)
        self.chunks=0
        self.close_calls=0

    async def __aiter__(self):
        while chunk:=self.file.read(6):
            self.chunks+=1
            yield chunk

    async def aclose(self):
        self.close_calls+=1
        self.file.close()

async def case(mode):
    owned=Source()
    async def serve(request):
        assert request.method=="GET" and request.url.host=="fixture.invalid"
        return httpx.Response(200,stream=owned)
    try:
        async with httpx.AsyncClient(transport=httpx.MockTransport(serve),trust_env=False) as cli:
            failed=False
            has_complete_payload=False
            explicit_second_close=False
            if mode=="manual":
                response=await cli.send(cli.build_request("GET","https://fixture.invalid/demo"),stream=True)
                try:
                    async for _ in response.aiter_raw():
                        assert not owned.file.closed
                        break
                finally:
                    await response.aclose()
                await response.aclose()
                explicit_second_close=True
            else:
                try:
                    async with cli.stream("GET","https://fixture.invalid/demo") as response:
                        payload=b""
                        async for c in response.aiter_raw():
                            payload+=c
                            if mode=="early":
                                assert not owned.file.closed
                                break
                            if mode=="exception":
                                assert not owned.file.closed
                                raise StopConsumer("local consumer stopped")
                        has_complete_payload=payload==b"two ordinary chunks"
                except StopConsumer:
                    failed=True
            assert owned.close_calls==1 and owned.file.closed and response.is_closed
            assert failed==(mode=="exception")
            assert has_complete_payload==(mode=="full")
            if mode!="full":
                assert owned.chunks==1
            return {"chunks":owned.chunks,"underlying_close_calls":owned.close_calls,"file_closed":owned.file.closed,"has_complete_payload":has_complete_payload,"fixture_exception":failed,"explicit_second_close":explicit_second_close}
    finally:
        if not owned.file.closed:
            owned.file.close()

async def suite():
    return {name:await case(name) for name in ("full","early","exception","manual")}
print(json.dumps({"httpx":version("httpx"),"mock_transport":True,"external_request":False,"tests":asyncio.run(suite())},indent=2))

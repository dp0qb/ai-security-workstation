"""Read one fixed normal request per app mode via WSGI over process stdio."""
import io
import json
import os
from pathlib import Path
from wsgiref.util import setup_testing_defaults

from app import create

def response(mode):
    envelope = {}
    env = {"wsgi.input":io.BytesIO(), "REQUEST_METHOD":"GET", "PATH_INFO":"/catalog"}
    setup_testing_defaults(env)

    def start(status, headers, exc_info=None):
        if envelope or exc_info is not None:
            raise RuntimeError("unexpected WSGI output")
        envelope.update(status=status, headers=dict(headers))

    body = b"".join(create(mode)(env,start))
    return envelope | {"body":json.loads(body)}

def main():
    # Run inside a fresh user, process and network namespace; fail closed here.
    assert __debug__ and os.getpid()==1
    assert [l.split(":",1)[0].strip() for l in Path("/proc/net/dev").read_text().splitlines()[2:]]==["lo"]
    assert not Path("/proc/net/route").read_text().splitlines()[1:]
    ipv6=[l for l in Path("/proc/net/ipv6_route").read_text().splitlines() if l.split()[-1]!="lo"]
    assert not ipv6
    print(json.dumps({"transport":"in-process WSGI", "listener":False,
                      "responses":{mode:response(mode) for mode in ("orchard","harbor")}},indent=2,sort_keys=True))

if __name__=="__main__":
    main()

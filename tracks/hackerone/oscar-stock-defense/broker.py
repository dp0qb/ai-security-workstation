"""Thin CLI transport wrapper; actual queue semantics are Redis Streams."""
import json
import os
from pathlib import Path
import subprocess

STREAM='fictional-stock-queue'
GROUP='owned-consumers'


def redis(command,*argv):
    executable=Path(os.environ['LAB_REDIS_CLI'])
    assert executable.name=='redis-cli' and executable.is_absolute()
    port=int(os.environ['LAB_REDIS_PORT'])
    assert 1024<port<65536
    result=subprocess.run([str(executable),'-h','127.0.0.1','-p',str(port),'--json',command,*map(str,argv)],
                          env={'PATH':'/usr/bin:/bin','LC_ALL':'C','HOME':os.environ['HOME'],
                               'LD_LIBRARY_PATH':os.environ['LAB_REDIS_LIB']},capture_output=True,text=True,
                          stdin=subprocess.DEVNULL,check=True,timeout=3)
    assert not result.stderr
    return json.loads(result.stdout)


def read(consumer,claim):
    if claim:
        data=redis('XAUTOCLAIM',STREAM,GROUP,consumer,0,'0-0','COUNT',1)
        entries=data[1]
    else:
        data=redis('XREADGROUP','GROUP',GROUP,consumer,'COUNT',1,'STREAMS',STREAM,'>')
        # Redis CLI --json currently uses RESP3, but accept RESP2's known encoding too.
        entries=data[STREAM] if isinstance(data,dict) else data[0][1]
    assert len(entries)==1
    item,pairs=entries[0]
    fields=pairs if isinstance(pairs,dict) else dict(zip(pairs[::2],pairs[1::2],strict=True))
    return item,fields

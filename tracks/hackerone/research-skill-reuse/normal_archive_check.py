"""Validate documented metadata decisions using only ordinary files and directories."""
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import tarfile
import tempfile
import time

start=time.monotonic()
original_umask=os.umask(0o077)
try:
    with tempfile.TemporaryDirectory(prefix="safe-archive-modes-") as d:
        root=Path(d)
        # Not a parser stress test or security bypass: every member is a fixed
        # simple relative name and an ordinary regular file or directory.
        data=b'normal release notes\n'
        members=[("docs",None,0o775),("docs/README.txt",data,0o664),("helper.sh",b"#!/bin/sh\nprintf ok\n",0o775)]
        archive=io.BytesIO()
        with tarfile.open(fileobj=archive,mode="w") as tf:
            for name,content,mode in members:
                item=tarfile.TarInfo(name)
                item.mode=mode
                item.uid,item.gid=123,456
                item.uname,item.gname="fixture","fixture"
                if content is None:
                    item.type=tarfile.DIRTYPE
                    tf.addfile(item)
                else:
                    item.size=len(content)
                    tf.addfile(item,io.BytesIO(content))
        archive.seek(0)
        with tarfile.open(fileobj=archive,mode="r:") as tf:
            adjudication={}
            for item in tf.getmembers():
                result=tarfile.data_filter(item,root)
                adjudication[item.name]={"archive_mode":oct(item.mode),"filtered_mode":None if result.mode is None else oct(result.mode),
                                         "ownership_fields_cleared":all(getattr(result,k) is None for k in ("uid","gid","uname","gname"))}
            tf.extractall(root,filter="data")
        for name,result in adjudication.items():
            result["actual_mode"]=oct(stat.S_IMODE((root/name).stat().st_mode))
        assert stat.S_IMODE(root.stat().st_mode)==0o700
        assert all(x["ownership_fields_cleared"] for x in adjudication.values())
        assert adjudication["docs"]["filtered_mode"] is None and adjudication["docs"]["actual_mode"]=="0o700"
        assert adjudication["docs/README.txt"]["actual_mode"]=="0o644"
        assert adjudication["helper.sh"]["actual_mode"]=="0o755"
        assert (root/"docs/README.txt").read_bytes()==data
        assert (root/"helper.sh").read_text()=="#!/bin/sh\nprintf ok\n"
        assert all((root/name).stat().st_uid==os.getuid() for name in adjudication)
    result={"python":sys.version.split()[0],"stdlib_tarfile_sha256":hashlib.sha256(Path(tarfile.__file__).read_bytes()).hexdigest(),
            "ordinary_uid":os.getuid()!=0,"archive_members":adjudication,"ordinary_contents_preserved":True,
            "private_staging_mode":"0o700","archived_helper_executed":False,"removed":not root.exists(),"wall_seconds":round(time.monotonic()-start,6)}
    print(json.dumps(result,indent=2))
finally:
    os.umask(original_umask)

"""Offline, fixed benign CSV smoke runner for pinned WP-CLI v2.12.0."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import shutil
import stat
import subprocess
import sys
import tempfile

COMMIT = "03d30d4138d12b4bffd8b507b82e56e129e0523f"
CSV_SOURCE = "php/WP_CLI/Iterators/CSV.php"
UPSTREAM_TEST = "tests/WP_CLI/Iterators/CSVTest.php"
ASSETS = {
    CSV_SOURCE: ("d6688b5b754402bb32541c5ce6d157d42f123daa", "8b0b68870b947ac1467bc5a40ab13b567cbc0ee5c8c5b5a0958a5a75a3cc34c9"),
    UPSTREAM_TEST: ("8d403bde9a3258bbb744650438ceb4f5c16e4c4a", "c9c8f5630e6118c1fc87dee37f128693ad2fb4882822c4ac1182b0f7621d40f6"),
}
FIXTURE = b"foo,bar\nbaz,qux\n"
SMOKE = b"""<?php
require __DIR__ . '/CSV.php';
$rows = iterator_to_array(new \\WP_CLI\\Iterators\\CSV(__DIR__ . '/fixture.csv'));
if ($rows !== [['foo' => 'baz', 'bar' => 'qux']]) {
    fwrite(STDERR, "ordinary CSV check failed\n");
    exit(1);
}
echo "ordinary_csv_ok\n";
"""
FIXED_SUCCESS = b"ordinary_csv_ok\n"
DISABLED = "exec,system,shell_exec,passthru,popen,proc_open,pcntl_exec,putenv,mail,fsockopen,pfsockopen,stream_socket_client,stream_socket_server,socket_create,curl_exec"
SELF = Path(__file__).resolve()
TOOLS_PATH = "/usr/bin:/bin:/usr/local/bin"


class Reject(Exception):
    pass


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read_fixed(root, name):
    path = root / name
    # Accept only source under direct regular paths; no symlink components.
    if path.resolve() != path or not path.is_relative_to(root):
        raise Reject("source path outside fixed root or symlinked")
    try:
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
            if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
                raise Reject("source file must be regular")
            data = f.read(8193)
    except OSError:
        raise Reject("fixed source file unavailable") from None
    if len(data) > 8192:
        raise Reject("fixed source file exceeds size bound")
    return data


def verify_sha(raw, pin):
    sha1 = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if sha(raw) != pin[1] or sha1 != pin[0]:
        raise Reject("source hash mismatch")


def verify_sources(root):
    root = root.resolve()
    data = {}
    for name, pin in ASSETS.items():
        raw = read_fixed(root, name)
        verify_sha(raw, pin)
        data[name] = raw
    return data


def resolve_tool(name):
    path = shutil.which(name, path=TOOLS_PATH)
    if not path:
        return None
    target = Path(path).resolve()
    # Disallow a user-controlled script or executable from env/CWD.
    info = target.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid not in (0, 65534) or info.st_uid == os.geteuid() or info.st_mode & 0o022:
        return None
    return str(target)


def route_gate(expected_uid, parent_net, parent_pid):
    if os.getpid() != 1 or os.geteuid() != expected_uid or expected_uid == 0:
        raise Reject("private PID namespace or unchanged ordinary UID not established")
    if os.readlink("/proc/self/ns/net") == parent_net or os.readlink("/proc/self/ns/pid") == parent_pid:
        raise Reject("distinct namespace not established")
    lines = Path("/proc/net/dev").read_text().splitlines()[2:]
    ifaces = [line.split(":", 1)[0].strip() for line in lines]
    ipv4 = [line for line in Path("/proc/net/route").read_text().splitlines()
            if line and not line.startswith("Iface")]
    ipv6 = [line for line in Path("/proc/net/ipv6_route").read_text().splitlines()
            if line and line.split()[-1] != "lo"]
    if ifaces != ["lo"] or ipv4 or ipv6:
        raise Reject("network namespace route gate failed")
    return {"isolated":True,"interfaces":ifaces,"ipv4_routes":0,"ipv6_non_loopback_routes":0,
            "uid_unchanged":True,"pid_namespace_init":True,"network_namespace_distinct":True}


def php_argv(executable, stage):
    return [executable,"-n","-d","allow_url_fopen=0","-d","allow_url_include=0",
            "-d","open_basedir="+str(stage),"-d","memory_limit=64M","-d","display_errors=stderr",
            "-d","disable_functions="+DISABLED,str(stage/"smoke.php")]


def env_for(stage):
    return {"PATH":TOOLS_PATH,"HOME":str(stage),"TMPDIR":str(stage),"LC_ALL":"C"}


def child(kind, stage, uid, net, pid):
    evidence = route_gate(int(uid), net, pid)
    if kind == "_boundary_probe":
        return evidence
    stage = stage.resolve()
    if stage.stat().st_uid != os.geteuid() or stat.S_IMODE(stage.stat().st_mode) != 0o700:
        raise Reject("private staging directory gate failed")
    if sorted(p.name for p in stage.iterdir()) != ["CSV.php","fixture.csv","smoke.php"]:
        raise Reject("nonallowlisted staging contents")
    verify_sha(read_fixed(stage,"CSV.php"), ASSETS[CSV_SOURCE])
    if read_fixed(stage,"smoke.php") != SMOKE or read_fixed(stage,"fixture.csv") != FIXTURE:
        raise Reject("nonallowlisted harness or fixture")
    php = resolve_tool("php")
    if not php:
        raise Reject("trusted PHP CLI unavailable")
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_CPU,(2,3))
    resource.setrlimit(resource.RLIMIT_NOFILE,(32,32))
    result = subprocess.run(php_argv(php,stage),cwd=stage,env=env_for(stage),stdin=subprocess.DEVNULL,
                            capture_output=True,timeout=4,check=False)
    if result.returncode or result.stdout!=FIXED_SUCCESS or result.stderr:
        raise Reject("fixed PHP case did not return expected result/exit")
    return evidence|{"execution":"actual_php","case":"upstream normal comma CSV first-row analogue",
                     "case_passed":True,"php_exit":result.returncode}


def isolated(kind, stage):
    unshare=resolve_tool("unshare")
    if not unshare:
        raise Reject("trusted unshare unavailable")
    args=[unshare,"--user","--map-current-user","--net","--pid","--fork","--kill-child",
          str(Path(sys.executable).resolve()),"-I","-B",str(SELF),kind,str(stage),str(os.geteuid()),
          os.readlink("/proc/self/ns/net"),os.readlink("/proc/self/ns/pid")]
    cp=subprocess.run(args,cwd=stage,env=env_for(stage),stdin=subprocess.DEVNULL,
                      capture_output=True,timeout=8,check=False)
    if cp.stderr or cp.returncode:
        raise Reject("isolated worker did not pass its gates")
    return json.loads(cp.stdout)


def run(root, mode):
    assets=verify_sources(root)
    basic={"commit":COMMIT,"verified_sources":{p:sha(raw) for p,raw in assets.items()},
           "php_test_suite_executed":False}
    if mode=="verify":
        return basic|{"status":"verified_source_only","execution":False},0
    if mode!="boundary" and not resolve_tool("php"):
        return basic|{"status":"blocked_php_cli_unavailable","execution":False},69
    with tempfile.TemporaryDirectory(prefix="wpcli-csv-") as name:
        stage=Path(name).resolve()
        if mode=="boundary":
            boundary=isolated("_boundary_probe",stage)
            return basic|{"status":"boundary_verified_no_php","execution":False,"boundary":boundary},0
        (stage/"CSV.php").write_bytes(assets[CSV_SOURCE])
        (stage/"smoke.php").write_bytes(SMOKE)
        (stage/"fixture.csv").write_bytes(FIXTURE)
        result=isolated("_exec",stage)
        return basic|{"status":"pass","execution":True,"boundary":result},0


def emit(data):
    print(json.dumps(data,sort_keys=True,indent=2))


def main():
    try:
        if len(sys.argv)==6 and sys.argv[1] in ("_boundary_probe","_exec"):
            kind,stage,uid,net,pid=sys.argv[1:]
            emit(child(kind,Path(stage),uid,net,pid))
            return 0
        p=argparse.ArgumentParser(description=__doc__)
        p.add_argument("local_source_root",type=Path)
        modes=p.add_mutually_exclusive_group()
        modes.add_argument("--verify-only",action="store_true")
        modes.add_argument("--boundary-probe",action="store_true")
        args=p.parse_args()
        mode="verify" if args.verify_only else "boundary" if args.boundary_probe else "native"
        data, code=run(args.local_source_root,mode)
        emit(data)
        return code
    except Reject as exc:
        emit({"status":"rejected","reason":str(exc),"pass_claim":False})
        return 1
    except (OSError,subprocess.TimeoutExpired,ValueError):
        emit({"status":"rejected","reason":"runner prerequisite or subprocess failure","pass_claim":False})
        return 1


if __name__=="__main__":
    sys.exit(main())

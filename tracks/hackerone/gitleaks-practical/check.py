"""Defensive local trial; ephemeral fake canaries and allowlisted result fields only."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic_ns
import ctypes, errno, hashlib, json, os, random, string, subprocess, sys

def net_off():
    lib = ctypes.CDLL('libseccomp.so.2')
    lib.seccomp_init.argtypes = [ctypes.c_uint32]
    lib.seccomp_init.restype = ctypes.c_void_p
    lib.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    lib.seccomp_rule_add.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int, ctypes.c_uint]
    lib.seccomp_load.argtypes = [ctypes.c_void_p]
    policy = lib.seccomp_init(0x7fff0000)
    if not policy:
        os._exit(125)
    for call in (b'socket', b'socketpair', b'connect', b'accept', b'accept4', b'io_uring_setup'):
        n = lib.seccomp_syscall_resolve_name(call)
        if n < 0 or lib.seccomp_rule_add(policy, 0x50000 | errno.EPERM, n, 0):
            os._exit(125)
    if lib.seccomp_load(policy):
        os._exit(125)

def run(argv, working):
    env = {'PATH':'/usr/bin:/bin','HOME':str(working),'LANG':'C','GOMAXPROCS':'1'}
    return subprocess.run(argv, cwd=working, env=env, preexec_fn=net_off, close_fds=True,
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=15, check=False)

def inspect(bin_path, work, inputs, expected, inert_markers):
    out = work/'protected-scan.json'
    start = monotonic_ns()
    proc=run([bin_path,'dir','--redact=100','--no-banner','--log-level=error','--exit-code=37',
              '--report-format=json','--report-path='+str(out),str(inputs)],work)
    elapsed = round((monotonic_ns()-start)/1e6, 2)
    raw=out.read_bytes()
    captures=raw+proc.stdout+proc.stderr
    for marker in inert_markers:
        if marker.encode() in captures:
            raise RuntimeError('redaction check failed, no report retained')
    findings=json.loads(raw) or []
    out.unlink()
    detected = set()
    rules = set()
    for f in findings:
        file=Path(f['File']).name
        if file not in expected:
            raise RuntimeError('out of scope result')
        detected.add(file)
        rules.add(f['RuleID'])
    if proc.returncode not in (0,37) or (proc.returncode == 37) != bool(findings):
        raise RuntimeError('unexpected scanner exit status')
    assert all(isinstance(x,str) and x.replace('-','').isalnum() for x in rules)
    truth={x for x,y in expected.items() if y}
    return detected, dict(exit_status=proc.returncode,elapsed_ms=elapsed,scoped_files=len(expected),
                distinct_report_rows=len(findings),rules=sorted(rules),
                TP=len(truth&detected),TN=len(set(expected)-truth-detected),
                FP=len(detected-truth),FN=len(truth-detected),full_canary_absence_in_captures=True)

with TemporaryDirectory(prefix='redaction-trial-') as tmp:
    w=Path(tmp)
    probe=run([sys.executable,'-c','import socket,errno;\ntry: socket.socket()\nexcept OSError as e: raise SystemExit(0 if e.errno==errno.EPERM else 1)\nraise SystemExit(1)'],w)
    if probe.returncode != 0:
        raise RuntimeError('could not confirm offline mode')
    binary=Path(sys.argv[1]).resolve()
    with binary.open('rb') as handle:
        if hashlib.file_digest(handle, 'sha256').hexdigest() != '09d435057df51b800201bc3bbe0820554b1cac3cd98162e9e02b20c8b441b5bd':
            raise RuntimeError('official pinned binary digest mismatch')
    b=str(binary)
    version=run([b,'version'],w)
    if version.returncode != 0 or version.stdout.strip() not in (b'8.30.1',b'v8.30.1'):
        raise RuntimeError('unexpected version')
    src=w/'fixtures'
    src.mkdir()
    r=random.SystemRandom()
    inert=('ghp_'+''.join(r.choices(string.ascii_letters+string.digits,k=36)),
           ''.join(r.choices(string.ascii_letters+string.digits,k=34)))
    mapping={
        'synthetic-p1.env': ('# Synthetic, never provisioned\nGITHUB_TOKEN='+inert[0]+'\n',True),
        'synthetic-p2.env': ('# Synthetic, never provisioned\nAPI_KEY="'+inert[1]+'"\n',True),
        'control-version.txt': ('Release version: 2026.11.29\n',False),
        'control-label.conf': ('display_label = "summarize patch state"\n',False),
        'control-actions.md': ('Review public advisories; patch in the approved window.\n',False),
    }
    for name,(data,_) in mapping.items():
        (src/name).write_text(data)
    truth={n:v[1] for n,v in mapping.items()}
    found,first=inspect(b,w,src,truth,inert)
    assert first["exit_status"] == 37 and first["TP"] == 2 and first["FN"] == 0 and first["FP"] == 0
    # Emulate quarantine from export, not a config exemption or an edited token.
    for name in found:
        (src/name).unlink()
    remaining,after=inspect(b,w,src,{n:False for n,v in truth.items() if not v},inert)
    assert after['exit_status']==0 and not remaining
    print(json.dumps({'tool_version':version.stdout.decode().strip(),'offline_socket_denial':True,
      'first_pass':first,'export_gate_closed_on_finding':True,'action':'quarantined known synthetic positive files; no suppression',
      'rescan':after,'retained_raw_or_fixture_values':False},indent=2))

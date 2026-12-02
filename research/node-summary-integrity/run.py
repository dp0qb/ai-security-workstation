"""Run from any directory with python3 run.py; writes observations to stdout."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
baseline = here.parent / 'node-permission-export' / 'summarize.cjs'
candidate = here / 'summarize.cjs'
node = shutil.which('node')
cases = [
    ('ordinary', '[2,3,7]', '{"count":3,"total":12}\n'),
    ('empty', '[]', '{"count":0,"total":0}\n'),
    ('boundary', '[0,9007199254740990,1]', '{"count":3,"total":9007199254740991}\n'),
    ('text', '[2,"3"]', None), ('null', '[2,null]', None),
    ('negative', '[-1]', None), ('fraction', '[0.25]', None),
    ('rounded-fraction', '[1.0000000000000001]', None),
    ('range', '[9007199254740992]', None), ('total', '[9007199254740991,2]', None),
    ('object', '{}', None), ('truncated', '[2,', None),
    ('nested', '[[]]', None), ('boolean', '[true]', None),
    ('decimal-spelling', '[1.0]', None), ('exponent-spelling', '[1e0]', None),
    ('signed-zero', '[-0]', None),
]
runs = []
with tempfile.TemporaryDirectory() as root:
    for program in [baseline, candidate]:
        for name, data, expected in cases:
            work = Path(root) / program.parent.name / name
            work.mkdir(parents=True)
            src, dst = work/'input.json', work/'summary.json'
            before = b'{"count":2,"total":18}\n'
            dst.write_bytes(before)
            src.write_text(data)
            args = [node, '--permission', f'--allow-fs-read={src}', f'--allow-fs-write={dst}',
                    str(program), str(src), str(dst)]
            p = subprocess.run(args, env={}, cwd=work, capture_output=True)
            after = dst.read_bytes()
            ok = ((p.returncode == 1 and not p.stdout and bool(p.stderr) and before == after)
                  if expected is None else
                  (p.returncode == 0 and p.stdout == b'exported\n' and not p.stderr
                   and after == expected.encode()))
            runs.append(dict(program=program.parent.name, case=name, input=data, argv=args,
                             exit=p.returncode, stdout=p.stdout.decode(), stderr=p.stderr.decode(),
                             before=before.decode(), after=after.decode(), contract_met=ok))
print(json.dumps(dict(node=subprocess.check_output([node, '-v'], text=True).strip(),
                      runs=runs), indent=2))
raise SystemExit(int(any(not r['contract_met'] for r in runs if r['program'] == here.name)))

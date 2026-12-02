import json
import shlex
import subprocess
from pathlib import Path

expected = {'facts': json.loads(Path('approved.json').read_bytes())}
runs = []
for case in ['normal', 'repeat', 'unknown', 'unknown-nested', 'internal',
             'late-raw', 'unapproved-text', 'missing', 'partial']:
    source = 'normal' if case == 'repeat' else case
    args = ['python3', '-I', 'export.py', source + '.json', 'approved.json']
    run = subprocess.run(args, capture_output=True)
    for ext, data in [('stdout', run.stdout), ('stderr', run.stderr)]:
        Path(f'{case}.{ext}').write_bytes(data)
    runs.append(dict(case=case, command=shlex.join(args), exit=run.returncode))
    if source == 'normal':
        assert run.returncode == 0 and not run.stderr
        assert json.loads(run.stdout) == expected
        assert run.stdout == Path('normal.stdout').read_bytes()
    else:
        assert run.returncode == 2 and not run.stdout
        assert run.stderr == b'Export rejected.\n'
Path('runs.json').write_text(json.dumps(runs, indent=2) + '\n')
print(f'{len(runs)} invocations verified')

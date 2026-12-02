#!/usr/bin/env python3
import json
import os
from pathlib import Path
import subprocess
import tempfile

name = 'fixture-colors'
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    pkg = root / 'producer'
    app = root / 'consumer'
    pkg.mkdir()
    app.mkdir()
    env = dict(PATH=os.environ['PATH'], HOME=tmp, npm_config_offline='true',
               npm_config_cache=str(root / 'cache'), npm_config_update_notifier='false')

    def run(cwd, args, status=0):
        p = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True)
        print(json.dumps(dict(cwd=cwd.name, argv=args, stdout=p.stdout,
                              stderr=p.stderr, exit=p.returncode)), flush=True)
        if p.returncode != status:
            raise RuntimeError(args)
        return p

    exports = {'.': {'require': './root.cjs', 'import': './root.mjs'},
               './palette': './palette.cjs'}
    (pkg / 'package.json').write_text(json.dumps(dict(name=name, version='1.0.0', exports=exports)))
    for file, source in {'root.cjs': 'module.exports="root-cjs"', 'root.mjs': 'export default "root-esm"',
                         'palette.cjs': 'module.exports="blue"', 'internal.cjs': 'module.exports="gray"'}.items():
        (pkg / file).write_text(source)
    (app / 'package.json').write_text('{"name":"fixture-consumer","private":true}')
    run(app, ['node', '-v'])
    run(app, ['npm', '-v'])
    packed = json.loads(run(pkg, ['npm', 'pack', '--json', '--offline', '--ignore-scripts']).stdout)[0]
    assert {f['path'] for f in packed['files']} == {p.name for p in pkg.iterdir() if p.suffix != '.tgz'}
    run(app, ['npm', 'install', '--offline', '--ignore-scripts', '--no-audit', '--no-fund',
              '--no-package-lock', '../producer/' + packed['filename']])
    for mode, expression, root_value in [('commonjs', 'require(process.argv[1])', 'root-cjs'),
                                          ('module', '(await import(process.argv[1])).default', 'root-esm')]:
        for subpath, expected in [('', root_value), ('/palette', 'blue'), ('/internal.cjs', None)]:
            source = ('try { console.log(' + expression + ') } '
                      'catch (error) { console.error(error.code); process.exitCode = 1 }')
            p = run(app, ['node', '--input-type=' + mode, '-e', source, name + subpath], int(expected is None))
            assert (p.stdout, p.stderr) == ((expected + '\n', '') if expected else
                                            ('', 'ERR_PACKAGE_PATH_NOT_EXPORTED\n'))

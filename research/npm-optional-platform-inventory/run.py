"""Run with python3 run.py NEW_OUTPUT_DIRECTORY on a host with Node and npm."""
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

out = Path(sys.argv[1]).resolve()
out.mkdir()
npm = shutil.which("npm")
node = shutil.which("node")
names = ["fixture-required", "fixture-compatible", "fixture-incompatible"]

def save(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")

with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    home = base / "home"
    home.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(home), LANG="C",
               npm_config_offline="true", npm_config_ignore_scripts="true",
               npm_config_audit="false", npm_config_fund="false",
               npm_config_globalconfig=str(home/"globalrc"),
               npm_config_userconfig=str(home/"userrc"),
               npm_config_update_notifier="false")
    def call(args, cwd, log):
        proc = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True)
        log.append(dict(argv=[Path(args[0]).name, *args[1:]], stdout=proc.stdout,
                        stderr=proc.stderr, exit=proc.returncode))
        return proc.stdout

    versions = []
    platform = call([node, "-p", "process.platform"], base, versions).strip()
    for args in [[node, "-p", "process.arch"], [node, "-v"], [npm, "-v"]]:
        call(args, base, versions)
    save(out/"versions.json", versions)
    for i, name in enumerate(names):
        manifest = dict(name=name, version="1.0.0")
        if i:
            manifest["os"] = [platform if i == 1 else ("linux" if platform == "win32" else "win32")]
        data = json.dumps(manifest).encode()
        with tarfile.open(base/(name+".tgz"), "w:gz") as tar:
            entry = tarfile.TarInfo("package/package.json")
            entry.size = len(data)
            tar.addfile(entry, io.BytesIO(data))
    specs = {n: "file:../"+n+".tgz" for n in names}
    root = dict(name="fixture-root", version="1.0.0", private=True,
                dependencies={names[0]: specs[names[0]]},
                optionalDependencies={n: specs[n] for n in names[1:]})
    for operation in ["install", "ci"]:
        for mode in ["default", "include", "omit"]:
            case = operation+"-"+mode
            cwd = base/case
            cwd.mkdir()
            save(cwd/"package.json", root)
            lock = cwd/"package-lock.json"
            if operation == "ci":
                shutil.copyfile(out/"install-default.lock.json", lock)
            args = [npm, operation]
            if mode != "default":
                args.append("--"+mode+"=optional")
            log = []
            call(args, cwd, log)
            call([npm, "ls", "--all", "--json"], cwd, log)
            call([npm, "ls", "--all"], cwd, log)
            save(out/(case+".commands.json"), log)
            assert all(row["exit"] == 0 for row in log), case
            shutil.copyfile(lock, out/(case+".lock.json"))
            if operation == "ci":
                assert lock.read_bytes() == (out/"install-default.lock.json").read_bytes()
            physical = {p.parent.name: json.loads(p.read_text()) for p in
                        sorted((cwd/"node_modules").glob("*/package.json"))}
            save(out/(case+".physical.json"), physical)
            assert set(physical) == set(names[:1 if mode == "omit" else 2]), case
            assert set(json.loads(lock.read_text())["packages"]) == {"", *["node_modules/"+n for n in names]}, case

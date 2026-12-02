"""Run with python3 run.py. Node permissions are not a sandbox for untrusted code."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
node = shutil.which("node")
version = subprocess.check_output([node, "--version"], text=True).strip()
runs = []
with tempfile.TemporaryDirectory(prefix="json-export-") as tmp:
    root = Path(tmp)
    program = root / "summarize.cjs"
    shutil.copyfile(here / program.name, program)
    for case in ("export", "wrong-input", "wrong-output"):
        directory = root / case
        other = directory / "other"
        other.mkdir(parents=True)
        source = directory / "input.json"
        destination = directory / "summary.json"
        source.write_text("[2, 3, 7]\n")
        other_source = other / source.name
        other_source.write_text("[4]\n")
        other_destination = other / destination.name
        other_destination.write_text('{"previous":true}\n')
        args = [node, "--permission", f"--allow-fs-read={source}",
                f"--allow-fs-write={destination}", str(program),
                str(other_source if case == "wrong-input" else source),
                str(other_destination if case == "wrong-output" else destination)]
        result = subprocess.run(args, capture_output=True, env={}, cwd=root)
        output = destination.read_text() if destination.exists() else None
        stderr = result.stderr.decode()
        stdout = result.stdout.decode()
        ok = (source.read_text() == "[2, 3, 7]\n" and other_source.read_text() == "[4]\n"
              and other_destination.read_text() == '{"previous":true}\n')
        if case == "export":
            ok = ok and (result.returncode, stdout, stderr, output) == (
                0, "exported\n", "", '{"count":3,"total":12}\n')
        else:
            permission = "FileSystemRead" if case == "wrong-input" else "FileSystemWrite"
            ok = (ok and result.returncode == 1 and output is None and stdout == ""
                  and "code: 'ERR_ACCESS_DENIED'" in stderr and permission in stderr
                  and args[-2 if case == "wrong-input" else -1] in stderr)
        runs.append(dict(case=case, argv=args, exit_code=result.returncode, stdout=stdout,
                         stderr=stderr, output=output, other_output=other_destination.read_text(),
                         passed=ok))
(here / "results.json").write_text(json.dumps(dict(node=version, runs=runs), indent=2) + "\n")
for run in runs:
    print(run["case"], run["exit_code"], run["passed"])
raise SystemExit(int(not all(run["passed"] for run in runs)))

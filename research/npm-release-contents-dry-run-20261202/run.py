"""Run against a new temporary fixture, writing evidence into a new output directory."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

out = Path(sys.argv[1]).resolve()
out.mkdir()
with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    home = base / "home"
    home.mkdir()
    env = {"PATH": os.environ["PATH"], "HOME": str(home), "LC_ALL": "C",
           "npm_config_userconfig": str(home / "user"), "npm_config_globalconfig": str(home / "global"),
           "npm_config_cache": str(home / "cache"), "npm_config_update_notifier": "false",
           "npm_config_offline": "true"}
    for name in ("user", "global"):
        (home / name).touch()
    def capture(label, cmd, cwd):
        p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True)
        for suffix, data in (("stdout", p.stdout), ("stderr", p.stderr)):
            (out / f"{label}.{suffix}").write_bytes(data)
        (out / f"{label}.exit").write_text(f"{p.returncode}\n")
        p.check_returncode()
        return p.stdout

    for tool in ("node", "npm"):
        capture(tool, [tool, "--version"], home)
    for case in ("default", "files", "nested-ignore"):
        pkg = base / case
        meta = {"name": "fictional-release-fixture", "version": "1.0.0", "main": "entry.js"}
        if case != "default":
            meta["files"] = ["dist"]
        content = {"package.json": json.dumps(meta) + "\n", "entry.js": "module.exports = 42;\n",
                   "README.md": "# Fictional fixture\n", "LICENSE": "MIT License\n",
                   "dist/public.txt": "Example public text.\n", "dist/draft.txt": "Fictional draft.\n",
                   "internal/notes.md": "Fictional internal notes.\n",
                   ".npmignore": "dist/draft.txt\n"}
        if case == "nested-ignore":
            content["dist/.npmignore"] = "draft.txt\n"
        for name, data in content.items():
            path = pkg / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(data)
        raw = capture(case, ["npm","pack","--dry-run","--json","--ignore-scripts","--offline"], pkg)
        actual = sorted(item["path"] for item in json.loads(raw)[0]["files"])
        expected = ["LICENSE","README.md","dist/public.txt","entry.js","package.json"]
        if case == "default":
            expected.append("internal/notes.md")
        if case == "files":
            expected.append("dist/draft.txt")
        evidence = {"input": sorted(content), "expected": sorted(expected), "observed": actual,
                    "after": sorted(str(p.relative_to(pkg)) for p in pkg.rglob("*") if p.is_file())}
        (out / f"{case}.json").write_text(json.dumps(evidence, indent=2) + "\n")
        if actual != sorted(expected) or evidence["after"] != sorted(content):
            raise ValueError(case)

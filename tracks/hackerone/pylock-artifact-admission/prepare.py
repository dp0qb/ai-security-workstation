"""Acquire only four public wheels named by the frozen upstream lock."""
import hashlib
import json
import tomllib
from pathlib import Path
from urllib.request import urlopen

rows = tomllib.loads(Path("inputs/uv.lock").read_text())["package"]
selected = {p["name"]: p for p in rows if p["name"] in {"click", "colorama", "charset-normalizer"}}
assert len(selected) == 3
edge, = selected["click"]["dependencies"]
assert edge["name"] == "colorama"
lines = ['lock-version = "1.0"', 'created-by = "offline-admission-study"']
for name, pkg in selected.items():
    lines.extend(["", "[[packages]]", f'name = "{name}"', f'version = "{pkg["version"]}"'])
    if name == "colorama":
        lines.append("marker = " + json.dumps(edge["marker"]))
    for w in pkg["wheels"]:
        url = w["url"]
        filename = url.rsplit("/", 1)[1]
        if name == "charset-normalizer" and not ("cp312-cp312-" in filename and
                ("manylinux_2_17_x86_64" in filename or "win_amd64" in filename)):
            continue
        assert url.startswith("https://files.pythonhosted.org/packages/")
        path = Path("inputs", filename)
        data = path.read_bytes() if path.exists() else urlopen(url, timeout=20).read()
        digest = hashlib.sha256(data).hexdigest()
        assert len(data) == w["size"] and "sha256:" + digest == w["hash"]
        path.write_bytes(data)
        lines.extend(["[[packages.wheels]]", f'name = "{filename}"', f'path = "{path}"',
                      f'size = {len(data)}', f'hashes = {{sha256 = "{digest}"}}'])
Path("pylock.study.toml").write_text("\n".join(lines) + "\n")

import hashlib
import sys
import tomllib
from email.parser import BytesParser
from pathlib import Path
from zipfile import ZipFile

import packaging
from packaging.markers import default_environment
from packaging.pylock import Pylock, PylockSelectError
from packaging.requirements import Requirement
from packaging.tags import compatible_tags, cpython_tags
from packaging.utils import parse_wheel_filename

def digest(data):
    return hashlib.sha256(data).hexdigest()

raw = tomllib.loads(Path("pylock.study.toml").read_text())
lock = Pylock.from_dict(raw)
lock.validate()
upstream = tomllib.loads(Path("inputs/uv.lock").read_text())["package"]
pins = {w["url"].split("/")[-1]: w for p in upstream for w in p.get("wheels", [])}
print("Python", sys.version.split()[0], "packaging", packaging.__version__)
with ZipFile(next(Path("inputs").glob("click-*.whl"))) as wheel:
    meta = BytesParser().parsebytes(wheel.read(next(n for n in wheel.namelist() if n.endswith("/METADATA"))))
edge, = [Requirement(r) for r in meta.get_all("Requires-Dist") if Requirement(r).name == "colorama"]
print("Click wheel METADATA:", edge)
for system, platform in [("linux", "manylinux_2_17_x86_64"), ("win32", "win_amd64")]:
    env = default_environment()
    env.update(sys_platform=system, python_full_version="3.12.14",
               platform_system="Windows" if system == "win32" else "Linux",
               platform_machine="AMD64" if system == "win32" else "x86_64",
               os_name="nt" if system == "win32" else "posix")
    tags = list(cpython_tags((3,12), ["cp312"], [platform])) + list(compatible_tags((3,12), "cp312", [platform]))
    chosen = list(lock.select(environment=env, tags=tags))
    names = {p.name for p,w in chosen}
    expected = {"click", "charset-normalizer"}
    if edge.marker.evaluate(env):
        expected.add("colorama")
    assert names == expected, (names, expected, edge)
    print(system, sorted(names))
    for p,w in chosen:
        f = w.filename
        data = Path(w.path).read_bytes()
        pin = pins[f]
        assert len(data) == w.size == pin["size"]
        assert digest(data) == w.hashes["sha256"] == pin["hash"].split(":")[1]
        assert parse_wheel_filename(f)[3].intersection(tags)
        print(" PASS", f, len(data), digest(data))
        if p.name == "charset-normalizer":
            other, = [q for q in Path("inputs").glob("charset*.whl") if q.name != f]
            assert parse_wheel_filename(f)[:2] == parse_wheel_filename(other.name)[:2]
            assert not parse_wheel_filename(other.name)[3].intersection(tags)
            print(" REJECT other platform despite matching name and version:", other.name)
            changed = bytes([data[0] ^ 1]) + data[1:]
            assert len(changed) == w.size and digest(changed) != w.hashes["sha256"]
            print(" REJECT same filename and size, byte 0 XOR 1:", digest(changed))
    partial = tomllib.loads(Path("pylock.study.toml").read_text())
    native = next(p for p in partial["packages"] if p["name"] == "charset-normalizer")
    native["wheels"] = [w for w in native["wheels"] if not parse_wheel_filename(w["name"])[3].intersection(tags)]
    reduced = Pylock.from_dict(partial)
    reduced.validate()
    try:
        list(reduced.select(environment=env, tags=tags))
    except PylockSelectError as e:
        assert "No wheel found" in str(e)
        print(" REJECT no compatible locked wheel:", str(e))
    else:
        raise AssertionError("incompatible lock accepted")

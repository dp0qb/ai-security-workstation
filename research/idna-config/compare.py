"""Offline configuration round trips using the installed public codec APIs."""
import json
import sys
import unicodedata
from pathlib import Path
from tempfile import TemporaryDirectory

import idna


def compare(name, encode, decode):
    try:
        wire = encode(name)
    except UnicodeError as error:
        return {"encode_error": type(error).__name__, "detail": str(error)}
    display = decode(wire)
    return {"client_ascii": wire.decode("ascii"), "display": display,
            "exact": display == name, "stable_bytes": encode(display) == wire}


names = ["garten.test", "云杉.test", "grün.test", "fußweg.test", "GRÜN.test",
         unicodedata.normalize("NFD", "grün.test")]
with TemporaryDirectory() as directory:
    config = Path(directory) / "config.json"
    config.write_text(json.dumps(names, ensure_ascii=False), encoding="utf8")
    saved = json.loads(config.read_text(encoding="utf8"))
    assert names == saved
rows = []
for name in saved:
    rows.append({
        "saved": name, "codepoints": [hex(ord(c)) for c in name.split(".")[0]],
        "stdlib": compare(name, lambda s: s.encode("idna"), lambda b: b.decode("idna")),
        "package_default": compare(name, idna.encode, idna.decode),
        "package_policy": compare(name, lambda s: idna.encode(
            s, uts46=True, transitional=False, std3_rules=True), idna.decode),
    })
print(json.dumps({"python": sys.version, "idna": idna.__version__,
                  "unicode": unicodedata.unidata_version, "rows": rows},
                 ensure_ascii=False, indent=2))

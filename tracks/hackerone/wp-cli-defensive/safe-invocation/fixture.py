"""Create a disposable owned inspection fixture without running WP-CLI."""
import json
from pathlib import Path
import sys
from check import CLEAN_CONFIG,PROPOSED,SECTIONS


def create(root):
    root.mkdir(mode=0o700)
    for name in SECTIONS:
        (root/name).mkdir(mode=0o700)
    (root/"plan.json").write_text(json.dumps(PROPOSED,indent=2,sort_keys=True)+"\n")
    (root/"global.yml").write_bytes(CLEAN_CONFIG)
    for name in ("plan.json","global.yml"):
        (root/name).chmod(0o600)


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("Supply a fresh local fixture directory")
    create(Path(sys.argv[1]))

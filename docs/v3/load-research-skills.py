"""Read only explicitly routed, trusted repository Skills; never execute their text."""
import argparse
import hashlib
import json
from pathlib import Path
import re

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("profile", nargs="?")
    p.add_argument("--list", action="store_true", dest="list_only")
    args = p.parse_args()
    root = Path(__file__).resolve().parents[2]
    index = json.loads((root / "docs/v3/research-skills.json").read_text())
    profiles = index["profiles"]
    if args.list_only:
        if args.profile is not None:
            p.error("use --list without a profile")
        for key, names in sorted(profiles.items()):
            print(f"{key}: {', '.join(names)}")
        return
    if args.profile not in profiles:
        p.error("select an explicit listed profile")
    skills = (root / ".agents/skills").resolve()
    if not skills.is_relative_to(root):
        p.error("skill directory escaped repository")
    records = []
    for name in profiles[args.profile]:
        if not re.fullmatch(r"[a-z][a-z0-9-]*", name):
            p.error("invalid indexed skill name")
        path = (skills / name / "SKILL.md").resolve()
        if not path.is_relative_to(skills) or path != skills / name / "SKILL.md":
            p.error("unexpected resolved skill path")
        content = path.read_bytes()
        lines = content.decode("utf-8").splitlines()
        if not lines or lines[0] != "---" or "---" not in lines[1:]:
            p.error("invalid skill frontmatter")
        if f"name: {name}" not in lines[1:lines.index("---", 1)]:
            p.error("skill identity mismatch")
        records.append((path, content))
    for path, content in records:
        print(f"--- {path.relative_to(root)} sha256={hashlib.sha256(content).hexdigest()} ---")
        print(content.decode("utf-8"), end="\n" if not content.endswith(b"\n") else "")
if __name__ == "__main__":
    main()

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
    index_path = root / "docs/v3/research-skills.json"
    if index_path.resolve() != index_path or not index_path.is_file():
        p.error("unexpected index file path")
    try:
        index = json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        p.error("invalid profile index")
    if (not isinstance(index, dict)
            or set(index) != {"version", "profiles", "managed_directory"}
            or not isinstance(index["version"], str)
            or index["managed_directory"] != ".agents/skills"):
        p.error("invalid profile index schema")
    profiles = index["profiles"]
    name_ok = lambda item: isinstance(item, str) and re.fullmatch(r"[a-z][a-z0-9-]*", item)
    if (not isinstance(profiles, dict) or not profiles
            or any(not name_ok(key) or not isinstance(names, list)
                   or not names or not all(name_ok(item) for item in names)
                   or len(set(names)) != len(names)
                   for key, names in profiles.items())):
        p.error("invalid profile map")
    if args.list_only:
        if args.profile is not None:
            p.error("use --list without a profile")
        for key, names in sorted(profiles.items()):
            print(f"{key}: {', '.join(names)}")
        return
    if args.profile not in profiles:
        p.error("select an explicit listed profile")
    skills = root / ".agents/skills"
    if skills.resolve() != skills or not skills.is_dir():
        p.error("skill directory escaped repository")
    records = []
    for name in profiles[args.profile]:
        if not re.fullmatch(r"[a-z][a-z0-9-]*", name):
            p.error("invalid indexed skill name")
        path = (skills / name / "SKILL.md").resolve()
        if not path.is_relative_to(skills) or path != skills / name / "SKILL.md":
            p.error("unexpected resolved skill path")
        try:
            content = path.read_bytes()
            lines = content.decode("utf-8").splitlines()
        except (OSError, UnicodeError):
            p.error("skill unreadable")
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

"""Report direct requirements using installed distribution metadata only."""
import argparse
import json
from importlib import metadata
from pathlib import Path

from packaging.markers import default_environment
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--package")
    source.add_argument("--dist-info", type=Path)
    parser.add_argument("--extra", action="append", default=[])
    args = parser.parse_args()
    root = (metadata.Distribution.at(args.dist_info) if args.dist_info
            else metadata.distribution(args.package))
    declared = {canonicalize_name(x) for x in root.metadata.get_all("Provides-Extra", [])}
    selected = {canonicalize_name(x) for x in args.extra}
    if selected - declared:
        parser.error("undeclared extra: " + ", ".join(sorted(selected - declared)))
    rows = []
    for raw in root.requires or []:
        req = Requirement(raw)
        contexts = {x for x in declared | {""}
                    if req.marker is None or req.marker.evaluate({"extra": x})}
        row = {"requirement": raw, "name": req.name}
        if contexts & (selected | {""}):
            row["scope"] = "required"
            try:
                version = metadata.version(req.name)
            except metadata.PackageNotFoundError:
                row["status"] = "missing"
            else:
                row["installed_version"] = version
                if req.url:
                    row["status"] = "origin_unverified"
                else:
                    row["status"] = ("satisfied" if req.specifier.contains(version, prereleases=True)
                                     else "version_mismatch")
        else:
            row["scope"] = "unselected_extra" if contexts else "inapplicable_here"
        rows.append(row)
    print(json.dumps(dict(name=root.metadata["Name"], version=root.version,
                          packaging=metadata.version("packaging"), environment=default_environment(),
                          selected=sorted(selected), rows=rows), indent=2))


if __name__ == "__main__":
    main()

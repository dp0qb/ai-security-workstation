"""Offline installed-distribution closure for a default root."""
import json
import sys
from collections import deque
from importlib import metadata

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name


def closure(root, lookup=metadata.distribution):
    root = canonicalize_name(root)
    queue = deque([(root, "")])
    visited = set()
    required = {root}
    edges = {}
    problems = set()
    while queue:
        parent, extra = queue.popleft()
        if (parent, extra) in visited:
            continue
        visited.add((parent, extra))
        try:
            dist = lookup(parent)
        except metadata.PackageNotFoundError:
            problems.add(f"{parent}: missing")
            continue
        if extra and extra not in {canonicalize_name(x) for x in dist.metadata.get_all("Provides-Extra", [])}:
            problems.add(f"{parent}: undeclared extra {extra}")
        for raw in dist.requires or []:
            req = Requirement(raw)
            if req.marker and not req.marker.evaluate({"extra": extra}):
                continue
            child = canonicalize_name(req.name)
            required.add(child)
            try:
                version = lookup(child).version
            except metadata.PackageNotFoundError:
                status = "missing"
            else:
                status = "satisfied"
                if req.url:
                    status = "origin_unverified"
                elif not req.specifier.contains(version, prereleases=True):
                    status = "version_mismatch"
                queue.extend((child, value) for value in ["", *sorted(req.extras)])
            edges[parent, raw] = dict(parent=parent, requirement=raw, child=child,
                                      installed=None if status == "missing" else version, status=status)
            if status != "satisfied":
                problems.add(f"{parent} -> {raw}: {status}")
    return dict(root=root, required=sorted(required), edges=list(edges.values()), problems=sorted(problems))


if __name__ == "__main__":
    result = closure(sys.argv[1])
    print(json.dumps(result, indent=2))
    sys.exit(bool(result["problems"]))

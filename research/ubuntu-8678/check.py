#!/usr/bin/env python3
"""Offline CVE-2026-75803 fixture. All inventory and reboot evidence are synthetic."""
import json
import shutil
import subprocess
import sys

# Official historical package floors, keyed by release and source package.
floors = {
    ("26.04", "openssl"): "3.5.5-1ubuntu3.5",
    ("24.04", "openssl"): "3.0.13-0ubuntu3.15",
    ("22.04", "openssl"): "3.0.2-0ubuntu1.29",
    ("26.04", "edk2"): "2025.11-3ubuntu7.3",
    ("24.04", "edk2"): "2024.02-2ubuntu0.10",
}
# Each OpenSSL case includes both USN binaries, in CLI/library order.
cases = [
    ("old", "26.04", "openssl", ["3.5.5-1ubuntu3.4"] * 2, True),
    ("mixed", "26.04", "openssl", ["3.5.5-1ubuntu3.5", "3.5.5-1ubuntu3.4"], True),
    ("corrected", "26.04", "openssl", ["3.5.5-1ubuntu3.5"] * 2, True),
    ("no-reboot-record", "26.04", "openssl", ["3.5.5-1ubuntu3.5"] * 2, None),
    ("noble", "24.04", "openssl", ["3.0.13-0ubuntu3.15"] * 2, True),
    ("jammy", "22.04", "openssl", ["3.0.2-0ubuntu1.29"] * 2, True),
    ("edk-noble-old", "24.04", "edk2", ["2024.02-2ubuntu0.9"], None),
    ("edk-resolute", "26.04", "edk2", ["2025.11-3ubuntu7.3"], None),
]
dpkg = shutil.which("dpkg")
if not dpkg:
    sys.exit("Missing dpkg: no comparisons executed")
for case, release, source, versions, reboot in cases:
    names = ["edk2 (source version)"]
    if source == "openssl":
        names = ["openssl", "libssl3" if release == "22.04" else "libssl3t64"]
    floor = floors[release, source]
    rows = []
    for name, installed in zip(names, versions, strict=True):
        args = [dpkg, "--compare-versions", installed, "ge", floor]
        code = subprocess.run(args).returncode
        if code not in (0, 1):
            sys.exit(f"dpkg comparison failed: {code}")
        rows.append(dict(package=name, argv=args, exit=code))
    meets = all(row["exit"] == 0 for row in rows)
    deployment = "update-required"
    if meets and source == "edk2":
        deployment = "firmware-deployment-unassessed"
    elif meets:
        deployment = "fixture-complete" if reboot else "reboot-evidence-missing"
    print(json.dumps(dict(case=case, release=release, source=source, comparisons=rows,
                          meets=meets, synthetic_post_update_reboot=reboot, deployment=deployment)))

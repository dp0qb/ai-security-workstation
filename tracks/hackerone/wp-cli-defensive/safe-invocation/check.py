"""Deterministic static review of one owned local WP-CLI v2.12.0 invocation plan."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

PIN="03d30d4138d12b4bffd8b507b82e56e129e0523f"
ARGV=["--skip-packages","--skip-plugins","--skip-themes","--version"]
CLEAN_CONFIG=b"{}\n"
ENV={"HOME":"home","WP_CLI_CONFIG_PATH":"global.yml","WP_CLI_PACKAGES_DIR":"packages",
     "WP_CLI_CACHE_DIR":"cache","PATH":"/usr/bin:/bin","LC_ALL":"C"}
PROPOSED={"scope":"owned-offline-static-plan","executable":"/usr/bin/wp","cwd":"work","argv":ARGV,"environment":ENV,
          "environment_mode":"replace_not_merge","network":"must_be_isolated_separately","wp_cli_commit":PIN}
SECTIONS=("home","work","packages","cache")
PROJECT=("wp-cli.local.yml","wp-cli.yml")
WP_BOOTSTRAP=("wp-load.php","wp-config.php","wp-settings.php")


class Rejected(Exception):
    pass


def dedup(pairs):
    obj=dict(pairs)
    if len(obj)!=len(pairs):
        raise Rejected("duplicate_plan_key")
    return obj


def owned(path, expected):
    try:
        info=path.lstat()
    except OSError:
        raise Rejected("required_local_path_missing") from None
    kind=stat.S_ISDIR if expected=="dir" else stat.S_ISREG
    allowed=0o700 if expected=="dir" else 0o600
    if not kind(info.st_mode) or info.st_uid!=os.geteuid() or stat.S_IMODE(info.st_mode)&~allowed:
        raise Rejected("nonprivate_nonowned_or_symlink_path")


def read(path):
    owned(path,"file")
    try:
        with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK),"rb") as file:
            info=os.fstat(file.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_uid!=os.geteuid() or stat.S_IMODE(info.st_mode)&~0o600:
                raise Rejected("file_changed_during_open")
            buf=file.read(4097)
    except OSError:
        raise Rejected("local_file_unavailable") from None
    if len(buf)>4096:
        raise Rejected("file_too_large")
    return buf


def exists_lexically(path):
    try:
        path.lstat()
        return True
    except FileNotFoundError:
        return False
    except OSError:
        raise Rejected("cannot_exclude_unexpected_ancestor_input") from None


def check(root):
    absolute=root.absolute()
    if absolute.resolve()!=absolute:
        raise Rejected("root_must_be_canonical_and_not_symlinked")
    owned(absolute,"dir")
    if {x.name for x in absolute.iterdir()}!=set(SECTIONS)|{"plan.json","global.yml"}:
        raise Rejected("unapproved_root_inventory")
    for name in SECTIONS:
        directory=absolute/name
        owned(directory,"dir")
        if any(directory.iterdir()):
            raise Rejected("home_work_packages_and_cache_must_be_empty")
    # WP_CLI_CONFIG_PATH only selects global config. Exclude upward project config
    # conservatively, even where upstream could stop at installation boundary.
    cwd=absolute/"work"
    for candidate in (cwd,*cwd.parents):
        if any(exists_lexically(candidate/x) for x in PROJECT+WP_BOOTSTRAP):
            raise Rejected("unexpected_ancestor_wp_config_or_bootstrap")
    body=read(absolute/"global.yml")
    if body!=CLEAN_CONFIG:
        raise Rejected("only_exact_empty_global_mapping_allowed")
    raw=read(absolute/"plan.json")
    try:
        plan=json.loads(raw,object_pairs_hook=dedup)
    except (UnicodeDecodeError,ValueError):
        raise Rejected("invalid_invocation_plan") from None
    if plan!=PROPOSED:
        raise Rejected("plan_must_match_fixed_readonly_allowlist")
    return {"status":"static_plan_matches_owned_offline_policy","checked_wp_cli_pin":PIN,
            "source_keys":["global_empty_mapping","empty_home_work_packages_cache","no_upward_project_or_wp_files",
                           "fixed_readonly_argv","exact_replacement_environment"],
            "global_config_sha256":hashlib.sha256(body).hexdigest(),"plan_sha256":hashlib.sha256(raw).hexdigest(),
            "wp_cli_executed":False,"runtime_or_source_binary_verified":False,"network_isolation_verified":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("owned_root",type=Path)
    args=parser.parse_args()
    try:
        answer=check(args.owned_root)
        rc=0
    except Rejected as exc:
        answer={"status":"blocked","reason":str(exc),"wp_cli_executed":False}
        rc=1
    except (OSError,RuntimeError,ValueError):
        answer={"status":"blocked","reason":"filesystem_or_plan_error","wp_cli_executed":False}
        rc=1
    print(json.dumps(answer,indent=2,sort_keys=True))
    return rc


if __name__=="__main__":
    sys.exit(main())

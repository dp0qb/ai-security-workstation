"""Official KEV caller: acquire a durable date claim, then collect at most once."""
import datetime as dt
from http.client import HTTPException
import os
from pathlib import Path
import re
import sqlite3
from urllib.request import Request, build_opener
from zoneinfo import ZoneInfo

import formal_collect
import kev_digest as digest


REF_API = "https://api.github.com/repos/dp0qb/ai-security-workstation/git/refs"
TIMEZONE = ZoneInfo("Asia/Taipei")
CLAIM_RESPONSE_LIMIT = 16 * 1024
CLAIM_SOCKET_TIMEOUT = 8


def local_day():
    return dt.datetime.now(TIMEZONE).date().isoformat()


def create_date_ref(day, commit, token):
    ref = f"refs/heads/cisa-admission/v1/{day}"
    payload = digest.canonical({"ref": ref, "sha": commit}).encode("ascii")
    request = Request(REF_API, data=payload, method="POST", headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    try:
        # No redirect, TLS verification is on by default; no GET or update.
        with build_opener(digest.NoRedirect()).open(request, timeout=CLAIM_SOCKET_TIMEOUT) as response:
            if response.status != 201:
                return False
            raw = response.read(CLAIM_RESPONSE_LIMIT + 1)
        if len(raw) > CLAIM_RESPONSE_LIMIT:
            return False
        result = digest.decode(raw)
        return (isinstance(result, dict) and result.get("ref") == ref
                and isinstance(result.get("object"), dict)
                and result["object"].get("type") == "commit"
                and result["object"].get("sha") == commit)
    except (OSError, HTTPException, ValueError):
        # No raw exceptions (proxy or Authorization details); an unknown
        # create outcome is never promoted to ownership by reading the ref.
        return False


def run(input_checkpoint, output_dir, commit):
    if re.fullmatch(r"[0-9a-f]{40}", commit) is None:
        raise digest.Invalid("formal_invalid_commit")
    token = os.environ.pop("KEV_GITHUB_REF_TOKEN", "")
    if not token or re.fullmatch(r"[A-Za-z0-9_.-]{1,512}", token) is None:
        raise digest.Invalid("formal_claim_credential_unavailable")
    if not Path(input_checkpoint).is_file() or Path(output_dir).exists() or Path(output_dir).is_symlink():
        raise digest.Invalid("formal_paths_invalid")
    day = local_day()
    if not create_date_ref(day, commit, token):
        return {"outcome": "not_admitted", "day": day}
    if local_day() != day:
        return {"outcome": "claimed_day_elapsed", "day": day}
    # Only this caller owns the shared date claim. The in-collector CONNECT
    # retry is the only retry; no path removes the claim or retries the job.
    return {**formal_collect.collect(input_checkpoint, output_dir), "day": day}


def main():
    parser = digest.DigestParser(description=__doc__)
    parser.add_argument("--input-checkpoint", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--release-commit", required=True)
    args = parser.parse_args()
    try:
        result = run(args.input_checkpoint, args.output_dir, args.release_commit)
    except digest.Invalid as exc:
        result = {"outcome": "failed", "error": str(exc)}
    except (OSError, OverflowError, sqlite3.Error):
        result = {"outcome": "failed", "error": "local_operation_failed"}
    print(digest.canonical(result))
    return 0 if result["outcome"] in {"imported", "unchanged"} else 1


if __name__ == "__main__":
    raise SystemExit(main())

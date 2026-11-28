"""Consume a trusted connector handoff in a private staging directory."""
import argparse
from contextlib import closing
import hashlib
from pathlib import Path
import shutil
import sqlite3
import tempfile

import kev_digest as kev


CATALOG = "known_exploited_vulnerabilities.json"


def render(raw, previous, blob, sha256):
    header = f"blob {len(raw)}\0".encode("ascii")
    if hashlib.sha1(header + raw).hexdigest() != blob or hashlib.sha256(raw).hexdigest() != sha256:
        raise kev.Invalid("catalog_hash_mismatch")
    with closing(kev.connect(":memory:")) as db:
        kev.restore(db, previous)
        if previous["version"] != 3 or previous["jobs"]:
            raise kev.Invalid("requires_clean_v3")
        job = db.execute("INSERT INTO queue(source) VALUES (?)", (kev.CURRENT,)).lastrowid
        result = kev.process(db, current_bytes=raw)
        if result["outcome"] == "failed":
            raise kev.Invalid(result["error"])
        if previous["provenance"]["raw_sha256"] == sha256:
            # Preserve the last published diff and its queue cursor on replay.
            state = previous
            job = state["run"]["queue_id"]
        else:
            state = kev.checkpoint(db)
        report = kev.report(db, job)
    checkpoint = kev.canonical(state) + "\n"
    if len(checkpoint.encode()) > kev.LIMIT:
        raise kev.Invalid("checkpoint_too_large")
    manifest = {
        "source": kev.CURRENT, "git_blob": blob, "raw_sha256": sha256,
        "catalog_version": state["provenance"]["catalog_version"],
        "count": state["provenance"]["source_count"], "job_id": job,
        "snapshot_sha256": state["run"]["snapshot"],
        "checkpoint_sha256": hashlib.sha256(checkpoint.encode()).hexdigest(),
        "report_sha256": hashlib.sha256(report.encode()).hexdigest(),
    }
    return {"checkpoint.json": checkpoint, "latest.zh-TW.md": report,
            "manifest.json": kev.canonical(manifest) + "\n"}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--git-blob", required=True)
    parser.add_argument("--raw-sha256", required=True)
    args = parser.parse_args()
    try:
        raw = kev.offline(CATALOG, nofollow=True)
        previous = kev.decode(kev.offline("checkpoint.json", nofollow=True))
        outputs = render(raw, previous, args.git_blob, args.raw_sha256)
        directory = Path(tempfile.mkdtemp(prefix="kev-result-", dir="/tmp"))
        try:
            for name, content in outputs.items():
                kev.write_output(directory / name, content)
        except BaseException:
            shutil.rmtree(directory)
            raise
    except (kev.Invalid, OSError, sqlite3.Error, OverflowError) as exc:
        print(kev.canonical({"error": str(exc) if isinstance(exc, kev.Invalid) else "local_operation_failed"}))
        return 1
    print(directory)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Collect once after the formal coordinator acquires the GitHub date claim."""
import argparse
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import tempfile

import kev_digest as digest


def collect(input_checkpoint, output_dir):
    # Inputs and results are deliberately separate. Publish only a fully
    # verified result; a crash may leave a temporary directory, never a receipt.
    output = Path(output_dir)
    if output.exists() or output.is_symlink():
        raise digest.Invalid("formal_output_exists")
    raw = digest.decode(digest.offline(input_checkpoint))
    with closing(digest.connect(":memory:")) as db:
        digest.restore(db, raw)
        if digest.live_evidence(db) is None:
            raise digest.Invalid("formal_last_good_missing")
        if db.execute("SELECT 1 FROM queue WHERE status='pending' LIMIT 1").fetchone():
            raise digest.Invalid("formal_pending_conflict")
        job = db.execute("INSERT INTO queue(source, path) VALUES (?, NULL)", (digest.CURRENT,)).lastrowid
        result = digest.process(db, download_diagnostics=True, proxy_connect_retry=True)
        if result["queue_id"] != job or result["outcome"] not in {"imported", "unchanged"}:
            return result
        checkpoint = digest.checkpoint(db)
        report = digest.report(db, job)
        if len(digest.canonical(checkpoint)) + 1 > digest.LIMIT:
            raise digest.Invalid("checkpoint_too_large")
    with closing(digest.connect(":memory:")) as check:
        digest.restore(check, checkpoint)
        if digest.checkpoint(check) != checkpoint or digest.report(check, job) != report:
            raise digest.Invalid("formal_readback_mismatch")
    with tempfile.TemporaryDirectory(prefix=".kev-formal-", dir=output.parent) as tmp:
        staging = Path(tmp) / "results"
        staging.mkdir()
        for name, contents in {
            "checkpoint.json": digest.canonical(checkpoint) + "\n",
            "report.md": report,
            "result.json": digest.canonical(result) + "\n",
        }.items():
            digest.write_output(staging / name, contents)
        os.rename(staging, output)
    return result


def main():
    parser = digest.DigestParser(description=__doc__)
    parser.add_argument("--input-checkpoint", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()
    try:
        result = collect(args.input_checkpoint, args.output_dir)
    except digest.Invalid as exc:
        result = {"outcome": "failed", "error": str(exc)}
    except (OSError, OverflowError, sqlite3.Error):
        result = {"outcome": "failed", "error": "local_operation_failed"}
    print(digest.canonical(result))
    return 1 if result["outcome"] == "failed" else 0


if __name__ == "__main__":
    raise SystemExit(main())

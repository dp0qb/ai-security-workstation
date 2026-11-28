"""Consume a trusted connector handoff in a private staging directory."""
import argparse
from contextlib import closing
import datetime as dt
import hashlib
from pathlib import Path
import re
import shutil
import sqlite3
import tempfile

import kev_digest as kev


CATALOG = "known_exploited_vulnerabilities.json"
TAIPEI = dt.timezone(dt.timedelta(hours=8))
MAX_PROOF_AGE = dt.timedelta(minutes=15)


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def prepare_receipt(outputs, details, args, prior_bytes, proof_bytes, previous_bytes, now=None):
    if not all(isinstance(v, str) and re.fullmatch(r"[0-9a-f]{40}", v)
               for v in (args.code_sha, args.state_base_sha)):
        raise kev.Invalid("invalid_receipt_identity")
    prior = kev.decode(prior_bytes)
    proof = kev.decode(proof_bytes)
    manifest = kev.decode(outputs["manifest.json"].encode())
    if not isinstance(prior, dict) or not isinstance(proof, dict):
        raise kev.Invalid("invalid_receipt_inputs")
    if set(proof) != {"source", "observed_utc", "git_blob", "raw_sha256"} or any(
            manifest[key] != proof[key] for key in ("source", "git_blob", "raw_sha256")):
        raise kev.Invalid("collection_proof_mismatch")
    observed = kev.timestamp(proof["observed_utc"])
    now = now if now is not None else dt.datetime.now(dt.timezone.utc)
    if observed > now or (args.receipt_mode == "formal" and
                          (now - observed > MAX_PROOF_AGE or
                           now.astimezone(TAIPEI).date() != observed.astimezone(TAIPEI).date())):
        raise kev.Invalid("stale_collection_proof")
    date = observed.astimezone(TAIPEI).date().isoformat()
    if prior.get("report_sha256") != details["prior_report_sha256"] or (
            prior.get("checkpoint_sha256") != sha256_bytes(previous_bytes)):
        raise kev.Invalid("prior_outputs_mismatch")
    if details["report_reused"] and manifest["checkpoint_sha256"] != prior["checkpoint_sha256"]:
        raise kev.Invalid("prior_checkpoint_not_canonical")
    prior_date = prior.get("local_date_utc8")
    kev.valid_date(prior_date)
    if prior_date > date:
        raise kev.Invalid("prior_receipt_from_future")
    prefix = "kev-" if args.receipt_mode == "formal" else "rehearsal-kev-"
    run_id = prefix + date
    statuses = ("candidate", "success") if args.receipt_mode == "formal" else ("candidate",)
    if prior.get("run_id") == run_id:
        comparable = ("source", "git_blob", "raw_sha256", "catalog_version",
                      "snapshot_sha256", "job_id", "report_sha256", "checkpoint_sha256")
        old_counts = prior.get("counts")
        if (prior_date != date or prior.get("receipt_version") != 1 or
                prior.get("receipt_mode") != args.receipt_mode or
                prior.get("code_sha") != args.code_sha or prior.get("status") not in statuses or
                not isinstance(old_counts, dict) or set(old_counts) != {"total", "new", "changed", "removed"} or
                any(type(value) is not int or value < 0 for value in old_counts.values()) or
                old_counts["total"] != details["counts"]["total"] or
                not isinstance(prior.get("report_reused"), bool) or
                prior.get("release") != details["release"] or
                not re.fullmatch(r"[0-9a-f]{40}", prior.get("state_base_sha")
                                 if isinstance(prior.get("state_base_sha"), str) else "") or
                not re.fullmatch(r"[0-9a-f]{64}", prior.get("collection_proof_sha256")
                                 if isinstance(prior.get("collection_proof_sha256"), str) else "") or
                any(prior.get(key) != manifest.get(key) for key in comparable)):
            raise kev.Invalid("same_day_receipt_conflict")
        original_observed = kev.timestamp(prior.get("at_utc"))
        if original_observed > now or original_observed.astimezone(TAIPEI).date().isoformat() != date:
            raise kev.Invalid("same_day_receipt_conflict")
        if prior["report_reused"] and any(old_counts[key] for key in ("new", "changed", "removed")):
            raise kev.Invalid("same_day_receipt_conflict")
        return prior_bytes.decode("utf-8")
    if prior_date == date and prior.get("receipt_mode") == args.receipt_mode:
        raise kev.Invalid("same_day_receipt_conflict")
    manifest.update(
        receipt_version=1, receipt_mode=args.receipt_mode, status="candidate",
        run_id=run_id, local_date_utc8=date, at_utc=observed.isoformat(),
        collection_proof_sha256=sha256_bytes(proof_bytes),
        code_sha=args.code_sha, state_base_sha=args.state_base_sha,
        release=details["release"], counts=details["counts"],
        report_reused=details["report_reused"],
    )
    return kev.canonical(manifest) + "\n"


def render(raw, previous, blob, sha256, *, details=None):
    header = f"blob {len(raw)}\0".encode("ascii")
    if hashlib.sha1(header + raw).hexdigest() != blob or hashlib.sha256(raw).hexdigest() != sha256:
        raise kev.Invalid("catalog_hash_mismatch")
    with closing(kev.connect(":memory:")) as db:
        kev.restore(db, previous)
        if previous["version"] != 3 or previous["jobs"]:
            raise kev.Invalid("requires_clean_v3")
        if details is not None:
            details["prior_report_sha256"] = sha256_bytes(kev.report(db, previous["run"]["queue_id"]).encode())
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
        if details is not None:
            details.update(
                report_reused=previous["provenance"]["raw_sha256"] == sha256,
                release={"version": state["provenance"]["catalog_version"],
                         "released_utc": state["provenance"]["released_utc"]},
                counts={"total": result["count"], "new": result["new"],
                        "changed": result["changed"], "removed": result["removed"]},
            )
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
    parser.add_argument("--receipt-mode", choices=("rehearsal", "formal"))
    parser.add_argument("--code-sha")
    parser.add_argument("--state-base-sha")
    args = parser.parse_args()
    if bool(args.receipt_mode) != bool(args.code_sha and args.state_base_sha) or (
            not args.receipt_mode and (args.code_sha or args.state_base_sha)):
        parser.error("receipt mode, code SHA and state base SHA must be provided together")
    try:
        raw = kev.offline(CATALOG, nofollow=True)
        previous_bytes = kev.offline("checkpoint.json", nofollow=True)
        previous = kev.decode(previous_bytes)
        details = {} if args.receipt_mode else None
        outputs = render(raw, previous, args.git_blob, args.raw_sha256, details=details)
        if args.receipt_mode:
            outputs["manifest.json"] = prepare_receipt(
                outputs, details, args, kev.offline("prior-manifest.json", nofollow=True),
                kev.offline("collection-proof.json", nofollow=True), previous_bytes,
            )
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

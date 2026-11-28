"""Offline handoff prototype. Never declares applicability or closes a ticket."""
import hashlib
import json
from pathlib import Path
import re
import sys

APPROVED_SHA = "959c8302f30cef413755d54db79eda74e1ccec086c12cbf1741494d97eab06b9"
KEYS = {"case", "advisory", "label", "component", "mapping_ref", "version",
        "line", "channel", "version_ref", "completion_ref"}
TRIPLET = re.compile(r"(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})")


class Invalid(ValueError):
    pass


def load(path, expected=None):
    with Path(path).open("rb") as source:
        data = source.read(65537)
    if len(data) > 65536:
        raise Invalid("input_too_large")
    if expected and hashlib.sha256(data).hexdigest() != expected:
        raise Invalid("approved_fact_digest_mismatch")
    try:
        return json.loads(data)
    except (ValueError, RecursionError):
        raise Invalid("invalid_json") from None


def triplet(version):
    m = TRIPLET.fullmatch(version or "")
    return tuple(map(int, m.groups())) if m else None


def check_cases(rows):
    if not isinstance(rows, list) or not 1 <= len(rows) <= 50:
        raise Invalid("invalid_case_batch")
    unique = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != KEYS:
            raise Invalid("invalid_case_schema")
        if any(not (v is None or isinstance(v, str) and len(v) <= 100) for v in row.values()):
            raise Invalid("invalid_case_schema")
        if not re.fullmatch(r"R[0-9]{2}", row["case"] or "") or row["case"] in unique:
            raise Invalid("invalid_case_id")
        if not re.fullmatch(r"CVE-[0-9]{4}-[0-9]{4,8}", row["advisory"] or ""):
            raise Invalid("invalid_advisory_id")
        unique.add(row["case"])


def review(row, facts):
    cid = row["case"]
    adv = facts["advisories"].get(row["advisory"])
    out = {"case": cid, "advisory": row["advisory"], "status": "human_confirmation",
           "human_required": True}
    def stop(reason):
        return out | {"reason": reason}
    if not adv:
        return stop("advisory_not_in_frozen_facts")
    key = facts["mappings"].get(row["mapping_ref"], {}).get(row["label"])
    if key is None or key != row["component"] or key != adv["component"]:
        return stop("no_approved_exact_component_mapping")
    out.update({"component": key, "source": adv["source"], "source_fact": adv["fact_ref"],
                "facts_reviewed_on": facts["reviewed_on"], "mapping_ref": row["mapping_ref"]})
    if row["channel"] != "upstream":
        return stop("packaging_or_backport_needs_vendor_review")
    observed = triplet(row["version"])
    if not observed or row["version_ref"] != "synthetic-version-" + cid.lower():
        return stop("version_or_version_provenance_unconfirmed")
    line = f"{observed[0]}.{observed[1]}"
    minimum = adv["release_lines"].get(line)
    if line != row["line"] or not minimum or adv["comparator"] != "upstream-final-triplet":
        return stop("release_line_not_confirmed")
    out.update({"release_line": line, "minimum_version": minimum,
                "comparator": adv["comparator"], "version_ref": row["version_ref"]})
    if observed < triplet(minimum):
        return out | {"status": "review_patch_candidate", "reason": "below_same_line_floor"}
    if adv["completion"]:
        if row["completion_ref"] != "synthetic-completion-" + cid.lower():
            return stop("vendor_required_completion_unconfirmed")
        out["completion_ref"] = row["completion_ref"]
    return out | {"status": "review_version_boundary_met",
                  "reason": "floor_and_required_synthetic_markers_present" if adv["completion"] else "same_line_floor_met"}


def main(argv):
    if len(argv) != 3:
        raise Invalid("expected_facts_file_and_cases_file")
    facts = load(argv[1], APPROVED_SHA)
    rows = load(argv[2])
    check_cases(rows)
    print(json.dumps([review(row, facts) for row in rows], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main(sys.argv)
    except (Invalid, OSError) as exc:
        print(str(exc) if isinstance(exc, Invalid) else "local_input_error", file=sys.stderr)
        sys.exit(2)

"""Parse and reconcile benign synthetic final/early HTTP status evidence offline."""
import argparse
from collections import Counter, defaultdict
import json
import sys

ROLES = {("client", "final"), ("origin", "final"), ("native", "early")}
FINAL = {("client", "final"), ("origin", "final")}

def name(value):
    return type(value) is str and bool(value) and value == value.strip()

def key(value):
    if type(value) is dict and name(value.get("batch")) and name(value.get("request")):
        return value["batch"], value["request"]
    return None

def identity(k):
    return dict(zip(("batch", "request"), k)) if k else None

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def reconcile(doc):
    require(type(doc) is dict and type(doc.get("schema")) is int
            and doc["schema"] == 1 and doc.get("synthetic") is True, "expected synthetic schema 1")
    roster = doc.get("roster")
    require(type(roster) is list and bool(roster) and all(key(r) for r in roster), "invalid roster")
    keys = {key(r) for r in roster}
    require(len(keys) == len(roster), "duplicate roster identity")
    roles = doc.get("expectedStreamRoles")
    require(type(roles) is list and all(type(r) is list and len(r) == 2 and
            all(name(x) for x in r) and tuple(r) in ROLES for r in roles), "invalid expectedStreamRoles")
    expected = set(map(tuple, roles))
    require(FINAL <= expected and len(expected) == len(roles), "expected distinct roles with both finals")
    cases = doc.get("cases")
    require(type(cases) is list and bool(cases) and all(type(c) is dict and name(c.get("caseId")) and
            type(c.get("observations")) is list for c in cases), "invalid cases")
    require(len({c["caseId"] for c in cases}) == len(cases), "duplicate caseId")

    return {"schema":1, "cases":[reconcile_case(case, keys, expected)
                                for case in sorted(cases, key=lambda c:c["caseId"])]}

def reconcile_case(case, keys, expected):
    values = defaultdict(Counter)
    locations = defaultdict(set)
    rejects, suspect, unexpected = [], set(), set()
    for obs in case["observations"]:
        k = key(obs)
        o = obs if type(obs) is dict else {}
        event = o.get("event")
        event = event if name(event) else None
        if event and k:
            locations[event].add(k)
        if k and k not in keys:
            unexpected.add(k)
        source, phase, status = (o.get(f) for f in ("source", "phase", "status"))
        role = (source, phase) if name(source) and name(phase) else None
        errors = []
        if not k: errors.append("invalid_identity")
        elif k not in keys: errors.append("unexpected_identity")
        if not event: errors.append("invalid_event")
        if role not in expected: errors.append("unexpected_role")
        if type(status) is not int or not 100 <= status <= 599: errors.append("invalid_status")
        elif role in FINAL and status < 200: errors.append("informational_status_in_final_role")
        if errors:
            if k in keys: suspect.add(k)
            rejects.append({"caseId":case["caseId"],"identity":identity(k),"event":event,"reasons":errors})
            continue
        # Exact equality includes extension fields; the enclosing case is not part of the observation.
        exact = json.dumps(o, sort_keys=True, ensure_ascii=True, separators=(",", ":"))
        values[k][(event, source, phase, status, exact)] += 1

    def entry(candidate, count):
        event, source, phase, status, _ = candidate
        return {"event":event,"source":source,"phase":phase,"status":status,"replayCount":count-1}

    # Conflict details include observed statuses/roles on every eligible claimed identity.
    reused = {}
    for event, loc in sorted(locations.items()):
        if len(loc) > 1:
            reused[event] = [{"identity":identity(k),"observations":[entry(c,n) for c,n in
                sorted(values[k].items()) if c[0] == event]} for k in sorted(loc)]

    output, missing = [], []
    for k in sorted(keys):
        candidates = values[k]
        if not candidates: missing.append(k)
        streams, events = defaultdict(list), defaultdict(list)
        for c, n in sorted(candidates.items()):
            streams[c[1:3]].append(entry(c,n))
            events[c[0]].append(entry(c,n))
        conflicts = []
        for event, claims in reused.items():
            if k in locations[event]:
                conflicts.append({"reason":"event_reused_across_identities","event":event,"claims":claims})
        for event, entries in sorted(events.items()):
            if len(entries) > 1:
                conflicts.append({"reason":"conflicting_event_copies","event":event,"observations":entries})
        for role, entries in sorted(streams.items()):
            if len({e["status"] for e in entries}) > 1:
                conflicts.append({"reason":"conflicting_role_status","role":list(role),"observations":entries})

        absent = expected - streams.keys()
        if conflicts or k in suspect or absent & FINAL:
            label = "insufficient"
            reasons = (["conflict"] if conflicts else []) + (["quarantine"] if k in suspect else []) + (
                       ["missing_final"] if absent & FINAL else [])
        else:
            statuses = {role: entries[0]["status"] for role, entries in streams.items()}
            client, origin = (statuses[r] for r in (("client", "final"), ("origin", "final")))
            reasons = []
            if client != origin: reasons.append("final_status_mismatch")
            early = statuses.get(("native", "early"))
            if early is not None and (early != client or early != origin):
                reasons.append("early_final_status_mismatch")
            if reasons: label = "discrepancy"
            elif absent: label, reasons = "insufficient", ["missing_expected_role"]
            else: label, reasons = "clean", ["statuses_agree"]
        output.append({"identity":identity(k), "label":label, "reasons":reasons,
            "evidence":[entry(c,n) for c,n in sorted(candidates.items())],
            "missingStreamRoles":sorted(map(list, absent)), "conflicts":conflicts})

    clean = not rejects and not unexpected and all(r["label"] == "clean" for r in output)
    return {"caseId":case["caseId"],"overallClean":clean,"requests":output,
            "quarantined":sorted(rejects, key=lambda item:json.dumps(item, sort_keys=True)),
            "missingRequestIdentities":[identity(k) for k in missing],
            "unexpectedRequestIdentities":[identity(k) for k in sorted(unexpected)]}

def strict_object(pairs):
    obj = {}
    for k, v in pairs:
        require(k not in obj, "duplicate JSON member")
        obj[k] = v
    return obj

def invalid_constant(_):
    raise ValueError("non-JSON numeric constant")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", default="-", help="JSON file, or - for stdin")
    args = parser.parse_args()
    try:
        kwargs = dict(object_pairs_hook=strict_object, parse_constant=invalid_constant)
        if args.input == "-":
            doc = json.load(sys.stdin, **kwargs)
        else:
            with open(args.input, encoding="utf-8") as f:
                doc = json.load(f, **kwargs)
        print(json.dumps(reconcile(doc), sort_keys=True, indent=2))
    except (OSError, ValueError) as exc:
        print(f"Invalid evidence: {exc}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())

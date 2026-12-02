"""Print a complete packet only after validation against a trusted approval ledger."""
import json
import sys
from pathlib import Path


def require(ok):
    if not ok:
        raise ValueError


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def read(path):
    return json.loads(Path(path).read_bytes(), object_pairs_hook=unique)


def fields(obj, names):
    require(type(obj) is dict and set(obj) == set(names.split()))


def strings(values):
    require(all(type(v) is str and v.strip() for v in values))


def export(archive, approvals):
    fields(archive, 'facts internal_id raw_evidence')
    strings([archive['internal_id']])
    require(type(archive['raw_evidence']) is list)
    strings(archive['raw_evidence'])
    require(type(approvals) is list and type(archive['facts']) is list)
    allowed = {}
    for fact in approvals:
        fields(fact, 'fact_id statement source conditions')
        strings([fact['fact_id'], fact['statement'], fact['source']])
        require(type(fact['conditions']) is list and fact['conditions'])
        strings(fact['conditions'])
        require(fact['fact_id'] not in allowed)
        allowed[fact['fact_id']] = fact

    packet = []
    seen = set()
    for record in archive['facts']:
        fields(record, 'classification fact')
        require(record['classification'] == 'approved_public')
        fact = record['fact']
        fields(fact, 'fact_id statement source conditions')
        key = fact['fact_id']
        require(type(key) is str and key not in seen and key in allowed)
        require(fact == allowed[key])
        seen.add(key)
        packet.append(allowed[key])
    return {'facts': packet}


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: python3 export.py ARCHIVE APPROVALS')
    try:
        output = json.dumps(export(read(sys.argv[1]), read(sys.argv[2])),
                            ensure_ascii=True, sort_keys=True, allow_nan=False)
    except (ValueError, OSError, RecursionError):
        print('Export rejected.', file=sys.stderr)
        sys.exit(2)
    print(output)

import base64
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
import re

ROOT = Path(__file__).resolve().parent
RECORD = 'fixture_grove-1.0.dist-info/RECORD'


def check(profile):
    rows = []
    directory = ROOT / profile
    record = directory / RECORD
    if directory.is_symlink() or record.parent.is_symlink() or record.is_symlink():
        raise ValueError('Out-of-scope RECORD path')
    with record.open(encoding='utf-8', newline='') as f:
        for line, (path, expected_hash, expected_size) in enumerate(csv.reader(f), 1):
            rel = PurePosixPath(path)
            actual_hash = actual_size = None
            present = None
            h = s = 'unavailable'
            if not path or rel.is_absolute() or '..' in rel.parts or '\\' in path:
                h = s = 'out_of_scope'
            else:
                full = directory
                for component in rel.parts:
                    full = full / component
                    if full.is_symlink():
                        break
                else:
                    present = full.is_file()
                    if present:
                        data = full.read_bytes()
                        actual_hash = 'sha256=' + base64.urlsafe_b64encode(
                            hashlib.sha256(data).digest()).decode('ascii').rstrip('=')
                        actual_size = len(data)
                        if expected_hash:
                            if re.fullmatch(r'sha256=[A-Za-z0-9_-]{43}', expected_hash):
                                h = 'matching' if expected_hash == actual_hash else 'mismatch'
                            else:
                                h = 'unsupported_or_invalid'
                        else:
                            h = 'omitted'
                        if expected_size:
                            if re.fullmatch(r'[0-9]+', expected_size):
                                s = 'matching' if int(expected_size) == actual_size else 'mismatch'
                            else:
                                s = 'invalid'
                        else:
                            s = 'omitted'
                if present is None:
                    h = s = 'out_of_scope'
            rows.append(dict(line=line, path=path, present=present, self_row=rel.as_posix() == RECORD,
                             expected_hash=expected_hash or None, expected_size=expected_size or None,
                             actual_hash=actual_hash, actual_size=actual_size, hash_check=h, size_check=s))
    issue = any(r['present'] is not True or any(r[field] not in {'omitted', 'matching'}
                for field in ('hash_check', 'size_check')) for r in rows)
    return dict(profile=profile, record=RECORD, rows=rows,
                conclusion='record_disagreement' if issue else 'all_supplied_checks_match',
                next_step=('Have the owner compare the discordant row and file with an independently trusted local baseline; preserve fixture unchanged.'
                           if issue else 'Preserve the snapshot; ask for a trusted baseline only if stronger assurance is required.'),
                limits='Consistency of recorded local bytes only. Empty cells, including the self-row cells, supply no comparison; unlisted files, provenance, authenticity, intent, compromise, and vulnerability were not established.')


if __name__ == '__main__':
    print(json.dumps([check(p) for p in ('plant', 'shell')], indent=2, sort_keys=True))

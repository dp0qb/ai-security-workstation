# Verification record

- A2–A3 at a1ebd85f169e4fff51ac6ea2f3b19237e6419664. Nine offline unittest regressions passed.
- A4/A8. Twelve offline unittest regressions passed via
  `python3 -m unittest discover -s tests -v`. The three added tests cover
  release advancement, rollback and conflict after restore, empty CLI file
  input, deterministic canonical matching and raw-hash tamper rejection.
- The normal digest CLI restored the legacy comparison, read the fixed live
  source twice, and wrote the version 3 checkpoint and job 4 report.
- The normal digest CLI restored version 3 in a fresh database and produced
  the original report byte for byte. A malformed offline enqueue returned
  exit 1 with `invalid_json` and left the report byte-identical.
- The normal decision-pack CLI reproduced the committed sample using the
  pinned comparison file. That file matched the captured current feed bytes.
  Four synthetic assets yielded six candidates across three assets.
- Git content checks covered the inherited tree and staged branch contents.
  The checkpoints contain only normalized records, identifiers, provenance
  metadata, hashes and allowed queue state. Raw feed bytes and SQLite files
  stayed under ignored `work/`. The only inventory file is the four-row
  synthetic fixture. Credential-pattern checks yielded no matches.
- Independent fresh-workspace verification remains pending. Market testing,
  price evidence, account settlement and measured labor are unverified.

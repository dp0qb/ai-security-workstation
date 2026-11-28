# A4 live pilot and independent acceptance

On 2026-11-28, Git transport reported `refs/heads/develop` as the default CISA
mirror branch and `2e72167134c741e68926dacbbb632ab543b28f13` at its head.
The mirror license states CC0 1.0 for the catalog, with third-party links
subject to their own terms. [Mirror](https://github.com/cisagov/kev-data) · [License](https://github.com/cisagov/kev-data/blob/develop/LICENSE)

| Job | Result | Captured UTC | CVEs | New / changed / removed |
| --- | --- | --- | ---: | --- |
| 3 | Unchanged vs pinned comparison, live provenance established | 2026-11-28 11:04:51.192876 | 1,808 | 0 / 0 / 0 |
| 4 | Unchanged replay | 2026-11-28 11:04:51.639578 | 1,808 | 0 / 0 / 0 |
| 5, recovery copy | Offline malformed JSON, exit 1, `invalid_json` | 2026-11-28 | 1,808 retained | No state advance |

Both live jobs saw CISA version `2026.11.27`, released
`2026-11-27T18:03:12.573300+00:00`, and raw SHA-256
`05be4bfcfd70004c57756f02231e308e4273cd0c0ae513695c91bf45de483b3d`.
The two calls used the CLI's fixed raw mirror URL. The normalized digest is
`af9f6e6d370e2943db8bafb5e55b9c41043d7ed544b3d47293ecfaf8c03ecc89`.
Job 4's report matched byte for byte after checkpoint restore and again after
the offline failure. Run 5 was isolated in a recovery copy. [Current source](https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.json)

Regression results for this checkpoint are recorded in [verification](verification.md).
The network test observed a stable release. Automated offline tests cover actual
forward advancement, stale and conflicting release rejection, invalid metadata,
pinned-job rejection after a live release, and restore of the release guard.
For a live baseline, an unchanged catalog version must match both the recorded
raw SHA-256 and the normalized snapshot. A later release timestamp does not
authorize a same-version revision. A failed job records `conflicting_release`.
Before retrying a purported official revision, have an operator verify the
source revision and compare its raw and normalized hashes with the successful
checkpoint. Preserve that checkpoint and report during review. A retry applies
the same checks. Accepting a verified same-version replacement requires a
separate, explicitly approved baseline change.

## Operator run

From the repository root, use a fresh isolated local database. The command
below starts from the pinned public checkpoint so the first current job is 3.

```sh
mkdir -p work
python3 kev_digest.py --db work/pilot.sqlite restore checkpoints/public.json
python3 kev_digest.py --db work/pilot.sqlite enqueue --public current
python3 kev_digest.py --db work/pilot.sqlite run
python3 kev_digest.py --db work/pilot.sqlite enqueue --public current
python3 kev_digest.py --db work/pilot.sqlite run
python3 kev_digest.py --db work/pilot.sqlite status
python3 kev_digest.py --db work/pilot.sqlite report 4 --output work/current-report.md
python3 kev_digest.py --db work/pilot.sqlite checkpoint --output work/current-checkpoint.json
```

Check release timestamps and counts from both results. If the feed advances
between calls, evaluate the second result as a new release and repeat on that
release before declaring replay verified. Only `--public current` can advance a
database with live provenance. Use a separate database for pinned or offline
experiments. Versions 1 and 2 remain readable. A legacy arbitrary offline
snapshot has no verified release ordering. For release continuity use a
committed public checkpoint as shown above. Checkpoints store hashes and
metadata as operational evidence and assume a trusted checkpoint origin.

## Independent restore and failure check

On a new workspace, verify origin and the A4 commit, run all unit tests, then
use a new database filename for each acceptance attempt. Follow the legacy
README procedure in another database to verify the A2–A3 unfinished handoff.

```sh
mkdir -p work
python3 kev_digest.py --db work/verify.sqlite restore checkpoints/live-pilot.json
python3 kev_digest.py --db work/verify.sqlite report 4 --output work/verify-before.md
cmp reports/live-pilot.zh-TW.md work/verify-before.md
printf 'invalid offline catalog\n' > work/invalid.json
python3 kev_digest.py --db work/verify.sqlite enqueue --file work/invalid.json
python3 kev_digest.py --db work/verify.sqlite run
python3 kev_digest.py --db work/verify.sqlite status
python3 kev_digest.py --db work/verify.sqlite report 4 --output work/verify-after.md
cmp work/verify-before.md work/verify-after.md
```

Expect job 5 to fail with exit 1 and `invalid_json`. Both comparisons must
succeed. Use another fresh database for the real replay check above. For a
failed current job, inspect `status`, correct the cause and use `retry JOB_ID`
then `run`, within the three-attempt limit. For schema drift, inspect the approved
public schema before updating the validator and regressions. For stale or
conflicting releases, retain the checkpoint and inspect upstream release
metadata before retrying. Preserve local evidence and record independent
results with the commit, release, hashes, counts and command outcomes.

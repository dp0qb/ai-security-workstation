---
name: defensive-kev-digest
description: Import and compare pinned public CISA KEV catalogs and generate a Traditional Chinese remediation digest.
---

Use the CLI commands in the repository README. Check the checkout origin
before making repository changes. Use a local database under `work/` and
enqueue approved catalogs in chronological order with `--public baseline`
and `--public comparison`, or with explicit authorized offline CISA JSON
files. Run once per queued job and inspect status. On failure preserve the
last successful snapshot, correct the cause and retry within the documented
attempt limit. If interrupted, run again to resume the pending job.

Generate the report for the comparison job. Treat new, changed and removed
as CISA catalog states. Do not infer applicable assets, exploitation in an
environment, or patch completion. Do not fetch catalog-embedded URLs or
include raw advisory mechanics, asset data, or operational targets.

Run the regression tests before saving results. Save only sanitized
reproducible checkpoints, verification manifests and reports. Checkpoints
carry pending and failed pinned public jobs with safe attempt codes, the
queue cursor, and the latest successful report state. Export is blocked
while an offline job is pending or failed. Keep offline inputs and paths in
the original task.

For fresh-task acceptance, follow the README handoff commands using
`checkpoints/public-unfinished.json` and an empty local database. Verify
the failed and pending job IDs and attempt counts, compare the reproduced
job 2 report byte for byte, then retry job 3 and run both jobs. Confirm
1,808 unique CVEs with zero changes on each run. Record cross-task
verification only after that separate task succeeds.

For the A4 live pilot, follow docs/a4-pilot.md. Keep pinned and offline
experiments in a separate database after a current-feed source is established.
Expect release metadata and hashes in the version 3 checkpoint and verify
replay and failure recovery. Keep source bytes in ignored local work only.
For the private Traditional Chinese decision sample, follow
docs/patch-decisions.md using the fixed synthetic inventory and the exact
bytes recorded by the checkpoint.

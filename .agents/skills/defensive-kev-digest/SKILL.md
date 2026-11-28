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
reproducible checkpoints, verification manifests and reports. For a fresh
task, restore the committed branch checkpoint into an empty local database
and compare the regenerated report with the committed report. Record
cross-task verification only after that separate task succeeds.

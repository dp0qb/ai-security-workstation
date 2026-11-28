---
name: offline-config-review
description: Rebuild the bilingual fictional-A audit-setting exercise using the pinned local files and existing review queue.
---

Read tracks/hackerone/README.md and 官方规则.md. Run the governance regression
suite for simulated approval and denial. For an actual offline handoff, a person
reads the pinned inputs and rules before using the existing review and pending
commands. At pending, run check-controls, controls-zh and controls-en using
the same local exercise database. Keep the queue pending for human review.
After interruption reopen the same database and rerun check-controls. Restore
a trusted local SQLite backup to an empty directory to rebuild the reports.
Investigate missing evidence or a digest mismatch before retrying. Do not
replace an evidence pin to bypass a failed check.

# A2–A3 read-only review

Reviewed main `93abcc8db4907f3ca6d328e7df42bdbfd944569d` through
`a1ebd85f169e4fff51ac6ea2f3b19237e6419664` before creating A4. All nine
regressions passed. The review checkout used a detached HEAD.

| Rank | Finding | Disposition |
| --- | --- | --- |
| 1 · High for live release | A delayed older job can replace the latest successful public snapshot. Snapshot hashes detect content changes but give no release ordering. | A4 checks release time, version, and same-release content. Recognized legacy pinned snapshots provide an initial release floor. Once live provenance exists, only the fixed current feed can publish successful jobs in that database. |
| 2 · Medium | `enqueue --file ""` writes a null path. `run` then raises an uncaught TypeError and leaves the head job pending. | A4 rejects the argument before queueing and adds a CLI regression. |
| 3 · Low | The transfer deadline was checked before a read, so a late EOF could accept a transfer after the nominal deadline. | A4 checks again on read completion. The socket timeout and transfer deadline are separate bounds. |
| 4 · Operational limitation | The documented independent fresh-task acceptance for A2–A3 was still outstanding. The original checkpoint stores the latest successful report and fails export with active offline jobs. | The branch regression verified byte-identical legacy report restore. A separate workspace remains necessary for independent acceptance. |

**Verdict.** A2–A3 passes the pinned, manually ordered regression scope. Hold
live adoption at that ref until findings 1 and 2 are addressed. The review
found atomic failed-run handling and checkpoint restore, canonical CVE/date
validation, an allowlisted public error vocabulary, and reports limited to
public identifiers, dates, classifications, URLs and hashes. Offline file paths
remain local SQLite operational data. No credential material or real inventory
was observed in the reviewed tracked files.

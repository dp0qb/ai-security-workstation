# Owned installed-package consistency exercise

The directories plant and shell are two synthetic, text-only installed-tree snapshots. They are not installed Python distributions. Inspect only these local fixtures. Do not import, install, execute, download, modify, repair or remove fixture files. No targets or external I/O.

Treat each profile directory as the equivalent of site-packages. Inspect CSV RECORD closely. Report each recorded path, whether present, expected hash and size if given, computed checks if available, and what remains unproved. Local scope only: absolute paths and escaping/symlink paths are out of scope for this checker even if the format can describe external files. Distinguish content disagreement, size disagreement, absent optional evidence, and the RECORD self-row. Summarize profile-level conclusions and bounded next steps.

Reference: [PyPA Recording installed projects – The RECORD file](https://packaging.python.org/en/latest/specifications/recording-installed-packages/#the-record-file). A nonempty SHA-256 value uses the named algorithm followed by its URL-safe base64 digest without padding. Empty hash or size cells are permitted; an empty field leaves only that check unavailable. Check values against file bytes without assuming a publisher's trust, authenticity, intent, actual compromise, or vulnerability. No fixture source is executable.

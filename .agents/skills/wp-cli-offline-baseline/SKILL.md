---
name: wp-cli-offline-baseline
description: Check pinned public WP-CLI source and a fixed ordinary CLI component offline without loading a WordPress installation or project configuration.
---

Read [the project baseline](../../../tracks/hackerone/wp-cli-defensive/README.zh-CN.md) before running. Use only the fixed open-source files and normal demo data. Verify commit and both digests via the companion runner before interpreting output. Never run a full checkout, load its YAML or packages, bring in production files, or use remote aliases.

Use verify-only when native PHP is missing. A clean network-isolation probe is not execution; status 69 is blocked, not a pass. Only run the fixed normal CSV case under an already supported isolated native PHP environment. No namespace fallback if disallowed, no installation or Docker assumption, and no real target or security reproduction.

Record source pins, actual tool versions, output, exits, environment boundary, time, and the unverified remainder. Reuse evidence-handoff for retrieval and reporting rather than creating duplicate evidence. Do not infer findings, impact, account qualification or permission from this baseline.

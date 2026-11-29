---
name: security-report-writing
description: Turn approved defensive evidence into a concise English internal security report, distinguish historical fixes and negative results, and answer independent reviewer questions without inventing evidence.
---

# Write and review a security report

Use approved, sanitized and pinned evidence. Read the existing [report engineering pack](../../../tracks/hackerone/report-engineering/README.zh-CN.md); do not build a parallel evidence store or replace submission gates.

1. State the disposition and the narrow demonstrated outcome in the title and lead. Keep the full research evidence separate from the English reviewer-facing summary; link it by fixed revision and use direct evidence IDs.
2. Describe the exact control, preconditions and cause. Label historical source facts, patched-only runtime observations, unobserved impact and uncertainties. Include enough safe verification context to understand the observation without publishing exploit or replay steps.
3. Separate CWE from severity; cite the relevant classification and version, or explicitly decline rating/mark it inapplicable with reason. Recheck program-specific severity requirements before any authorized human handoff. No automatic submission or external contact.
4. Freeze the draft for an independent reader. Ask them to restate the conclusion, find evidence, and identify missing facts. Reply with a direct answer, evidence and the limit; improve wording or add already established evidence, never manufacture new validation.
5. Save initial/final rubric and actionable edits. Keep raw sensitive data in its approved location. Update this Skill only if a revision materially improves evidence transfer.

[Version history, public references and verified examples](references/field-notes.zh-CN.md).

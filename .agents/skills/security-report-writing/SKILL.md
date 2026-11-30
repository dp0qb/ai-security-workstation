---
name: security-report-writing
description: Turn approved defensive evidence into a concise English internal security report, distinguish historical fixes and negative results, and answer independent reviewer questions without inventing evidence.
---

# Write and review a security report

Use approved, sanitized and pinned evidence. Read the existing [report engineering pack](https://github.com/dp0qb/ai-security-workstation/blob/7ac3d54ed2f75d9479d13fe10ec49d2157e192ab/tracks/hackerone/report-engineering/README.zh-CN.md); do not build a parallel evidence store or replace submission gates.

1. Write for the reader's decision. Lead with the concrete result and its significance, then name the actor, action and observable outcome. Attach each important limitation to the claim it qualifies. Keep the complete evidence archive separate; cite fixed, direct evidence rather than repeating its contents.
2. Describe the exact control, preconditions and cause. Label historical source facts, patched-only runtime observations, unobserved impact and uncertainties. Include enough safe verification context to understand the observation without publishing exploit or replay steps.
3. Separate CWE from severity; cite the relevant classification and version, or explicitly decline rating/mark it inapplicable with reason. Recheck program-specific severity requirements before any authorized human handoff. No automatic submission or external contact.
4. Freeze a fact ledger and draft. Give an independent reader the draft before the ledger: ask what happened, under which condition, what the evidence shows, and what remains unknown. Then fact-check. For wording comparisons, anonymize samples and give each editor identical approved facts; do not send restricted material to outside models. Any material factual drift blocks adoption. Reply to reviewer questions with the answer, evidence and limit.
5. In editing comparisons, use accuracy 40, readability 25, information density 15, naturalness 10, first-pass comprehension/efficiency 10. Separate reader answers and word count from impressions; never treat AI timings as human measurements. This does not replace the security-report technical rubric. Save the tested revision and only reuse edits that preserve facts and make the answer easier to find.

6. For English editing, use [the fixed Neon handoff and independent GPT review](references/field-notes.zh-CN.md) only when an actual report has facts cleared for that service. Start a fresh Temporary Chat and manually verify Neon; send only the approved packet and require English-only output. Never inspect account history or change global personalization. A separate GPT task checks every material assertion and missing condition before adoption. If unavailable, keep writing from the verified draft. Dot writes Chinese user updates directly.

[Version history, public references and verified examples](references/field-notes.zh-CN.md).

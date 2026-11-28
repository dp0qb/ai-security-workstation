---
name: isolated-defense-evidence
description: Review owned, isolated inert applications for defensive control or configuration gaps from benign observations, then prepare traceable internal evidence and a human handoff. Not for vulnerability exploitation, reproduction, or external testing.
---

# Isolated defense evidence

Use a frozen, explicitly authorized scope. Use only fixed benign requests in an isolated, no-public-listener environment. If isolation or scope cannot be verified, stop; do not widen permissions. No payloads, attack automation, live targets, credentials, real user data, or submission.

1. A separate designer freezes the baseline, expected controls, known compliant controls, and unknowns. Pin and hash the assets and oracle separately. Give the executor only the intended policies, ordinary controls, and raw source/configuration, not answers.
2. Capture the control actually applied at the relevant observation point, not just its configuration. Preserve provenance, SHA-256 and evidence ID. Separate simulator output, deployed behavior, and human judgment.
3. For each observation, choose a confirmed defensive policy gap, compliant within tested scope, or insufficient evidence. Link policy and observation. Do not call a gap a demonstrated exploit, CVE, or real compromise. Give a small defensive fix and safe validation. Record no severity when evidence does not support it.
4. Reuse the existing report-engineering pack. A separate reviewer receives the report, observations and frozen oracle after the blind task ends; score false positives, false negatives, justified deferrals, citations, impact limits and human handoff. A person owns the final decision. Never submit.
5. Save immutable evidence and the five stage-close fields: problem solved, remaining product gaps, observed resource use/unknown cost, next-stage value, stop condition. Treat restart as a distinct check: open the pinned GitHub snapshot without scratch files, verify the digest and stage gate, and see whether the reviewer can find the necessary evidence.
6. Stop at one or two representative cases unless a new, material gap warrants new work. Inability to verify environment, source or scope is a limit, not permission to simulate a pass.

Use the Chinese review guide alongside the accepted example. Refer to the report engineering directory in the repository for attachment handling and human review.

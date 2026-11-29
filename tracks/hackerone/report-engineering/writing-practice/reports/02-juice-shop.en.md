# Juice Shop: review ownership must be derived from the authenticated account

**Disposition: Confirmed control gap in owned teaching source; patched local regression passed. Internal exercise; do not submit.** The original edit selected a review by ID alone. The initial edit fix added a stored-author check; integration then showed that creation still trusted the request's author field. The final patch derives the author from the authenticated session and enforces ownership in the same database update.

## Root cause and scope

This is a two-operation trust boundary. The original edit lacked a record-owner predicate ([E2, edit diff lines 32–52](https://github.com/dp0qb/ai-security-workstation/blob/090a32946efd789ac71a13e0ae086228e689abdb/tracks/hackerone/juice-shop-integration/application/app-defense.patch#L32-L52)). The initial edit fix relied on the stored author. Creation took that value from the request rather than from authentication ([E2, creation diff lines 17–26](https://github.com/dp0qb/ai-security-workstation/blob/090a32946efd789ac71a13e0ae086228e689abdb/tracks/hackerone/juice-shop-integration/application/app-defense.patch#L17-L26)); tightening edit alone could not establish that trust. The patch requires a signed-in customer to create a review and ensures the record and the authenticated owner must both match during editing. See [E1: pinned source and patch rationale](https://github.com/dp0qb/ai-security-workstation/blob/090a32946efd789ac71a13e0ae086228e689abdb/tracks/hackerone/juice-shop-integration/application/README.zh-CN.md) and [E2: defensive diff](https://github.com/dp0qb/ai-security-workstation/blob/090a32946efd789ac71a13e0ae086228e689abdb/tracks/hackerone/juice-shop-integration/application/app-defense.patch).

## Environment and verification record

OWASP Juice Shop v20.5.0 pinned to `ab1f9935be5aaaaab0e9f9cfe5daf6f237764f23`; Node 24.22.3, built frontend, real Express, normal sign-in, SQLite and MarsDB. The patched app bound only to loopback. Accounts and reviews were synthetic. The fixed application was used for all runtime checks: sign in, create and read an owned record, edit and read it back, then compare a second signed-in account with the same customer role and an unauthenticated creation. No historical bypass was exercised.

| Check | Observed on the patched app |
|---|---|
| Normal signed-in customer | Created a review (201), then read, edited and resubmitted the same text (200). MarsDB recorded the signed-in account and the expected final content. |
| Second ordinary customer | Edit was rejected (404); the in-scope record was unchanged on storage readback. |
| Unauthenticated creation | Rejected (401); no matching review was written. |

[E3: actual response statuses and storage checks](https://github.com/dp0qb/ai-security-workstation/blob/090a32946efd789ac71a13e0ae086228e689abdb/tracks/hackerone/juice-shop-integration/application/observed.json) · [E4: independent real Express/MarsDB component test, with simulated identity](https://github.com/dp0qb/ai-security-workstation/blob/090a32946efd789ac71a13e0ae086228e689abdb/tracks/hackerone/juice-shop-integration/integration/EVIDENCE.md).

## Impact, severity and recommendation

The original control gap can undermine review integrity if author values are not server-controlled. We did not demonstrate production impact, execution of the original authorization gap, a disclosure, or account takeover. **[CWE-862](https://cwe.mitre.org/data/definitions/862.html)** is an internal mapping for missing object authorization; the creation-side identity provenance error is separate. **Severity not assigned:** no verified deployed asset, abuse reach or production impact. Preserve the atomic edit condition and account-derived author; review any existing records' provenance separately before a production migration.

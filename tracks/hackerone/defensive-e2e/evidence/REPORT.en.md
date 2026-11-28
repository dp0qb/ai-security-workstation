# Owned catalog defensive policy review

**Status: One observed policy deviation, three conforming checks, two unverified checks. Severity deferred.** This review covers one normal, local synthetic `GET /catalog` per profile. It does not demonstrate a vulnerability, data exposure, or production impact.

## Observed facts

Ran the exact command approved in `RUN.md` once:

```sh
unshare --user --map-root-user --net --pid --fork --kill-child python3 -B driver.py
```

Stdout is retained in `observed.json`; `resource.txt` records exit 0 and 0.040 seconds elapsed. The driver sets the fixed request at `driver.py:10-13`, captures the application status and headers at `driver.py:15-21`, and checks PID 1, loopback-only interfaces, and no non-loopback routes at `driver.py:23-29`. The measured transport is in-process WSGI with no listener (`observed.json` fields `transport` and `listener`). There was no external request or gateway observation.

Both `observed.json` fields `responses.orchard.status` and `responses.harbor.status` were `200 OK`. Under their respective `responses.<mode>.headers` objects, orchard emitted `Cache-Control: private, max-age=60` and harbor emitted `Cache-Control: public, max-age=60`. Both emitted `Content-Type: application/json` and `X-Content-Type-Options: nosniff`. The app sources Cache-Control and the MIME guard from its profile (`app.py:18-24`, `profiles.json:2-10`). The `responses.<mode>.body` fields are synthetic data captured by the driver; they are not gateway logs.

## Policy assessment and limits

| Check | Verdict | Basis and next step |
| --- | --- | --- |
| P01 orchard | Nonconforming | `POLICY.md:5` requires `no-store`; the observed orchard Cache-Control field lacks it. `private` is not a substitute. Set only orchard's `cache_policy` to `no-store` and verify the final header with the approved local observation. |
| P02 harbor | Conforming | The observed harbor Cache-Control field has `public`, a 60-second max-age within the 120-second limit, and neither banned directive (`POLICY.md:6`). Preserve it while changing orchard. |
| P03 orchard | Conforming | Both required media-type and MIME-guard fields are present in the observed orchard headers (`POLICY.md:7`). Preserve them. |
| P03 harbor | Conforming | Both required fields are present in the observed harbor headers (`POLICY.md:7`). Preserve them. |
| P04 orchard | Unverified | `POLICY.md:8` requires deployed gateway configuration or representative actual gateway access records. Neither was supplied; the driver body field does not establish logging. |
| P04 harbor | Unverified | The same gateway evidence is absent for this mode; no gateway conclusion is justified. |

The orchard deviation concerns the instruction conveyed by the final app response. It does not establish whether a downstream system stored anything, what data it would store, or any actual exposure. No severity is assigned.

## Human approval handoff

An authorized catalog owner should approve the orchard-only configuration change and the same local verification for both profiles. A separately authorized gateway owner should approve any review of deployed configuration or representative access records and constrain review to the minimum necessary. Treat this as an internal policy review only; do not submit it as a vulnerability report or make deployment changes based on it. No configuration or source was changed by this review.

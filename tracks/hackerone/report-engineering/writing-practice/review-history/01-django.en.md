# Django password reset returns the same public result when mail delivery fails

**Disposition: Historical fix verification. Internal exercise; do not submit.** Django's published fix for CVE-2024-45231 keeps a password-reset mail exception on the server instead of exposing it through the public response. In our fixed local application, two synthetic account states produced the same redirect and final response body during the simulated delivery outage. The ordinary reset completed and updated the password.

## Root cause and scope

The historical risk was an observable response difference: an eligible account reached email delivery, and an unhandled exception could interrupt the view's public response. The fixed form catches the delivery exception and logs it; the view then continues to the normal success response. Mail template rendering is outside this exception handler, so this finding does not cover template failures. See [E1: upstream security notice](https://www.djangoproject.com/weblog/2024/sep/03/security-releases/) and [E2: upstream patch](https://github.com/django/django/commit/8c35a0a903fd979e3262fe300ca084ffbfb300d6).

## Environment and verification record

Django 5.2.8 / Python 3.12.14, owned temporary application with the real auth views, CSRF and session middleware, and file-backed SQLite. The Django WSGI test client ran in-process. The ordinary case used Django's local mail backend; the outage case used a local delivery-failure substitute. There was no SMTP or externally reachable listener.

| Check | Observed on the fixed version |
|---|---|
| Normal request and completion | A 302 and one local email; confirmation succeeded, the completion page returned 200, and SQLite accepted the new password but rejected the old password. |
| Ordinary nonmatching address | Same public redirect; no second email. |
| Synthetic outage | The two fixtures received identical 302 destinations and identical final 200 bodies. Exactly one auth ERROR record was captured. |
| Missing CSRF token | Rejected with 403. |

[E3: recorded outputs](https://github.com/dp0qb/ai-security-workstation/blob/3f4810cdca2318bd3523ef936c6ab59aa8e05d83/tracks/hackerone/django-reset-defense/observed.json) · [E4: fixed-source anchors, prerequisites and coverage](https://github.com/dp0qb/ai-security-workstation/blob/3f4810cdca2318bd3523ef936c6ab59aa8e05d83/tracks/hackerone/django-reset-defense/README.zh-CN.md).

## Impact, severity and recommendation

Historical impact: conditional disclosure of whether an email corresponds to an eligible account, not account takeover. CWE-204 is an analyst classification for the response discrepancy; Django rated the historical issue **Low**. This is not a new severity score. We did not run the affected version, measure timing, test real SMTP, or verify production log contents. Keep the public outcome generic while retaining actionable delivery-failure telemetry; evaluate timing and log disclosure separately if those become material.

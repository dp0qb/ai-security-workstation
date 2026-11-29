# WordPress: a retained session record did not retain authentication after password rotation

**Disposition: Expected behavior in this fixture; no vulnerability identified. Internal exercise; do not submit.** In our WordPress 7.0.9 single-site fixture, a session-store record remained after password rotation, but the old browser session could no longer reach the authenticated profile. An explicit session revocation was a separate control that cleared stored records.

## What was checked

The owned loopback fixture used PHP 8.4.28 and synthetic accounts with independent browser sessions. The app fixture used supported WordPress APIs for the account and session changes. We checked the actual protected profile and settings responses separately from the stored session count. A redirect to the login page was used as evidence that the old client no longer had authenticated access to the tested profile.

| Event | Observed behavior |
|---|---|
| Role reduced | Both existing browsers lost access to settings (403) and retained access to the profile (200). The two session records remained. |
| Ordinary logout or explicit revocation | Ordinary logout affected one browser. Explicit revocation removed the tested account's stored sessions and did not invalidate the control account. |
| Password rotated | The old browser was sent to login and the former password was rejected. One old record remained; a fresh login with the new password succeeded. Explicit revocation subsequently reduced the count to zero. |

[E1: observed HTTP outcomes and session counts](https://github.com/dp0qb/ai-security-workstation/blob/a4acd044c8e814e5254285b35ff7e5c90fd23e2a/tracks/hackerone/wp-cli-defensive/local-defense/session/session-evidence.json) · [E2: fixed version, exact source anchors and boundaries](https://github.com/dp0qb/ai-security-workstation/blob/a4acd044c8e814e5254285b35ff7e5c90fd23e2a/tracks/hackerone/wp-cli-defensive/local-defense/session/README.zh-CN.md).

## Impact, classification and operational guidance

The tested actions do not establish stale-session access. Role policy, cookie acceptance and cleanup of session records answer different questions. A CWE and numeric severity are **not applicable** to this negative result. No code change is supported by this evidence. For an account-response procedure, distinguish removing privileges, changing credentials and clearing sessions. We did not test SSO, API credentials, plugins or multi-node behavior; this conclusion is confined to the fixed single-site fixture.

# WordPress: a retained session record did not retain authentication after password rotation

**Disposition: Expected behavior in this fixture; no vulnerability identified. Internal exercise; do not submit.** In our WordPress 7.0.9 single-site fixture, a session-store record remained after password rotation, but the old browser session could no longer reach the authenticated profile. An explicit session revocation was a separate control that cleared stored records.

## What was checked

The owned loopback fixture used PHP 8.4.28 and synthetic accounts with independent browser sessions. The app fixture used supported WordPress APIs for the account and session changes. We checked the actual protected profile and settings responses separately from the stored session count. We kept the old browser separate from fresh clients and from the unaffected control account. We checked 302 plus the login destination, not the status alone. The relevant controls are [auth-cookie validation](https://github.com/WordPress/WordPress/blob/7.0.9/wp-includes/pluggable.php#L782-L901) and [the core password update](https://github.com/WordPress/WordPress/blob/7.0.9/wp-includes/pluggable.php#L3099). Cookie verification depends on current password-derived state as well as the session token, so a retained record alone is insufficient; [explicit revocation](https://github.com/WordPress/WordPress/blob/7.0.9/wp-includes/class-wp-session-tokens.php#L211) operates on the session store separately.

| Event | Observed behavior |
|---|---|
| Role reduced | Both existing browsers lost access to settings (403) and retained access to the profile (200). The two session records remained. |
| Ordinary logout or explicit revocation | Ordinary logout affected one browser. Explicit revocation removed the tested account's stored sessions and did not invalidate the control account. |
| Password rotated | The old browser received 302 to login. A separate attempt with the former password returned a 200 login form with an error and did not establish protected access. The count was one after rotation, two after a fresh login with the new password, then zero after explicit revocation. |

[E1: observed HTTP outcomes and session counts](https://github.com/dp0qb/ai-security-workstation/blob/a4acd044c8e814e5254285b35ff7e5c90fd23e2a/tracks/hackerone/wp-cli-defensive/local-defense/session/session-evidence.json) · [E2: fixed version, exact source anchors and boundaries](https://github.com/dp0qb/ai-security-workstation/blob/a4acd044c8e814e5254285b35ff7e5c90fd23e2a/tracks/hackerone/wp-cli-defensive/local-defense/session/README.zh-CN.md).

## Impact, classification and operational guidance

The tested actions do not establish stale-session access. Role policy, cookie acceptance and cleanup of session records answer different questions. A CWE and numeric severity are **not applicable** to this negative result. No code change is supported by this evidence. For an account-response procedure, distinguish removing privileges, changing credentials and clearing sessions. We did not test SSO, API credentials, plugins or multi-node behavior; this conclusion is confined to the fixed single-site fixture.

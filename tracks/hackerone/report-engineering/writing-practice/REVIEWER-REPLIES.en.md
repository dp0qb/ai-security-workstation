# Simulated reviewer replies

These are internal training replies to the independent reviewer, not messages sent to any program.

## 01 · Django

**Q1. Which account conditions and response properties were compared?** One active synthetic account with a usable password and one synthetic address with no account. The local sender raised on the eligible path. Both public responses were 302 to the same destination, then 200 with byte-identical bodies. [Observed receipt](https://github.com/dp0qb/ai-security-workstation/blob/3f4810cdca2318bd3523ef936c6ab59aa8e05d83/tracks/hackerone/django-reset-defense/observed.json). We did not time matched runs; identical status, redirect and content do not imply equal elapsed time. SMTP integration remains untested.

**Q2. Where does the fix act, and how did you confirm the password change?** [Django forms.py:423–438](https://github.com/django/django/blob/47fe39af56ecd0ad73b9c7562511015e96b91b80/django/contrib/auth/forms.py#L423-L438) shows template preparation before the guarded send. The normal flow reloaded the user from file SQLite and used Django's verifier to accept the new password and reject the former password. No affected-version test or current severity score was performed; Low is the vendor's historical rating.

## 02 · Juice Shop

**Q1. When did the owner check appear?** The original edit matched only the record ID. The initial defensive edit added owner matching ([edit diff](https://github.com/dp0qb/ai-security-workstation/blob/090a32946efd789ac71a13e0ae086228e689abdb/tracks/hackerone/juice-shop-integration/application/app-defense.patch#L32-L52)); integration then made the creator derive the author from the session rather than the request ([creation diff](https://github.com/dp0qb/ai-security-workstation/blob/090a32946efd789ac71a13e0ae086228e689abdb/tracks/hackerone/juice-shop-integration/application/app-defense.patch#L17-L26)). These are two different control decisions, not two proven runtime compromises.

**Q2. Which outcomes were real-app versus component-only?** The fixed application logged in normally and confirmed, using MarsDB, that the authenticated author's review preserved ownership, stored the intended edit, stayed unchanged after the second user's 404, and was not written after a 401. Only [the component comparison](https://github.com/dp0qb/ai-security-workstation/blob/090a32946efd789ac71a13e0ae086228e689abdb/tracks/hackerone/juice-shop-integration/integration/EVIDENCE.md) established the same generic 404 for ordinary missing versus non-owner cases. The original routes were not exercised; no deployed-asset severity is assigned.

## 03 · WordPress

**Q1. What proves denial despite a 200 login response?** The previous-password submission showed the login error, and subsequent protected-profile access redirected to login. The old browser separately received 302 to login. [HTTP evidence](https://github.com/dp0qb/ai-security-workstation/blob/a4acd044c8e814e5254285b35ff7e5c90fd23e2a/tracks/hackerone/wp-cli-defensive/local-defense/session/session-evidence.json#L116-L152). We didn't treat 200 as authentication.

**Q2. What do the counts mean?** The receipt's `after_password_rotation`, `after_rotated_password_login`, and `after_explicit_final_revoke` checkpoints show 1, 2, and 0; the separate control account remained at one. [Counts](https://github.com/dp0qb/ai-security-workstation/blob/a4acd044c8e814e5254285b35ff7e5c90fd23e2a/tracks/hackerone/wp-cli-defensive/local-defense/session/session-evidence.json#L196-L222). [Cookie verification](https://github.com/WordPress/WordPress/blob/7.0.9/wp-includes/pluggable.php#L782-L901) and [explicit session deletion](https://github.com/WordPress/WordPress/blob/7.0.9/wp-includes/class-wp-session-tokens.php#L211) are separate. We observed no stale access in the tested fixture, so there is no CWE or severity to assign.

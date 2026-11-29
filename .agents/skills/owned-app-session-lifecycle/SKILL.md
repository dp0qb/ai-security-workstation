---
name: owned-app-session-lifecycle
description: Verify logout, role changes, password rotation and scoped session revocation in a disposable, owned local application with synthetic accounts.
---

Use this for authorized defensive regression of existing session controls, not for testing third-party services, copied tokens, or exploit reproduction.

1. Use an owner-controlled disposable instance. Gate execution on the supported isolation boundary; initialize one synthetic subject with two independent normal login clients and a separate synthetic unaffected control. Keep authentication material in memory or in a private transient fixture; do not publish request contents or credentials.
2. Freeze expected transitions. Distinguish privileges from authentication, one-session signout from all-session revocation, password authentication from session-store cleanup, and revocation from account disablement. Include an allowed protected page and a lower-privilege page. Use ordinary UI flows plus documented management APIs; don't replace user-space controls with direct DB editing.
3. Read after each transition with the original clients and count session records through an independent app/admin reader. Check actual page/redirect behavior, not just a 200 status (a login form can return 200 for denial). Use a new client to establish whether a credential still permits a new login. Prove the unrelated control remains usable.
4. Preserve only sanitized status, role, counts, expected/actual and cleanup evidence. Link to fixed application source where relevant. Record unsupported credential types and deployment topologies separately. Stop when role, same-user sibling, unrelated user and new-login behavior have been distinguished; repeat only for a meaningful change.

[WordPress adapter and evaluated example](../../../tracks/hackerone/wp-cli-defensive/local-defense/session/README.zh-CN.md). When reusing on another framework, replace the fixture setup, management and store reader with its normal APIs; do not assume WordPress revocation semantics.

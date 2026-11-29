---
name: user-runtime-management
description: Provision or recover a minimal language runtime in a cloud workspace without changing system packages or requiring elevated privileges.
---

Use this when a requested benign development test lacks a language runtime or one library. Prefer Dot's own cloud Linux, then an already approved fallback. Do not turn a runtime gap into a project-wide stop.

1. Resolve the actual entry point and smallest supported runtime. Use a compatible preinstalled binary if available. Separate required runtime libraries from optional extensions, package managers and test frameworks.
2. Prefer an official signed distribution source and already trusted signing roots, through the existing permitted path. Verify origin, architecture, compatibility and freshness before following signed index hashes to package hashes. If publisher pinning is weaker, record the gap and stop before executing unverified software. Never change network/privilege settings, disable checks or tunnel around restrictions to acquire tools.
3. Extract only the needed verified packages to a private workspace prefix. No package maintainer scripts and no writes to system locations. Inspect missing dynamic dependencies only after verifying the binary; add only verified missing user-space libraries. Do not put the prefix or its library path in globally inherited shell startup files.
4. Run in a fresh process with replacement environment and exact trusted binary. If required, verify actual offline boundaries without expanding sandbox privileges. Verify exit, expected output and a normal fixture; distinguish an execution preflight failure from the stated test.
5. Record source, signers, freshness, package versions, hashes, executable and ABI assumptions. Archive the lock and recipe, not binary blobs by default. Restore in a clean prefix from a verified cache or pinned official origin and compare identity. Distinguish same prefix reuse, new prefix, independent task, and brand-new environment without cache. Revalidate security freshness for a new development version; a historical lock is for reproduction.

[Verified Debian PHP recipe and transcript](../../../tracks/hackerone/wp-cli-defensive/dot-php/README.zh-CN.md). Keep project-specific lock logic there. This Skill does not authorize installation paths outside the workspace or imply automatic discovery.

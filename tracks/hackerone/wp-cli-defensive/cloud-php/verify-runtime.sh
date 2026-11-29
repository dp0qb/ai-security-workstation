#!/bin/bash
# Offline verification only; no arguments or package writes.
set -euo pipefail
[[ $# -eq 0 ]] || { printf '%s\n' 'BLOCKED: expected no arguments' >&2; exit 64; }
export PATH=/usr/bin:/bin LC_ALL=C
fail() { printf 'BLOCKED: %s\n' "$1" >&2; exit 69; }
grep -qx 'ID=ubuntu' /etc/os-release && grep -qx 'VERSION_ID="24.04"' /etc/os-release ||
  fail 'this verifier requires Ubuntu 24.04 (noble)'
[[ -x /usr/bin/php8.3 && -x /usr/bin/php && -x /usr/bin/composer ]] || fail 'managed PHP 8.3 CLI or Composer missing'
[[ "$(readlink -f /usr/bin/php)" == /usr/bin/php8.3 ]] || fail 'default PHP is not the fixed PHP 8.3 CLI'
for pkg in php8.3-cli php8.3-curl composer; do
  package_status="$(dpkg-query --show --showformat='${db:Status-Abbrev}' "$pkg")" || fail "missing package metadata: $pkg"
  [[ "${package_status:0:2}" == ii ]] || fail "not installed: $pkg"
done
scratch="$(mktemp -d /tmp/wpcli-verify.XXXXXXXX)"
trap 'rm -rf -- "$scratch"' EXIT
cd "$scratch"
clean=(/usr/bin/env -i "PATH=/usr/bin:/bin" "HOME=$scratch" "TMPDIR=$scratch" "LC_ALL=C")
limited=(/usr/bin/timeout 10)
version="$("${limited[@]}" "${clean[@]}" /usr/bin/php8.3 -r '
 if (PHP_SAPI !== "cli" || PHP_MAJOR_VERSION !== 8 || PHP_MINOR_VERSION !== 3
       || !extension_loaded("curl") || !function_exists("curl_version")) { exit(5); }
 echo PHP_VERSION;
')" || fail 'PHP 8.3 CLI or loaded ext-curl gate failed'
[[ "$version" =~ ^8\.3\.[0-9]+([A-Za-z0-9.+:~_-]*)$ ]] || fail 'unexpected PHP version output'
composer_version="$("${limited[@]}" "${clean[@]}" COMPOSER_DISABLE_NETWORK=1 COMPOSER_NO_INTERACTION=1  COMPOSER_HOME="$scratch" /usr/bin/composer --no-interaction --no-plugins --no-scripts --version 2>/dev/null)" ||
 fail 'Composer version-only offline gate failed'
[[ "$composer_version" == Composer\ version\ 2.* && "$composer_version" != *$'\n'* ]] || fail 'unexpected Composer version output'
printf '%s\n' "php=$version" 'sapi=cli' 'ext_curl=loaded' "$composer_version"
dpkg-query --show --showformat='${binary:Package}=${Version}\n' php8.3-cli php8.3-curl composer
printf '%s\n' 'status=local_prerequisites_passed; provenance_and_network_isolation_require_separate_evidence'

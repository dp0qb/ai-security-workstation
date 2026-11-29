#!/bin/bash
# Offline verification only; no arguments or package writes.
set -euo pipefail
[[ $# -eq 0 ]] || { printf '%s\n' 'BLOCKED: expected no arguments' >&2; exit 64; }
export PATH=/usr/bin:/bin LC_ALL=C
fail() { printf 'BLOCKED: %s\n' "$1" >&2; exit 69; }
if grep -qx 'ID=ubuntu' /etc/os-release && grep -qx 'VERSION_ID="24.04"' /etc/os-release; then
  series=8.3
elif grep -qx 'ID=debian' /etc/os-release && grep -Eq '^VERSION_ID="?13"?$' /etc/os-release; then
  series=8.4
else
  fail 'this verifier requires Ubuntu 24.04 (noble) or Debian 13 (trixie)'
fi
php="/usr/bin/php$series"
[[ -x "$php" && -x /usr/bin/php && -x /usr/bin/composer ]] || fail 'managed PHP CLI or Composer missing'
[[ "$(readlink -f /usr/bin/php)" == "$php" ]] || fail 'default PHP differs from selected series'
packages=("php$series-cli" "php$series-curl" composer)
for pkg in "${packages[@]}"; do
  package_status="$(dpkg-query --show --showformat='${db:Status-Abbrev}' "$pkg")" || fail "missing package metadata: $pkg"
  [[ "${package_status:0:2}" == ii ]] || fail "not installed: $pkg"
done
scratch="$(mktemp -d /tmp/wpcli-verify.XXXXXXXX)"
trap 'rm -rf -- "$scratch"' EXIT
cd "$scratch"
clean=(/usr/bin/env -i "PATH=/usr/bin:/bin" "HOME=$scratch" "TMPDIR=$scratch" "LC_ALL=C")
limited=(/usr/bin/timeout 10)
version="$("${limited[@]}" "${clean[@]}" "$php" -r '
 if (PHP_SAPI !== "cli" || (PHP_MAJOR_VERSION . "." . PHP_MINOR_VERSION) !== $argv[1]
       || !extension_loaded("curl") || !function_exists("curl_version")) { exit(5); }
 echo PHP_VERSION;
' "$series")" || fail 'PHP CLI or loaded ext-curl gate failed'
[[ "$version" == "$series".* && "$version" =~ ^[0-9]+[.][0-9]+[.][0-9]+([A-Za-z0-9.+:~_-]*)$ ]] || fail 'unexpected PHP version output'
composer_version="$("${limited[@]}" "${clean[@]}" COMPOSER_DISABLE_NETWORK=1 COMPOSER_NO_INTERACTION=1  COMPOSER_HOME="$scratch" /usr/bin/composer --no-interaction --no-plugins --no-scripts --version 2>/dev/null)" ||
 fail 'Composer version-only offline gate failed'
[[ "$composer_version" == Composer\ version\ 2.* && "$composer_version" != *$'\n'* ]] || fail 'unexpected Composer version output'
printf '%s\n' "php=$version" 'sapi=cli' 'ext_curl=loaded' "$composer_version"
dpkg-query --show --showformat='${binary:Package}=${Version}\n' "${packages[@]}"
printf '%s\n' 'status=local_prerequisites_passed; provenance_and_network_isolation_require_separate_evidence'

#!/bin/bash
set -euo pipefail
umask 077
test "$#" = 2
prefix="$(realpath -- "$1")"
cd -- "$2"; sample="$PWD"
for item in Configurator.php config-spec.php check-args.php; do [[ -f "$item" && ! -L "$item" ]]; done
test "$(git hash-object Configurator.php)" = 47dad255b053ced4ddff1244568ced865d9e786a
test "$(git hash-object config-spec.php)" = 04026d5f33bc612fba79ff408e67df7f717c4937
for mode in 0 1; do
 owner="$(id -u)"; before="$(readlink /proc/self/ns/net)"; test "$owner" -ne 0
 tmp_env=()
 if [[ "$mode" = 1 ]]; then tmp_env=(WP_CLI_STRICT_ARGS_MODE=1); fi
 timeout 15s unshare --user --map-current-user --net --pid --fork --kill-child \
  env -i PATH=/usr/bin:/bin HOME="$sample" LC_ALL=C "${tmp_env[@]}" \
  bash -euo pipefail -c '
     test "$$" -eq 1 && test "$(id -u)" = "$3" && test "$(readlink /proc/self/ns/net)" != "$4"
     test "$(awk -F: "NR>2 {gsub(/ /,\"\",\$1); print \$1}" /proc/net/dev)" = lo
     test "$(awk "\$1 != \"Iface\" && NF {n++} END {print n+0}" /proc/net/route)" -eq 0
     test "$(awk "\$NF != \"lo\" {n++} END {print n+0}" /proc/net/ipv6_route)" -eq 0
     export LD_LIBRARY_PATH="$1/usr/lib/x86_64-linux-gnu"
     "$1/usr/bin/php8.4" -n -d "open_basedir=$2" -d allow_url_fopen=0 -d allow_url_include=0 -d memory_limit=64M check-args.php
  ' wpcli "$prefix" "$sample" "$owner" "$before" > "$mode.jsonl" 2> "$mode.stderr"
 test ! -s "$mode.stderr"
 test "$(wc -l < "$mode.jsonl")" = 3
 cat "$mode.jsonl"
done

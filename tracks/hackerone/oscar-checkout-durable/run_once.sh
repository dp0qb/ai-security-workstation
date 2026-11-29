#!/usr/bin/env bash
set -euo pipefail
t=$(realpath -- "$1")
here=$(cd -- "$(dirname -- "$0")" && pwd)
case "$t" in /tmp/oscar-durable.????) ;; *) exit 45;; esac
[[ ! -e "$t/owned.sqlite3" && ! -e "$t/writer-receipt.json" ]] || exit 46
src="$t/django-oscar-d0a70850abf8e4229d4971aa7e8f4643326ec9f3"
mkdir -p "$src/tests/public/media"
cp "$src/src/oscar/static_src/oscar/img/image_not_found.jpg" "$src/tests/public/media/"
cd "$src"
started=$(date +%s%N)
set +e
env -i PATH="$PATH" HOME="$t" LANG=C.UTF-8 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$src/src:$src:$t/vendor"     python -B "$here/checkout.py" "$t" > "$t/writer.out" 2> "$t/writer.err"
writer=$?
echo "writer=$writer" > "$here/run-exits.txt"
if [[ "$writer" != 0 ]]; then exit "$writer"; fi
env -i PATH="$PATH" HOME="$t" LANG=C.UTF-8 python -B "$here/observe.py" "$t" > "$here/observed.json"
observer=$?
echo "observer=$observer" >> "$here/run-exits.txt"
echo "execution_ms=$((($(date +%s%N)-started)/1000000))" >> "$here/run-exits.txt"
exit "$observer"

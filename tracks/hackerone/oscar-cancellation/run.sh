#!/usr/bin/env bash
set -euo pipefail
t=$(realpath -- "$1")
here=$(cd -- "$(dirname -- "$0")" && pwd)
case "$t" in /tmp/oscar-durable.????) ;; *) exit 45;; esac
[[ ! -e "$t/owned.sqlite3" ]] || exit 46
src="$t/django-oscar-d0a70850abf8e4229d4971aa7e8f4643326ec9f3"
mkdir -p "$src/tests/public/media"
cp "$src/src/oscar/static_src/oscar/img/image_not_found.jpg" "$src/tests/public/media/"
cd "$src"
started=$(date +%s%N)
: > "$here/run-exits.txt"
for phase in seed status release; do
  set +e
  env -i PATH="$PATH" HOME="$t" LANG=C.UTF-8 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$src/src:$src:$t/vendor" \
      python -B "$here/writer.py" "$t" "$phase" > "$t/$phase-writer.out" 2> "$t/$phase-writer.err"
  wr=$?
  echo "$phase-writer=$wr" >> "$here/run-exits.txt"
  if ((wr)); then exit "$wr"; fi
  env -i PATH="$PATH" HOME="$t" LANG=C.UTF-8 python -B "$here/observe.py" "$t" "$phase" > "$here/observed-$phase.json"
  ob=$?
  echo "$phase-observer=$ob" >> "$here/run-exits.txt"
  if ((ob)); then exit "$ob"; fi
  set -e
done
echo "execution_ms=$((($(date +%s%N)-started)/1000000))" >> "$here/run-exits.txt"

#!/bin/sh
# Run from this evidence directory with approved dependencies already in PYTHONPATH.
set -eu
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export PYTEST_ADDOPTS=
export PYTHONDONTWRITEBYTECODE=1
for label in mixed green strict; do
    case "$label" in
        mixed) select="not strict_unexpected_pass" ;;
        green) select="not strict_unexpected_pass and not ordinary_fail" ;;
        strict) select="strict_unexpected_pass" ;;
    esac
    rc=0
    python -B -m pytest -o console_output_style=classic -p no:cacheprovider --color=no -vv -rA -k "$select" --junitxml="$label.xml" test_outcomes.py >"$label.terminal" 2>"$label.stderr" || rc=$?
    printf '%s\n' "$rc" >"$label.exit"
done
python -B verify.py > comparison.json

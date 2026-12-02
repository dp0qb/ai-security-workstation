#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
capture() {
    label=$1
    expected=$2
    shift 2
    printf '%s\n' "$*" > "evidence/$label.command"
    rc=0
    "$@" > "evidence/$label.stdout" 2> "evidence/$label.stderr" || rc=$?
    printf '%s\n' "$rc" > "evidence/$label.exit"
    test "$rc" = "$expected"
}
capture httpx 0 python closure.py httpx
capture verify 0 python verify.py

#!/bin/bash
set -eu
set -x
node check.cjs "$(command -v npm)"

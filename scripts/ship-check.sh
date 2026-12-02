#!/usr/bin/env bash
# Does the shipping path work from this computer to a real lamp? check, pack, push, run, list, update, remove: each step timed, PASS/FAIL.
#   scripts/ship-check.sh lamp-ee17.local      the real lamp's id or host; this computer must be paired with it, with the `skills` grant
# SDK only: no ssh. Optional: a virtual lamp (scripts/lamp.sh) paired in the same LAMPOS_HOME gets the greeter attached too.
set -euo pipefail
cd "$(dirname "$0")/.."
[ -x .venv/bin/python ] || { echo "ship-check.sh: no .venv: run scripts/setup.sh first" >&2; exit 2; }
export LAMPOS_HOME="${LAMPOS_HOME:-$HOME/.lampos-template}"
exec .venv/bin/python scripts/ship_check.py "$@"

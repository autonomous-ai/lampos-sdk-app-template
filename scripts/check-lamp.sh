#!/usr/bin/env bash
# Which lamp this computer is paired with (LAMPOS_HOME) and what each app here can do on it. Read-only.
set -euo pipefail
cd "$(dirname "$0")/.."
export LAMPOS_HOME="${LAMPOS_HOME:-$HOME/.lampos-template}"
exec .venv/bin/python scripts/check_lamp.py "$@"

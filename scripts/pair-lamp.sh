#!/usr/bin/env bash
# Pair this computer with a lamp, real or virtual: the code and pin are asked at hidden prompts.
#   scripts/pair-lamp.sh lamp-75c9.local        a real lamp
#   scripts/pair-lamp.sh 127.0.0.1 7751         a virtual lamp
# LAMPOS_HOME (default ~/.lampos-template) is the only thing that differs between lamps: one folder each.
set -euo pipefail
cd "$(dirname "$0")/.."
export LAMPOS_HOME="${LAMPOS_HOME:-$HOME/.lampos-template}"
umask 077
exec .venv/bin/python scripts/pair_lamp.py "$@"

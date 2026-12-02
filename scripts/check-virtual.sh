#!/usr/bin/env bash
# The second check: run both sample apps ONCE against a running virtual lamp (docs/setup.md steps 2 to 4).
# Needs LAMPOS_HOME set to the virtual lamp's pairing folder, and scripts/setup.sh done.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${LAMPOS_HOME:?set LAMPOS_HOME to the folder you paired in (docs/setup.md step 4: export LAMPOS_HOME=$HOME/.lampos-template)}"
.venv/bin/python examples/lamp-only/python/app.py --once
if command -v node >/dev/null 2>&1; then (cd examples/lamp-only/js && node app.mjs --once); else echo "note: no Node, so the JavaScript app was skipped." >&2; fi
echo "the apps ran against the virtual lamp: look at its page for the light, the nod and the head turn."

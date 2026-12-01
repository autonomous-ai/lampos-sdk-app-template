#!/usr/bin/env bash
# The second check: run both sample apps ONCE against a running virtual lamp (README, step 1 and 2).
# Needs LAMPOS_HOME set to the virtual lamp's pairing folder, and scripts/setup.sh done.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${LAMPOS_HOME:?set LAMPOS_HOME to the folder the virtual lamp printed (README, step 2)}"
.venv/bin/python examples/lamp-only/python/app.py --once
(cd examples/lamp-only/js && node app.mjs --once)
echo "both apps ran against the virtual lamp: look at its page for the light, the nod and the head turn."

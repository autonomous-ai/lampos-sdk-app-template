#!/usr/bin/env bash
# Pair this computer with a running virtual lamp (lamp-sim) as `openclaw`, into a folder of its own.
#   scripts/pair-virtual.sh LAMP_DIR PORT [HOME_DIR]
# LAMP_DIR is the folder `lamp-sim run` was given, PORT its --listen port. The one-time code and pin are never printed.
# lamp-sim is found at $LAMP_SIM, or in .vendor/lampOS/lampOS/target/debug (step 1's build), or on the PATH.
set -euo pipefail
cd "$(dirname "$0")/.."
lamp_dir="${1:?usage: pair-virtual.sh LAMP_DIR PORT [HOME_DIR]}"; port="${2:?usage: pair-virtual.sh LAMP_DIR PORT [HOME_DIR]}"
built=".vendor/lampOS/lampOS/target/debug"
sim="${LAMP_SIM:-}"
[ -n "$sim" ] || { [ -x "$built/lamp-sim" ] && sim="$built/lamp-sim"; } || sim="$(command -v lamp-sim || true)"
[ -x "${sim:-}" ] || { echo "lamp-sim not found: build step 1 first (cargo build in $built/..), or set LAMP_SIM=/path/to/lamp-sim" >&2; exit 2; }
[ -x .venv/bin/lamp ] || { echo "the SDK is not installed: run step 3 (./scripts/setup.sh) first" >&2; exit 2; }
[ -d "$lamp_dir" ] || { echo "no lamp folder $lamp_dir: start the virtual lamp first (step 1)" >&2; exit 2; }
export LAMPOS_HOME="${3:-$HOME/.lampos-template}"
mkdir -m 700 -p "$LAMPOS_HOME"
bin="${LAMP_SIM_BIN_DIR:-$(dirname "$sim")}"
code="$("$sim" code "$lamp_dir" --bin-dir "$bin" 2>&1)" || { echo "lamp-sim could not give a code (is the lamp at $lamp_dir running?): $(echo "$code" | tail -1)" >&2; exit 2; }
printf '%s' "$code" | LAMPOS_PORT="$port" .venv/bin/python -c '
import json, os, subprocess, sys
g = json.loads(sys.stdin.read().strip().splitlines()[-1])
out = subprocess.run([".venv/bin/lamp", "pair", g["code"], "--pin", g["pin"], "--host", "127.0.0.1",
                      "--port", os.environ["LAMPOS_PORT"], "--name", "openclaw"], capture_output=True, text=True)
print((out.stdout + out.stderr).replace(g["code"], "<code>").replace(g["pin"], "<pin>").strip())
sys.exit(out.returncode)'
echo "paired. For anything that runs on this computer:  export LAMPOS_HOME=$LAMPOS_HOME"

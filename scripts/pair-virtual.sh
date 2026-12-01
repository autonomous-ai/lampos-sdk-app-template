#!/usr/bin/env bash
# Pair this computer with a running virtual lamp (lamp-sim) as `openclaw`, into a folder of its own.
#   scripts/pair-virtual.sh LAMP_DIR PORT [HOME_DIR]
# LAMP_DIR is the folder `lamp-sim run` was given, PORT its --listen port. The one-time code and pin are never printed.
set -euo pipefail
cd "$(dirname "$0")/.."
lamp_dir="${1:?usage: pair-virtual.sh LAMP_DIR PORT [HOME_DIR]}"; port="${2:?usage: pair-virtual.sh LAMP_DIR PORT [HOME_DIR]}"
export LAMPOS_HOME="${3:-$HOME/.lampos-template}"
mkdir -m 700 -p "$LAMPOS_HOME"
sim="${LAMP_SIM:-lamp-sim}"
"$sim" code "$lamp_dir" ${LAMP_SIM_BIN_DIR:+--bin-dir "$LAMP_SIM_BIN_DIR"} | LAMPOS_PORT="$port" .venv/bin/python -c '
import json, os, subprocess, sys
g = json.loads(sys.stdin.read().strip().splitlines()[-1])
out = subprocess.run([".venv/bin/lamp", "pair", g["code"], "--pin", g["pin"], "--host", "127.0.0.1",
                      "--port", os.environ["LAMPOS_PORT"], "--name", "openclaw"], capture_output=True, text=True)
print((out.stdout + out.stderr).replace(g["code"], "<code>").replace(g["pin"], "<pin>").strip())
sys.exit(out.returncode)'
echo "paired. For anything that runs on this computer:  export LAMPOS_HOME=$LAMPOS_HOME"

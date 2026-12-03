#!/usr/bin/env bash
# ONE command for the virtual lamp: `scripts/lamp.sh` does whatever is missing, then starts it and prints the page link and the pairing line.
#   first run: installs the SDK and fetches the lamp's code (scripts/setup.sh), builds the image (about 25 minutes, once),
#   every start: stores the relay key from .env (RELAY_KEY=...) or from a RELAY_KEY in your environment (unchanged = nothing, changed = stored again),
#                passes the launcher's own settings found in .env (LAMPOS_DOOR_PORT, LAMPOS_PAGE_PORT, LAMPOS_VIRTUAL_NAME, LAMPOS_VIRTUAL_HOME,
#                LAMPOS_VIRTUAL_IMAGE; a name already set in your environment wins), then starts the lamp. No prompt when the key is in .env.
# With arguments it is the lampOS launcher (tools/virtual-lamp-docker.sh) run from here: `scripts/lamp.sh pair --name my-app`, `scripts/lamp.sh sim people 1`,
# `scripts/lamp.sh keys set relay` (the hidden prompt, without .env). .env is only read here, never changed, and the key is never passed on to the launcher.
set -euo pipefail
cd "$(dirname "$0")/.."
launcher=.vendor/lampOS/lampOS/tools/virtual-lamp-docker.sh
if [ -f .env ]; then
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in
      LAMPOS_DOOR_PORT=*|LAMPOS_PAGE_PORT=*|LAMPOS_VIRTUAL_NAME=*|LAMPOS_VIRTUAL_HOME=*|LAMPOS_VIRTUAL_IMAGE=*)
        name="${line%%=*}"; value="${line#*=}"; value="${value%$'\r'}"
        value="${value#\"}"; value="${value%\"}"; value="${value#\'}"; value="${value%\'}"
        case "$value" in ""|*[!A-Za-z0-9_./:@-]*) echo "lamp.sh: $name in .env is empty or has odd characters: ignored." >&2; continue;; esac
        [ -n "${!name:-}" ] || export "$name=$value";;
    esac
  done < .env
fi
if [ ! -x "$launcher" ] || [ ! -x .venv/bin/lamp ]; then
  echo "lamp.sh: first run: installing the SDK and fetching the lamp's code (a few minutes)." >&2
  ./scripts/setup.sh
fi
[ -x "$launcher" ] || { echo "lamp.sh: the lamp's code is not here after setup.sh: see its message above." >&2; exit 2; }
start=1; for a in "$@"; do case "$a" in keys|pair|sim|forget-session) start=0;; esac; done
if [ "$start" = 1 ]; then
  [ $# -gt 0 ] || set -- --body mujoco
  scripts/key-from-env.sh || echo "lamp.sh: the relay key was not stored (see above): the lamp starts without its voice." >&2
  if ! docker image inspect "${LAMPOS_VIRTUAL_IMAGE:-lampos-virtual:local}" >/dev/null 2>&1; then
    echo "lamp.sh: the lamp is not built on this computer yet: building it (about 25 minutes the first time), then starting." >&2
    set -- --build "$@"
  fi
fi
# The launcher's tips name the command to type; here it is this script, not the file under .vendor/.
export LAMPOS_PAIR_HINT="scripts/lamp.sh pair"
exec env -u RELAY_KEY "$launcher" "$@"

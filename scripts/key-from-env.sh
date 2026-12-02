#!/usr/bin/env bash
# Move the relay key from ./.env into the lamp's key store, then delete .env. The key goes through a pipe into
# `tools/virtual-lamp-docker.sh keys set relay --stdin`: never in an argument, never printed. A key that looks like a command is refused.
# Nothing happens without a .env. If the key is not stored, .env stays and the reason is printed (not the key).
set -euo pipefail
cd "$(dirname "$0")/.."
[ -f .env ] || exit 0
key=""
while IFS= read -r line || [ -n "$line" ]; do
  case "$line" in RELAY_KEY=*) key="${line#RELAY_KEY=}";; esac
done < .env
key="${key%$'\r'}"
if [ -z "$key" ]; then echo "key-from-env: .env has no RELAY_KEY=... line with a key after the equals sign (the lamp will have no voice). .env left as it is." >&2; exit 0; fi
case "$key" in
  *" "*|tools/*|-*) echo "key-from-env: that is not a key (it has a space, or begins with tools/ or -: it looks like a command or an option). Nothing was stored. Put the key alone after RELAY_KEY=, then run ./scripts/key-from-env.sh. .env left as it is." >&2; exit 2;;
esac
command -v docker >/dev/null 2>&1 || { echo "key-from-env: Docker is needed to store the key (Docker Desktop on a Mac). .env left as it is." >&2; exit 2; }
[ -d .vendor/lampOS/lampOS/tools ] || { echo "key-from-env: run ./scripts/setup.sh first (it fetches the lamp's code). .env left as it is." >&2; exit 2; }
launcher=.vendor/lampOS/lampOS/tools/virtual-lamp-docker.sh
build=()
if ! docker image inspect "${LAMPOS_VIRTUAL_IMAGE:-lampos-virtual:local}" >/dev/null 2>&1; then
  echo "key-from-env: building the virtual lamp first (about 25 minutes the first time), then the key is stored." >&2
  build=(--build)
fi
if printf '%s\n' "$key" | "$launcher" ${build[@]+"${build[@]}"} keys set relay --stdin; then
  rm -f .env
  echo "Relay key moved into ${LAMPOS_VIRTUAL_HOME:-$HOME/.lampos-virtual}/keys and .env deleted."
else
  echo "key-from-env: the key was NOT stored (the line above says why; the key is not shown). .env left as it is: fix it and run ./scripts/key-from-env.sh again." >&2
  exit 1
fi

#!/usr/bin/env bash
# Store the relay key (the RELAY_KEY= line of ./.env, or a RELAY_KEY in the environment) in the lamp's key store. .env is only READ (never changed or deleted: it may hold other things), and only that line. The key goes through a pipe into
# `tools/virtual-lamp-docker.sh keys set relay --stdin`: never in an argument, never printed. A key that looks like a command is refused.
# Nothing happens without a .env. A re-run stays quiet when the store already has a key and .env's is the same as the one stored last time (a hash of it is kept in the keys folder, 0600, never the key); a changed key is stored again.
# If the key is not stored, the reason is printed (not the key).
set -euo pipefail
cd "$(dirname "$0")/.."
key=""
if [ -f .env ]; then
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in RELAY_KEY=*) key="${line#RELAY_KEY=}";; esac
  done < .env
  key="${key%$'\r'}"; key="${key#\"}"; key="${key%\"}"; key="${key#\'}"; key="${key%\'}"
fi
[ -n "$key" ] || key="${RELAY_KEY:-}"            # a RELAY_KEY in the environment works too
[ -f .env ] || [ -n "$key" ] || exit 0
if [ -z "$key" ]; then echo "key-from-env: .env has no RELAY_KEY=... line with a key after the equals sign (the lamp will have no voice). .env is untouched." >&2; exit 0; fi
case "$key" in
  *" "*|tools/*|-*) echo "key-from-env: that is not a key (it has a space, or begins with tools/ or -: it looks like a command or an option). Nothing was stored. Put the key alone after RELAY_KEY=, then run ./scripts/key-from-env.sh. .env is untouched." >&2; exit 2;;
esac
command -v docker >/dev/null 2>&1 || { echo "key-from-env: Docker is needed to store the key (Docker Desktop on a Mac). .env is untouched." >&2; exit 2; }
[ -d .vendor/lampOS/lampOS/tools ] || { echo "key-from-env: run ./scripts/setup.sh first (it fetches the lamp's code). .env is untouched." >&2; exit 2; }
launcher=.vendor/lampOS/lampOS/tools/virtual-lamp-docker.sh
keys="${LAMPOS_VIRTUAL_HOME:-$HOME/.lampos-virtual}/keys"
if command -v sha256sum >/dev/null 2>&1; then sum=(sha256sum); else sum=(shasum -a 256); fi
fp="$(printf '%s' "$key" | "${sum[@]}")"; fp="${fp%% *}"
if [ -f "$keys/voice-keys.toml" ] && [ -f "$keys/.relay-from-env.sha256" ] && [ "$(cat "$keys/.relay-from-env.sha256")" = "$fp" ]; then exit 0; fi
build=()
if ! docker image inspect "${LAMPOS_VIRTUAL_IMAGE:-lampos-virtual:local}" >/dev/null 2>&1; then
  echo "key-from-env: building the virtual lamp first (about 25 minutes the first time), then the key is stored." >&2
  build=(--build)
fi
if printf '%s\n' "$key" | env -u RELAY_KEY "$launcher" ${build[@]+"${build[@]}"} keys set relay --stdin; then
  (umask 077; printf '%s\n' "$fp" > "$keys/.relay-from-env.sha256")
  echo "Relay key stored in $keys (not checked yet: the lamp's first spoken line tells you whether it works); .env left untouched."
else
  echo "key-from-env: the key was NOT stored (the line above says why; the key is not shown). .env is untouched: fix it and run ./scripts/key-from-env.sh again." >&2
  exit 1
fi

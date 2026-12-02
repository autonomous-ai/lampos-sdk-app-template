#!/usr/bin/env bash
# Lamp School beside the virtual lamp, in one command: a chat that teaches the lamp a move, played at once on the page AND on the
# virtual lamp (paired as "lamp-school"). Moves you keep land in school-moves/; scripts/ship-moves.sh turns them into an app.
#   scripts/lamp-school.sh            # the page on http://127.0.0.1:5273, its backend on 8810
#   scripts/lamp-school.sh --no-lamp  # the page alone (no lamp beside it)
# Never prints a key, code or pin.
set -euo pipefail
cd "$(dirname "$0")/.."
fail() { echo "lamp-school.sh: $1" >&2; exit 2; }
SCHOOL=.vendor/lampOS/lampOS/lamp-school
[ -d "$SCHOOL" ] || fail "run scripts/setup.sh first (it fetches lampOS, which holds Lamp School)."
command -v node >/dev/null 2>&1 && [ "$(node -p 'process.versions.node.split(".")[0]')" -ge 24 ] || fail "Node 24 or newer is needed (Lamp School runs its TypeScript directly)."
if command -v pnpm >/dev/null 2>&1; then PNPM=(pnpm); else PNPM=(npx --yes pnpm@10); echo "pnpm is not installed: using it through npx."; fi

# The lamp beside the page: a folder paired with the virtual lamp (own folder, apart from your apps' pairings).
LAMP="${LAMP_SCHOOL_LAMP:-$HOME/.lampos-school}"
if [ "${1:-}" = "--no-lamp" ]; then
  LAMP=""
  echo "lamp: none (the page alone)"
elif [ ! -s "$LAMP/lamps.json" ]; then
  cat >&2 <<MSG
lamp-school.sh: no virtual lamp is paired for Lamp School yet. Start the virtual lamp, make a code with the grants (they go on THIS command, not on lamp pair):
  scripts/lamp.sh pair --name lamp-school --grants body
then run the line it prints, with LAMPOS_HOME and .venv/bin/ in front:
  LAMPOS_HOME="$LAMP" .venv/bin/lamp pair CODE --pin PIN --host 127.0.0.1 --port PORT --name lamp-school
Then run this again. (Or: scripts/lamp-school.sh --no-lamp, the page alone.)
MSG
  exit 2
else
  echo "lamp: the virtual lamp paired in $LAMP"
fi

# The chat's AI: the Claude subscription on this computer where Claude Code is installed and signed in; only if it is not, the team's
# relay key (the one the virtual lamp already holds), read into this process's environment and never printed.
if command -v claude >/dev/null 2>&1 && claude auth status 2>/dev/null | grep -q '"loggedIn": *true'; then
  echo "chat AI: your Claude subscription (Claude Code is signed in on this computer)"
else
  KEYS="${LAMP_VOICE_KEYS:-$HOME/.lampos-virtual/keys/voice-keys.toml}"
  RELAY="$(python3 - "$KEYS" 2>/dev/null <<'PY' || true
import sys, tomllib
try:
    print(tomllib.load(open(sys.argv[1], "rb"))["relay"]["key"], end="")
except Exception:
    pass
PY
)"
  if [ -n "$RELAY" ]; then
    export LAMP_SCHOOL_DEEPSEEK_KEY="$RELAY"   # this process's environment only: never an argument, never printed
    echo "chat AI: the team's free AI (Claude Code is not signed in here; the relay key of the virtual lamp is used)"
  else
    echo "chat AI: none. Sign in Claude Code on this computer (claude), or start the virtual lamp once so its keys exist; the page still works." >&2
  fi
  unset RELAY
fi

# The lamp's SDK needs its own `ws` once.
(cd .vendor/lampOS/lampOS/sdk/js && [ -d node_modules/ws ] || npm install --no-audit --no-fund --silent)

# pnpm may stop with ERR_PNPM_IGNORED_BUILDS (esbuild's build script) though everything else installed: allow the builds, and go on if only that said so.
cd "$SCHOOL"
if ! "${PNPM[@]}" install --frozen-lockfile --config.dangerouslyAllowAllBuilds=true >/tmp/lamp-school-install.log 2>&1; then
  if [ -x node_modules/.bin/vite ] && grep -q IGNORED_BUILDS /tmp/lamp-school-install.log; then echo "pnpm install: ignored build scripts only; going on."; else tail -5 /tmp/lamp-school-install.log >&2; fail "pnpm install failed."; fi
fi
mkdir -p "$OLDPWD/school-moves"
echo "page: http://127.0.0.1:${LAMP_SCHOOL_PAGE_PORT:-5273}   moves you keep: school-moves/   (Ctrl-C ends it)"
export LAMP_SCHOOL_LAMP="$LAMP" LAMP_SCHOOL_EXPORTS="$OLDPWD/school-moves"
exec "${PNPM[@]}" dev

#!/usr/bin/env bash
# Install the lampOS SDKs from the pinned tag into this folder (the SDKs are not on PyPI or npm yet).
set -euo pipefail
cd "$(dirname "$0")/.."
step=start
trap 'echo "setup.sh failed at: $step (exit $?). The line above this one is the reason." >&2' ERR
# What this needs, said before anything starts (a team on a fresh Ubuntu otherwise finds out one step at a time).
echo "setup.sh needs: git; Python 3.10+ with venv (macOS: brew install python@3.12; Ubuntu or Debian: sudo apt install python3-venv); and, optional, Node 20+ for the JavaScript SDK and git-lfs for the lamp's 3D model."
fail() { echo "setup.sh: $1" >&2; exit 2; }
command -v git >/dev/null 2>&1 || fail "git is missing: install it, then run this again."
# The first Python 3.10+ found: $PYTHON if set, then python3, then a versioned one. A Mac's own python3 is 3.9, and Homebrew's
# python@3.12 installs python3.12 without changing python3, so the versioned names are what a fresh Mac has.
PY=""
for c in ${PYTHON:-} python3 python3.14 python3.13 python3.12 python3.11 python3.10; do
  command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null && { PY="$c"; break; }
done
if [ -z "$PY" ]; then
  have="none"; command -v python3 >/dev/null 2>&1 && have="$(python3 -V 2>&1)"
  fail "Python 3.10 or newer is needed (python3 here: $have). macOS: brew install python@3.12. Ubuntu or Debian: sudo apt install python3 python3-venv. Then run this again (PYTHON=/path/to/python3.x picks one)."
fi
probe="$(mktemp -d)"; "$PY" -m venv "$probe/v" >/dev/null 2>&1 && ok=1 || ok=0; rm -rf "$probe"; [ "$ok" = 1 ] || fail "python3 cannot make a venv here. Ubuntu or Debian: sudo apt install python3-venv (for 3.12: python3.12-venv), then run this again."
git lfs version >/dev/null 2>&1 || echo "note: git-lfs is not installed. The SDK does not need it, but the lamp's 3D model does: install git-lfs before the virtual lamp (README step 1)." >&2
have_node=0
if command -v node >/dev/null 2>&1 && command -v npm >/dev/null 2>&1 && [ "$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null || echo 0)" -ge 20 ]; then have_node=1; else echo "note: Node 20+ (with npm) was not found: the JavaScript SDK step will be skipped. The Python SDK is all the template needs." >&2; fi
TAG="$(cat SDK_TAG)"
step="clone lampOS at $TAG into .vendor/lampOS (needs git, and git-lfs for the 3D model)"
if [ ! -d .vendor/lampOS ]; then
  echo "setup.sh: fetching the lamp's code and its 3D model (about 1.2 GB: a few minutes, up to 20 on a slow line). Wait for the next line." >&2
  git clone --progress --depth 1 --branch "$TAG" "${LAMPOS_REPO:-https://github.com/autonomous-ai/lampOS.git}" .vendor/lampOS
fi
# git-lfs never initialised on this computer leaves the 3D model a pointer file: switch it on for this clone (this folder only), then fetch the real file.
if git lfs version >/dev/null 2>&1; then
  echo "setup.sh: fetching the 3D model (git lfs, a few minutes)..." >&2
  git -C .vendor/lampOS lfs install --local >/dev/null && git -C .vendor/lampOS lfs pull >/dev/null 2>&1 && echo "setup.sh: the lamp's code and 3D model are here." >&2 || echo "note: git lfs pull failed (network?); run it again in .vendor/lampOS before the virtual lamp." >&2
fi
step="python venv (needs Python 3.10+)"
"$PY" -m venv .venv
echo "Python for .venv: $("$PY" -V 2>&1) ($(command -v "$PY"))"
step="pip install the Python SDK and lamp-mcp"
echo "setup.sh: installing the Python SDK (a minute or two)..." >&2
.venv/bin/pip install -q --disable-pip-version-check -e ".vendor/lampOS/lampOS/sdk/python" -e ".vendor/lampOS/lampOS/sdk/mcp" pytest
if [ "$have_node" = 1 ]; then
  step="npm install the JavaScript SDK (needs Node 20+)"
  (cd examples/lamp-only/js && npm install --install-links ../../../.vendor/lampOS/lampOS/sdk/js)
  step=done
  echo "SDKs from $TAG installed: .venv (Python, lamp-mcp) and examples/lamp-only/js/node_modules (JavaScript)."
else
  step=done
  echo "SDK from $TAG installed: .venv (Python, lamp-mcp). The JavaScript SDK was skipped (no Node 20+)."
fi
# A .env with the relay key (README, "With your agent"): stored in the lamp's key store (.env itself is never changed). Nothing happens without a .env.
if [ -f .env ]; then scripts/key-from-env.sh || echo "setup.sh: the relay key was not moved (see above). The SDK is installed; fix .env and run ./scripts/key-from-env.sh." >&2; fi

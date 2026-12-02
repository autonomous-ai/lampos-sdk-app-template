#!/usr/bin/env bash
# Install the lampOS SDKs from the pinned tag into this folder (the SDKs are not on PyPI or npm yet).
set -euo pipefail
cd "$(dirname "$0")/.."
step=start
trap 'echo "setup.sh failed at: $step (exit $?). The line above this one is the reason." >&2' ERR
# What this needs, said before anything starts (a team on a fresh Ubuntu otherwise finds out one step at a time).
echo "setup.sh needs: git; Python 3.10+ with venv (Ubuntu or Debian: sudo apt install python3-venv); and, optional, Node 20+ for the JavaScript SDK and git-lfs for the lamp's 3D model."
fail() { echo "setup.sh: $1" >&2; exit 2; }
command -v git >/dev/null 2>&1 || fail "git is missing: install it, then run this again."
command -v python3 >/dev/null 2>&1 || fail "python3 is missing: install Python 3.10 or newer, then run this again."
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' || fail "Python 3.10 or newer is needed (this one is $(python3 -V 2>&1))."
probe="$(mktemp -d)"; python3 -m venv "$probe/v" >/dev/null 2>&1 && ok=1 || ok=0; rm -rf "$probe"; [ "$ok" = 1 ] || fail "python3 cannot make a venv here. Ubuntu or Debian: sudo apt install python3-venv (for 3.12: python3.12-venv), then run this again."
git lfs version >/dev/null 2>&1 || echo "note: git-lfs is not installed. The SDK does not need it, but the lamp's 3D model does: install git-lfs before the virtual lamp (README step 1)." >&2
have_node=0
if command -v node >/dev/null 2>&1 && command -v npm >/dev/null 2>&1 && [ "$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null || echo 0)" -ge 20 ]; then have_node=1; else echo "note: Node 20+ (with npm) was not found: the JavaScript SDK step will be skipped. The Python SDK is all the template needs." >&2; fi
TAG="$(cat SDK_TAG)"
step="clone lampOS at $TAG into .vendor/lampOS (needs git, and git-lfs for the 3D model)"
[ -d .vendor/lampOS ] || git clone -q --depth 1 --branch "$TAG" "${LAMPOS_REPO:-https://github.com/autonomous-ai/lampOS.git}" .vendor/lampOS
# git-lfs never initialised on this computer leaves the 3D model a pointer file: switch it on for this clone (this folder only), then fetch the real file.
if git lfs version >/dev/null 2>&1; then git -C .vendor/lampOS lfs install --local >/dev/null && git -C .vendor/lampOS lfs pull >/dev/null 2>&1 || echo "note: git lfs pull failed (network?); run it again in .vendor/lampOS before the virtual lamp." >&2; fi
step="python venv (needs Python 3.10+)"
python3 -m venv .venv
step="pip install the Python SDK and lamp-mcp"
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

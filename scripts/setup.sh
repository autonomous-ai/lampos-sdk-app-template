#!/usr/bin/env bash
# Install the lampOS SDKs from the pinned tag into this folder (the SDKs are not on PyPI or npm yet).
set -euo pipefail
cd "$(dirname "$0")/.."
step=start
trap 'echo "setup.sh failed at: $step (exit $?). The line above this one is the reason." >&2' ERR
TAG="$(cat SDK_TAG)"
step="clone lampOS at $TAG into .vendor/lampOS (needs git, and git-lfs for the 3D model)"
[ -d .vendor/lampOS ] || git clone -q --depth 1 --branch "$TAG" "${LAMPOS_REPO:-https://github.com/autonomous-ai/lampOS.git}" .vendor/lampOS
step="python venv (needs Python 3.10+)"
python3 -m venv .venv
step="pip install the Python SDK and lamp-mcp"
.venv/bin/pip install -q --disable-pip-version-check -e ".vendor/lampOS/lampOS/sdk/python" -e ".vendor/lampOS/lampOS/sdk/mcp" pytest
step="npm install the JavaScript SDK (needs Node 20+)"
(cd examples/lamp-only/js && npm install --install-links ../../../.vendor/lampOS/lampOS/sdk/js)
step=done
echo "SDKs from $TAG installed: .venv (Python, lamp-mcp) and examples/lamp-only/js/node_modules (JavaScript)."

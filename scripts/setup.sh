#!/usr/bin/env bash
# Install the lampOS SDKs from the pinned tag into this folder (the SDKs are not on PyPI or npm yet).
set -euo pipefail
cd "$(dirname "$0")/.."
TAG="$(cat SDK_TAG)"
[ -d .vendor/lampOS ] || git clone -q --depth 1 --branch "$TAG" "${LAMPOS_REPO:-https://github.com/autonomous-ai/lampOS.git}" .vendor/lampOS
python3 -m venv .venv
.venv/bin/pip install -q -e ".vendor/lampOS/lampOS/sdk/python" -e ".vendor/lampOS/lampOS/sdk/mcp" pytest
(cd examples/lamp-only/js && npm install --silent --install-links ../../../.vendor/lampOS/lampOS/sdk/js)
echo "SDKs from $TAG installed: .venv (Python, lamp-mcp) and examples/lamp-only/js/node_modules (JavaScript)."

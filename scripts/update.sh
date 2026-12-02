#!/usr/bin/env bash
# Bring .vendor/lampOS up to date with SDK_TAG (a tag or a branch such as sim-2/mujoco-try, which moves) and reinstall the SDKs from it.
# setup.sh clones with --depth 1 and never fetches again: run this after `git pull` of the template, or when the lampOS branch has new commits.
set -euo pipefail
cd "$(dirname "$0")/.."
step=start
trap 'echo "update.sh failed at: $step (exit $?). The line above this one is the reason." >&2' ERR
REF="$(cat SDK_TAG)"
[ -d .vendor/lampOS ] || { echo "no .vendor/lampOS yet: run ./scripts/setup.sh first" >&2; exit 2; }
before="$(git -C .vendor/lampOS rev-parse --short HEAD)"
# The lamp's 3D model is a Git LFS file: without git-lfs it stays a small pointer file and the 3D page is blank.
lfs=1
git lfs version >/dev/null 2>&1 || { lfs=0; echo "WARNING: git-lfs is not installed, so the lamp's 3D model will stay a pointer file and the page will be blank. Install git-lfs (https://git-lfs.com), run 'git lfs install', then: git -C .vendor/lampOS lfs pull" >&2; }
step="fetch $REF from lampOS (needs git, network)"
git -C .vendor/lampOS fetch -q --depth 1 origin "$REF"
step="check out $REF"
git -C .vendor/lampOS checkout -q --detach FETCH_HEAD
after="$(git -C .vendor/lampOS rev-parse --short HEAD)"
step="git lfs pull (the 3D model)"
[ "$lfs" = 0 ] || { git -C .vendor/lampOS lfs install --local >/dev/null; git -C .vendor/lampOS lfs pull; }
if [ "$before" = "$after" ]; then echo "lampOS is already at $REF ($after)."; exit 0; fi
if command -v npm >/dev/null 2>&1 && [ -d examples/lamp-only/js/node_modules ]; then
  step="npm install the JavaScript SDK again (it is copied, not linked)"
  (cd examples/lamp-only/js && npm install --install-links ../../../.vendor/lampOS/lampOS/sdk/js)
fi
echo "lampOS $REF: $before -> $after. The Python SDK (editable) follows the files. Now rebuild the lamp: docs/setup.md step 2 (the container line with --build, or cargo build and the model)."

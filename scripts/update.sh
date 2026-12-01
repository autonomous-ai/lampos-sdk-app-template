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
step="fetch $REF from lampOS (needs git, network)"
git -C .vendor/lampOS fetch -q --depth 1 origin "$REF"
step="check out $REF"
git -C .vendor/lampOS checkout -q --detach FETCH_HEAD
after="$(git -C .vendor/lampOS rev-parse --short HEAD)"
if [ "$before" = "$after" ]; then echo "lampOS is already at $REF ($after)."; exit 0; fi
step="npm install the JavaScript SDK again (it is copied, not linked)"
(cd examples/lamp-only/js && npm install --install-links ../../../.vendor/lampOS/lampOS/sdk/js)
echo "lampOS $REF: $before -> $after. The Python SDK (editable) follows the files. Now rebuild the lamp: README step 1 (the container line with --build, or cargo build and the model)."

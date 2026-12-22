#!/usr/bin/env bash
# Rebase the worktree on origin/master and push, stopping at the first failure.
# The offline list conflicts nearly every time: take origin's and regenerate it.
# Two pushes have gone out mid-rebase from chained commands (a ';' chain, then '| tail && push'):
# this script exists so the push only runs once the rebase is finished and the offline check passes.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
for try in 1 2 3; do
  git fetch -q origin
  if ! git rebase origin/master >/dev/null 2>&1; then
    while [ -d "$(git rev-parse --git-path rebase-merge)" ] || [ -d "$(git rev-parse --git-path rebase-apply)" ]; do
      bad=$(git diff --name-only --diff-filter=U)
      if [ "$bad" != "data/offline-manifest.json" ]; then
        echo "STOP: rebase conflict outside the offline list: $bad" >&2; exit 1
      fi
      git checkout --ours data/offline-manifest.json
      python -X utf8 scripts/build-offline-manifest.py >/dev/null
      git add data/offline-manifest.json
      GIT_EDITOR=true git rebase --continue >/dev/null 2>&1 || true
    done
  fi
  python -X utf8 scripts/build-offline-manifest.py --check | tail -1
  if git push -q origin HEAD:master; then git log --oneline -1 origin/master; exit 0; fi
  echo "master moved; trying again ($try)" >&2
done
echo "STOP: push failed three times" >&2; exit 1

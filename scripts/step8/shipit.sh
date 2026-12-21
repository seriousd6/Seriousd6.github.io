#!/bin/sh
# Publish reviewed Step 8 files: build one commit on origin/master from the listed working-tree files,
# check it in a fresh copy on D:, and push ONLY if every check passes and origin has not moved.
# The Step 8 checklist is regenerated (with these files counted as live) and included in the commit.
#
# usage (from the repo root): sh scripts/step8/shipit.sh MSGFILE PATHSFILE
#   MSGFILE    commit message (end it with the Co-Authored-By line)
#   PATHSFILE  space- or newline-separated repo paths to publish, as they are in the working tree
# exit 0 pushed, 1 failed (logs kept in the D: copy), 2 origin moved onto the same files (rerun)
# If origin moves during the checks but the new commits touch none of the shipped files, the commit is
# rebuilt on the new origin (manifest recomputed) and pushed without repeating the checks, up to 5 times.
set -u
REPO=$(git rev-parse --show-toplevel) || exit 1
cd "$REPO" || exit 1
MSG="$1"; PATHS=$(cat "$2")
BRANCH=$(git symbolic-ref --short HEAD)
git fetch -q origin || exit 1
python -X utf8 scripts/step8/status.py --shipping $PATHS || exit 1
BASE=$(git rev-parse origin/master)
N=$(python -X utf8 scripts/step8/publish.py . "$MSG" --from-tree $PATHS docs/agents/step8-checklist.md | tail -1)
case "$N" in [0-9a-f]*) ;; *) echo "publish failed: $N"; exit 1;; esac
echo "NEW $N"
D="/d/kbs-check-$(echo $N | cut -c1-9)"
mkdir "$D" && git archive "$N" | tar -x -C "$D" || exit 1
cd "$D" || exit 1
export PYTHONUTF8=1
fail=0
python scripts/validate-data.py > v1.log 2>&1 || fail=1; tail -1 v1.log
python scripts/validate-synthesis.py > v2.log 2>&1 || fail=1; tail -1 v2.log
python scripts/validate-commentary.py > v3.log 2>&1 || fail=1; tail -1 v3.log
python scripts/audit-synthesis-quality.py --gate --worst 0 --boilerplate 0 > v4.log 2>&1 || fail=1; tail -1 v4.log
python scripts/build-offline-manifest.py --check > v5.log 2>&1 || fail=1; tail -1 v5.log
if [ $fail -ne 0 ]; then echo "CHECKS FAILED: not pushing $N (logs in $D)"; exit 1; fi
cd "$REPO" || exit 1
tries=0
while :; do
  git fetch -q origin
  if git merge-base --is-ancestor origin/master "$N"; then
    git push origin "$N:master" 2>&1 | tail -1
    git fetch -q origin
    git merge-base --is-ancestor "$N" origin/master && break
  fi
  tries=$((tries+1))
  NEWBASE=$(git rev-parse origin/master)
  OVERLAP=$(git diff --name-only "$BASE" "$NEWBASE" -- $PATHS docs/agents/step8-checklist.md scripts/step8/ scripts/validate-data.py scripts/validate-synthesis.py scripts/validate-commentary.py scripts/audit-synthesis-quality.py scripts/build-offline-manifest.py)
  if [ -n "$OVERLAP" ] || [ $tries -gt 5 ]; then echo "ORIGIN MOVED: not pushing $N; rerun ($OVERLAP)"; rm -rf "$D"; exit 2; fi
  echo "origin moved to $NEWBASE without touching these files; rebuilding on it"
  BASE=$NEWBASE
  N=$(python -X utf8 scripts/step8/publish.py . "$MSG" --from-tree $PATHS docs/agents/step8-checklist.md | tail -1)
  case "$N" in [0-9a-f]*) ;; *) echo "publish failed: $N"; exit 1;; esac
  echo "NEW $N"
done
# move this worktree's branch to the pushed commit; keep uncommitted Step 8 work, refresh everything else
git update-ref "refs/heads/$BRANCH" "$N"
git reset -q
git status --short | awk '$1!="??"{print $2}' | grep -v -e '^data/commentary/' -e '^docs/agents/step8-' -e '^docs/agents/doctrine-review' -e '^scripts/step8/' | xargs -r git checkout HEAD --
rm -rf "$D"
echo "PUSHED $N"

#!/bin/sh
# push-when-green.sh: publish committed study-guide work to master only if every check passes (Step 6b lane).
#
# INTENT: master deploys the site on every push, and other sessions push every few minutes. This rebases the
#   current branch onto origin/master, runs the validators and the build, runs the full page check
#   (tools/check-pages.mjs, about ten minutes), and pushes HEAD to master only if all of it is green. If master moved
#   while the page check ran, it rebases again, reruns the validators and the build (not the page check), and
#   pushes; up to twelve tries (other sessions push often, and four ran out twice on 2026-12-23).
# USE: commit first (the tree must be clean), then from the repo root:
#      sh scripts/study-guides/push-when-green.sh [LOGDIR]
#   Run it in the background; it prints one line per step and ends with "PUSHED <commit>" or a FAILED line.
#   LOGDIR (default: $TMPDIR or /tmp) gets build.log and check-pages.log.
# RESUME: if it stops on a failure, fix, commit, and run it again; it starts from the rebase.
# CONFLICTS: data/offline-manifest.json conflicts on most rebases, once per commit that touched it; it is
#   generated, so each round takes master's copy
#   and regenerates it. Any other conflict stops the script with the rebase in progress: resolve it by hand.
cd "$(git rev-parse --show-toplevel)" || exit 1
export PYTHONUTF8=1
LOG=${1:-${TMPDIR:-/tmp}}
mkdir -p "$LOG"

rebase() {
  git fetch -q origin
  # each of our commits that touched the manifest can conflict on it, so resolve as many rounds as it takes
  git rebase origin/master >/dev/null 2>&1
  n=0
  while [ -d .git/rebase-merge ] || [ -d .git/rebase-apply ]; do
    n=$((n + 1))
    [ "$(git diff --name-only --diff-filter=U)" = "data/offline-manifest.json" ] && [ $n -le 30 ] \
      || { echo "REBASE FAILED"; git status --short | head; exit 1; }
    git checkout --theirs data/offline-manifest.json && python scripts/build-offline-manifest.py >/dev/null \
      && git add data/offline-manifest.json || { echo "REBASE FAILED"; git status --short | head; exit 1; }
    GIT_EDITOR=true git rebase --continue >/dev/null 2>&1
  done
  python scripts/build-offline-manifest.py >/dev/null
  if git status --short | grep -q offline-manifest; then git add data/offline-manifest.json; git commit -q --amend --no-edit; fi
  git status --short | grep -q . && { echo "DIRTY after rebase"; git status --short; exit 1; }
  echo "based on $(git log --oneline -1 origin/master)"
}

checks() {
  for s in validate-data validate-commentary check-study-guides validate-topics-registry validate-synthesis; do
    python scripts/$s.py >/dev/null 2>&1 || { echo "FAIL $s"; exit 1; }
  done
  python scripts/validate-library-format.py --all >/dev/null 2>&1 || { echo "FAIL validate-library-format"; exit 1; }
  npm run build > "$LOG/build.log" 2>&1 || { echo "BUILD FAILED (see $LOG/build.log)"; exit 1; }
}

rebase; checks
node tools/check-pages.mjs > "$LOG/check-pages.log" 2>&1; rc=$?
tail -1 "$LOG/check-pages.log"
[ $rc -eq 0 ] || { echo "CHECK-PAGES FAILED rc=$rc (see $LOG/check-pages.log)"; grep -i "fail" "$LOG/check-pages.log" | head -20; exit 1; }
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
  if git push -q origin HEAD:master 2>/dev/null; then git fetch -q origin; echo "PUSHED $(git log --oneline -1 origin/master)"; exit 0; fi
  git fetch -q origin
  echo "master moved: $(git diff --name-only HEAD...origin/master | tr '\n' ' ')"
  rebase; checks
done
echo "PUSH GAVE UP"; exit 1

#!/bin/bash
# Refresh the NOMAD box's Bible site to origin/master. B - Mgr's job; see docs/agents/box-refresh.md.
# Run it from the MAIN clone (bash scripts/box/refresh-box.sh), never from kbs-box: it resets kbs-box under itself.
#   1. waits until no refresh holds the box's lock (a WSL timeout counts as held);
#   2. sets the kbs-box worktree exactly to the newest master commit whose GitHub Validate passed
#      (fetch, reset --hard, clean -fd; never -x); commits still testing go with a later refresh;
#   3. runs kbs-box's own scripts/box/refresh-bible-site.sh, from a copy in a temporary folder so a later reset of
#      kbs-box cannot change it mid-run (build, copy, swap, restart, private versions, page check);
#   4. runs box-check.sh on the box and shows the offline list's date.
export MSYS_NO_PATHCONV=1 PYTHONUTF8=1
GH="/c/Users/David Seis/Documents/GitHub"
SITE="$GH/kbs-box"
LOG="${REFRESH_LOG:-$GH/refresh-after.log}"
HERE="$(cd "$(dirname "$0")" && pwd)"
L=/opt/project-nomad/storage/bible-study/.refresh-lock
while true; do
  r=$(wsl.exe -d nomad -u root -- sh -c "if [ -d $L ]; then echo held; else echo free; fi" 2>/dev/null | tr -d '\r\0')
  [ "$r" = free ] && break
  sleep 60
done
echo "lock free $(date +%H:%M)"
# Copy only a commit whose own GitHub Validate passed (David, 2026-12-23): before this, commits that landed after the
# one a session sent were copied before their tests finished. Take the NEWEST passed commit on master: newer ones
# still testing wait for the next refresh (waiting on the tip never settles: Validate takes ~14 min, pushes come every
# few minutes). Every passed commit is newer than or equal to what a refresh put on the box before, so the box is never
# rolled back. A failed run is named, so its owner can be told; the commits under it still go if they passed.
cd "$SITE" || { echo "no kbs-box"; exit 1; }
git fetch -q origin; T=""
for c in $(git rev-list --first-parent -n 40 origin/master); do
  s=$(gh run list --commit $c --workflow Validate --json status,conclusion -q '.[0]|"\(.status) \(.conclusion)"' 2>/dev/null)
  case "$s" in
    "completed success") T=$c; break;;
    "completed cancelled"|""|"null null") ;;                # superseded or never run: look further back
    completed*) echo "Validate FAILED on $(git log -1 --format='%h %s' $c) ('${s#completed }'): tell the commit's owner; it is not copied.";;
    *) echo "still testing: $(git log -1 --format='%h %s' $c) (goes with a later refresh)";;
  esac
done
[ -n "$T" ] || { echo "no commit in the last 40 on master has a passed Validate: not refreshing."; exit 1; }
echo "Validate success on the newest passed master $(git rev-parse --short $T)"
git reset -q --hard $T && git clean -q -fd && git log -1 --oneline \
  || { echo "kbs-box could not be set to $T"; exit 1; }
RUN=$(mktemp -d)/refresh-bible-site.sh && cp "$SITE/scripts/box/refresh-bible-site.sh" "$RUN" \
  || { echo "could not copy the refresh script"; exit 1; }
bash "$RUN" "$SITE" > "$LOG" 2>&1; rc=$?; rm -rf "$(dirname "$RUN")"
echo "refresh_rc=$rc"; tr -d '\0' < "$LOG" | tail -8
sleep 30
for i in 1 2 3; do wsl.exe -d nomad -u root --exec sh -s < "$HERE/box-check.sh" && break; sleep 30; done
wsl.exe -d nomad -u root -- ls -la /opt/project-nomad/storage/bible-study/site/assets/offline-pages.json 2>&1 | cut -c1-160
exit $rc

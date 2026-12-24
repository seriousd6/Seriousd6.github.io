#!/bin/bash
# Refresh the NOMAD box's Bible site to origin/master. B - Mgr's job; see docs/agents/box-refresh.md.
# Run it from the MAIN clone (bash scripts/box/refresh-box.sh), never from kbs-box: it resets kbs-box under itself.
#   1. waits until no refresh holds the box's lock (a WSL timeout counts as held);
#   2. waits for GitHub's Validate on the newest master, then sets the kbs-box worktree exactly to that commit
#      (fetch, reset --hard, clean -fd; never -x); a failed Validate stops here and copies nothing;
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
# Take the newest master only once GitHub's Validate has passed on that very commit (David, 2026-12-23): a commit
# that landed after the one a session sent is otherwise copied before its own tests finish. A run cancelled by a
# newer push is followed to the newer master. A failed run copies nothing: the box keeps what it has (never rolled
# back to an older commit) and the output names the commit to tell its owner.
cd "$SITE" || { echo "no kbs-box"; exit 1; }
T=""
for i in $(seq 1 90); do                                     # up to about 45 minutes
  git fetch -q origin; N=$(git rev-parse origin/master)
  s=$(gh run list --commit $N --workflow Validate --json status,conclusion -q '.[0]|"\(.status) \(.conclusion)"' 2>/dev/null)
  case "$s" in
    "completed success") T=$N; break;;
    "completed cancelled"|"") sleep 30;;                    # superseded (the next look finds the newer master), or not listed yet
    completed*) echo "Validate on the newest master $(git log -1 --format='%h %s' $N) is '${s#completed }': not refreshing; tell the commit's owner."; exit 1;;
    *) sleep 30;;                                            # queued or in progress
  esac
done
[ -n "$T" ] || { echo "Validate on master did not finish in 45 minutes: not refreshing; queue again later."; exit 1; }
echo "Validate success on the newest master $(git rev-parse --short $T)"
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

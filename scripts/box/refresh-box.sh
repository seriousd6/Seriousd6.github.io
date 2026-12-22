#!/bin/bash
# Refresh the NOMAD box's Bible site to origin/master. B - Mgr's job; see docs/agents/box-refresh.md.
# Run it from the MAIN clone (bash scripts/box/refresh-box.sh), never from kbs-box: it resets kbs-box under itself.
#   1. waits until no refresh holds the box's lock (a WSL timeout counts as held);
#   2. sets the kbs-box worktree exactly to origin/master (fetch, reset --hard, clean -fd; never -x);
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
cd "$SITE" && git fetch -q origin && git reset -q --hard origin/master && git clean -q -fd && git log -1 --oneline \
  || { echo "kbs-box could not be set to origin/master"; exit 1; }
RUN=$(mktemp -d)/refresh-bible-site.sh && cp "$SITE/scripts/box/refresh-bible-site.sh" "$RUN" \
  || { echo "could not copy the refresh script"; exit 1; }
bash "$RUN" "$SITE" > "$LOG" 2>&1; rc=$?; rm -rf "$(dirname "$RUN")"
echo "refresh_rc=$rc"; tr -d '\0' < "$LOG" | tail -8
sleep 30
for i in 1 2 3; do wsl.exe -d nomad -u root --exec sh -s < "$HERE/box-check.sh" && break; sleep 30; done
wsl.exe -d nomad -u root -- ls -la /opt/project-nomad/storage/bible-study/site/assets/offline-pages.json 2>&1 | cut -c1-160
exit $rc

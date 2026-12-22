#!/bin/bash
# Refreshes the copy of the Kingdom Bible Study site that NOMAD serves on port 8550, and the
# mirror of its source in the box's Git server.
#
# B - Mgr runs it through scripts/box/refresh-box.sh (see docs/agents/box-refresh.md), which builds from the
# kbs-box worktree. By hand, from Git Bash on the PC:
#
#   bash scripts/box/refresh-bible-site.sh "/c/Users/me/Documents/GitHub/kbs-box"
#
# It lived in nomad-pantry as ops/refresh-bible-site.sh until 2026-12-21 (last there at a16b1d68). David moved it here,
# so a fix to it no longer waits on that repository's whole test suite.
#
# It builds the site exactly as its own deploy does (npm run build, then the data folder and the
# redirect pages), copies the result into the box, and pushes the source to the remote named
# "box" if the repository has one. Nothing in the site's repository is changed.
set -euo pipefail
SITE=${1:?give the path of the site repository}
DISTRO=${NOMAD_DISTRO:-nomad}
DEST=/opt/project-nomad/storage/bible-study/site
# A busy box sometimes refuses a wsl call with Wsl/Service/WSAETIMEDOUT before the command starts; then the call
# is tried again, 3 tries 20 s apart (2026-12-20: one refused call after the swap left the site down 18 minutes).
# wsl.exe prints its OWN errors on standard output, in UTF-16, and exits 127; only the command's errors come on
# standard error. So both are kept and searched; until 2026-12-21 only standard error was, no refusal was ever
# retried, and a refused swap stopped a refresh (B - Mgr). A command's output is printed once it has finished.
# wsl_pipe, for calls that read the tar on standard input, is never retried: the input is gone by then.
wsl_refused() { cat "$@" | tr -d '\0' | grep -a -q -e WSAETIMEDOUT -e 'Wsl/Service'; }
wsl() {
  local out err rc try
  out=$(mktemp); err=$(mktemp)
  for try in 1 2 3; do
    if MSYS_NO_PATHCONV=1 wsl.exe -d "$DISTRO" --exec bash -c "$1" >"$out" 2>"$err"; then rc=0; else rc=$?; fi
    if [ $rc -ne 0 ] && [ $try -lt 3 ] && wsl_refused "$out" "$err"; then
      echo "WSL refused the call (try $try of 3): $(tr -d '\0\r' < "$out" | grep -a -o 'Wsl/Service/[A-Z_]*' | head -1); trying again in 20 s." >&2
      sleep 20
      continue
    fi
    tr -d '\0' < "$out"
    tr -d '\0' < "$err" >&2
    rm -f "$out" "$err"
    return $rc
  done
}
wsl_pipe() { MSYS_NO_PATHCONV=1 wsl.exe -d "$DISTRO" --exec bash -c "$1"; }
# copy_in MAKER: unpacks the tar that the function MAKER writes into $DEST.new. A copy refused by a WSL timeout is
# made again from the start, 3 tries 20 s apart: its input is gone after a try, so the tar is made anew each time,
# and tar overwrites whatever a failed try left (2026-12-20: B - Mgr, at David's request).
copy_in() {
  local out err rc try
  out=$(mktemp); err=$(mktemp)
  for try in 1 2 3; do
    if "$1" | MSYS_NO_PATHCONV=1 wsl.exe -d "$DISTRO" --exec bash -c "tar -xf - -C $DEST.new" >"$out" 2>"$err"; then rc=0; else rc=$?; fi
    if [ $rc -ne 0 ] && [ $try -lt 3 ] && wsl_refused "$out" "$err"; then
      echo "WSL refused the copy (try $try of 3); copying again in 20 s." >&2
      sleep 20
      continue
    fi
    tr -d '\0' < "$out"
    tr -d '\0' < "$err" >&2
    rm -f "$out" "$err"
    return $rc
  done
}

# One refresh at a time, for the whole run: two at once share the .new folder, and the box was left with 2,522 of
# 14,843 files, data not counted (2026-12-15). mkdir succeeds for one of them only.
# A refresh takes about 15 minutes, so a lock older than 2 hours was left by a run that was killed: it is removed and
# this run goes on (before, a killed run stopped every later refresh until someone removed the lock by hand).
LOCK=/opt/project-nomad/storage/bible-study/.refresh-lock
if ! wsl "mkdir $LOCK 2>/dev/null"; then
  if wsl "[ \$(( \$(date +%s) - \$(stat -c %Y $LOCK) )) -gt 7200 ] && rmdir $LOCK && mkdir $LOCK"; then
    echo "A lock more than 2 hours old, left by a killed refresh, was removed." >&2
  else
    echo "Another refresh is running (or one was killed): $LOCK is there since $(wsl "stat -c %y $LOCK 2>/dev/null | cut -c1-16")." >&2
    echo "If none is running: wsl -d $DISTRO -- rmdir $LOCK" >&2
    exit 1
  fi
fi
# Once the swap has happened the container must be restarted, whatever fails after it: it holds the folder it was
# given, and the swap deleted that folder. So the restart is done on the way out, with the lock's removal.
SWAPPED=0
restart_site() {
  wsl "if [ -n \"\$(docker ps -q -f name=^nomad_custom_bible_study\$)\" ]; then docker restart nomad_custom_bible_study >/dev/null && echo 'Bible Study restarted on the new copy.'; else echo 'Bible Study is asleep; it serves the new copy when woken.'; fi"
}
# check_pages: asks the container for three pages and fails unless each answers 200. It waits up to 30 s for a
# container that has just started; a container that is asleep passes. A restart that "worked" can still leave a
# site that does not answer, and nothing else in the refresh looks at the pages.
check_pages() {
wsl "c=nomad_custom_bible_study; [ -n \"\$(docker ps -q -f name=^\$c\$)\" ] || { echo 'Pages not checked: Bible Study is asleep.'; exit 0; }; ip=\$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}} {{end}}' \$c | cut -d' ' -f1); for try in 1 2 3 4; do bad=0; out=''; for p in / /biblepedia/ /answers/; do code=\$(curl -s -o /dev/null -w '%{http_code}' -m 15 -H \"Host: \$c\" http://\$ip:80\$p); out=\"\$out \$p \$code\"; [ \"\$code\" = 200 ] || bad=1; done; [ \$bad = 0 ] && { echo \"Pages answer:\$out\"; exit 0; }; sleep 10; done; echo \"Pages do NOT answer 200:\$out\" >&2; exit 1"
}
on_exit() {
  local rc=$?
  if [ "$SWAPPED" = 1 ]; then
    restart_site || { echo "WARNING: Bible Study was NOT restarted and serves a deleted folder: wsl -d $DISTRO -u root -- docker restart nomad_custom_bible_study" >&2; rc=1; }
  fi
  wsl "rmdir $LOCK" || echo "WARNING: the lock was not removed: wsl -d $DISTRO -- rmdir $LOCK" >&2
  exit $rc
}
trap on_exit EXIT

# Docker on the box must be the box's own, and it must know the Bible Study container, running or asleep: otherwise the
# restart after the swap cannot reach it and the site serves a deleted folder. 2026-12-20, 23:20: Docker Desktop's WSL
# integration put its socket over the box's, docker there answered "docker-desktop", and the container looked missing
# (a missing container read as "asleep"). Nothing has been changed yet, so stopping here leaves the site as it was.
ENGINE=$(wsl "docker info --format '{{.Name}}' 2>/dev/null" | tr -d '\r') || ENGINE=
if [ "$ENGINE" != "$DISTRO" ]; then
  echo "Stopped before any change: docker on the box answers as \"${ENGINE:-nothing}\", not \"$DISTRO\" (Docker Desktop's WSL integration?)." >&2
  exit 1
fi
if [ -z "$(wsl "docker ps -a -q -f name=^nomad_custom_bible_study\$" | tr -d '\r')" ]; then
  echo "Stopped before any change: docker on the box has no nomad_custom_bible_study container, running or stopped." >&2
  exit 1
fi

cd "$SITE"
echo "Building (a few minutes)..."
npm run build >/dev/null

# Build into a new folder and swap, so the site is never half-copied.
# What the site is made of: the built pages (dist) at the top, then these paths of the repository at their own paths.
DATA_PATHS="data topics/_template topics/_template-book topics/index.html study-guides/_template
  $(for s in devotionals journal memorize plans reflections worship word verse-study; do echo "$s/index.html"; done)"
tar_dist() { tar -C dist -cf - .; }
tar_data() { tar -cf - $DATA_PATHS; }

# The fast copy (2026-12-22, David asked for it): the full copy sent 2.3 GB in 85,000 files through wsl.exe each time,
# nearly all of it unchanged. scripts/box/sitesync.py lists every file with its checksum; the box makes site.new from
# hard links of the live site, keeps the files that match and removes the rest (never writing into a file it shares
# with the live site), and only the missing files are sent. Before the swap, site.new is checked against the list,
# file by file, whichever way it was filled. Anything that fails before the check falls back to the full copy;
# FULL_COPY=1 asks for the full copy outright. The live site is only read until the swap.
BASE=$(dirname "$DEST")
SYNC=/tmp/kbs-sitesync.py
MANIFEST=$BASE/site.manifest
WORK=$(mktemp -d)
# wsl_in FILE CMD: runs CMD on the box with FILE as its input. A refused call is tried again, the file read anew.
wsl_in() {
  local try rc
  for try in 1 2 3; do
    if MSYS_NO_PATHCONV=1 wsl.exe -d "$DISTRO" --exec bash -c "$2" < "$1" >"$WORK/out" 2>"$WORK/err"; then rc=0; else rc=$?; fi
    if [ $rc -ne 0 ] && [ $try -lt 3 ] && wsl_refused "$WORK/out" "$WORK/err"; then sleep 20; continue; fi
    tr -d '\0' < "$WORK/err" >&2
    return $rc
  done
}
tar_need_dist() { tar -C dist --null --no-recursion -T "$WORK/need-dist" -cf -; }
tar_need_data() { tar --null --no-recursion -T "$WORK/need-data" -cf -; }
# Every step says "|| return 1": set -e does not act inside a function called by "if".
send_list() {
  echo "Listing the built site..."
  # Windows Python is given a Windows path: with MSYS_NO_PATHCONV=1 set, /tmp/... would reach it unchanged.
  python -X utf8 scripts/box/sitesync.py manifest "$(cygpath -m "$WORK/manifest")" dist $DATA_PATHS || return 1
  wsl_in scripts/box/sitesync.py "cat > $SYNC" && wsl_in "$WORK/manifest" "cat > $MANIFEST.new && mv $MANIFEST.new $MANIFEST"
}
fast_copy() {
  wsl "python3 $SYNC prepare $BASE $MANIFEST" > "$WORK/need" || return 1
  tr -d '\r' < "$WORK/need" | awk -F'\t' '$1 == "dist" { printf "%s%c", $2, 0 }' > "$WORK/need-dist" || return 1
  tr -d '\r' < "$WORK/need" | awk -F'\t' '$1 == "." { printf "%s%c", $2, 0 }' > "$WORK/need-data" || return 1
  if [ -s "$WORK/need-dist" ]; then copy_in tar_need_dist || return 1; fi
  if [ -s "$WORK/need-data" ]; then copy_in tar_need_data || return 1; fi
}
full_copy() {
  wsl "rm -rf $DEST.new && mkdir -p $DEST.new"
  copy_in tar_dist
  copy_in tar_data
}
START=$(date +%s)
LISTED=0
if send_list; then LISTED=1; else echo "Could not list the site for the fast copy; copying everything." >&2; fi
if [ "$LISTED" = 1 ] && [ "${FULL_COPY:-0}" != 1 ] && fast_copy; then
  echo "Fast copy done in $(( $(date +%s) - START )) s."
else
  [ "$LISTED" = 1 ] && [ "${FULL_COPY:-0}" != 1 ] && echo "The fast copy did not finish; copying everything." >&2
  full_copy
  echo "Full copy done in $(( $(date +%s) - START )) s."
fi
# Nothing is swapped in that does not match the list. Without a list (the box could not be sent one) the copy is not
# checked, as before 2026-12-22.
if [ "$LISTED" = 1 ]; then
  wsl "python3 $SYNC verify $BASE $MANIFEST" || {
    echo "Stopped before the swap: the new copy does not match what was built. The site is as it was." >&2
    echo "Run again with FULL_COPY=1; if that fails too, look at scripts/box/sitesync.py." >&2
    exit 1
  }
fi
rm -rf "$WORK"
# SWAPPED is set before the call: a call that fails partway may still have moved the folder, and a restart that was
# not needed costs a few seconds only.
# Removing the old copy after the swap only warns: the new copy is already in place, and stopping there skipped the
# private versions (2026-12-20: files left by a run as root could not be removed by this user). An old copy that
# cannot be removed before the swap stops the run, with the site untouched.
SWAPPED=1
wsl "test -f $DEST.new/index.html && test -f $DEST.new/sw.js && { rm -rf $DEST.old || { echo 'An old copy is in the way and could not be removed: wsl -d $DISTRO -u root -- rm -rf $DEST.old' >&2; false; }; } && { [ ! -d $DEST ] || mv $DEST $DEST.old; } && mv $DEST.new $DEST && { rm -rf $DEST.old 2>/dev/null || echo 'WARNING: the old copy was not fully removed: wsl -d $DISTRO -u root -- rm -rf $DEST.old' >&2; }"
# The container bind-mounts $DEST, and a bind mount holds the folder it was given, not the name: after the swap it
# serves the deleted old folder (403 and 404 everywhere; Nomad theology, 2026-12-13, down 01:56-03:15). A restart
# mounts the new one. A container that is asleep is left asleep; it mounts the new folder when it is woken.
# The restart comes straight after the swap, before the private versions and the recording are added and before the
# files are counted: until it, every page and data file fails ("Could not load ... data"), and on a busy box those
# steps took minutes (David saw it, 2026-12-21). Files added to the running site's folder are served at once.
restart_site && SWAPPED=0
wsl "find $DEST -type f | wc -l | xargs echo files on the box:" || true
# Licensed Bible versions are kept on the box only, beside the site and never in a repository; a refresh replaces the
# folder they were added to, so they are added again here. If that fails the site is still whole without them.
PRIVATE=/opt/project-nomad/storage/bible-study/private/apply.py
wsl "if [ -f $PRIVATE ]; then python3 $PRIVATE || echo 'WARNING: the private Bible versions were NOT added; run $PRIVATE by hand.' >&2; fi" \
  || echo "WARNING: could not reach the box to add the private Bible versions; run $PRIVATE by hand." >&2
# The recorded BSB reading (Bob Souer, public domain; David approved it for the box, 2026-12-21) is kept beside the site
# like the private versions, and apply.sh hard-links it into the new folder and lists it in data/audio-recordings.json.
# Nothing happens until the audio folder is there; if linking fails the site is still whole without it.
AUDIO=/opt/project-nomad/storage/bible-study/audio/apply.sh
wsl "if [ -f $AUDIO ]; then sh $AUDIO || echo 'WARNING: the recorded reading was NOT linked; run sh $AUDIO by hand.' >&2; fi" \
  || echo "WARNING: could not reach the box to link the recorded reading; run sh $AUDIO by hand." >&2
# One more restart if the pages do not answer; if they still do not, the run fails loudly.
if ! check_pages; then
  echo "Restarting Bible Study once more." >&2
  restart_site
  check_pages || { echo "WARNING: the site does not answer after two restarts: look at docker logs nomad_custom_bible_study" >&2; exit 1; }
fi

if git remote | grep -qx box; then
  git push -q box HEAD:refs/heads/master && echo "Source pushed to the box's Git server."
fi
echo "Done. Hard-refresh the site in the browser: it caches itself for offline use."

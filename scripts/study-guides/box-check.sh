#!/bin/sh
# box-check.sh: read-only check that study guides reached the NOMAD box after B - Mgr's refresh (Step 6b lane).
#
# INTENT: after a push, B - Mgr refreshes the box; this confirms each guide's pages, data and maps are in the box's
#   copy of the site, and that retired files are gone. It changes nothing.
# USE (from the PC, Git Bash; see the nomad-box skill for why it goes through a file):
#   export MSYS_NO_PATHCONV=1
#   tr -d '\r' < scripts/study-guides/box-check.sh | wsl -d nomad -u root -- bash -c "cat > /root/box-check.sh"
#   wsl -d nomad -u root -- sh /root/box-check.sh isaiah james genesis-1-11
#   Pass -gone SLUG for a retired data file that must be absent: sh /root/box-check.sh mark-1-8 -gone mark
# Do not run it while N - Mgr has asked for no wsl calls (a disk shrink): any wsl command restarts WSL.
root=/opt/project-nomad/storage/bible-study/site
gone=0
for a in "$@"; do
  if [ "$a" = "-gone" ]; then gone=1; continue; fi
  if [ $gone = 1 ]; then
    if [ -f "$root/data/study-guides/$a.json" ]; then echo "STILL THERE data/study-guides/$a.json"; else echo "gone  data/study-guides/$a.json"; fi
    gone=0; continue
  fi
  d=$root/study-guides/$a
  if [ -f "$d/index.html" ]; then echo "ok    $a: $(grep -o '<title>[^<]*' "$d/index.html" | head -1 | sed 's/<title>//')"; else echo "MISSING $a front page"; fi
  n=$(ls -d "$d"/[0-9]* 2>/dev/null | wc -l)
  echo "      $n session pages; leader page: $([ -f "$d/leader/index.html" ] && echo yes || echo NO)"
  [ -f "$root/data/study-guides/$a.json" ] && echo "      data file: yes" || echo "      data file: NO"
  for m in $(python3 -c 'import json,sys; print(" ".join(json.load(open(sys.argv[1])).get("maps", {})))' "$root/data/study-guides/$a.json" 2>/dev/null); do
    [ -f "$root/data/study-guides/maps/$m.webp" ] && echo "      map $m: yes" || echo "      map $m: MISSING"
  done
done

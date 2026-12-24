#!/bin/bash
# queue-refresh.sh COMMIT: wait until every GitHub run for COMMIT has finished, and refresh the box only if Validate
# passed. A refresh takes the NEWEST master when it starts, so one refresh covers every commit before it.
# Run in the background from the main clone; it ends with the refresh's result.
C=$(git rev-parse "${1:?give a commit}") || exit 1
for i in $(seq 1 80); do
  n=$(gh run list --commit $C --json status -q 'map(select(.status!="completed"))|length' 2>/dev/null)
  c=$(gh run list --commit $C --json name -q 'length' 2>/dev/null)
  vs=$(gh run list --commit $C --workflow Validate --json status -q '.[0].status' 2>/dev/null)  # Validate itself listed and done
  [ "$n" = 0 ] && [ "${c:-0}" -gt 0 ] && [ "$vs" = completed ] && break; sleep 30
done
gh run list --commit $C --json name,conclusion -q '.[]|"\(.name) \(.conclusion)"'
v=$(gh run list --commit $C --workflow Validate --json conclusion -q '.[0].conclusion')
if [ "$v" = cancelled ]; then  # a newer push superseded this run: follow the newest master instead
  git fetch -q origin; N=$(git rev-parse origin/master)
  if [ "$N" != "$C" ] && git merge-base --is-ancestor $C $N; then
    echo "Validate was cancelled for $C (superseded); following $N."; exec bash "$0" $N
  fi
fi
[ "$v" = success ] || { echo "Validate is '$v' for $C: not refreshing; tell the commit's owner."; exit 1; }
bash "$(dirname "$0")/refresh-box.sh"; rc=$?
# Keep the main clone (where this runs) at master: only when it has no local changes and nothing unpushed.
git fetch -q origin; if [ -z "$(git status --porcelain)" ] && [ "$(git rev-list --count origin/master..HEAD)" = 0 ]; then
  git merge -q --ff-only origin/master >/dev/null 2>&1 && echo "Main clone now at $(git rev-parse --short HEAD)"; fi
exit $rc

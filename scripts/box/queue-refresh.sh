#!/bin/bash
# queue-refresh.sh COMMIT: wait until every GitHub run for COMMIT has finished, and refresh the box only if Validate
# passed. A refresh takes the NEWEST master when it starts, so one refresh covers every commit before it.
# Run in the background from the main clone; it ends with the refresh's result.
C=$(git rev-parse "${1:?give a commit}") || exit 1
for i in $(seq 1 80); do
  n=$(gh run list --commit $C --json status -q 'map(select(.status!="completed"))|length' 2>/dev/null)
  c=$(gh run list --commit $C --json name -q 'length' 2>/dev/null)
  [ "$n" = 0 ] && [ "${c:-0}" -gt 0 ] && break; sleep 30
done
gh run list --commit $C --json name,conclusion -q '.[]|"\(.name) \(.conclusion)"'
v=$(gh run list --commit $C --workflow Validate --json conclusion -q '.[0].conclusion')
[ "$v" = success ] || { echo "Validate is '$v' for $C: not refreshing; tell the commit's owner."; exit 1; }
bash "$(dirname "$0")/refresh-box.sh"

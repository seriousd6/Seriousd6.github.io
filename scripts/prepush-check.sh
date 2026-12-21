#!/bin/bash
# Everything Validate runs, locally, before a push. Run from the clone or worktree root.
#   bash scripts/prepush-check.sh          in a worktree whose node_modules is a junction (never npm ci there)
#   bash scripts/prepush-check.sh --ci     in a clone with its own node_modules (runs npm ci first)
# Pass = last line "FINAL rc=0". Logs go to ../final-build.log and ../chk.log; delete them after.
export PYTHONUTF8=1; rc=0
[ "$1" = --ci ] && { npm ci --no-audit --no-fund >/dev/null 2>&1 || { echo npm ci failed; rc=1; }; }
npm run build > ../final-build.log 2>&1 || { echo build failed; tail -20 ../final-build.log; rc=1; }
for c in "validate-data.py" "validate-library-format.py --all" "validate-topics-registry.py" "validate-synthesis.py" "validate-commentary.py" "audit-synthesis-quality.py --gate --worst 0 --boilerplate 0"; do python scripts/$c > ../chk.log 2>&1 || { echo "FAIL $c"; tail -15 ../chk.log; rc=1; }; done
for f in assets/js/*.js assets/js/entries/*.js sw.js tools/*.mjs; do node --check "$f" || rc=1; done
node tools/test-sw-data-cache.mjs | tail -1 || rc=1
node tools/check-pages.mjs 2>&1 | tail -12; [ ${PIPESTATUS[0]} = 0 ] || rc=1
echo "FINAL rc=$rc"; git status --short | head

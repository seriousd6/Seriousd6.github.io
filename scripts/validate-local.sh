#!/bin/bash
# validate-local.sh — the checks of .github/workflows/validate.yml, run on this computer before a push.
#
# The workflow is the source of truth: it runs on every push to master and the site goes live only when it passes.
# This script copies its run: lines (all but npm ci, packaging and deploy), so a session can find a failure before
# pushing. If the workflow gains or loses a step, change this file to match.
#
# Usage: bash scripts/validate-local.sh [--pages]
#   Prints "[rc] command" for each step, the end of a failing step's output, and last "DONE rc=N" (N = steps failed).
#   --pages also runs tools/check-pages.mjs (about 15 minutes here; the workflow runs it too).
cd "$(dirname "$0")/.." || exit 1
export PYTHONIOENCODING=utf-8 PYTHONUTF8=1   # Windows: let the Python checks print any character to a file
PY=python3; command -v python3 >/dev/null 2>&1 && python3 -c '' 2>/dev/null || PY=python
LOG=$(mktemp); trap 'rm -f "$LOG"' EXIT
fail=0
step() { "$@" > "$LOG" 2>&1; rc=$?; echo "[$rc] $*"; if [ $rc -ne 0 ]; then tail -30 "$LOG"; fail=$((fail+1)); fi; }

# job "validate"
step $PY scripts/validate-data.py
step $PY scripts/validate-library-format.py --all
step $PY scripts/check-study-guides.py
step $PY scripts/update-library-paths.py --check
step $PY scripts/update-library-search-index.py --check
step $PY scripts/validate-topics-registry.py
step $PY scripts/validate-synthesis.py
step $PY scripts/validate-commentary.py
step $PY scripts/audit-synthesis-quality.py --gate --worst 0 --boilerplate 0

# job "pages"
js_ok=0; for f in assets/js/*.js assets/js/entries/*.js sw.js tools/*.mjs; do node --check "$f" > "$LOG" 2>&1 || { echo "  $f:"; tail -5 "$LOG"; js_ok=1; }; done
echo "[$js_ok] node --check (every module)"; [ $js_ok -ne 0 ] && fail=$((fail+1))
step npm run build
step node tools/test-sw-data-cache.mjs
step grep -q "stamped by tools/stamp-data-versions.mjs" dist/sw.js
if [ "$1" = "--pages" ]; then step node tools/check-pages.mjs; grep -E "pages pass|questions .*find|^FAIL" "$LOG" | sed 's/^/    /' | head -10; fi

echo "DONE rc=$fail"

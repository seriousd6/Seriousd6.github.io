#!/usr/bin/env bash
# Copies into dist/ what `npm run build` does not emit: data/, authoring scaffolds and the
# verbatim redirect stubs. Used by validate.yml (the build that is checked and deployed) and
# deploy.yml (manual redeploy). Keep in sync with STATIC_DIRS / STATIC_FILES in
# tools/root-statics.mjs (the dev-server equivalent).
set -euo pipefail
cd "$(dirname "$0")/../.."
cp -r data dist/
# Authoring scaffolds (Astro skips _-prefixed routes)
mkdir -p dist/topics dist/study-guides
cp -r topics/_template topics/_template-book dist/topics/
cp -r study-guides/_template dist/study-guides/
# Redirect/retirement stubs excluded from Astro conversion
for stub in devotionals journal memorize plans reflections worship word verse-study; do
  mkdir -p "dist/$stub"
  cp "$stub/index.html" "dist/$stub/"
done
cp topics/index.html dist/topics/

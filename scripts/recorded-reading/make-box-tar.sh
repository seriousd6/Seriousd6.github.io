#!/bin/sh
# Make the tar B - Mgr unpacks on the box: audio/{apply.sh, README.md, souer/...}.
#   sh scripts/recorded-reading/make-box-tar.sh PACK_DIR OUT.tar
# PACK_DIR is pack.py's output (index.json, times/, <book>/<ch>.webm). Run from the repo root.
# The tar is not compressed: Opus does not shrink further. About 570 MB.
set -e
PACK=$1; OUT=$2
[ -f "$PACK/index.json" ] || { echo "No index.json in $PACK" >&2; exit 1; }
N=$(find "$PACK" -name '*.webm' | wc -l)
[ "$N" -eq 1189 ] || { echo "Expected 1189 chapters in $PACK, found $N" >&2; exit 1; }
STAGE=$(mktemp -d)
mkdir -p "$STAGE/audio"
cp scripts/recorded-reading/box/apply.sh scripts/recorded-reading/box/README.md "$STAGE/audio/"
cp -r "$PACK" "$STAGE/audio/souer"
tar -cf - -C "$STAGE" audio > "$OUT"   # stdout: GNU tar reads "C:..." as a remote host
rm -rf "$STAGE"
echo "Wrote $OUT: $N chapters, $(du -h "$OUT" | cut -f1)"

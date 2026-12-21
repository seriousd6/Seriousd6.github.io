#!/bin/sh
# Link the recorded Bible reading into the box's copy of the Bible site.
#   sh apply.sh            link it in (safe to run again)
#   sh apply.sh --remove   take it out of the site; this folder is left alone
# A site refresh replaces the whole site folder, so run this after every refresh
# (refresh-bible-site.sh does, beside the private versions). Hard links: no extra space.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
SITE=${BIBLE_SITE:-$HERE/../site}
DEST="$SITE/data/audio/souer"
LIST="$SITE/data/audio-recordings.json"   # which recordings this copy carries (recorded-voice.js)
say_list() { printf '{\n "note": "Recordings on the household box; written by apply.sh.",\n "recordings": [%s]\n}\n' "$1" > "$LIST.new" && chmod 644 "$LIST.new" && mv "$LIST.new" "$LIST"; }
if [ "$1" = "--remove" ]; then rm -rf "$DEST" "$DEST.new"; say_list ""; echo "Recorded reading removed from the site."; exit 0; fi
[ -f "$HERE/souer/index.json" ] || { echo "No recording in $HERE/souer: nothing linked." >&2; exit 1; }
[ -f "$SITE/index.html" ] || { echo "No site at $SITE: nothing linked." >&2; exit 1; }
mkdir -p "$SITE/data/audio"
rm -rf "$DEST.new"
cp -al "$HERE/souer" "$DEST.new"
rm -rf "$DEST"
mv "$DEST.new" "$DEST"
chmod 755 "$SITE/data/audio" "$DEST"
say_list '"souer"'
echo "Recorded reading linked into the site: $(find "$DEST" -name '*.webm' | wc -l) chapters."

#!/bin/sh
# Maps lane box check (docs/agents/maps-engine.md, "Checking on the box"): over HTTP, from inside the NOMAD box, that every
# map page answers, the tiles and map data are served, every map script imports the chunk that holds our engine, and Leaflet
# is gone. Read-only. Run from the PC:
#   export MSYS_NO_PATHCONV=1
#   wsl -d nomad -u root -- bash -c "cat > /root/box-check-maps.sh" < tools/box-check-maps.sh
#   wsl -d nomad -u root -- sh /root/box-check-maps.sh
# Then compare the "engine chunk" names it prints with `ls dist/assets/js | grep base-map` in your own build of the same
# commit: the name is a hash of the file's content, so the same name means the same engine.
IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}} {{end}}' nomad_custom_bible_study | awk '{print $1}')
H='Host: nomad_custom_bible_study'
S=/opt/project-nomad/storage/bible-study/site
get() { curl -s -o /dev/null -w '%{http_code}' -H "$H" "http://$IP$1"; }
bad=0
want() { got=$(get "$2"); [ "$got" = "$1" ] || bad=$((bad+1)); echo "$got $2$( [ "$got" = "$1" ] || echo "   <-- expected $1")"; }

echo "== pages"
for p in /maps/ /maps/timelapse/ "/history/?tab=timelapse" "/read/?ref=Luke+2" /biblepedia/bethlehem/ /biblepedia/galilee/ \
         "/study/passage/?ref=Romans+1" "/maps/?focus=31.7767,35.2345,12"; do want 200 "$p"; done
echo "== data and tiles"
for p in /data/maps/base/base.json /data/maps/places.json /data/maps/regions.json /data/maps/timelapse.json \
         /data/maps/tiles/0/0/0.webp /data/maps/tiles/5/19/12.webp /data/maps/tiles/9/306/207.webp \
         /data/maps/tiles/12/2448/1665.webp /data/maps/tiles/15/19585/13326.webp; do want 200 "$p"; done
echo "tiles on disk: $(find $S/data/maps/tiles -name '*.webp' | wc -l)"
echo "== Leaflet gone"
want 404 /assets/vendor/leaflet/leaflet.js
n=$(grep -rl 'vendor/leaflet' $S --include=*.html --include=*.js 2>/dev/null | wc -l); [ "$n" = 0 ] || bad=$((bad+1))
echo "built files naming vendor/leaflet: $n"
echo "== engine chunk in each map script"
for e in entries/maps.js entries/timelapse.js entries/biblepedia.js entries/reader.js; do
  c=$(grep -o 'base-map-[A-Za-z0-9_-]*\.js' "$S/assets/js/$e" | sort -u | head -1)
  if [ -z "$c" ]; then bad=$((bad+1)); echo "$e: imports no base-map chunk   <-- check"; continue; fi
  k=$(grep -c 'kbs-map-base-css' "$S/assets/js/$c")
  [ "$k" -ge 1 ] || bad=$((bad+1))
  echo "$e -> $c ($(get /assets/js/$c), engine inside: $k)"
done
sd=$(grep -l 'sd-pt-maps' $S/assets/js/*.js 2>/dev/null | head -1)
echo "passage study: $(basename "$sd") -> $(grep -o 'base-map-[A-Za-z0-9_-]*\.js' "$sd" | sort -u | head -1)"
echo "== $( [ $bad = 0 ] && echo OK || echo "$bad PROBLEM(S)" )"

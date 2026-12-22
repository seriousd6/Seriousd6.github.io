#!/bin/bash
# Check diagrams on the NOMAD box's copy of the site, after B - Mgr reports a refresh.
# Runs inside the box. From the PC (Git Bash), pipe it in so no path has to cross into WSL:
#   tr -d '\r' < scripts/diagrams/box-check.sh | MSYS_NO_PATHCONV=1 wsl -d nomad -u root --exec bash -s -- house-of-saul five-offerings
# Each id: the data file answers 200 with its title, and the diagram is in the browse catalog. Then the article pages
# the diagrams open on answer 200, and each Answers page in its "answers" list answers 200 with the mount and the CSS link.
# A thumbnail the catalog promises answers 200, light and dark. The catalog count is printed. Exit 1 if anything fails.
c=nomad_custom_bible_study
[ -n "$(docker ps -q -f name=^$c$)" ] || { echo "Bible Study is asleep: wake it, then run again"; exit 1; }
ip=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}} {{end}}' $c | cut -d' ' -f1)
get() { curl -s -m 15 -H "Host: $c" "http://$ip:80$1"; }
code() { curl -s -o /dev/null -w '%{http_code}' -m 15 -H "Host: $c" "http://$ip:80$1"; }
cat=$(get /data/biblepedia/diagrams/index.json)
bad=0
for id in "$@"; do
  body=$(get "/data/biblepedia/diagrams/$id.json")
  # title, the Biblepedia articles it opens on, and the Answers pages it opens on (d["answers"]), parsed as JSON
  info=$(printf '%s' "$body" | python3 -c 'import json,sys
try: d=json.load(sys.stdin)
except Exception: print("\t\t"); sys.exit()
print(d.get("title",""), " ".join(d.get("articles") or []), " ".join(d.get("answers") or []), sep="\t")')
  title=$(printf '%s' "$info" | cut -f1); arts=$(printf '%s' "$info" | cut -f2); ans=$(printf '%s' "$info" | cut -f3)
  incat=$(printf '%s' "$cat" | grep -c "\"id\": *\"$id\"")
  pages=""
  for a in $arts; do p=$(code "/biblepedia/$a/"); pages="$pages $a:$p"; [ "$p" = 200 ] || bad=1; done
  # an Answers page must answer 200, carry the mount (data-answer) and link biblepedia.css
  for a in $ans; do
    h=$(get "/answers/$a/"); p=$(code "/answers/$a/")
    m=$(printf '%s' "$h" | grep -c 'data-answer='); c=$(printf '%s' "$h" | grep -c 'biblepedia.css')
    pages="$pages answers/$a:$p"; [ "$p" = 200 ] && [ "$m" -ge 1 ] && [ "$c" -ge 1 ] || { pages="$pages(mount=$m,css=$c)"; bad=1; }
  done
  # a thumbnail the catalog promises (thumb: true) must answer 200, light and dark
  if printf '%s' "$cat" | python3 -c 'import json,sys; sys.exit(0 if any(c.get("id")==sys.argv[1] and c.get("thumb") for c in json.load(sys.stdin).get("catalog",[])) else 1)' "$id" 2>/dev/null; then
    for s in "" -dark; do p=$(code "/data/biblepedia/diagrams/thumbs/$id$s.webp"); pages="$pages thumb$s:$p"; [ "$p" = 200 ] || bad=1; done
  fi
  if [ -n "$title" ] && [ "$incat" -ge 1 ]; then echo "ok   $id  \"$title\"  pages:$pages"; else echo "BAD  $id  title=[$title] in catalog=$incat"; bad=1; fi
done
echo "catalog: $(printf '%s' "$cat" | grep -o '"section"' | wc -l) diagrams"
exit $bad

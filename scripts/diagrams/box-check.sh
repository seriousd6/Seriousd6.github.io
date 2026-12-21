#!/bin/bash
# Check diagrams on the NOMAD box's copy of the site, after B - Mgr reports a refresh.
# Runs inside the box. From the PC (Git Bash), pipe it in so no path has to cross into WSL:
#   tr -d '\r' < scripts/diagrams/box-check.sh | MSYS_NO_PATHCONV=1 wsl -d nomad -u root --exec bash -s -- house-of-saul five-offerings
# Each id: the data file answers 200 with its title, and the diagram is in the browse catalog. Then the article pages
# the diagrams open on answer 200, and the catalog count is printed. Exit 1 if anything fails.
c=nomad_custom_bible_study
[ -n "$(docker ps -q -f name=^$c$)" ] || { echo "Bible Study is asleep: wake it, then run again"; exit 1; }
ip=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}} {{end}}' $c | cut -d' ' -f1)
get() { curl -s -m 15 -H "Host: $c" "http://$ip:80$1"; }
code() { curl -s -o /dev/null -w '%{http_code}' -m 15 -H "Host: $c" "http://$ip:80$1"; }
cat=$(get /data/biblepedia/diagrams/index.json)
bad=0
for id in "$@"; do
  body=$(get "/data/biblepedia/diagrams/$id.json")
  title=$(printf '%s' "$body" | grep -o '"title": *"[^"]*"' | head -1 | sed 's/"title": *//')
  incat=$(printf '%s' "$cat" | grep -c "\"id\": *\"$id\"")
  arts=$(printf '%s' "$body" | tr -d '\n' | grep -o '"articles": *\[[^]]*\]' | head -1 | grep -o '"[a-z0-9;-]*"' | tr -d '"' | grep -v '^articles$')
  pages=""
  for a in $arts; do p=$(code "/biblepedia/$a/"); pages="$pages $a:$p"; [ "$p" = 200 ] || bad=1; done
  if [ -n "$title" ] && [ "$incat" -ge 1 ]; then echo "ok   $id  $title  pages:$pages"; else echo "BAD  $id  title=[$title] in catalog=$incat"; bad=1; fi
done
echo "catalog: $(printf '%s' "$cat" | grep -o '"section"' | wc -l) diagrams"
exit $bad

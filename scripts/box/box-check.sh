docker ps --format '{{.Names}} {{.Status}} {{.Ports}}' | grep -i -E 'bible|study'
for c in $(docker ps --format '{{.Names}}' | grep -i -E 'bible|study'); do
  ip=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}} {{end}}' $c | cut -d' ' -f1)
  for p in / /biblepedia/ /answers/; do
    echo "$c $p $(curl -s -o /dev/null -w '%{http_code}' -m 15 -H "Host: nomad_custom_$c" http://$ip:80$p) $(curl -s -o /dev/null -w '%{http_code}' -m 15 http://$ip:80$p)"
  done
done
ss -ltnp | grep -E ':8550' || true
docker inspect -f "{{.RestartCount}} {{.State.StartedAt}}" nomad_custom_bible_study

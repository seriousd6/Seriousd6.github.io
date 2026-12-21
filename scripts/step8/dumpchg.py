"""Dump changed synthesis entries (vs HEAD) as plain text for review.
usage: python -X utf8 scripts/step8/dumpchg.py REPO OUT book:ch [book:ch ...]"""
import json, re, subprocess, sys, html
repo, out = sys.argv[1], sys.argv[2]
lines = []
for spec in sys.argv[3:]:
    b, c = spec.split(':')
    p = f'data/commentary/cow-synthesis/{b}/{c}.json'
    new = json.load(open(f'{repo}/{p}', encoding='utf-8'))
    try:
        old = json.loads(subprocess.run(['git', '-C', repo, 'show', f'HEAD:{p}'], capture_output=True, text=True, encoding='utf-8').stdout)
    except Exception:
        old = {}
    try:
        st = json.load(open(f'{repo}/data/commentary/cow-start/{b}/{c}.json', encoding='utf-8'))
    except FileNotFoundError:
        st = {}
    for k, v in new.items():
        if old.get(k) == v:
            continue
        t = html.unescape(re.sub(r'<[^>]+>', '', v))
        s = st.get(k, {})
        lines.append(f'=== {b} {c}:{k} ({len(t.split())}w) START {s.get("voice")}: {s.get("text")}\n{t}\n')
open(out, 'w', encoding='utf-8').write('\n'.join(lines))
print(len(lines), 'entries')

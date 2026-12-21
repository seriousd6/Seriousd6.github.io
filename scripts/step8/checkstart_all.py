"""Check "Start with this" lines for one book.

usage: python -X utf8 scripts/step8/checkstart_all.py REPO BOOK [CH ...]
For every synthesis key in each chapter, reports MISSING (no start line), BADVOICE / NOTFOUND
(quote not word for word in that voice's comment on the passage's verses), HTML ("<" in text), LONG (> 60 words).
Prints a summary line: checked N, ok N, problems N.
"""
import html, json, os, re, sys

repo, book, *chs = sys.argv[1:]
base = os.path.join(repo, 'data', 'commentary')
if not chs:
    chs = sorted((f[:-5] for f in os.listdir(os.path.join(base, 'cow-synthesis', book))), key=int)


def norm(s):
    s = html.unescape(re.sub(r'<[^>]+>', '', s))
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', s).strip()


checked = ok = bad = 0
for ch in chs:
    syn = json.load(open(os.path.join(base, 'cow-synthesis', book, f'{ch}.json'), encoding='utf8'))
    cow = json.load(open(os.path.join(base, 'cow', book, f'{ch}.json'), encoding='utf8'))
    sp = os.path.join(base, 'cow-start', book, f'{ch}.json')
    st = json.load(open(sp, encoding='utf8')) if os.path.exists(sp) else {}
    keys = sorted(syn, key=int)
    maxv = max([int(k) for k in cow] + [int(k) for k in keys])
    for i, k in enumerate(keys):
        a = int(k)
        b = int(keys[i + 1]) - 1 if i + 1 < len(keys) else maxv
        checked += 1
        e = st.get(k)
        if not e:
            print(f'{book} {ch}:{k} MISSING'); bad += 1; continue
        probs = []
        if '<' in e.get('text', ''):
            probs.append('HTML')
        if len(e.get('text', '').split()) > 60:
            probs.append('LONG')
        voices, found = set(), False
        t = norm(e.get('text', ''))
        for v in range(a, b + 1):
            for p in re.findall(r'<p>(.*?)</p>', cow.get(str(v), ''), re.S):
                m = re.match(r'\s*<strong>([^<]+?):</strong>', p)
                if not m:
                    continue
                voices.add(m.group(1))
                if m.group(1) == e.get('voice') and t and t in norm(p):
                    found = True
        if e.get('voice') not in voices:
            probs.append('BADVOICE')
        elif not found:
            probs.append('NOTFOUND')
        if probs:
            print(f'{book} {ch}:{k} {" ".join(probs)} ({e.get("voice")})'); bad += 1
        else:
            ok += 1
    extra = set(st) - set(syn)
    for k in sorted(extra, key=int):
        print(f'{book} {ch}:{k} EXTRA key not in synthesis'); bad += 1
print(f'checked {checked}, ok {ok}, problems {bad}')

"""Check "Start with this" lines for one book.

usage: python -X utf8 scripts/step8/checkstart_all.py REPO BOOK [CH ...]
For every synthesis key in each chapter, reports MISSING (no start line), BADVOICE / NOTFOUND
(quote not word for word in that voice's comment on the passage's verses), HTML ("<" in text), LONG (> 60 words),
STUBTEXT (the line prints a cross-reference stub such as "[See comments on Jos 15:48]").
A key whose verses hold only stubs (once the stubs and the verse's own KJV words are taken out, no voice says
anything) has no start line: its entry is {"none": "stub-only"}, the reader shows nothing, and it is listed as
STUB-ONLY and counted ok. Such an entry where a voice does say something is reported as NOTSTUB.
(N - theology, 2026-12-24.) Prints a summary line: checked N, ok N, problems N.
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


STUB = re.compile(r'(?:\bVer\.\s*\d+(?:\s*[-\u2013]\s*\d+)?\.?\s*)?(?:\[\s*See (?:comments|notes?) on [^\]]*\]|See Gill "[^"]*")', re.I)

# Keys whose only voice words were cut for a named editorial reason (N - theology's review), so the reader
# shows no start line though the voices are not pure stubs. Keep the reason; the cut is recorded in the batch.
CUT_ONLY = {
    '1chronicles 25:17': 'CONJECTURE AGAINST THE RECEIVED TEXT: Ellicott, "omitted by accident from 25:3"',
}


def own_words(p, verse_words):
    """Words a voice adds beyond stubs and the verse's own KJV words."""
    t = norm(re.sub(r'^\s*<strong>[^<]+?:</strong>', '', p))
    t = STUB.sub(' ', t)
    return [w for w in re.findall(r"[a-z]+", t.lower()) if w not in verse_words]


checked = ok = bad = 0
for ch in chs:
    syn = json.load(open(os.path.join(base, 'cow-synthesis', book, f'{ch}.json'), encoding='utf8'))
    cow = json.load(open(os.path.join(base, 'cow', book, f'{ch}.json'), encoding='utf8'))
    sp = os.path.join(base, 'cow-start', book, f'{ch}.json')
    st = json.load(open(sp, encoding='utf8')) if os.path.exists(sp) else {}
    kjv_path = os.path.join(repo, 'data', 'bible', 'KJV', f'{book}.json')
    kjv = json.load(open(kjv_path, encoding='utf8')).get('chapters', {}).get(str(ch), {}) if os.path.exists(kjv_path) else {}
    keys = sorted(syn, key=int)
    maxv = max([int(k) for k in cow] + [int(k) for k in keys])
    for i, k in enumerate(keys):
        a = int(k)
        b = int(keys[i + 1]) - 1 if i + 1 < len(keys) else maxv
        checked += 1
        e = st.get(k)
        if not e:
            print(f'{book} {ch}:{k} MISSING'); bad += 1; continue
        if e.get('none') == 'stub-only':
            vw = set(re.findall(r"[a-z]+", ' '.join(kjv.get(str(v), '') for v in range(a, b + 1)).lower()))
            said = [w for v in range(a, b + 1)
                    for p in re.findall(r'<p>(.*?)</p>', cow.get(str(v), ''), re.S) for w in own_words(p, vw)]
            if said and f'{book} {ch}:{k}' in CUT_ONLY:
                print(f'{book} {ch}:{k} STUB-ONLY (cut: {CUT_ONLY[f"{book} {ch}:{k}"]})'); ok += 1
            elif said:
                print(f'{book} {ch}:{k} NOTSTUB (voices say: {" ".join(said[:8])})'); bad += 1
            else:
                print(f'{book} {ch}:{k} STUB-ONLY'); ok += 1
            continue
        probs = []
        if STUB.search(e.get('text', '')):
            probs.append('STUBTEXT')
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

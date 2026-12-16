#!/usr/bin/env python3
"""Import the real Thayer (1889) and Brown-Driver-Briggs (1906) lexicons, keyed by Strong's number.

  python -I -X utf8 scripts/import-lexicons.py bdb    ENTRIES_DIR VerseMap.xml
  python -I -X utf8 scripts/import-lexicons.py thayer thayer_lexicon.jsonl greekenglishlexi00grimuoft_djvu.txt
  python -I -X utf8 scripts/import-lexicons.py check

Writes data/lexicons/{bdb,thayer}/N.json (N = Strong's number // 100): {"H2617": [{"l": lang, "h": html}, ...]}.
Short markup, expanded by assets/js/lexicon.js: <a r="BOOK.CH:V"> Scripture link (BOOK = 1-39), <bdi> Hebrew,
<u> verb stem, <s></s> a word in a script the text does not give.

Sources
  BDB     github.com/unfoldingWord/Brown-Driver-Briggs-Enhanced (Entries/), CC BY; link back required.
          Arabic, Syriac, Ethiopic and similar words were never typed there: shown as […].
          BDB cites Hebrew verse numbers; links use openscriptures/morphhb wlc/VerseMap.xml to open the English verse.
  Thayer  github.com/nigelmsipa/thayers-greek-lexicon-dataset, CC0: an unproofread machine reading of the pages.
          Its Strong's numbers are wrong (whole pages share one), so entries are matched by headword here.
          Every entry is lined up with archive.org's separate OCR of the same printing; an entry that is empty,
          or has lost English words the OCR has, is left out, and the page then shows Strong's alone.
Both inputs are untrusted: every tag is rebuilt from a fixed list and all text is escaped.
"""
import bisect, collections, html, json, os, re, sys, unicodedata
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'data' / 'lexicons'
OSIS = ('Gen Exod Lev Num Deut Josh Judg Ruth 1Sam 2Sam 1Kgs 2Kgs 1Chr 2Chr Ezra Neh Esth Job Ps Prov Eccl Song '
        'Isa Jer Lam Ezek Dan Hos Joel Amos Obad Jonah Mic Nah Hab Zeph Hag Zech Mal').split()


def write(name, entries):
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob('*.json'):
        f.unlink()
    shards = collections.defaultdict(dict)
    for k in sorted(entries, key=lambda k: int(k[1:])):
        shards[int(k[1:]) // 100][k] = entries[k]
    for n, v in shards.items():
        (d / f'{n}.json').write_text(json.dumps(v, ensure_ascii=False, separators=(',', ':')), encoding='utf-8', newline='\n')
    print(name, len(entries), 'words in', len(shards), 'files,', sum(f.stat().st_size for f in d.glob('*.json')) // 1024, 'KB')


# ── BDB ──────────────────────────────────────────────────────────────────────
WRAP = {'bdbheb': ('<bdi>', '</bdi>'),
        'bdbarc': ('<bdi>', '</bdi>'),
        'primary': ('<b>', '</b>'), 'gloss': ('<b>', '</b>'),
        'highlight': ('<i>', '</i>'), 'transliteration': ('<i>', '</i>'), 'stem': ('<u>', '</u>'),
        'sense': ('<b>', '</b>'), 'subsense': ('<b>', '</b>'),
        'pos': ('<i>', '</i>'), 'sup': ('<sup>', '</sup>'), 'sub': ('<sub>', '</sub>'), 'b': ('<b>', '</b>'),
        'div': ('<div>', '</div>'), 'section': ('<div>', '</div>'), 'p': ('<div>', '</div>')}


class Bdb(HTMLParser):
    def __init__(self, vmap):
        super().__init__(convert_charrefs=True)
        self.vmap, self.out, self.stack, self.lang = vmap, [], [], False

    def handle_starttag(self, tag, attrs):
        if tag == 'language':
            self.lang = True
        elif tag.startswith('placeholder'):
            self.out.append('<s></s>')
        elif tag == 'ref':
            a = dict(attrs)
            try:
                b, c, v, c2, v2 = (int(a[k]) for k in ('b', 'cbegin', 'vbegin', 'cend', 'vend'))
            except (KeyError, ValueError, TypeError):
                b = 0
            if 1 <= b <= 39 and c and v:
                c, v = self.vmap.get((b, c, v), (c, v))
                c2, v2 = self.vmap.get((b, c2, v2), (c2, v2))
                r = f'{b}.{c}:{v}'
                if (c2, v2) > (c, v):
                    r += f'-{v2}' if c2 == c else f'-{c2}:{v2}'
                self.out.append(f'<a r="{r}">')
                self.stack.append((tag, '</a>'))
            else:
                self.stack.append((tag, ''))
        elif tag in WRAP:
            self.out.append(WRAP[tag][0])
            self.stack.append((tag, WRAP[tag][1]))

    def handle_startendtag(self, tag, attrs):
        if tag.startswith('placeholder'):
            self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag == 'language':
            self.lang = False
        elif any(t == tag for t, _ in self.stack):
            while True:
                t, close = self.stack.pop()
                self.out.append(close)
                if t == tag:
                    break

    def handle_data(self, d):
        if not self.lang:
            self.out.append(html.escape(re.sub(r'«[^»]*»', '', d), quote=False))

    def result(self):
        while self.stack:
            self.out.append(self.stack.pop()[1])
        s = re.sub(r'\s+', ' ', ''.join(self.out))
        s = re.sub(r'<(b|i|u|bdi|sup|sub)>\s*</\1>', ' ', s)
        for _ in range(3):
            s = re.sub(r'<div>\s*</div>', '', s)
        return re.sub(r'\s+([,;.)])', r'\1', re.sub(r'\s+', ' ', s)).strip()


def bdb(entries_dir, verse_map):
    vmap = {}
    for w, k in re.findall(r'wlc="([^"]+)" kjv="([^"]+)"', Path(verse_map).read_text(encoding='utf-8')):
        (wb, wc, wv), (kb, kc, kv) = (x.split('!')[0].split('.')[:3] for x in (w, k))
        if wb == kb and wb in OSIS:
            vmap.setdefault((OSIS.index(wb) + 1, int(wc), int(wv)), (int(kc), int(kv)))
    print('verse map', len(vmap))
    strongs = json.loads((ROOT / 'data/strongs/hebrew.json').read_text(encoding='utf-8'))
    out, unlinked = collections.defaultdict(list), 0
    for f in sorted(Path(entries_dir).glob('BDB*.html'), key=lambda p: int(p.stem[3:])):
        head, _, body = f.read_text(encoding='utf-8').partition('</h1>')
        codes = [c for c in dict.fromkeys(re.findall(r"sn\('(H\d+)'\)", head)) if c in strongs]
        if not codes:
            unlinked += 1
            continue
        p = Bdb(vmap)
        p.feed(body)
        p.close()
        e = {'l': 'Aramaic' if 'Biblical Aramaic' in body else 'Hebrew', 'h': p.result()}
        for c in codes:
            out[c].append(e)
    print('entries without a Strong\'s number', unlinked, '| Strong\'s numbers without an entry', len(strongs) - len(out))
    write('bdb', out)


# ── Thayer ───────────────────────────────────────────────────────────────────
EMPTY = '(headword identified; body empty in source JSON)'
# Loose headword matches that are the wrong word.
WRONG = {'G3440', 'G1499', 'G3987', 'G5026'}


def bare(s):
    return ''.join(c for c in unicodedata.normalize('NFD', (s or '').lower()) if unicodedata.category(c) == 'Ll').replace('ς', 'σ')


def accented(s):
    s = re.split(r'[, (]', s or '')[0]
    return unicodedata.normalize('NFC', re.sub(r'[^\w\u0300-\u036f]', '', unicodedata.normalize('NFD', s))).lower()


def words(t):
    return re.findall(r'[a-z]{3,}', re.sub(r'(\w)-\s+(\w)', r'\1\2', t).lower())


def rare(a):
    c = collections.defaultdict(list)
    for i in range(len(a) - 3):
        c[tuple(a[i:i + 4])].append(i)
    return {k: v[0] for k, v in c.items() if len(v) == 1}


def thayer(jsonl, ocr):
    rows = [json.loads(l) for l in open(jsonl, encoding='utf-8')]
    rows.sort(key=lambda r: (r['source']['pdf_pages'][0], r['thayer_order']))
    R = []
    for r in rows:  # join an entry split by a page turn
        e = {'l': r['lemma'] or '', 't': ((r['grammar'] or '') + ' ' + (r['text'] or '')).strip(), 'pp': list(r['source']['pdf_pages'])}
        j = next((q for q in R[-4:] if bare(q['l']) and bare(q['l']) == bare(e['l'])), None)
        if j and e['pp'][0] - j['pp'][-1] in (0, 1):
            j['t'] += '\n' + e['t']
            j['pp'] += e['pp']
        else:
            R.append(e)
    scan = words(re.sub(r'-\s*\n\s*', '', open(ocr, encoding='utf-8', errors='replace').read()))
    X, E = [], []
    for i, r in enumerate(R):
        w = words(r['t'])
        X += w
        E += [i] * len(w)
    a, b = rare(X), rare(scan)
    P = sorted((a[k], b[k]) for k in a if k in b)
    tails, idx, prev = [], [], [-1] * len(P)
    for i, (_, o) in enumerate(P):  # longest run of matches that is in order in both
        j = bisect.bisect_left(tails, o)
        if j == len(tails):
            tails.append(o)
            idx.append(i)
        else:
            tails[j], idx[j] = o, i
        prev[i] = idx[j - 1] if j else -1
    L, i = [], idx[-1]
    while i >= 0:
        L.append(P[i])
        i = prev[i]
    L.reverse()
    known = {q for q, c in collections.Counter(X).items() if c >= 3}
    short = set()
    for (x, o), (x2, o2) in zip(L, L[1:]):
        lost = sum(q in known for q in scan[o:o2]) - sum(q in known for q in X[x:x2])
        if lost > 12 and lost > .2 * (x2 - x):
            short.update(range(E[x], E[x2] + 1))
    seen, inscan = collections.Counter(E[x] for x, _ in L), set(scan)
    good = set()
    for i, r in enumerate(R):
        w = words(r['t'])
        if EMPTY in r['t'] or i in short or not w:
            continue
        if sum(q in inscan for q in w) / len(w) >= .9 and (len(w) < 12 or seen[i]):
            good.add(i)
    G = json.loads((ROOT / 'data/strongs/greek.json').read_text(encoding='utf-8'))
    def stem(q):
        return re.sub(r'(ομαι|αμαι|εμαι|υμι|ημι|ωμι|αω|εω|οω|ω|οσ|ον|η|α|ησ|ασ|ισ|υσ|εσ|οι|αι)$', '', q)
    ba, bh, bs = (collections.defaultdict(list) for _ in range(3))
    for i, r in enumerate(R):
        h = bare(re.split(r'[, (]', r['l'])[0])
        ba[accented(r['l'])].append(i)
        bh[h].append(i)
        bs[stem(h)].append(i)
    same = collections.Counter(bare(v['lemma']) for v in G.values())
    M = {}
    for k, v in G.items():
        c = ba.get(accented(v['lemma']), [])
        if len(c) == 1:
            M[k] = c[0]
        elif len(bh.get(bare(v['lemma']), [])) == 1 and same[bare(v['lemma'])] == 1:
            M[k] = bh[bare(v['lemma'])][0]
    used = set(M.values())
    for k, v in G.items():
        s = stem(bare(v['lemma']))
        c = [i for i in bs.get(s, []) if i not in used]
        if k not in M and k not in WRONG and ' ' not in v['lemma'] and len(s) >= 3 and len(c) == 1:
            M[k] = c[0]
    out, held = {}, []
    for k, i in M.items():
        if i not in good:
            held.append(k)
            continue
        t = re.sub(r'(?<![^\s(\[])\*([^\W\d_][^*\n]*?[^\s*])\*(?!\w)', r'\1', R[i]['t'])
        h = ''.join('<div>' + html.escape(x.strip(), quote=False) + '</div>' for x in t.split('\n') if x.strip())
        out[k] = [{'l': R[i]['l'].replace('-', '') if re.fullmatch(r'[^\W\d_]+(-[^\W\d_]+)+', R[i]['l']) else R[i]['l'], 'h': h}]
    print('entries', len(R), 'complete', len(good), '| matched', len(M), 'held as incomplete', len(held),
          'no headword match', len(G) - len(M))
    print('unmatched:', ' '.join(f"{k}:{v['lemma']}" for k, v in G.items() if k not in M))
    print('held:', ' '.join(f"{k}:{G[k]['lemma']}" for k in held[:400]))
    write('thayer', out)


def check():
    bad = 0
    ok = re.compile(r'</?(?:b|i|u|s|bdi|sup|sub|div|a)>|<a r="\d{1,2}\.\d+:\d+(?:-\d+(?::\d+)?)?">')
    for name, least in (('bdb', 8500), ('thayer', 4800)):
        n = 0
        for f in (OUT / name).glob('*.json'):
            for k, v in json.loads(f.read_text(encoding='utf-8')).items():
                n += 1
                for e in v:
                    if '<' in ok.sub('', e['h']) or not re.sub('<[^>]+>', '', e['h']).strip() or int(k[1:]) // 100 != int(f.stem):
                        bad += 1
                        print('bad entry', name, k, ok.sub('', e['h'])[:80])
        print(name, n, 'words')
        bad += n < least
    sys.exit(bool(bad))


if __name__ == '__main__':
    {'bdb': bdb, 'thayer': thayer, 'check': check}[sys.argv[1]](*sys.argv[2:])

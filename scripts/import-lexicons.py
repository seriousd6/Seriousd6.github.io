#!/usr/bin/env python3
"""Import the real Thayer (1889) and Brown-Driver-Briggs (1906) lexicons, keyed by Strong's number.

  python -I -X utf8 scripts/import-lexicons.py bdb    ENTRIES_DIR VerseMap.xml
  python -I -X utf8 scripts/import-lexicons.py thayer thayer_lexicon.jsonl greekenglishlexi00grimuoft_djvu.txt VerseMap.xml
  python -I -X utf8 scripts/import-lexicons.py check

Writes data/lexicons/{bdb,thayer}/N.json (N = Strong's number // 100): {"H2617": [{"l": lang, "h": html}, ...]}.
Short markup, expanded by assets/js/lexicon.js: <a r="BOOK.CH:V"> Scripture link (BOOK = 1-66), <bdi> Hebrew,
<u> verb stem, <s></s> a word in a script the text does not give.

Sources
  BDB     github.com/unfoldingWord/Brown-Driver-Briggs-Enhanced (Entries/), CC BY; link back required.
          Arabic, Syriac, Ethiopic and similar words were never typed there: shown as […].
          BDB cites Hebrew verse numbers; links use openscriptures/morphhb wlc/VerseMap.xml to open the English verse.
  Thayer  github.com/nigelmsipa/thayers-greek-lexicon-dataset, CC0: an unproofread machine reading of the pages.
          Its Strong's numbers are wrong (whole pages share one), so entries are matched by headword here.
          Every entry is lined up with archive.org's separate OCR of the same printing; an entry that is empty,
          or has lost English words the OCR has, is left out, and the page then shows Strong's alone.
          Those gaps were then read afresh from the page images (Claude Sonnet, 2026-12-15) into
          scripts/thayer-readings.json: {"G2222": {"l": headword, "p": [first, last scan page], "t": text}}.
          Each reading must pass the same comparison with the OCR, or be marked "seen": 1 after a second look
          at the page image.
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


def verse_map_of(verse_map):
    vmap = {}
    for w, k in re.findall(r'wlc="([^"]+)" kjv="([^"]+)"', Path(verse_map).read_text(encoding='utf-8')):
        (wb, wc, wv), (kb, kc, kv) = (x.split('!')[0].split('.')[:3] for x in (w, k))
        if wb == kb and wb in OSIS:
            vmap.setdefault((OSIS.index(wb) + 1, int(wc), int(wv)), (int(kc), int(kv)))
    return vmap


def bdb(entries_dir, verse_map):
    vmap = verse_map_of(verse_map)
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


# ── Scripture links in Thayer ("Jn. iv. 14; xx. 28, 31 sq.") ────────────────
ABBR = {}
for i, names in enumerate('''Gen Gen. Exod|Ex. Exod.|Lev.|Num. Numb.|Deut.|Josh.|Judg. Judges|Ruth|1_S. 1_Sam.|2_S. 2_Sam.|1_K.
1_Kings|2_K. 2_Kings|1_Chr. 1_Ch.|2_Chr. 2_Ch.|Ezra|Neh.|Esth.|Job|Ps. Pss.|Prov.|Eccl. Eccles.|Cant.|Is. Isa.|Jer.|Lam.|Ezek.|Dan.|
Hos.|Joel|Am. Amos|Obad.|Jon. Jonah|Mic.|Nah.|Hab.|Zeph.|Hag. Hagg.|Zech.|Mal.|Mt. Matt.|Mk. Mark|Lk. Luke|Jn. John|Acts|Ro. Rom.|
1_Co. 1_Cor.|2_Co. 2_Cor.|Gal.|Eph.|Phil.|Col.|1_Th. 1_Thess.|2_Th. 2_Thess.|1_Tim.|2_Tim.|Tit.|Philem.|Heb.|Jas.|1_Pet.|2_Pet.|
1_Jn. 1_John|2_Jn. 2_John|3_Jn. 3_John|Jude|Rev.'''.replace('\n', ' ').split('|'), 1):
    for a in names.split():
        ABBR[a.replace('_', ' ')] = i
assert len(set(ABBR.values())) == 66
ONE = {31, 57, 63, 64, 65}  # books of one chapter, cited by verse alone
BIBLE = ('genesis exodus leviticus numbers deuteronomy joshua judges ruth 1samuel 2samuel 1kings 2kings 1chronicles '
         '2chronicles ezra nehemiah esther job psalms proverbs ecclesiastes songofsolomon isaiah jeremiah lamentations '
         'ezekiel daniel hosea joel amos obadiah jonah micah nahum habakkuk zephaniah haggai zechariah malachi matthew '
         'mark luke john acts romans 1corinthians 2corinthians galatians ephesians philippians colossians '
         '1thessalonians 2thessalonians 1timothy 2timothy titus philemon hebrews james 1peter 2peter 1john 2john '
         '3john jude revelation').split()
TOKEN = re.compile(
    r'(?P<book>(?<![\w.])(?:' + '|'.join(re.escape(a) for a in sorted(ABBR, key=len, reverse=True)) + r')(?![\w]))'
    r'|(?P<chap>(?<![\w.§])(?P<r1>[ivxlc]+)\.(?:\s*\((?P<r2>[ivxlc]+)\.\))?\s+(?P<v1>\d{1,3})(?:\s?[–-]\s?(?P<e1>\d{1,3}))?(?![\d.:]*\d))'
    r'|(?P<verse>(?<![\w.§(])(?P<v2>\d{1,3})(?:\s?[–-]\s?(?P<e2>\d{1,3}))?(?![\w]|[.:]\d))'
    r'|(?P<word>[A-Za-zÀ-ÿ]+\.?|§|\d+)')
# Words that may stand between two references to the same book without ending it.
PLAIN = set('''sq. sq sqq. sqq etc. etc and or Rec. Rec L T Tr WH R G Lchm. Tdf. Treg. Grsb. txt. txt mrg. mrg br. br om. om Compl.
Alex. Ald. cf. cf A. V. Sept. Hebr. so in with by also see here where but not yet foll. absol. of God Christ Jesus Holy Spirit Lord'''.split())
ENDS = set('p. pp. vol. ed. ch. lib. s. l. c. u. Ap. antt. b. j. N. Win. W. B. App. Proleg. Lex. Gram.'.split())


def roman(r):
    n = [dict(i=1, v=5, x=10, l=50, c=100)[c] for c in r]
    v = left = sum(-a if a < b else a for a, b in zip(n, n[1:] + [0]))
    good = ''
    for val, sym in ((100, 'c'), (90, 'xc'), (50, 'l'), (40, 'xl'), (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')):
        while left >= val:
            good, left = good + sym, left - val
    return v if good == r else 0


class Linker:
    def __init__(self, vmap):
        self.size = {}
        for b, name in enumerate(BIBLE, 1):
            ch = json.loads((ROOT / f'data/bible/KJV/{name}.json').read_text(encoding='utf-8'))['chapters']
            for c, vs in ch.items():
                self.size[b, int(c)] = max(int(v) for v in vs)
        self.vmap = vmap
        self.shifted = {(b, c) for b, c, _ in vmap} | {(b, c) for (b, _, _), (c, _) in vmap.items()}
        self.made = 0

    def target(self, b, c, v, e):
        if b == 19:  # Psalms: Thayer counts the title, as the Hebrew does
            (c, v), (c2, e) = self.vmap.get((b, c, v), (c, v)), self.vmap.get((b, c, e), (c, e)) if e else (c, None)
        elif (b, c) in self.shifted:
            return None  # Hebrew and English numbers differ here and Thayer may mean either
        if not 1 <= v <= self.size.get((b, c), 0):
            return None
        return f'{b}.{c}:{v}' + (f'-{e}' if e and v < e <= self.size[b, c] else '')

    def line(self, t):
        out, at, b, c, live, fresh = [], 0, 0, 0, False, False
        for m in TOKEN.finditer(t):
            if m.start() < at:
                continue
            link = None
            if m['book']:
                b, c, live, fresh = ABBR[m['book']], 1 if ABBR[m['book']] in ONE else 0, ABBR[m['book']] in ONE, True
                start, book_start = None, m.start()
                continue
            if m['chap']:
                before = t[max(0, m.start() - 4):m.start()]
                n = roman(m['r2'] or m['r1'])
                if b and n and b not in ONE and not re.search(r'(?<![A-Za-z])s\. $', before):
                    link = self.target(b, n, int(m['v1']), int(m['e1'] or 0))
                    c, live = n, bool(link) or (b, n) in self.size
                else:
                    live = False
            elif m['verse']:
                # a bare number is a verse only straight after another verse of the same chapter (or a one-chapter book)
                nxt = t[m.end():m.end() + 12]
                if b and c and live and not re.match(r'\s(?:[A-Z][a-z]*\.?|[ivxlc]+\.)\s', nxt + ' ') \
                        and re.fullmatch(r'[\s,;]*(?:(?:sqq?\.|and|etc\.)[\s,;]*)*', t[last:m.start()] if not fresh else ''):
                    link = self.target(b, c, int(m['v2']), int(m['e2'] or 0))
                live = bool(link)
            else:
                w = m['word']
                if w in ENDS or (w[0].isupper() and w not in PLAIN):
                    b, live = 0, False
                elif w not in PLAIN:
                    live = False
                fresh = False
                continue
            s0 = book_start if fresh and re.fullmatch(r'\s*', t[book_start + len(TOKEN.match(t, book_start)[0]):m.start()]) else m.start()
            fresh, last = False, m.end()
            if link:
                out.append(html.escape(t[at:s0], quote=False) + f'<a r="{link}">' + html.escape(t[s0:m.end()], quote=False) + '</a>')
                at = m.end()
                self.made += 1
        return ''.join(out) + html.escape(t[at:], quote=False)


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


def in_order(P):
    """The longest run of (here, there) matches that is in order in both texts."""
    tails, idx, prev = [], [], [-1] * len(P)
    for i, (_, o) in enumerate(P):
        j = bisect.bisect_left(tails, o)
        if j == len(tails):
            tails.append(o)
            idx.append(i)
        else:
            tails[j], idx[j] = o, i
        prev[i] = idx[j - 1] if j else -1
    L, i = [], idx[-1] if idx else -1
    while i >= 0:
        L.append(P[i])
        i = prev[i]
    return L[::-1]


def thayer(jsonl, ocr, verse_map):
    link = Linker(verse_map_of(verse_map))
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
    L = in_order(P)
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
        h = ''.join('<div>' + link.line(x.strip()) + '</div>' for x in t.split('\n') if x.strip())
        out[k] = [{'l': R[i]['l'].replace('-', '') if re.fullmatch(r'[^\W\d_]+(-[^\W\d_]+)+', R[i]['l']) else R[i]['l'], 'h': h}]
    failed = readings(scan, known, out, link)
    held = [k for k in held if k not in out]
    print('readings refused:', '; '.join(f"{k}:{G[k]['lemma']} ({why})" for k, why in failed.items()))
    print('entries', len(R), 'complete', len(good), '| matched', len(M), 'held as incomplete', len(held),
          'no entry', len([k for k in G if k not in M and k not in out]))
    print('unmatched:', ' '.join(f"{k}:{v['lemma']}" for k, v in G.items() if k not in M and k not in out))
    print('held:', ' '.join(f"{k}:{G[k]['lemma']}" for k in held[:400]))
    print('Scripture links', link.made)
    write('thayer', out)


def readings(scan, known, out, link):
    """Add entries read from the page images, each tested against the OCR of the same page."""
    f = ROOT / 'scripts' / 'thayer-readings.json'
    if not f.exists():
        return {}
    at = collections.defaultdict(list)
    for i in range(len(scan) - 2):
        at[tuple(scan[i:i + 3])].append(i)
    failed, n = {}, 0
    for k, e in json.loads(f.read_text(encoding='utf-8')).items():
        w = words(e['t'])
        if len(w) >= 8 and not e.get('seen'):
            hits = [(i, p) for i in range(len(w) - 2) for p in at.get(tuple(w[i:i + 3]), []) if len(at[tuple(w[i:i + 3])]) < 4]
            # the place in the scan where most runs of three words agree
            near = collections.Counter((p - i) // 60 for i, p in hits)
            best = max(near, key=lambda b: near[b] + near[b + 1], default=None)
            if best is None:
                failed[k] = 'not found in scan'
                continue
            mid = best * 60 + 60
            reach = 150 + len(w)
            win = scan[max(0, mid - 150):mid + len(w) + reach]
            share = sum(q in set(win) for q in w) / len(w)
            if share < (.9 if len(w) >= 20 else .75):
                failed[k] = f'{share:.0%} of {len(w)} words'
                continue
            run = in_order(sorted(((i, p) for i, p in hits if mid - 150 <= p <= mid + len(w) + reach), key=lambda x: (x[0], -x[1])))
            lost, gone = 0, []
            for (i, p), (i2, p2) in zip(run, run[1:]):
                d = sum(q in known for q in scan[p:p2]) - (i2 - i)
                if i2 > i and d > lost:
                    lost, gone = d, [q for q in scan[p:p2] if q in known and q not in w[i:i2 + 3]]
            if lost > 12:
                failed[k] = f'{lost} words missing: ' + ' '.join(gone[:30])
                continue
        h = ''.join('<div>' + link.line(x.strip()) + '</div>' for x in e['t'].split('\n') if x.strip())
        out[k] = [{'l': e['l'].strip('[ ').replace('-', ''), 'h': h}]
        n += 1
    print('readings added', n)
    return failed


def check():
    bad = 0
    ok = re.compile(r'</?(?:b|i|u|s|bdi|sup|sub|div|a)>|<a r="\d{1,2}\.\d+:\d+(?:-\d+(?::\d+)?)?">')
    for name, least in (('bdb', 8500), ('thayer', 5400)):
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

"""
fathers_direct.py: commentaries of the Fathers read straight from a complete text, each comment placed on the
verse it explains. Used by import-fathers.py (verse comments) and import-fathers-library.py (the library pages).

EXTRA_DIR holds:
  gregory/Book01.html .. Book35.html   Morals on the Book of Job (Library of Fathers, 1844-50), lectionarycentral.com
  bede/*.htm                           Explanation of the Apocalypse (tr. E. Marshall, 1878), ecatholic2000.com
  origen-ezekiel/h01.txt .. h14.txt    Homilies on Ezekiel (tr. M. Hooker, 2014), the .doc files on roger-pearse.com
                                       through `antiword -w 0 -m UTF-8.txt`; free for non-commercial use
  eusebius-luke.docx                   Fragments on Luke (tr. A. Poulos, 2017; public domain), roger-pearse.com
"""
import glob, html, json, os, re, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/') + '/'
STOP = set('the and that for his with not him they shall hath thou who are unto thy thee from have was were which this but all'.split())
ROMAN = {'i': 1, 'v': 5, 'x': 10, 'l': 50}


def roman(r):
    r = r.lower(); n = 0
    for a, b in zip(r, r[1:] + ' '): n += -ROMAN[a] if ROMAN.get(b, 0) > ROMAN[a] else ROMAN[a]
    return n


def words(t): return {w for w in re.findall('[a-z]{3,}', t.lower()) if w not in STOP}


def paras(path):
    b = open(path, 'rb').read()
    try: s = b.decode('utf8')
    except UnicodeDecodeError: s = b.decode('cp1252', 'replace')
    s = re.sub(r'(?is)<(script|style|head)\b.*?</\1>|<!--.*?-->', '', s)
    out = []
    for p in re.split(r'(?i)</?(?:p|div|br|h\d|tr|td|table|blockquote|li|hr)\b[^>]*>', s):
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', p))).strip()
        if t: out.append(t)
    return out


def kjv(book):
    d = json.load(open(ROOT + f'data/bible/KJV/{book}.json', encoding='utf8')); d = d.get('chapters', d)
    def text(x):
        if isinstance(x, str): return x
        if isinstance(x, dict): return x.get('text') or text(x.get('words', []))
        return ' '.join(text(y) for y in x)
    return {(int(c), int(v)): text(t) for c, vs in d.items() if str(c).isdigit()
            for v, t in (vs.items() if isinstance(vs, dict) else enumerate(vs, 1))}


def gregory_books(extra):
    """{book number: paragraphs}, page furniture removed."""
    out = {}
    for n in range(1, 36):
        P = paras(f'{extra}/gregory/Book{n:02d}.html')
        i = max(k for k, p in enumerate(P[:20]) if re.match(r'BOOK [IVXL]+\.?$', p)) + 1
        if re.match(r'BOOK [IVXL]+\.?$|CONCLUSION|THE END', P[-1]): P = P[:-1]
        out[n] = P[i:]
    return out


MARK = re.compile(r'^(?:\d+\. )?(?:\[\w+\] ?)?(?:C(?:hap)?\. ?([ivxl]+)\.? ?)?Ver\. ?(\d+)((?:(?:,| and|-|–) ?\d+)*)\.? ?(.*)$', re.I)


# The chapters each book of the Morals works through, in the Vulgate's numbering (stated at the head of each book).
GREGORY = {1: (1,), 2: (1,), 3: (2,), 4: (3,), 5: (3, 4, 5), 6: (5,), 7: (6,), 8: (6, 7, 8), 9: (9, 10), 10: (11, 12), 11: (12, 13, 14),
           12: (14, 15), 13: (16, 17), 14: (18, 19), 15: (20, 21), 16: (22, 23, 24), 17: (24, 25, 26), 18: (27, 28), 19: (28, 29),
           20: (29, 30), 21: (31,), 22: (31,), 23: (32, 33), 24: (33, 34), 25: (34,), 26: (34, 35, 36), 27: (36, 37), 28: (38,), 29: (38,),
           30: (38, 39), 31: (39,), 32: (39, 40), 33: (40, 41), 34: (41,), 35: (42,)}


def english(c, v):
    """Job's verse in the English numbering: only chapters 39-41 differ from the Vulgate's."""
    if c == 39 and v > 30: return 40, v - 30
    if c == 40: return (40, v + 5) if v < 20 else (41, v - 19)
    return (41, v + 9) if c == 41 else (c, v)


def chapters_of(marks, chs, W, size):
    """The chapter of each "Ver. n" in a book: the path through its chapters that best fits the verse numbers, with
    the wording as a second witness (Gregory quotes a Latin Bible, so the words often differ from the KJV's)."""
    best = {0: (0, [])}
    for i, (nums, q, named) in enumerate(marks):
        new = {}
        for k, c in enumerate(chs):
            if nums[0] > size(c) or (named and c != named): continue
            fit = max((len(W[r] & q) / max(4, len(W[r])) for v in nums if (r := english(c, v)) in W), default=0)
            for j, (score, path) in best.items():
                if j > k or (i == 0 and k): continue
                prev = marks[i - 1][0][-1] if i else 0
                if j == k: move = -.04 * min(15, max(0, prev - nums[0]))
                else: move = -.2 * (k - j) - .05 * max(0, nums[0] - 3) - .03 * max(0, size(chs[j]) - prev)
                t = score + 1.5 * fit + move
                if k not in new or t > new[k][0]: new[k] = (t, path + [c])
        best = new or {k: (t, p + [chs[k]]) for k, (t, p) in best.items()}        # a misprinted number
    return best[max(best)][1]


FIRST = {}   # filled by gregory(): {book: [(paragraph quoting a verse, (chapter, verse))]}, for the library's headings


def gregory(extra):
    """[(refs, paragraphs, work)] and the places to check. A verse's comment runs from the paragraph quoting it to
    the next one."""
    W = {k: words(t) for k, t in kjv('job').items()}
    size = lambda c: {39: 35, 40: 28, 41: 25, 42: 16}.get(c) or max(v for d, v in W if d == c)
    out, doubt = [], []
    for n, P in gregory_books(extra).items():
        marks = []
        for p in P:
            m = MARK.match(p)
            if m:
                nums = [int(m[2])] + [int(x) for x in re.findall(r'\d+', m[3])]
                if '-' in m[3] or '–' in m[3]: nums = list(range(nums[0], nums[-1] + 1))
                marks.append((nums, words(m[4][:400]), roman(m[1]) if m[1] else None))
        chap = chapters_of(marks, GREGORY[n], W, size)
        assert len(chap) == len(marks), (n, len(chap), len(marks))
        doubt += [(n, a, b, marks[i][0], marks[i + 1][0]) for i, (a, b) in enumerate(zip(chap, chap[1:]))
                  if a != b or marks[i + 1][0][0] < marks[i][0][0] - 3]
        FIRST[n] = [(p, english(c, marks[k][0][0])) for k, (p, c) in enumerate(zip([p for p in P if MARK.match(p)], chap))]
        cur, segs, i = None, [], 0
        for p in P:
            if re.fullmatch(r'\[?\w{1,8}\]\.?', p) or p.isupper() or re.fullmatch(r'\[.*INTERPRETATION.*\]', p): continue
            refs = None
            if MARK.match(p):
                refs = [r for v in marks[i][0] if (r := english(chap[i], v)) in W]; i += 1
            elif len(p) < 420 and not re.match(r'\d+\. ', p):
                q = words(p); at = cur[0][-1] if cur else english(GREGORY[n][0], 1)      # a verse quoted without its number
                near = [(at[0], v) for v in range(max(1, at[1] - 1), at[1] + 4)]
                s = max(((len(W[k] & q) / max(3, len(q)), -x, k) for x, k in enumerate(near) if k in W), default=(0,))
                if len(q) >= 2 and s[0] >= .7: refs = [s[2]]
            elif 'There was a man in the land of Uz' in p[:60]: refs = [(1, 1)]
            if refs:
                if cur and set(refs) <= set(cur[0]): cur[1].append(p); continue
                cur = (refs, [p]); segs.append(cur)
            elif cur: cur[1].append(p)
        for refs, Q in segs:
            m = MARK.match(Q[0]); Q[0] = m[4] if m else Q[0]
            text = [re.sub(r'\s*\[E\. ?V\.[^\]]*\]', '', re.sub(r'^\d+\. ', '', p)).strip() for p in Q]
            if sum(len(t) for t in text[1:]) < 60 and len(text[0]) < 420: continue        # a verse quoted and passed over
            out.append((refs, [t for t in text if t], f'Morals on the Book of Job, Book {n}'))
    return out, doubt


def bede_chapters(extra):
    out = {}
    for f in sorted(glob.glob(f'{extra}/bede/*.htm')):
        P = paras(f)
        i = next((k for k, p in enumerate(P) if re.fullmatch(r'On Chapter \d+|Book the Second', p)), None)
        if i is None or P[i + 1].startswith('On Chapter'): continue      # a contents page
        c = int(re.search(r'\d+', P[i])[0]) if 'Chapter' in P[i] else 8
        if 'Second' in P[i]: i = next((k for k, p in enumerate(P) if re.match(r'\d+\. ', p)), i + 1) - 1
        Q = [p for p in P[i + 1:]]
        j = next((k for k, p in enumerate(Q) if p.startswith('Copyright ©') or p in ('Next', 'Previous', 'CONTENTS')), len(Q))
        out.setdefault(c, []).extend(Q[:j])
    return out


def bede(extra):
    K = kjv('revelation'); out = []
    for c, P in bede_chapters(extra).items():
        n = max(v for d, v in K if d == c); cur, at = None, 0
        for p in P:
            m = re.match(r'(?:v\. ?)?(\d{1,2})\. (.*)$', p)
            if m and at <= int(m[1]) <= n:
                if int(m[1]) == at and cur: cur[1].append(m[2]); continue
                at = int(m[1]); cur = ([(c, at)], [m[2]], 'Explanation of the Apocalypse'); out.append(cur)
            elif cur: cur[1].append(p)
    return out


# Origen's homilies and the chapters each one works through
HOMILY = {1: (1,), 2: (13,), 3: (13, 14), 4: (14,), 5: (14, 15), 6: (16,), 7: (16,), 8: (16,), 9: (16,), 10: (16,), 11: (17,),
          12: (17,), 13: (28,), 14: (44,)}


def origen(extra):
    K = kjv('ezekiel'); out = []
    for n, chs in HOMILY.items():
        t = open(f'{extra}/origen-ezekiel/h{n:02d}.txt', encoding='utf8').read()
        k = t.rfind('\n[1] '); body, notes = t[:k], t[k:]
        note = dict(re.findall(r'\n\[(\d+)\] ([^\n]*)', notes)); cur = None
        for p in [re.sub(r'\s+', ' ', x).strip() for x in body.split('\n')]:
            if not p or re.match(r'Homily \d+$|\d+\.$|-{5,}$', p): continue
            refs = []
            for q in re.findall(r'\[(\d+)\]', p):
                for c, a, b in re.findall(r'\bEzek?\. (\d+)\.(\d+)(?:[-–](\d+))?', note.get(q, '').split('See ')[0]):
                    for v in range(int(a), min(int(b or a), int(a) + 8) + 1):
                        if int(c) in chs and (int(c), v) in K and (int(c), v) not in refs: refs.append((int(c), v))
            p = re.sub(r'\[\d+\]', '', re.sub(r'^\(\d+\) ', '', p))
            if refs and (not cur or set(refs) - set(cur[0])):
                cur = (refs, [p], f'Homilies on Ezekiel, Homily {n}'); out.append(cur)
            elif cur: cur[1].append(p)
    return out


def eusebius_luke(extra):
    x = zipfile.ZipFile(f'{extra}/eusebius-luke.docx').read('word/document.xml').decode('utf8'); out = []; cur = None
    for p in x.split('</w:p>'):
        p = re.sub(r'\[\d{3}\]\s*', '', html.unescape(''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)', p)))).strip()
        m = re.search(r'\((?:Luke|Lk\.?) (\d+):(\d+)(?:[-–](\d+))?\)\s*$', p) if len(p) < 400 else None
        if m: cur = ([(int(m[1]), v) for v in range(int(m[2]), int(m[3] or m[2]) + 1)], [p[:m.start()].strip()], 'Fragments on Luke, authorship doubtful'); out.append(cur)
        elif cur and p: cur[1].append(p)
    return [c for c in out if len(c[1]) > 1]


def direct(extra):
    """[(writer, book, refs, paragraphs, work, edition)] and Gregory's doubtful places"""
    g, doubt = gregory(extra)
    return ([('Gregory the Great', 'job', r, p, w, 'Library of Fathers, 1844–50') for r, p, w in g]
            + [('Bede', 'revelation', r, p, w, 'tr. E. Marshall, 1878') for r, p, w in bede(extra)]
            + [('Origen', 'ezekiel', r, p, w, 'tr. M. Hooker, 2014; free for non-commercial use') for r, p, w in origen(extra)]
            + [('Eusebius of Caesarea', 'luke', r, p, w, 'tr. A. Poulos, 2017') for r, p, w in eusebius_luke(extra)]), doubt

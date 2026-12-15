#!/usr/bin/env python3
"""
import-illustrator.py: The Biblical Illustrator (Joseph S. Exell, ed.) as a layer of its own.

It is an anthology: about 71,000 titled extracts from some thousands of preachers and papers, far too
much to sit among the commentators of the Cloud of Witnesses. The reader opens it from its own button
(assets/js/illustrator.js) and nothing loads until then.

    python -I scripts/import-illustrator.py build MODULE.cmt.mybible [--out DIR]
    python -I scripts/import-illustrator.py check [--out DIR]

Source: the MySword module (SQLite, opened read-only), one row per verse or passage.
Writes data/illustrator/:
  index.json                {"title", "credit", "books": {book: {chapter: number of extracts}}}
  <book>/<chapter>.json.gz  [{"v": [from, to], "q": verse as printed, "x": [extract, ...]}, ...]
    an extract is {"t": title, "a": who it is credited to ("" when the book names nobody), "h": html};
    one with no "h" is a heading over the extracts after it. Chapter 0 is the book's introduction.
"""
import argparse, collections, glob, gzip, html, json, os, re, sqlite3, sys
from html.parser import HTMLParser
from urllib.request import pathname2url

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'illustrator')
BOOKS = json.load(open(os.path.join(ROOT, 'data', 'bible', 'books.json'), encoding='utf-8'))
BOOKS = (BOOKS['books'] if isinstance(BOOKS, dict) else BOOKS)[:66]
CREDIT = ('The Biblical Illustrator, compiled by Joseph S. Exell (London: James Nisbet; New York: Fleming H. Revell, 1887–1905). '
          'An anthology: each extract is the work of the preacher, writer or paper named with it.')


class Para(HTMLParser):
    """One paragraph's inner HTML -> [(html, plain text)], split at <br/>, only em, strong and verse links
    kept, every tag closed. The module's own tags overlap and are often left open."""
    def __init__(self, ref):
        super().__init__(convert_charrefs=True)
        self.ref, self.open, self.parts = ref, [], []
        self.new()

    def new(self):
        self.h, self.t = [], []

    def flush(self):
        for tag in reversed(self.open):
            self.h.append('</a>' if tag[0] == 'a' else '</%s>' % tag[0])
        h, t = ''.join(self.h), re.sub(r'\s+', ' ', ''.join(self.t)).strip()
        while True:
            n = re.sub(r'<(em|strong|a)\b[^>]*>(\s*)</\1>', r'\2', h)
            n = re.sub(r'</(em|strong)>(\s*)<\1>', r'\2', n)
            if n == h:
                break
            h = n
        if t:
            self.parts.append((re.sub(r'\s+', ' ', h).strip(), t))
        self.new()
        self.h.extend(tag[1] for tag in self.open)

    def handle_starttag(self, tag, attrs):
        if tag in ('br', 'tr'):
            self.flush()
        elif tag == 'td':
            self.handle_data(' ')
        elif tag in ('em', 'strong', 'a'):
            if any(o[0] == tag for o in self.open):
                return
            s = '<%s>' % tag
            if tag == 'a':
                r = self.ref(dict(attrs).get('href') or '')
                if not r:
                    return
                s = '<a class="ref" data-ref="%s">' % html.escape(r)
            self.open.append((tag, s))
            self.h.append(s)

    handle_startendtag = handle_starttag

    def handle_endtag(self, tag):
        if not any(o[0] == tag for o in self.open):
            return
        again = []
        while True:
            o = self.open.pop()
            self.h.append('</%s>' % o[0])
            if o[0] == tag:
                break
            again.append(o)
        for o in reversed(again):
            self.open.append(o)
            self.h.append(o[1])

    def handle_data(self, d):
        d = dash(d)
        self.h.append(html.escape(d, quote=False))
        self.t.append(d)


def dash(s):
    return re.sub(r' ?--+ ?', '—', s)


def ref(href):
    """'#b45.8.28', '#b45.8.28-30' or '#b1.2.3-1.3.4' -> 'Romans 8:28'..."""
    m = re.fullmatch(r'#b(\d+)\.(\d+)\.(\d+)(?:-(\d+)(?:\.(\d+)\.(\d+))?)?', href)
    if not m or not 1 <= int(m[1]) <= 66:
        return None
    s = '%s %s:%s' % (BOOKS[int(m[1]) - 1]['name'], m[2], m[3])
    if m[5]:
        return s + ('-%s:%s' % (m[5], m[6]) if m[4] == m[1] else '')
    return s + ('-' + m[4] if m[4] and int(m[4]) > int(m[3]) else '')


NOT_NAMES = re.compile(r'\d:\d|^[^A-Z‘“]|^(?:See\b|Cf\b|Comp\b|Vers?\b|[RA]\. ?V\b(?!\. [A-Z][a-z])|Chaps?\b|LXX)|^[‘“]?(?:The|In|And|That|Or|But|So) (?![A-Z])')


def credited(text):
    """(text without the closing credit, the credit tidied) from '... (J. Parker, D.D.)'."""
    m = re.search(r'\s*\(([^()]{2,90})\)[\s.”"’]*$', text)
    if not m or NOT_NAMES.search(m[1].strip()) or not re.search(r'[A-Z]', m[1]):
        return None
    a = re.sub(r'([.,])(?=[A-Z])', r'\1 ', re.sub(r'\s+', ' ', m[1]).strip())
    a = re.sub(r'\s+([.,])', r'\1', a)
    a = re.sub(r',\.', '.', a)
    a = re.sub(r'(?<=[A-Za-z][a-z]{2})(?<!Esq)(?<!Jun)(?<!Sen)(?<!Litt)\.$', '', a).rstrip(', ')
    return a


PARA = re.compile(r'<p([^>]*)>(.*?)</p>', re.S)
TITLE = re.compile(r'^\s*(?:<em>\s*)?(?:<strong>(?:(?!</strong>).)*</strong>\s*)+(?:</em>)?(?:\s*<br\s*/?>)*\s*(?:</em>)?\s*$', re.S)
# a division of a sermon set bold, not a title of its own
POINT = re.compile(r'^(?:Obj|Use|Trial|Ans|Evil|Reason|Quest|Doct|Inf|Sign|Arg)\w*\.? \d')
BARE_REF = re.compile(r'^(?:[1-3] ?)?[A-Z][a-z]{1,5} \d+(?::\d+(?:[-–]\d+)?)?$')


def short(t, n=70):
    t = re.sub(r'^(?:[IVX]+\.|\d+\.|\(\w+\))\s*', '', t)
    if len(t) <= n:
        return t.rstrip('.—,;: ')
    return t[:n].rsplit(' ', 1)[0].rstrip('.—,;: ') + '…'


def row(data, stat):
    """One row's HTML -> (verse as printed, [extracts])."""
    quote, xs, seen = '', [], 0
    for attrs, inner in PARA.findall(data):
        p = Para(ref)
        p.feed(inner)
        p.close()
        p.flush()
        if not p.parts:
            continue
        seen += 1
        text = ' '.join(t for _, t in p.parts)
        if 'center' in attrs:
            if seen > 1 and not BARE_REF.match(text):
                xs.append({'t': text, 'p': []})
            continue
        m = re.search(r'margin-left:\s*([\d.]+)em', attrs)
        em = float(m[1]) if m else 0            # 3.6em '1.', 5.4em '(1)', 7.2em '(a)'
        level = 0 if not em else 1 if em < 4 else 2 if em < 6 else 3
        if not level and TITLE.match(inner) and not (xs and POINT.match(text)):
            if BARE_REF.match(text) or not re.search(r'\w', text):
                continue
            # a run-in title: the whole paragraph was set bold
            if len(text) > 130 and '—' in text[:110]:
                t, body = text.split('—', 1)
                xs.append({'t': t.strip(), 'p': [(0, html.escape(body.strip(), quote=False), body.strip())]})
                stat['run-in titles split'] += 1
            else:
                xs.append({'t': text.strip('— '), 'p': []})
            continue
        if not xs and not quote and not level and re.match(r'\s*<em>', inner):
            quote = text.strip('— ')
            continue
        if not xs:
            xs.append({'t': None, 'p': []})
        xs[-1]['p'].extend((level, h, t) for h, t in p.parts)
    out = []
    for x in xs:
        names = []
        for _, _, t in x['p']:
            a = credited(t)
            if a and a not in names:
                names.append(a)
        stat['names nobody'] += bool(x['p']) and not names
        if x['t'] is None:
            x['t'] = short(' '.join(t for _, _, t in x['p'][:3])) or 'On this passage'
            stat['title made from the first words'] += 1
        e = {'t': x['t'], 'a': ' · '.join(names[:3]) + (' and others' if len(names) > 3 else '')}
        if x['p']:
            e['h'] = ''.join('<p%s>%s</p>' % (' class="il%d"' % l if l else '', h) for l, h, _ in x['p'])
            stat['extracts'] += 1
            stat['more than one credit'] += len(names) > 1
        else:
            stat['headings'] += 1
        out.append(e)
    while out and 'h' not in out[-1]:       # a heading with nothing under it
        out.pop()
        stat['empty headings dropped'] += 1
    return quote, out


def words(s):
    return re.findall(r'\w+', html.unescape(re.sub(r'<[^>]+>', ' ', s)))


def build(module, out):
    db = sqlite3.connect('file:' + pathname2url(os.path.abspath(module)) + '?mode=ro', uri=True)
    stat, chapters, came, kept = collections.Counter(), {}, 0, 0
    for b, c, f, t, data in db.execute('select book, chapter, fromverse, toverse, data from commentary '
                                       'order by book, chapter, fromverse, id'):
        data = data.replace('\ufffd', '')
        quote, xs = row(data, stat)
        came += len(words(data))
        kept += len(words(quote)) + sum(len(words(x['t'])) + len(words(x.get('h', ''))) for x in xs)
        if xs:
            chapters.setdefault((BOOKS[b - 1]['id'], c), []).append({'v': [f, t], 'q': quote, 'x': xs})
    index = {}
    for (book, c), rows in chapters.items():
        d = os.path.join(out, book)
        os.makedirs(d, exist_ok=True)
        raw = json.dumps(rows, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
        with open(os.path.join(d, '%d.json.gz' % c), 'wb') as fh:
            fh.write(gzip.compress(raw, 9, mtime=0))
        index.setdefault(book, {})[str(c)] = sum('h' in x for r in rows for x in r['x'])
    with open(os.path.join(out, 'index.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'title': 'The Biblical Illustrator', 'credit': CREDIT, 'books': index}, fh,
                  ensure_ascii=False, separators=(',', ':'))
        fh.write('\n')
    print(dict(stat))
    print('%d chapters; words in the module %d, kept %d (%.2f%%)' % (len(chapters), came, kept, 100 * kept / came))


def check(out):
    """Index and files agree, every file reads, every tag closes."""
    bad, n = [], 0
    index = json.load(open(os.path.join(out, 'index.json'), encoding='utf-8'))
    want = {(b, c): k for b, cs in index['books'].items() for c, k in cs.items()}
    have = {(os.path.basename(os.path.dirname(p)), os.path.basename(p)[:-8])
            for p in glob.glob(os.path.join(out, '*', '*.json.gz'))}
    bad += ['listed, no file: %s %s' % k for k in want.keys() - have]
    bad += ['file not listed: %s %s' % k for k in have - want.keys()]
    for (b, c) in sorted(want.keys() & have):
        rows = json.loads(gzip.open(os.path.join(out, b, c + '.json.gz')).read())
        k = 0
        for r in rows:
            for x in r['x']:
                if not x['t']:
                    bad.append('%s %s:%s extract without a title' % (b, c, r['v'][0]))
                if 'h' not in x:
                    continue
                k += 1
                stack = []
                for close, tag in re.findall(r'<(/?)(\w+)[^>]*>', x['h']):
                    if tag not in ('p', 'em', 'strong', 'a') or (close and (not stack or stack.pop() != tag)):
                        bad.append('%s %s:%s bad tag <%s%s> in "%s"' % (b, c, r['v'][0], close, tag, x['t'][:40]))
                        break
                    if not close:
                        stack.append(tag)
        n += k
        if k != want[(b, c)]:
            bad.append('%s %s: index says %d extracts, file has %d' % (b, c, want[(b, c)], k))
    for line in bad[:40]:
        print('  x', line)
    print('illustrator: %d chapters, %d extracts, %d problems' % (len(want), n, len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['build', 'check'])
    ap.add_argument('module', nargs='?')
    ap.add_argument('--out', default=OUT)
    a = ap.parse_args()
    if a.cmd == 'build':
        build(a.module, a.out)
    sys.exit(check(a.out))

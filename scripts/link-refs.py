#!/usr/bin/env python3
"""
link-refs.py: turn plain Bible references stored in the data into ref links, at build time.

Most of the site's panes are filled after page load (reader sources and commentary, devotionals, desk,
Biblepedia, encyclopedia, lexicon), so the runtime linker (wire.js autoTagRefs) never sees their text;
only stored <a class="ref" data-ref="..."> links work there. This script writes those links into the
data. Plan: docs/plans/refs-and-concepts.md, Part B.

What it reads as a reference (book, then chapter and verse):
  - book: the full name, the books.json abbreviations, any of them with a full stop ("Jn.", "Matt."),
    the number joined to the book ("1Co", "1Sam"), Roman or ordinal numbers ("I John", "II Kings",
    "First Corinthians", "1st Peter") and old forms ("Joh", "Lu", "Mar", "De", "Jam", "Cant", "Apoc").
  - chapter and verse: "3:16", "3.16", "3. 16", Roman chapters ("cv. 8", "iii. 16", "iii, 16"),
    an optional "ch."/"chap." before the chapter; a range ("3:16-18", "3:16-4:2"); and runs that go on
    from it ("Rom. 8:28, 30; 9:1").
Short book tokens that are also English words (So, Is, Am, De, Re, Ob, Mi, He, Ac ...) link only when
capitalised and followed straight by an Arabic chapter:verse, so "so 2:3" and "Is iii. 4" never link.
With --latin (the Church Fathers), "3/4 Kings" and "1-4 Reg." are read the Vulgate way (1 Samuel..2 Kings),
and Psalms 9-147 are left unlinked (Greek/Latin numbering runs one behind).

Every link it makes is checked: the chapter and verse must exist in the BSB ("Ps. 151:1" is refused).
It never writes inside an existing link or inside a tag, so running it twice changes nothing.
The visible text stays exactly as written; only data-ref is the normal form ("Psalms 105:8").

  python scripts/link-refs.py --selftest
  python scripts/link-refs.py FILE.json [FILE.json ...] [--latin] [--write] [--samples N]
      Report (and with --write, rewrite) every string in the JSON files that holds HTML.
"""
import argparse, json, os, random, re, sys, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_books = json.load(open(os.path.join(ROOT, 'data/bible/books.json'), encoding='utf-8'))
NAME = {b['id']: b['name'] for b in _books}

# ---- verse counts from the BSB -------------------------------------------------------------
_vc = {}
def verses(name):
    """{chapter: last verse} for a book (by site name)."""
    if name not in _vc:
        bid = next(b['id'] for b in _books if b['name'] == name)
        ch = json.load(open(os.path.join(ROOT, 'data/bible/BSB', bid + '.json'), encoding='utf-8'))['chapters']
        _vc[name] = {int(c): max(int(v) for v in vs if str(v).isdigit()) for c, vs in ch.items()}
    return _vc[name]

# ---- book table ------------------------------------------------------------------------------
OLD = {   # old and extra forms, beyond books.json
    'Genesis': ['Gn'], 'Exodus': ['Exod'], 'Deuteronomy': ['De', 'Deu', 'Deut'],
    'Judges': ['Judg', 'Jud'], 'Psalms': ['Psal', 'Psalm', 'Pss', 'Ps'], 'Proverbs': ['Prov', 'Prv'],
    'Ecclesiastes': ['Eccles', 'Eccl', 'Qoheleth'], 'Song of Solomon': ['Cant', 'Canticles', 'Song of Songs', 'Cantic'],
    'Isaiah': ['Esa', 'Isai'], 'Jeremiah': ['Jerem'], 'Ezekiel': ['Ezech'], 'Hosea': ['Osee'],
    'Matthew': ['Matth', 'Mat', 'Matt'], 'Mark': ['Mar', 'Marc'], 'Luke': ['Lu', 'Luc'],
    'John': ['Joh', 'Joan'], 'Acts': ['Acts of the Apostles'], 'Romans': ['Rom'],
    'Galatians': ['Gal'], 'Ephesians': ['Ephes'], 'Philippians': ['Philip', 'Phil'], 'Colossians': ['Coloss'],
    'Hebrews': ['Hebr'], 'James': ['Jam', 'Jas', 'Jac'], 'Jude': ['Jud'], 'Revelation': ['Apoc', 'Apocalypse', 'Revelations', 'Rev'],
    'Philemon': ['Philem'], 'Titus': ['Tit'],
}
# Numbered books: base forms (without the number) that may follow "1 ", "1", "I ", "First " ...
NUMBERED = {
    'Samuel': ['Samuel', 'Sam', 'Sa', 'Sm'], 'Kings': ['Kings', 'Kgs', 'Ki', 'Kin'],
    'Chronicles': ['Chronicles', 'Chron', 'Chr', 'Ch'], 'Corinthians': ['Corinthians', 'Cor', 'Co'],
    'Thessalonians': ['Thessalonians', 'Thess', 'Thes', 'Th'], 'Timothy': ['Timothy', 'Tim', 'Ti', 'Tm'],
    'Peter': ['Peter', 'Pet', 'Pe', 'Pt'], 'John': ['John', 'Joh', 'Jn', 'Jo'],
}
NUMWORD = {'1': ['1', 'I', 'First', '1st'], '2': ['2', 'II', 'Second', '2nd'], '3': ['3', 'III', 'Third', '3rd'],
           '4': ['4', 'IV', 'Fourth', '4th']}
# Tokens that are also ordinary words or too short to trust without a following Arabic chapter:verse.
AMBIG = {'So', 'Is', 'Am', 'De', 'Re', 'Ob', 'Mi', 'He', 'Ac', 'Co', 'Ph', 'Jo', 'Je', 'Ti', 'Ho', 'Na', 'Da',
         'Ex', 'Le', 'La', 'Ge', 'Es', 'Ne', 'Ru', 'Pr', 'Ec', 'Ep', 'Ga', 'Ro', 'Mr', 'Lc', 'Hb', 'Hg', 'Mc',
         'Ml', 'Job', 'Mar', 'Lu', 'Jud', 'Jam', 'Sol', 'Song', 'Acts', 'Mark', 'Act', 'SS', 'Ezra', 'Mat', 'Esa',
         'Ja', 'Jm', 'Rut', 'Est'}

ALIAS = {}          # alias text -> (book name, kind)
def _add(alias, name, kind):
    if alias and alias not in ALIAS:
        ALIAS[alias] = (name, kind)

for b in _books:
    n = b['name']
    _add(n, n, 'name')
    m = re.match(r'^([1-3]) (.+)$', n)
    for a in b['abbrevs']:
        if m and re.match(r'^[1-3]', a):
            continue                                      # numbered abbreviations come from NUMBERED below
        _add(a, n, 'abbrev')
for n, forms in OLD.items():
    for a in forms:
        _add(a, n, 'old')
for base, forms in NUMBERED.items():
    for num, words in NUMWORD.items():
        name = f'{num} {base}'
        if name not in NAME.values():
            continue
        for w in words:
            for f in forms:
                kind = 'name' if (w == num and f == base) else ('roman-book' if w in ('I', 'II', 'III', 'IV') else
                        'ordinal' if not w.isdigit() else 'abbrev')
                _add(f'{w} {f}', name, kind)
                if w.isdigit():
                    _add(f'{w}{f}', name, 'attached')
# Latin (Vulgate) naming of Samuel and Kings, used only with --latin.
LATIN = {}
for num, target in (('1', '1 Samuel'), ('2', '2 Samuel'), ('3', '1 Kings'), ('4', '2 Kings')):
    for w in NUMWORD[num]:
        # English translators of the Fathers mostly write "1 Kings" for our 1 Kings: only "3/4 Kings"
        # and the Latin "Reg." forms are read the Vulgate way.
        for f in (('Kings', 'Kgs', 'Ki', 'Kin', 'Reg', 'Regum') if num in ('3', '4') else ('Reg', 'Regum')):
            LATIN[f'{w} {f}'] = target
            if w.isdigit():
                LATIN[f'{w}{f}'] = target

ROMAN = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100}
def roman(s):
    s = s.lower()
    if not s or any(ch not in ROMAN for ch in s):
        return None
    total, prev = 0, 0
    for ch in reversed(s):
        v = ROMAN[ch]
        total = total - v if v < prev else total + v
        prev = max(prev, v)
    # reject non-canonical numerals ("iiii", "vx")
    return total if _toroman(total) == s else None
def _toroman(n):
    out = ''
    for v, r in ((100, 'c'), (90, 'xc'), (50, 'l'), (40, 'xl'), (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')):
        while n >= v:
            out += r; n -= v
    return out

SP = r'(?:\s|&nbsp;|&#160;|\u00a0)'
def _book_re(names):
    alts = sorted(names, key=len, reverse=True)
    return '|'.join(re.escape(a).replace(r'\ ', SP + '+') for a in alts)

BOOKS_RE = _book_re(list(ALIAS) + list(LATIN))
REF = re.compile(
    r'(?<![\w.&])(?P<book>' + BOOKS_RE + r')(?P<dot>\.)?' + SP + r'*'
    r'(?P<chpre>(?:ch(?:ap)?\.?' + SP + r'*))?'
    r'(?P<ch>\d{1,3}|[ivxlc]{1,7}|[IVXLC]{1,7})'
    r'(?P<sep>:|\.' + SP + r'?|,' + SP + r'?)'
    r'(?P<v>\d{1,3})(?!\d|:\d)'
    r'(?:(?P<dash>' + SP + r'?(?:[-\u2013\u2014]|&#821[12];|&[nm]dash;)' + SP + r'?)(?:(?P<ch2>\d{1,3})[:.])?(?P<v2>\d{1,3})(?!\d|:\d))?'
)
CONT = re.compile(
    r'^(?P<lead>[,;]' + SP + r'*)(?:(?P<ch>\d{1,3}|[ivxlc]{1,7})(?P<sep>[:.]' + SP + r'?))?(?P<v>\d{1,3})(?!\d|:\d)'
    r'(?:(?P<dash>(?:[-\u2013\u2014]|&#821[12];|&[nm]dash;))(?:(?P<ch2>\d{1,3})[:.])?(?P<v2>\d{1,3})(?!\d|:\d))?'
)

def _chapter(tok):
    if tok.isdigit():
        return int(tok), 'arabic'
    r = roman(tok)
    return (r, 'roman') if r else (None, None)

def _ok(name, ch, v, ch2=None, v2=None):
    vc = verses(name)
    if ch not in vc or not (1 <= v <= vc[ch]):
        return False
    if v2 is not None:
        c2 = ch2 if ch2 is not None else ch
        if c2 not in vc or not (1 <= v2 <= vc[c2]) or (c2, v2) <= (ch, v):
            return False
    return True

def _dataref(name, ch, v, ch2=None, v2=None):
    s = f'{name} {ch}:{v}'
    if v2 is not None:
        s += f'-{ch2}:{v2}' if (ch2 is not None and ch2 != ch) else f'-{v2}'
    return s

def link_text(text, latin=False, stats=None):
    """Link the references in one run of plain text (no tags). Returns the new text."""
    out, last, pos = [], 0, 0
    while True:
        m = REF.search(text, pos)
        if not m:
            break
        pos = m.start() + 1
        btok = re.sub(SP + '+', ' ', m.group('book'))
        if latin and btok in LATIN:
            name, kind = LATIN[btok], 'latin'
        elif btok in ALIAS:
            name, kind = ALIAS[btok]
        else:
            continue
        ch, chkind = _chapter(m.group('ch'))
        if ch is None:
            continue
        if latin and name == 'Psalms' and 9 <= ch <= 147:
            continue                                      # Fathers often number Psalms 9-147 as the Greek/Latin do (one behind): leave them
        sep = m.group('sep')[0]
        if chkind == 'roman':
            if m.group('ch').isupper() and not m.group('dot') and kind != 'name':
                continue
            if btok in AMBIG and kind != 'name':
                continue
        else:
            if sep == ',':
                continue                                  # "Gen. 1, 2" may be two chapters: leave it
            if sep == '.' and m.group('sep') == '.' and not m.group('dot') and btok in AMBIG:
                continue
        if btok in AMBIG and not btok[0].isupper():
            continue
        if btok in AMBIG and (m.group('chpre') or (kind != 'name' and sep != ':' and not m.group('dot'))):
            continue
        v = int(m.group('v'))
        ch2 = int(m.group('ch2')) if m.group('ch2') else None
        v2 = int(m.group('v2')) if m.group('v2') else None
        if not _ok(name, ch, v, ch2, v2):
            if v2 is not None and _ok(name, ch, v):
                end = m.start('dash')                     # keep the first verse, drop a bad range end
                ch2 = v2 = None
            else:
                continue
        else:
            end = m.end()
        raw = text[m.start():end]
        out.append(text[last:m.start()])
        out.append(f'<a class="ref" data-ref="{_dataref(name, ch, v, ch2, v2)}">{raw}</a>')
        if stats is not None:
            form = 'roman-chapter' if chkind == 'roman' else (kind if kind != 'name' or not m.group('dot') else 'period')
            if m.group('dot') and form == 'abbrev':
                form = 'period'
            stats[form] += 1
        last = end
        cur = ch2 if ch2 is not None else ch
        # runs that go on from the reference: ", 30", "; 9:1", ", 18-20"
        while True:
            c = CONT.match(text[last:])
            if not c:
                break
            if c.group('ch'):
                cch, ck = _chapter(c.group('ch'))
                if cch is None or (ck == 'roman' and chkind != 'roman'):
                    break
            else:
                if c.group('lead').startswith(';'):
                    break                                 # "; 30" without a chapter is ambiguous
                cch = cur
            after = text[last + c.end():]
            if not c.group('ch'):
                # ", 1Jo 4:14" / "; 2 Kings 3:4": the number starts the next reference, it is not a verse
                r = REF.match(text, last + len(c.group('lead')))
                if r and (re.sub(SP + '+', ' ', r.group('book')) in ALIAS
                          or (latin and re.sub(SP + '+', ' ', r.group('book')) in LATIN)):
                    break
                if c.group('v') in ('1', '2', '3', '4') and not c.group('dash') and NUMBERED.match(after):
                    break                                 # ", 1 Sam 6" / ", 1 Macc. 6:15"
            cv = int(c.group('v'))
            cch2 = int(c.group('ch2')) if c.group('ch2') else None
            cv2 = int(c.group('v2')) if c.group('v2') else None
            if re.match(r'^' + SP + r'*(?:[a-z]|' + r'\.\d)', after) and not after.startswith((' and', ' or')):
                pass
            if not _ok(name, cch, cv, cch2, cv2):
                break
            lead = c.group('lead')
            out.append(text[last:last + len(lead)])
            inner = text[last + len(lead):last + c.end()]
            out.append(f'<a class="ref" data-ref="{_dataref(name, cch, cv, cch2, cv2)}">{inner}</a>')
            if stats is not None:
                stats['continuation'] += 1
            last += c.end()
            cur = cch2 if cch2 is not None else cch
        pos = last
    out.append(text[last:])
    return ''.join(out)

TAGSPLIT = re.compile(r'(<[^>]*>)')
BROKEN_ENT = re.compile(r'\b([1-4]?[A-Za-z]+)&#1(?=<a class="ref" data-ref="[^"]*">\1\b)')

LONE = re.compile(r'<a class="ref" data-ref="[^"]*">([1-4])</a>(?:<a class="ref" data-ref="[^"]*">([^<]*)</a>)?')

# "1 Sam 6", "2Ma. 7:27", "1 Esdras 8:23": a numbered book (or an Apocrypha book) and a chapter
_NUMWORDS = sorted({re.sub(r'^[1-4]' + SP + '*', '', a) for a in ALIAS if re.match(r'^[1-4]', a)}
                   | {'Macc', 'Ma', 'Esdras', 'Esd', 'Mac'}, key=len, reverse=True)
NUMBERED = re.compile(SP + r'?(?:' + '|'.join(re.escape(w) for w in _NUMWORDS if w) + r')\.?' + SP + r'*\d')

def _unlone(m):
    """Unwrap a lone 1-4 link (and a link glued to it) when the number begins a reference to a numbered book."""
    rest = m.group(2) if m.group(2) is not None else m.string[m.end():m.end() + 60].split('<')[0]
    r = REF.match(m.group(1) + rest)
    if (r and re.sub(SP + '+', ' ', r.group('book')) in ALIAS) or NUMBERED.match(rest):
        return m.group(1) + (m.group(2) or '')        # plain again; the linker then links the whole reference
    return m.group(0)

def link_html(s, latin=False, stats=None):
    """Link references in an HTML string, never inside a tag or an existing <a>...</a>."""
    if not s or not re.search(r'\d', s):
        return s
    # repair an older linker's damage: "Heb&#1<a ...>Heb 7:25</a>" (a cut "&#160;" left before the link)
    s = BROKEN_ENT.sub('', s)
    # repair this linker's earlier damage: ", <a ...>1</a>Jo 4:14" (a book's number taken as a verse)
    if '>1</a>' in s or '>2</a>' in s or '>3</a>' in s or '>4</a>' in s:
        s = LONE.sub(_unlone, s)
    parts = TAGSPLIT.split(s)
    depth = 0
    for i, p in enumerate(parts):
        if i % 2:                                         # a tag
            if re.match(r'<a[\s>]', p, re.I):
                depth += 1
            elif re.match(r'</a\s*>', p, re.I):
                depth = max(0, depth - 1)
            continue
        if depth == 0 and p:
            parts[i] = link_text(p, latin, stats)
    return ''.join(parts)

# ---- self-test ---------------------------------------------------------------------------------
CASES = [
    ('See John 3:16.', 'See <a class="ref" data-ref="John 3:16">John 3:16</a>.'),
    ('1Jo 4:9, 1Jo 4:14', '<a class="ref" data-ref="1 John 4:9">1Jo 4:9</a>, <a class="ref" data-ref="1 John 4:14">1Jo 4:14</a>'),
    ('Gen 3:15; 2 Kings 4:1', '<a class="ref" data-ref="Genesis 3:15">Gen 3:15</a>; <a class="ref" data-ref="2 Kings 4:1">2 Kings 4:1</a>'),
    ('<a class="ref" data-ref="1 John 4:9">1Jo 4:9</a>, <a class="ref" data-ref="1 John 4:1">1</a>Jo 4:14',
     '<a class="ref" data-ref="1 John 4:9">1Jo 4:9</a>, <a class="ref" data-ref="1 John 4:14">1Jo 4:14</a>'),
    ('<a class="ref" data-ref="1 John 4:9">1Jo 4:9</a>, <a class="ref" data-ref="1 John 4:1">1</a><a class="ref" data-ref="John 4:14">Jo 4:14</a>',
     '<a class="ref" data-ref="1 John 4:9">1Jo 4:9</a>, <a class="ref" data-ref="1 John 4:14">1Jo 4:14</a>'),
    ('<a class="ref" data-ref="Genesis 41:42">Gen 41:42</a>, <a class="ref" data-ref="Genesis 41:1">1</a> Macc. 6:15',
     '<a class="ref" data-ref="Genesis 41:42">Gen 41:42</a>, 1 Macc. 6:15'),
    ('<a class="ref" data-ref="1 Samuel 5:1-12">1Sa 5:1-12</a>, <a class="ref" data-ref="1 Samuel 5:1">1</a> Sam 6',
     '<a class="ref" data-ref="1 Samuel 5:1-12">1Sa 5:1-12</a>, 1 Sam 6'),
    ('<a class="ref" data-ref="Revelation 11:1">Rev 11:1</a>, <a class="ref" data-ref="Revelation 11:2">2</a> John is told',
     '<a class="ref" data-ref="Revelation 11:1">Rev 11:1</a>, <a class="ref" data-ref="Revelation 11:2">2</a> John is told'),
    ('Gen 41:42, 1 Macc. 6:15', '<a class="ref" data-ref="Genesis 41:42">Gen 41:42</a>, 1 Macc. 6:15'),
    ('1Sa 5:1-12, 1 Sam 6', '<a class="ref" data-ref="1 Samuel 5:1-12">1Sa 5:1-12</a>, 1 Sam 6'),
    ('Rom 8:28, 1 Paul says', '<a class="ref" data-ref="Romans 8:28">Rom 8:28</a>, <a class="ref" data-ref="Romans 8:1">1</a> Paul says'),
    ('Jn. 3:6', '<a class="ref" data-ref="John 3:6">Jn. 3:6</a>'),
    ('Ps. cv. 8', '<a class="ref" data-ref="Psalms 105:8">Ps. cv. 8</a>'),
    ('1Co 13:4', '<a class="ref" data-ref="1 Corinthians 13:4">1Co 13:4</a>'),
    ('I Cor 13:4', '<a class="ref" data-ref="1 Corinthians 13:4">I Cor 13:4</a>'),
    ('Joh 3:16', '<a class="ref" data-ref="John 3:16">Joh 3:16</a>'),
    ('Gen. 1. 1', '<a class="ref" data-ref="Genesis 1:1">Gen. 1. 1</a>'),
    ('Gen. iii. 15', '<a class="ref" data-ref="Genesis 3:15">Gen. iii. 15</a>'),
    ('First Corinthians 15:3', '<a class="ref" data-ref="1 Corinthians 15:3">First Corinthians 15:3</a>'),
    ('II Kings 2:11', '<a class="ref" data-ref="2 Kings 2:11">II Kings 2:11</a>'),
    ('Rom. 8:28, 30; 9:1', '<a class="ref" data-ref="Romans 8:28">Rom. 8:28</a>, <a class="ref" data-ref="Romans 8:30">30</a>; <a class="ref" data-ref="Romans 9:1">9:1</a>'),
    ('John 3:16-18', '<a class="ref" data-ref="John 3:16-18">John 3:16-18</a>'),
    ('John 3:36-4:2', '<a class="ref" data-ref="John 3:36-4:2">John 3:36-4:2</a>'),
    ('Matt. ch. 5:3', '<a class="ref" data-ref="Matthew 5:3">Matt. ch. 5:3</a>'),
    ('Cant. ii. 4', '<a class="ref" data-ref="Song of Solomon 2:4">Cant. ii. 4</a>'),
    ('Apoc. xxi. 2', '<a class="ref" data-ref="Revelation 21:2">Apoc. xxi. 2</a>'),
    ('1 Sam. 16:7', '<a class="ref" data-ref="1 Samuel 16:7">1 Sam. 16:7</a>'),
    ('2Chr 7:14', '<a class="ref" data-ref="2 Chronicles 7:14">2Chr 7:14</a>'),
    ('Is 53:5', '<a class="ref" data-ref="Isaiah 53:5">Is 53:5</a>'),
    ('Deut 28:65-67: unending', '<a class="ref" data-ref="Deuteronomy 28:65-67">Deut 28:65-67</a>: unending'),
    ('Exod 34:6&#8211;7', '<a class="ref" data-ref="Exodus 34:6-7">Exod 34:6&#8211;7</a>'),
    ('Heb&#1<a class="ref" data-ref="Hebrews 7:25">Heb 7:25</a>', '<a class="ref" data-ref="Hebrews 7:25">Heb 7:25</a>'),
    # negatives
    ('at 3:30 pm', 'at 3:30 pm'),
    ('so 2:3', 'so 2:3'),
    ('Vol. 3:4', 'Vol. 3:4'),
    ('ch 3:4', 'ch 3:4'),
    ('Ps. 151:1', 'Ps. 151:1'),
    ('Gen. 1, 2', 'Gen. 1, 2'),
    ('Is iii. 4', 'Is iii. 4'),
    ('<a class="ref" data-ref="John 3:16">John 3:16</a>', '<a class="ref" data-ref="John 3:16">John 3:16</a>'),
    ('<span title="John 3:16">x</span>', '<span title="John 3:16">x</span>'),
    ('Jude 25:1', 'Jude 25:1'),
]
LATIN_CASES = [
    ('3 Kings 8:27', '<a class="ref" data-ref="1 Kings 8:27">3 Kings 8:27</a>'),
    ('1 Kings 19:10', '<a class="ref" data-ref="1 Kings 19:10">1 Kings 19:10</a>'),
    ('1 Reg. 16:7', '<a class="ref" data-ref="1 Samuel 16:7">1 Reg. 16:7</a>'),
    ('Ps. xiii. 1', 'Ps. xiii. 1'),
    ('Ps. ii. 7', '<a class="ref" data-ref="Psalms 2:7">Ps. ii. 7</a>'),
]

def selftest():
    bad = 0
    for latin, cases in ((False, CASES), (True, LATIN_CASES)):
        for src, want in cases:
            got = link_html(src, latin)
            if got != want:
                bad += 1
                print(f'FAIL{" (latin)" if latin else ""}: {src!r}\n  got  {got!r}\n  want {want!r}')
            elif link_html(got, latin) != got:
                bad += 1
                print(f'FAIL (not idempotent): {src!r}')
    print(f'{len(CASES) + len(LATIN_CASES) - bad} of {len(CASES) + len(LATIN_CASES)} cases pass')
    return bad == 0

# ---- files ------------------------------------------------------------------------------------
def walk(x, fn, keys=None, on=True):
    """Apply fn to the strings under the named keys (all strings when keys is None)."""
    if isinstance(x, str):
        return fn(x) if on else x
    if isinstance(x, list):
        return [walk(v, fn, keys, on) for v in x]
    if isinstance(x, dict):
        return {k: walk(v, fn, keys, on or keys is None or k in keys) if keys is None or on
                else walk(v, fn, keys, k in keys) for k, v in x.items()}
    return x

WHOLE = re.compile(r'^\s*<a class="ref" data-ref="[^"]*">[^<]*</a>\s*$')

def _format_of(d, raw):
    """The json.dumps settings that reproduce this file exactly, or None."""
    body = raw.rstrip()
    for ea in (False, True):
        for ind in (None, 1, 2, 4, '\t'):
            for sep in ((', ', ': '), (',', ':'), (',', ': ')):
                if ind is not None and sep[0] == ', ':
                    sep = (',', sep[1])
                fmt = dict(ensure_ascii=ea, indent=ind, separators=sep)
                if json.dumps(d, **fmt).replace('\n', '\r\n' if '\r\n' in body else '\n') == body:
                    return fmt
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='*')
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--latin', action='store_true')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--samples', type=int, default=0)
    ap.add_argument('--keys', help='comma-separated JSON keys whose strings hold prose (default: every string)')
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    stats, samples, changed, skipped = collections.Counter(), [], 0, []
    files = []
    for f in a.files:
        if os.path.isdir(f):
            for dp, _, fs in os.walk(f):
                files += [os.path.join(dp, x) for x in sorted(fs) if x.endswith('.json')]
        else:
            files.append(f)
    a.files = files
    for f in a.files:
        raw = open(f, encoding='utf-8').read()
        d = json.loads(raw)
        def fn(s):
            new = link_html(s, a.latin, stats)
            if WHOLE.match(new):
                return s                                  # a bare reference string is data (a refs list), not prose
            if new != s and a.samples:
                for m in re.finditer(r'<a class="ref" data-ref="[^"]*">[^<]*</a>', new):
                    if m.group(0) not in s:
                        samples.append((f, new[max(0, m.start() - 60):m.end() + 30]))
            return new
        keys = set(a.keys.split(',')) if a.keys else None
        nd = walk(d, fn, keys, keys is None)
        if nd != d:
            changed += 1
            if a.write:
                fmt = _format_of(d, raw)
                if fmt is None:
                    skipped.append(f)                     # never reformat a file: skip one we cannot reproduce
                    continue
                txt = json.dumps(nd, **fmt)
                open(f, 'w', encoding='utf-8', newline='').write(txt + raw[len(raw.rstrip()):])
    if skipped:
        print(f'NOT WRITTEN (format not reproducible, link by hand or extend _format_of): {len(skipped)}')
        for f in skipped[:20]:
            print('  ' + os.path.relpath(f, ROOT))
    print(f'{len(a.files)} files, {changed} changed, {sum(stats.values())} links: {dict(stats.most_common())}')
    for f, s in random.Random(1).sample(samples, min(a.samples, len(samples))):
        print(f'  {os.path.relpath(f, ROOT)}: ...{s}...')

if __name__ == '__main__':
    main()

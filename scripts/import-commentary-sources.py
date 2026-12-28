#!/usr/bin/env python3
"""
import-commentary-sources.py: rebuild a Cloud of Witnesses source corpus from a clean, structured edition,
and replace that voice in the merged catena.

The June 2026 corpora in data/commentary/cow-sources/ came from a web scrape that cut entries short
(Keil and Delitzsch at about 1,100 characters, Calvin's Psalms after the first verse, Isaiah 49-66 missing).
This script re-imports a voice in full from:
  * a CrossWire SWORD commentary module (zCom / zCom4, KJV versification), and/or
  * CCEL ThML volumes, whose <scripCom> markers tag each comment with its passage.
Downloads are not kept in the repository; pass their folders.

    python scripts/import-commentary-sources.py keil-delitzsch --sword DIR/KD
    python scripts/import-commentary-sources.py calvin --sword DIR/CalvinCommentaries --ccel DIR/ccel
    ... add --write to write; without it the script reports what it would change.

What it writes:
  data/commentary/cow-sources/<slug>/<book>.json   {ch: {v: [{"f": voice, "html": text}]}}
  data/commentary/cow/<book>/<ch>.json             the voice's paragraph in each existing verse key
The catena's verse keys are never added or removed (published commentary mirrors them): text for a verse
the catena has no key for joins the nearest earlier key. Footnotes are left out; text is plain, HTML-escaped
in the catena, and its Bible references are then linked with scripts/link-refs.py.
"""
import argparse, glob, html, json, os, re, struct, sys, zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COW = os.path.join(ROOT, 'data/commentary/cow')
SRC = os.path.join(ROOT, 'data/commentary/cow-sources')
KJV = os.path.join(ROOT, 'data/bible/KJV')

OT = ['genesis', 'exodus', 'leviticus', 'numbers', 'deuteronomy', 'joshua', 'judges', 'ruth', '1samuel', '2samuel',
      '1kings', '2kings', '1chronicles', '2chronicles', 'ezra', 'nehemiah', 'esther', 'job', 'psalms', 'proverbs',
      'ecclesiastes', 'songofsolomon', 'isaiah', 'jeremiah', 'lamentations', 'ezekiel', 'daniel', 'hosea', 'joel',
      'amos', 'obadiah', 'jonah', 'micah', 'nahum', 'habakkuk', 'zephaniah', 'haggai', 'zechariah', 'malachi']
NT = ['matthew', 'mark', 'luke', 'john', 'acts', 'romans', '1corinthians', '2corinthians', 'galatians', 'ephesians',
      'philippians', 'colossians', '1thessalonians', '2thessalonians', '1timothy', '2timothy', 'titus', 'philemon',
      'hebrews', 'james', '1peter', '2peter', '1john', '2john', '3john', 'jude', 'revelation']
# CCEL ThML <scripCom parsed="|Bk|..."> book codes
CCEL_BOOKS = {'Gen': 'genesis', 'Exod': 'exodus', 'Lev': 'leviticus', 'Num': 'numbers', 'Deut': 'deuteronomy',
              'Josh': 'joshua', 'Ps': 'psalms', 'Isa': 'isaiah', 'Jer': 'jeremiah', 'Lam': 'lamentations',
              'Ezek': 'ezekiel', 'Dan': 'daniel', 'Hos': 'hosea', 'Joel': 'joel', 'Amos': 'amos', 'Obad': 'obadiah',
              'Jonah': 'jonah', 'Mic': 'micah', 'Nah': 'nahum', 'Hab': 'habakkuk', 'Zeph': 'zephaniah',
              'Hag': 'haggai', 'Zech': 'zechariah', 'Mal': 'malachi', 'Matt': 'matthew', 'Mark': 'mark',
              'Luke': 'luke', 'John': 'john', 'Acts': 'acts', 'Rom': 'romans', '1Cor': '1corinthians',
              '2Cor': '2corinthians', 'Gal': 'galatians', 'Eph': 'ephesians', 'Phil': 'philippians',
              'Col': 'colossians', '1Thess': '1thessalonians', '2Thess': '2thessalonians', '1Tim': '1timothy',
              '2Tim': '2timothy', 'Titus': 'titus', 'Phlm': 'philemon', 'Heb': 'hebrews', 'Jas': 'james',
              '1Pet': '1peter', '2Pet': '2peter', '1John': '1john', 'Jude': 'jude'}

VOICES = {
    'keil-delitzsch': {'voice': 'Keil and Delitzsch', 'ccel_books': set()},
    # the SWORD module carries Calvin's Psalms, Zechariah-Malachi and Pastorals only in part and lacks
    # Isaiah 49-66: those books come from the CCEL volumes in full
    'spurgeon-psalms': {'voice': 'C.H. Spurgeon', 'ccel_books': set(), 'reader': 'tdavid'},
    'calvin': {'voice': 'John Calvin',
               'ccel_books': {'psalms', 'isaiah', 'zechariah', 'malachi', '1timothy', '2timothy', 'titus'}},
    # no clean edition to hand: the scraped text is whole, but each chapter's last verse carries the
    # page's navigation links, copyright notice, styles and scripts; cut them off
    'ellicott': {'voice': 'Charles Ellicott', 'ccel_books': set(), 'reader': 'scrape-footer'},
    # MySword modules (SQLite, one row per verse or range): pass the .cmt.mybible file with --mysword
    'gill': {'voice': 'John Gill', 'ccel_books': set(), 'reader': 'mysword'},
    'jfb': {'voice': 'Jamieson, Fausset and Brown', 'ccel_books': set(), 'reader': 'mysword'},
    # "Barnes' Notes on the Bible" fills the Old Testament with other men's notes (Genesis is Murphy's);
    # Barnes himself wrote on Job, Psalms, Isaiah and Daniel only
    'barnes': {'voice': 'Albert Barnes', 'ccel_books': set(), 'reader': 'mysword',
               'books': set(NT) | {'job', 'psalms', 'isaiah', 'daniel'}},
    'poole': {'voice': 'Matthew Poole', 'ccel_books': set(), 'reader': 'mysword'},
    'vincent': {'voice': 'Marvin Vincent', 'ccel_books': set(), 'reader': 'mysword'},
    'scofield': {'voice': 'C.I. Scofield', 'ccel_books': set(), 'reader': 'mysword',
                 'tidy': lambda t: scofield_tidy(t), 'intro_first': True},
}

# The Fathers: the scrape kept about 1,700 characters of each; the library holds the full texts
# (data/library/html/<id>.html). Each maps a source slug to its voice and library works.
LIBRARY = {
    'augustine-psalms': ('Augustine of Hippo', ['augustine-expositions-psalms']),
    'augustine-john': ('Augustine of Hippo', ['augustine-tractates-john']),
    'augustine-1john': ('Augustine of Hippo', ['augustine-homilies-1john']),
    'chrysostom-acts': ('John Chrysostom', ['chrysostom-homilies-acts']),
    'chrysostom-corinthians': ('John Chrysostom', ['chrysostom-homilies-corinthians']),
    'chrysostom-galatians-philemon': ('John Chrysostom', [
        'chrysostom-commentary-galatians', 'chrysostom-homilies-ephesians', 'chrysostom-homilies-philippians',
        'chrysostom-homilies-colossians', 'chrysostom-homilies-thessalonians',
        'chrysostom-homilies-timothy-titus-philemon']),
    'chrysostom-hebrews': ('John Chrysostom', ['chrysostom-homilies-hebrews']),
    'chrysostom-john': ('John Chrysostom', ['chrysostom-homilies-john']),
    'chrysostom-matthew': ('John Chrysostom', ['chrysostom-homilies-matthew']),
    'chrysostom-romans': ('John Chrysostom', ['chrysostom-homilies-romans']),
    'origen-john': ('Origen', ['origen-commentary-john']),
    'origen-matthew': ('Origen', ['origen-commentary-matthew']),
    'gregory-job': ('Gregory the Great', ['gregory-morals-job']),
    'theodoret-epistles': ('Theodoret of Cyrrhus', ['theodoret-commentary-romans']),
    'bede-revelation': ('Bede', ['bede-explanation-revelation']),
    'victorinus-revelation': ('Victorinus of Pettau', ['victorinus-commentary-revelation']),
    'basil-hexaemeron': ('Basil the Great', ['basil-hexaemeron']),
    'cyril-luke': ('Cyril of Alexandria', ['cyril-commentary-luke']),
    'tertullian-marcion': ('Tertullian', ['tertullian-against-marcion']),
}
for _slug, (_voice, _works) in LIBRARY.items():
    VOICES[_slug] = {'voice': _voice, 'ccel_books': set(), 'library': _works}

# Step 8, item 3: the Fathers on the Old Testament. Their comments on the passage itself (flag 1) are read from
# the Church Fathers source (data/commentary/fathers/, built by scripts/import-fathers.py from human translations
# checked word by word against the edition), each followed by its work and edition. Verses merely quoted in
# another work stay in that source only. Gregory on Job: the library held 134 verses of the Morals in OCR text;
# the Library of Fathers edition in the Fathers source covers the book. (Gregory's prefaces to the books of the
# Morals exist only in that OCR text and stay in the library.)
FATHERS_OT = {
    'gregory-job': ('Gregory the Great', ['job']),
    'hippolytus-ot': ('Hippolytus of Rome', ['genesis', 'proverbs', 'songofsolomon', 'isaiah', 'daniel']),
    'origen-ezekiel': ('Origen', ['ezekiel']),
    'dionysius-ecclesiastes': ('Dionysius of Alexandria', ['ecclesiastes']),
    'gregory-nyssa-genesis': ('Gregory of Nyssa', ['genesis']),
    'theophilus-genesis': ('Theophilus of Antioch', ['genesis']),
    'africanus-daniel': ('Julius Africanus', ['daniel']),
    'hilary-psalms': ('Hilary of Poitiers', ['psalms']),
}
for _slug, (_voice, _books) in FATHERS_OT.items():
    VOICES[_slug] = {'voice': _voice, 'ccel_books': set(), 'reader': 'fathers', 'books': set(_books)}

def fathers(voice, books):
    """{book: {ch: {v: text}}} from data/commentary/fathers/, the voice's comments on the passage only.
    Every chapter of the book is returned, empty if need be, so an old paragraph of the voice is cleared."""
    out = {}
    for b in books:
        out[b] = {}
        for ch in range(1, len(kjv_counts(b)) + 1):
            p = os.path.join(ROOT, 'data/commentary/fathers', b, f'{ch}.json')
            vs, seen = {}, set()
            if os.path.exists(p):
                d = json.load(open(p, encoding='utf-8'))
                for v in sorted(d['v'], key=int):
                    parts = []
                    for i in d['v'][v]:
                        w, text, cite, on = d['n'][i]
                        if w == voice and on == 1 and i not in seen:
                            seen.add(i); parts.append(f'{text.strip()} ({cite})')
                    if parts:
                        vs[v] = ' '.join(parts)
            out[b][str(ch)] = vs
    return out

def kjv_counts(book):
    c = json.load(open(os.path.join(KJV, book + '.json'), encoding='utf-8'))['chapters']
    return [len(c[str(i)]) for i in range(1, len(c) + 1)]

def clean(raw):
    """OSIS or ThML fragment -> plain text."""
    t = re.sub(r'<note\b.*?</note>', ' ', raw, flags=re.S)
    t = re.sub(r'<(?:title|head)\b[^>]*>(.*?)</(?:title|head)>', r' \1. ', t, flags=re.S)
    t = re.sub(r'</p>|<lb\s*/>|<br\s*/?>', ' ', t)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = html.unescape(t)
    t = re.sub(r'\s+', ' ', t).strip()
    return re.sub(r'\s+([,.;:!?])', r'\1', t)

# ── SWORD ───────────────────────────────────────────────────────────────────
def sword_raw(moddir):
    """Yield (book, ch, v, raw OSIS) for each distinct entry, in index order."""
    conf = open(glob.glob(os.path.join(moddir, 'mods.d', '*.conf'))[0], encoding='utf-8', errors='replace').read()
    data = os.path.join(moddir, re.search(r'^DataPath=\.?/?(.*?)/?\s*$', conf, re.M).group(1))
    four = re.search(r'^ModDrv=zCom4', conf, re.M) is not None
    for prefix, books in (('ot', OT), ('nt', NT)):
        if not os.path.exists(os.path.join(data, prefix + '.bzv')):
            continue
        bzs = open(os.path.join(data, prefix + '.bzs'), 'rb').read()
        bzv = open(os.path.join(data, prefix + '.bzv'), 'rb').read()
        bzz = open(os.path.join(data, prefix + '.bzz'), 'rb').read()
        cache = {}
        def block(i):
            if i not in cache:
                off, size, _ = struct.unpack_from('<III', bzs, i * 12)
                cache.clear(); cache[i] = zlib.decompress(bzz[off:off + size])
            return cache[i]
        keys = [None, None]                      # module and testament headers
        for b in books:
            keys.append((b, 0, 0))
            for ch, n in enumerate(kjv_counts(b), 1):
                keys.append((b, ch, 0)); keys += [(b, ch, v) for v in range(1, n + 1)]
        rec = 12 if four else 10
        count = len(bzv) // rec
        if count != len(keys):
            sys.exit(f'{prefix}: index has {count} entries but KJV versification gives {len(keys)}')
        locs = [struct.unpack_from('<III' if four else '<IIH', bzv, i * rec) for i in range(count)]
        # An entry runs to the start of the next entry in its block, not just the size the index records:
        # in these modules the recorded size can stop short (KD: Gen 1:3-5 sits unindexed after Gen 1:2;
        # zCom's 2-byte size caps an entry at 64 KB), and the rest of the text sits unreferenced after it.
        starts = {}
        for b, st, sz in locs:
            if sz:
                starts.setdefault(b, set()).add(st)
        nxt = {}
        for b, ss in starts.items():
            ss = sorted(ss)
            for a, c in zip(ss, ss[1:] + [None]):
                nxt[(b, a)] = c
        prev = None
        for i in range(count):
            loc = locs[i]
            k = keys[i]
            if k is None or not loc[2] or (loc[0], loc[1]) == prev:   # empty, or a link to the entry before
                prev = (loc[0], loc[1]) if loc[2] else prev
                continue
            prev = (loc[0], loc[1])
            blk = block(loc[0]); end = nxt[(loc[0], loc[1])]
            yield k + (blk[loc[1]:end if end is not None else len(blk)].decode('utf-8', 'replace'),)

def sword(moddir):
    """{book: {ch: {v: text}}}; chapter (v 0) and book (ch 0) introductions join the first verse."""
    out = {}; pending = {}
    for b, ch, v, raw in sword_raw(moddir):
        text = clean(raw)
        if not text:
            continue
        if v == 0:                                           # book or chapter introduction
            pending.setdefault(b, []).append(text); continue
        if pending.get(b):
            text = ' '.join(pending.pop(b) + [text])
        out.setdefault(b, {}).setdefault(str(ch), {})[str(v)] = text
    return out

def scofield_tidy(t):
    """The module's link furniture: (See Scofield " Matthew 6:33 ") and an introduction's chapter link."""
    t = re.sub(r'\bRead first chapter of (?:[1-3] )?[A-Z][a-z]+(?: of [A-Z][a-z]+)?\s*', '', t)
    t = re.sub(r'\(\s*See Scofield\s*"\s*([^"]*?)\s*"\s*\)', r'(See note on \1)', t)
    t = re.sub(r'\b(?:See )?Scofield\s*"\s*([^"]*?)\s*"', r'See note on \1', t)
    t = re.sub(r'\bSee Scofield\s*"?\s*(?=(?:[1-3] ?)?[A-Z][a-z]+ \d)', 'See note on ', t)
    # the module compiler's own insertions: his topic links and running headers are not Scofield's
    t = re.sub(r'SCOFIELD\'S "GAP" THEORY!\s*', '', t)
    t = re.sub(r'(?:For )?(?:Another Point of View|(?:Additional|Other) Factors(?: to Consider)?):?\s*'
               r'See Topic \d+(?:\s*\([^)]*\))?\s*', '', t)
    t = re.sub(r'SCOFIELD REFERENCE NOTES \(Old Scofield 1917 Edition\)\s*', '', t)
    t = re.sub(r'(?:^|(?<=\s))\d\s*\{([^\]}]*)[\]}]', r'\1', t)
    t = re.sub(r'\(\s+', '(', t); t = re.sub(r'\s+([),.;])', r'\1', t)
    return re.sub(r'\s+', ' ', t).strip()

def mysword(path, tidy=None, intro_first=False):
    """{book: {ch: {v: text}}} from a MySword commentary (.cmt.mybible, SQLite): books numbered 1-66,
    chapter 0 the book's introduction, verse 0 a chapter's; both join the first verse, as in sword().
    A range (fromverse-toverse) stands at its first verse. With intro_first an introduction stands at
    verse 1 even where the module has no note there (Scofield's first note on the Psalms is at 2:6)."""
    import sqlite3
    db = sqlite3.connect('file:' + os.path.abspath(path).replace('\\', '/') + '?mode=ro', uri=True)
    order = OT + NT
    out = {}; pending = {}
    rows = db.execute('select book, chapter, fromverse, data from commentary order by book, chapter, fromverse, id')
    for bn, ch, v, raw in rows:
        if not 1 <= bn <= len(order) or not raw:
            continue
        b = order[bn - 1]
        raw = re.sub(r'&lt;/?[A-Za-z][^&<>]*?&gt;', ' ', raw).replace('&lt;Ver.', 'Ver.')   # markup escaped as text
        text = clean(raw)
        if tidy:
            text = tidy(text)
        if not text:
            continue
        if intro_first:
            ch, v = ch or 1, v or 1
        if not ch or not v:
            pending.setdefault(b, []).append(text); continue
        if pending.get(b):
            text = ' '.join(pending.pop(b) + [text])
        d = out.setdefault(b, {}).setdefault(str(ch), {})
        d[str(v)] = (d.get(str(v), '') + ' ' + text).strip()
    return out

def tdavid(moddir):
    """Spurgeon's own words from The Treasury of David: each psalm's overview, title and division notes and
    its EXPOSITION, split at the bold "Verse N." headings. The EXPLANATORY NOTES AND QUAINT SAYINGS (other
    writers, each signed), HINTS TO THE VILLAGE PREACHER and the WORKS UPON lists are not Spurgeon's and
    are left out."""
    chapters = {}
    for b, ch, v, raw in sword_raw(moddir):
        if b == 'psalms' and ch:
            chapters.setdefault(ch, []).append(raw)
    out = {}
    for ch, parts in chapters.items():
        s = ' '.join(parts)
        pieces = re.split(r'(<title\b[^>]*>.*?</title>)', s, flags=re.S)
        keep = False; pending = []; cur = None; verses = {}
        for piece in pieces:
            m = re.match(r'<title\b[^>]*>(.*?)</title>', piece, re.S)
            if m:
                head = clean(m.group(1)).upper()
                # everything is Spurgeon's except the anthology, the preaching hints, the book lists and the
                # occasional borrowed translation (Psalm 68's exposition runs on under its own hymn heading)
                keep = not re.search(r'EXPLANATORY NOTES|QUAINT SAYINGS|HINTS TO|WORKS? UPON|TRANSLATION', head)
                cur = None
                continue
            if not keep:
                continue
            for seg in re.split(r'(<hi type="bold">\s*(?:Verses?|Vers?\.)\s*\d[^<]{0,20}</hi>)', piece):
                mv = re.match(r'<hi type="bold">\s*(?:Verses?|Vers?\.)\s*(\d+)', seg)
                if mv:
                    cur = str(int(mv.group(1)))
                    if pending:
                        verses[cur] = (verses.get(cur, '') + ' ' + ' '.join(pending)).strip(); pending = []
                    verses[cur] = (verses.get(cur, '') + ' ' + clean(seg)).strip()
                    continue
                t = clean(seg)
                if not t:
                    continue
                if cur:
                    verses[cur] = (verses.get(cur, '') + ' ' + t).strip()
                else:
                    pending.append(t)
        if pending:                                  # an exposition with no verse headings
            first = min(verses, key=int) if verses else '1'
            verses[first] = (' '.join(pending) + ' ' + verses.get(first, '')).strip()
        out[str(ch)] = verses
    return {'psalms': out}

# ── CCEL ThML ───────────────────────────────────────────────────────────────
SKIP_TITLE = re.compile(r'translation|index|words and phrases|prayer|lecture|preface|facsimile|dedicat|^back', re.I)

def ccel(files, wanted):
    """{book: {ch: {v: text}}} from <scripCom> markers. Kept: text after a marker inside commentary
    divisions, and a book's Argument (joins the next marker). Dropped: title pages, prefaces, dedications,
    lecture headings, prayers, Calvin's appended translation, indexes, footnotes."""
    out = {}
    for f in sorted(files):
        s = open(f, encoding='utf-8').read()
        s = re.sub(r'<note\b.*?</note>', ' ', s, flags=re.S)
        tok = re.compile(r'<div(\d)\b([^>]*)>|<scripCom\b([^>]*)/>')
        stack = []                     # (level, mode) mode: 'skip' | 'intro' | 'text'
        cur = None; pending = []; pos = 0
        def mode():
            return stack[-1][1] if stack else 'text'
        def take(raw):
            t = clean(raw)
            if not t:
                return
            if mode() == 'skip':
                return
            if mode() == 'intro':
                pending.append(t); return
            if cur:
                d = out.setdefault(cur[0], {}).setdefault(cur[1], {})
                d[cur[2]] = (d.get(cur[2], '') + ' ' + t).strip()
        for m in tok.finditer(s):
            take(s[pos:m.start()]); pos = m.end()
            if m.group(1):
                lvl = int(m.group(1)); attrs = m.group(2)
                title = (re.search(r'title="([^"]*)"', attrs) or [None, ''])[1].strip()
                while stack and stack[-1][0] >= lvl:
                    stack.pop()
                parent = mode()
                head = clean(s[m.end():m.end() + 600])[:300].upper()
                if SKIP_TITLE.search(title) or parent == 'skip':
                    md = 'skip'
                elif title.lower() == 'front':
                    md = 'intro' if 'ARGUMENT' in head else 'skip'
                else:
                    md = 'text'
                if md == 'text' and re.match(r'(chapter|book|psalm|scripture)', title, re.I):
                    cur = None                 # a new section: its heading waits for the next marker
                stack.append((lvl, md))
            else:
                p = re.search(r'parsed="\|([^|]*)\|(\d+)\|(\d+)\|', m.group(3))
                book = CCEL_BOOKS.get(p.group(1)) if p else None
                if not book or book not in wanted:
                    cur = None; continue
                ch, v = p.group(2), p.group(3)
                cur = (book, ch, v if v != '0' else '1')
                if pending:
                    d = out.setdefault(book, {}).setdefault(ch, {})
                    d[cur[2]] = (' '.join(pending) + ' ' + d.get(cur[2], '')).strip()
                    pending.clear()
        take(s[pos:])
    return out

# ── library (the Fathers) ───────────────────────────────────────────────────
def _book_names():
    books = json.load(open(os.path.join(ROOT, 'data/bible/books.json'), encoding='utf-8'))
    books = books if isinstance(books, list) else books.get('books', [])
    names = {}
    for b in books:
        for n in [b['name']] + list(b.get('abbrevs', [])):
            names[n.lower().rstrip('.')] = b['id']
    names['psalm'] = 'psalms'
    return names

ROMAN = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100}
def _roman(r):
    n = 0
    for a, b in zip(r, r[1:] + ' '):
        n += -ROMAN[a] if ROMAN.get(b, 0) > ROMAN[a] else ROMAN[a]
    return n

def _heading_start(h, names, book):
    """(book, ch, v) from a heading's text: "John 1:1-5", "John i. 1", "Psalm 23", "Revelation 4", or a bare
    "2:21-24" in a work whose book is already known."""
    for m in re.finditer(r'\b([1-3]?\s?[A-Z][a-z]+)\.?\s+(?:(\d+)(?::(\d+))?|([ivxlc]+)\.\s?(\d+))\b', h):
        b = names.get(m.group(1).strip().lower())
        if not b:
            continue
        if m.group(2):
            return (b, int(m.group(2)), int(m.group(3) or 1))
        return (b, _roman(m.group(4)), int(m.group(5)))
    m = re.search(r'(?<![\d:])(\d{1,3}):(\d{1,3})\b', h)
    if book and m:
        return (book, int(m.group(1)), int(m.group(2)))
    return None

PARA = '\ue000'                                          # paragraph start, kept through clean()
STOP = set('the and of to that in he unto a for is not be it his with shall ye i was which they them but have this all as by from are thou thee my me said'.split())

def _words(t):
    return [w for w in re.findall(r"[a-z]+", t.lower()) if w not in STOP]

def _kjv(book):
    return json.load(open(os.path.join(KJV, book + '.json'), encoding='utf-8'))['chapters']

def _quote_verse(quote, kjv, frm, to):
    """The verse in [frm, to) (each (ch, v)) that a quoted lemma gives, or None."""
    q = _words(quote)[:8]                                 # its opening words: a lemma may run into the next verse
    if len(q) < 3:
        return None
    best = None
    c, v = frm
    while (c, v) < to and str(c) in kjv:
        verse = kjv[str(c)].get(str(v))
        if verse is None:
            c, v = c + 1, 1
            continue
        vw = set(_words(verse))
        score = sum(1 for w in q if w in vw) / len(q)
        if score >= 0.75 and (best is None or score > best[0]):
            best = (score, c, v)
        v += 1
    return best and (best[1], best[2])

def library(works):
    """{book: {ch: {v: text}}} from library works. A section's start comes from its heading (a Bible link,
    or "Psalm 23", "John i. 1", "Revelation 4", a bare "2:21" once the book is known). Inside a section the
    verse moves on at: "Ver. 9." before the comment (Chrysostom); "(ver. 4)" after the quoted verse
    (Augustine), the comment starting at that quotation; and a paragraph that opens by quoting a verse
    between the current one and the next section's start (the homilies' lemmas). Verse numbers only move
    forward; a marker back to verses 1-3 near a chapter's end starts the next chapter."""
    names = _book_names()
    out = {}
    pre = re.compile(r'(?<![\w(])(?:Vers?(?:e|es)?|V)\.?\s?(\d+)(?:\s?[-\u2013,]\s?\d+)?\.(?=\s)')
    post = re.compile(r'\((?:ver|verse|verses|vv?)\.?\s?(\d+)(?:\s?[-\u2013,]\s?\d+)?\)', re.I)
    lemma = re.compile(PARA + r'\s*(?:\d+\.\s*)?\u201c([^\u201d]{8,300})')
    italic = re.compile(PARA + r'\s*(?:\d+\.\s*)?([^.\u201c\ue000]{8,250}?) [.,;:]')   # a lemma once in italics
    bare = re.compile(PARA + r'\s*(\d{1,3}):\s?(\d{1,3})\b')                    # "12:22-31. And He said..." (Cyril)
    inline = re.compile(r'(?<![\w:])(\d{1,3})\.\s(?=[A-Z\u201c"])')        # "2. For the law of..." (checked)
    for w in works:
        s = open(os.path.join(ROOT, 'data/library/html', w + '.html'), encoding='utf-8').read()
        s = re.sub(r'<aside\b.*?</aside>|<div class="(?:footnotes?|footer_note)".*?</div>', ' ', s, flags=re.S)
        secs = []
        book = None
        for sec in re.split(r'<h2 class="lib-section__title">', s)[1:]:
            head, _, body = sec.partition('</h2>')
            m = re.search(r'data-ref="([^"]+?) (\d+):(\d+)"', head)
            if m and m.group(1).lower() in names:
                start = (names[m.group(1).lower()], int(m.group(2)), int(m.group(3)))
            else:
                start = _heading_start(html.unescape(re.sub(r'<[^>]+>', '', head)), names, book)
            if start:
                book = start[0]
            secs.append((start, body))
        book = ch = None
        for i, (start, body) in enumerate(secs):
            if start:
                book, ch, v = start
            elif book is None:
                continue                                  # front matter before any passage
            else:
                v = None                                  # a heading without a passage: carry on
            text = clean(re.sub(r'<p\b[^>]*>', '<p>' + PARA, body))
            if not text.replace(PARA, '').strip():
                continue
            kjv = _kjv(book)
            counts = [len(kjv[str(i)]) for i in range(1, len(kjv) + 1)]
            mb = re.match(r'\s*(?:[^.\d]{0,120}\.\s*)?(\d{1,3}):\s?(\d{1,3})\b[^.]{0,40}\.', text.replace(PARA, ''))
            if mb and 0 < int(mb.group(1)) <= len(counts):  # the body names its passage: it outranks the heading
                ch, v = int(mb.group(1)), int(mb.group(2))
            nxt = next((st for st, _ in secs[i + 1:] if st and st[0] == book and (st[1], st[2]) > (ch, v or 0)), None)
            end = (nxt[1], nxt[2] + 1) if nxt else (ch + 2, 1)
            cur_v = v if v is not None else (max((int(x) for x in out.get(book, {}).get(str(ch), {})), default=1))
            cuts = []
            for mm in pre.finditer(text):
                cuts.append((mm.start(), 'n', int(mm.group(1))))
            for mm in post.finditer(text):
                q = text.rfind('“', max(0, mm.start() - 800), mm.start())
                cuts.append((q if q >= 0 else mm.start(), 'n', int(mm.group(1))))
            for mm in lemma.finditer(text):
                cuts.append((mm.start(), 'q', mm.group(1)))
            for mm in italic.finditer(text):
                cuts.append((mm.start(), 'q', mm.group(1)))
            for mm in bare.finditer(text):
                cuts.append((mm.start(), 'r', (int(mm.group(1)), int(mm.group(2)))))
            for mm in inline.finditer(text):
                cuts.append((mm.start(), 'v', (int(mm.group(1)), text[mm.end():mm.end() + 400])))
            cuts.sort(key=lambda c: c[0])
            pieces = []; last = 0; pos_v = cur_v; pos_ch = ch
            for at, kind, n in cuts:
                if at < last:
                    continue
                if kind == 'r':                           # a passage named at a paragraph's start
                    tc, tv = n
                    if (tc, tv) <= (pos_ch, pos_v) or tc > len(counts) or tc > pos_ch + 1:
                        continue
                    pieces.append((pos_ch, pos_v, text[last:at])); last = at
                    pos_ch, pos_v = tc, min(tv, counts[tc - 1])
                    continue
                if kind == 'v':                           # a verse number, if the verse follows it
                    n, after = n
                    if n > pos_v:
                        tc, tv = pos_ch, n
                    elif n <= 3 and pos_v >= counts[pos_ch - 1] - 3 and pos_ch < len(counts):
                        tc, tv = pos_ch + 1, n
                    else:
                        continue
                    verse = kjv.get(str(tc), {}).get(str(tv))
                    if not verse or (tc, tv) >= end:
                        continue
                    vw = set(_words(verse)); aw = _words(after)[:8]
                    if len(aw) < 3 or sum(1 for x in aw if x in vw) / len(aw) < 0.75:
                        continue
                    pieces.append((pos_ch, pos_v, text[last:at])); last = at
                    pos_ch, pos_v = tc, tv
                    continue
                if kind == 'q':
                    hit = _quote_verse(n, kjv, (pos_ch, pos_v + 1), end)
                    if not hit:
                        continue
                    pieces.append((pos_ch, pos_v, text[last:at])); last = at
                    pos_ch, pos_v = hit
                    continue
                pieces.append((pos_ch, pos_v, text[last:at])); last = at
                if n > pos_v:
                    pos_v = n
                elif n < pos_v and n <= 3 and pos_v >= counts[pos_ch - 1] - 3 and pos_ch < len(counts):
                    pos_ch, pos_v = pos_ch + 1, n
            pieces.append((pos_ch, pos_v, text[last:]))
            ch = pos_ch
            for c, vv, t in pieces:
                t = re.sub(r'\s+', ' ', t.replace(PARA, ' ')).strip()
                if not t:
                    continue
                vv = min(vv, counts[c - 1])
                d = out.setdefault(book, {}).setdefault(str(c), {})
                d[str(vv)] = (d.get(str(vv), '') + ' ' + t).strip()
    return out

# ── a scraped corpus with its page footer cut off ───────────────────────────
def scrape_footer(slug):
    books = json.load(open(os.path.join(ROOT, 'data/bible/books.json'), encoding='utf-8'))
    books = books if isinstance(books, list) else books.get('books', [])
    alt = '|'.join(sorted({re.escape(b['name']) for b in books} | {'Psalm', 'Song of Songs', 'Song of Solomon'},
                          key=len, reverse=True))
    # "... Romans  Rom  7 Romans  Rom Romans  Rom  9 Footnotes: Copyright Statement ... StudyLight ..."
    footer = re.compile(r'(?:\s+(?:' + alt + r')\s+[1-3]?[A-Z][a-z]{1,3}(?:\s+\d+)?){1,3}\s*'
                        r'Footnotes: Copyright Statement.*$', re.S)
    out = {}
    for fp in glob.glob(os.path.join(SRC, slug, '*.json')):
        b = os.path.basename(fp)[:-5]
        for ch, vs in json.load(open(fp, encoding='utf-8')).items():
            for v, es in vs.items():
                t = ' '.join(e['html'] for e in es)
                out.setdefault(b, {}).setdefault(ch, {})[v] = footer.sub('', t).strip()
    return out

# ── merge into the catena ───────────────────────────────────────────────────
KEEP_TAGS = False
def para(voice, text):
    t = html.escape(text, quote=False)
    if KEEP_TAGS:
        t = re.sub(r'&lt;(br|em|/em)&gt;', r'<\1>', t)
    return f'<p><strong>{voice}:</strong> {t}</p>'

def _letters(t):
    return re.sub(r'[^a-z]', '', html.unescape(re.sub(r'<[^>]+>', '', t)).lower())

def merge_chapter(cow_ch, voice, verses, only=None):
    """cow_ch: {key: html}; verses: {v: text}. Returns the new dict and how many keys changed.
    only: openings (letters) of the old source's entries; when given, a paragraph under this voice name
    is replaced only if it came from that source (the Catena Aurea also speaks as "Origen")."""
    keys = sorted((k for k in cow_ch if k.isdigit()), key=int)
    if not keys:
        return cow_ch, 0
    gathered = {}
    for v in sorted(verses, key=int):
        home = max((k for k in keys if int(k) <= int(v)), key=int, default=keys[0])
        gathered.setdefault(home, []).append(verses[v])
    pat = re.compile(r'<p><strong>' + re.escape(voice) + r':</strong>.*?</p>', re.S)
    changed = 0
    new = dict(cow_ch)
    for k in keys:
        old = cow_ch[k] if isinstance(cow_ch[k], str) else ''
        mine = gathered.get(k)
        def ours(mm):
            if only is None:
                return True
            body = _letters(re.sub(r'^<p><strong>[^<]*</strong>', '', mm.group(0)))[:60]
            return any(body.startswith(o) or o.startswith(body) for o in only if o)
        m = next((mm for mm in pat.finditer(old) if ours(mm)), None)
        stripped = pat.sub(lambda mm: '' if ours(mm) else mm.group(0), old)
        if mine:
            p = para(voice, ' '.join(mine))
            if m:                                             # keep the voice where it stood
                at = m.start()
                val = stripped[:at] + p + stripped[at:]
            elif '<p><strong>Matthew Henry:</strong>' in stripped:
                at = stripped.index('<p><strong>Matthew Henry:</strong>')
                val = stripped[:at] + p + stripped[at:]
            else:
                val = stripped + p
        else:
            val = stripped
        if val != old:
            new[k] = val; changed += 1
    return new, changed

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('slug', choices=sorted(VOICES))
    ap.add_argument('--sword', help='folder of the unzipped SWORD module (holds mods.d/)')
    ap.add_argument('--mysword', help='a MySword commentary module (.cmt.mybible)')
    ap.add_argument('--ccel', help='folder of CCEL ThML volumes (*.xml)')
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    cfg = VOICES[a.slug]; voice = cfg['voice']
    if cfg.get('library'):
        data = library(cfg['library'])
    elif cfg.get('reader') == 'fathers':
        data = fathers(voice, sorted(cfg['books']))
        global KEEP_TAGS; KEEP_TAGS = True        # its text marks the verse in <em> and breaks lines with <br>
    elif cfg.get('reader') == 'scrape-footer':
        data = scrape_footer(a.slug)
    elif cfg.get('reader') == 'mysword':
        data = mysword(a.mysword, cfg.get('tidy'), cfg.get('intro_first', False))
        if a.slug == 'scofield':
            from scofield_corrections import correct
            data = correct(data)
    else:
        data = (tdavid if cfg.get('reader') == 'tdavid' else sword)(a.sword) if a.sword else {}
    if cfg.get('books'):
        data = {b: v for b, v in data.items() if b in cfg['books']}
    if a.ccel and cfg['ccel_books']:
        extra = ccel(glob.glob(os.path.join(a.ccel, '*.xml')), cfg['ccel_books'])
        for b in cfg['ccel_books']:
            if b in extra:
                data[b] = extra[b]
    total_old = total_new = 0; changed_keys = 0; files = 0
    for b in OT + NT:
        if b not in data:
            continue
        sp = os.path.join(SRC, a.slug, b + '.json')
        old = json.load(open(sp, encoding='utf-8')) if os.path.exists(sp) else {}
        oldsize = len(json.dumps(old, ensure_ascii=False))
        src = {ch: {v: [{'f': voice, 'html': t}] for v, t in sorted(vs.items(), key=lambda x: int(x[0]))}
               for ch, vs in sorted(data[b].items(), key=lambda x: int(x[0]))}
        if cfg.get('library'):                    # a chapter the new reading misses keeps its old excerpt
            kept = {ch: old[ch] for ch in old if ch not in src}
            if kept:
                print(f'  {b}: keeping old excerpts for chapters {sorted(kept, key=int)}')
                src = dict(sorted({**src, **kept}.items(), key=lambda x: int(x[0])))
        newsize = len(json.dumps(src, ensure_ascii=False))
        total_old += oldsize; total_new += newsize
        nch = len(kjv_counts(b))
        print(f'{b:15s} chapters {len(src):3d}/{nch:<3d} {oldsize/1000:8.0f}k -> {newsize/1000:8.0f}k chars')
        if a.write:
            os.makedirs(os.path.dirname(sp), exist_ok=True)
            with open(sp, 'w', encoding='utf-8', newline='\n') as fh:
                json.dump(src, fh, ensure_ascii=False, separators=(',', ':'))
        for ch in set(data[b]):
            vs = data[b].get(ch, {})
            cp = os.path.join(COW, b, f'{ch}.json')
            if not os.path.exists(cp):
                continue
            cow_ch = json.load(open(cp, encoding='utf-8'))
            only = None
            if cfg.get('library'):
                only = {_letters(e['html'])[:60] for es in (old.get(ch) or {}).values() for e in es}
            new, n = merge_chapter(cow_ch, voice, vs, only)
            if n:
                # Keep the catena's stored reference links (plan docs/plans/refs-and-concepts.md, B3): link the
                # re-imported text the same way scripts/link-refs.py linked the rest.
                new = {k: _link_refs().link_html(v) if isinstance(v, str) else v for k, v in new.items()}
                changed_keys += n; files += 1
                if a.write:
                    with open(cp, 'w', encoding='utf-8', newline='\n') as fh:
                        json.dump(new, fh, ensure_ascii=False)
    print(f'\n{voice}: sources {total_old/1e6:.1f}M -> {total_new/1e6:.1f}M chars; catena: {changed_keys} verse keys '
          f'in {files} chapter files {"rewritten" if a.write else "would change"}')

_LR = None
def _link_refs():
    """scripts/link-refs.py, loaded once (its file name has a hyphen, so it is loaded by path)."""
    global _LR
    if _LR is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location('link_refs', os.path.join(ROOT, 'scripts/link-refs.py'))
        _LR = importlib.util.module_from_spec(spec); spec.loader.exec_module(_LR)
    return _LR


if __name__ == '__main__':
    main()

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
in the catena.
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
}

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

# ── merge into the catena ───────────────────────────────────────────────────
def para(voice, text):
    return f'<p><strong>{voice}:</strong> {html.escape(text, quote=False)}</p>'

def merge_chapter(cow_ch, voice, verses):
    """cow_ch: {key: html}; verses: {v: text}. Returns the new dict and how many keys changed."""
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
        m = pat.search(old)
        stripped = pat.sub('', old)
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
    ap.add_argument('--ccel', help='folder of CCEL ThML volumes (*.xml)')
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    cfg = VOICES[a.slug]; voice = cfg['voice']
    data = (tdavid if cfg.get('reader') == 'tdavid' else sword)(a.sword) if a.sword else {}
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
        newsize = len(json.dumps(src, ensure_ascii=False))
        total_old += oldsize; total_new += newsize
        nch = len(kjv_counts(b))
        print(f'{b:15s} chapters {len(src):3d}/{nch:<3d} {oldsize/1000:8.0f}k -> {newsize/1000:8.0f}k chars')
        if a.write:
            os.makedirs(os.path.dirname(sp), exist_ok=True)
            with open(sp, 'w', encoding='utf-8', newline='\n') as fh:
                json.dump(src, fh, ensure_ascii=False, separators=(',', ':'))
        for ch, vs in data[b].items():
            cp = os.path.join(COW, b, f'{ch}.json')
            if not os.path.exists(cp):
                continue
            cow_ch = json.load(open(cp, encoding='utf-8'))
            new, n = merge_chapter(cow_ch, voice, vs)
            if n:
                changed_keys += n; files += 1
                if a.write:
                    with open(cp, 'w', encoding='utf-8', newline='\n') as fh:
                        json.dump(new, fh, ensure_ascii=False)
    print(f'\n{voice}: sources {total_old/1e6:.1f}M -> {total_new/1e6:.1f}M chars; catena: {changed_keys} verse keys '
          f'in {files} chapter files {"rewritten" if a.write else "would change"}')

if __name__ == '__main__':
    main()

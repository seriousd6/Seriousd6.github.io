#!/usr/bin/env python3
"""
link-ere-scripture.py: link the Scripture citations in Hastings' Encyclopaedia of Religion and Ethics.

ERE prints citations with short book names and the verse as a superscript: "Lv 19^18". The archive.org OCR
loses the superscript, so the verse runs into the chapter: "Lv 1918". This script reads each citation as
chapter and verse by trying every split of the digits against the real chapter and verse counts (KJV
versification, which ERE follows). A citation is linked only when exactly one split fits:
"Lv 1918" can only be 19:18, and "Ps 1191" can only be 119:1. A number that could be a chapter
alone ("Gn 12", "Ps 145") or a chapter and verse (1:2, 14:5) is left as it is; ERE writes the names
without a full stop, so "Rev. 1903" (a journal) is not read as Revelation, as are OCR-damaged numbers ("Mt 5%").

    python scripts/link-ere-scripture.py            # report what would change
    python scripts/link-ere-scripture.py --write    # rewrite data/encyclopedia/ere/s/*.json.gz

Links use the same markup as the NSH and JE text: <a class="ref" data-ref="Leviticus 19:18">Lv 1918</a>.
Running it again changes nothing: text already inside a link is skipped.
"""
import argparse, gzip, io, json, os, re, sys, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ERE = os.path.join(ROOT, 'data/encyclopedia/ere/s')
KJV = os.path.join(ROOT, 'data/bible/KJV')

# ERE's book names (Hastings' house style), mapped to the reference names the site's ref links use.
BOOKS = {
    'Gn': 'Genesis', 'Ex': 'Exodus', 'Lv': 'Leviticus', 'Nu': 'Numbers', 'Dt': 'Deuteronomy',
    'Jos': 'Joshua', 'Jg': 'Judges', 'Ru': 'Ruth', '1 S': '1 Samuel', '2 S': '2 Samuel',
    '1 K': '1 Kings', '2 K': '2 Kings', '1 Ch': '1 Chronicles', '2 Ch': '2 Chronicles', 'Ezr': 'Ezra',
    'Neh': 'Nehemiah', 'Est': 'Esther', 'Job': 'Job', 'Ps': 'Psalm', 'Pr': 'Proverbs',
    'Ec': 'Ecclesiastes', 'Ca': 'Song of Solomon', 'Is': 'Isaiah', 'Jer': 'Jeremiah', 'La': 'Lamentations',
    'Ezk': 'Ezekiel', 'Dn': 'Daniel', 'Hos': 'Hosea', 'Jl': 'Joel', 'Am': 'Amos', 'Ob': 'Obadiah',
    'Jon': 'Jonah', 'Mic': 'Micah', 'Nah': 'Nahum', 'Hab': 'Habakkuk', 'Zeph': 'Zephaniah', 'Hag': 'Haggai',
    'Zec': 'Zechariah', 'Mal': 'Malachi', 'Mt': 'Matthew', 'Mk': 'Mark', 'Lk': 'Luke', 'Jn': 'John',
    'Ac': 'Acts', 'Ro': 'Romans', '1 Co': '1 Corinthians', '2 Co': '2 Corinthians', 'Gal': 'Galatians',
    'Eph': 'Ephesians', 'Ph': 'Philippians', 'Col': 'Colossians', '1 Th': '1 Thessalonians',
    '2 Th': '2 Thessalonians', '1 Ti': '1 Timothy', '2 Ti': '2 Timothy', 'Tit': 'Titus', 'Philem': 'Philemon',
    'He': 'Hebrews', 'Ja': 'James', '1 P': '1 Peter', '2 P': '2 Peter', '1 Jn': '1 John', '2 Jn': '2 John',
    '3 Jn': '3 John', 'Jude': 'Jude', 'Rev': 'Revelation',
}
FILE = {'Psalm': 'psalms', 'Song of Solomon': 'songofsolomon'}
NAMES = sorted(BOOKS, key=len, reverse=True)
CITE = re.compile(r'(?<![\w.])(' + '|'.join(re.escape(n).replace(r'\ ', r'\s') for n in NAMES) +
                  r')\s(\d{2,5})(?![\w%°”’\'"])')
_counts = {}


def counts(name):
    """{chapter: number of verses} for a book, from the KJV text."""
    if name not in _counts:
        f = os.path.join(KJV, FILE.get(name, name.lower().replace(' ', '')) + '.json')
        ch = json.load(open(f, encoding='utf-8'))['chapters']
        _counts[name] = {int(c): len([v for v in vs if v.isdigit()]) for c, vs in ch.items()}
    return _counts[name]


def read(name, digits):
    """The one chapter:verse the digits can mean in this book, or None."""
    cs = counts(name)
    if len(cs) == 1:                                   # one-chapter books cite the verse alone
        v = int(digits)
        return (1, v) if 0 < v <= cs[1] else None
    fits = []
    for i in range(1, len(digits)):
        c, v = digits[:i], digits[i:]
        if c.startswith('0') or v.startswith('0'):
            continue
        c, v = int(c), int(v)
        if c in cs and 0 < v <= cs[c]:
            fits.append((c, v))
    if int(digits) in cs:                              # "Gn 12" or "Ps 145" may be the chapter alone
        return None
    return fits[0] if len(fits) == 1 else None


def link_text(t, tally):
    def one(m):
        abbr = re.sub(r'\s+', ' ', m.group(1))
        name = BOOKS[abbr]
        # 'Jon' is also the OCR of Euripides' *Ion* ("Jon 23"); Jonah citations carry three digits or more
        cv = None if abbr == 'Jon' and len(m.group(2)) < 3 else read(name, m.group(2))
        if not cv:
            tally['left'] += 1
            return m.group(0)
        tally['linked'] += 1
        return f'<a class="ref" data-ref="{name} {cv[0]}:{cv[1]}">{m.group(0)}</a>'
    return CITE.sub(one, t)


def link_html(h, tally):
    """Link citations in the text between tags, never inside a tag or an existing link."""
    out, depth = [], 0
    for part in re.split(r'(<[^>]+>)', h):
        if part.startswith('<'):
            if re.match(r'<a\b', part):
                depth += 1
            elif part.startswith('</a'):
                depth = max(0, depth - 1)
            out.append(part)
        else:
            out.append(part if depth else link_text(part, tally))
    return ''.join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    tally = collections.Counter(); changed = 0; samples = []
    for f in sorted(os.listdir(ERE), key=lambda x: int(x.split('.')[0])):
        p = os.path.join(ERE, f)
        shard = json.loads(gzip.decompress(open(p, 'rb').read()))
        dirty = False
        for k, h in shard.items():
            before = tally['linked']
            new = link_html(h, tally)
            if new != h:
                shard[k] = new; dirty = True
                if len(samples) < 12 and tally['linked'] > before:
                    m = re.search(r'<a class="ref" data-ref="[^"]+">[^<]+</a>', new)
                    samples.append(f'{k}: {m.group(0)}')
        if dirty:
            changed += 1
            if a.write:
                raw = json.dumps(shard, ensure_ascii=False, separators=(',', ':')).encode('utf8')
                buf = io.BytesIO()
                with gzip.GzipFile(fileobj=buf, mode='wb', compresslevel=9, mtime=0) as g:
                    g.write(raw)
                open(p, 'wb').write(buf.getvalue())
    print('\n'.join(samples))
    print(f"\nlinked {tally['linked']} citations, left {tally['left']} that could be read more than one way "
          f"or not at all; {changed} shards {'rewritten' if a.write else 'would change'}")


if __name__ == '__main__':
    main()

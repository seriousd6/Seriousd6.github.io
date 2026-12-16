#!/usr/bin/env python3
"""Builds the Hebrew, Aramaic and Greek Bible as a version of its own: data/bible/HEB-GRK/<book>.json.

The words are those of data/interlinear (the BSB Translation Tables: Westminster Leningrad Codex for the
Old Testament, the Nestle 1904 base for the New), so every word a reader taps has its form and parsing.
Two things are missing from that source and come from public-domain texts:
  - Greek punctuation, from Nestle 1904:
      https://github.com/biblicalhumanities/Nestle1904  ->  morph/Nestle1904.csv   (CC0)
  - the 16 New Testament verses that the source leaves out (John 5:4 and others), from the Textus
    Receptus, printed in double brackets:
      https://ebible.org/find/details.php?id=grctr  ->  grctr_vpl.zip, grctr_vpl.txt   (public domain)
Nehemiah 7:68 is not in the Leningrad Codex; it stays a dash in double brackets.

Run    python scripts/build-original-bible.py Nestle1904.csv grctr_vpl.txt --write     (without --write it only reports)

Writes {version, book, bookId, chapters: {ch: {v: text}}, aramaic: {ch: "4b-49"}}, and the words of Jesus as
character places in data/red-letter/HEB-GRK.json, carried over word by word from the BSB's.
CHANGE? cleanOriginalWord() in assets/js/core.js cleans a word's "w" exactly as clean() does here and then looks for it in
  the verse, in order. Change both together. scripts/validate-data.py checks that every word is found.
"""
import difflib
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA, WRITE = ROOT / 'data', '--write' in sys.argv
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
OUT = DATA / 'bible' / 'HEB-GRK'
NESTLE = ('Matt Mark Luke John Acts Rom 1Cor 2Cor Gal Eph Phil Col 1Thess 2Thess 1Tim 2Tim Titus Phlm Heb Jas '
          '1Pet 2Pet 1John 2John 3John Jude Rev').split()
RECEIVED = 'MAT MAR LUK JOH ACT ROM'.split()
APART = ('\u1f45\u00a6', '\u1f4d\u00a6', '\u03ba\u03ac\u03c4\u03c9\u00a6', '\u1f00\u03b3\u03b1\u03b8\u1f78\u03bd\u00a6')     # ὅ τι, κάτω κύψας, ἀγαθὸν ποιῆσαι


def clean(w):
    """The word as it is read: without the source's section letters and join marks."""
    w = re.sub('(?: |([\u05c3\u05c6]) ?)[\u05e4\u05e1]$', lambda m: m.group(1) or '', w)      # section marks pe and samekh
    if unicodedata.normalize('NFC', w).startswith(APART):
        w = w.replace('¦', ' ')
    w = re.sub('¦(.)', lambda m: m.group(1).lower(), w)                  # Μή¦Ποτε -> Μήποτε
    return w.replace('‿', '')


def bare(w):
    return ''.join(c for c in unicodedata.normalize('NFD', w.lower()) if c.isalpha()).replace('ς', 'σ')


def marks(word):
    """Punctuation before and after a Nestle word. An apostrophe of elision belongs to the word."""
    m = re.match(r'^([^\ẁ-ͯ]*)(.*?)([^\ẁ-ͯ’᾽ʼ\']*)$', word)
    return m.group(1), unicodedata.normalize('NFC', m.group(3))     # the Greek question mark becomes ";"


def greek(tokens, nestle):
    words = [clean(t['w']) for t in tokens]
    out, matched = [['', w, ''] for w in words], 0
    m = difflib.SequenceMatcher(None, [bare(w) for w in words], [bare(w) for w in nestle], autojunk=False)
    for tag, a, b, c, d in m.get_opcodes():
        if tag == 'equal' or (tag == 'replace' and b - a == d - c):
            for i in range(b - a):
                before, after = marks(nestle[c + i])
                out[a + i][0], out[a + i][2] = before, after
                matched += 1
        elif d > c and a > 0 and not out[b - 1][2]:
            out[b - 1][2] = marks(nestle[d - 1])[1]          # what closed the differing words still closes them
    for i, t in enumerate(tokens):
        if t['w'].endswith('‿') and i + 1 < len(tokens):
            out[i][2] = ''
    text = ' '.join(''.join(x) for x in out)
    return text, matched


def hebrew(tokens):
    text = ''
    for t in tokens:
        w = clean(t['w'])
        text += ('' if not text or text.endswith('־') else ' ') + w
    return text


def aramaic(verses):
    """{"4": "4b-49"}-style ranges for one chapter, from the words marked as Aramaic."""
    marked = []
    for v in sorted(verses, key=int):
        flags = [bool(t.get('a')) for t in verses[v] if t.get('w')]
        if any(flags):
            marked.append((int(v), '' if all(flags) else 'b' if not flags[0] else 'a'))
    runs = []
    for v, part in marked:
        if runs and runs[-1][1] == v - 1 and part != 'b':
            runs[-1][1], runs[-1][3] = v, part
        else:
            runs.append([v, v, part, part])
    return ', '.join(f'{a}{p}' if a == b else f'{a}{p}–{b}{q}' for a, b, p, q in runs)


def red(tokens, text, places, spans):
    """Where the words of Jesus stand in the Greek, from where they stand in the BSB: 1, [[start, end], ...] or None."""
    if spans == 1:
        return 1
    flags, pos, where = [], 0, []
    for t, p in zip(tokens, places):
        w = clean(t['w'])
        at = text.index(w, pos)
        pos = at + len(w)
        where.append((at, pos))
        flags.append(None if not p else any(p[0] < b and p[0] + p[1] > a for a, b in spans))
    for order in (range(len(flags)), reversed(range(len(flags)))):       # an untranslated word goes with the one before it
        prev = None
        for i in order:
            flags[i] = prev if flags[i] is None else flags[i]
            prev = flags[i]
    out = []
    for i, (a, b) in enumerate(where):
        if flags[i]:
            if i and flags[i - 1] and out:
                out[-1][1] = b
            else:
                out.append([a, b])
    for s in out:                                                         # take in the punctuation that follows
        while s[1] < len(text) and text[s[1]] in '.,;\u00b7\u0387':
            s[1] += 1
    return (1 if out == [[0, len(text)]] else out) or None


def main():
    if len(ARGS) != 2:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding='utf-8')
    books = json.loads((DATA / 'bible/books.json').read_text(encoding='utf-8'))
    nt = [b['id'] for b in books][39:]
    nestle = {}
    with open(ARGS[0], encoding='utf-8-sig') as f:
        next(f)
        for line in f:
            ref, word = line.split('\t')[:2]
            book, cv = ref.rsplit(' ', 1)
            nestle.setdefault((nt[NESTLE.index(book)], *cv.split(':')), []).append(word.strip())
    received = {}
    for line in pathlib.Path(ARGS[1]).read_text(encoding='utf-8-sig').splitlines():
        m = re.match(r'(\w{3}) (\d+):(\d+) (.*)', line)
        if m and m.group(1) in RECEIVED:
            received[nt[RECEIVED.index(m.group(1))], m.group(2), m.group(3)] = m.group(4).strip()
    filled, total, hit, loose = [], 0, 0, []
    bsb_red, all_red = json.loads((DATA / 'red-letter/BSB.json').read_text(encoding='utf-8')), {}
    for b in books:
        bid = b['id']
        words = json.loads((DATA / f'interlinear/{bid}.json').read_text(encoding='utf-8'))
        chapters, aram = {}, {}
        align = json.loads((DATA / f'interlinear/align/{bid}.json').read_text(encoding='utf-8'))
        for ch, verses in words.items():
            chapters[ch] = {}
            for v, tokens in verses.items():
                have = [t for t in tokens if t.get('w')]
                if not have:
                    text = received.get((bid, ch, v))
                    filled.append(f'{bid} {ch}:{v}' + ('' if text else ' NO TEXT'))
                    chapters[ch][v] = f'⟦{unicodedata.normalize("NFC", text.strip())}⟧' if text else '⟦—⟧'
                elif bid in nt:
                    text, n = greek(have, nestle.get((bid, ch, v), []))
                    chapters[ch][v] = text
                    total, hit = total + len(have), hit + n
                    spans = bsb_red.get(bid, {}).get(ch, {}).get(v)
                    places = align.get(ch, {}).get(v, {}).get('BSB') or [None] * len(tokens)
                    if spans:
                        got = red(have, text, [p for p, t in zip(places, tokens) if t.get('w')], spans)
                        if got:
                            all_red.setdefault(bid, {}).setdefault(ch, {})[v] = got
                    if not re.search('[.,;··;:!—]\\W*$', text):
                        loose.append(f'{bid} {ch}:{v}')
                else:
                    chapters[ch][v] = hebrew(have)
            if any(t.get('a') for ts in verses.values() for t in ts):
                aram[ch] = aramaic(verses)
        data = {'version': 'HEB-GRK', 'book': b['name'], 'bookId': bid, 'chapters': chapters}
        if aram:
            data['aramaic'] = aram
            print(f'Aramaic in {bid}: {aram}')
        if WRITE:
            OUT.mkdir(parents=True, exist_ok=True)
            (OUT / f'{bid}.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8', newline='\n')
    if WRITE:
        (DATA / 'red-letter/HEB-GRK.json').write_text(json.dumps(all_red, separators=(',', ':')), encoding='utf-8', newline='\n')
    n = [sum(len(v) for c in r.values() for v in c.values()) for r in (bsb_red, all_red)]
    print(f'Verses with words of Jesus: {n[1]} (BSB {n[0]})')
    print(f'{len(filled)} verses not in the source: {filled}')
    print(f'Greek words matched to Nestle 1904: {hit} of {total}')
    print(f'{len(loose)} Greek verses end without punctuation: {loose[:40]}')
    print('written' if WRITE else 'nothing written (add --write)')


if __name__ == '__main__':
    main()

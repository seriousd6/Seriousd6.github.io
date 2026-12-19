#!/usr/bin/env python3
"""Build data/red-letter/<VERSION>.json: the words of Jesus, phrase by phrase.

Source: the \\wj ... \\wj* (words of Jesus) markup in two public-domain USFM editions from eBible.org:
  World English Bible  https://ebible.org/Scriptures/engwebp_usfm.zip
  King James Version   https://ebible.org/Scriptures/eng-kjv2006_usfm.zip

WEB and KJV take their marking straight from those files. BSB, MSB and LSV have no such markup, so each
verse is aligned word by word with the WEB and every quotation in it (a stretch between quotation marks)
is red when most of its aligned words are red there. ASV has no quotation marks; it is aligned with the KJV.

Output: {book: {chapter: {verse: 1 | [[start, end], ...]}}}; 1 = the whole verse, otherwise character
offsets into that version's verse text. data/red-letter.json keeps whole-verse ranges: `god` as before,
and `jesus` as the fallback for a version with no file here (verses where Jesus speaks most of the words).

Usage: python scripts/build-red-letter.py <folder holding the two zips> [--write]
"""
import difflib, json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NT = {'matthew': 'MAT', 'mark': 'MRK', 'luke': 'LUK', 'john': 'JHN', 'acts': 'ACT', 'romans': 'ROM',
      '1corinthians': '1CO', '2corinthians': '2CO', 'galatians': 'GAL', 'ephesians': 'EPH',
      'philippians': 'PHP', 'colossians': 'COL', '1thessalonians': '1TH', '2thessalonians': '2TH',
      '1timothy': '1TI', '2timothy': '2TI', 'titus': 'TIT', 'philemon': 'PHM', 'hebrews': 'HEB',
      'james': 'JAS', '1peter': '1PE', '2peter': '2PE', '1john': '1JN', '2john': '2JN', '3john': '3JN',
      'jude': 'JUD', 'revelation': 'REV'}
GUIDE = {'WEB': 'WEB', 'BSB': 'WEB', 'MSB': 'WEB', 'LSV': 'WEB', 'KJV': 'KJV', 'ASV': 'KJV'}
ZIPS = {'WEB': 'engwebp_usfm.zip', 'KJV': 'eng-kjv2006_usfm.zip'}
WORD = re.compile(r"[A-Za-z]+(?:[’'][A-Za-z]+)*")


def load(p):
    return json.loads((ROOT / p).read_text(encoding='utf-8'))


def parse_usfm(text):
    """{(ch, v): [(word, red), ...]}"""
    text = re.sub(r'\\(f|x|fe)\s.*?\\\1\*', ' ', text, flags=re.S)
    text = re.sub(r'\|[^\\]*(?=\\\+?w\*)', '', text)          # word attributes
    text = re.sub(r'\\(s\d?|d|r|ms\d?|mt\d?|toc\d|h|id|ide|cl|cp|rem|sp|qa)\b[^\n]*', ' ', text)
    out, ch, v, red = {}, 0, 0, False
    for m in re.finditer(r'\\c\s+(\d+)|\\v\s+(\d+)\S*|(\\wj\*)|(\\wj\b)|\\\+?[a-z]+\d?\*?|' + WORD.pattern, text):
        if m[1]: ch, v = int(m[1]), 0
        elif m[2]: v = int(m[2])
        elif m[3]: red = False
        elif m[4]: red = True
        elif m[0][0] != '\\' and v: out.setdefault((ch, v), []).append((m[0].lower(), red))
    return out


def flags(words, guide):
    """Red flag per word of `words`, None where the word has no partner in the guide verse."""
    out = [None] * len(words)
    sm = difflib.SequenceMatcher(None, [w for w, *_ in words], [g for g, _ in guide], autojunk=False)
    for a, b, n in sm.get_matching_blocks():
        for i in range(n): out[a + i] = guide[b + i][1]
    return out


def segments(text):
    """Split at every quotation mark. An apostrophe inside or after a word is left alone unless it closes."""
    cuts = {0, len(text)}
    for m in re.finditer(r'[“”‘]|’(?![A-Za-z])', text):
        cuts.add(m.start() if m[0] in '“‘' else m.end())
    c = sorted(cuts)
    return list(zip(c, c[1:]))


def mark(text, guide, quotes):
    words = [(m[0].lower(), m.start(), m.end()) for m in WORD.finditer(text)]
    if not words or not any(r for _, r in guide): return None
    if all(r for _, r in guide): return 1
    fl = flags(words, guide)
    spans = []
    if quotes:
        prev, stack = None, []                                  # a closed quotation returns to what stood before it
        for s, e in segments(text):
            if text[s] in '“‘': stack.append(bool(prev))
            elif s and text[s - 1] in '”’': prev = stack.pop() if stack else False
            votes = [f for (w, a, b), f in zip(words, fl) if s <= a < e and f is not None]
            inside = [1 for (w, a, b) in words if s <= a < e]
            if not inside: continue
            on = (sum(votes) * 2 > len(votes)) if votes else bool(prev)
            prev = on
            if on: spans.append([s, e])
    else:
        known = [(i, f) for i, f in enumerate(fl) if f is not None]
        if not known: return None
        full = [f if f is not None else min(known, key=lambda k: (abs(k[0] - i), k[0]))[1] for i, f in enumerate(fl)]
        for (w, a, b), f in zip(words, full):
            if f and spans and spans[-1][2]: spans[-1][1] = b
            elif f: spans.append([a, b, True])
            elif spans: spans[-1][2] = False
        spans = [[a, b] for a, b, _ in spans]
        for sp in spans:                                        # take in the closing punctuation
            while sp[1] < len(text) and text[sp[1]] in ',.;:?!)”’': sp[1] += 1
    merged = []
    for s, e in spans:
        while s < e and text[s] == ' ': s += 1
        while e > s and text[e - 1] == ' ': e -= 1
        if merged and not WORD.search(text[merged[-1][1]:s]): merged[-1][1] = e
        else: merged.append([s, e])
    if not merged: return None
    if not WORD.search(text[:merged[0][0]]) and len(merged) == 1 and not WORD.search(text[merged[0][1]:]): return 1
    return merged


def main():
    src, write = Path(sys.argv[1]), '--write' in sys.argv
    guides = {}
    for g, z in ZIPS.items():
        with zipfile.ZipFile(src / z) as Z:
            for book, code in NT.items():
                name = next(n for n in Z.namelist() if re.search(r'-' + code + r'\w', n))
                guides[g, book] = parse_usfm(Z.read(name).decode('utf-8-sig'))
    results = {}
    for ver, g in GUIDE.items():
        out, n, part = {}, 0, 0
        for book in NT:
            for ch, vs in load(f'data/bible/{ver}/{book}.json')['chapters'].items():
                for v, t in vs.items():
                    gv = guides[g, book].get((int(ch), int(v)))
                    r = mark(t, gv, ver not in ('KJV', 'ASV')) if gv else None
                    if r:
                        out.setdefault(book, {}).setdefault(ch, {})[v] = r
                        n += 1; part += r != 1
        results[ver] = out
        print(f'{ver}: {n} verses with words of Jesus, {part} of them in part')
    bsb, ranges = results['BSB'], {}
    for book, chs in bsb.items():
        for ch, vs in chs.items():
            t = load(f'data/bible/BSB/{book}.json')['chapters'][ch]
            keep = sorted(int(v) for v, r in vs.items() if r == 1 or sum(e - s for s, e in r) * 2 >= len(t[v]))
            runs = []
            for v in keep:
                if runs and v == runs[-1][1] + 1: runs[-1][1] = v
                else: runs.append([v, v])
            if runs: ranges.setdefault(book, {})[ch] = runs
    old = load('data/red-letter.json')
    if write:
        d = ROOT / 'data/red-letter'; d.mkdir(exist_ok=True)
        for ver, out in results.items():
            (d / f'{ver}.json').write_text(json.dumps(out, separators=(',', ':')), encoding='utf-8', newline='\n')
        (ROOT / 'data/red-letter.json').write_text(
            json.dumps({'jesus': ranges, 'god': old['god']}, separators=(',', ':')), encoding='utf-8', newline='\n')
    return results, old, guides


if __name__ == '__main__':
    main()

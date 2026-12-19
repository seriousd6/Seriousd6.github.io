#!/usr/bin/env python3
"""Builds the interlinear, word counts and reference lists from the BSB Translation Tables.

The tables tie every word of the Berean Standard Bible to the Greek, Hebrew or Aramaic word behind it,
in the order of the original, with its inflected form and parsing. Public domain:
    https://bereanbible.com/downloads.htm  ->  "BSB Translation Tables - tsv" (bsb_tables.tsv, 85 MB)

Run    python scripts/build-interlinear.py bsb_tables.tsv --write      (without --write it only reports)

Writes
  data/interlinear/<book>.json        {ch: {v: [{s, text, w, t, p}]}} in the order of the original
        s Strong's number ("" for a bare "to him") · text the BSB's words ("–" not translated,
        "…" translated together with a neighbouring word, [ ] supplied) · w the word as written
        · t how it sounds · p parsing code, explained by data/grammar/parsing.json
        · a 1 for an Aramaic word (the source names Aramaic stems as Hebrew ones: its "Qal" is the Peal)
  data/interlinear/align/<book>.json  {ch: {v: {BSB: [[start, length] | null, …], KJV: …, K: [KJV phrase | 0, …]}}}
        where each word stands in each version's verse text, one entry per word above
  data/grammar/parsing.json           {greek: {code: words}, hebrew: {code: words}}
  data/strongs/refs/<code>.json       every verse that has the word, and how often it stands there in all
  data/grammar/author-freq-*.json     uses per 1,000 words by author

Seventeen verses (such as John 5:4) are in our text but not in the tables. They keep the words
of the interlinear that was here before: no form and no parsing.
"""
import collections
import difflib
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA, WRITE = ROOT / 'data', '--write' in sys.argv
VERSIONS = ['BSB', 'MSB', 'LSV', 'WEB', 'KJV', 'ASV']
WORD = re.compile(r"[A-Za-z0-9]+(?:[’'][A-Za-z]+)*")
Counter = collections.Counter

NT_AUTHORS = {'Paul': 'romans 1corinthians 2corinthians galatians ephesians philippians colossians 1thessalonians 2thessalonians 1timothy 2timothy titus philemon',
              'John': 'john 1john 2john 3john revelation', 'Luke': 'luke acts', 'Matthew': 'matthew', 'Mark': 'mark',
              'Peter': '1peter 2peter', 'Hebrews': 'hebrews', 'James': 'james', 'Jude': 'jude'}
OT_AUTHORS = {'Moses': 'genesis exodus leviticus numbers deuteronomy',
              'Historical': 'joshua judges ruth 1samuel 2samuel 1kings 2kings 1chronicles 2chronicles ezra nehemiah esther',
              'Wisdom': 'job psalms proverbs ecclesiastes songofsolomon', 'Major': 'isaiah jeremiah lamentations ezekiel daniel',
              'Minor': 'hosea joel amos obadiah jonah micah nahum habakkuk zephaniah haggai zechariah malachi'}
PEAK_WORDS = 1000        # a rate from a shorter work (Jude) is too jumpy to call anybody's favourite word


def load(path):
    return json.loads((DATA / path).read_text(encoding='utf-8'))


def save(path, data):
    if WRITE:
        (DATA / path).parent.mkdir(parents=True, exist_ok=True)
        (DATA / path).write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8', newline='\n')


BOOKS = load('bible/books.json')
IDS = {b['name']: b['id'] for b in BOOKS}
IDS['Psalm'] = 'psalms'
NAMES = {b['id']: b['name'] for b in BOOKS}


def english(raw):
    text = re.sub(r'\{\s*\}', '', raw).replace('{', '').replace('}', '')
    text = re.sub(r'\s+', ' ', text).strip()
    if text in ('', '-'):
        return '–'
    if text in ('. . .', 'vvv'):
        return '…'
    return text


def read_tables(path):
    """-> {book: {ch: {v: [token with its place in the English]}}}, {language: {code: words}}"""
    books, parsing, where = collections.OrderedDict(), {'greek': {}, 'hebrew': {}}, None
    seen = {'greek': collections.defaultdict(Counter), 'hebrew': collections.defaultdict(Counter)}
    with open(path, encoding='utf-8-sig') as f:
        head = f.readline().rstrip('\r\n').split('\t')
        assert head[:5] == ['Heb Sort', 'Greek Sort', 'BSB Sort', 'Verse', 'Language'] and head[18].strip() == 'BSB version', head
        for line in f:
            r = line.rstrip('\r\n').split('\t')
            if len(r) < 23:
                continue
            if r[12].strip():
                book, cv = r[12].strip().rsplit(' ', 1)
                where = (IDS[book], *cv.split(':'))
            if not r[5].strip():
                continue
            greek = r[4] == 'Greek'
            number = (r[11] if greek else r[10]).strip()
            for code, words in zip(r[8].split('|'), r[9].split('|')):
                if words.strip():
                    seen['greek' if greek else 'hebrew'][code.strip()][words.strip()] += 1
            b, c, v = where
            books.setdefault(b, collections.OrderedDict()).setdefault(c, collections.OrderedDict()).setdefault(v, []).append({
                's': ('G' if greek else 'H') + number if number else '', 'text': english(r[18]), 'w': unicodedata.normalize('NFC', r[5].strip()) if greek else r[5].strip(),
                't': r[7].strip(), 'p': re.sub(r'\s*\|\s*', ' | ', r[8].strip()), **({'a': 1} if r[4] == 'Aramaic' else {}),
                '_o': float(r[1] if greek else r[0]), '_e': float(r[2])})
    for lang, codes in seen.items():
        parsing[lang] = {c: n.most_common(1)[0][0] for c, n in sorted(codes.items())}
    for chapters in books.values():
        for verses in chapters.values():
            for tokens in verses.values():
                tokens.sort(key=lambda t: t['_o'])
    return books, parsing


def words_of(text):
    return [(m[0].lower().replace("'", '’'), m.start(), m.end()) for m in WORD.finditer(text)]


def place(tokens, text):
    """Where each token's English stands in a verse: match the two word lists, then take first to last."""
    mine = []
    for i in sorted(range(len(tokens)), key=lambda i: tokens[i]['_e']):
        mine += [(w, i) for w, _, _ in words_of(re.sub(r'[\[\]]', '', tokens[i]['text']))]
    theirs = words_of(text)
    found = collections.defaultdict(list)
    for a, b, n in difflib.SequenceMatcher(None, [w for w, _ in mine], [w for w, _, _ in theirs], autojunk=False).get_matching_blocks():
        for k in range(n):
            found[mine[a + k][1]].append(theirs[b + k])
    return [[found[i][0][1], found[i][-1][2] - found[i][0][1]] if i in found else None for i in range(len(tokens))]


def carry(tokens, old, spans):
    """Give each new token what the old interlinear knew about the same word: its KJV phrase or its place."""
    out = [None] * len(tokens)
    for code in {t['s'] for t in tokens if t['s']}:
        new = sorted((i for i, t in enumerate(tokens) if t['s'] == code), key=lambda i: tokens[i]['_e'])
        had = [i for i, t in enumerate(old) if t['s'] == code]
        had.sort(key=lambda i: (spans[i] is None, spans[i][0] if spans[i] else 0))
        for a, b in zip(new, had):
            out[a] = b
    return out


books, parsing = read_tables(sys.argv[1])
bible = {v: {b: load(f'bible/{v}/{b}.json')['chapters'] for b in books} for v in VERSIONS}
tally, uses, refs, size = Counter(), collections.defaultdict(Counter), collections.OrderedDict(), Counter()

for book, chapters in books.items():
    old, old_align = load(f'interlinear/{book}.json'), load(f'interlinear/align/{book}.json')
    if any('w' in t for vs in old.values() for ts in vs.values() for t in ts):
        sys.exit('The old interlinear is gone: check out data/interlinear from before this script was first run.')
    align = {}
    for ch, verses in chapters.items():
        for v, tokens in verses.items():
            before, was = old.get(ch, {}).get(v, []), old_align.get(ch, {}).get(v, {})
            row = {}
            for version in VERSIONS:
                text = bible[version][book].get(ch, {}).get(v)
                if not text:
                    continue
                spans = place(tokens, text)
                known = was.get(version) if version in ('KJV', 'ASV', 'WEB') else None
                if known and len(known) == len(before):
                    for i, k in enumerate(carry(tokens, before, known)):
                        if k is not None and known[k]:
                            spans[i] = known[k]
                row[version] = spans
                tally[version] += sum(1 for s, t in zip(spans, tokens) if s and t['text'] not in '–…')
            kjv = was.get('KJV') if len(was.get('KJV') or []) == len(before) else [None] * len(before)
            same = carry(tokens, before, kjv)
            row['K'] = [before[k]['text'] if k is not None and before[k]['text'].lower() != tokens[i]['text'].lower() else 0 for i, k in enumerate(same)]
            align.setdefault(ch, {})[v] = row
            tally['words'] += len(tokens)
            tally['translated'] += sum(t['text'] not in '–…' for t in tokens)
            for t in tokens:
                if t['s']:
                    uses[book][t['s']] += 1
                    here = refs.setdefault(t['s'], [])
                    if not here or here[-1] != (book, ch, v):
                        here.append((book, ch, v))
    plain = {ch: {v: [{k: t[k] for k in ('s', 'text', 'w', 't', 'p')} for t in ts] for v, ts in vs.items()} for ch, vs in chapters.items()}
    for ch, verses in old.items():                       # the verses only the King James text has
        for v, tokens in verses.items():
            if v not in plain.get(ch, {}):
                places = old_align.get(ch, {}).get(v, {}).get('KJV') or [None] * len(tokens)
                order = sorted(range(len(tokens)), key=lambda i: (places[i] is None, places[i][0] if places[i] else 0))
                plain.setdefault(ch, {})[v] = [tokens[i] for i in order]
                align.setdefault(ch, {})[v] = {'KJV': [places[i] for i in order]}
                tally['kept verses'] += 1
    for part in (plain, align):
        for ch in part:
            part[ch] = dict(sorted(part[ch].items(), key=lambda kv: int(kv[0])))
    save(f'interlinear/{book}.json', plain)
    save(f'interlinear/align/{book}.json', align)
save('grammar/parsing.json', parsing)

for code, places in refs.items():
    path = f'strongs/refs/{code.lower()}.json'
    entry = load(path) if (DATA / path).exists() else {}
    if not entry:
        w = load(f"strongs/{'greek' if code[0] == 'G' else 'hebrew'}.json")[code]
        entry = {'code': code, 'lemma': w['lemma'], 'translit': w.get('translit', ''), 'gloss': w.get('gloss', '')}
        tally['new reference files'] += 1
    total = sum(uses[b][code] for b in uses)
    tally['count changed'] += entry.get('count') != total
    entry.update(count=total, refs=[f'{NAMES[b]} {c}:{v}' for b, c, v in places])
    save(path, entry)

for lang, authors, letter in (('greek', NT_AUTHORS, 'G'), ('hebrew', OT_AUTHORS, 'H')):
    totals = {a: sum(sum(uses[b].values()) for b in bs.split()) for a, bs in authors.items()}
    out = {}
    for code in sorted((c for c in refs if c[0] == letter), key=lambda c: int(c[1:])):
        n = {a: sum(uses[b][code] for b in bs.split()) for a, bs in authors.items()}
        if sum(n.values()) < 5:
            continue
        rates = {a: round(1000 * k / totals[a], 4) for a, k in n.items() if k}
        long = {a: r for a, r in rates.items() if totals[a] >= PEAK_WORDS} or rates
        out[code] = {'rates': rates, 'peak': max(long, key=long.get)}
    save(f'grammar/author-freq-{lang}.json', out)
    print(lang, 'author totals', totals, len(out), 'words')
print(dict(tally), 'parsing codes', {k: len(v) for k, v in parsing.items()}, 'codes', len(refs))

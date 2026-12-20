# -*- coding: utf-8 -*-
"""What the Aramaic lessons may say, and how it sounds: every pointed Aramaic form in the Old Testament, with its parsing.

Used by scripts/build-aramaic-lessons.py. The Aramaic chapters are Daniel 2:4b-7:28, Ezra 4:8-6:18 and 7:12-26, and
Jeremiah 10:11; data/interlinear marks each of their words with "a": 1. Nothing here is guessed from memory: forms,
parsings and stress are read from those words only, never from the Hebrew around them.

The spelling, the sound and the prefix rules are the Hebrew ones (scripts/lessons/hebrew_forms.py), which this module
loads and then points at the Aramaic words: Aramaic is written with the same letters and vowel signs. Two Hebrew rules
are taken away, because Aramaic does not have them: the article joined to the front (Aramaic says "the" with an ending,
מַלְכָּא "the king"), and מִן joined to its word, which the Aramaic chapters almost always write apart.

The parsings in data/interlinear name the Aramaic stems with the Hebrew names. STEM gives the Aramaic name of each, and
stem_name() decides the two that depend on the form.
"""
import collections, json, os, re, unicodedata
import hebrew_forms as H

ROOT = H.ROOT
BOOKS = ('daniel', 'ezra', 'jeremiah')

for _r in [r for r in H.RULES if 'Art' in r or r in ('Prep-m', 'Interrog')]: del H.RULES[_r]


def table():
    """form → {(strong, code): count}, Aramaic words only. Also fills H.PAUSE, H.STRESS and H.LONG for them."""
    if H._T is not None: return H._T
    T = collections.defaultdict(collections.Counter)
    plain, votes = set(), collections.defaultdict(collections.Counter)
    for b in BOOKS:
        d = json.load(open(os.path.join(ROOT, 'data', 'interlinear', b + '.json'), encoding='utf-8'))
        for ch in d:
            for v in d[ch]:
                for w in d[ch][v]:
                    if 'w' not in w or not w.get('a'): continue
                    f = H.norm(w['w'])
                    if not f: continue
                    T[f][(w.get('s') or '', w['p'])] += 1
                    if '-Perf-3fs' in w['p'] or '-Perf-3cp' in w['p'] or H.METEG_A.search(unicodedata.normalize('NFD', w['w'])): H.LONG.add(f)
                    st = H.stress_of(w['w'])
                    if st: votes[f][st] += 1
                    if not (set(w['w']) & {'֑', '׃'}): plain.add(f)
    for f in T:
        if f not in plain: H.PAUSE.add(f)
        if votes[f]: H.STRESS[f] = votes[f].most_common(1)[0][0]
    H._T = T
    return T


H.table = table
norm, split, say, letters, prefixed, stress_of, MARKS = H.norm, H.split, H.say, H.letters, H.prefixed, H.stress_of, H.MARKS
PAUSE, STRESS, SHORT_O = H.PAUSE, H.STRESS, H.SHORT_O

# Hebrew stem tag in the data → the Aramaic stem
STEM = {'Qal': 'Peal', 'Nifal': 'Peil', 'Piel': 'Pael', 'Pual': 'Pual', 'Hifil': 'Haphel', 'Hofal': 'Hophal', 'Hitpael': 'Hithpeel'}


def stem_name(tag, form):
    """The Aramaic name of a verb's stem, from the Hebrew tag the data uses and the form itself."""
    a = STEM.get(tag, tag)
    ls = [x for x in letters(norm(form, False))]
    cons = ''.join(c for c, _ in ls)
    if tag == 'Hifil':
        body = re.sub('^[וּלבכד]?', '', cons) if cons[:1] in 'ולבכ' else cons
        first = body[:1]
        if first in 'תינ' and len(body) > 1: first = body[1]                 # after the prefix of "he will", "you will", "we will"
        if first == 'מ' and len(body) > 1: first = body[1]                    # participle, infinitive
        if first == 'א': a = 'Aphel'
        elif first == 'ש': a = 'Shaphel'
    if tag == 'Hitpael':
        # The middle root letter doubled (a dagesh after the prefix and first root letter) is the Hithpaal.
        body = ls
        k = next((i for i, (c, m) in enumerate(body) if c == 'ת' and i <= 3), None)
        if k is not None and k + 2 < len(body) and H.DAG in body[k + 2][1] and body[k + 2][0] not in 'אהחער': a = 'Hithpaal'
    return a


def aramaic_code(code, form):
    """A parsing with the Aramaic stem name: 'V-Hifil-Perf-3ms' → 'V-Haphel-Perf-3ms'."""
    def fix(m): return 'V-' + stem_name(m.group(1), form) + '-'
    return re.sub(r'\bV-([A-Za-z]+)-', fix, code)

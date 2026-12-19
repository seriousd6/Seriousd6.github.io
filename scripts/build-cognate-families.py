#!/usr/bin/env python3
"""Builds the word families shown on the word page, from the derivations in Strong's dictionary.

A word joins the family of the word Strong's says it comes FROM. Notes such as "compare H1288" are
pointers to look at, not derivations, and are ignored (they once put hesed in the family of "bless").
"Perhaps from" and "probably from" are left out too. For a compound such as "from G1537 and G906" the
parent is the main word, not the preposition or particle in front of it.

Reads  data/strongs/{greek,hebrew}.json and data/strongs/refs/ (correct Hebrew pointing)
Writes data/grammar/cognate-families-{greek,hebrew}.json and cognate-index-{greek,hebrew}.json
Run    python scripts/build-cognate-families.py --write     (without --write it only reports)
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
STRONGS, OUT = ROOT / 'data/strongs', ROOT / 'data/grammar'

# Prepositions, negatives and other small words that only open a compound.
PREFIXES = {'G' + n for n in (
    '1 3 260 303 473 575 1223 1417 1418 1519 1537 1722 1909 2095 2596 3326 3361 3756 3844 4012 4253 4314 4862 5228 5259 1487 2532 1161 3588').split()}
CODE = re.compile(r'\b([GH]\d+)\b')


def parent(entry, code, words):
    text = entry.get('deriv') or ''
    while True:                                      # drop bracketed asides, innermost first
        cut = re.sub(r'\([^()]*\)', lambda m: '' if re.search(r'compare|see |perhaps|probably', m[0]) else m[0][1:-1], text)
        if cut == text:
            break
        text = cut
    text = re.split(r'\b(?:compare|see|perhaps|probably|apparently|akin|or else|but)\b', text)[0]
    if 'from' not in text and not re.search(r'\bof\b|\bfor\b', text):
        return None
    codes = [c for c in CODE.findall(text) if c in words and c != code]
    main = [c for c in codes if c not in PREFIXES]
    return (main or [None])[0]


def short(entry):
    """A few words of meaning for the family heading."""
    text = re.sub(r'\[\w+\]\s*|^properly,\s*|^-+', '', entry.get('def') or entry.get('gloss') or '')
    text = re.sub(r'\s*\([^()]*\)', '', text)
    text = re.split(r'[;:]|, i\.e\.|\(|\.\s|\.$', text)[0].strip(' ,')
    if re.match(r'perhaps|compare|see ', text) or text in ('', 'to be'):
        text = re.split(r'[,;(]', entry.get('gloss') or '')[0].strip(' -.')
    return text if len(text) <= 60 else text[:60].rsplit(' ', 1)[0] + '…'


def gloss(entry):
    text = re.sub(r'\[\w+\]\s*', '', re.split(r'\.?\s*\(?Compare ', entry.get('gloss') or '')[0]).strip(' -.') or short(entry)
    return text if len(text) <= 48 else text[:48].rsplit(' ', 1)[0] + '…'


def build(lang):
    words = json.loads((STRONGS / f'{lang}.json').read_text(encoding='utf-8'))
    up = {c: parent(e, c, words) for c, e in words.items()}

    def root(code):
        seen = [code]
        while up[seen[-1]] and up[seen[-1]] not in seen:
            seen.append(up[seen[-1]])
        return seen[-1] if not up[seen[-1]] else min(seen, key=lambda c: int(c[1:]))

    groups = {}
    for code in words:
        groups.setdefault(root(code), []).append(code)

    def member(code, top):
        e, f = words[code], STRONGS / 'refs' / f'{code.lower()}.json'
        r = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
        return {'code': code, 'lemma': r.get('lemma') or e['lemma'], 'translit': e.get('translit') or r.get('translit', ''),
                'gloss': gloss(e), 'is_root': code == top}

    families, index = [], {}
    for top in sorted(groups, key=lambda c: int(c[1:])):
        codes = sorted(groups[top], key=lambda c: (c != top, int(c[1:])))
        if len(codes) < 2:
            continue
        members = [member(c, top) for c in codes]
        families.append({'root': top, 'root_lemma': members[0]['lemma'], 'root_translit': members[0]['translit'],
                         'root_meaning': short(words[top]), 'lang': top[0], 'members': members})
        index.update({c: top for c in codes})
    return families, index


for lang in ('greek', 'hebrew'):
    families, index = build(lang)
    print(f'{lang}: {len(families)} families, {len(index)} words, largest {max(len(f["members"]) for f in families)}')
    if '--write' in sys.argv:
        for name, data in (('families', families), ('index', index)):
            (OUT / f'cognate-{name}-{lang}.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8', newline='\n')

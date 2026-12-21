"""Make each Biblepedia article's `source_ids` name the Easton, Smith and ISBE entries that
really exist (python scripts/repair-biblepedia-source-ids.py [--write]).

Why: source_ids were first filled by guessing that a dictionary's id equals our slug. Hundreds
named entries the dictionaries do not have (ISBE "abdon" for "abdon-1"; Smith "cor"), and the
static page listed those works as sources. The article page finds a dictionary entry by our slug
or title and then by source_ids (assets/js/biblepedia.js _showArticle), so a wrong id either hid
a real entry or claimed one that is not there.

For each article and dictionary, in order:
  1. the entry the page finds by slug, by title (dashes as spaces), or through an article merged
     into this one (index.json redirect without an anchor);
  2. the listed id, if it exists, or exists once ";" and brackets are dropped from it;
  3. the one entry whose title, split on ";", has a part equal to our title (ISBE "Cloak; Cloke"),
     or the first of numbered twins ("Abdon (1)");
  4. otherwise null: the work has no entry on the subject.
Without --write it prints what would change.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BP = ROOT / 'data/biblepedia'
DICTS = {'easton': 'dictionary', 'smith': 'smith', 'isbe': 'isbe'}


def key(t):
    return re.sub(r'\s+', ' ', re.sub(r'\(\d+\)', '', t.lower().replace('-', ' '))).strip(' .,')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    write = '--write' in sys.argv
    idx = {k: json.loads((ROOT / 'data' / d / 'index.json').read_text(encoding='utf-8')) for k, d in DICTS.items()}
    ids = {k: {e['id'] for e in v} for k, v in idx.items()}
    by_title = {k: {} for k in DICTS}
    by_part = {k: defaultdict(list) for k in DICTS}
    for k, v in idx.items():
        for e in v:
            by_title[k].setdefault(e['term'].lower(), e['id'])
            for part in e['term'].split(';'):
                by_part[k][key(part)].append(e['id'])
    bp = json.loads((BP / 'index.json').read_text(encoding='utf-8'))
    merged = defaultdict(list)
    for e in bp:
        if e.get('redirect') and not e.get('anchor'):
            merged[e['redirect']].append(e['id'])

    def page_finds(k, slug):
        for s in [slug] + merged.get(slug, []):
            if s in ids[k]:
                return s
            t = by_title[k].get(s.replace('-', ' '))
            if t:
                return t
        return None

    changed = 0
    counts = defaultdict(int)
    for f in sorted((BP / 'articles').glob('*.json')):
        art = json.loads(f.read_text(encoding='utf-8'))
        sid = art.get('source_ids')
        if not isinstance(sid, dict):
            continue
        new = dict(sid)
        for k in DICTS:
            if k not in sid:
                continue
            listed = sid[k]
            got = page_finds(k, art['id'])
            if not got and listed:
                if listed in ids[k]:
                    got = listed
                else:
                    plain = re.sub(r'-+', '-', re.sub(r'[^a-z0-9-]', '', listed)).strip('-')
                    got = plain if plain in ids[k] else None
            if not got:
                cands = by_part[k].get(key(art['term']), [])
                got = cands[0] if cands else None
            new[k] = got
            if got != listed:
                counts[k, 'found' if got else 'none'] += 1
                print(f"{art['id']}: {k} {listed!r} -> {got!r}")
        if new != sid:
            changed += 1
            if write:
                art['source_ids'] = new
                f.write_text(json.dumps(art, ensure_ascii=False, separators=(',', ':')), encoding='utf-8', newline='\n')
    print(f"{changed} articles {'changed' if write else 'would change'};", dict(counts))


if __name__ == '__main__':
    main()

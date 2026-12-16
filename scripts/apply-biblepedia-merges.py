"""
Apply data/biblepedia/merges.json and the folds in umbrellas.json. Safe to run again at any time.

For each article folded into another (an alias):
  - its key references and source lists are added to the article that stays, and its file is deleted;
  - its index.json entry becomes {redirect: <the article that stays>, has_article: false}, so old links,
    search and automatic linking still reach it;
  - its place in links.json passes to the article that stays.
For each subject folded into a section of a larger article (an umbrella member) that has no page of its own,
the index gets a pointer to that section. Without one, nobody can find the subject.

The words of the article that stays are written by hand. This script does not touch them.

Run from repo root:  python scripts/apply-biblepedia-merges.py [--check]
--check changes nothing and fails if anything is not applied.
"""

import json, pathlib, sys

BP = pathlib.Path(__file__).resolve().parent.parent / 'data/biblepedia'
MANIFEST = BP.parent / 'offline-manifest.json'
CHECK = '--check' in sys.argv
todo = []


def load(p):
    return json.loads(p.read_text(encoding='utf-8'))


def save(p, d, minified=True):
    s = json.dumps(d, ensure_ascii=False, separators=(',', ':')) if minified else json.dumps(d, ensure_ascii=False)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s if minified else s + '\n')


def main():
    index = load(BP / 'index.json')
    at = {e['id']: e for e in index}
    links = load(BP / 'links.json')
    gone, into, title = [], {}, {}

    for canon, m in load(BP / 'merges.json')['merges'].items():
        for a in m['aliases']:
            into[a['id']] = canon
            title[a['id']] = a['term']
    # A merged article can itself have been the target of an earlier merge.
    for a in into:
        while into[a] in into:
            into[a] = into[into[a]]

    for a, canon in into.items():
        if canon not in at or at[canon].get('redirect'):
            sys.exit(f'{a}: {canon} is not a live article')
        e = at.get(a)
        if e is None or e.get('redirect') != canon or e.get('has_article'):
            todo.append(f'index: {a} -> {canon}')
            stub = {'id': a, 'term': e['term'] if e else title[a], 'category': at[canon]['category'], 'brief': '',
                    'hitchcock_meaning': None, 'nave_topics': [], 'key_refs': [], 'redirect': canon, 'has_article': False}
            if e is None:
                index.append(stub)
                at[a] = stub
            else:
                e.clear()
                e.update(stub)
        term, names = at[a]['term'], at[canon].setdefault('aliases', [])
        if term.lower() != at[canon]['term'].lower() and term.lower() not in [n.lower() for n in names]:
            names.append(term)
        if not names:
            del at[canon]['aliases']
        f = BP / f'articles/{a}.json'
        if f.exists():
            todo.append(f'file: {a}.json')
            old, keep = load(f), load(BP / f'articles/{canon}.json')
            for k in ('key_refs', 'source_ids', 'nave_slugs'):
                x, y = keep.get(k) or [], old.get(k) or []
                if isinstance(x, dict) or isinstance(y, dict):      # source_ids comes in both shapes
                    x, y = ({i: None for i in z} if isinstance(z, list) else z for z in (x, y))
                    keep[k] = {**y, **{i: v for i, v in x.items() if v is not None or i not in y}}
                else:
                    keep[k] = list(dict.fromkeys(x + y))
            at[canon]['key_refs'] = keep['key_refs']
            gone.append(f)
            if not CHECK:
                save(BP / f'articles/{canon}.json', keep)

    for parent, u in load(BP / 'umbrellas.json')['umbrellas'].items():
        for m in u['members']:
            if m['id'] not in at:
                todo.append(f'index: {m["id"]} -> {parent}#{m["anchor"]}')
                at[m['id']] = {'id': m['id'], 'term': m['term'], 'category': at[parent]['category'], 'brief': '',
                               'hitchcock_meaning': None, 'nave_topics': [], 'key_refs': [], 'redirect': parent,
                               'anchor': m['anchor'], 'has_article': False}
                index.append(at[m['id']])

    L = links['links']
    if any(a in L for a in into) or any(n[0] in into for v in L.values() for n in v['conn']):
        todo.append('links.json')
        merged = {}
        for i, v in L.items():
            t = into.get(i, i)
            g = merged.setdefault(t, {'indeg': 0, 'conn': {}})
            g['indeg'] += v['indeg']
            for n, w, b in v['conn']:
                n = into.get(n, n)
                if n != t:
                    w0, b0 = g['conn'].get(n, (0, ''))
                    g['conn'][n] = (w0 + w, ''.join(c for c in 'rmn' if c in b0 + b))
        links['links'] = {i: {'indeg': g['indeg'], 'conn': [[n, w, b] for n, (w, b) in
                          sorted(g['conn'].items(), key=lambda x: -x[1][0])[:24]]} for i, g in merged.items()}
        anchors = {}
        for i, n in links['anchors']:
            anchors[into.get(i, i)] = anchors.get(into.get(i, i), 0) + n
        links['anchors'] = [[i, n] for i, n in sorted(anchors.items(), key=lambda x: -x[1])]
        links['_meta']['count'] = len(links['links'])

    print(len(todo), 'changes', 'needed' if CHECK else 'made')
    for t in todo[:15]:
        print('  ', t)
    if CHECK:
        sys.exit(1 if todo else 0)
    if todo:
        save(BP / 'index.json', index, minified=False)
        save(BP / 'links.json', links)
    for f in gone:
        f.unlink()
    man = load(MANIFEST)                         # the offline download must not list a deleted file
    for g in man['groups']:
        left = [x for x in g['files'] if not x.startswith('data/biblepedia/') or (BP.parent.parent / x).exists()]
        if len(left) != len(g['files']):
            g['files'], g['count'] = left, len(left)
            g['bytes'] = sum((BP.parent.parent / x).stat().st_size for x in left)
            save(MANIFEST, man)


if __name__ == '__main__':
    main()

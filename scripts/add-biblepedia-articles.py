"""
Turn a plain-text batch of Biblepedia articles into site articles, checking every reference and quotation.

Batch format (docs/plans/biblepedia-articles/*.txt):
  # id | Title | Key Ref 1:1; Key Ref 2:2      or  # id | Title | people | Key Ref 1:1   (places, regions; else concepts)
  Paragraphs, parted by blank lines; '## Heading' on a line of its own starts a part, lines that begin
  with '- ' are a list, and [words](/answers/slug/) is a link to a page. *italic*, **bold**, and [Book 1:2-3] for a reference.
  A quotation in curly double quotes is checked against the BSB at the references in the same sentence.
  The meaning of a word may be put in quotation marks too: list it in GLOSS below.

Run from repo root:
  python scripts/add-biblepedia-articles.py BATCH.txt           check only
  python scripts/add-biblepedia-articles.py BATCH.txt --write   check, then write articles and index entries
  python scripts/add-biblepedia-articles.py BATCH.txt --enrich [--write]
      the articles exist already: give each a fuller text, and keep its name links, folded sections, sources and connections.
Nothing is written if any check fails. It will not overwrite an article that another hand has made;
the batch text is the source of the articles it makes, so edit the text and run it again.
"""

import html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BP = ROOT / 'data/biblepedia'
OLD = (('easton', 'dictionary'), ('smith', 'smith'), ('isbe', 'isbe'))
REF = re.compile(r'\[((?:[123] )?[A-Z][A-Za-z ]+?) (\d+):(\d+)(?:-(?:(\d+):)?(\d+))?\]')
TAG = 'add-biblepedia-articles'
# Meanings of words, put in quotation marks but not quoted from the Bible.
GLOSS = {'love of strangers', 'praise the lord', 'the one near', 'the separated ones', 'house of david', 'the way out', 'sea of reeds',
         'like a bird in a cage'}
# Words of creeds and catechisms, quoted in full knowledge that they are not in the Bible.
CREEDS = {'any want of conformity unto or transgression of the law of god', 'one holy catholic and apostolic', 'maker of heaven and earth', 'god alone is lord of the conscience',
          'take up and read'}
# What somebody says, not a quotation.
SAID = {'i followed my conscience', 'follow your heart', 'come to the altar', 'but i tell you'}
LINK = re.compile(r'\[([^\]]+)\]\((/[a-z0-9/-]+/)\)')


def load(p):
    return json.loads(pathlib.Path(p).read_text(encoding='utf-8'))


def norm(s):
    return re.sub(r'[^a-z0-9]+', ' ', re.sub(r"[’‘']", '', s.lower())).strip()


bible = {}


def verses(m):
    """Text of a reference in the BSB, with one verse either side for a quotation that runs over. None if it does not exist."""
    book, c1, v1, c2, v2 = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4), m.group(5)
    bid = norm({'Psalm': 'Psalms'}.get(book, book)).replace(' ', '')
    if bid not in bible:
        f = ROOT / f'data/bible/BSB/{bid}.json'
        bible[bid] = load(f)['chapters'] if f.exists() else None
    b = bible[bid]
    if not b:
        return None
    end = (int(c2 or c1), int(v2 or v1))
    if str(v1) not in b.get(str(c1), {}) or str(end[1]) not in b.get(str(end[0]), {}) or end < (c1, v1):
        return None
    out = []
    for c in range(c1, end[0] + 1):
        for v, t in sorted(b[str(c)].items(), key=lambda x: int(x[0]) if x[0].isdigit() else 0):
            if v.isdigit() and (c1, v1) <= (c, int(v)) <= end:
                out.append(re.sub(r'<[^>]+>', ' ', t if isinstance(t, str) else json.dumps(t)))
    return norm(' '.join(out))


def answers():
    return {a['slug'] for a in load(ROOT / 'data/answers/written.json')['answers']} | {a['slug'] for a in load(ROOT / 'data/topical/nave.json') if a.get('verses')}


def check(art, faults):
    for k in art['keys']:
        m = REF.fullmatch('[' + k + ']')
        if not m or verses(m) is None:
            faults.append(f"{art['id']}: key reference {k} is not in the BSB")
    for p in art['paras']:
        h = to_html(p)
        if re.search(r'[\[\]*#]|\n', re.sub(r'<[^>]+>', '', h)) or h.startswith('<h3>') and len(h) > 80:
            faults.append(f"{art['id']}: marks left in the text, or a heading too long: {p[:70]}")
        for m in LINK.finditer(p):
            kind, slug = ([''] + m.group(2).strip('/').split('/'))[-2:]
            site_page = (ROOT / 'src/pages' / m.group(2).strip('/')).is_dir() and kind not in ('biblepedia', 'answers')
            if not (site_page or ((BP / f'articles/{slug}.json').exists() if kind == 'biblepedia' else slug in answers())):
                faults.append(f"{art['id']}: {m.group(2)} is not a page")
        p = LINK.sub(r'\1', p)
        for b in re.findall(r'\[[^\]]*\]', p):
            m = REF.fullmatch(b)
            if not m or verses(m) is None:
                faults.append(f"{art['id']}: {b} is not in the BSB")
        # A quotation belongs to the first reference after it; failing that, to any in its paragraph.
        for q in re.finditer(r'“([^“”]+)”', p):
            want = norm(q.group(1))
            if len(want.split()) < 3 or want in GLOSS | CREEDS | SAID:
                continue
            refs = [m for m in REF.finditer(p) if verses(m) is not None]
            after = [m for m in refs if m.start() > q.end()][:2]
            if not any(want in verses(m) for m in after):
                where = [m.group(0) for m in refs if want in verses(m)]
                faults.append(f"{art['id']}: “{q.group(1)}” " +
                              (f"is at {where[0]}, not at the next reference" if where else 'not found at ' +
                               (' '.join(f"{m.group(0)}: {verses(m)[:260]}" for m in after[:1]) or 'any reference')))


def to_html(p):
    if p.startswith('## '):
        return f'<h3>{html.escape(p[3:], quote=False)}</h3>'
    if p.startswith('- '):
        return '<ul>' + ''.join(f'<li>{to_html(x[2:])[3:-4]}</li>' for x in p.split('\n')) + '</ul>'
    if p.startswith('|'):
        # A table: a header row, a |---| row, then body rows. Each cell is inline text.
        rows = [[c.strip() for c in x.strip().strip('|').split('|')] for x in p.split('\n')]
        if len(rows) < 3 or not all(re.fullmatch(r':?-{3,}:?', c) for c in rows[1]) or len({len(r) for r in rows}) > 1:
            return '<p>[a table needs a header row, a |---| row and rows of the same width]</p>'
        cell = lambda tag, c: f'<{tag}>{to_html(c)[3:-4]}</{tag}>'
        head = ''.join(cell('th', c) for c in rows[0])
        body = ''.join('<tr>' + ''.join(cell('td', c) for c in r) + '</tr>' for r in rows[2:])
        return f'<div class="bp-table"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
    p = html.escape(p, quote=False)
    p = LINK.sub(r'<a href="\2">\1</a>', p)
    p = REF.sub(lambda m: '<a class="ref" data-ref="{0}">{0}</a>'.format(m.group(0)[1:-1]), p)
    p = p.replace('</a> <a', '</a>; <a')
    p = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', p)
    p = re.sub(r'\*(.+?)\*', r'<em>\1</em>', p)
    # "... [Ref]" at the end of a clause reads better in round brackets; a reference that is part of the sentence stays bare.
    link = r'<a class="ref"[^>]*>[^<]*</a>'
    def bracket(m):
        before = p[:m.start()]
        if not before:      # a table cell that is only a reference
            return m.group(0)
        inside = re.search(r'(\b(in|at|after|of|to|from|with) |</a> and )$', before, re.I)
        verb = re.search(r'\b(brought in|joins? in|were in|came from) $', before)   # here the sentence is already complete
        return m.group(0) if inside and not verb else f'({m.group(0)})'
    p = re.sub(rf'{link}(?:; {link})*(?! and <a| he lists)', bracket, p)
    return f'<p>{p}</p>'


def first_sentence(intro):
    first = re.sub(r'<[^>]+>', '', intro.split('</p>')[0])
    return html.unescape(re.split(r'(?<=[a-z”][.?!])\s+(?=[A-Z“])', first)[0])


def read(path):
    arts = []
    for block in re.split(r'^# ', pathlib.Path(path).read_text(encoding='utf-8'), flags=re.M)[1:]:
        head, body = block.split('\n', 1)
        body = re.sub(r'^(## .+)\n(?!\n)', r'\1\n\n', body, flags=re.M)      # a heading is a block of its own
        i, term, *cat, keys = [x.strip() for x in head.split('|')]
        arts.append({'id': i, 'term': term, 'cat': cat[0] if cat else 'concepts', 'keys': [k.strip() for k in keys.split(';')],
                     'paras': [p.strip() for p in body.split('\n\n') if p.strip()]})
    return arts


def connect(arts, index):
    """Give each new article its neighbors in links.json: 3 for each key reference shared, 2 for a name or subject it mentions."""
    links = load(BP / 'links.json')
    L = links['links']
    new = {a['id'] for a in arts}
    live = [e for e in index if e.get('has_article') and not e.get('redirect')]
    for a in arts:
        body = re.sub(r'\[[^\]]*\]', ' ', ' '.join(a['paras']))
        conn = {}
        for e in live:
            i = e['id']
            if i == a['id'] or (i not in L and i not in new):
                continue
            w = 3 * len(set(a['keys']) & set(e.get('key_refs') or []))
            named = e['category'] in ('people', 'places', 'regions', 'father')
            hit = (named or L.get(i, {}).get('indeg', 9) >= 5) and len(e['term']) > 3 and \
                re.search(r'\b' + re.escape(e['term'] if named else e['term'].lower()) + r'\b', body)
            if w or hit:
                conn[i] = (w + (2 if hit else 0), ('r' if w else '') + ('m' if hit else ''))
        L[a['id']] = {'indeg': L.get(a['id'], {}).get('indeg', 0),
                      'conn': [[i, w, b] for i, (w, b) in sorted(conn.items(), key=lambda x: (-x[1][0], x[0]))[:20]]}
    links['_meta']['count'] = len(L)
    with open(BP / 'links.json', 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(links, ensure_ascii=False, separators=(',', ':')))


def enrich(arts, index, at):
    for a in arts:
        f = BP / f"articles/{a['id']}.json"
        art = load(f)
        art.update(term=a['term'], intro=''.join(to_html(p) for p in a['paras']), key_refs=a['keys'], enriched=TAG)
        with open(f, 'w', encoding='utf-8', newline='\n') as out:
            out.write(json.dumps(art, ensure_ascii=False, separators=(',', ':')))
        at[a['id']].update(term=a['term'], brief=first_sentence(art['intro']), key_refs=a['keys'])
    with open(BP / 'index.json', 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(index, ensure_ascii=False) + '\n')
    print('enriched')


def main():
    arts, faults = read(sys.argv[1]), []
    index = load(BP / 'index.json')
    at = {e['id']: e for e in index}
    subjects = {s['id']: s for s in load(BP / 'subjects.json')['subjects']}
    nave = {a['slug']: a for a in load(ROOT / 'data/topical/nave.json')}
    for a in arts:
        check(a, faults)
        f = BP / f"articles/{a['id']}.json"
        if '--enrich' in sys.argv:
            if not f.exists():
                faults.append(f"{a['id']}: there is no article to enrich")
        elif f.exists() and (load(f).get('made_by') != TAG or load(f).get('enriched')):
            faults.append(f"{a['id']}: an article by another hand is already there")
        if at.get(a['id'], {}).get('redirect'):
            faults.append(f"{a['id']}: forwards to {at[a['id']]['redirect']}")
    print(f"{len(arts)} articles, {sum(len(' '.join(a['paras']).split()) for a in arts)} words, {len(faults)} faults")
    for x in faults:
        print('  ', x)
    if faults:
        sys.exit(1)
    if '--write' not in sys.argv:
        return
    if '--enrich' in sys.argv:
        return enrich(arts, index, at)
    for a in arts:
        old = subjects.get(a['id'], {}).get('in', {})
        src = {}
        for name, d in OLD:
            hit = [i for i in old.get(name, []) if (ROOT / f'data/{d}/{i}.json').exists()]
            src[name] = hit[0] if hit else None
        slugs = [s for s in old.get('nave', []) if s in nave]
        intro = ''.join(to_html(p) for p in a['paras'])
        brief = first_sentence(intro)
        art = {'id': a['id'], 'term': a['term'], 'category': a['cat'], 'intro': intro, 'hitchcock_meaning': None,
               'source_ids': src, 'key_refs': a['keys'], 'sections': [], 'nave_slugs': slugs, 'made_by': TAG}
        with open(BP / f"articles/{a['id']}.json", 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(art, ensure_ascii=False, separators=(',', ':')))
        e = {'id': a['id'], 'term': a['term'], 'category': a['cat'], 'brief': brief, 'hitchcock_meaning': None,
             'nave_topics': [{'slug': s, 'title': nave[s]['title'].title(),
                              'count': len(nave[s].get('verses') or [])} for s in slugs],
             'key_refs': a['keys'], 'has_article': True}
        if a['id'] in at:
            names = at[a['id']].get('aliases')
            at[a['id']].clear()
            at[a['id']].update(e, **({'aliases': names} if names else {}))
        else:
            index.append(e)
    with open(BP / 'index.json', 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(index, ensure_ascii=False) + '\n')
    connect(arts, index)
    man = load(ROOT / 'data/offline-manifest.json')          # and the offline download carries them
    for g in man['groups']:
        if any(x.startswith('data/biblepedia/articles/') for x in g['files']):
            g['files'] += [x for x in (f"data/biblepedia/articles/{a['id']}.json" for a in arts) if x not in g['files']]
            g['count'] = len(g['files'])
            g['bytes'] = sum((ROOT / x).stat().st_size for x in g['files'])
    with open(ROOT / 'data/offline-manifest.json', 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(man, ensure_ascii=False, separators=(',', ':')))
    print('written')


if __name__ == '__main__':
    main()

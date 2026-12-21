"""
Biblepedia's subject list: every headword the site holds, joined where the works mean the
same thing, with the state of our own article on it.

Sources: our articles, Easton, Smith, ISBE, Hitchcock, Nave, Torrey, and the five
encyclopedias (Wace, Catholic, New Schaff-Herzog, Jewish, Hastings' ERE).

Run from repo root:
  python scripts/build-biblepedia-subjects.py            write data/biblepedia/subjects.json
  python scripts/build-biblepedia-subjects.py --find X   show how one subject was joined

How headwords are joined (nothing is guessed from meaning):
  1. One form for every title: accents, "the", "St.", numbers and plurals dropped;
     "Priest, High" and "Pascal, Blaise" turned round; Latin first names put into English.
  2. The joins already made by hand in merges.json, umbrellas.json and the index redirects.
  3. Two people with the same first and last name and the same first date in their articles.
An entry that says only "See X" is a pointer, not an article, and is never joined to X.

State of our article:
  good     at least half as long as the longest Bible-dictionary article on the subject
           (or encyclopedia article, where no Bible dictionary has it),
           never asking for less than 60 words or more than 600
           This measures length only. Nobody has judged the writing.
  thin     we have one, but shorter than that
  none     no article of ours
           ("near": we have the same word in another form, "Anoint" for "Anointing";
            "related": our title holds this one or the reverse, "Ark" for "Ark of the Covenant")
  section  no article of its own, but a section of one ("part_of")
  pointer  no work has an article under this title, only "See X"
"""

import collections, glob, gzip, json, math, os, pathlib, re, sys, unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'data/biblepedia/subjects.json'
BIBLE = ('easton', 'smith', 'isbe', 'hitchcock', 'nave', 'torrey')
CHURCH = ('dcb', 'ce', 'nsh')
DISPLAY = ('ours', 'isbe', 'easton', 'smith', 'nsh', 'ce', 'dcb', 'torrey', 'nave', 'ere', 'je', 'hitchcock')
LATIN = {'joannes': 'john', 'johannes': 'john', 'petrus': 'peter', 'paulus': 'paul', 'gregorius': 'gregory',
         'basilius': 'basil', 'cyrillus': 'cyril', 'theodorus': 'theodore', 'georgius': 'george',
         'augustinus': 'augustine', 'hieronymus': 'jerome', 'ambrosius': 'ambrose', 'antonius': 'anthony',
         'clemens': 'clement', 'hilarius': 'hilary', 'julianus': 'julian', 'stephanus': 'stephen',
         'jacobus': 'james', 'marcus': 'mark', 'andreas': 'andrew', 'martinus': 'martin'}
# Short names of the Fathers we have articles on, as the encyclopedias title them.
SAME = {'ambrose-of-milan': ['ambrose'], 'augustine-of-hippo': ['augustine', 'aurelius augustine'],
        'cyprian-of-carthage': ['cyprian', 'thascius caecilius cyprian'], 'john-chrysostom': ['chrysostom'],
        'leo-the-great': ['leo i great', 'leo i'], 'gregory-the-great': ['gregory i great', 'gregory i'],
        'gregory-nazianzen': ['gregory of nazianzus'], 'hilary-of-poitiers': ['hilary of pictavium'],
        'c-h-spurgeon': ['charles haddon spurgeon'], 'c-i-scofield': ['cyrus ingerson scofield'],
        'bede': ['bede the venerable']}
# Books whose bare name can mean nothing else, so "Genesis, Book of" is "Genesis".
BOOKS = set('genesis exodus leviticus deuteronomy ecclesiastes lamentations psalm proverb'.split())
TITLES = re.compile(r'\b(saint|st|ste|ss|blessed|bl|ven|venerable|pope|archbp|abp|bp|archbishop|bishop|patriarch|'
                    r'reverend|rev|sir|honorable|known as|the)\b')
DESCRIPTION = re.compile(r'^(a|an|the|of|bp|archbp|bishop|archbishop|pope|patriarch|presbyter|monk|abb|emperor|'
                         r'king|queen|deacon|founder|martyr|known|surnamed|called|wife|son|daughter|quaestor|'
                         r'solitary|hermit|heretic|commonly|gnostic|arian|st)\b', re.I)


def load(p):
    return json.loads((ROOT / p).read_text(encoding='utf-8'))


def text(html):
    return re.sub(r'[\s\x00]+', ' ', re.sub(r'<[^>]+>', ' ', html or '')).strip()


def plain(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"['’‘`]s\b", 's', s)
    s = re.sub(r"['’‘`]", '', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def singular(w):
    if len(w) > 4 and w.endswith('ies'):
        return w[:-3] + 'y'
    if len(w) > 4 and re.search(r'(x|ch|sh|ss)es$', w):
        return w[:-2]
    if len(w) > 3 and w.endswith('s') and not re.search(r'(ss|us|is|as|os)$', w):
        return w[:-1]
    return w


def key(s):
    """The one form of a title, already in natural word order."""
    s = plain(s)
    t = TITLES.sub(' ', s).split() or s.split()
    if len(t) == 1 and 'pope' in s.split():     # Pope Constantine is not the emperor
        t = ['pope'] + t
    if len(t) > 1:
        t = [LATIN.get(w, w) for w in t]
    if not t:
        return ''
    t[-1] = singular(t[-1])
    if 'of' in t[1:-1]:                         # "Councils of Aquileia"
        i = t.index('of', 1)
        t[i - 1] = singular(t[i - 1])
    if t[:2] == ['book', 'of'] and t[-1] in BOOKS:
        t = t[2:]
    return ' '.join(t)


def titles(src, term):
    """(natural-order titles, qualifier). The first title is the subject; the others are other names for it."""
    term = re.sub(r'\[[^\]]*\]', '', term.replace('\u200e', '')).strip()
    qual = ''
    m = re.search(r'\s*\(([^()]*)\)\s*$', term)
    if m:
        if not re.fullmatch(r'\d+', m.group(1).strip()) and src == 'ere':
            qual = m.group(1).strip()
        elif not re.fullmatch(r'\d+', m.group(1).strip()) and src != 'je' and not (src == 'nsh' and ',' in term):
            # "Angel (A Spirit)" is not the angel of another entry: keep the words
            return [term], ''
        term = term[:m.start()]
    term = re.sub(r'\s*\(\d+\)', '', term)
    term = re.sub(r',\s*the$', '', term, flags=re.I)
    out = []
    for part in re.split(r'\s*;\s*|,?\s+[oO]r\s+(?=[A-Z\'"])', term):
        bits = [b.strip() for b in part.split(',') if b.strip()]
        if len(bits) > 2:                        # "Augustine, Saint, of Canterbury"
            bits = [b for b in bits if not re.fullmatch(r'(St|Saint)\.?', b)] or bits
        if not bits:
            continue
        if len(bits) == 1:
            out.append(bits[0])
        elif src == 'dcb' or DESCRIPTION.match(bits[1]) and src in ('nsh', 'ce', 'je') and not re.search(r'\bof$', bits[-1]):
            rest = [b for b in bits[1:] if not re.fullmatch(r'(St|Saint)\.?', b)]
            if rest and not DESCRIPTION.match(rest[0]) and rest[0][:1].isupper() and len(rest[0].split()) < 4:
                out.append(rest[0] + ' ' + bits[0])          # "Maxentius, Joannes"
            elif rest:
                # "Petrus, archbp. of Alexandria" is "Petrus of Alexandria"
                d = re.sub(r'^(a |an )?(St\. |arian )?(arch)?(bp|bishop|pope|patriarch|abb[a-z]*)\.? ', '', rest[0], flags=re.I)
                out.append(bits[0] + ' ' + d)
            else:
                out.append(bits[0])
        elif len(bits) == 2 and re.match(r'(of|in|on|to|for|against|under)\b(?!.* (of|the)$)(?=.* )', bits[1], re.I) \
                and not re.search(r'\b(of|the)$', bits[1], re.I):
            out.append(bits[0] + ' ' + bits[1])              # "Condescension, Of Christ"
        elif len(bits) == 2:
            out.append(bits[1] + ' ' + bits[0])
        elif src in ('nsh', 'je', 'ce'):
            out.append(bits[1] + ' ' + bits[0])
        else:
            out.append(part)
    return out or [term], qual


SEE = re.compile(r"^(?:(?!\bSee\b).){0,60}?\(?\[?\bSee\b:?\s+(.+)$", re.I)


def see_target(t):
    """The title an entry points to, when the entry is nothing but a pointer."""
    if len(t) > 170:
        return None
    m = SEE.match(t)
    if not m:
        return None
    return re.split(r'[;.\]\)]|, [IVX]+\b', m.group(1))[0].strip(' ,') or None


class E:
    __slots__ = 'src id term words see year start qual names verses'.split()

    def __init__(s, src, id, term, body, verses=0):
        s.src, s.id, s.term, s.verses = src, id, term, verses
        s.words = len(body.split())
        s.see = see_target(body) if src not in ('ours', 'nave', 'torrey', 'hitchcock') else None
        m = re.search(r'\b(1[0-9]\d\d)\b', body[:400])
        s.year = m.group(1) if m else None
        s.start = body[:220]
        s.names, s.qual = titles(src, term)


def read():
    out = []
    arts = {}
    # Only articles a reader can open. A folded article leaves a pointer in the index, not an article.
    live = {e['id'] for e in load('data/biblepedia/index.json') if e.get('has_article') and not e.get('redirect')}
    for f in glob.glob(str(ROOT / 'data/biblepedia/articles/*.json')):
        a = json.loads(pathlib.Path(f).read_text(encoding='utf-8'))
        if a['id'] not in live:
            continue
        body = text(a.get('intro'))
        for s in a.get('sections') or []:
            body += ' ' + text(s if isinstance(s, str) else ' '.join(v for v in s.values() if isinstance(v, str)))
        arts[a['id']] = a
        out.append(E('ours', a['id'], a['term'], body, len(a.get('key_refs') or [])))
    for src, d in (('easton', 'dictionary'), ('smith', 'smith'), ('isbe', 'isbe')):
        for f in glob.glob(str(ROOT / f'data/{d}/*.json')):
            if os.path.basename(f) == 'index.json' :
                continue
            a = json.loads(pathlib.Path(f).read_text(encoding='utf-8'))
            if isinstance(a, dict) and 'term' in a:
                out.append(E(src, a['id'], a['term'], text(a['html']), len(a.get('refs') or [])))
    for a in load('data/hitchcock/index.json'):
        out.append(E('hitchcock', a['id'], a['term'], a['meaning']))
    for src, p in (('nave', 'data/topical/nave.json'), ('torrey', 'data/torrey/torrey.json')):
        for a in load(p):
            out.append(E(src, a['slug'], a['title'], '', len(a['verses'])))
    for w in load('data/encyclopedia/index.json'):
        c = w['code']
        shards = {}
        for a in load(f'data/encyclopedia/{c}/index.json'):
            if a['s'] not in shards:
                with gzip.open(ROOT / f'data/encyclopedia/{c}/s/{a["s"]}.json.gz', 'rt', encoding='utf-8') as fh:
                    shards[a['s']] = json.load(fh)
            out.append(E(c, a['id'], a['term'], text(shards[a['s']].get(a['id'], ''))))
    return out, arts


def garbled(e):
    """A title the scan damaged so far that it names nothing."""
    letters = re.sub(r'[^A-Za-z]', '', e.term)
    if e.src == 'nsh' and 'schaff-herzog' in e.term.lower():      # the page heading, read as an entry
        return True
    return e.src in ('je', 'ere') and (bool(re.search(r'[\^*~|\\<>=]', e.term)) or len(letters) < 3)


def stems(k):
    """The words of a title without their endings, so that "Anoint" meets "Anointing"."""
    out = set()
    for w in k.split(' #')[0].split():
        if w not in ('of', 'and', 'in', 'to', 'for', 'a', 'with', 'on', 'book'):
            w = singular(w)
            b = re.sub(r'(ness|ing|ed|e)$', '', w)
            out.add(b if len(b) > 2 else w)
    return frozenset(out)


def build():
    entries, arts = read()
    index = {a['id']: a for a in load('data/biblepedia/index.json')}
    bad = [e for e in entries if garbled(e)]
    entries = [e for e in entries if not garbled(e)]

    parent = {}

    def find(k):
        parent.setdefault(k, k)
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    # Our own articles are each their own subject: joining two of them is a job for merges.json.
    ours = {}                                    # article id -> key
    owner = {}                                   # key -> article id
    for e in sorted((e for e in entries if e.src == 'ours'), key=lambda e: (-e.words, e.id)):
        k = key(e.names[0])
        if k in owner:
            k = k + ' #' + e.id
        ours[e.id], owner[k] = k, e.id
        find(k)
    twins = [(owner[k.split(' #')[0]], i) for i, k in ours.items() if ' #' in k]

    def join(a, b):
        a, b = find(a), find(b)
        if a == b:
            return True
        if a in owner and b in owner:
            return False
        if b in owner:
            a, b = b, a
        parent[b] = a
        if b in owner:
            owner[a] = owner[b]
        return True

    for i, a in index.items():                   # joins made by hand
        if i in ours:
            for t in a.get('aliases') or []:
                join(ours[i], key(t if isinstance(t, str) else t.get('term', '')) or ours[i])
        r = a.get('redirect')
        for _ in range(6):                       # a merged article may point to one merged later
            if r in index and index[r].get('redirect') and not index[r].get('anchor'):
                r = index[r]['redirect']
        if r in ours and not a.get('anchor'):
            join(ours[r], key(titles('ours', a['term'])[0][0]))
        if i in ours and i not in owner.values():
            continue
        if i in ours and plain(i):               # "Nazirite" is kept in nazarite.json
            join(ours[i], key(i.replace('-', ' ')))
        elif r in ours and not a.get('anchor'):
            join(ours[r], key(i.replace('-', ' ')))
    for i, names in SAME.items():
        for n in names:
            join(ours[i], n)
    for c, m in load('data/biblepedia/merges.json')['merges'].items():
        if c in ours:
            for t in m.get('alias_terms') or []:
                if key(t):
                    join(ours[c], key(t))

    at = {}
    for e in entries:
        at[id(e)] = ours[e.id] if e.src == 'ours' else key(e.names[0])
        find(at[id(e)])
    real = {find(at[id(e)]) for e in entries if not e.see}
    for e in entries:                            # "Gershon; Gershonites": join only a name nobody treats by itself
        if e.src != 'ours' and not e.see:
            for n in e.names[1:]:
                if key(n) and find(key(n)) not in real:
                    join(at[id(e)], key(n))
    squash = {}                                  # "Beer-elim" and "Beerelim"
    for k in sorted({find(v) for v in at.values()}):
        c = k.replace(' ', '')
        if len(c) > 5 and ' of ' not in k and '#' not in k:
            if c in squash:
                join(squash[c], k)
            else:
                squash[c] = k
    people = collections.defaultdict(list)       # same first name, last name and first date
    for e in entries:
        w = at[id(e)].split()
        if e.src in ('ce', 'nsh', 'je', 'ours') and e.year and len(w) > 1 and 'of' not in w and '#' not in at[id(e)]:
            people[(w[0], w[-1], e.year)].append(e)
    for g in people.values():
        if len({e.src for e in g}) == len(g) > 1:
            for e in g[1:]:
                join(at[id(g[0])], at[id(e)])

    groups = collections.defaultdict(list)
    for e in entries:
        groups[find(at[id(e)])].append(e)

    folded = {find(key(titles('ours', e['term'])[0][0])): e['redirect'] for e in index.values() if e.get('anchor')}
    twin = {b: a for a, b in twins}
    full = {i: stems(k) for i, k in ours.items()}
    close, inside = collections.defaultdict(list), collections.defaultdict(list)
    for i, st in full.items():
        close[st].append(i)
        for w in st:
            inside[w].append(i)
    links = load('data/biblepedia/links.json')['links']
    rows = []
    for k, es in groups.items():
        mine = next((e for e in es if e.src == 'ours'), None)
        have = [e for e in es if not e.see]
        srcs = {e.src for e in have} - {'ours'}
        es.sort(key=lambda e: (bool(e.see), DISPLAY.index(e.src)))
        name = es[0].names[0] if es[0].src != 'ours' else es[0].term
        if es[0].src == 'ere' and name.isupper() or es[0].src in ('nave', 'torrey', 'hitchcock'):
            name = name.title()
        name = re.sub(r"(['’])S\b", r'\1s', name)
        name = re.sub(r'(?<=\w )(Of|The|And|In|To|For|At|Or|A)\b', lambda m: m.group(0).lower(), name)
        longest = max([e.words for e in have if e.src in ('easton', 'smith', 'isbe')], default=0)
        anywhere = max([e.words for e in have if e.src != 'ours'], default=0)
        father = bool(mine) and index.get(mine.id, {}).get('category') in ('father', 'commentator')
        if father or not longest:
            longest = anywhere                   # church history is not in the Bible dictionaries
        need = min(600, max(60, longest // 2))
        if mine:
            state = 'good' if mine.words >= need else 'thin'
        elif k in folded:
            state = 'section'
        elif not have:
            state = 'pointer'
        else:
            state = 'none'
        if not father and (mine or srcs & set(BIBLE)):
            area = 'bible'
        elif mine or srcs & set(CHURCH):
            area = 'church'
        elif 'ere' in srcs:
            area = 'religions'
        elif 'je' in srcs:
            area = 'jewish'
        else:
            s = {e.src for e in es}
            area = 'bible' if s & set(BIBLE) else 'church' if s & set(CHURCH) else 'religions' if 'ere' in s else 'jewish'
        indeg = (links.get(mine.id) or {}).get('indeg', 0) if mine else 0
        verses = max([e.verses for e in es if e.src in ('nave', 'torrey')], default=0)
        score = len(srcs) * 2 + math.log2(1 + anywhere) + math.log2(1 + indeg) + math.log2(1 + verses)
        row = {'id': mine.id if mine else re.sub(r'[^a-z0-9]+', '-', plain(name)).strip('-') or k.replace(' ', '-'),
               'term': name, 'state': state, 'area': area,
               'score': round(score, 1)}
        if mine:
            row['kind'] = arts[mine.id].get('category')
            if mine.id in twin:
                row['twin_of'] = twin[mine.id]
            row['words'] = mine.words
            if state == 'thin':
                row['need'] = need
        elif state == 'section':
            row['part_of'] = folded[k]
        if anywhere:
            row['longest'] = anywhere
        if verses:
            row['verses'] = verses
        row['in'] = {}
        for e in es:
            if e.src != 'ours' and not e.see:
                row['in'].setdefault(e.src, []).append(e.id)
        see = []
        for e in es:
            if e.see:
                t = key(titles(e.src, e.see.title() if e.see.isupper() else e.see)[0][0])
                if t and find(t) in groups and find(t) != k and find(t) not in see:
                    see.append(find(t))
        if see and state == 'pointer':
            row['see'] = see
        if state == 'none':
            st = stems(k)
            if st and close[st] and area == 'bible':
                row['near'] = sorted(close[st])[:3]
            elif st and area == 'bible':
                rel = {i for w in st for i in inside[w] if st < full[i] or full[i] < st}
                if rel:
                    row['related'] = sorted(rel, key=lambda i: (len(full[i] ^ st), i))[:3]
        rows.append((k, row))

    used = {r['id'] for _, r in rows if 'words' in r}
    byk = {}
    for k, r in sorted(rows, key=lambda x: (-x[1]['score'], x[0])):
        if 'words' not in r:
            b, n = r['id'], 2
            while r['id'] in used:
                r['id'] = f'{b}-{n}'
                n += 1
            used.add(r['id'])
        byk[k] = r
    for r in byk.values():
        if 'see' in r:
            r['see'] = [byk[t]['id'] for t in r['see']]
    return list(byk.values()), bad, twins, entries


ENC_WORKS = ('nsh', 'je', 'ere', 'ce', 'dcb')


def write_backlinks(rows):
    """data/encyclopedia/<work>/bp.json: {entry id: [our article (id or id#anchor), its title]}.
    The encyclopedia page reads it to link an entry back to our article on the same subject."""
    idx = json.loads((ROOT / 'data/biblepedia/index.json').read_text(encoding='utf-8'))
    by = {e['id']: e for e in idx}

    def target(i):
        anchor = ''
        for _ in range(5):
            e = by.get(i)
            if not e:
                return None
            if e.get('has_article'):
                return [i + ('#' + anchor if anchor else ''), e['term']]
            if not e.get('redirect'):
                return None
            anchor = anchor or e.get('anchor') or ''
            i = e['redirect']
        return None
    maps = {w: {} for w in ENC_WORKS}
    for r in sorted(rows, key=lambda r: r['state'] != 'good'):
        if r['state'] not in ('good', 'thin', 'section'):
            continue
        t = target(r['id'])
        if not t:
            continue
        for w in ENC_WORKS:
            for eid in r.get('in', {}).get(w, []):
                maps[w].setdefault(eid, t)
    for w, m in maps.items():
        with open(ROOT / 'data/encyclopedia' / w / 'bp.json', 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(dict(sorted(m.items())), ensure_ascii=False, separators=(',', ':')) + '\n')
    print('back-links:', {w: len(m) for w, m in maps.items()})


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if '--find' in sys.argv:                     # looks in the list as last built
        q = plain(sys.argv[sys.argv.index('--find') + 1])
        for r in json.loads(OUT.read_text(encoding='utf-8'))['subjects']:
            if q in plain(r['term']).split() or q == plain(r['term']):
                print(json.dumps(r, ensure_ascii=False))
        return
    rows, bad, twins, entries = build()
    meta = {'_doc': 'Built by scripts/build-biblepedia-subjects.py; do not edit by hand. The states and the joining '
                    'rules are explained at the top of that script. "in" lists the entries of each work on the subject.',
            'headwords': len(entries) + len(bad), 'garbled_left_out': len(bad), 'subjects': len(rows)}
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write('{"_meta": ' + json.dumps(meta, ensure_ascii=False) + ',\n"subjects": [\n')
        f.write(',\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in rows))
        f.write('\n]}\n')
    print(json.dumps(meta))
    write_backlinks(rows)
    print('none, but near:', sum('near' in r for r in rows), 'related:', sum('related' in r for r in rows))
    t = collections.Counter((r['area'], r['state']) for r in rows)
    for a in ('bible', 'church', 'religions', 'jewish'):
        print(a, {s: t[a, s] for s in ('good', 'thin', 'section', 'none', 'pointer')})
    print('two articles of ours under one title:', len(twins), twins[:40])


if __name__ == '__main__':
    main()

"""
Turn plain-text written answers into data/answers/written.json, checking every reference, quotation and link.

The text files in docs/plans/answers/*.txt are the source; edit them and run this again. Format:
  # slug | Subject | The question in full
  Group: life            (one of GROUPS below)
  Asked: abort|abortion; unborn child      (a visitor's words that lead here; "|" = any of, a space = all of)
  Keys: Psalm 139:13-16; Exodus 21:22-25   (the passages shown with their text, in this order)
  Short: The plain answer, in a few sentences.
  ## A heading
  Paragraphs, parted by blank lines. *italic*, **bold**, "- " for a list, [Book 1:2-3] for a Bible reference.
  Differ: where Christians who hold to Scripture differ (may be left out)
  Help: where to get help now (shown first; may be left out)
  Read: Title = /address/; Title = /address/
  Checked: 2026-12-21     (when the dated facts, or a living group's teaching, were last checked; may be left out)
The groups 'reasons' and 'teachings' are the apologetics pages (docs/agents/apologetics.md): up to about 1,500 words, with
"## Going deeper" as an ordinary last section.
Other works are cited as {id|How to name it}. The id is a work in our Library, or an outside source in data/answers/sources.json.
A quotation in curly double quotes of three words or more must stand in the BSB at one of the next two references, or in the
Library work cited after it, or be recorded under that outside source. Words that are not a quotation go in italics,
or, when they are what somebody might say, in “~words” or as a bold objection, **“words”**. Several references may share brackets: [A 1:2; B 3:4].

Run from repo root:
  python scripts/add-answers.py            check only
  python scripts/add-answers.py --write    check, then write data/answers/written.json
"""

import html, importlib.util, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('bp', ROOT / 'scripts/add-biblepedia-articles.py')
bp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bp)
REF, verses, norm, load = bp.REF, bp.verses, bp.norm, bp.load

GROUPS = {'god': 'God and his word', 'jesus': 'Jesus Christ', 'salvation': 'Salvation', 'walk': 'The Christian life',
          'suffering': 'Suffering and grief', 'last': 'Death and the last things', 'family': 'Marriage and family',
          'life': 'Life and death', 'body': 'Body, sex and marriage', 'mind': 'Mind and habits', 'science': 'Science and technology',
          'society': 'Society and public life', 'money': 'Money and work', 'belief': 'Belief and doubt', 'unseen': 'The unseen world',
          'church': 'The church', 'reasons': 'Reasons for faith', 'teachings': 'Teachings and movements'}
FIELDS = ('Group', 'Asked', 'Keys', 'Short', 'Differ', 'Help', 'Read', 'Checked')
CHECKED = re.compile(r'\d{4}-\d{2}-\d{2}')
CITE = re.compile(r'\{([a-z0-9-]+)\|([^}]+)\}')
LINK = re.compile(r'\{(/[a-z0-9/-]+/)\|([^}]+)\}')   # a link to another page of the site, in body text
LIB = {x['id']: x for x in load(ROOT / 'data/library/index.json')}
SRC = load(ROOT / 'data/answers/sources.json')
_text = {}


def split_refs(p):
    return re.sub(r'\[([^\]]*;[^\]]*)\]', lambda m: ' '.join(f'[{x.strip()}]' for x in m.group(1).split(';')), p)


def library_text(i):
    if i not in _text:
        out = ''
        for f in (ROOT / f'data/library/html/{i}.html', ROOT / f'data/library/docs/{i}.json'):
            if f.exists():
                t = f.read_text(encoding='utf-8')
                if f.suffix == '.json':
                    t = json.dumps(json.loads(t), ensure_ascii=False).replace('\\n', ' ')
                out += ' ' + norm(html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<sup.*?</sup>', ' ', t, flags=re.S))))
        _text[i] = out
    return _text[i]


def holds(mark, want):
    """Does the work or passage cited hold these words? An ellipsis parts the quotation."""
    if isinstance(mark, tuple):
        text = library_text(mark[0]) if mark[0] in LIB else ' | '.join(norm(q) for q in SRC[mark[0]].get('quotes', []))
    else:
        text = verses(mark) or ''
    return all(norm(p) in text for p in want.split('…'))


def check_text(i, p, faults):
    p = split_refs(p)
    for b in re.findall(r'\[[^\]]*\]', p):
        m = REF.fullmatch(b)
        if not m or verses(m) is None:
            faults.append(f'{i}: bad reference {b}')
    for m in CITE.finditer(p):
        if m.group(1) not in LIB and m.group(1) not in SRC:
            faults.append(f'{i}: no source {m.group(1)}')
    if '"' in p:
        faults.append(f'{i}: straight quotation mark')
    marks = [(m.start(), m) for m in REF.finditer(p) if verses(m)] + \
            [(m.start(), m.groups()) for m in CITE.finditer(p) if m.group(1) in LIB or m.group(1) in SRC]
    marks.sort(key=lambda x: x[0])
    for q in re.finditer(r'“([^“”]+)”', p):
        if len(norm(q.group(1)).split()) < 3 or q.group(1)[0] == '~' or \
                (p[q.start() - 2:q.start()] == '**' and not re.match(r'\*\* \[', p[q.end():])):   # a bold Bible verse is checked
            continue
        after = [m for at, m in marks if at > q.end()][:2]
        if not any(holds(m, q.group(1)) for m in after):
            near = [f"{m.group(0)}: {verses(m)[:240]}" for m in after if not isinstance(m, tuple)][:1]
            faults.append(f'{i}: “{q.group(1)}” not found at ' + (' '.join(near) or str([m[0] for m in after])))


def to_html(p):
    p = split_refs(p).replace('“~', '“')
    cites = []

    def keep(m):
        i, name = m.groups()
        href = f'/library/read/?doc={i}' if i in LIB else SRC[i]['url']
        cites.append(f'<a href="{html.escape(href)}">{html.escape(name, quote=False)}</a>')
        return f'\x00{len(cites) - 1}\x00'

    def link(m):
        cites.append(f'<a href="{html.escape(m.group(1))}">{html.escape(m.group(2), quote=False)}</a>')
        return f'\x00{len(cites) - 1}\x00'
    p = CITE.sub(keep, LINK.sub(link, p))
    if p.startswith('- '):
        out = '<ul>' + ''.join(f'<li>{bp.to_html(x[2:].strip())[3:-4]}</li>' for x in p.split('\n')) + '</ul>'
    elif p.startswith('## '):
        out = f'<h2>{html.escape(p[3:], quote=False)}</h2>'
    else:
        out = bp.to_html(p.replace('\n', ' '))
    return re.sub('\x00(\\d+)\x00', lambda m: cites[int(m.group(1))], out)


def read(path, faults):
    for block in re.split(r'^# ', path.read_text(encoding='utf-8'), flags=re.M)[1:]:
        head, body = block.split('\n', 1)
        slug, title, question = [x.strip() for x in head.split('|')]
        a = {'slug': slug, 'title': title, 'question': question, 'body': []}
        for para in re.split(r'\n\s*\n', body.strip()):
            while para:
                m = re.match(rf'({"|".join(FIELDS)}): (.*)', para)
                if not m:
                    a['body'].append(para.strip())
                    break
                a[m.group(1).lower()] = m.group(2).strip()
                para = para[m.end():].lstrip('\n')
        for need in ('group', 'asked', 'keys', 'short', 'read'):
            if not a.get(need):
                faults.append(f'{slug}: no {need}')
                a[need] = ''
        yield a


def page_exists(href):
    """A local address must be a page, an article, a study or another written answer."""
    parts = href.strip('/').split('/')
    if parts[0] == 'biblepedia':
        return (ROOT / f'data/biblepedia/articles/{parts[1]}.json').exists()
    if parts[0] == 'library' and parts[1].startswith('read'):
        return href.split('doc=')[1] in LIB
    return (ROOT / f'src/pages/{"/".join(parts)}/index.astro').exists() or (ROOT / f'src/pages/{"/".join(parts)}.astro').exists()


def main():
    faults, out = [], []
    for f in sorted((ROOT / 'docs/plans/answers').glob('*.txt')):
        out += read(f, faults)
    slugs = [a['slug'] for a in out]
    nave = {x['slug'] for x in load(ROOT / 'data/topical/nave.json')} | {'deity-of-christ'}   # and one page of src/lib/answers-topics.mjs
    words, done = 0, []
    asked = {}
    for a in out:
        s = a['slug']
        if slugs.count(s) > 1:
            faults.append(f'{s}: written twice')
        if a.get('checked') and not CHECKED.fullmatch(a['checked']):
            faults.append(f"{s}: Checked must be a date, YYYY-MM-DD")
        if a['group'] not in GROUPS:
            faults.append(f"{s}: no group {a['group']}")
        for k in a['asked'].split(';'):
            if asked.setdefault(k.strip(), s) != s:
                faults.append(f"{s}: \"{k.strip()}\" already leads to {asked[k.strip()]}")
        keys = [k.strip() for k in a['keys'].split(';') if k.strip()]
        for k in keys:
            m = REF.fullmatch(f'[{k}]')
            if not m or verses(m) is None:
                faults.append(f'{s}: key passage {k} is not in the BSB')
        for p in a['body'] + [a[x] for x in ('short', 'differ', 'help') if a.get(x)]:
            check_text(s, p, faults)
            words += len(p.split())
            for m in LINK.finditer(p):
                am = re.fullmatch(r'/answers/([a-z0-9-]+)/', m.group(1))
                if not (am and (am.group(1) in slugs or am.group(1) in nave)) and not page_exists(m.group(1)):
                    faults.append(f'{s}: no page {m.group(1)}')
            # a pointer to another page ("see the page on X", "(see /answers/x/)") must be a link, so readers can follow it
            for m in re.finditer(r'\b(?:pages?|study) (?:on|about) (?!\x00|this site\b|a teaching\b)[^.;,]{0,40}|\(see /|\(/answers/', LINK.sub('\x00', p)):
                faults.append(f'{s}: page pointer without a link: "{m.group(0).strip()}" (write {{/answers/slug/|text}})')
        links = []
        for r in a['read'].split(';'):
            if '=' not in r:
                faults.append(f'{s}: bad link {r}')
                continue
            t, h = [x.strip() for x in r.split(' = ')]
            am = re.fullmatch(r'/answers/([a-z0-9-]+)/', h)
            if not (am and (am.group(1) in slugs or am.group(1) in nave)) and not page_exists(h):
                faults.append(f'{s}: no page {h}')
            links.append([t, h])
        used = list(dict.fromkeys(m.group(1) for p in a['body'] + [a.get('short', ''), a.get('differ', ''), a.get('help', '')]
                                  for m in CITE.finditer(p)))
        if any(f.startswith(f'{s}:') for f in faults):
            continue
        done.append({'slug': s, 'title': a['title'], 'question': a['question'], 'group': a['group'],
                     'asked': [k.strip() for k in a['asked'].split(';')], 'keys': keys, 'short': re.sub(r'[*]', '', LINK.sub(r'\2', a['short'])),
                     'shortHtml': to_html(a['short']), 'html': ''.join(to_html(p) for p in a['body']),
                     **({'differ': to_html(a['differ'])} if a.get('differ') else {}), **({'help': to_html(a['help'])} if a.get('help') else {}),
                     **({'checked': a['checked']} if a.get('checked') else {}),
                     'read': links,
                     'sources': [[LIB[i]['title'], f'/library/read/?doc={i}'] if i in LIB else [SRC[i]['title'], SRC[i]['url'], SRC[i].get('checked', '')]
                                 for i in used]})
    print('\n'.join(faults))
    print(f'{len(out)} answers, {words} words, {len(faults)} faults')
    if '--write' in sys.argv:
        if faults:
            sys.exit('nothing written')
        with open(ROOT / 'data/answers/written.json', 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps({'_doc': 'Built by scripts/add-answers.py from docs/plans/answers/*.txt; edit those.', 'groups': GROUPS, 'answers': done},
                               ensure_ascii=False, indent=1) + '\n')
        print('written')


if __name__ == '__main__':
    main()

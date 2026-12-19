#!/usr/bin/env python3
"""
import-fathers-library.py: the complete Gregory the Great, Morals on the Book of Job (Library of Fathers, 1844-50)
and Bede, Explanation of the Apocalypse (tr. E. Marshall, 1878) for the library, in place of the partial scans.

    python -I scripts/import-fathers-library.py EXTRA_DIR [--write]     (EXTRA_DIR: see fathers_direct.py)

Writes data/library/html/gregory-morals-job.html and bede-explanation-revelation.html and their index entries.
"""
import html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fathers_direct as F

LIB = F.ROOT + 'data/library/'
R = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX']
rom = lambda n: 'X' * (n // 10) + R[n % 10]
BOOKS = {}
for b in json.load(open(F.ROOT + 'data/bible/books.json', encoding='utf8')):
    for k in [b['name'], *b.get('abbrevs', [])]: BOOKS[k.lower().replace(' ', '').rstrip('.')] = b['name']
BOOKS.update({'ps': 'Psalms', 'cant': 'Song of Solomon', 'is': 'Isaiah', 'eccl': 'Ecclesiastes', 'eccles': 'Ecclesiastes', 'numb': 'Numbers', 'isai': 'Isaiah', 'jerem': 'Jeremiah', 'lament': 'Lamentations',
              'ephes': 'Ephesians', 'coloss': 'Colossians', 'galat': 'Galatians', 'philipp': 'Philippians', 'zach': 'Zechariah', 'zech': 'Zechariah', 'ezech': 'Ezekiel',
              'mich': 'Micah', 'malach': 'Malachi', 'habak': 'Habakkuk', 'zeph': 'Zephaniah', 'apoc': 'Revelation', 'exod': 'Exodus', 'deut': 'Deuteronomy',
              '1sam': '1 Samuel', '2sam': '2 Samuel', '1kings': '1 Kings', '2kings': '2 Kings', '1thess': '1 Thessalonians', '2thess': '2 Thessalonians'})


def rich(t):
    """Escape a paragraph and make its bracketed references links: [1 Cor. 3, 12]"""
    t = html.escape(t, quote=False)
    def ref(m):
        b = BOOKS.get(m[1].lower().replace(' ', '').replace('.', ''))
        return m[0] if not b else f'<a class="ref" data-ref="{b} {m[2]}:{m[3]}">{m[1]} {m[2]}, {m[3]}</a>'
    return re.sub(r'\[[^\]]{3,80}\]', lambda b: b[0] if re.search(r'Vulg|LXX|E\. ?V', b[0]) else
                  re.sub(r'((?:[1-3] ?)?[A-Z][a-z]+\.?) ?(\d{1,3})[,.:] ?(\d{1,3})(?=[^\d]|$)', ref, b[0]), t)


def section(head, body): return f'<section data-heading="{html.escape(head)}">\n<h2 class="lib-section__title">{html.escape(head)}</h2>\n' + '\n'.join(body) + '\n</section>\n'


def gregory(extra):
    F.gregory(extra); out = []
    for n, name in ((0, 'Epistle'), (0, 'Preface')):
        P = F.paras(f'{extra}/gregory/{name}.html'); i = next(k for k, p in enumerate(P) if re.match(r'(1|I)\. ', p) or len(p) > 400)
        P = [p for p in P[i:] if not re.fullmatch(r'\[?\w{1,8}\]\.?|BOOK I\.?|_+', p)]
        out.append(section({'Epistle': 'Epistle to Leander', 'Preface': 'The Preface'}[name], [f'<p>{rich(p)}</p>' for p in P]))
    for n, P in F.gregory_books(extra).items():
        firsts, parts, size = list(F.FIRST[n]), [[None, []]], 0
        if n == 1: parts[0][0] = (1, 1)
        for p in P:
            at = None
            if firsts and p == firsts[0][0]: at = firsts.pop(0)[1]
            if at and size > 70000: parts.append([at, []]); size = 0
            if at and not parts[-1][0]: parts[-1][0] = at
            if re.fullmatch(r'\[?\w{1,8}\]\.?|_+', p): continue
            if p.isupper() or re.fullmatch(r'\[.*INTERPRETATION.*\]', p): parts[-1][1].append(f'<h3>{html.escape(p.strip("[]").capitalize(), quote=False)}</h3>')
            else: parts[-1][1].append(f'<p><em>{rich(p)}</em></p>' if at and len(p) < 600 else f'<p>{rich(p)}</p>')
            size += len(p)
        assert not firsts, n
        for k, (at, body) in enumerate(parts):
            out.append(section(f'Book {rom(n)}{f", part {k + 1}" if len(parts) > 1 else ""} — from Job {at[0]}:{at[1]}', body))
    return ''.join(out)


def bede(extra):
    out = []
    for f, name in (('03.htm', 'Letter to Eusebius'),):
        P = F.paras(f'{extra}/bede/{f}'); i = next(k for k, p in enumerate(P) if p.startswith('To the Beloved'))
        j = next((k for k, p in enumerate(P) if p.startswith('Copyright ©')), len(P)); out.append(section(name, [f'<p>{rich(p)}</p>' for p in P[i:j]]))
    for c, P in sorted(F.bede_chapters(extra).items()): out.append(section(f'Revelation {c}', [f'<p>{rich(re.sub(r"^v[.] ", "", p))}</p>' for p in P]))
    return ''.join(out)


def main():
    extra = [a for a in sys.argv[1:] if a != '--write'][0]
    idx = open(LIB + 'index.json', encoding='utf8').read(); J = json.loads(idx)
    items = J if isinstance(J, list) else next(v for v in J.values() if isinstance(v, list))
    for wid, text, up in (('gregory-morals-job', gregory(extra), {
            'title': 'Morals on the Book of Job', 'desc': "Gregory's vast commentary, complete in 35 books, reading Job in its historical, allegorical and moral "
            'senses (Library of the Fathers, 1844–50).'}), ('bede-explanation-revelation', bede(extra), {})):
        n = text.count('<section'); S = [len(x) for x in text.split('</section>')[:-1]]
        print(wid, n, 'sections', len(re.sub('<[^>]+>', ' ', text).split()), 'words', text.count('class="ref"'), 'links; section sizes', min(S), max(S))
        e = next(x for x in items if x['id'] == wid); e.update(up); e['totalSections'] = n
        if up: e.pop('textType', None)
        if '--write' in sys.argv: open(LIB + f'html/{wid}.html', 'w', encoding='utf8', newline='\n').write(text)
    if '--write' in sys.argv: open(LIB + 'index.json', 'w', encoding='utf8', newline='\n').write(json.dumps(J, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__': main()

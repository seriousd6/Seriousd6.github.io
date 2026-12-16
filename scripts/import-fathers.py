#!/usr/bin/env python3
"""
import-fathers.py: build the "Church Fathers" commentary source (New Testament, Psalms and 17 other
Old Testament books) from human translations only.

    python -I scripts/import-fathers.py HCF_CLONE CCEL_DIR TERTULLIAN_DIR EXTRA_DIR [--write]

Inputs (not kept in the repository):
  HCF_CLONE       git clone (--no-checkout is enough) of github.com/HistoricalChristianFaith/Commentaries-Database:
                  excerpts filed by writer and verse. Its compilation is public domain, but it mixes old
                  translations with AI ones, so nothing is taken on its word.
  CCEL_DIR        ThML files from ccel.org: anf01-anf10, npnf101-npnf114, npnf201-npnf214, catena1, catena2
  TERTULLIAN_DIR  cyril-john.txt (Library of Fathers 43 and 48, 1874/1885) and cyril-luke.txt (Payne Smith, 1859),
                  plain text of the pages on tertullian.org
  EXTRA_DIR       the complete commentaries read by scripts/fathers_direct.py (its header lists them), and
                  editions/<name>/*.htm: more old translations from tertullian.org, named in EXTRA below
The Catena Aurea on Luke and John and Theodoret on Romans are read from data/commentary/cow-sources/.

An excerpt is kept only if at least 95% of its words stand in runs of five or more in one of those editions.
Left out on purpose: writers after 750; ANF 8 (forged papal letters, Clementine romances, gnostic excerpts);
spurious letters and the longer versions of Ignatius; works the editions mark dubious; dialogues and
disputations, where the speaker may be the opponent; councils. Also left out, though free on the web: Eusebius's
Preparation for the Gospel (mostly other men's words), Cyril's Five Tomes and That Christ is One (disputes), Origen
On Prayer (an unpublished translation of unknown standing), Jerome on Daniel (tr. 1958), Chrysostom Against the Jews.

Old Testament books are those where about 40% of the verses have a comment, and Ezekiel for Origen's homilies. Most
of their comments only quote the verse in a work on something else; the exceptions are Job and parts of Ezekiel,
Genesis, Ecclesiastes and Daniel. Every chapter of a listed book gets a file, if only to say there is no comment.

Writes data/commentary/fathers/<book>/<ch>.json:
  {"c": verses in the chapter,
   "n": [[writer, text, work and edition, 1 = comment on this passage | 0 = verse quoted in another work], ...],
   "v": {"16": [indexes into n], ...}}
Besides those complete commentaries, a verse keeps at most four comments per writer on the passage, and from other works two per writer, twelve in all.
"""
import array, bisect, collections, glob, html, json, os, re, subprocess, sys, tomllib, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fathers_direct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/') + '/'
OUT = ROOT + 'data/commentary/fathers/'
NT = ('matthew mark luke john acts romans 1corinthians 2corinthians galatians ephesians philippians colossians '
      '1thessalonians 2thessalonians 1timothy 2timothy titus philemon hebrews james 1peter 2peter 1john 2john 3john '
      'jude revelation').split()
OT = ('genesis exodus job proverbs ecclesiastes songofsolomon isaiah ezekiel daniel joel amos jonah micah habakkuk haggai '
      'zechariah malachi').split()
BOOKS = NT + ['psalms'] + OT
EXTRA = {'ambrose-letters': 'Library of Fathers, 1881', 'eusebius-proof': 'tr. W. J. Ferrar, 1920', 'eusebius-theophania': 'tr. S. Lee, 1843',
         'philocalia': 'tr. G. Lewis, 1911', 'irenaeus-demonstration': 'tr. J. A. Robinson, 1920', 'cyril-scholia': 'tr. P. E. Pusey, 1881',
         'chrysostom-four': 'tr. F. Allen, 1869', 'eusebius-easter': 'tr. A. Eastbourne, 2010', 'gregory-morals': 'Library of Fathers, 1844–50'}
# the collection's name -> the name the site shows; a writer not listed here is left out
NAMES = {
    'Alexander of Alexandria': '', 'Ambrose of Milan': '', 'Aphrahat the Persian Sage': 'Aphrahat', 'Apostolic Constitutions': '',
    'Arnobius of Sicca': '', 'Athanasius of Alexandria': 'Athanasius', 'Athenagoras of Athens': '', 'Augustine of Hippo': '',
    'Basil of Caesarea': 'Basil the Great', 'Bede': '', 'Clement of Alexandria': '', 'Clement of Rome': '',
    'Cyprian': 'Cyprian of Carthage', 'Cyril of Alexandria': '', 'Cyril of Jerusalem': '', 'Didache': '', 'Didymus the Blind': '',
    'Dionysius of Alexandria': '', 'Ephrem the Syrian': '', 'Epistle of Barnabas': '', 'Eusebius of Caesarea': '',
    'Gregory of Nazianzus': 'Gregory Nazianzen', 'Gregory of Nyssa': '', 'Gregory the Dialogist': 'Gregory the Great', 'Hegesippus': '',
    'Hilary of Poitiers': '', 'Hippolytus of Rome': '', 'Ignatius of Antioch': '', 'Irenaeus': '', 'Isidore of Pelusium': '',
    'Isidore of Seville': '', 'Jerome': '', 'John Cassian': '', 'John Chrysostom': '', 'John Damascene': 'John of Damascus',
    'Julius Africanus': '', 'Justin Martyr': '', 'Leo the Great': '', 'Lucius Caecilius Firmianus Lactantius': 'Lactantius',
    'Methodius of Olympus': '', 'Nemesius of Emesa': '', 'Origen of Alexandria': 'Origen', 'Papias of Hierapolis': '',
    'Peter Chrysologus': '', 'Peter of Alexandria': '', 'Polycarp of Smyrna': '', 'Pseudo-Chrysostom': '', 'Shepherd of Hermas': '',
    'Tertullian': '', 'Theodoret of Cyrus': 'Theodoret of Cyrrhus', 'Theodotus of Ancyra': '', 'Theonas of Alexandria': '',
    'Theophilus of Antioch': '', 'Titus of Bostra': '', 'Tyrannius Rufinus': 'Rufinus of Aquileia', 'Victorinus of Pettau': ''}
DROP = re.compile(r"Dubious and Spurious|Questionable Authority|Seventh Council of Carthage|Against the Pelagians|Dialogues?\b.*Eranistes|"
                  r"Dialogue with Trypho|Fortunatus|Letters of Petilian|Introductory|Prolegomena|Elucidation|Translator|Preface|"
                  r"Epistle to the (Tarsians|Antiochians|Philippians: Sp)|Epistle to Hero|IGNATIUS > (Epistle of Ignatius to|Epistle to) (the )?"
                  r"(Tarsians|Antiochians|Hero|Philippians|Mary)|Epistle (from|of) Maria|Matter is not uncreated")
MONTANIST = re.compile(r'^On (Modesty|Monogamy|Fasting)')
K = 5   # words in a run
KEEP = .95

def norm(s): return ''.join(ch for ch in unicodedata.normalize('NFKD',s) if not unicodedata.combining(ch)).lower().replace('æ','ae').replace('œ','oe')
TOK=re.compile(r'[a-z0-9]+')
def thml(p):
    x=open(p,encoding='utf8',errors='replace').read(); x=x[x.find('<ThML.body'):]
    x=re.sub(r'<note\b[^>]*/>','',x); 
    while True:
        y=re.sub(r'<note\b[^>]*>(?:(?!<note\b).)*?</note>','',x,flags=re.S)
        if y==x: break
        x=y
    out=[];n=0;st=[];heads=[]
    for m in re.finditer(r'<(/?)(\w+)([^>]*)>|([^<]+)',x):
        if m[4] is not None:
            t=html.unescape(m[4]).replace('\n',' '); out.append(t);n+=len(t)
        else:
            g=m[2]
            if re.match(r'div\d',g):
                if m[1]:
                    if st: st.pop()
                else:
                    t=re.search(r'\btitle="([^"]*)"',m[3]); st.append(html.unescape(t[1]) if t else '')
                heads.append((n,' > '.join(st)))
            if g in('p','br','l','verse','h1','h2','h3','h4','li','tr') or g.startswith('div'): out.append('\n');n+=1
    return ''.join(out),heads


def editions(ccel, tert, extra=None):
    """[(id, text, [(offset, title path)])]"""
    docs = [(os.path.basename(p)[:-4],) + thml(p) for p in sorted(glob.glob(ccel + '/*.xml'))
            if os.path.basename(p) not in ('anf08.xml', 'npnf214.xml')]
    assert len(docs) == 38, f'expected 38 CCEL volumes, found {len(docs)}'
    for n in ('cyril-john', 'cyril-luke'):
        docs.append((n, open(f'{tert}/{n}.txt', encoding='utf8').read(), [(0, n)]))
    for p in [f'catena-aurea/{b}' for b in ('matthew', 'mark', 'luke', 'john')] + ['theodoret-epistles/romans', 'victorinus-revelation/revelation']:
        j = json.load(open(ROOT + f'data/commentary/cow-sources/{p}.json', encoding='utf8'))
        o, n, h = [], 0, []
        for c in j:
            for v in j[c]:
                for e in j[c][v]:
                    t = html.unescape(re.sub('<[^>]+>', ' ', e['html'])) + '\n'
                    h.append((n, f"{p} > {c}:{v}")); o.append(t); n += len(t)
        docs.append((p, ''.join(o), h))
    for name in (EXTRA if extra else ()):
        files = sorted(glob.glob(f'{extra}/editions/{name}/*.htm')) if name != 'gregory-morals' else sorted(glob.glob(f'{extra}/gregory/Book*.html'))
        assert files, name
        o, n, h = [], 0, [(0, name)]
        for f in files:
            for t in fathers_direct.paras(f):
                if name == 'philocalia' and t.startswith('CHAP. '): h.append((n, f'{name} > {t}'))
                o.append(t + '\n'); n += len(t) + 1
        docs.append((name, ''.join(o), h))
    return docs


def verse_counts():
    vc = {}
    for b in BOOKS:
        d = json.load(open(ROOT + f'data/bible/KJV/{b}.json', encoding='utf8')); d = d.get('chapters', d)
        vc[b] = {int(c): len(v) for c, v in d.items() if str(c).isdigit()}
    return vc


def excerpts(hcf, vc):
    """Every excerpt by a listed writer on the New Testament or Psalms: [(writer, refs, text, title)]"""
    g = ['git', '-C', hcf, '-c', 'core.quotepath=off']
    ls = subprocess.run(g + ['ls-tree', '-r', '-z', 'HEAD'], capture_output=True, check=True).stdout.decode('utf8', 'replace').split('\0')
    it = [(l.split('\t')[0].split()[2], l.split('\t', 1)[1]) for l in ls if l.endswith('.toml') and '/' in l]
    it = [(h, f) for h, f in it if f.split('/')[0] in NAMES and not f.endswith('metadata.toml')]
    p = subprocess.run(g + ['cat-file', '--batch'], input='\n'.join(h for h, _ in it).encode(), capture_output=True, check=True).stdout
    pos, out = 0, []
    for h, f in it:
        e = p.index(b'\n', pos); n = int(p[pos:e].split()[2]); b = p[e + 1:e + 1 + n]; pos = e + 2 + n
        m = re.match(r'(.+?) (\d+)_(\d+)(?:-(?:(\d+)_)?(\d+))?\.toml$', f.split('/', 1)[1])
        if not m: continue
        bk = re.sub(r'\W', '', m[1].lower()); bk = {'psalm': 'psalms'}.get(bk, bk)
        if bk not in vc: continue
        c, v = int(m[2]), int(m[3]); c2 = int(m[4] or c); v2 = int(m[5] or v)
        refs = [(bk, k, x) for k in range(c, c2 + 1)
                for x in range(v if k == c else 1, (v2 if k == c2 else vc[bk].get(k, 0)) + 1) if x <= vc[bk].get(k, 0)]
        if not refs or len(refs) > 60: continue
        who = f.split('/')[0]
        for q in tomllib.loads(b.decode('utf8')).get('commentary', []):
            out.append((NAMES[who] or who, refs, html.unescape(str(q['quote'])), str(q.get('source_title', ''))))
    return out


def match(Q, docs):
    """For each excerpt: (share of its words found, document, title path, offset) in the best edition."""
    toks = [TOK.findall(norm(q[2])) for q in Q]
    want = collections.defaultdict(list)
    for q, t in enumerate(toks):
        if len(t) >= 10:
            for k in range(0, len(t) - K + 1, 7): want[hash(tuple(t[k:k + K]))].append(q)
    votes, D = collections.defaultdict(collections.Counter), []
    for di, (name, txt, h) in enumerate(docs):
        T, P = [], array.array('q')
        for m in re.finditer(r'[^\W_]+', txt):
            for z in TOK.findall(norm(m[0])): T.append(sys.intern(z)); P.append(m.start())
        D.append((T, P))
        for k in range(len(T) - K + 1):
            z = want.get(hash(tuple(T[k:k + K])))
            if z and len(z) < 400:
                for q in z: votes[q][di, k // 400] += 1
    starts, res = [[x[0] for x in d[2]] for d in docs], []
    for q, t in enumerate(toks):
        best = None
        grams = {tuple(t[k:k + K]) for k in range(len(t) - K + 1)}
        for (di, b), _ in (votes[q].most_common(4) if q in votes else []):
            T, P = D[di]
            pos = [k for k in range(max(0, b * 400 - len(t) - 50), min(len(T), b * 400 + 450 + len(t)) - K + 1) if tuple(T[k:k + K]) in grams]
            if not pos: continue
            W, cov = {tuple(T[k:k + K]) for k in pos}, [False] * len(t)
            for k in range(len(t) - K + 1):
                if tuple(t[k:k + K]) in W: cov[k:k + K] = [True] * K
            if not best or sum(cov) / len(t) > best[0]:
                best = (sum(cov) / len(t), di, P[pos[0]])
        if best:
            di = best[1]; i = bisect.bisect_right(starts[di], best[2]) - 1
            res.append((best[0], docs[di][0], docs[di][2][i][1], best[2], starts[di][i]))
        else: res.append(None)
    return res


def opponent(path, off, start, text, quote):
    """True where the words belong to someone the writer is answering, or to a later hand."""
    if 'Faustus' in path:
        m = re.findall(r'(Faustus said|Augustine? replied)', text[max(0, off - 40000):off + 40])
        return bool(m) and m[-1] == 'Faustus said'
    if path.startswith('IGNATIUS'):  # each chapter prints the shorter version, then the longer
        end = text.find('\nChapter ', start + 40)
        paras = [p for p in text[start:end].split('\n') if len(p) > 60 and not p.startswith('Chapter')]
        short = TOK.findall(norm(' '.join(paras[:max(1, len(paras) // 2)]))); t = TOK.findall(norm(quote))
        runs = {tuple(short[k:k + K]) for k in range(len(short) - K + 1)}
        return sum(tuple(t[k:k + K]) in runs for k in range(len(t) - K + 1)) < .85 * (len(t) - K + 1)
    return False


ROMAN_BOOK = [('1 Timothy', '1timothy'), ('2 Timothy', '2timothy'), ('Titus', 'titus'), ('Philemon', 'philemon'), ('Philippians', 'philippians'),
              ('Colossians', 'colossians'), ('First Thessalonians', '1thessalonians'), ('2 Thessalonians', '2thessalonians'),
              ('Ephesians', 'ephesians'), ('Galatians', 'galatians'), ('First Corinthians', '1corinthians'), ('Second Corinthians', '2corinthians'),
              ('Hebrews', 'hebrews'), ('Gospel of St. John', 'john'), ('Acts', 'acts'), ('Romans', 'romans')]


ON_BOOK = {b: re.compile(x) for b, x in {
    'genesis': r'Hex(aë|æ|ae)meron|Creation of the World|Fragments[^|]*On Genesis|Making of Man',
    'proverbs': r'(Fragments|Commentar)[^|]*On (the )?Proverbs', 'ecclesiastes': r'Beginning of Ecclesiastes|Metaphrase',
    'songofsolomon': r'(Fragments|Commentar)[^|]*On the Song', 'isaiah': r'(Fragments|Commentar)[^|]*On Isaiah',
    'ezekiel': r'(Fragments|Commentar)[^|]*On Ezekiel',
    'daniel': r'(Fragments|Scholia|Commentar)[^|]*(On|of) (the visions of )?Daniel|Seventy Weeks|On Susannah|Song of the Three'}.items()}


def about(doc, path, book, title):
    """Is the work itself a comment on this book?"""
    gospels = ('matthew', 'mark', 'luke', 'john')
    if doc in ('catena1', 'catena2') or doc.startswith('catena-aurea'): return book in gospels
    if doc in ('cyril-john', 'cyril-luke'): return book == doc[6:]
    if doc.startswith(('theodoret-epistles', 'victorinus-revelation')): return book == doc.split('/')[1]
    if doc == 'npnf108': return book == 'psalms'
    if doc == 'npnf107': return book == ('1john' if 'First Epistle of John' in path else 'john' if 'Tractates' in path else '')
    if doc == 'npnf106': return book in gospels
    if doc == 'npnf110': return book == 'matthew'
    if doc in ('npnf111', 'npnf112', 'npnf113', 'npnf114'):
        # the last matching part of the path names the work
        for part in reversed(path.split(' > ')):
            for n, b in ROMAN_BOOK:
                if n in part: return b == book
        return False
    if doc == 'anf09': return book == ('john' if 'Commentary on the Gospel of John' in path.split(' > ')[-1] + path and 'Matthew' not in path else 'matthew')
    if doc == 'npnf209': return book == 'psalms' and 'Homilies on Psalms' in path
    if doc == 'anf07': return book == 'revelation' and 'Apocalypse' in path
    if doc == 'anf02' and 'Cassiodorus' in title: return True
    if book in OT: return bool(ON_BOOK.get(book) and ON_BOOK[book].search(path + ' | ' + title))
    return False


def edition(doc):
    m = re.match(r'anf(\d\d)$', doc)
    if m: return f'Ante-Nicene Fathers {int(m[1])}'
    m = re.match(r'npnf(\d)(\d\d)$', doc)
    if m: return f'Nicene and Post-Nicene Fathers, series {m[1]}, vol. {int(m[2])}'
    if doc in EXTRA: return EXTRA[doc]
    if 'catena' in doc: return 'tr. J. H. Newman, 1841'
    return {'cyril-john': 'Library of Fathers, 1874 and 1885', 'cyril-luke': 'tr. R. Payne Smith, 1859'}.get(doc, 'older English translation')


def clean_title(t):
    t = re.sub(r'\s+', ' ', t).strip(' .')
    if t.isupper(): t = t.title().replace(' Of ', ' of ').replace(' The ', ' the ')
    return t.replace('Catena Aurea by Aquinas', 'quoted in Aquinas, Catena Aurea')


def main():
    write = '--write' in sys.argv
    hcf, ccel, tert, extra = [a for a in sys.argv[1:] if a != '--write']
    vc = verse_counts(); docs = editions(ccel, tert, extra); text = {d[0]: d[1] for d in docs}
    Q = excerpts(hcf, vc); R = match(Q, docs)
    stats, by = collections.Counter(), collections.defaultdict(list)
    for (who, refs, quote, title), r in zip(Q, R):
        stats['excerpts read'] += 1
        if not r or r[0] < KEEP: stats['not in an older edition'] += 1; continue
        _, doc, path, off, start = r
        if DROP.search(path) or DROP.search(title) or path.startswith('Archelaus'): stats['left out: dubious, dialogue or front matter'] += 1; continue
        if opponent(path, off, start, text[doc], quote): stats['left out: an opponent or a later version'] += 1; continue
        if doc == 'gregory-morals' and refs[0][0] == 'job': stats['left out: Gregory on Job, taken whole below'] += 1; continue
        body = '<br>'.join(html.escape(re.sub(r'\s+', ' ', p).strip(), quote=False) for p in re.split(r'\n\s*\n', quote) if p.strip())
        here = about(doc, path, refs[0][0], title)
        if not here and not 60 <= len(body) <= 3000: stats['left out: too long or short for a passing quotation'] += 1; continue
        cite = clean_title(title) + (', written after he joined the Montanists' if who == 'Tertullian' and MONTANIST.match(title) else '')
        item = [who, body, f'{cite} ({edition(doc)})', int(here)]
        for b, c, v in refs: by[b, c, v].append(item)
    whole = set()
    for who, b, refs, P, work, ed in fathers_direct.direct(extra)[0]:
        P = [html.escape(p.lstrip(' ,;'), quote=False) for p in P]
        if b == 'job' and len(P) > 1 and len(P[0]) < 420: P[0] = f'<em>{P[0]}</em>'
        item = [who, '<br>'.join(P), f'{work} ({ed})', 1]; whole.add(id(item)); stats['from complete commentaries'] += 1
        for c, v in refs: by[b, c, v].append(item)
    files, kept = collections.defaultdict(dict), set()
    for (b, c, v), items in by.items():
        chosen = []
        for it in sorted(items, key=lambda x: (id(x) not in whole, -x[3], 'Catena' in x[2], abs(len(x[1]) - 900) if not x[3] else 0)):
            w = set(TOK.findall(norm(it[1])))
            same = [x for x in chosen if x[0] == it[0]]
            if id(it) in whole: chosen.append(it); continue
            if any(len(w & set(TOK.findall(norm(x[1])))) > .8 * min(len(w), len(set(TOK.findall(norm(x[1]))))) for x in same): continue
            if sum(x[3] == it[3] for x in same) >= (4 if it[3] else 2): continue
            if not it[3] and sum(not x[3] for x in chosen) >= 12: continue
            chosen.append(it)
        files[b, c][v] = chosen
    for b in OT:
        for c in vc[b]: files[b, c]
    for (b, c), vs in sorted(files.items()):
        n, idx, v_out = [], {}, {}
        for v in sorted(vs):
            for it in vs[v]:
                if id(it) not in idx: idx[id(it)] = len(n); n.append(it)
            v_out[str(v)] = [idx[id(it)] for it in vs[v]]; kept.update(id(it) for it in vs[v])
        stats['here'] += sum(x[3] for x in n); stats['elsewhere'] += sum(not x[3] for x in n)
        if write:
            os.makedirs(OUT + b, exist_ok=True)
            json.dump({'c': vc[b][c], 'n': n, 'v': v_out}, open(f'{OUT}{b}/{c}.json', 'w', encoding='utf8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
    print(dict(stats)); print('kept', len(kept))
    tot = sum(sum(vc[b].values()) for b in BOOKS); print('verses with a comment', len(by), 'of', tot, round(len(by) / tot, 3))
    for b in BOOKS: print(' ', b, sum(1 for x in by if x[0] == b), '/', sum(vc[b].values()), end=';')
    print(); print(collections.Counter(i[0] for vs in files.values() for x in vs.values() for i in x).most_common())


if __name__ == '__main__':
    main()

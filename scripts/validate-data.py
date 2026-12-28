"""
Data-integrity checks for the Bible study site. Fast, high-signal assertions over the
data the app depends on — the kind of breakage that is invisible in code review but
breaks the live site (a father with no article, an out-of-range red-letter verse, a
stale offline manifest pointing at a missing file).

Run from repo root:  python3 scripts/validate-data.py
Exits non-zero on any FAIL, so it can gate CI. Add checks as features grow.
"""

import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).parent.parent
fails = []
def check(ok, msg):
    print(('  ok  ' if ok else 'FAIL  ') + msg)
    if not ok:
        fails.append(msg)


def load(p):
    return json.loads((ROOT / p).read_text(encoding='utf-8'))


# 1 — Key index/manifest files parse as JSON.
print('\n[1] core JSON parses')
for p in ['data/biblepedia/index.json', 'data/biblepedia/links.json', 'data/library/index.json',
          'data/red-letter.json', 'data/offline-manifest.json',
          'data/maps/regions.json',                  # canonical region geometry
          'data/sections-index.json', 'data/sections-aliases.json', 'data/sections-body.json',  # topical search
          'data/commentary/cow/john/1.json']:   # per-chapter served Cloud of Witnesses file
    try:
        load(p); check(True, p)
    except Exception as e:
        check(False, f'{p}: {e}')


# 2 — Cloud of Witnesses: every Father in _CATENA_ROWS has a Biblepedia article whose
#     slug matches cowSlug(). This is the exact gap that left names linking to nothing.
print('\n[2] Cloud of Witnesses father → Biblepedia article coverage')
core = (ROOT / 'assets/js/core.js').read_text()
block = core[core.find('var _CATENA_ROWS'):core.find('export var CATENA_FATHERS')]
displays = re.findall(r"\['([^']+)','[^']*','[^']*',\[", block)
slug = lambda n: re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')
art = ROOT / 'data/biblepedia/articles'
missing = [d for d in displays if not (art / f'{slug(d)}.json').exists()]
check(not missing, f'{len(displays)} fathers, missing articles: {missing}')
# A voice whose name is not in _CATENA_ROWS shows with no date or tradition and no era heading.
known = {n for row in re.findall(r",\[([^\]]+)\]\]", block) for n in re.findall(r"'([^']+)'", row)}
# Fathers with no Biblepedia article (_FATHER_ROWS) carry a date and tradition too (Step 8 item 3 puts some in the catena).
known |= {n.lower() for n in re.findall(r"\['([^']+)','[^']*','[^']*'\]", core[core.find('var _FATHER_ROWS'):core.find('_FATHER_ROWS.forEach')])}
unknown = {n for f in (ROOT / 'data/commentary/cow').glob('*/*.json')
           for n in re.findall(r'<p><strong>([^:<]+):</strong>', f.read_text(encoding='utf-8')) if n.strip().lower() not in known}
check(not unknown, f'every voice in the data has a date and tradition; unknown: {sorted(unknown)}')
# The Church Fathers source (scripts/import-fathers.py): every writer has a row, every pointer an entry.
rows = {n.lower() for n in displays + re.findall(r"\['([^']+)','[^']*','[^']*'\]", core[core.find('var _FATHER_ROWS'):core.find('_FATHER_ROWS.forEach')])}
bad, n_f = set(), 0
for f in (ROOT / 'data/commentary/fathers').glob('*/*.json'):
    d = json.loads(f.read_text(encoding='utf-8')); n_f += 1
    bad |= {e[0] for e in d['n'] if e[0].lower() not in rows or len(e) != 4 or not e[1] or not e[2]}
    if any(not 1 <= int(v) <= d['c'] or not ix or max(ix) >= len(d['n']) for v, ix in d['v'].items()): bad.add(str(f))
check(n_f > 400 and not bad, f'{n_f} Church Fathers chapters; bad: {sorted(bad)[:8]}')


# 3 — Red-letter ranges are well-formed and within each chapter's verse count.
print('\n[3] red-letter ranges valid & in-range')
rl = load('data/red-letter.json')
bad = []
for speaker, books in rl.items():
    for book, chapters in books.items():
        ilp = ROOT / 'data/interlinear' / f'{book}.json'
        inv = json.loads(ilp.read_text()) if ilp.exists() else None
        for ch, ranges in chapters.items():
            maxv = max((int(v) for v in inv[ch]), default=0) if (inv and ch in inv) else 10**6
            for r in ranges:
                if not (isinstance(r, list) and len(r) == 2 and 1 <= r[0] <= r[1] <= maxv):
                    bad.append(f'{speaker} {book} {ch} {r}')
check(not bad, f'{sum(len(c) for b in rl.values() for c in b.values())} ranges; bad: {bad[:8]}')
# The phrase files count characters in a version's verse text, so a text update needs a rebuild
# (scripts/build-red-letter.py); this catches offsets that no longer fit.
for rlp in sorted((ROOT / 'data/red-letter').glob('*.json')):
    bad, n = [], 0
    for book, chapters in json.loads(rlp.read_text(encoding='utf-8')).items():
        text = json.loads((ROOT / 'data/bible' / rlp.stem / f'{book}.json').read_text(encoding='utf-8'))['chapters']
        for ch, verses in chapters.items():
            for v, spans in verses.items():
                n += 1
                got = text.get(ch, {}).get(v)
                if got is None:
                    bad.append(f'{book} {ch}:{v} is not in this version')
                elif spans != 1 and any(not 0 <= a < b <= len(got) for a, b in spans):
                    bad.append(f'{book} {ch}:{v} {spans}')
    check(not bad, f'red-letter phrases {rlp.stem}: {n} verses; bad: {bad[:5]}')


# 3b — Every Biblepedia merge is applied: an unapplied one shows readers the same subject twice, or loses it.
print('\n[3b] Biblepedia merges applied')
import subprocess
res = subprocess.run([sys.executable, str(ROOT / 'scripts/apply-biblepedia-merges.py'), '--check'], capture_output=True, text=True)
check(res.returncode == 0, 'merges.json and umbrellas.json match the index' if res.returncode == 0 else (res.stdout + res.stderr)[:400])


# 4 — Offline manifest points only at files that exist (sample-safe: checks all paths).
print('\n[4] offline manifest references exist')
man = load('data/offline-manifest.json')
absent = []
for g in man['groups']:
    for f in g['files']:
        if not (ROOT / f).exists():
            absent.append(f)
            if len(absent) > 8:
                break
check(not absent, f'{sum(g["count"] for g in man["groups"])} files; absent: {absent[:8]}')
res = subprocess.run([sys.executable, str(ROOT / 'scripts/build-offline-manifest.py'), '--check'], capture_output=True, text=True, encoding='utf-8')
check(res.returncode == 0, (res.stdout + res.stderr).strip()[:400])   # and every data file a page reads is in its category


# 5 — Served Cloud of Witnesses commentary is per-chapter HTML-string files {v:str}.
#     Commentary is now split into data/commentary/{src}/{book}/{ch}.json (split-commentary.py
#     / cow-merge.py) so a verse tap fetches one chapter, not the whole (up to 14 MB) book.
print('\n[5] Cloud of Witnesses served shape (per-chapter)')
for book in ['matthew', 'mark', 'luke', 'john']:
    bookdir = ROOT / 'data/commentary/cow' / book
    if not bookdir.is_dir():
        continue
    chfiles = sorted(bookdir.glob('*.json'))
    nverses, ok = 0, bool(chfiles)
    for cf in chfiles:
        ch = json.loads(cf.read_text())
        if not all(isinstance(v, str) and v for v in ch.values()):
            ok = False
        nverses += len(ch)
    check(ok, f'{book}: {len(chfiles)} chapter files, {nverses} verse keys, all str')


# The Hebrew and Greek Bible is built from the interlinear; a tapped word is found by looking for its words in order.
print('\n[original] every interlinear word stands in the Hebrew or Greek text, in order')
import importlib.util
_spec = importlib.util.spec_from_file_location('original', ROOT / 'scripts/build-original-bible.py')
_orig = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_orig)
bad, n = [], 0
for p in sorted((ROOT / 'data/interlinear').glob('*.json')):
    text = load(f'data/bible/HEB-GRK/{p.name}')['chapters']
    for ch, verses in json.loads(p.read_text(encoding='utf-8')).items():
        for v, tokens in verses.items():
            got, pos = text.get(ch, {}).get(v, ''), 0
            if not got:
                bad.append(f'{p.stem} {ch}:{v} is missing')
            for t in tokens:
                if t.get('w'):
                    w = _orig.clean(t['w'])
                    at = got.find(w, pos)
                    n += 1
                    if at < 0:
                        bad.append(f'{p.stem} {ch}:{v} {t["s"]}')
                    else:
                        pos = at + len(w)
check(not bad, f'{n} words; bad: {bad[:5]}')


# The interlinear: every word has its form and parsing, and every place it points to is inside the verse.
print('\n[interlinear] words, parsing and places in each version')
parsing = {k: set(v) for k, v in load('data/grammar/parsing.json').items()}
strongs = set(load('data/strongs/greek.json')) | set(load('data/strongs/hebrew.json'))
bad, total, unparsed = [], 0, 0
for p in sorted((ROOT / 'data/interlinear').glob('*.json')):
    words, align = json.loads(p.read_text(encoding='utf-8')), load(f'data/interlinear/align/{p.name}')
    bibles = {}
    for v in ('BSB', 'MSB', 'LSV', 'WEB', 'KJV', 'ASV'):
        b = ROOT / f'data/bible/{v}/{p.name}'
        bibles[v] = json.loads(b.read_text(encoding='utf-8'))['chapters'] if b.exists() else {}
    for ch, verses in words.items():
        for v, tokens in verses.items():
            at = f'{p.stem} {ch}:{v}'
            total += len(tokens)
            for t in tokens:
                if t['s'] and t['s'] not in strongs:
                    bad.append(f'{at}: unknown number {t["s"]}')
                if 'w' not in t:
                    unparsed += 1
                elif any(c not in parsing['hebrew' if t['s'][:1] == 'H' or re.search('[\u0590-\u05ff]', t['w']) else 'greek'] for c in t['p'].split(' | ') if c):
                    bad.append(f'{at}: parsing {t["p"]} not explained')
            for ver, spans in align.get(ch, {}).get(v, {}).items():
                if len(spans) != len(tokens):
                    bad.append(f'{at}: {ver} has {len(spans)} places for {len(tokens)} words')
                if ver != 'K':
                    size = len(bibles[ver].get(ch, {}).get(v, ''))
                    if any(s and (s[0] < 0 or s[1] < 1 or s[0] + s[1] > size) for s in spans):
                        bad.append(f'{at}: a place outside the {ver} text')
check(not bad and total > 440000 and unparsed < 600, f'{total} words, {unparsed} without a parsed form, {len(bad)} faults {bad[:5]}')

# Key-word studies: every verse offered really has the word, and every verse mentioned exists.
print('\n[studies] key-word studies')
studies, bad, bsb = load('data/strongs/studies.json'), [], {}
for code, s in studies.items():
    have = set(load(f'data/strongs/refs/{code.lower()}.json')['refs'])
    bad += [f'{code}: {r} does not have the word' for r in s['see'] if r not in have]
    for book, ch, v in re.findall(r'((?:[123] )?[A-Z][a-z]+) (\d+):(\d+)', s['mean'] + ' ' + s['note']):
        b = 'psalms' if book == 'Psalm' else book.lower().replace(' ', '')
        if b not in bsb:
            bsb[b] = load(f'data/bible/BSB/{b}.json')['chapters']
        if v not in bsb[b].get(ch, {}):
            bad.append(f'{code}: no such verse {book} {ch}:{v}')
check(not bad, f'{len(studies)} words, {len(bad)} faults {bad[:5]}')

# Christian responses (plan 7.1): every quotation stands in its polemic, every note and panel is in place.
print('\n[responses] Christian response layer')
import subprocess
got = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'scripts' / 'build-christian-responses.py'), '--check'],
                     capture_output=True, text=True, encoding='utf-8')
for line in (got.stdout + got.stderr).splitlines():
    print('      ' + line)
check(got.returncode == 0, 'build-christian-responses.py --check')

# The World in Each Age (data/maps/world-ages.json): ages are timeline eras, shapes and points sane.
print('\n[world] The World in Each Age')
wa = load('data/maps/world-ages.json')
eras = {e['id'] for e in load('data/timeline/events.json')['eras']}
ch_eras = {e['id'] for e in load('data/timeline/church-events.json')['eras']}
lib = {w['id'] for w in load('data/library/index.json')}
reg = {r['id'] for r in load('data/maps/regions.json')['regions']}
bad = []
for a in wa['ages']:
    if a['id'] not in (ch_eras if a.get('kind') == 'church' else eras): bad.append(f"age {a['id']} is not a timeline era")
    for e in a.get('alsoEras', []):
        if e not in ch_eras | eras: bad.append(f"{a['id']}: alsoEras {e}")
    for k in ('label', 'span', 'summary', 'center', 'zoom'):
        if not a.get(k): bad.append(f"{a['id']}: no {k}")
    for pw in a['powers']:
        if pw.get('region') and pw['region'] not in reg: bad.append(f"{a['id']}/{pw['name']}: region {pw['region']}")
        rings = pw.get('rings') or [pw.get('coords') or []]
        if not pw.get('region') and any(len(r) < 4 for r in rings): bad.append(f"{a['id']}/{pw['name']}: no shape")
        pts = [q for r in rings for q in r]
        if any(not (-90 <= la <= 90 and -180 <= lo <= 180) for la, lo in pts): bad.append(f"{a['id']}/{pw['name']}: coords")
        if not (pw.get('name') and pw.get('years') and pw.get('desc') and re.fullmatch(r'#[0-9a-f]{6}', pw.get('color', ''))): bad.append(f"{a['id']}/{pw.get('name')}: fields")
    for kind in ('events', 'places', 'seats', 'councils'):
        for it in a.get(kind, []):
            if not (it.get('name') and (it.get('desc') or kind == 'councils') and -90 <= it['lat'] <= 90 and -180 <= it['lon'] <= 180): bad.append(f"{a['id']}/{it.get('name')}")
            if kind in ('events', 'councils') and not it.get('year'): bad.append(f"{a['id']}/{it['name']}: no year")
            if kind == 'councils' and not (it.get('why') and it.get('found') and it.get('standing')): bad.append(f"{a['id']}/{it['name']}: council fields")
            bad += [f"{a['id']}/{it['name']}: library {x}" for x in it.get('library', []) if x not in lib]
    for it in a['powers'] + a['events'] + a['places'] + a.get('seats', []) + a.get('councils', []):
        for r in it.get('refs', []):
            if not re.fullmatch(r'(?:[1-3] )?[A-Z][a-z]+(?: of [A-Z][a-z]+)? \d+:\d+(?:-\d+)?', r): bad.append(f"{a['id']}/{it['name']}: ref {r}")
check(not bad, f"{len(wa['ages'])} ages; problems: {bad[:8]}")

# "Start with this" (Step 8): each box names a known Cloud of Witnesses voice and quotes it.
print('\n[cow-start] start-with-this boxes')
_core = (ROOT / 'assets/js/core.js').read_text(encoding='utf-8')
_voices = {m.lower() for m in re.findall(r"\['([^']+)','[^']*','[^']*',\[", _core)}
_voices |= {v.lower() for m in re.findall(r"\[([^\]]*)\]\]", _core) for v in re.findall(r"'([^']+)'", m)}
_voices |= {m.lower() for m in re.findall(r"\['([^']+)','[A-Z][a-z]+','[^']*'\]", _core)}
bad, n = [], 0
for f in sorted((ROOT / 'data/commentary/cow-start').glob('*/*.json')) if (ROOT / 'data/commentary/cow-start').exists() else []:
    for v, e in json.loads(f.read_text(encoding='utf-8')).items():
        n += 1
        where = f'{f.parent.name}/{f.stem}:{v}'
        if not v.isdigit(): bad.append(f'{where}: verse key')
        # A key whose verses hold only cross-reference stubs has no start line (checkstart_all.py checks the claim).
        if e == {'none': 'stub-only'}: continue
        if not isinstance(e, dict) or str(e.get('voice', '')).strip().lower() not in _voices: bad.append(f'{where}: voice {e.get("voice") if isinstance(e, dict) else e}')
        if not isinstance(e, dict) or not isinstance(e.get('text'), str) or not e['text'].strip() or '<' in e['text']: bad.append(f'{where}: text')
check(not bad, f'{n} boxes; problems: {bad[:8]}')

# Connections (Step 10): echoes use the six types, one entry per verse and target, real targets.
print('\n[echoes] connections')
_SIX = {'quote', 'allusion', 'fulfillment', 'type', 'theme', 'parallel'}
_bnames = {b['name'] for b in (lambda x: x if isinstance(x, list) else x['books'])(load('data/bible/books.json'))} | {'Psalm', '1 Enoch'} | {b['name'] for b in (lambda x: x if isinstance(x, list) else x.get('books', x))(load('data/apocrypha-books.json'))}
bad, n = [], 0
for f in sorted((ROOT / 'data' / 'echoes').glob('*.json')):
    for ch, vs in json.loads(f.read_text(encoding='utf-8')).items():
        for v, items in vs.items():
            seen = set()
            for it in items:
                n += 1
                where = f'{f.stem} {ch}:{v}'
                if it.get('type') not in _SIX: bad.append(f'{where}: type {it.get("type")}')
                if it.get('target') in seen: bad.append(f'{where}: twice {it.get("target")}')
                seen.add(it.get('target'))
                m = re.match(r'(.+?) \d+(?::\d+)?', it.get('target') or '')
                if not m or m.group(1) not in _bnames: bad.append(f'{where}: target {it.get("target")}')
                if not (it.get('note') or '').strip(): bad.append(f'{where}: no note')
check(not bad, f'{n} echoes; problems ({len(bad)}): {bad[:8]}')

# NT quotations of the OT (Step 10): known kinds, unique ids, plain short notes.
print('\n[quotations] NT quotations of the OT')
_KINDS = {'direct-predictive', 'typological', 'typological-predictive', 'applicational', 'scriptural-proof'}
bad, ids = [], set()
_qs = load('data/ot-in-nt/quotations.json')
for q in _qs:
    w = q.get('id', '?')
    if w in ids: bad.append(f'{w}: id twice')
    ids.add(w)
    if q.get('fulfillment_type') not in _KINDS: bad.append(f'{w}: kind {q.get("fulfillment_type")}')
    for k in ('nt_ref', 'ot_ref'):
        if not re.search(r'\d+:\d+', q.get(k) or ''): bad.append(f'{w}: {k}')
    note = (q.get('interpretation_note') or '').strip()
    if not note: bad.append(f'{w}: no note')
    if q.get('drafted') and ('<' in note or len(note.split()) > 80): bad.append(f'{w}: drafted note not short plain text')
    if q.get('lxx_english') and not q.get('lxx_ref'): bad.append(f'{w}: Septuagint text without its reference')
check(not bad, f'{len(_qs)} quotations; problems: {bad[:8]}')

# Cross-reference reasons (Step 10): the shared-word reasons match the word data.
print('\n[crossrefs] reasons for the strongest links')
got = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'scripts' / 'build-crossref-reasons.py'), '--check'],
                     capture_output=True, text=True, encoding='utf-8')
print('      ' + (got.stdout + got.stderr).strip()[-300:])
check(got.returncode == 0, 'build-crossref-reasons.py --check')

# Reference encyclopedias (plan §5, wave 5): registry, term indexes and gzip shards agree.
print('\n[encyclopedia] reference encyclopedias')
got = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'scripts' / 'import-encyclopedias.py'), 'check'],
                     capture_output=True, text=True, encoding='utf-8')
for line in (got.stdout + got.stderr).splitlines():
    print('      ' + line)
check(got.returncode == 0, 'import-encyclopedias.py check')

# The Biblical Illustrator: index and chapter files agree, every tag closes.
print('\n[illustrator] The Biblical Illustrator')
got = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'scripts' / 'import-illustrator.py'), 'check'],
                     capture_output=True, text=True, encoding='utf-8')
for line in (got.stdout + got.stderr).splitlines():
    print('      ' + line)
check(got.returncode == 0, 'import-illustrator.py check')

print('\n[lexicons] Thayer and Brown-Driver-Briggs')
got = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'scripts' / 'import-lexicons.py'), 'check'],
                     capture_output=True, text=True, encoding='utf-8')
print('      ' + got.stdout.strip().replace('\n', '\n      '))
check(got.returncode == 0, 'import-lexicons.py check')

# Reference links (refs and concepts, B5): data already linked stays linked; new text must come
# through scripts/link-refs.py. Counts against scripts/plain-refs-baseline.json.
print('\n[plain-refs] Bible references in linked data are links')
got = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'scripts' / 'check-plain-refs.py')],
                     capture_output=True, text=True, encoding='utf-8')
for line in (got.stdout + got.stderr).splitlines():
    print('      ' + line)
check(got.returncode == 0, 'check-plain-refs.py: no new plain references in linked data')

print()
if fails:
    print(f'{len(fails)} FAILURE(S)')
    sys.exit(1)
print('all data checks passed')

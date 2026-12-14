#!/usr/bin/env python3
"""Draft Full Treatment chapters (data/commentary/exposition/<book>/<ch>.json) on a LOCAL model.

Why local: the Book Treatment loop is ~1,100 chapters of bulk drafting, and the owner's
standing rule is that bulk work runs on local models (Ollama on the PC GPU), with frontier
time kept for review. This script is the drafting half of that split.

Grounding rails — a 12B model will happily invent a scholar's opinion, so the contract is
narrower than docs/agents/book-commentary-loop.md allows a frontier writer:

* Each section is one COW-synthesis pericope (data/commentary/cow-synthesis/<book>/<ch>.json),
  already graded A against its catena. The model writes FROM that prose and the BSB text.
* Witnesses are limited to the voices the section's tags list. A known commentator named
  anywhere in the output who is not on that list rejects the section (retry).
* `external` (named modern scholarship) is left EMPTY: a local model cannot be trusted to
  paraphrase a modern scholar it may never have read correctly.
* Scripture references are written by the model as [[ch:v]] / [[Book ch:v]] tokens and turned
  into <a class="ref"> links here, so no bare reference can reach the validator.
* The finished chapter must pass scripts/validate-commentary.py --chapter, or it is not written.

Usage:
  python scripts/generate-exposition-local.py psalms 1            # one chapter
  python scripts/generate-exposition-local.py psalms 1-150 --skip-existing
Options: --model gemma3:12b  --host http://localhost:11434  --tries 3  --out DIR
"""
import argparse, json, os, re, subprocess, sys, time, urllib.request, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')

SCHOOL_DISPLAY = {
    'reformed': 'Reformed', 'puritan-evangelical': 'Puritan', 'wesleyan-arminian': 'Wesleyan',
    'grammatical-historical': 'Grammatical-Historical', 'latin-fathers': 'Latin Father',
    'eastern-antiochene': 'Eastern', 'eastern-alexandrian': 'Eastern', 'lutheran': 'Lutheran',
}
VOICE_SCHOOL = {
    'John Gill': 'reformed', 'John Calvin': 'reformed', 'Matthew Henry': 'puritan-evangelical',
    'C.H. Spurgeon': 'puritan-evangelical', 'Adam Clarke': 'wesleyan-arminian',
    'John Wesley': 'wesleyan-arminian', 'Keil and Delitzsch': 'grammatical-historical',
    'Charles Ellicott': 'grammatical-historical', 'Albert Barnes': 'grammatical-historical',
    'Jamieson, Fausset and Brown': 'grammatical-historical', 'Augustine of Hippo': 'latin-fathers',
    'Martin Luther': 'lutheran', 'John Chrysostom': 'eastern-antiochene',
    'Augustine': 'latin-fathers', 'Charles Spurgeon': 'puritan-evangelical',
}

_LABELS = set(SCHOOL_DISPLAY.values())
_LABELLED = re.compile(r'<strong>([^<]{2,40})</strong>(\s*)((?:[A-Z][\w.\'\u2019-]*\s?){1,4})')
def fix_labels(html):
    """The model picks tradition labels loosely ("Reformed Spurgeon"). Every <strong>Label</strong> Name whose
    label is a tradition and whose name is a known voice gets that voice's own tradition."""
    def rep(m):
        lab, gap, who = m.group(1).strip(), m.group(2), m.group(3)
        if lab not in _LABELS and lab.lower().replace(' ', '-') not in SCHOOL_DISPLAY:   # display name or slug
            return m.group(0)
        for voice, school in VOICE_SCHOOL.items():
            if any(re.search(r'\b' + re.escape(k) + r'\b', who) for k in surname_keys(voice)):
                want = SCHOOL_DISPLAY.get(school)
                return f'<strong>{want}</strong>{gap}{who}' if want else m.group(0)
        return m.group(0)
    return _LABELLED.sub(rep, html or '')

def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)

def known_voices():
    """Every voice name used anywhere in the COW tags: the set a section may NOT name unless listed."""
    names = set()
    base = os.path.join(ROOT, 'data/commentary/cow-synthesis-tags')
    for book in os.listdir(base):
        d = os.path.join(base, book)
        for fn in os.listdir(d):
            try:
                for v in load(os.path.join(d, fn)).values():
                    if isinstance(v, dict):
                        names.update(v.get('voices') or [])
            except Exception:
                pass
    return names

def surname_keys(name):
    toks = [t for t in re.findall(r"[A-Za-z]+", name) if t.lower() not in {'of', 'the', 'and', 'de', 'saint', 'john', 'charles', 'adam', 'matthew', 'albert', 'martin', 'c', 'h',
        # places, epithets and ordinary words that occur in Psalms prose on their own
        'jerusalem', 'alexandria', 'antioch', 'hippo', 'caesarea', 'great', 'greek', 'latin',
        'exposition', 'commentary', 'venerable', 'pseudo', 'fathers', 'father'}]
    return [t for t in toks if len(t) >= 4]

def chat(host, model, system, user, schema):
    body = json.dumps({'model': model, 'stream': False, 'format': schema,
                       'options': {'temperature': 0.4, 'num_ctx': 12288},
                       'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]}).encode()
    req = urllib.request.Request(host + '/api/chat', data=body, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=1800) as r:
        return json.loads(json.loads(r.read())['message']['content'])

SECTION_SCHEMA = {
    'type': 'object',
    'properties': {
        'pericope_label': {'type': 'string'},
        'exposition': {'type': 'string'},
        'original_language': {'type': 'string'},
        'historical_context': {'type': 'string'},
        'christ': {'type': 'string'},
        'verses': {'type': 'array', 'items': {'type': 'object', 'properties': {
            'v': {'type': 'string'}, 'note': {'type': 'string'}}, 'required': ['v', 'note']}},
        'witnesses': {'type': 'array', 'items': {'type': 'object', 'properties': {
            'voice': {'type': 'string'}, 'point': {'type': 'string'}}, 'required': ['voice', 'point']}},
        'application': {'type': 'string'},
    },
    'required': ['pericope_label', 'exposition', 'original_language', 'historical_context', 'christ',
                 'verses', 'witnesses', 'application'],
}
META_SCHEMA = {'type': 'object', 'properties': {'title': {'type': 'string'},
               'reflection': {'type': 'array', 'items': {'type': 'string'}}},
               'required': ['title', 'reflection']}

SYSTEM = """You write one section of a verse-by-verse Bible commentary for a study website.
Ground every statement ONLY in the two inputs: the Bible text (BSB) and the WITNESS SYNTHESIS,
which summarizes what named historical commentators said. Rules:
- Name a commentator ONLY if he appears in ALLOWED VOICES, and only for a view the synthesis gives him.
  Never name any other scholar, modern or ancient. Do not invent quotations.
- When you name a commentator, put his tradition in bold right before it, like <strong>Reformed</strong> Calvin.
- Write in plain HTML paragraphs (<p>...</p>). Use <em> for Hebrew/Greek transliterations.
- Every scripture reference must be written as a token: [[23:4]] for this psalm/chapter, or
  [[Isaiah 40:11]] / [[John 10:11]] for other books. Never write a bare reference like "John 10:11".
- original_language: key Hebrew/Greek words in the section and what English loses — only what the synthesis
  or common lexical knowledge supports; keep it modest.
- christ: how the section anticipates or is fulfilled in Christ, drawing on the witnesses where they do so.
- verses: one entry per verse listed; v is the bare verse number as a string ("4", not "[4]" or "23:4");
  each note 40-120 words, weaving the witnesses by name.
- exposition: 120-250 words of flowing commentary on the whole section.
- application: 40-90 words, one pastoral turn.
- Do not mention 'the synthesis', 'the inputs', 'the source' or that you are summarizing."""

def to_links(html, book_name, ch):
    def rep(m):
        ref = m.group(1).strip()
        if re.fullmatch(r'\d+:\d+(?:[-–]\d+)?', ref):
            c, v = ref.split(':')
            start = re.split(r'[-–]', v)[0]
            label = f'v.{v}' if int(c) == ch else f'{book_name} {ref}'
            return f'<a class="ref" data-ref="{book_name} {c}:{start}">{label}</a>'
        mm = re.fullmatch(r'(.+?)\s+(\d+):(\d+)(?:[-–](\d+))?', ref)
        if mm:
            return f'<a class="ref" data-ref="{mm.group(1)} {mm.group(2)}:{mm.group(3)}">{ref}</a>'
        mm = re.fullmatch(r'(.+?)\s+(\d+)', ref)
        if mm:
            return f'<a class="ref" data-ref="{mm.group(1)} {mm.group(2)}:1">{ref}</a>'
        return ref
    return re.sub(r'\[\[([^\]]+)\]\]', rep, html or '')

_BOOKS = None
def autolink_bare(html):
    """Link any 'Book ch:v' the model wrote as plain text, outside existing anchors."""
    global _BOOKS
    if _BOOKS is None:
        names = []
        for b in load(os.path.join(ROOT, 'data/bible/books.json')):
            names.append(b['name'])
            names += [a for a in b.get('abbrevs', []) if len(a) > 2]
        names.append('Psalm')
        _BOOKS = re.compile(r'\b((?:[1-3] )?(?:' + '|'.join(sorted(map(re.escape, set(names)), key=len, reverse=True)) +
                            r'))\.? (\d+)(?::(\d+)(?:[-–]\d+)?)?\b')
    parts = re.split(r'(<a\b[^>]*>.*?</a>)', html or '', flags=re.S)
    canon = {b['name'].lower(): b['name'] for b in load(os.path.join(ROOT, 'data/bible/books.json'))}
    def rep(m):
        name = 'Psalms' if m.group(1) in ('Psalm', 'Ps', 'Psa') else canon.get(m.group(1).lower(), m.group(1))
        return f'<a class="ref" data-ref="{name} {m.group(2)}:{m.group(3) or 1}">{m.group(0)}</a>'
    return ''.join(p if p.startswith('<a') else _BOOKS.sub(rep, p) for p in parts)

VERIFY_SCHEMA = {'type': 'object', 'properties': {'problems': {'type': 'array', 'items': {'type': 'string'}}},
                 'required': ['problems']}
VERIFY_SYSTEM = """You check a commentary draft against its source. The SOURCE is the only evidence.
List every problem of these kinds, quoting the draft briefly:
1. A named commentator is given a view the SOURCE does not give him.
2. A commentator is placed on both sides of the same disagreement, or the draft says two people agree where the SOURCE says they differ.
3. A quotation attributed to a commentator that does not appear in the SOURCE.
Do not list style issues, omissions, or general statements not attributed to anyone. If there are none, return an empty list."""

def verify(args, syn, sec_json):
    try:
        r = chat(args.host, args.model, VERIFY_SYSTEM, f'SOURCE:\n{syn}\n\nDRAFT:\n{sec_json}', VERIFY_SCHEMA)
        return [p for p in r.get('problems') or [] if p.strip()]
    except Exception as e:
        return [f'verifier error: {e}']

def wrap_p(html):
    html = autolink_bare((html or '').strip())
    return html if html.startswith('<') else f'<p>{html}</p>'

def gen_chapter(args, book, ch, all_voices):
    books = load(os.path.join(ROOT, 'data/bible/books.json'))
    entry = next((b for b in (books if isinstance(books, list) else books.get('books', [])) if b.get('id') == book), {})
    book_name = entry.get('name') or book.title()
    bsb = load(os.path.join(ROOT, f'data/bible/BSB/{book}.json'))['chapters'][str(ch)]
    src_keys = sorted(load(os.path.join(ROOT, f'data/commentary/cow/{book}/{ch}.json')).keys(), key=int)
    prose = load(os.path.join(ROOT, f'data/commentary/cow-synthesis/{book}/{ch}.json'))
    tags = load(os.path.join(ROOT, f'data/commentary/cow-synthesis-tags/{book}/{ch}.json'))
    keys = sorted(prose, key=int)
    out = {}
    for i, k in enumerate(keys):
        t = tags.get(k) or {}
        if t.get('range'):
            lo, hi = [int(x) for x in t['range'].split('-')] if '-' in t['range'] else (int(t['range']),) * 2
        else:
            lo = int(k); hi = (int(keys[i + 1]) - 1) if i + 1 < len(keys) else int(src_keys[-1])
        vkeys = [v for v in src_keys if lo <= int(v) <= hi]
        syn = re.sub(r'<[^>]+>', ' ', prose[k])
        allowed = list(t.get('voices') or [])
        # some tags are stale (the prose was rewritten with more voices than tags.voices lists, e.g. Psalm 4:7):
        # anyone the synthesis prose itself names is allowed too
        allowed += [n for n in sorted(all_voices) if n not in allowed
                    and any(re.search(r'\b' + re.escape(sk) + r'\b', syn) for sk in surname_keys(n))]
        forbidden = [n for n in all_voices if n not in allowed]
        text = '\n'.join(f'{v}. {bsb.get(v, "")}' for v in vkeys)
        user = (f'BOOK: {book_name} {ch}, verses {lo}-{hi}\nVERSES TO NOTE: {", ".join(vkeys)}\n'
                f'ALLOWED VOICES (with tradition): ' + '; '.join(f'{a} ({SCHOOL_DISPLAY.get(VOICE_SCHOOL.get(a, ""), "")})' for a in allowed) +
                f'\n\nBIBLE TEXT (BSB):\n{text}\n\nWITNESS SYNTHESIS:\n{syn}')
        sec = None
        for attempt in range(args.tries):
            try:
                r = chat(args.host, args.model, SYSTEM, user, SECTION_SCHEMA)
            except Exception as e:
                print(f'    {book} {ch}:{k} model error: {e}'); time.sleep(5); continue
            blob = json.dumps(r, ensure_ascii=False)
            # Jerome as the Vulgate's translator is history, not a commentator being cited
            blob = re.sub(r"Jerome(?:['\u2019]s)?\s+(?:Latin\s+)?Vulgate|Vulgate\W{0,3}(?:of|by)\s+Jerome", 'the Vulgate', blob)
            bad = [n for n in forbidden if any(re.search(r'\b' + re.escape(s) + r'\b', blob) for s in surname_keys(n))
                   and not any(s in ' '.join(allowed) for s in surname_keys(n))]
            notes = {}
            for x in r.get('verses') or []:
                nums = re.findall(r'\d+', str(x.get('v')))   # "4", "[4]", "23:4", "v. 4" -> the last number
                if nums and x.get('note'):
                    notes.setdefault(str(int(nums[-1])), x.get('note'))
            missing = [v for v in vkeys if not notes.get(v)]
            if bad or missing:
                print(f'    {book} {ch}:{k} retry {attempt + 1}: names {bad[:3]} missing {missing[:5]} got {[x.get('v') for x in r.get('verses') or []][:8]}')
                continue
            probs = verify(args, syn, json.dumps({'verses': r.get('verses'), 'witnesses': r.get('witnesses'),
                                                  'exposition': r.get('exposition'), 'christ': r.get('christ')}, ensure_ascii=False))
            if probs:
                print(f'    {book} {ch}:{k} retry {attempt + 1}: verifier {probs[:2]}')
                continue
            wit = [{'voice': w['voice'], 'tradition': SCHOOL_DISPLAY.get(VOICE_SCHOOL.get(w['voice'], ''), ''), 'point': w['point']}
                   for w in r.get('witnesses') or [] if w.get('voice') in allowed]
            sec = {
                'pericope_label': t.get('pericope_label') or r['pericope_label'],
                'range': f'{lo}-{hi}' if hi > lo else str(lo),
                'exposition': fix_labels(wrap_p(to_links(r['exposition'], book_name, ch))),
                'original_language': fix_labels(wrap_p(to_links(r['original_language'], book_name, ch))),
                'historical_context': fix_labels(wrap_p(to_links(r['historical_context'], book_name, ch))),
                'christ': fix_labels(wrap_p(to_links(r['christ'], book_name, ch))),
                'verses': [{'v': v, 'note': fix_labels(wrap_p(to_links(notes[v], book_name, ch)))} for v in vkeys],
                'witnesses': wit,
                'application': fix_labels(wrap_p(to_links(r['application'], book_name, ch))),
            }
            break
        if not sec:
            return None, f'section {k} failed after {args.tries} tries'
        out[str(lo)] = sec
    whole = '\n'.join(f'{v}. {bsb.get(v, "")}' for v in src_keys)
    try:
        m = chat(args.host, args.model, 'You write a short title and 3-4 reflection questions for a Bible chapter study. '
                 'Each question quotes or points to a verse using a token like [[23:4]] and asks the reader to apply it. '
                 'Name no commentators.', f'{book_name} {ch}:\n{whole}', META_SCHEMA)
        out = {'_meta': {'title': m.get('title', ''), 'reflection': [autolink_bare(to_links(q, book_name, ch)) for q in m.get('reflection', [])][:4]}, **out}
    except Exception as e:
        print(f'    {book} {ch}: meta failed ({e}); writing without it')
    return out, None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('book'); ap.add_argument('chapters')
    ap.add_argument('--model', default='gemma3:12b'); ap.add_argument('--host', default='http://localhost:11434')
    ap.add_argument('--tries', type=int, default=3); ap.add_argument('--skip-existing', action='store_true')
    args = ap.parse_args()
    a, _, b = args.chapters.partition('-')
    chs = range(int(a), int(b or a) + 1)
    all_voices = known_voices()
    outdir = os.path.join(ROOT, 'data/commentary/exposition', args.book)
    log = os.path.join(ROOT, 'scratchpad', f'exposition-{args.book}.log')
    os.makedirs(os.path.dirname(log), exist_ok=True)
    for ch in chs:
        p = os.path.join(outdir, f'{ch}.json')
        if args.skip_existing and os.path.exists(p):
            continue
        t0 = time.time()
        data, err = gen_chapter(args, args.book, ch, all_voices)
        status = 'FAILED ' + err if err else ''
        if data:
            tmp = p + '.tmp'
            with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
            os.replace(tmp, p)
            v = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts/validate-commentary.py'), '--chapter', args.book, str(ch)],
                               capture_output=True, text=True, encoding='utf-8', env={**os.environ, 'PYTHONUTF8': '1'})
            if v.returncode != 0:
                os.replace(p, p + '.invalid')
                status = 'INVALID ' + ' | '.join(l for l in v.stdout.splitlines() if 'FAIL' in l)[:300]
            else:
                status = 'ok'
        line = f'{datetime.datetime.now():%Y-%m-%d %H:%M} {args.book} {ch} {status} ({time.time() - t0:.0f}s)'
        print(line, flush=True)
        with open(log, 'a', encoding='utf-8') as f:
            f.write(line + '\n')

if __name__ == '__main__':
    main()

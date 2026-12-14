#!/usr/bin/env python3
"""Draft Full Treatment chapters (data/commentary/exposition/<book>/<ch>.json) on a LOCAL model.

Why local: the Book Treatment loop is ~1,100 chapters of bulk drafting, and the owner's
standing rule is that bulk work runs on local models (Ollama on the PC GPU), with frontier
time kept for review. This script is the drafting half of that split.

Grounding rails — a 12B model will happily invent a scholar's opinion, so the contract is
narrower than docs/agents/book-commentary-loop.md allows a frontier writer:

* Each section is one COW-synthesis pericope (data/commentary/cow-synthesis/<book>/<ch>.json),
  already graded A against its catena. The model writes FROM that prose and the BSB text.
* The model names NO commentator (owner's decision, 2026-12-14): a 12B model confuses "reports a
  view" with "holds it" about once every few chapters, and no local check caught it. Its prose
  presents readings unattributed; any known commentator's name in its output rejects the section.
  The "Voices on this section" cards are built here, without the model, from the section's tags
  (`schools[].summary`), which were graded with the synthesis.
* `external` (named modern scholarship) is left EMPTY: a local model cannot be trusted to
  paraphrase a modern scholar it may never have read correctly.
* Scripture references are written by the model as [[ch:v]] / [[Book ch:v]] tokens and turned
  into <a class="ref"> links here, so no bare reference can reach the validator.
* The finished chapter must pass scripts/validate-commentary.py --chapter, or it is not written.

Usage:
  python scripts/generate-exposition-local.py psalms 1            # one chapter
  python scripts/generate-exposition-local.py psalms 1-150 --skip-existing
Options: --model gemma3:12b  --host http://localhost:11434  --tries 3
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
        'historical_context': {'type': 'string'},
        'christ': {'type': 'string'},
        'verses': {'type': 'array', 'items': {'type': 'object', 'properties': {
            'v': {'type': 'string'}, 'note': {'type': 'string'}}, 'required': ['v', 'note']}},
        'application': {'type': 'string'},
    },
    'required': ['pericope_label', 'exposition', 'historical_context', 'christ',
                 'verses', 'application'],
}
LANG_SCHEMA = {'type': 'object', 'properties': {'original_language': {'type': 'string'}},
               'required': ['original_language']}
LANG_SYSTEM = """You write the "Original language" note for one section of a Bible commentary.
Use ONLY words in the WORDS list (the section's own Hebrew/Greek words from the lexicon). Pick one to three that
matter, write each transliteration exactly as listed, in <em>, and say what English loses. A word's meaning in
this verse is the quoted English after "=" (e.g. "enemies", "name"); its root sense may explain it but is never
its translation. Never supply a word from memory, no Strong's numbers, name no commentator or scholar, and
never write "a commentator" or "commentators".
Write prose in <p>...</p>, 40-90 words, ending on a complete sentence. Quote English with curly quotes
(“like this”), never straight double quotes. No Hebrew or Greek letters unless they appear in the WORDS list. Example: "<p>Behind “my shepherd” stands <em>râʻâh</em>, a verb whose
root sense is to tend: the shepherd's work is ongoing care, not a title.</p>"
If the WORDS list is empty, write about the English rendering only, with no Hebrew or Greek."""

META_SCHEMA = {'type': 'object', 'properties': {'title': {'type': 'string'},
               'reflection': {'type': 'array', 'items': {'type': 'string'}}},
               'required': ['title', 'reflection']}

SYSTEM = """You write one section of a verse-by-verse Bible commentary for a study website.
Ground every statement ONLY in the inputs: the Bible text (BSB) and the WITNESS SYNTHESIS, which summarizes
what historical commentators said. Rules:
- Name NO commentator, scholar, church father or translator, ancient or modern. The commentators are
  credited elsewhere on the page. Where the synthesis reports different readings, present them as readings
  ("one reading takes...", "others hear...", "an older line of interpretation..."), never as a person's view.
  The synthesis says "a commentator" where a name was removed: never write "a commentator" or "commentators"
  yourself. Do not invent quotations.
- Write in plain HTML paragraphs (<p>...</p>). Use <em> for Hebrew/Greek transliterations.
- Every scripture reference must be written as a token: [[23:4]] for this psalm/chapter, or
  [[Isaiah 40:11]] / [[John 10:11]] for other books. Never write a bare reference like "John 10:11".
- Write plain English throughout: "the LORD", "the wicked", "the way". Do not write Hebrew or Greek words
  (a separate note covers the original language), except a word the synthesis itself discusses.
- christ: how the section anticipates or is fulfilled in Christ, drawing on the readings in the synthesis.
- verses: one entry per verse listed; v is the bare verse number as a string ("4", not "[4]" or "23:4");
  each note 40-120 words, drawing in the readings that bear on that verse.
- exposition: 120-250 words of flowing commentary on the whole section.
- application: 40-90 words, one pastoral turn.
- Do not mention 'the synthesis', 'the inputs', 'the source' or that you are summarizing."""

def to_links(html, book_name, ch):
    def rep(m):
        ref = m.group(1).strip()
        if re.fullmatch(r'\d+(?:[-–]\d+)?', ref):          # [[3]] = verse 3 of this chapter
            start = re.split(r'[-–]', ref)[0]
            return f'<a class="ref" data-ref="{book_name} {ch}:{start}">v.{ref}</a>'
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

def md_to_html(s):
    """The model sometimes writes markdown emphasis: **x** -> <strong>, *x* -> <em>."""
    s = re.sub(r'\*\*([^*\n]{1,80})\*\*', r'<strong>\1</strong>', s or '')
    return re.sub(r'(?<![*\w])\*([^*\n]{1,60})\*(?![*\w])', r'<em>\1</em>', s)

# a field cut off mid-sentence: a straight " inside a JSON-mode string ends the string early
ENDS = re.compile(r'[.!?\u2026\u201d\u2019")\]]\s*$')
def cut_off(h):
    return not ENDS.search(re.sub(r'<[^>]+>', '', h or '').strip())

# Hebrew or Greek letters (the site shows transliterations; letters are allowed only as listed in WORDS)
SCRIPT = re.compile(r'[\u0590-\u05ff\u0370-\u03ff\u1f00-\u1fff]+')

# minimum words per field; anything shorter (or carrying stray tags) is a degenerate answer
MIN_WORDS = {'exposition': 80, 'historical_context': 20, 'christ': 20, 'application': 25}
def degenerate(r, notes):
    out = []
    for f, n in MIN_WORDS.items():
        h = md_to_html(r.get(f) or '')
        if len(re.sub(r'<[^>]+>', ' ', h).split()) < n:
            out.append(f'{f} too short')
        if re.search(r'<(?!/?(?:p|em|strong)>)[A-Za-z/]', h):
            out.append(f'{f} has a stray tag')
        if cut_off(h):
            out.append(f'{f} cut off')
    for v, h in notes.items():
        h = md_to_html(h)
        if len(re.sub(r'<[^>]+>', ' ', h).split()) < 25:
            out.append(f'v{v} note too short')
        if re.search(r'<(?!/?(?:p|em|strong)>)[A-Za-z/]', h):
            out.append(f'v{v} note has a stray tag')
        if cut_off(h):
            out.append(f'v{v} note cut off')
    return out

def drop_translits(html, allowed):
    """Outside the original-language lens, remove transliterations the model sprinkled in anyway:
    ' (<em>x</em>)' / ', <em>x</em>,' / ' <em>x</em>' when x is a listed transliteration."""
    ok = {_plain(a) for a in allowed}
    def gone(m):
        return '' if _plain(m.group(1)) in ok else m.group(0)
    html = re.sub(r'\s*\(\s*<em>([^<]{1,40})</em>\s*\)', gone, html or '')
    html = re.sub(r',\s*<em>([^<]{1,40})</em>\s*,', lambda m: '' if _plain(m.group(1)) in ok else m.group(0), html)
    return html

def wrap_p(html):
    html = autolink_bare(md_to_html((html or '').strip()))
    return html if html.startswith('<') else f'<p>{html}</p>'

# names the model must never write: every catena voice, plus modern names it reaches for unprompted
MODERN_NAMES = ['Gunkel', 'Brueggemann', 'Westermann', 'Kidner', 'Mowinckel', 'Dahood', 'Kraus', 'Weiser',
                'Craigie', 'Goldingay', 'Alter', 'Bonhoeffer', 'Barth', 'Waltke', 'Longman', 'Boice']

_LEX = {}
DIVINE_NAMES = {'H3068', 'H3069', 'H3050', 'H136', 'H430', 'H410'}   # always "the LORD"/"God" in English
def lexicon_for(book, ch, vkeys):
    """Each verse's original words from the site's interlinear + BDB: 'KJV phrase = lemma (translit, H1234):
    short definition'. Returns (text for the prompt, set of allowed transliterations). Hebrew only for now:
    the NT interlinear's Greek lexicon has no transliterations, so a NT book gets an empty list."""
    if 'il' not in _LEX:
        _LEX['bdb'] = load(os.path.join(ROOT, 'data/strongs/bdb.json'))
        _LEX['il'] = {}
    if book not in _LEX['il']:
        try:
            _LEX['il'][book] = load(os.path.join(ROOT, f'data/interlinear/{book}.json'))
        except Exception:
            _LEX['il'][book] = {}
    il = (_LEX['il'].get(book) or {}).get(str(ch)) or {}
    lines, allowed = [], set()
    for v in vkeys:
        for w in il.get(str(v)) or []:
            e = _LEX['bdb'].get(w.get('s', '')) or {}
            if not e.get('translit') or w.get('s') in DIVINE_NAMES:
                continue
            allowed.add(e['translit'])
            lines.append(f'{v}. {e["translit"]} ({e.get("lemma", "")}, {w["s"]}) = "{w.get("text", "")}" here; '
                         f'root sense: {e.get("short_def", "")}')
    return '\n'.join(lines), allowed

def _plain(s):
    import unicodedata
    return re.sub(r'[^a-z]', '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower())

def bad_translits(html, allowed):
    """<em> words that look like transliterations (non-ASCII letters or ʼ) but are not in the WORDS list."""
    ok = {_plain(a) for a in allowed}
    out = []
    for em in re.findall(r'<em>([^<]{1,40})</em>', html or ''):
        if re.search(r'[^\x00-\x7f]', em) and _plain(em) not in ok:
            out.append(em)
    return out

PLACEHOLDER = re.compile(r'\b(?:[Aa] commentator|[Cc]ommentators)\b')
# talk about the prompt itself ("as referenced in the synthesis")
LEAKS = re.compile(r'\b(?:the synthesis|witness synthesis|the inputs?|the WORDS list|word list|as an ai|language model)\b', re.I)

def anonymize(syn, all_voices):
    """The synthesis with every commentator's name replaced by 'a commentator', so the model has the readings
    but no names to reach for (it named them anyway when it could see them)."""
    out = syn
    for n in sorted(all_voices, key=len, reverse=True):          # full names first ("Keil and Delitzsch")
        out = re.sub(r'\b' + re.escape(n) + r'\b', 'a commentator', out)
    keys = sorted({k for n in all_voices for k in surname_keys(n)} | set(MODERN_NAMES), key=len, reverse=True)
    for k in keys:
        out = re.sub(r'\b' + re.escape(k) + r'\b', 'a commentator', out)
    out = re.sub(r'(?:a commentator(?:,| and| or)?\s+){2,}', 'commentators ', out)   # "a commentator and a commentator"
    return re.sub(r'(^\s*|[.!?]\s+)a commentator', lambda m: m.group(1) + 'A commentator', out)

def voice_cards(t, allowed):
    """'Voices on this section' from the section's graded tags: one card per tradition, naming the voices its
    summary covers. No model involved."""
    cards = []
    for e in t.get('schools') or []:
        summary = (e.get('summary') or '').strip()
        if not summary:
            continue
        names, seen = [], set()
        for a in allowed:
            keys = tuple(surname_keys(a))
            if keys and keys not in seen and any(re.search(r'\b' + re.escape(k) + r'\b', summary) for k in keys):
                seen.add(keys); names.append(a)
        if not names:
            names = [a for a in allowed if VOICE_SCHOOL.get(a) == e.get('school')][:3]
        if not names:
            continue
        cards.append({'voice': ' \u00b7 '.join(names),
                      'tradition': SCHOOL_DISPLAY.get(e.get('school'), (e.get('school') or '').replace('-', ' ').title()),
                      'point': autolink_bare(summary)})
    return cards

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
        forbidden_keys = sorted({k for n in all_voices for k in surname_keys(n)} | set(MODERN_NAMES))
        text = '\n'.join(f'{v}. {bsb.get(v, "")}' for v in vkeys)
        words, tr_ok = lexicon_for(book, ch, vkeys)
        anon = anonymize(syn, all_voices)
        user = (f'BOOK: {book_name} {ch}, verses {lo}-{hi}\nVERSES TO NOTE: {", ".join(vkeys)}\n'
                f'\nBIBLE TEXT (BSB):\n{text}\n\nWITNESS SYNTHESIS:\n{anon}')
        lang_user = (f'BOOK: {book_name} {ch}, verses {lo}-{hi}\n\nBIBLE TEXT (BSB):\n{text}\n\n'
                     f'WORDS (verse. transliteration (word, Strong\'s) = its English in the KJV here; root sense):\n'
                     f'{words or "(empty)"}\n\nWHAT THE COMMENTATORS SAID (for context):\n{anon}')
        syn_plain = _plain(syn)
        sec = None
        for attempt in range(args.tries):
            try:
                r = chat(args.host, args.model, SYSTEM, user, SECTION_SCHEMA)
            except Exception as e:
                print(f'    {book} {ch}:{k} model error: {e}'); time.sleep(5); continue
            blob = json.dumps(r, ensure_ascii=False)
            # Jerome as the Vulgate's translator is history, not a commentator being cited
            blob = re.sub(r"Jerome(?:['\u2019]s)?\s+(?:Latin\s+)?Vulgate|Vulgate\W{0,3}(?:of|by)\s+Jerome", 'the Vulgate', blob)
            bad = [k for k in forbidden_keys if re.search(r'\b' + re.escape(k) + r'\b', blob)]
            bad += PLACEHOLDER.findall(blob)[:1]          # the anonymizer's stand-in, copied into the prose
            bad += LEAKS.findall(blob)[:1]
            notes = {}
            for x in r.get('verses') or []:
                nums = re.findall(r'\d+', str(x.get('v')))   # "4", "[4]", "23:4", "v. 4" -> the last number
                if nums and x.get('note'):
                    notes.setdefault(str(int(nums[-1])), x.get('note'))
            missing = [v for v in vkeys if not notes.get(v)]
            dg = degenerate(r, notes)
            if dg:
                print(f'    {book} {ch}:{k} retry {attempt + 1}: {dg[:4]}')
                continue
            elsewhere = drop_translits(md_to_html(' '.join(str(r.get(f) or '') for f in ('exposition', 'historical_context', 'christ',
                                                                                     'application')) + ' ' + ' '.join(notes.values())), tr_ok)
            heb = sorted({a for a in tr_ok if len(a) > 2 and _plain(a) not in syn_plain
                          and re.search(r'(?<![\w\u02b0-\u02ff])' + re.escape(a) + r'(?![\w\u02b0-\u02ff])', elsewhere)})
            if heb:
                print(f'    {book} {ch}:{k} retry {attempt + 1}: Hebrew outside the language note {heb[:4]}')
                continue
            if bad or missing:
                print(f'    {book} {ch}:{k} retry {attempt + 1}: names {bad[:3]} missing {missing[:5]} got {[x.get('v') for x in r.get('verses') or []][:8]}')
                continue
            lang = None
            for la in range(args.tries):
                try:
                    lr = chat(args.host, args.model, LANG_SYSTEM, lang_user, LANG_SCHEMA)
                except Exception as e:
                    print(f'    {book} {ch}:{k} lang model error: {e}'); time.sleep(5); continue
                lh = md_to_html(lr.get('original_language') or '')
                why = []
                if len(re.sub(r'<[^>]+>', ' ', lh).split()) < 15: why.append('too short')
                if len(re.sub(r'<[^>]+>', ' ', lh).split()) > 120: why.append('too long')
                if len(set(re.findall(r'<em>([^<]+)</em>', lh))) > 4: why.append('more than four words')
                if re.search(r'<(?!/?(?:p|em|strong)>)[A-Za-z/]', lh): why.append('stray tag')
                why += [f'not listed: {x}' for x in bad_translits(lh, tr_ok)[:3]]
                why += [f'names {x}' for x in forbidden_keys if re.search(r'\b' + re.escape(x) + r'\b', lh)][:2]
                why += [f'wrote "{x}"' for x in PLACEHOLDER.findall(lh)[:1]]
                if cut_off(lh): why.append('cut off')
                why += [f'wrote "{x}"' for x in LEAKS.findall(lh)[:1]]
                why += [f'letters not listed: {x}' for x in SCRIPT.findall(lh) if x not in (words or '')][:2]
                if why:
                    print(f'    {book} {ch}:{k} lang retry {la + 1}: {why}')
                    continue
                lang = lh
                break
            if lang is None:
                print(f'    {book} {ch}:{k} retry {attempt + 1}: no usable original-language note')
                continue
            wit = voice_cards(t, allowed)
            sec = {
                'pericope_label': t.get('pericope_label') or r['pericope_label'],
                'range': f'{lo}-{hi}' if hi > lo else str(lo),
                'exposition': fix_labels(wrap_p(drop_translits(to_links(md_to_html(r['exposition']), book_name, ch), tr_ok))),
                'original_language': wrap_p(to_links(lang, book_name, ch)),
                'historical_context': fix_labels(wrap_p(drop_translits(to_links(md_to_html(r['historical_context']), book_name, ch), tr_ok))),
                'christ': fix_labels(wrap_p(drop_translits(to_links(md_to_html(r['christ']), book_name, ch), tr_ok))),
                'verses': [{'v': v, 'note': fix_labels(wrap_p(drop_translits(to_links(md_to_html(notes[v]), book_name, ch), tr_ok)))} for v in vkeys],
                'witnesses': wit,
                'application': fix_labels(wrap_p(drop_translits(to_links(md_to_html(r['application']), book_name, ch), tr_ok))),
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

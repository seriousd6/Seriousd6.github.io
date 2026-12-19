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
    'Matthew Poole': 'puritan-evangelical', 'Marvin Vincent': 'grammatical-historical',
    'C.I. Scofield': 'puritan-evangelical',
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
PICK_SCHEMA = {'type': 'object', 'properties': {'words': {'type': 'array', 'items': {'type': 'string'},
               'minItems': 1, 'maxItems': 3}}, 'required': ['words']}

PICK_SYSTEM = """You choose the original-language words a Bible student should look at in one section.
From the WORDS list pick the 1 to 3 that matter most for reading these verses: words the commentary discusses,
key images, or theologically weighty terms. Never pick particles or pronouns.
Answer only with their Strong's numbers exactly as listed (e.g. "H1471")."""

META_SCHEMA = {'type': 'object', 'properties': {'title': {'type': 'string'},
               'reflection': {'type': 'array', 'items': {'type': 'string'}}},
               'required': ['title', 'reflection']}

SYSTEM = """You write one section of a verse-by-verse Bible commentary for a study website.
Ground every statement ONLY in the inputs: the Bible text (BSB) and the WITNESS SYNTHESIS, which summarizes
what historical commentators said. Rules:
- Name NO commentator, scholar, church father or translator, ancient or modern. The commentators are
  credited elsewhere on the page. Where the synthesis reports different readings, present them as readings
  ("one reading takes...", "others hear...", "an older line of interpretation..."), never as a person's view.
  The synthesis says "a commentator" where a name was removed: never write "a commentator" yourself.
  Do not invent quotations.
- Write in plain HTML paragraphs (<p>...</p>). Use <em> for Hebrew/Greek transliterations.
- Every scripture reference must be written as a token: [[V]] for verse V of this chapter, or [[Book C:V]]
  for another passage (book name, chapter, verse). Cite only a passage you are sure says what you claim;
  never write a bare reference, and never a token just to decorate a sentence.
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
    html = re.sub(r'\s*\[\[(?:V|Book C:V|C:V)\]\]', '', html or '')   # the prompt's placeholders, copied
    html = verse_tokens(html)
    return re.sub(r'\[\[([^\]]+)\]\]', rep, html)

def verse_tokens(html):
    """The model sometimes writes the placeholder's shape with a real number: [[V:3]], (V:3) or a bare V:3.
    Each means verse 3 of this chapter; make it the token [[3]]."""
    return re.sub(r'(?:\[\[|\()?\bV:(\d+(?:[-–]\d+)?)\b(?:\]\]|\))?', r'[[\1]]', html or '')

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
    if ENDS.search(re.sub(r'<[^>]+>', '', h or '').strip()):
        return False
    h = re.sub(r'(?:\s*(?:<a [^>]*>[^<]*</a>|\[\[[^\]]+\]\])[\s.,;)]*)+(?:</p>)?\s*$', '', h or '')   # a closing reference
    return not ENDS.search(re.sub(r'<[^>]+>', '', h).strip())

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
    """Each verse's original words from the site's interlinear + Strong's: 'KJV phrase = lemma (translit, H1234):
    short definition'. Returns (text for the prompt, set of allowed transliterations). Hebrew only for now:
    the NT interlinear's Greek lexicon has no transliterations, so a NT book gets an empty list."""
    if 'il' not in _LEX:
        _LEX['bdb'] = load(os.path.join(ROOT, 'data/strongs/hebrew-extra.json'))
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

PLACEHOLDER = re.compile(r'\b[Aa] commentator\b')   # "commentators disagree" names no one and is fine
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
        if not isinstance(e, dict):
            continue
        summary = e.get('summary')
        if not isinstance(summary, str) or not summary.strip():
            continue
        summary = summary.strip()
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
    if cards:
        return cards
    # older tags (2026-08) list each school's voices in place of a summary: build the cards from the graded
    # debates and outliers instead, which carry who held each view
    school = {}
    for e in t.get('schools') or []:
        if isinstance(e, dict) and isinstance(e.get('summary'), list):
            for n in e['summary']:
                school.setdefault(next((a for a in allowed if a == n or n in surname_keys(a)), n), e.get('school'))
    def trad(who):
        ss = {school.get(w) or VOICE_SCHOOL.get(w) for w in who} - {None}
        return SCHOOL_DISPLAY.get(next(iter(ss)), '') if len(ss) == 1 else ''
    def end(x):
        x = x.strip()
        return x if x[-1:] in '.!?' else x + '.'
    def full(n):                                       # "Gill" -> "John Gill" when the section's voices say so
        return next((a for a in allowed if a == n or n in surname_keys(a)), n)
    def who_of(x):
        x = [x] if isinstance(x, str) else [w for w in x or [] if isinstance(w, str) and w]
        return [full(w) for w in x]
    for d in t.get('debates') or []:
        if not isinstance(d, dict):                    # a bare question: no record of who held what
            continue
        q = (d.get('q') or '').strip()
        for side in d.get('sides') or []:
            if not isinstance(side, dict):
                continue
            who = who_of(side.get('who'))
            view = (side.get('view') or '').strip()
            if who and view:
                cards.append({'voice': ' \u00b7 '.join(who), 'tradition': trad(who),
                              'point': autolink_bare((f'On \u201c{q}\u201d ' if q else '') + end(view))})
    for o in t.get('outliers') or []:
        if isinstance(o, dict):
            who, view = who_of(o.get('who')), (o.get('view') or '').strip()
        else:                                          # a sentence: credit only the voices it names itself
            view = str(o).strip()
            who = [a for a in allowed if any(re.search(r'\b' + re.escape(k) + r'\b', view) for k in surname_keys(a))]
        if who and view:
            cards.append({'voice': ' \u00b7 '.join(who), 'tradition': trad(who), 'point': autolink_bare(end(view))})
    if not cards:                                      # nothing attributed: each tradition and its voices, no claim
        for e in t.get('schools') or []:
            names = who_of(e.get('summary') if isinstance(e.get('summary'), list) else [])
            if names:
                cards.append({'voice': ' \u00b7 '.join(names),
                              'tradition': SCHOOL_DISPLAY.get(e.get('school'), (e.get('school') or '').replace('-', ' ').title()),
                              'point': ''})
    return cards

# particles and pronouns: never worth a word card
STOP_WORDS = {'H834', 'H3588', 'H853', 'H413', 'H5921', 'H3808', 'H408', 'H3605', 'H1931', 'H589', 'H859',
              'H3651', 'H518', 'H5973', 'H854', 'H4480', 'H1571', 'H3863', 'H2088', 'H1992', 'H587', 'H595',
              'H3627', 'H5704', 'H8033', 'H6258', 'H1768', 'H4100', 'H4310', 'H371', 'H369', 'H3426', 'H1097'}

def word_entries(book, ch, vkeys):
    """The section's own Hebrew words: one entry per Strong's number, first occurrence, with the KJV words it
    stands behind in this verse and Strong's definition (not its derivation: origin guesses invite word-study
    fallacies). Divine names, particles and pronouns are left out."""
    lexicon_for(book, ch, vkeys)                       # loads _LEX
    if 'heb' not in _LEX:
        _LEX['heb'] = load(os.path.join(ROOT, 'data/strongs/hebrew.json'))
    il = (_LEX['il'].get(book) or {}).get(str(ch)) or {}
    out, seen = [], set()
    for v in vkeys:
        for w in il.get(str(v)) or []:
            sn = w.get('s', '')
            e, h = _LEX['bdb'].get(sn) or {}, _LEX['heb'].get(sn) or {}
            if sn in seen or sn in DIVINE_NAMES or sn in STOP_WORDS or not e.get('translit') or not h.get('def'):
                continue
            items = [x for x in re.split(r'[,.;]\s*', re.sub(r'\[[a-z]+\]|\([^)]*\)', '', h.get('gloss') or '')) if x.strip()]
            if items and all(x.strip()[:1].isupper() for x in items):   # a proper name (David, Zion): no help as a card
                continue
            seen.add(sn)
            out.append({'s': sn, 'v': str(v), 'translit': e['translit'], 'lemma': e.get('lemma') or h.get('lemma', ''),   # hebrew.json's pointing is off (chesed)
                        'kjv': (w.get('text') or '').strip(), 'def': h['def'].strip(), 'gloss': (h.get('gloss') or '').strip()})
    return out

def word_card(e):
    import html
    esc = lambda x: html.escape(x, quote=False)
    d = e['def'].rstrip('.;,: ')
    gloss = re.sub(r'\[(?:idiom|phrase)\]\s*|\u00d7\s*', '', e['gloss']).strip().rstrip('.;, ')
    if len(re.split(r',\s*', gloss)) > 12:            # a common word's long list helps nobody
        gloss = ''
    out = (f'<p><strong><em>{esc(e["translit"])}</em></strong> ({esc(e["lemma"])}, {e["s"]}), '
           f'\u201c{esc(e["kjv"])}\u201d in the KJV of verse {e["v"]}. Strong\u2019s: {esc(d)}.')
    if gloss:
        out += f' KJV renderings: {esc(gloss)}.'
    return autolink_bare(out + '</p>')            # Strong's text cites passages ("1 Kings 22:48 marg")

def lang_note(args, book, ch, k, text, entries, anon, syn_plain):
    """'Original language' as word cards from the lexicon; the model only chooses which words. If its picks are
    unusable, fall back to the words the synthesis itself discusses; with none, the note is left out."""
    if not entries:
        return ''
    by = {e['s']: e for e in entries}
    lines = '\n'.join(f'{e["s"]} {e["translit"]}, v.{e["v"]} \u201c{e["kjv"]}\u201d: {e["def"][:120]}' for e in entries)
    user = (f'BIBLE TEXT (BSB):\n{text}\n\nWORDS (Strong\'s, transliteration, verse, KJV words, meaning):\n{lines}'
            f'\n\nWHAT THE COMMENTATORS SAID (for context):\n{anon}')
    picked = []
    for la in range(args.tries):
        try:
            r = chat(args.host, args.model, PICK_SYSTEM, user, PICK_SCHEMA)
        except Exception as ex:
            print(f'    {book} {ch}:{k} pick model error: {ex}'); time.sleep(5); continue
        picked = []
        for x in r.get('words') or []:
            m = re.search(r'[HG]\d+', str(x).upper())
            if m and m.group(0) in by and m.group(0) not in picked:
                picked.append(m.group(0))
        if picked:
            break
        print(f'    {book} {ch}:{k} pick retry {la + 1}: {r.get("words")}')
    if not picked:
        picked = [e['s'] for e in entries if len(e['translit']) > 2 and _plain(e['translit']) in syn_plain]
    picked = picked[:3]
    return ''.join(word_card(e) for e in entries if e['s'] in picked)

def gen_chapter(args, book, ch, all_voices):
    books = load(os.path.join(ROOT, 'data/bible/books.json'))
    entry = next((b for b in (books if isinstance(books, list) else books.get('books', [])) if b.get('id') == book), {})
    book_name = entry.get('name') or book.title()
    bsb = load(os.path.join(ROOT, f'data/bible/BSB/{book}.json'))['chapters'][str(ch)]
    src_keys = sorted(load(os.path.join(ROOT, f'data/commentary/cow/{book}/{ch}.json')).keys(), key=int)
    prose = load(os.path.join(ROOT, f'data/commentary/cow-synthesis/{book}/{ch}.json'))
    tags = load(os.path.join(ROOT, f'data/commentary/cow-synthesis-tags/{book}/{ch}.json'))
    keys = sorted(prose, key=int)
    # a transliteration that is also an English word of the chapter (Rahab, Selah) is not stray Hebrew
    bible_words = {_plain(w) for w in re.findall(r'[A-Za-z]+', ' '.join(map(str, bsb.values())))}
    out = {}
    for i, k in enumerate(keys):
        t = tags.get(k) or {}
        if t.get('range'):
            lo, hi = [int(x) for x in t['range'].split('-')] if '-' in t['range'] else (int(t['range']),) * 2
        else:
            lo = int(k); hi = (int(keys[i + 1]) - 1) if i + 1 < len(keys) else int(src_keys[-1])
        if i + 1 == len(keys):
            # the synthesis can stop short of the chapter (Psalm 108 ends at v.7; 8-13 repeat Psalm 60):
            # the last section still notes every remaining verse
            hi = max(hi, int(src_keys[-1]))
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
            heb = sorted({a for a in tr_ok if len(a) > 2 and _plain(a) not in syn_plain and _plain(a) not in bible_words
                          and re.search(r'(?<![\w\u02b0-\u02ff])' + re.escape(a) + r'(?![\w\u02b0-\u02ff])', elsewhere)})
            if heb:
                print(f'    {book} {ch}:{k} retry {attempt + 1}: Hebrew outside the language note {heb[:4]}')
                continue
            if bad and not missing and attempt == args.tries - 1 and all(PLACEHOLDER.fullmatch(x) for x in bad):
                # last try and the stand-in is the only fault: it names no one, so say it in plain English
                fix = lambda x: re.sub(r'\bA commentator\b', 'One interpreter', re.sub(r'\ba commentator\b', 'one interpreter', x)) if isinstance(x, str) else x
                r = {f: fix(v) for f, v in r.items()}
                notes = {v: fix(t) for v, t in notes.items()}
                print(f'    {book} {ch}:{k} last try: "a commentator" written as "one interpreter"')
                bad = []
            if bad or missing:
                print(f'    {book} {ch}:{k} retry {attempt + 1}: names {bad[:3]} missing {missing[:5]} got {[x.get('v') for x in r.get('verses') or []][:8]}')
                continue
            lang = lang_note(args, book, ch, k, text, word_entries(book, ch, vkeys), anon, syn_plain)
            wit = voice_cards(t, allowed)
            sec = {
                'pericope_label': t.get('pericope_label') or r['pericope_label'],
                'range': f'{lo}-{hi}' if hi > lo else str(lo),
                'exposition': fix_labels(wrap_p(drop_translits(to_links(md_to_html(r['exposition']), book_name, ch), tr_ok))),
                'original_language': lang,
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
                 'Each question points to a verse of this chapter with a token [[V]] (V = its verse number) and asks the reader to apply it. '
                 'Name no commentators.', f'{book_name} {ch}:\n{whole}', META_SCHEMA)
        out = {'_meta': {'title': m.get('title', ''), 'reflection': [autolink_bare(to_links(q, book_name, ch)) for q in m.get('reflection', [])][:4]}, **out}
    except Exception as e:
        print(f'    {book} {ch}: meta failed ({e}); writing without it')
    return out, None

def relang_chapter(args, book, ch, all_voices):
    """The existing draft with each section's original_language rebuilt as word cards."""
    data = load(os.path.join(ROOT, f'data/commentary/exposition/{book}/{ch}.json'))
    bsb = load(os.path.join(ROOT, f'data/bible/BSB/{book}.json'))['chapters'][str(ch)]
    prose = load(os.path.join(ROOT, f'data/commentary/cow-synthesis/{book}/{ch}.json'))
    for k, sec in data.items():
        if k == '_meta':
            continue
        vkeys = [x['v'] for x in sec.get('verses') or []]
        syn = re.sub(r'<[^>]+>', ' ', prose.get(k) or '')
        text = '\n'.join(f'{v}. {bsb.get(v, "")}' for v in vkeys)
        sec['original_language'] = lang_note(args, book, ch, k, text, word_entries(book, ch, vkeys),
                                             anonymize(syn, all_voices), _plain(syn))
    return data, None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('book'); ap.add_argument('chapters')
    ap.add_argument('--model', default='gemma3:12b'); ap.add_argument('--host', default='http://localhost:11434')
    ap.add_argument('--tries', type=int, default=3); ap.add_argument('--skip-existing', action='store_true')
    ap.add_argument('--lang-only', action='store_true', help='rewrite only original_language in existing drafts')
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
        if args.lang_only and not os.path.exists(p):
            continue
        t0 = time.time()
        data, err = (relang_chapter if args.lang_only else gen_chapter)(args, args.book, ch, all_voices)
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

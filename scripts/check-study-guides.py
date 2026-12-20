#!/usr/bin/env python3
"""check-study-guides.py — a group study guide quotes the Bible truly and links to real passages.

data/study-guides/<slug>.json (Step 6, 2026-12-20) is drawn by src/pages/study-guides/[guide]/. Its text quotes
Scripture in curly quotes and marks Bible references as {Book c:v} or {Book c:v|label}. This check:
  * every phrase in curly quotes (“…”) is the Berean Standard Bible's own wording, found somewhere in the BSB;
  * every {reference} and every session's ref and scripture names a book and verses the BSB has;
  * every session has a title, a key idea, teaching, at least four questions, and leader notes for each question;
  * the leader's notes are one for each question, in order.

    python3 scripts/check-study-guides.py            # all guides
    python3 scripts/check-study-guides.py john       # one

Exit non-zero on any failure.
"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []


def fail(msg):
    fails.append(msg)
    print('FAIL  ' + msg)


def norm(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    s = s.replace('’', "'").replace('‘', "'").replace('—', ' ').replace('–', ' ')
    s = re.sub(r"[^a-z0-9' ]+", ' ', s.lower())
    return re.sub(r'\s+', ' ', s).strip()


books = json.load(open(os.path.join(ROOT, 'data/bible/books.json'), encoding='utf-8'))
by_name = {}
for b in books:
    by_name[b['name'].lower()] = b['id']
by_name['psalm'] = 'psalms'
bsb, whole = {}, []
for b in books:
    p = os.path.join(ROOT, 'data/bible/BSB', b['id'] + '.json')
    if not os.path.exists(p):
        continue
    ch = json.load(open(p, encoding='utf-8')).get('chapters') or {}
    bsb[b['id']] = ch
    for c in ch.values():
        for t in c.values():
            whole.append(norm(str(t)))
WHOLE = ' | '.join(whole)
REF = re.compile(r'^((?:[1-3] )?[A-Za-z ]+?) (\d+)(?::(\d+)(?:-(\d+)(?::(\d+))?)?)?$')


def ref_ok(ref):
    m = REF.match(ref.strip())
    if not m:
        return False
    bid = by_name.get(m.group(1).lower())
    if not bid or bid not in bsb:
        return False
    c1 = m.group(2)
    if c1 not in bsb[bid]:
        return False
    if m.group(3) and m.group(3) not in bsb[bid][c1]:
        return False
    if m.group(5):                                   # John 1:19-2:25
        c2, v2 = m.group(4), m.group(5)
        return c2 in bsb[bid] and v2 in bsb[bid][c2]
    if m.group(4):
        return m.group(4) in bsb[bid][c1] or m.group(4) in bsb[bid].keys()
    return True


def texts(g):
    yield 'intro', g.get('intro', '')
    for i, p in enumerate(g.get('overview', [])):
        yield f'overview {i + 1}', p
    for n, s in enumerate(g.get('sessions', []), 1):
        for k in ('title', 'key_idea'):
            yield f'session {n} {k}', s.get(k, '')
        for i, p in enumerate(s.get('teaching', [])):
            yield f'session {n} teaching {i + 1}', p
        for i, q in enumerate(s.get('questions', [])):
            yield f'session {n} question {i + 1}', q
        L = s.get('leader') or {}
        for k in ('aim', 'open', 'close'):
            yield f'session {n} leader {k}', L.get(k, '')
        for i, q in enumerate(L.get('notes', [])):
            yield f'session {n} leader note {i + 1}', q


def page_questions(slug):
    """The questions of a hand-built guide page, session by session, as plain text."""
    s = open(os.path.join(ROOT, 'src/pages/study-guides', slug, 'index.astro'), encoding='utf-8').read()
    out = []
    for part in s.split('class="sg-session-header"')[1:]:
        ol = re.search(r'sg-questions__list">(.*?)</ol>', part, re.S)
        out.append([re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', q)).strip() for q in re.findall(r'<li>(.*?)</li>', ol.group(1), re.S)] if ol else [])
    return out


def check_leader(path):
    g = json.load(open(path, encoding='utf-8'))
    name = 'leader/' + os.path.basename(path)
    for k in ('slug', 'title', 'sessions'):
        if not g.get(k):
            fail(f'{name}: no {k}')
    try:
        page = page_questions(g.get('slug', ''))
    except OSError:
        fail(f'{name}: no hand-built guide page for {g.get("slug")}')
        page = []
    if len(page) != len(g.get('sessions', [])):
        fail(f'{name}: {len(g.get("sessions", []))} sessions, but the guide page has {len(page)}')
    for n, s in enumerate(g.get('sessions', []), 1):
        for k in ('title', 'ref', 'questions', 'leader'):
            if not s.get(k):
                fail(f'{name}: session {n} has no {k}')
        if s.get('ref') and not ref_ok(s['ref']):
            fail(f'{name}: session {n} ref {s["ref"]} is not in the BSB')
        if n <= len(page) and s.get('questions') != page[n - 1]:
            fail(f'{name}: session {n} questions no longer match the guide page; copy them again')
        L = s.get('leader') or {}
        for k in ('aim', 'open', 'close'):
            if not L.get(k):
                fail(f'{name}: session {n} leader has no {k}')
        if len(L.get('notes', [])) != len(s.get('questions', [])):
            fail(f'{name}: session {n} has {len(s.get("questions", []))} questions but {len(L.get("notes", []))} leader notes')
    quotes = refs = 0
    for where, t in texts(g):
        if ' question ' in where:
            continue                                    # the page's own wording, checked on the page
        for r in re.findall(r'\{([^}|]+)(?:\|[^}]*)?\}', t):
            refs += 1
            if not ref_ok(r):
                fail(f'{name}: {where}: {{{r}}} is not a passage in the BSB')
        for q in re.findall(r'“([^”]+)”', t):
            quotes += 1
            for part in re.split(r'…|\.\.\.', q):
                nq = norm(part)
                if nq and nq not in WHOLE:
                    fail(f'{name}: {where}: “{q}” is not the BSB\'s wording')
                    break
    print(f'  ok  {name}: {len(g.get("sessions", []))} sessions, {quotes} quotations and {refs} references checked')


def check(path):
    g = json.load(open(path, encoding='utf-8'))
    name = os.path.basename(path)
    for k in ('slug', 'book', 'title', 'intro', 'key_verse', 'overview', 'sessions'):
        if not g.get(k):
            fail(f'{name}: no {k}')
    if g.get('key_verse') and not ref_ok(g['key_verse']):
        fail(f'{name}: key verse {g["key_verse"]} is not in the BSB')
    for n, s in enumerate(g.get('sessions', []), 1):
        for k in ('title', 'ref', 'scripture', 'key_idea', 'teaching', 'questions', 'leader'):
            if not s.get(k):
                fail(f'{name}: session {n} has no {k}')
        for k in ('ref', 'scripture'):
            if s.get(k) and not ref_ok(s[k]):
                fail(f'{name}: session {n} {k} {s[k]} is not in the BSB')
        if len(s.get('questions', [])) < 4:
            fail(f'{name}: session {n} has fewer than four questions')
        L = s.get('leader') or {}
        for k in ('aim', 'open', 'close'):
            if not L.get(k):
                fail(f'{name}: session {n} leader has no {k}')
        if len(L.get('notes', [])) != len(s.get('questions', [])):
            fail(f'{name}: session {n} has {len(s.get("questions", []))} questions but {len(L.get("notes", []))} leader notes')
    quotes = refs = 0
    for where, t in texts(g):
        for r in re.findall(r'\{([^}|]+)(?:\|[^}]*)?\}', t):
            refs += 1
            if not ref_ok(r):
                fail(f'{name}: {where}: {{{r}}} is not a passage in the BSB')
        for q in re.findall(r'“([^”]+)”', t):
            quotes += 1
            # an ellipsis marks words left out: each part must be the BSB's own
            for part in re.split(r'…|\.\.\.', q):
                nq = norm(part)
                if nq and nq not in WHOLE:
                    fail(f'{name}: {where}: “{q}” is not the BSB\'s wording')
                    break
    print(f'  ok  {name}: {len(g.get("sessions", []))} sessions, {quotes} quotations and {refs} references checked')


paths = sorted(glob.glob(os.path.join(ROOT, 'data/study-guides/*.json')))
if len(sys.argv) > 1:
    paths = [p for p in paths if os.path.basename(p)[:-5] in sys.argv[1:]] or [os.path.abspath(a) for a in sys.argv[1:] if a.endswith('.json')]
for p in paths:
    check(p)
if len(sys.argv) == 1:
    for p in sorted(glob.glob(os.path.join(ROOT, 'data/study-guides/leader/*.json'))):
        check_leader(p)
print()
print(f'{len(fails)} FAILURE(S)' if fails else 'study guides are true to the text')
sys.exit(1 if fails else 0)

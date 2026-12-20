# -*- coding: utf-8 -*-
"""Builds data/lessons/aramaic.json from scripts/lessons/aramaic*.py, and refuses Aramaic it cannot vouch for.

    python scripts/build-aramaic-lessons.py            check, and say what it would write
    python scripts/build-aramaic-lessons.py --write    check, and write the files
    python scripts/build-aramaic-lessons.py --form מַלְכָּא       what a form can be

A copy of scripts/build-hebrew-lessons.py, changed where Aramaic differs. What is checked, for every Aramaic word in
every story, exercise and table:
  1. The form occurs in the Aramaic chapters of the Old Testament (the words data/interlinear marks "a": 1), with the
     parsing we give it; or it is a prefix joined by rule to a form that occurs; or it is listed in BY_RULE with a reason.
  2. The word has been taught by this lesson, and so has the kind of form it is (plural, "the", "my", "he did" …).
  3. A form that could mean two things is marked in the lesson text with {part of its parsing}, never guessed.
  4. A form found only at a pause in the Bible is refused inside a sentence.
  5. An adjective agrees with the noun before it in gender, number and "the"; a verb before its subject agrees with
     it; a joined noun ("house of") has a noun after it.
  6. Bible lines are word for word in the named verse.
  7. The right answer of each gap makes a sentence that passes all of the above; wrong answers are real forms.
The stems are named as Aramaic names them (Peal, Pael, Haphel …; scripts/lessons/aramaic_forms.py), though the data
tags them with the Hebrew names. It cannot check that a sentence is good style: sentences follow patterns from Daniel.

CHANGE? Add words to WORDS and lessons to LESSONS in scripts/lessons/aramaic*.py; then run with --write.
VERIFY: put "מַלְכָּא רַב" in a story → refused (the king is "the", so "great" must be too: מַלְכָּא רַבָּא).
"""
import collections, fnmatch, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'lessons'))
sys.stdout.reconfigure(encoding='utf-8')
import aramaic_forms as A  # noqa: E402
import hebrew_forms as H  # noqa: E402  (pointed at the Aramaic words by aramaic_forms)
import aramaic as L  # noqa: E402
for _m in ('aramaic2', 'aramaic3', 'aramaic4'):
    if not os.path.exists(os.path.join(ROOT, 'scripts', 'lessons', _m + '.py')): continue
    _x = __import__(_m)
    for _k in _x.WORDS:
        if _k in L.WORDS: sys.exit(f'{_m}: {_k} is already in WORDS')
    L.WORDS.update(_x.WORDS); L.BY_RULE += getattr(_x, 'BY_RULE', []); L.LESSONS += _x.LESSONS; L.PARTS += _x.PARTS
    for _a in ('NEW', 'SAY', 'PAUSE_OK'):
        if hasattr(_x, _a):
            (getattr(L, _a).update if isinstance(getattr(L, _a), (dict, set)) else getattr(L, _a).extend)(getattr(_x, _a))

norm, split = H.norm, H.split
T = H.table()
H.SHORT_O |= {norm(x) for x in L.SHORT_O}
for _k, _v in L.SAY.items(): H.STRESS[norm(_k)] = _v
problems = []


def bad(where, msg): problems.append(f'{where}: {msg}')


# ── words ────────────────────────────────────────────────────────────────────
BY_STRONG = {}
for key, w in {**L.WORDS, **L.NEW}.items():
    w.setdefault('show', key)
    for g in ([w['g']] if isinstance(w['g'], str) else w['g']):
        if g:
            if g in BY_STRONG: sys.exit(f'{g} is both {BY_STRONG[g]} and {key}')
            BY_STRONG[g] = key
ALL = {**L.NEW, **L.WORDS}
RULED = collections.defaultdict(list)
for f, g, code, why in L.BY_RULE:
    if (g, code) in T.get(norm(f), {}): bad('BY_RULE', f'{f} does occur; remove it')
    RULED[norm(f)].append((g, code))
used_rule, used_prefix = collections.Counter(), collections.Counter()


def key_of(s, code, form):
    if s: return BY_STRONG.get(s)
    c = [x for x in norm(form) if 'א' <= x <= 'ת']
    c = c[1] if c[0] == 'ו' and len(c) > 1 else c[0]
    return {'ל': 'לְ', 'ב': 'בְּ', 'כ': 'כְּ', 'מ': 'מִן'}.get(c)


# the kinds of form a lesson can open with "allow"
def kinds(code, key=None):
    pre, core, suf = split(code); w = ALL.get(key, {})
    out = set(pre) - {'Pro-r'}
    if core.startswith('V'):
        m = core.split('-')
        if len(m) < 3: return out | {'odd'}
        stem, tense, who = m[1], m[2], (m + [''])[3]
        if stem != 'Qal': out.add(A.STEM.get(stem, stem))
        if tense == 'Perf': out.add('Perf3' if who[:1] == '3' else 'Perf12')
        elif tense in ('Imperf', 'ConjImperf', 'Imperf.h', 'ConjImperf.h'): out.add('Imperf')
        elif tense.endswith('Cohort'): out.add('Cohort')
        elif tense.endswith('Jus'): out.add('Jus')
        else: out.add(tense)
        if suf and suf != 'Pn': out.add('vsfx')
        if tense in ('Prtcpl', 'QalPassPrtcpl') and who.endswith('c'): out.add('constr')
        if tense in ('Prtcpl', 'QalPassPrtcpl') and who[1:2] == 'p': out.add('pl')
        if who[1:2] == 'f' and tense not in ('Prtcpl', 'QalPassPrtcpl') and who[:1] == '2': out.add('you-f')
    elif core.startswith(('N-', 'Adj', 'Number')) and not core.startswith('N-proper'):
        t = core.split('-')[-1]
        if not core.startswith('Number'):
            if 'p' in t[1:2] and not w.get('one'): out.add('pl')
            if 'd' in t[1:2] and not w.get('one'): out.add('dual')
            if t.endswith('c') and not suf and len(t) > 2 and not w.get('bare'): out.add('constr')
            if t.endswith('d') and len(t) > 2: out.add('the')
        if suf: out.add('my-pl' if 'p' in t[1:2] or 'd' in t[1:2] else 'my')
    elif suf and not core.startswith('N-proper'): out.add('to-me')
    return out


# ── English ──────────────────────────────────────────────────────────────────
WHO = {'3ms': 'he', '3fs': 'she', '2ms': 'you', '2fs': 'you', '1cs': 'I', '3mp': 'they', '3fp': 'they', '3cp': 'they', '2mp': 'you (all)', '2fp': 'you (all)', '1cp': 'we'}
MY = {'3ms': 'his', '3fs': 'her', '2ms': 'your', '2fs': 'your', '1cs': 'my', '3mp': 'their', '3fp': 'their', '2mp': 'your', '2fp': 'your', '1cp': 'our'}
ME = {'3ms': 'him', '3fs': 'her', '2ms': 'you', '2fs': 'you', '1cs': 'me', '3mp': 'them', '3fp': 'them', '2mp': 'you (all)', '2fp': 'you (all)', '1cp': 'us'}
PRE = {'Conj-w': 'and', 'Art': 'the', 'Prep-b': 'in', 'Prep-k': 'like', 'Prep-l': 'to', 'Prep-m': 'from', 'Prep': '', 'Pro-r': 'that', 'Interrog': ''}


def verb(v):
    """'go' or 'go went gone going' → [go, goes, went, gone, going]."""
    p = [x.replace('_', ' ') for x in v.split()] if not isinstance(v, list) else v
    b = p[0]; h, _, t = b.partition(' '); t = ' ' + t if t else ''
    s = h + ('es' if re.search('(s|sh|ch|x|o)$', h) else 's') if not re.search('[^aeiou]y$', h) else h[:-1] + 'ies'
    if len(p) == 4: return [b, s + t, p[1], p[2], p[3]]
    e = h + 'd' if h.endswith('e') else (h[:-1] + 'ied' if re.search('[^aeiou]y$', h) else h + 'ed')
    g = h[:-1] + 'ing' if re.search('[^e]e$', h) else h + 'ing'
    if len(p) == 3: return [b, s + t, p[1], p[1], p[2]]
    return [b, s + t, e + t, e + t, g + t]


def gloss(key, code, form):
    w = ALL[key]
    for pat, en in w.get('tr', {}).items():
        if norm(pat) == norm(form) if re.match('[א-ת]', pat) else fnmatch.fnmatchcase(code, pat):
            if pat[0] == '*' and len(pat) > 1:                     # a pattern that skips the joined words must not lose them
                ps = split(code)[0]
                if 'Prep' not in pat and 'Art' not in pat: en = ' '.join([PRE.get(p, '') for p in ps if p != 'Conj-w' and not (p == 'Art' and en.startswith('the '))] + [en])
                if 'Conj' not in pat and 'Conj-w' in ps and not en.startswith('and '): en = 'and ' + en
            return en.strip()
    pre, core, suf = split(code)
    head = [PRE.get(p, '') for p in pre]
    if suf == 'Pn': suf = ''
    suf = suf.replace(', Pn', '').rstrip('e2') if suf not in ('3ms', '1cs') else suf
    if core.startswith('V') and (w.get('v') or w.get('stems')):
        m = core.split('-'); stem, tense, who = m[1], (m + ['', ''])[2], (m + ['', '', ''])[3]
        vv = w.get('stems', {}).get(stem, w.get('v'))
        if stem in ('Nifal', 'Hitpael', 'Hofal', 'Pual') and stem not in w.get('stems', {}) and vv and w.get('stems', {}) is not None and not key.startswith('נִ') and not re.match('be_|.*self', vv if isinstance(vv, str) else ' '.join(vv)): p = verb(vv)[3].replace(' ', '_'); vv = f'be_{p} was_{p} been_{p} being_{p}'
        if tense == 'Imp' and suf == '3fs' and who == 'ms' and not norm(form).endswith('הּ'): suf = ''      # הַגִּידָה: the long command, not "tell her"
        if vv is None: bad('gloss', f'{key} has no English for {stem}'); return '?'
        v = verb(vv); he = WHO.get(who, ''); obj = ' ' + ME[suf] if suf in ME else ''
        be = v[0] == 'be' or v[0].startswith('be ')
        past = v[2] if not (be and who[:1] != '3' and who != '1cs' or be and who[1:] in ('cp', 'mp', 'fp')) else 'were' + v[2][3:]
        if tense == 'ConsecImperf': x = f'{he} {past}';
        elif tense in ('Perf', 'ConjPerf'): x = f'{he} {past}'
        elif tense in ('Imperf', 'ConjImperf'): x = f'{he} will {v[0]}'
        elif tense.endswith('Jus'): x = f'let {ME.get(who, "him")} {v[0]}' if who[:1] == '3' else f'{v[0]}'
        elif tense.endswith(('Cohort', '.h')): x = f'let {ME.get(who, "me")} {v[0]}' if who[:1] == '1' else f'{he} will {v[0]}'
        elif tense == 'Imp': x = v[0] + obj + '!' + (' (all of you)' if who[1:] in ('p', 'mp', 'fp') or who.endswith('p') else ''); obj = ''
        elif tense == 'Inf':
            subj = suf in ME
            if 'Prep-l' in pre: head.remove('to'); x = 'to ' + v[0]
            elif 'Prep-b' in pre or 'Prep-k' in pre: head = [h for h in head if h not in ('in', 'like')]; x = (f'when {WHO[suf]} {v[2]}' if subj and not w.get('objinf') else 'when … ' + v[2]); obj = '' if subj else obj
            elif 'Prep-m' in pre: x = v[4]
            else: x = v[4]
        elif tense == 'InfAbs': x = 'surely, ' + v[4]
        elif tense == 'QalPassPrtcpl': x = v[3]
        elif tense == 'Prtcpl':
            x = v[3] if stem in ('Pual', 'Hofal') else v[4]
            if 'Art' in pre: head.remove('the'); x = 'the one' + ('s' if 'p' in who[1:2] else '') + ' who ' + ((v[1] if 'p' not in who[1:2] else v[0]) if not be else 'is')
        else: x = v[0]
        if 'Interrog' in pre: return ' '.join(h for h in head if h) + f' {x}{obj}?'.strip()
        return ' '.join([h for h in head if h] + [x + obj]).strip()
    en = w['en'].split(';')[0]
    t = core.split('-')[-1]
    the = len(t) > 2 and t.endswith('d') and not core.startswith('N-proper')
    if suf == '3fs' and core.startswith(('N-', 'Adv')) and not (len(t) > 2 and t.endswith('c')) and not norm(form).endswith('הּ'): suf = ''; head = ['to'] + head if core.startswith('N-') else head     # -ָה, 'towards'
    num = t[1:2] if core.startswith('N-') and not core.startswith('N-proper') else ''
    if num in ('p', 'd') and not w.get('one'): en = w.get('pl') or en.split(',')[0] + 's'
    en = en.split(', ')[0] if suf or pre or the else en
    if core.startswith(('N-', 'Adj', 'Number')) and suf in MY:
        en = f'{MY[suf]} {en}'
    elif suf in ME: en = f'{en} {ME[suf]}'.replace('– ', '')
    elif core.startswith('N-') and t.endswith('c') and len(t) > 2 and not w.get('bare'): en += ' of'
    if the and not en.startswith('the '): en = 'the ' + en
    if 'Interrog' in pre: en += '?'
    return ' '.join([h for h in head if h] + [en]).strip()


# ── reading one word ─────────────────────────────────────────────────────────
def options(form, known=None, tag=None):
    """[(count, key, strong, code)] for a form, taught words only, most frequent first."""
    f = norm(form); out = collections.Counter()
    for (s, code), n in T.get(f, {}).items(): out[(s, code)] += n
    for s, code in RULED.get(f, ()): out[(s, code)] += 1
    got = [(n, key_of(s, c, form), s, c) for (s, c), n in out.items()]
    got = [g for g in got if g[1] and (known is None or g[1] in known)]
    if tag: got = [g for g in got if fit(tag, g[3])]
    src = 'table'
    if got and f in RULED and f not in T: src = 'rule'
    if not got:
        got = [(1, key_of(s, c, form), s, c) for s, c in H.prefixed(form)]
        got = [g for g in got if g[1] and (known is None or g[1] in known) and (not tag or fit(tag, g[3]))]
        src = 'prefix'
    return sorted(got, key=lambda g: -g[0]), src


def fit(tag, code):
    pre, core, suf = split(code)
    return tag in core.split('-') or tag == suf or tag in code


def leans(code):
    """Is this the form of a noun that leans on the next word?"""
    core, suf = split(code)[1:]; t = core.split('-')[-1]
    return core.startswith('N-') and not core.startswith('N-proper') and not suf and len(t) > 2 and t.endswith('c')


def pick(form, tag, known, where, note=True, nxt=None):
    got, src = options(form, known, tag)
    if not tag and src == 'table': got = [g for g in got if g[0] >= .03 * got[0][0]]          # slips in the tables
    if got and len({leans(g[3]) for g in got}) > 1:           # "king" or "king of": the next word decides
        on = bool(nxt) and any(split(c)[1].startswith('N-') and split(c)[0] in ([], ['Art']) for _, _, _, c in options(nxt, known)[0][:1])
        got = [g for g in got if leans(g[3]) == on and not (on and 'Art' in split(g[3])[0])] or got
    if not got:
        al, _ = options(form)
        bad(where, f'{form}{"{" + tag + "}" if tag else ""}: ' + ('not taught yet, or no such tag: ' + '; '.join(f'{k} {c}' for _, k, _, c in al[:4]) if al else 'no such form ' + str([(s, c) for s, c in T.get(norm(form), {})][:4])))
        return None
    top = got[0]; tot = sum(g[0] for g in got)
    gl = gloss(top[1], top[3], form)
    for g in got[1:]:
        if tag or g[0] < max(2, tot * .12) and src != 'prefix': continue
        if src == 'prefix' and split(g[3])[0] == split(top[3])[0] and g[1] == top[1] and split(g[3])[1][:5] == split(top[3])[1][:5]: continue
        if gloss(g[1], g[3], form) != gl:
            bad(where, f'{form} could be {top[1]} {top[3]} ({gl}) or {g[1]} {g[3]} ({gloss(g[1], g[3], form)}): tag it'); break
    if note: (used_prefix if src == 'prefix' else used_rule if src == 'rule' else collections.Counter())[norm(form)] += 1
    return top[1], top[3], gl


WORD = re.compile(r'([א-ת][א-ת֑-ֽֿ-ׇ]*)(?:\{([^}]+)\})?([^א-ת]*)')


def tokens(text):
    out = []
    for m in WORD.finditer(text): out.append([m.group(1), m.group(2), m.group(3)])
    if ''.join(t[0] + ('{' + t[1] + '}' if t[1] else '') + t[2] for t in out) != text.lstrip(' “'): bad(text, 'could not be read as words')
    return out


def hard(form, first=True):
    """As it is printed at the start of a phrase: a first בגדכפת letter has its dagesh."""
    ls = H.letters(norm(form, False)); return H.join(H.harden(ls))


def sentence(text, known, allow, where, extra=()):
    ws = []
    ts = tokens(text)
    for i, (form, tag, after) in enumerate(ts):
        p = pick(form, tag, known, where, nxt=ts[i + 1][0] if i + 1 < len(ts) and not re.search('[.,:;?!—]', after) else None)
        if not p: ws.append([form, '?', '', '?', '', after]); continue
        key, code, gl = p
        new = kinds(code, key) - allow
        if new and (key, norm(form)) not in extra: bad(where, f'{form} is {code}: {sorted(new)} not taught yet')
        if norm(form) in H.PAUSE and norm(form) not in PAUSE_OK and split(code)[1][:8] != 'N-proper' and not re.search('[.?!]', after): bad(where, f'{form} is found only at a pause')
        if '־' in after and DAG_FIRST(form) is False: pass
        ws.append([hard(form), key, code, gl, H.say(hard(form), SAY.get(norm(form))), after])
    agree(ws, where)
    return ws


def DAG_FIRST(form): return True


PAUSE_OK = {norm(x) for x in L.PAUSE_OK}
SAY = {norm(k): v for k, v in L.SAY.items()}


def definite(w):
    pre, core, suf = split(w[2])
    t = core.split('-')[-1]
    return (len(t) > 2 and t.endswith('d')) or core.startswith(('N-proper', 'Pro')) or bool(suf)


def agree(ws, where):
    for i, w in enumerate(ws):
        if not w[2]: continue
        pre, core, suf = split(w[2]); nxt = ws[i + 1] if i + 1 < len(ws) else None
        broke = bool(re.search('[.,:;?!—]', w[5]))
        if core.startswith('N-') and core.endswith('c') and len(core.split('-')[-1]) > 2 and not suf and w[1] not in L.LEANS_OK:
            if broke or not nxt or not nxt[2] or not split(nxt[2])[1].startswith(('N-', 'Num', 'Adj', 'V-Qal-Prtcpl', 'Pro')): bad(where, f'{w[0]} is "… of" with no noun after it')
        if nxt and nxt[2] and not broke and core.startswith('N-') and not core.startswith('N-proper'):
            p2, c2, s2 = split(nxt[2])
            if c2.startswith('Adj') and not p2[:1] == ['Conj-w'] and w[1] not in L.LEANS_OK:
                g1, g2 = core.split('-')[-1], c2.split('-')[-1]
                gen = L.GENDER.get(w[1], g1[:1])
                if gen not in ('c', g2[:1]) and g2[:1] != 'c' or g1[1:2] != g2[1:2]: bad(where, f'{w[0]} {nxt[0]} do not agree ({core}, {c2})')
                if not leans(w[2]) and definite(w) != (g2.endswith('d') and len(g2) > 2): bad(where, f'{w[0]} {nxt[0]}: both or neither must have "the" ({core}, {c2})')
        if core.startswith('V') and nxt and nxt[2] and not broke and 'Perf' in core:
            who = core.split('-')[3] if len(core.split('-')) > 3 else ''
            p2, c2, s2 = split(nxt[2])
            if c2.startswith('N-') and not p2[:1] in (['Prep-b'], ['Prep-l'], ['Prep-k'], ['Prep-m']) and who[:1] == '3':
                g = c2.split('-')[-1]; gen = L.GENDER.get(nxt[1], g[0] if not c2.startswith('N-proper') else g[0])
                if who[1] != 'c' and gen != 'c' and gen != who[1] and nxt[1] not in L.OBJECT_OK: bad(where, f'{w[0]} {nxt[0]}: he and she ({core}, {c2})')


# ── Bible text ───────────────────────────────────────────────────────────────
_books = None


def verse(b, c, v):
    """The Aramaic words of a verse (Daniel 2:4 begins in Hebrew)."""
    global _books
    if _books is None: _books = {}
    if b not in _books: _books[b] = json.load(open(os.path.join(ROOT, 'data', 'interlinear', b + '.json'), encoding='utf-8'))
    return [w for w in _books[b][str(c)][str(v)] if w.get('w') and w.get('a')]


def shown(raw):
    raw = H.MARKS.sub(r'\1', raw)
    end = '־' if raw.rstrip().endswith('־') else ('׃' if '׃' in raw else ' ')
    return norm(raw, False), end


# A word whose usual gloss reads wrongly in one verse: (reading and verse, form) -> gloss.
AT = {('read-daniel-5 10', 'לָקֳבֵל'): 'because of', ('read-daniel-5 31', 'כְּבַר'): 'aged about'}


def bible_words(ws, known, where, new=None):
    out = []
    for w in ws:
        f, end = shown(w['w'])
        if not f: continue
        key = key_of(w.get('s') or '', w['p'], f)
        if not key: bad(where, f'{f} {w.get("s")} ({w["text"]}) has no entry: add it to WORDS or NEW'); key = '?'
        gl = {(k[0], norm(k[1])): g for k, g in AT.items()}.get((where.split(' ', 1)[-1], norm(f))) or (gloss(key, w['p'], f) if key != '?' else '?')
        t = [f, key, w['p'], gl, H.say(w['w'], SAY.get(norm(f)) or H.stress_of(w['w'])), end]
        if key not in known and key != '?': t.append(1) if new is not None else bad(where, f'{f} ({key}) is not taught')
        if new is not None and key not in known and key != '?': new[key] += 1
        out.append(t)
    return out


# ── lessons ──────────────────────────────────────────────────────────────────
def card(key, en=None, show=None):
    w = ALL[key]; sh = show or w['show']
    g = w['g'] if isinstance(w['g'], str) else w['g'][0]
    return {'k': key, 'show': sh, 'en': (en or w['en']).replace('_', ' '), 'g': g, 'say': w.get('say') or ', '.join(H.say(hard(x), SAY.get(norm(x))) for x in sh.split(', '))} if not w.get('pre') else {'k': key, 'show': sh, 'en': (en or w['en']).replace('_', ' '), 'g': '', 'say': w['say'] if sh == w['show'] else H.say(sh, SAY.get(norm(sh)))}


def table_check(t, where):
    for r in t['rows']:
        if len(r) != len(t['cols']): bad(where, f'table row {r} is not as long as the headings')
        for c in r[1:]:
            for form in re.findall('[א-ת][א-ת֑-ֽֿ-ׇ]*', c):
                if not options(form)[0]: bad(where, f'table: no such form {form}')


QUOTED = {'הִתְ', 'דבר', 'נָגַד', 'יהוה'}                          # roots and parts of words that explanations quote


def notes_check(l, where):
    """Hebrew quoted in the explanations: every whole word must be a real form. Parts of words (-ִי, יְ…) are passed over."""
    texts = list(l['idea']) + [q[-1] for q in l.get('practice', [])] + [(l.get('bible') or {}).get('note', ''), (l.get('story') or {}).get('note', '')]
    for t in texts:
        t = t.replace('**', '')
        for m in re.finditer('(-?)([א-ת][א-ת֑-ֽֿ-ׇ]*)([-…]?)', t):
            f = m.group(2)
            if m.group(1) or m.group(3) or sum('א' <= c <= 'ת' for c in f) < 3 or f in QUOTED or f in ALL: continue
            if not T.get(norm(f)) and norm(f) not in RULED and not H.prefixed(f): bad(where, f'explanation: no such form {f}')


def main():
    known, allow, met = set(), {'odd'}, collections.Counter()
    out = []; nwords = 0; readings = {}
    for n, l in enumerate(L.LESSONS, 1):
        where = f'{n} {l["id"]}'
        o = {'id': l['id'], 'n': n, 'title': l['title'], 'sub': l['sub'], 'idea': l['idea']}
        for p in l['idea']:
            if p.count('**') % 2: bad(where, 'odd ** in ' + p[:40])
        notes_check(l, where)
        if l.get('letters') or l.get('vowels'):
            for k in ('letters', 'pairs', 'pairsTitle', 'lettersTitle', 'readIntro'):
                if k in l: o[k] = l[k]
            o['read'] = []
            for r in l['read']:
                if not options(r[0])[0] and not T.get(norm(r[0])) and not H.prefixed(r[0]): bad(where, f'no such form {r[0]}')
                o['read'].append([hard(r[0]), r[1], r[2], H.say(hard(r[0]), SAY.get(norm(r[0])))])
            out.append(o); continue
        if l.get('read1'):
            b, c = l['read1']; new = collections.Counter(); tot = kn = 0; vs = []
            eng = json.load(open(os.path.join(ROOT, 'data', 'bible', 'BSB', b + '.json'), encoding='utf-8'))
            for v in json.load(open(os.path.join(ROOT, 'data', 'interlinear', b + '.json'), encoding='utf-8'))[str(c)]:
                if not verse(b, c, v): continue
                ws = bible_words(verse(b, c, v), known, f'{where} {v}', new)
                tot += len(ws); kn += sum(len(w) == 6 for w in ws)
                vs.append({'v': int(v), 'w': ws, 'en': english(eng, c, v)})
            later = collections.Counter(w for bb, cc in L.READ for v in (1,) for w in READ_WORDS(bb, cc))
            keep = [k for k in new if later[k] > 1]; once = [k for k in new if later[k] <= 1]
            o['ref'] = [b, c]; o['words'] = [card(k) for k in keep]; o['also'] = []; o['once'] = [card(k) for k in once]
            known |= set(keep)
            print(f'  {b} {c}: {tot} Aramaic words, {kn} known ({kn / tot:.1%}), {len(keep)} new words kept, {len(once)} used once')
            readings[l['id']] = {'verses': vs}; out.append(o); continue
        for k in l['words']:
            if k not in L.WORDS: bad(where, f'{k} is not in WORDS'); continue
            if k in known: bad(where, f'{k} is taught twice')
        ks = [k for k in l['words'] if k in L.WORDS]
        known |= set(ks); allow |= set(l.get('allow', []))
        for k in ks:
            if L.WORDS[k].get('pre'): allow.add(L.WORDS[k]['pre'])
        o['words'] = [card(k) for k in ks]
        extra = set()
        o['also'] = []
        for k, en, form in l.get('also', []):
            extra.add((k, norm(form))); ALSO.add((k, norm(form)))
            if not options(form)[0]: bad(where, f'also: no such form {form}')
            c = card(k, en, form); c['k'] = k + '|' + form; o['also'].append(c)
        ex = ALSO
        if l.get('source'): o['machen'] = l['source']
        if l.get('table'): table_check(l['table'], where); o['table'] = {k: v for k, v in l['table'].items() if k in ('title', 'cols', 'rows', 'fill')}
        st = l['story']
        o['story'] = {'title': sentence(st['title'], known, allow, where + ' title', ex), 'en': st['en'], 'note': st['note'], 'frames': []}
        for i, (pic, he, en) in enumerate(st['frames'], 1):
            ws = sentence(he, known, allow, f'{where} story {i}', ex); nwords += len(ws)
            for w in ws: met[w[1]] += 1
            o['story']['frames'].append({'pic': pic, 'w': ws, 'en': en})
        o['practice'] = []
        for i, q in enumerate(l['practice'], 1):
            wh = f'{where} practice {i}'
            if q[0] == 'gap':
                _, he, opts, en, why = q
                ws = sentence(he.replace('___', opts[0]), known, allow, wh, ex)
                clean = [re.sub(r'\{.*?\}', '', x) for x in opts]
                at = len(tokens(he.split('___')[0])) if he.split('___')[0].strip() else 0
                for x in clean[1:]:
                    if not options(x)[0]: bad(wh, f'no such form {x}')
                o['practice'].append({'t': 'gap', 'w': ws, 'at': at, 'en': en, 'opts': [hard(x) for x in clean], 'why': why})
            else:
                _, he, opts, _, why = q
                o['practice'].append({'t': 'mean', 'w': sentence(he, known, allow, wh, ex), 'opts': opts, 'why': why})
            if len(set(q[2])) != len(q[2]): bad(wh, 'two options are the same')
            if why.count('**') % 2: bad(wh, 'odd **')
        b = l['bible']; known |= set(b.get('words', []))
        for k in b.get('words', []):
            if k not in L.WORDS: bad(where, f'bible word {k} is not in WORDS')
        o['bible'] = {'words': [card(k) for k in b.get('words', []) if k in L.WORDS], 'lines': [], 'note': b['note']}
        for bk, c, v, he, en in b['lines']:
            full = verse(bk, c, v); wh = f'{where} {bk} {c}:{v}'
            if he == '*': use, whole = full, True
            else:
                want = [norm(x) for x in re.findall('[א-ת][א-ת֑-ֽֿ-ׇ]*', he)]
                have = [norm(shown(w['w'])[0]) for w in full]
                at = next((i for i in range(len(have)) if have[i:i + len(want)] == want), None)
                if at is None: bad(wh, f'not word for word: {" ".join(have)}'); continue
                use, whole = full[at:at + len(want)], len(want) == len(full)
            o['bible']['lines'].append({'w': bible_words(use, known, wh), 'en': en, 'ref': [bk, c, v], 'whole': whole})
        if b['note'].count('**') % 2: bad(where, 'odd ** in the note')
        out.append(o)
    ids = [l['id'] for l in out]
    for p in L.PARTS:
        if p[0] not in ids: bad('PARTS', p[0])
    unused = [k for k in L.WORDS if k not in known and k not in {x for l in L.LESSONS for x in l.get('words', [])}]
    if unused: print('in WORDS but never taught:', ' '.join(unused))
    once = [k for k in known if not met[k] and k in L.WORDS and not L.WORDS[k].get('pre')]
    print(len(once), 'taught words no story uses:', ' '.join(once))
    print(len(used_prefix), 'words made by the prefix rules:', ', '.join(sorted(used_prefix)))
    print(len(used_rule), 'forms by rule:', ', '.join(sorted(used_rule)))
    for p in problems: print('✗', p)
    print(f'{"FAILED: " + str(len(problems)) if problems else "OK"}: {len(out)} lessons, {len(known)} words, {nwords} words of story')
    dic = {k: (w['g'] if isinstance(w['g'], str) else w['g'][0]) for k, w in ALL.items()}
    doc = {'lang': 'aramaic', 'parts': L.PARTS, 'dict': dic, 'lessons': out}
    stems(doc); stems(readings)
    if '--write' in sys.argv and not problems:
        for name, d in [('aramaic', doc)] + [('aramaic-' + k, v) for k, v in readings.items()]:
            p = os.path.join(ROOT, 'data', 'lessons', name + '.json')
            with open(p, 'w', encoding='utf-8', newline='\n') as f: json.dump(d, f, ensure_ascii=False, separators=(',', ':'))
            print('wrote', os.path.relpath(p, ROOT), os.path.getsize(p), 'bytes')
    return bool(problems)


ALSO = set()


def stems(x):
    """Every word written out as [form, key, code, …]: its code gets the Aramaic stem name."""
    if isinstance(x, dict):
        for v in x.values(): stems(v)
    elif isinstance(x, list):
        if len(x) >= 5 and all(isinstance(y, str) for y in x[:5]) and re.match('[א-ת]', x[0]) and x[2].startswith(('V-', 'Conj', 'Prep')):
            x[2] = A.aramaic_code(x[2], x[0])
        else:
            for v in x: stems(v)


def READ_WORDS(b, c):
    if (b, c) not in _rw:
        d = json.load(open(os.path.join(ROOT, 'data', 'interlinear', b + '.json'), encoding='utf-8'))[str(c)]
        _rw[(b, c)] = [key_of(w.get('s') or '', w['p'], shown(w['w'])[0]) for v in d.values() for w in v if w.get('w') and w.get('a') and shown(w['w'])[0]]
    return _rw[(b, c)]


_rw = {}


def english(d, c, v):
    ch = d.get('chapters', d)
    x = ch[str(c)] if isinstance(ch, dict) else ch[int(c) - 1]
    x = x.get('verses', x) if isinstance(x, dict) else x
    t = x[str(v)] if isinstance(x, dict) else x[int(v) - 1]
    return re.sub('<.*?>', '', t if isinstance(t, str) else t.get('text', '')).strip()


def prove():
    by = collections.defaultdict(set)
    for f, c in H.bare().items():
        for k in c: by[k].add(f)
    ok = no = 0; miss = collections.Counter()
    for f, c in T.items():
        for (s, code), n in c.items():
            pre, core, suf = split(code); r = ', '.join(pre)
            if not pre or 'Consec' in core or r not in H.RULES: continue
            cand = {norm(H.RULES[r](b)) for b in by.get((s, core, suf), ())}
            if not cand: continue
            if f in cand: ok += n
            else: no += n; miss[f] += n
    print(f'prefix rules: {ok} of {ok + no} words come out as the text has them ({ok / (ok + no):.1%}). Most missed:', ', '.join(f'{f} {n}' for f, n in miss.most_common(20)))


if __name__ == '__main__':
    if '--form' in sys.argv:
        for f in sys.argv[sys.argv.index('--form') + 1:]: print(f, H.say(f), [(s, A.aramaic_code(c, f), n) for (s, c), n in T.get(norm(f), {}).items()], H.prefixed(f)[:5])
    else: sys.exit(main())

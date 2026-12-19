# -*- coding: utf-8 -*-
"""Builds data/lessons/greek.json from scripts/lessons/greek.py, and refuses Greek it cannot vouch for.

    python scripts/build-lessons.py            check, and say what it would write
    python scripts/build-lessons.py --write    check, and write the file
    python scripts/build-lessons.py --prove    test the accent rules on the whole New Testament

What is checked, for every Greek word in every story, exercise and table:
  1. The form occurs in the Greek New Testament (data/interlinear), with the meaning of form we give it.
  2. The word has been taught by this lesson, and so has that form of it (case, number, person, tense).
  3. A form that could be two things (neuter nouns) is marked in the lesson text, never guessed.
  4. Accents are worked out by rule from the dictionary form and the neighbouring words.
  5. The article before a noun agrees with it in case, gender and number.
  6. Bible lines are word for word in the named verse.
  7. οὐ / οὐκ / οὐχ suits the next word.
  8. The right answer of each gap makes a sentence that passes all of the above; wrong answers are real forms.
It cannot check that a sentence is good style: sentences follow patterns from the New Testament and Machen.

CHANGE? Add words to WORDS and lessons to LESSONS in scripts/lessons/greek.py; then run with --write.
VERIFY: put "ἐν ὁ οἶκος" in a story → refused ("ἐν must be followed by D").
"""
import collections, fnmatch, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'lessons'))
import greek as L  # noqa: E402
for _m in ('greek2', 'greek3', 'greek4', 'greek5'):      # later parts of the course add to the first
    if not os.path.exists(os.path.join(ROOT, 'scripts', 'lessons', _m + '.py')): continue
    _x = __import__(_m)
    for _k in _x.WORDS:
        if _k in L.WORDS: sys.exit(f'{_m}: {_k} is already in WORDS')
    L.NEW = getattr(_x, 'NEW', {})
    L.WORDS.update(_x.WORDS); L.BY_RULE += _x.BY_RULE; L.LESSONS += _x.LESSONS; L.PARTS += _x.PARTS
    for _k, _t in getattr(_x, 'MORE', {}).items(): L.WORDS[_k].update(_t)
sys.stdout.reconfigure(encoding='utf-8')

NT = ('matthew mark luke john acts romans 1corinthians 2corinthians galatians ephesians philippians colossians 1thessalonians '
      '2thessalonians 1timothy 2timothy titus philemon hebrews james 1peter 2peter 1john 2john 3john jude revelation').split()
GRAVE, ACUTE, CIRC, DIAER, SUB = '̀', '́', '͂', '̈', 'ͅ'
SMOOTH, ROUGH = '̓', '̔'
VOWELS = 'αεηιουω'
DIPH = {'αι', 'ει', 'οι', 'υι', 'αυ', 'ευ', 'ηυ', 'ου'}
PROCLITIC = {'ὁ', 'ἡ', 'οἱ', 'αἱ', 'ἐν', 'εἰς', 'ἐκ', 'ἐξ', 'οὐ', 'οὐκ', 'οὐχ', 'εἰ', 'ὡς'}
ENCLITIC = {'μου', 'μοι', 'με', 'σου', 'σοι', 'σε', 'εἰμι', 'ἐστιν', 'ἐστι', 'ἐσμεν', 'ἐστε', 'εἰσιν', 'εἰσι'}
PREP_CASE = {'ἐν': 'D', 'εἰς': 'A', 'ἐκ': 'G', 'πρός': 'A', 'ἀπό': 'G', 'σύν': 'D', 'πρό': 'G', 'διά': 'GA', 'μετά': 'GA', 'περί': 'GA', 'ὑπό': 'GA',
             'κατά': 'GA', 'ὑπέρ': 'GA', 'ἐπί': 'GDA', 'παρά': 'GDA', 'ἕως': 'G', 'ἐνώπιον': 'G', 'ἔμπροσθεν': 'G', 'ἔξω': 'G', 'χωρίς': 'G'}
LEANS = {'G5100', 'G5037', 'G1473', 'G4771', 'G1510', 'G5346', 'G1065', 'G4218'}      # words with forms that lean on the one before
PREP_EN = {('διά', 'G'): 'through', ('διά', 'A'): 'because of', ('μετά', 'G'): 'with', ('μετά', 'A'): 'after', ('ὑπό', 'G'): 'by', ('ὑπό', 'A'): 'under',
           ('ἐπί', 'A'): 'onto, on', ('κατά', 'A'): 'according to', ('κατά', 'G'): 'against', ('παρά', 'G'): 'from', ('παρά', 'D'): 'with, beside', ('παρά', 'A'): 'beside, along'}
BARE = {'of me, my': 'me', 'to me': 'me', 'of you, your': 'you', 'to you': 'you', 'of him, his': 'him', 'to him': 'him', 'of her, her': 'her', 'to her': 'her', 'of it, its': 'it', 'to it': 'it',
        'of us, our': 'us', 'to us': 'us', 'of you (all), your': 'you (all)', 'to you (all)': 'you (all)', 'of them, their': 'them', 'to them': 'them'}
FLEX = r'(N|Art|Adj|V|PPro|IPro|DPro|RelPro|RefPro|RecPro)-'

nfd = lambda s: unicodedata.normalize('NFD', s)
nfc = lambda s: unicodedata.normalize('NFC', s)
strip_acc = lambda s: nfc(''.join(c for c in nfd(s) if c not in (GRAVE, ACUTE, CIRC)))
problems = []


def bad(where, msg):
    problems.append(f'{where}: {msg}')


# ── syllables and accents ────────────────────────────────────────────────────
def letters(word):
    """[(base letter, marks)] for a word."""
    out = []
    for c in nfd(word):
        if unicodedata.combining(c): out[-1][1].append(c)
        else: out.append((c, []))
    return out


def nuclei(word):
    """Indexes (into letters) of each vowel sound: a list of 1- or 2-letter groups."""
    ls, out, i = letters(word), [], 0
    while i < len(ls):
        b = ls[i][0].lower()
        if b in VOWELS:
            if i + 1 < len(ls) and b + ls[i + 1][0].lower() in DIPH and DIAER not in ls[i + 1][1] and \
                    not any(m in ls[i][1] for m in (ACUTE, GRAVE, CIRC, SMOOTH, ROUGH)):
                out.append((i, i + 1)); i += 2; continue
            out.append((i,))
        i += 1
    return out


def accents(word):
    """[(syllable from the end, mark)]: 0 is the last syllable."""
    ls, ns = letters(word), nuclei(word)
    return [(len(ns) - 1 - k, m) for k, g in enumerate(ns) for i in g for m in ls[i][1] if m in (ACUTE, GRAVE, CIRC)]


def put_accent(word, from_end, mark):
    ls, ns = letters(word), nuclei(word)
    g = ns[len(ns) - 1 - from_end]
    marks = ls[g[-1]][1]
    k = len(marks) - 1 if marks and marks[-1] == SUB else len(marks)
    marks.insert(k, mark)
    return nfc(''.join(b + ''.join(m) for b, m in ls))


def base_form(w):
    """A word as it stands in a dictionary table: grave back to acute, a borrowed second accent dropped."""
    w = nfc(nfd(w).replace(GRAVE, ACUTE))
    a = accents(w)
    if len(a) == 2:                                     # ἄνθρωπός, οἶκός: the last one belongs to the next word
        n = strip_acc(w)
        return put_accent(n, a[0][0], a[0][1])
    return w


def join_accents(words, breaks):
    """words: dictionary forms. breaks[i]: a stop stands after word i. Returns them as written in a sentence."""
    out, n = [], len(words)
    plain = [strip_acc(w) for w in words]
    low = [p.lower() for p in plain]
    encl = [p in ENCLITIC or (not accents(w) and p not in PROCLITIC and '’' not in p) for p, w in zip(low, words)]
    for i, w in enumerate(words):
        before = None if i == 0 or breaks[i - 1] else i - 1
        after = None if i == n - 1 or breaks[i] else i + 1
        keeps = True
        if encl[i]:
            two = len(nuclei(w)) == 2
            if low[i] in ('ἐστιν', 'ἐστι') and (before is not None and low[before] in ('οὐκ', 'καὶ', 'και', 'εἰ', 'ἀλλ’')):
                out.append(put_accent(plain[i], 1, ACUTE)); continue          # οὐκ ἔστιν
            if before is None: keeps = True
            else:
                a = accents(base_form(words[before]))
                keeps = two and (low[before] in ('οὐκ', 'οὐχ') or bool(a) and a[0] == (1, ACUTE))   # οὐκ εἰμί, λόγος ἐστίν
            if not keeps:                                   # μαθηταί μού ἐστε: the first of two leaning words takes an accent from the second
                out.append(put_accent(plain[i], 0, ACUTE) if after is not None and encl[after] else plain[i]); continue
            w = put_accent(plain[i], 0, ACUTE) if two or not accents(w) else w
        w = base_form(w)
        a = accents(w)
        nxt_encl = after is not None and encl[after]
        if nxt_encl and low[after] in ('ἐστιν', 'ἐστι') and low[i] in ('οὐκ', 'και', 'εἰ'): nxt_encl = False
        if nxt_encl and low[i] in PROCLITIC and not a and low[i] not in ('οὐ', 'οὐκ', 'οὐχ'): w = put_accent(w, 0, ACUTE)
        elif nxt_encl and a and a[0] in ((2, ACUTE), (1, CIRC)): w = put_accent(w, 0, ACUTE)
        elif after is not None and not nxt_encl and a == [(0, ACUTE)] and low[i] not in ('τις', 'τι'):
            w = nfc(nfd(w).replace(ACUTE, GRAVE))
        out.append(w)
    return out


# ── the New Testament's own forms ────────────────────────────────────────────
def load_nt():
    forms = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    verses = {}
    for b in NT:
        with open(os.path.join(ROOT, 'data', 'interlinear', b + '.json'), encoding='utf-8') as f: d = json.load(f)
        for c, vs in d.items():
            if not c.isdigit(): continue
            for v, ws in vs.items():
                ws = [w for w in ws if w.get('w') and w.get('p')]
                verses[(b, c, v)] = ws
                for w in ws:
                    if len(w['w'].split()) > 1: continue
                    bf = base_form(w['w'])
                    forms[strip_acc(bf).lower()][(w['s'], w['p'])][bf] += 1
    return forms, verses


FORMS, VERSES = load_nt()
for _f, _g, _c, _why in L.BY_RULE:                      # forms the New Testament happens not to use
    if _c in {c for (s, c) in FORMS[strip_acc(_f).lower()] if s == _g}: bad('BY_RULE', f'{_f} does occur; remove it')
    FORMS[strip_acc(_f).lower()][(_g, _c)][_f] += 1
KEY2WORD = {'G4225': ['ποῦ']}
for k, w in L.WORDS.items(): KEY2WORD.setdefault(w['g'], []).append(k)


def regular():
    """Adds the regular forms the New Testament does not happen to use. Returns how the rule-made ones compare with it."""
    import regular as R
    noun, adjective, verb = R.build({'nuclei': nuclei, 'letters': letters, 'accents': accents, 'put_accent': put_accent})
    have = collections.defaultdict(dict)                # (number, code) → the New Testament's form
    for key, d in list(FORMS.items()):
        for (g, code), c in d.items():
            if g in KEY2WORD:
                f = c.most_common(1)[0]
                if f[1] > have[g].get(code, ('', 0))[1]: have[g][code] = f
    same, differ, made = 0, [], {}
    for k, w in L.WORDS.items():
        known = {c: f[0][0].lower() + f[0][1:] for c, f in have[w['g']].items()}
        if 'art' in w: got = [('N-' + c, f) for c, f in noun(k[0].lower() + k[1:], {'ὁ': 'm', 'ἡ': 'f', 'τό': 'n'}[w['art']])]
        elif any(c.startswith('Adj-') for c in known) and not w.get('irregular'): got = [('Adj-' + c, f) for c, f in adjective(k)] if k.endswith(('ος', 'ός')) else []
        elif 'v' in w: got = verb(k, known)
        else: got = []
        if w.get('irregular'): got = []
        for code, f in got:
            if code in known:
                if known[code] == f: same += 1
                elif known[code] + 'ν' == f:             # the New Testament has it without the loose ν
                    same += 1; FORMS[strip_acc(f).lower()][(w['g'], code)][f] += 1
                else: differ.append((k, code, known[code], f))
            elif f not in [x for (g, c), fs in FORMS.get(strip_acc(f).lower(), {}).items() if g == w['g'] and c == code for x in fs]:
                FORMS[strip_acc(f).lower()][(w['g'], code)][f] += 1; made[(w['g'], code)] = f
    return same, differ, made


SAME, DIFFER, MADE = regular()
USED = {}


def dict_form(key, g, code):
    """The commonest accented spelling of a form, small letters unless a name."""
    c = FORMS[key][(g, code)]
    tally = collections.Counter()
    for f, n in c.items(): tally[f[0].lower() + f[1:]] += n
    best = tally.most_common(1)[0][0]
    if not accents(best) and best not in PROCLITIC and g not in LEANS and '’' not in best:
        best = next((f for f, _ in tally.most_common() if accents(f)), best)
    return best


# ── how it sounds (Erasmian) ────────────────────────────────────────────────
ONE = dict(zip('βγδζθκλμνξπρστφχψ', 'b g d dz th k l m n ks p r s t f kh ps'.split())); ONE['ς'] = 's'
VOW = {'α': 'ah', 'ε': 'e', 'η': 'ay', 'ι': 'ee', 'ο': 'o', 'υ': 'ü', 'ω': 'oh',
       'αι': 'eye', 'ει': 'ay', 'οι': 'oy', 'υι': 'wee', 'αυ': 'ow', 'ευ': 'eu', 'ηυ': 'ayoo', 'ου': 'oo'}
ONSETS = set('βλ βρ γλ γν γρ δρ θλ θν θρ κλ κν κρ κτ μν πλ πν πρ πτ σβ σθ σκ σμ σπ στ σφ σχ τρ τλ φθ φλ φρ χθ χλ χρ στρ'.split())


def say(word):
    """λόγος → LO-gos. The stressed part is in capitals."""
    ls, ns = letters(word), nuclei(word)
    low = [b.lower() for b, _ in ls]
    starts = []
    for k, g in enumerate(ns):                          # where each syllable begins
        if k == 0: starts.append(0); continue
        prev = ns[k - 1][-1] + 1
        cons = low[prev:g[0]]
        take = 0
        if cons:
            take = 1
            while take < len(cons) and ''.join(cons[-take - 1:]) in ONSETS: take += 1
        starts.append(g[0] - take)
    ends = starts[1:] + [len(low)]
    stress = {len(ns) - 1 - a for a, _ in accents(word)[:1]}
    rough = any(ROUGH in m for i, (_, m) in enumerate(ls) if low[i] != 'ρ')
    out = []
    for k, g in enumerate(ns):
        s = ''
        i = starts[k]
        while i < ends[k]:
            if i == g[0]: s += VOW[''.join(low[j] for j in g)]; i += len(g); continue
            if low[i] == 'γ' and i + 1 < len(low) and low[i + 1] in 'γκξχ': s += 'ng'
            else: s += ONE.get(low[i], '')
            i += 1
        if k == 0 and rough: s = 'h' + s
        out.append(s.upper() if k in stress and len(ns) > 1 else s)
    return '-'.join(out)


def cgn(code):
    """Case, gender, number of a form ("NMS"), or '' when it has none."""
    m = re.match(r'(?:N|Art|Adj|DPro|IPro|RelPro|RefPro)-([NGDAV][MFN][SP])', code) or re.match(r'V-\w+(?:/P)?-([NGDAV][MFN][SP])', code)
    return m.group(1) if m else ''


def case_of(code):
    m = re.match(r'PPro-([NGDA])', code) or re.match(r'RefPro-([GDA])', code) or re.match(r'RecPro-([GDA])', code)
    return m.group(1) if m else cgn(code)[:1]


# ── checking a line ─────────────────────────────────────────────────────────
TOKEN = re.compile(r"([\u0370-\u03ff\u1f00-\u1fff\u0300-\u036f]+’?)(\{[^}]*\})?")


WHO = {'1S': 'I', '2S': 'you', '3S': '', '1P': 'we', '2P': 'you (all)', '3P': 'they'}


def verb_english(w, code):
    """The meaning of a verb form in English, from [see, sees, saw, seen, seeing]. dep: passive-looking but active in sense."""
    one, he, past, done, ing = w['v']
    m = re.match(r'V-([PIFARL])([ISMNPO])([AMPOND/]+)(?:-(.+))?$', code)
    if not m: return w['en']
    t, mood, voice, rest = m.groups()
    rest = rest or ''
    passive = 'P' in voice and not w.get('dep') and not (voice == 'M/P' and w.get('mid'))
    who = WHO.get(rest, '')
    is_ = {'1S': 'am', '3S': 'is'}.get(rest, 'are'); was = 'was' if rest in ('1S', '3S', '') else 'were'; has = 'has' if rest == '3S' else 'have'
    sp = lambda x: (who + ' ' + x).strip()
    if one.startswith('be ') and not passive:           # "be glad": am glad, was glad, being glad
        r = one[3:]
        if mood == 'I': return sp({'P': f'{is_} {r}', 'I': f'{was} {r}', 'A': f'{was} {r}', 'F': f'will be {r}', 'R': f'{has} been {r}', 'L': f'had been {r}'}[t])
    if mood == 'I':
        if passive: return sp({'P': f'{is_} {done}', 'I': f'{was} being {done}', 'A': f'{was} {done}', 'F': f'will be {done}', 'R': f'{has} been {done}', 'L': f'had been {done}'}[t])
        return sp({'P': he if rest == '3S' else one, 'I': f'{was} {ing}', 'A': past, 'F': f'will {one}', 'R': f'{has} {done}', 'L': f'had {done}'}[t])
    be = f'be {done}' if passive else one
    if mood == 'S': return sp('may ' + be)
    if mood == 'O': return sp('might ' + be)
    if mood == 'M': return {'2S': be + '!', '2P': be + '! (all of you)', '3S': f'let him {be}!', '3P': f'let them {be}!'}.get(rest, be + '!')
    if mood == 'N': return 'to ' + be
    if t == 'P': return f'being {done}' if passive else ing
    return (f'having been {done}') if passive else f'having {done}'


def gloss(key, code):
    w = L.WORDS[key]
    tr = w.get('tr', {})
    if code in tr: return tr[code]
    for p in tr:
        if '?' in p and fnmatch.fnmatchcase(code, p): return tr[p]
    if re.match(r'(N|Adj)-..P', code) and 'P' in tr: return tr['P']
    if 'v' in w and len(w['v']) == 5 and code.startswith('V-'): return verb_english(w, code)
    if 'art' in w and re.match(r'N-..P', code) and not tr and ',' not in w['en']: return w['en'] if w['en'].endswith('s') else w['en'] + 's'
    if 'v' in w and code.startswith('V-PI'):
        one, he = w['v']
        p = code.split('-')[2]
        return {'1S': 'I ' + one, '2S': 'you ' + one.replace('am ', 'are '), '3S': he, '1P': 'we ' + one, '2P': 'you (all) ' + one,
                '3P': 'they ' + one.replace('am ', 'are ')}[p]
    if '*' in tr: return tr['*']
    return w['en']


def sense(got, joined):
    _sense(got, joined)
    for i, a in enumerate(got):                             # "let us love": a "may" form with nothing before it that asks for one
        if not re.match(r'V-.S.(/P)?-1P', a[2]): continue
        j = i - 1
        while j >= 0 and joined[j] and got[j][1] not in ('ἵνα', 'ἐάν', 'ὅταν', 'ἄν'): j -= 1
        if j < 0 or not joined[j]: a[3] = a[3].replace('we may', 'let us')


def _sense(got, joined):
    """Fits the meaning of small words, and of pronouns after them, to each other. got: [.., word, code, meaning ..] in places 1–3."""
    for i in range(len(got) - 1):
        if not joined[i]: continue
        a, b = got[i], got[i + 1]
        if a[1] in PREP_CASE:
            c = case_of(b[2]) or (case_of(got[i + 2][2]) if i + 2 < len(got) else '')
            a[3] = PREP_EN.get((a[1], c), a[3])
            if b[2].startswith('PPro-'): b[3] = BARE.get(b[3], b[3])


bare_ = lambda w: nfc(''.join(c for c in nfd(strip_acc(w)).lower()))


def resolve(text, taught, allow, where, extra=None, quiet=False):
    """Greek text → [[written, dictionary word or Strong's number, code, meaning, stop after], …] with accents set."""
    extra = {base_form(k).lower(): v for k, v in (extra or {}).items()}
    toks = [(m.group(1), (m.group(2) or '')[1:-1], text[m.end():(TOKEN.search(text, m.end()) or re.search(r'$', text)).start()]) for m in TOKEN.finditer(text)]
    err = (lambda m: None) if quiet else (lambda m: bad(where, f'{m}   in “{text}”'))
    got, carry, ok = [], '', True

    LATE = ('δε', 'γαρ', 'οὐν')
    late = lambda j: j < len(toks) and bare_(toks[j][0]) in LATE

    def nouns(j):
        """Case, gender and number the next word could have, when it is a noun or a describing word."""
        if late(j) and not toks[j - 1][2].strip(): j += 1
        if j >= len(toks) or toks[j - 1][2].strip(): return set()
        k = strip_acc(base_form(toks[j][0])).lower(); want = toks[j][1] or toks[j - 1][1] or (toks[j - 2][1] if late(j - 1) else '')
        r = {cgn(c) for (s, c) in FORMS.get(k, {}) if re.match(r'(N|Adj|V)-', c) and cgn(c) and any(w in taught for w in KEY2WORD.get(s, []))}
        if len(want) > 1: r = {cgn(c) for (s, c) in FORMS.get(k, {}) if fnmatch.fnmatchcase(c, '*' + want)}
        return {x for x in r if len(want) != 1 or x[0] == want}
    for i, (w, case, gap) in enumerate(toks):
        bf = base_form(w)
        if bf.lower() in extra:
            g, en = extra[bf.lower()]
            codes = [c for (s, c) in FORMS[strip_acc(bf).lower()] if s == g]
            if not codes: err(f'{w} is not a New Testament form of {g}'); ok = False; codes = ['']
            got.append([bf, g, codes[0], en]); carry = ''; continue
        key = strip_acc(bf).lower()
        if key == 'ου' : key = 'οὐ'
        cands = []
        for (s, code), c in FORMS.get(key, {}).items():
            for k in KEY2WORD.get(s, []):
                if s == 'G3004' and (k == 'λέγω') != code.startswith('V-P'): continue
                if k not in taught: continue
                if re.match(FLEX, code) and not any(fnmatch.fnmatchcase(code, p) for p in allow): continue
                if accents(bf) and accents(dict_form(key, s, code)) and accents(bf)[0] != accents(dict_form(key, s, code))[0] and strip_acc(bf) not in ENCLITIC: continue
                cands.append((k, s, code))
        want = case or carry
        if key in ('ὁ', 'ἡ', 'οἱ', 'αἱ'):                  # the accent tells ὅ, ἥ, οἵ, αἵ (which) from ὁ, ἡ, οἱ, αἱ (the)
            cands = [c for c in cands if c[2].startswith('RelPro') == bool(accents(nfc(w)))] or cands
        if key in ('τις', 'τι', 'τινα', 'τινος', 'τινες', 'τινας', 'τινων', 'τινι'):      # τίς, who?; τις, anyone
            cands = [c for c in cands if (c[0] == 'τὶς') != bool(accents(nfc(w)))] or cands
        if key == 'εἰ': cands = [c for c in cands if c[2].startswith('V') == (accents(nfc(w)) == [(0, CIRC)])] or cands
        if not want.startswith('V') and not (len(case) > 1 and 'V' in case):      # "Peter", not "Peter!", unless marked
            cands = [c for c in cands if cgn(c[2])[:1] != 'V'] or cands
        fold = {}                                           # one form, parsed as M, P or M/P: the same thing
        for c in cands:
            same_ = (c[0], re.sub(r'^(V-[PIRL].)(M/P|M|P)', r'\1~', c[2])); old = fold.get(same_)
            rank = lambda x: ('P' in (x[2].split('-') + [''])[1][2:], sum(FORMS[key][(x[1], x[2])].values()))
            if old is None or rank(c) > rank(old): fold[same_] = c
        cands = list(fold.values())
        if not case and {c[2][3] for c in cands if c[2][:2] == 'V-'} == {'I', 'S'}:      # γράφω, ἀγαπῶμεν: "may" only after a word that asks for it
            asks = False
            for j in range(i - 1, -1, -1):
                if got[j][1] in ('ἵνα', 'ἐάν', 'ὅταν', 'ἄν'): asks = True; break
                if re.search(r'[.,;·!—]', toks[j][2]): break
            cands = [c for c in cands if c[2][3] == ('S' if asks else 'I')]
        if len(case) > 1:
            cands = [c for c in cands if fnmatch.fnmatchcase(c[2], '*' + case)]
            if not cands: err(f'{w} has no form {case} taught by now')
        elif want: cands = [c for c in cands if case_of(c[2]) == want] or cands
        if len({c[2] for c in cands}) > 1 and got and not toks[i - 1][2].strip():      # what the word before asks for
            need = PREP_CASE.get(got[-1][1])
            if need: cands = [c for c in cands if not case_of(c[2]) or case_of(c[2]) in need] or cands
            lead = got[-2] if late(i - 1) and len(got) > 1 else got[-1]
            if lead[2].startswith(('Art-', 'Adj-', 'DPro-')):
                same = [c for c in cands if cgn(c[2]) and cgn(c[2]) == cgn(lead[2])]
                cands = same or cands
        cands = [c for c in cands if not c[2].startswith('Art-V')]
        if len({c[2] for c in cands}) > 1 and cands[0][2].startswith(('Art-', 'Adj-', 'DPro-')):
            for j in (i + 1, i + 2):
                near = nouns(j) if j == i + 1 or nouns(i + 1) or (len(toks) > i + 1 and strip_acc(base_form(toks[i + 1][0])).lower() in ('ὁ', 'ἡ', 'το', 'τὸ', 'τῆς', 'του', 'τοῦ', 'των', 'τῶν', 'τον', 'την', 'τους', 'τας', 'τα', 'οἱ', 'αἱ', 'τῳ', 'τοις')) else set()
                cands = [c for c in cands if cgn(c[2]) in near] or cands
        if len({c[2] for c in cands}) > 1 and got and got[-1][2].startswith('Art-') and toks[i - 1][2].strip() == '':
            same = [c for c in cands if c[2][2:5] == got[-1][2][4:7] and c[2].startswith('N-')]
            cands = same or cands
        if len(cands) > 1 and cands[0][0] == 'αὐτός' and not (got and got[-1][2].startswith('Art-')): cands = [c for c in cands if c[2].startswith('PPro-')] or cands
        if len({c[2] for c in cands}) > 1 and cands[0][0] in ('αὐτός', 'οὗτος', 'ἐκεῖνος'):      # αὐτοῦ: "his" unless marked "its"
            cands = [c for c in cands if 'M' in c[2].split('-')[1]] or cands
        if len({c[2] for c in cands}) > 1 and cands[0][2].startswith('Adj-'):      # "the cloak … is big": as its noun in the same clause
            for j in range(i - 1, -1, -1):
                if re.search(r'[.,;·!—]', toks[j][2]): break
                if got[j][2].startswith('N-') and any(cgn(c[2]) == cgn(got[j][2]) for c in cands): cands = [c for c in cands if cgn(c[2]) == cgn(got[j][2])]; break
        if len(cands) > 1 and all(re.match(r'V-.P', c[2]) for c in cands):      # "a lion … coming": as the nearest word before it that fits
            for j in range(i - 1, -1, -1):
                if re.search(r'[.;·!—]', toks[j][2]): break
                g3 = {c[2] for c in cands if cgn(c[2]) == cgn(got[j][2])}
                if g3 and re.match(r'(N|PPro|DPro|Adj)-', got[j][2]): cands = [c for c in cands if c[2] in g3]; break
        if len(cands) == 2 and {re.sub(r'-(.)[MF](.)', r'-\1~\2', c[2]) for c in cands} == {re.sub(r'-(.)[MF](.)', r'-\1~\2', cands[0][2])} and cands[0][2][:4] == 'Adj-': cands = [c for c in cands if cgn(c[2])[1] == 'M']
        indecl = [c for c in cands if not re.match(FLEX, c[2])]
        if indecl and len(indecl) == len(cands): cands = cands[:1]
        if not cands:
            err(f'{w} is not a form taught by now' if key in FORMS else f'{w} does not occur in the New Testament'); ok = False
            got.append([bf, '', '', '']); continue
        if len({(c[0], c[2]) for c in cands}) > 1:
            err(f'{w} could be ' + ' or '.join(sorted({c[2] for c in cands}))); ok = False
        k, s, code = cands[0]
        if (s, code) in MADE and not quiet: USED[MADE[(s, code)]] = where
        got.append([dict_form(key, s, code), k, code, gloss(k, code)])
        carry = carry if late(i) else case if len(case) == 1 and code.startswith(('Art', 'Adj', 'DPro')) else ''
    # neighbours
    for i in range(len(got) - 1):
        a, b, gap = got[i], got[i + 1], toks[i][2].strip()
        if gap: continue
        if a[2].startswith('Art-') and (b[2][:2] == 'N-' or b[2][:4] == 'Adj-' and cgn(b[2])) and cgn(a[2]) != cgn(b[2]) and not (b[2][:4] == 'Adj-' and b[1] == 'πᾶς'): err(f'{a[0]} {b[0]}: “the” and the noun disagree ({a[2]}, {b[2]})'); ok = False
        need = PREP_CASE.get(a[1])
        if need and (not case_of(b[2]) or case_of(b[2]) not in need) and b[2] not in ('Adv', 'Conj', 'N', 'Prtcl', 'N-'): err(f'{a[0]} must be followed by {need}, not {b[0]} {b[2]}'); ok = False
        hard = nfd(b[0].lower()); vowel = hard[0] in VOWELS
        if a[1] == 'ἐκ' and strip_acc(a[0]) != ('ἐξ' if vowel else 'ἐκ'): err(f'{a[0]} {b[0]}: ἐκ before a consonant, ἐξ before a vowel'); ok = False
        if a[0].endswith('’') and not vowel: err(f'{a[0]} {b[0]}: shortened only before a vowel'); ok = False
        if a[0].endswith(('θ’', 'φ’')) != (a[0].endswith('’') and a[1] in ('μετά', 'ἐπί', 'ὑπό', 'ἀπό', 'κατά') and ROUGH in hard[:3]): err(f'{a[0]} {b[0]}: θ’ and φ’ only before an h sound'); ok = False
        if a[1] == 'οὐ':
            first = nfd(b[0].lower()); right = 'οὐ' if first[0] not in VOWELS else ('οὐχ' if ROUGH in first[:3] else 'οὐκ')
            if strip_acc(a[0]) != right: err(f'{a[0]} {b[0]} should be {right}'); ok = False
    sense(got, [not t[2].strip() for t in toks])
    words = join_accents([g[0] for g in got], [bool(re.search(r'[.,;·!—]', t[2])) for t in toks])
    out = []
    for i, (g, w) in enumerate(zip(got, words)):
        if strip_acc(g[0]) == 'οὐ' and (i == len(got) - 1 or re.search(r'[.,;·!—]', toks[i][2])): w = 'οὔ'
        if toks[i][0][0].isupper() or g[0][0].isupper():
            w = nfc(letters(w)[0][0].upper() + ''.join(letters(w)[0][1]) + ''.join(b + ''.join(m) for b, m in letters(w)[1:]))
        out.append([w, g[1], g[2], g[3], say(g[0]), re.sub(r'\s+', ' ', toks[i][2])])
        typed = nfc(toks[i][0])
        if typed != w and not quiet: notes.append(f'{where}: {typed} → {w}')
    return out, ok


notes = []


def check_bible(line, where, taught, allow, extra):
    book, ch, v, text, en = line
    ws = VERSES[(book, str(ch), str(v))]
    plain = [nfc(w['w']) for w in ws]
    with open(os.path.join(ROOT, 'data', 'bible', 'HEB-GRK', book + '.json'), encoding='utf-8') as f: verse = json.load(f)['chapters'][str(ch)][str(v)]
    if text == '*': want, shown = plain, verse
    else:
        want = [nfc(m.group(1)) for m in TOKEN.finditer(text)]
        shown = None
    for i in range(len(plain) - len(want) + 1):
        if [p.lower() for p in plain[i:i + len(want)]] == [w.lower() for w in want]: break
    else: bad(where, f'“{text}” is not in {book} {ch}:{v}'); return None
    part = ws[i:i + len(want)]
    if not shown:
        shown = text
    stops = [t.group(2) for t in re.finditer(r"([Ͱ-Ͽἀ-῿]+)([^Ͱ-Ͽἀ-῿]*)", shown)]
    out = []
    for w, stop in zip(part, stops):
        stop = stop.lstrip('’᾽')
        ks = [k for k in KEY2WORD.get(w['s'], []) if k in taught]
        ex = {base_form(k).lower(): x for k, x in (extra or {}).items()}.get(base_form(w['w']).lower())
        if ex: k, g = w['s'], ex[1]
        elif ks:
            k = ks[0]; g = gloss(k, w['p'])
            if re.match(FLEX, w['p']) and not any(fnmatch.fnmatchcase(w['p'], p) for p in allow): bad(where, f"{w['w']} ({w['p']}) has not been taught")
        else: bad(where, f"{w['w']} has not been taught"); continue
        out.append([nfc(w['w']), k, w['p'], g, say(base_form(w['w'])), stop])
    sense(out, [not x[5].strip() for x in out])
    return {'ref': [book, ch, v], 'whole': text == '*', 'w': out, 'en': en}


with open(os.path.join(ROOT, 'data', 'strongs', 'greek.json'), encoding='utf-8') as _f: STRONGS = json.load(_f)


def reading(l, n, taught):
    """A chapter of the New Testament to read: the text, with the words not taught in the course listed first."""
    book, ch = l['read1']
    with open(os.path.join(ROOT, 'data', 'bible', 'HEB-GRK', book + '.json'), encoding='utf-8') as f: text = json.load(f)['chapters'][str(ch)]
    with open(os.path.join(ROOT, 'data', 'bible', 'BSB', book + '.json'), encoding='utf-8') as f: english = json.load(f)['chapters'][str(ch)]
    count = collections.Counter(w['s'] for (b, c, v), ws in VERSES.items() if b == book for w in ws)
    verses, new = [], {}
    for v in sorted(text, key=int):
        ws = VERSES[(book, str(ch), v)]
        shown = re.findall(r"([^\s]*?[\u0370-\u03ff\u1f00-\u1fff’]+)([^\u0370-\u03ff\u1f00-\u1fff]*)", text[v])
        flat = [x for w in ws for x in w['w'].split()]
        if len(shown) != len(flat): bad(l['id'], f'verse {v}: {len(shown)} words printed, {len(flat)} in the word data'); continue
        out, i = [], 0
        for w in ws:
            for part in w['w'].split():
                ks = [k for k in KEY2WORD.get(w['s'], []) if k in taught]
                known = bool(ks)
                lemma = nfc(STRONGS.get(w['s'], {}).get('lemma', w['w'])).replace('ῤῥ', 'ρρ')
                if not known and lemma not in L.NEW: bad(l['id'], f'{lemma} ({w["s"]}) has no meaning in NEW')
                g = gloss(ks[0], w['p']) if known else (re.sub(r'[\[{].*?[\]}]', '', w.get('text') or '').strip(' –-.,;:“”‘’?!') or L.NEW.get(lemma, ''))
                if not known and w['s'] not in new and w['s'] not in MET: new[w['s']] = {'k': lemma, 'show': lemma, 'en': L.NEW.get(lemma, ''), 'g': w['s'], 'say': say(lemma)}
                if w['s'] in MET: known = True; ks = [w['s']]
                out.append([shown[i][0], ks[0] if known else w['s'], w['p'], g, say(base_form(part)), re.sub(r'\s+', ' ', shown[i][1])] + ([] if known else [1])); i += 1
        sense(out, [not x[5].strip() for x in out])
        verses.append({'v': int(v), 'w': out, 'en': re.sub(r'\s+', ' ', english[v])})
    total = sum(len(v['w']) for v in verses); un = sum(len(x) > 6 for v in verses for x in v['w'])
    print(f"  {book} {ch}: {total} words, {total - un} known ({(total - un) / total:.1%}), {len(new)} new words listed")
    keep = [x for x in new.values() if count[x['g']] > 1]; MET.update(x['g'] for x in keep)
    READINGS[l['id']] = {'verses': verses}
    return {'id': l['id'], 'n': n, 'title': l['title'], 'sub': l['sub'], 'idea': l['idea'], 'ref': [book, ch], 'words': keep, 'also': [], 'once': [x for x in new.values() if count[x['g']] == 1]}


READINGS, MET = {}, set()                                   # the chapters, each in its own file; words listed before an earlier chapter


def build():
    taught, allow, lessons, ids = [], [], [], []
    for n, l in enumerate(L.LESSONS, 1):
        where = f"lesson {n} {l['id']}"
        if l['id'] in ids: bad(where, 'id used twice')
        ids.append(l['id'])
        if l.get('read1'): lessons.append(reading(l, n, taught)); continue
        o = {'id': l['id'], 'n': n, 'title': l['title'], 'sub': l['sub'], 'idea': l['idea']}
        if 'letters' in l:
            o['letters'] = [x for x in L.LETTERS if x[0] in l['letters'].split()]
            if l.get('pairs'): o['pairs'] = L.PAIRS
            known = {c for m in L.LESSONS[:n] for a in L.LETTERS if a[0] in m.get('letters', '').split() for c in a[1].replace(' ', '')}
            o['read'] = []
            for w, en, eng in l['read']:
                hit = [1 for c in FORMS.get(strip_acc(w).lower(), {}).values() for f in c if f.lower() == nfc(w).lower()]
                if not hit: bad(where, f'{w} does not occur in the New Testament')
                new = {b.lower() for b, _ in letters(w)} - known
                if new: bad(where, f'{w} uses letters not yet taught: {new}')
                o['read'].append([nfc(w), en, eng, say(w)])
            o['readIntro'] = l['readIntro']
            lessons.append(o); continue
        for w in l['words']:
            if w in taught: bad(where, f'{w} is taught twice')
            if w not in L.WORDS: bad(where, f'{w} is not in WORDS')
        taught += l['words']; allow += l['allow'] + l.get('allow2', [])
        card = lambda k: {'k': k, 'show': ((L.WORDS[k]['art'].replace('ό', 'ὸ') + ' ') if 'art' in L.WORDS[k] else '') + L.WORDS[k].get('show', k), 'en': L.WORDS[k]['en'], 'g': L.WORDS[k]['g'],
                          'say': ', '.join(say(x) for x in re.findall(r'[^\s,]+', L.WORDS[k].get('show', k)))}
        o['words'] = [card(k) for k in l['words']]
        o['also'] = [{'k': k + '|' + f.strip(';'), 'show': f, 'en': en, 'g': L.WORDS[k]['g'], 'say': say(f.strip(';'))} for k, en, f in l.get('also', [])]
        for k, en, f in l.get('also', []):
            if strip_acc(f.strip(';')).lower() not in FORMS: bad(where, f'{f} does not occur in the New Testament')
        o['machen'] = l['machen']
        # table
        t = l.get('table') or {'title': '', 'cols': [], 'rows': []}
        for ri, r in enumerate([] if t.get('english') else t['rows']):
            for ci, cell in enumerate(r[1:]):
                pat = '*' if 'pat' not in t else t['pat'][ci] if t.get('bycol') else t['pat'][ri]
                if isinstance(pat, list): pat = pat[ci]
                for x in re.findall(r'[^\s,]+', cell):
                    hits = [(g, c) for (g, c), fs in FORMS.get(strip_acc(base_form(x)).lower(), {}).items() if any(k in taught for k in KEY2WORD.get(g, []))
                            and any(f.lower() == base_form(x).lower() or g in LEANS or not accents(f) for f in fs)]
                    if not hits: bad(where + ' table', f'{x} is not a known form of a word taught by now'); continue
                    ok = [c for g, c in hits if fnmatch.fnmatchcase(c, '*' + pat) or fnmatch.fnmatchcase(c, '*' + pat + '-*')]
                    if not ok: bad(where + ' table', f'{x} is {sorted({c for _, c in hits})}, not {pat}')
        if 'table' in l: o['table'] = {k: v for k, v in t.items() if k not in ('pat', 'bycol')}
        # story
        s = l['story']; frames = []
        title, _ = resolve(s['title'], taught, allow, where + ' title', s.get('extra'))
        for pic, gr, en in s['frames']:
            res, _ = resolve(gr, taught, allow, where, s.get('extra'))
            frames.append({'pic': pic, 'w': res, 'en': en})
        o['story'] = {'title': title, 'en': s['en'], 'note': s['note'], 'frames': frames}
        # practice
        o['practice'] = []
        for kind, gr, opts, en, why in l['practice']:
            if kind == 'gap':
                tag = (gr.replace('___', opts[0]))
                res, _ = resolve(tag, taught, allow, where + ' practice')
                at = len(TOKEN.findall(gr.split('___')[0]))
                for x in opts[1:]:
                    if strip_acc(base_form(x)).lower() not in FORMS: bad(where, f'wrong answer {x} is not a Greek form')
                    r2, ok2 = resolve(gr.replace('___', x), taught, allow, where, quiet=True)
                o['practice'].append({'t': 'gap', 'w': res, 'at': at, 'opts': [res[at][0]] + opts[1:], 'en': en, 'why': why})
            else:
                res, _ = resolve(gr, taught, allow, where + ' practice')
                o['practice'].append({'t': 'mean', 'w': res, 'opts': opts, 'why': why})
        # Bible
        b = l['bible']; taught += b['words']
        ba = allow + b.get('allow', [])
        o['bible'] = {'words': [card(k) for k in b['words']], 'note': b['note'],
                      'lines': [x for x in (check_bible(ln, where + ' bible', taught, ba, b.get('extra')) for ln in b['lines']) if x]}
        used = {x[1] for f in frames for x in f['w']} | {x[1] for p in o['practice'] for x in p['w']} | {x[1] for ln in o['bible']['lines'] for x in ln['w']}
        for k in l['words']:
            if k not in used: bad(where, f'{k} is taught but never used')
        lessons.append(o)
    return {'lang': 'greek', 'parts': L.PARTS, 'dict': {k: L.WORDS[k]['g'] for k in L.WORDS}, 'lessons': lessons}


def prove():
    """Runs the accent rules over every New Testament verse and compares with the printed text."""
    n = same = 0; miss = collections.Counter()
    only = {x for k in L.WORDS.values() for x in [k['g']]}
    for (b, c, v), ws in VERSES.items():
        words = [nfc(w['w']) for w in ws]
        if any(len(w.split()) > 1 for w in words): continue
        with open(os.path.join(ROOT, 'data', 'bible', 'HEB-GRK', b + '.json'), encoding='utf-8') as f: pass
        verse = BOOK.setdefault(b, json.load(open(os.path.join(ROOT, 'data', 'bible', 'HEB-GRK', b + '.json'), encoding='utf-8')))['chapters'].get(c, {}).get(v, '')
        toks = re.findall(r"([Ͱ-Ͽἀ-῿’᾽]+)([^Ͱ-Ͽἀ-῿]*)", verse)
        if len(toks) != len(words): continue
        base = []
        for w in ws:
            k = strip_acc(base_form(w['w'])).lower(); base.append(dict_form(k, w['s'], w['p']))
        got = join_accents(base, [bool(re.search(r'[.,;·—\]\[()]', t[1])) for t in toks])
        for i, (g, w) in enumerate(zip(got, words)):
            if ws[i]['s'] not in only: continue
            n += 1
            if g.lower() == w.lower(): same += 1
            else: miss[(w, g, words[i + 1] if i + 1 < len(words) else '')] += 1
    print(f'accent rules: {same} of {n} course words in the New Testament come out as printed ({same / n:.2%})')
    for k, c in miss.most_common(40): print('  ', c, *k)


BOOK = {}
if '--prove' in sys.argv:
    prove()
    print(f'regular forms: {SAME} of {SAME + len(DIFFER)} made by rule are the New Testament\'s own ({SAME / (SAME + len(DIFFER)):.1%}); {len(MADE)} more made')
    for d in DIFFER: print('  ', *d)
    sys.exit()
data = build()
for x in notes: print('  accent set', x)
if problems:
    print(f'\nREFUSED: {len(problems)} problem(s)'); [print('  ', p) for p in problems]; sys.exit(1)
count = sum(len(f['w']) for l in data['lessons'] if 'story' in l for f in l['story']['frames'])
vocab = sum(len(l.get('words', [])) + len(l.get('bible', {}).get('words', [])) for l in data['lessons'])
if USED: print(f'\n{len(USED)} regular forms not found in the New Testament, made by rule: ' + ', '.join(sorted(USED)))
print(f"\nOK: {len(data['lessons'])} lessons, {vocab} words, {count} words of story, all checked")
if '--write' in sys.argv:
    os.makedirs(os.path.join(ROOT, 'data', 'lessons'), exist_ok=True)
    p = os.path.join(ROOT, 'data', 'lessons', 'greek.json')
    with open(p, 'w', encoding='utf-8', newline='\n') as f: json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    print('wrote', os.path.relpath(p, ROOT), os.path.getsize(p), 'bytes')
    for k, r in READINGS.items():                           # a chapter is fetched only when it is opened
        with open(p.replace('greek.json', 'greek-' + k + '.json'), 'w', encoding='utf-8', newline='\n') as f: json.dump(r, f, ensure_ascii=False, separators=(',', ':'))

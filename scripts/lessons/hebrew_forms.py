# -*- coding: utf-8 -*-
"""What the Hebrew lessons may say, and how it sounds: every pointed form in the Old Testament, with its parsing.

Used by scripts/build-hebrew-lessons.py. Nothing here is guessed from memory: forms, parsings and stress are read from
data/interlinear (the BSB tables, from the Leningrad text); the prefix rules are tried on every prefixed word of the
Old Testament by `python scripts/build-hebrew-lessons.py --prove`.

  table()            form → {(strong, code): count}. The form has no accents, and no dagesh in a first בגדכפת letter.
  PAUSE              forms found only at a major pause (הָאָרֶץ), which a story should not use in mid-sentence
  STRESS             form → which syllable, counted from the end, carries the accent
  prefixed(form)     the ways a form not in the table can be a prefix and a form that is
  say(form)          modern pronunciation, the stressed syllable in capitals
"""
import collections, glob, json, os, re, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DAG, SHEVA, SHIN, SIN = '\u05BC', '\u05B0', '\u05C1', '\u05C2'
HATAF = '\u05B1\u05B2\u05B3'
HIRIQ, TSERE, SEGOL, PATAH, QAMATS, HOLAM, QUBUTS = '\u05B4', '\u05B5', '\u05B6', '\u05B7', '\u05B8', '\u05B9', '\u05BB'
VOWELS = HATAF + HIRIQ + TSERE + SEGOL + PATAH + QAMATS + HOLAM + '\u05BA' + QUBUTS + '\u05C7'
BGD = 'בגדכפת'
GUTT = 'אהחער'
ORDER = {SHIN: 0, SIN: 0, DAG: 1}                             # marks on one letter: shin dot, dagesh, vowel
TEAMIM = re.compile('[\u0591-\u05AF]')
DROP = re.compile('[\u0591-\u05AF\u05BD\u05BF\u05C0\u05C3\u05C4\u05C5\u05C6͏\u200B-\u200F]')
MARKS = re.compile('(?: |([\u05C3\u05C6]) ?)[\u05E4\u05E1]$')          # the section marks pe and samekh, joined to a verse's last word
# accents that stand at the edge of a word whatever its stress
EDGE = set('\u0592\u0599\u05A9\u05A0\u059A\u05AD\u05AE\u0598')
MAJOR = set('\u0591\u05BD')                                   # atnah; and silluq, which looks like a meteg


def letters(s):
    """[(letter, marks)]: the marks in one fixed order, whatever order the source typed them in."""
    out = []
    for c in unicodedata.normalize('NFD', s):
        if 'א' <= c <= 'ת': out.append([c, ''])
        elif out and unicodedata.combining(c): out[-1][1] += c
    return [(c, ''.join(sorted(m, key=lambda x: ORDER.get(x, 2)))) for c, m in out]


def join(ls): return ''.join(c + m for c, m in ls)


def norm(s, soft=True):
    """A form to compare: no accents, marks in order; with soft, no dagesh in a first בגדכפת letter."""
    s = MARKS.sub(r'\1', s)
    s = DROP.sub('', unicodedata.normalize('NFD', s)).replace('\u05BA', HOLAM)
    ls = letters(s)
    if soft and len(ls) > 1 and ls[-1] == ('ת', DAG + SHEVA): ls[-1] = ('ת', DAG)                     # אַתְּ, typed either way
    if soft and len(ls) > 1 and ls[0][0] != 'ו': ls[0] = (ls[0][0], ls[0][1].replace(DAG, ''))
    return join(ls)


def syllables(ls):
    """[(first letter, last letter, vowel letter)] for a pointed word, counting a vowel letter (and וּ, וֹ) as one."""
    vow = []
    for i, (c, m) in enumerate(ls):
        if any(v in m for v in VOWELS): vow.append(i)
        elif c == 'ו' and m == DAG and i and not any(v in ls[i - 1][1] for v in VOWELS + SHEVA): vow.append(i)   # shureq
        elif c == 'ו' and m == DAG and i == 0: vow.append(i)
    return vow


def stress_of(raw):
    """Which vowel, from the end, has the accent; None when the accent does not say."""
    s = unicodedata.normalize('NFD', MARKS.sub(r'\1', raw))
    ls = []
    for c in s:
        if 'א' <= c <= 'ת': ls.append([c, ''])
        elif ls and (unicodedata.combining(c)): ls[-1][1] += c
        elif c == '\u05C3' and ls: pass
    marks = [(i, t) for i, (c, m) in enumerate(ls) for t in TEAMIM.findall(m)]
    marks = [(i, t) for i, t in marks if t not in EDGE]
    if not marks:
        if '\u05C3' not in raw: return None
        hits = [i for i, (c, m) in enumerate(ls) if '\u05BD' in m]      # silluq
        if not hits: return None
        at = hits[-1]
    else:
        at = marks[-1][0]
    clean = letters(DROP.sub('', s))
    vow = syllables(clean)
    if not vow: return None
    real = [v for v in vow if not any(h in clean[v][1] for h in HATAF)]
    near = [k for k, v in enumerate(real) if v >= at] or [len(real) - 1]
    k = near[0]
    return len(real) - k


_T = None
LAST = re.compile('\u05B8[\u05D0-\u05EA][\u05C1\u05C2\u05BC]*[\u05B7\u05B8][\u05BC]?[\u05D0-\u05EA]$')
METEG_A = re.compile('\u05B8[\u0591-\u05AF]*\u05BD[\u0591-\u05AF]*[\u05D0-\u05EA][^\u05D0-\u05EA]*\u05B0')
PAUSE, STRESS, LEMMA = set(), {}, {}
LONG = set()                                                  # forms whose \u05B8 before a sheva is a long "a": a past-tense verb, or the Bible marks it with a meteg


def books():
    for p in sorted(glob.glob(os.path.join(ROOT, 'data', 'interlinear', '*.json'))):
        d = json.load(open(p, encoding='utf-8'))
        first = next(w for ch in d.values() for v in ch.values() for w in v)
        if any('w' in w and str(w.get('s', '')).startswith('H') for v in next(iter(d.values())).values() for w in v): yield os.path.basename(p)[:-5], d


def aramaic(book, ch, v):
    ch, v = int(ch), int(v)
    return (book == 'daniel' and (2 <= ch <= 7) and not (ch == 2 and v < 5)) or (book == 'ezra' and ((ch == 4 and v >= 8) or ch == 5 or (ch == 6 and v <= 18) or (ch == 7 and 12 <= v <= 26))) or (book == 'jeremiah' and ch == 10 and v == 11)


def table():
    global _T
    if _T is not None: return _T
    _T = collections.defaultdict(collections.Counter)
    plain, votes = set(), collections.defaultdict(collections.Counter)
    for b, d in books():
        for ch in d:
            for v in d[ch]:
                if aramaic(b, ch, v): continue
                for w in d[ch][v]:
                    if 'w' not in w: continue
                    f = norm(w['w'])
                    if not f: continue
                    _T[f][(w.get('s') or '', w['p'])] += 1
                    if '-Perf-3fs' in w['p'] or '-Perf-3cp' in w['p'] or '-ConjPerf-3cp' in w['p'] or '-ConjPerf-3fs' in w['p'] or METEG_A.search(unicodedata.normalize('NFD', w['w'])): LONG.add(f)
                    st = stress_of(w['w'])
                    if st: votes[f][st] += 1
                    if not (set(w['w']) & {'\u0591', '\u05C3'}): plain.add(f)
    for f in _T:
        if f not in plain: PAUSE.add(f)
        if votes[f]: STRESS[f] = votes[f].most_common(1)[0][0]
        if LAST.search(f) and any('Perf-3ms' in c and 'V-Qal' in c for _, c in _T[f]): STRESS[f] = 1       # ילָד, שָׁתָה: the accent goes back only before a short word
    return _T


# ── prefixes ─────────────────────────────────────────────────────────────────
def has(m, x): return any(c in m for c in x)


def harden(ls):
    """The dagesh that a first בגדכפת letter has when nothing stands before it."""
    c, m = ls[0]
    return [(c, m if c not in BGD or DAG in m else (m[0] + DAG + m[1:] if m and m[0] in (SHIN, SIN) else DAG + m))] + ls[1:]


def soften(ls):
    c, m = ls[0]
    return [(c, m.replace(DAG, '') if c in BGD else m)] + ls[1:]


def double(ls):
    """A doubling dagesh in the first letter, where the letter can take one."""
    c, m = ls[0]
    if c in GUTT: return ls
    if DAG in m: return ls
    return [(c, (m[0] + DAG + m[1:]) if m and m[0] in (SHIN, SIN) else DAG + m)] + ls[1:]


def article(form):
    """ה + form, pointed by the rules of the article."""
    ls = letters(form); c, m = ls[0]
    if c in 'ער' or c == 'א': v = QAMATS
    elif c in 'הח': v = PATAH
    else: v = PATAH
    if c in 'עהח' and QAMATS in m:                             # before עָ הָ חָ: הֶ, unless the stress is there
        one = len([i for i in syllables(ls) if not has(ls[i][1], HATAF)]) == 1 or STRESS.get(norm(form)) == len([i for i in syllables(ls) if not has(ls[i][1], HATAF)])
        v = SEGOL if c == 'ח' or not one else QAMATS
    if c == 'ח' and '\u05B3' in m: v = SEGOL
    if c in 'ימ' and SHEVA in m and c == 'י': return join([('ה', PATAH)] + ls)      # הַיְלָדִים
    if c == 'מ' and SHEVA in m: return join([('ה', PATAH)] + ls)                    # הַמְדַבֵּר
    return join([('ה', v)] + double(ls))


def and_(form):
    """ו + form."""
    ls = letters(form); c, m = ls[0]
    if c == 'י' and SHEVA in m: return join([('ו', HIRIQ), ('י', m.replace(SHEVA, ''))] + ls[1:])
    if c in 'במפ': return join([('ו', DAG)] + soften(ls))
    if SHEVA in m: return join([('ו', DAG)] + soften(ls))
    for h, v in zip(HATAF, (SEGOL, PATAH, QAMATS)):
        if h in m: return join([('ו', v)] + ls)
    return join([('ו', SHEVA)] + soften(ls))


def prep(p, form, art=False):
    """ב כ ל + form; with art, the article's vowel under the preposition."""
    if art:
        a = letters(article(form)); return join([(p, a[0][1])] + a[1:])
    ls = letters(form); c, m = ls[0]
    if c == 'י' and SHEVA in m: return join([(p, HIRIQ), ('י', m.replace(SHEVA, ''))] + ls[1:])
    if SHEVA in m: return join([(p, HIRIQ)] + soften(ls))
    for h, v in zip(HATAF, (SEGOL, PATAH, QAMATS)):
        if h in m: return join([(p, v)] + ls)
    return join([(p, SHEVA)] + soften(ls))


def from_(form):
    """מִן joined to the word."""
    ls = letters(form); c, m = ls[0]
    if c in GUTT: return join([('מ', TSERE)] + ls)
    if c == 'י' and SHEVA in m: return join([('מ', HIRIQ), ('י', m.replace(SHEVA, ''))] + ls[1:])
    return join([('מ', HIRIQ)] + double(ls))


def ask_(form):
    """ה that asks a question."""
    ls = letters(form); c, m = ls[0]
    if SHEVA in m or has(m, HATAF): return join([('ה', PATAH)] + ls)
    if c in 'אהחע': return join([('ה', SEGOL if QAMATS in m else PATAH)] + ls)
    return join([('ה', '\u05B2')] + soften(ls))


RULES = {'Conj-w': and_, 'Art': article, 'Prep-b': lambda f: prep('ב', f), 'Prep-k': lambda f: prep('כ', f), 'Prep-l': lambda f: prep('ל', f), 'Prep-m': from_, 'Interrog': ask_,
         'Prep-b, Art': lambda f: prep('ב', f, 1), 'Prep-k, Art': lambda f: prep('כ', f, 1), 'Prep-l, Art': lambda f: prep('ל', f, 1)}


def split(code):
    """'Conj-w, Prep-b | N-msc | 3ms' → (['Conj-w', 'Prep-b'], 'N-msc', '3ms')."""
    ps = [x.strip() for x in code.split('|')]
    pre = []
    while ps and re.match(r'^(Conj-w|Art|Prep-[bklm]|Interrog|Pro-r)(,|$)', ps[0]) and (len(ps) > 1): pre += [x.strip() for x in ps.pop(0).split(',')]
    return pre, (ps[0] if ps else ''), (ps[1] if len(ps) > 1 else '')


def bare():
    """form → {(strong, core, suffix)}: forms that stand somewhere with no prefix."""
    out = collections.defaultdict(collections.Counter)
    for f, c in table().items():
        for (s, code), n in c.items():
            pre, core, suf = split(code)
            if not pre: out[f][(s, core, suf)] += n
    return out


_P = None


def prefixed(form):
    """[(strong, code, prefix names)]: how a form could be one or two prefixes on a form that is in the table."""
    global _P
    if _P is None:
        _P = collections.defaultdict(set)
        for f, c in bare().items():
            for (s, core, suf), n in c.items():
                if core.startswith('V') and 'Consec' in core: continue
                tail = core + (' | ' + suf if suf else '')
                name, verb = core.startswith('N-proper'), core.startswith('V') and 'Prtcpl' not in core
                det = bool(suf) or name or (core.startswith('N-') and core.endswith('c')) or core.startswith(('Prep', 'Adv', 'Pro', 'Conj', 'DirObj', 'Interrog'))
                for r, fn in RULES.items():
                    if 'Art' in r and (det or verb): continue
                    if r.startswith('Prep') and verb and 'Inf' not in core: continue
                    if 'PerF' in core: continue
                    g = norm(fn(f)); _P[g].add((s, r + ' | ' + tail))
                    if r != 'Conj-w' and r != 'Interrog': _P[norm(and_(g if g[0] not in BGD else join(harden(letters(g)))))].add((s, 'Conj-w, ' + r + ' | ' + tail))
    return sorted(_P.get(norm(form), ()))


# ── sound ────────────────────────────────────────────────────────────────────
CONS = {'א': '', 'ב': 'v', 'ג': 'g', 'ד': 'd', 'ה': 'h', 'ו': 'v', 'ז': 'z', 'ח': 'ch', 'ט': 't', 'י': 'y', 'כ': 'ch', 'ך': 'ch', 'ל': 'l', 'מ': 'm', 'ם': 'm', 'נ': 'n', 'ן': 'n', 'ס': 's', 'ע': '', 'פ': 'f', 'ף': 'f', 'צ': 'ts', 'ץ': 'ts', 'ק': 'k', 'ר': 'r', 'ש': 'sh', 'ת': 't'}
VOW = {HIRIQ: 'ee', TSERE: 'e', SEGOL: 'e', PATAH: 'a', QAMATS: 'a', HOLAM: 'o', QUBUTS: 'oo', '\u05B1': 'e', '\u05B2': 'a', '\u05B3': 'o', '\u05C7': 'o'}
LONG_A = ('בָּתִּ', 'בָתִּ', 'אָנָּה', 'שִׁפְחָתְ', 'תִּוָּדְעִי')                                        # houses: "ba-TEEM", though the letter after it is doubled
SHORT_O = set()                                               # words whose first \u05B8 is "o": filled by the course file


def say(form, stress=None):
    if ', ' in form: return ', '.join(say(x) for x in form.split(', '))
    raw = norm(form, soft=False); ls = letters(raw); key = norm(form)
    if key.endswith('יהוה') or re.sub('[^א-ת]', '', key).endswith('יהוה'):
        pre = re.sub('[^א-ת]', '', key)[:-4]
        return {'': '', 'ו': 'va-', 'ל': 'la-', 'ב': 'ba-', 'מ': 'may-', 'כ': 'ka-'}.get(pre, '') + 'a-do-NAI'
    n = len(ls); syl = []                                      # each: [onset, vowel, coda]
    i = 0; onset = ''
    def cons(k, start):
        c, m = ls[k]
        if c == 'ש': return 's' if SIN in m else 'sh'
        if DAG in m and c in 'בכךפ': return {'ב': 'b', 'כ': 'k', 'ך': 'k', 'פ': 'p'}[c]
        if c == 'ה' and k == n - 1 and not m: return ''
        return CONS[c]
    prev_sheva = False
    while i < n:
        c, m = ls[i]
        v = next((x for x in m if x in VOW), None)
        # vowel letters
        if c == 'ו' and m == DAG and (i == 0 or not has(ls[i - 1][1], VOWELS + SHEVA)):
            if i == 0: syl.append(['', 'oo', ''])
            else: syl.append([onset, 'oo', '']); onset = ''
            i += 1; prev_sheva = False; continue
        if c == 'ו' and m == HOLAM and i and not has(ls[i - 1][1], VOWELS + SHEVA):
            syl.append([onset, 'o', '']); onset = ''; i += 1; prev_sheva = False; continue
        if c == 'י' and not m and i and has(ls[i - 1][1], HIRIQ + TSERE + SEGOL): i += 1; continue
        if c == 'י' and not m and i == n - 2 and ls[n - 1][0] == 'ו' and not ls[n - 1][1]: i += 1; continue      # \u05BE\u05B8יו = av
        if c == 'א' and not m: i += 1; continue
        if c == 'ה' and not m and i == n - 1: i += 1; continue
        k = cons(i, not syl)
        if v:
            snd = VOW[v]
            if v == QAMATS and not any(norm(x) in key for x in LONG_A) and (key in SHORT_O and QAMATS not in ''.join(x[1] for x in ls[:i]) or (i + 1 < n and _closed(ls, i) and key not in LONG and not _stressed(form, ls, i, stress))
                                                                                  or (i == n - 2 and syl and not ls[n - 1][1].replace(SHIN, '').replace(SIN, '') and ls[n - 1][0] not in 'אהיו' and not _stressed(form, ls, i, stress))): snd = 'o'
            if i == n - 1 and v == PATAH and c in 'חעה' and syl:                 # רוּחַ: the a comes first
                syl.append(['', 'a', k]); i += 1; continue
            syl.append([onset + k, snd, '']); onset = ''; prev_sheva = False
            if has(m, HATAF): syl[-1].append('h')
        else:
            nxt = i + 1 < n
            if SHEVA in m and nxt and (i == 0 or prev_sheva or (DAG in m and c not in BGD) or (DAG in m and syl and not syl[-1][2] and i and has(ls[i - 1][1], VOWELS))
                                       or ls[i + 1][0] == c):
                syl.append([onset + k, 'e', '', 'h']); onset = ''; prev_sheva = False
            elif nxt and not m and not syl: onset += k
            elif syl and not (nxt and SHEVA not in m and (ls[i + 1][0] == 'ו' and ls[i + 1][1] in (DAG, HOLAM))):
                syl[-1][2] += k; prev_sheva = SHEVA in m and nxt
            else: onset += k
        i += 1
    if onset and syl: syl[-1][2] += onset
    real = [x for x in range(len(syl)) if len(syl[x]) == 3]
    st = stress or STRESS.get(key) or default_stress(form)
    hit = real[-st] if real and st <= len(real) else (real[-1] if real else 0)
    if syl and syl[-1][0] == '' and syl[-1][1] == 'a' and syl[-1][2] == 'ch' and ls[-1][0] == 'ח' and PATAH in ls[-1][1] and hit == len(syl) - 1: hit = max(0, hit - 1)
    if len(syl) > 1 and ls[-1][0] in 'עה' and PATAH in ls[-1][1] and hit == len(syl) - 1: hit -= 1
    if len(syl) == 1: return ''.join(syl[0][:3])
    return '-'.join(''.join(x[:3]).upper() if k == hit else ''.join(x[:3]) for k, x in enumerate(syl))


def _closed(ls, i):
    """Is the syllable whose vowel is on letter i closed by a consonant with a sheva, or a doubled one?"""
    c, m = ls[i + 1]
    return SHEVA in m or (DAG in m and c != 'ו' and c != 'ה')


def _stressed(form, ls, i, stress):
    vow = [v for v in syllables(ls) if not has(ls[v][1], HATAF)]
    st = stress or STRESS.get(norm(form)) or default_stress(form)
    return i in vow and len(vow) - vow.index(i) == st


def default_stress(form):
    """Last syllable, but for the endings and patterns that draw it back."""
    f = norm(form); ls = letters(f)
    vow = [v for v in syllables(ls) if not has(ls[v][1], HATAF)]
    if len(vow) < 2: return 1
    last = vow[-1]
    if last < len(ls) - 1 and ls[last][1].replace(DAG, '') .replace(SHIN, '').replace(SIN, '') in (SEGOL, PATAH, HIRIQ) and has(ls[vow[-2]][1], SEGOL + PATAH + TSERE + HOLAM + QAMATS) and not (DAG in ls[last][1] and ls[last][0] not in BGD):
        if last == len(ls) - 2 and not ls[-1][1].strip(SHEVA) and ls[last][1].replace(DAG, '') .replace(SHIN, '').replace(SIN, '') == SEGOL and has(ls[vow[-2]][1], SEGOL + TSERE + HOLAM): return 2
    if any(f.endswith(norm(x, False)) for x in BACK): return 2
    return 1


BACK = ('תִּי', 'ַיִם', 'ַיִךְ', 'נוּ', 'הוּ', 'ֶיךָ', 'ֶיהָ', 'ֵינוּ', 'ֵיהוּ', 'ַנִי', 'ֵנִי')

# -*- coding: utf-8 -*-
"""Regular Greek forms, built by rule, for words whose form the New Testament happens not to use.

forms(lemma, article or None, known) → {(code, form)}. Covers nouns in -ος, -ον, -α, -η; adjectives in -ος; the present
and imperfect of plain verbs in -ω; the present of -έω, -άω and -ομαι verbs; “seeing”, “having seen” and “may see”; and, from one form the New Testament has, the rest
of the first aorist, the future and the second aorist. Nothing irregular: those must be in the New Testament.
build-lessons.py --prove compares every form this makes with the New Testament's own.
"""
import unicodedata

ACUTE, CIRC = '\u0301', '\u0342'
nfd = lambda s: unicodedata.normalize('NFD', s)
nfc = lambda s: unicodedata.normalize('NFC', s)
bare = lambda s: nfc(''.join(c for c in nfd(s) if c not in (ACUTE, CIRC, '\u0300')))
SUB = '\u0345'


def build(tools):
    nuclei, letters, accents, put = tools['nuclei'], tools['letters'], tools['accents'], tools['put_accent']

    def sound(w, from_end):
        ls, ns = letters(w), nuclei(w)
        g = ns[len(ns) - 1 - from_end]
        return ''.join(ls[i][0].lower() for i in g), any(SUB in ls[i][1] for i in g), g[-1] == len(ls) - 1

    def long_(w, from_end, a_long=False):
        v, sub, last = sound(w, from_end)
        if len(v) == 2: return not (from_end == 0 and v in ('αι', 'οι') and last)
        return v in 'ηω' or sub or (v == 'α' and a_long)

    def place(w, start, a_long=False, round_=False, penult_long=None):
        """Accent on the syllable numbered from the start, moved as the last syllable requires."""
        n = len(nuclei(w)); end = n - 1 - start
        if end > 2: end = 2
        last = long_(w, 0, a_long)
        if end == 2 and last: end = 1
        if end == 2: return put(w, 2, ACUTE)
        if end == 1:
            pl = long_(w, 1) if penult_long is None or long_(w, 1) else penult_long
            return put(w, 1, CIRC if pl and not last else ACUTE)
        return put(w, 0, CIRC if round_ else ACUTE)

    def back(w, a_long=False):
        """Verbs: the accent as far back as it can go."""
        n = len(nuclei(w))
        return place(w, max(0, n - 3), a_long)

    def noun(lemma, kind):
        w = bare(lemma); n = len(nuclei(w)); a = accents(lemma)
        if not a: return []
        start = n - 1 - a[0][0]; oxy = a[0][0] == 0
        pl = True if a[0] == (1, CIRC) else (False if a[0] == (1, ACUTE) and kind in 'mfn' and not long_(w, 1) else None)
        out = []
        if kind in 'mf' and w.endswith('ος') or kind == 'n' and w.endswith('ον'):
            s = w[:-2]; g = {'m': 'M', 'f': 'F', 'n': 'N'}[kind]
            ends = [('N', 'S', 'ος'), ('G', 'S', 'ου'), ('D', 'S', 'ῳ'), ('A', 'S', 'ον'), ('N', 'P', 'οι'), ('G', 'P', 'ων'), ('D', 'P', 'οις'), ('A', 'P', 'ους')] if kind != 'n' else \
                   [('N', 'S', 'ον'), ('G', 'S', 'ου'), ('D', 'S', 'ῳ'), ('A', 'S', 'ον'), ('N', 'P', 'α'), ('G', 'P', 'ων'), ('D', 'P', 'οις'), ('A', 'P', 'α')]
            for c, num, e in ends: out.append((c + g + num, place(s + e, start, round_=oxy and c in 'GD', penult_long=pl)))
        elif kind == 'f' and w[-1] in 'αη':
            s = w[:-1]; pure = w[-1] == 'α' and s[-1] in 'ρειοι'; short = w[-1] == 'α' and (a[0][0] == 2 or a[0] == (1, CIRC) or not pure)
            v = 'α' if pure else 'η'
            for c, num, e, al in [('N', 'S', w[-1], not short), ('G', 'S', v + 'ς', True), ('D', 'S', 'ᾳ' if pure else 'ῃ', True), ('A', 'S', w[-1] + 'ν', not short),
                                  ('N', 'P', 'αι', False), ('G', 'P', 'ων', True), ('D', 'P', 'αις', True), ('A', 'P', 'ας', True)]:
                f = s + e
                out.append((c + 'F' + num, put(f, 0, CIRC) if (c, num) == ('G', 'P') else place(f, start, al, oxy and c in 'GD', pl)))
        return out

    def adjective(lemma):
        w = bare(lemma)
        if not w.endswith('ος'): return []
        out = noun(lemma, 'm') + noun(put(w[:-2] + 'ον', *accents(lemma)[0]), 'n')
        s = w[:-2]; v = 'α' if s[-1] in 'ρει' else 'η'; n = len(nuclei(w)); a = accents(lemma)[0]; start = n - 1 - a[0]; oxy = a[0] == 0
        for c, num, e in [('N', 'S', v), ('G', 'S', v + 'ς'), ('D', 'S', {'α': 'ᾳ', 'η': 'ῃ'}[v]), ('A', 'S', v + 'ν'), ('N', 'P', 'αι'), ('G', 'P', 'ων'), ('D', 'P', 'αις'), ('A', 'P', 'ας')]:
            out.append((c + 'F' + num, place(s + e, start, e != 'αι', oxy and c in 'GD', True if a == (1, CIRC) else None)))
        return out

    def verb(lemma, known):
        """known: {code: form} of this verb in the New Testament."""
        w = bare(lemma); out = []
        if w.endswith('ω') and not w[:-1].endswith(('α', 'ε', 'ο')) or w.endswith(('ευω', 'ουω')):
            s = w[:-1]
            out += [('V-PIA-' + p, back(s + e)) for p, e in zip('1S 2S 3S 1P 2P 3P'.split(), ('ω', 'εις', 'ει', 'ομεν', 'ετε', 'ουσιν'))]
            out += [('V-PNA', back(s + 'ειν')), ('V-PMA-2S', back(s + 'ε')), ('V-PMA-2P', back(s + 'ετε'))]
            out += [('V-PSA-' + p, back(s + e)) for p, e in zip('1S 2S 3S 1P 2P 3P'.split(), ('ω', 'ῃς', 'ῃ', 'ωμεν', 'ητε', 'ωσιν'))]
            if nfd(w)[0] not in 'αεηιουωρ' and not w.startswith(('προσ', 'περι', 'κατα', 'μετα', 'συν', 'παρα', 'δια', 'προ')):
                out += [('V-IIA-' + p, back('ἐ' + s + e)) for p, e in zip('1S 2S 3S 1P 2P 3P'.split(), ('ον', 'ες', 'εν', 'ομεν', 'ετε', 'ον'))]
        if w.endswith('ομαι'):
            s = w[:-4]
            for v in ('M/P', 'M', 'P'): out += [(f'V-PI{v}-' + p, back(s + e)) for p, e in zip('1S 2S 3S 1P 2P 3P'.split(), ('ομαι', 'ῃ', 'εται', 'ομεθα', 'εσθε', 'ονται'))]
        # verbs whose vowel melts: ποιέω, ἀγαπάω
        kind = w[-2:] if w.endswith(('εω', 'αω')) and not w.endswith(('ευω', 'αυω')) and w not in ('ζαω', 'πλεω', 'πνεω', 'δεω') else w[-4:] if w.endswith('εομαι') else ''
        if kind:
            s = w[:-2]; e_ = kind[0] == 'ε'
            ind = 'ῶ εῖς εῖ οῦμεν εῖτε οῦσιν' if e_ else 'ῶ ᾷς ᾷ ῶμεν ᾶτε ῶσιν'
            mid = 'οῦμαι ῇ εῖται ούμεθα εῖσθε οῦνται' if e_ else 'ῶμαι ᾷ ᾶται ώμεθα ᾶσθε ῶνται'
            for p, a, m in zip('1S 2S 3S 1P 2P 3P'.split(), ind.split(), mid.split()): out += [('V-PIA-' + p, nfc(s + a))] + ([('V-PIM/P-' + p, nfc(s + m))] if p != '2S' else [])
            out += [('V-PNA', nfc(s + ('εῖν' if e_ else 'ᾶν')))]
            o, u = ('οῦ', 'ού') if e_ else ('ῶ', 'ώ')
            out += [('V-PPA-' + c, nfc(s + x)) for c, x in (('NMS', 'ῶν'), ('GMS', o + 'ντος'), ('AMS', o + 'ντα'), ('NMP', o + 'ντες'), ('AMP', o + 'ντας'), ('NFS', o + 'σα'), ('AFS', o + 'σαν'), ('NFP', o + 'σαι'))]
        elif w.endswith('ω') and not w.endswith('οω') or w.endswith(('ευω', 'ουω')):      # seeing
            s = w[:-1]; n = len(nuclei(w))
            out += [('V-PPA-' + c, place(s + x, n - 2, al)) for c, x, al in (('NMS', 'ων', 1), ('GMS', 'οντος', 0), ('DMS', 'οντι', 0), ('AMS', 'οντα', 0), ('NMP', 'οντες', 0), ('AMP', 'οντας', 0), ('NFS', 'ουσα', 0), ('AFS', 'ουσαν', 0), ('NFP', 'ουσαι', 0), ('NNS', 'ον', 0), ('ANP', 'οντα', 0), ('NNP', 'οντα', 0), ('AFP', 'ουσας', 1))]
        # having heard, and "may hear", from "to hear"; having seen from "he, having seen"
        f = bare(known.get('V-ANA', ''))
        if f.endswith(('σαι', 'ξαι', 'ψαι')):
            s = f[:-2]; n = len(nuclei(s + 'α'))
            out += [('V-APA-' + c, place(s + x, n - 2, al)) for c, x, al in (('NMS', 'ας', 1), ('GMS', 'αντος', 0), ('AMS', 'αντα', 0), ('NMP', 'αντες', 0), ('AMP', 'αντας', 0), ('NFS', 'ασα', 0), ('NFP', 'ασαι', 0))]
            out += [('V-ASA-' + p, back(s + e)) for p, e in zip('1S 2S 3S 1P 2P 3P'.split(), ('ω', 'ῃς', 'ῃ', 'ωμεν', 'ητε', 'ωσιν'))]
            out += [('V-AMA-2P', back(s + 'ατε'))]
        f = known.get('V-APA-NMS', '')
        if nfd(f).endswith('ω' + ACUTE + 'ν'):
            s = bare(f)[:-2]
            out += [('V-APA-' + c, nfc(s + x)) for c, x in (('GMS', 'όντος'), ('AMS', 'όντα'), ('NMP', 'όντες'), ('AMP', 'όντας'), ('NFS', 'οῦσα'), ('NFP', 'οῦσαι'), ('AFS', 'οῦσαν'))]
            out += [('V-ANA', nfc(s + 'εῖν'))]
        for code, ends, want in (('V-AIA-3S', ('α', 'ας', 'εν', 'αμεν', 'ατε', 'αν'), None), ('V-FIA-3S', ('ω', 'εις', 'ει', 'ομεν', 'ετε', 'ουσιν'), None)):
            f = known.get(code)
            if not f: continue
            b = bare(f)
            if code == 'V-AIA-3S':
                if not b.endswith('εν'): continue
                p3 = bare(known.get('V-AIA-3P', '')); second = p3.endswith('ον') or (not p3.endswith('αν') and not b.endswith(('σεν', 'ξεν', 'ψεν', 'κεν')))
                if second and not p3: continue
                s = b[:-2]; ends = ('ον', 'ες', 'εν', 'ομεν', 'ετε', 'ον') if second else ends
            else:
                if accents(f)[0] == (0, CIRC) or not b.endswith('ει'): continue      # μενεῖ and its kind melt
                s = b[:-2]
            if accents(f)[0][0] > 2 or place_ok(f) is False: continue
            least = len(nuclei(b)) - 1 - accents(f)[0][0] if accents(f)[0][1] == CIRC else 0      # εἰσῆλθεν: never back past the ἐ-
            out += [(code[:-2] + p, place(s + e, max(0, len(nuclei(s + e)) - 3, least))) for p, e in zip('1S 2S 3S 1P 2P 3P'.split(), ends)]
        return out

    def place_ok(f): return bool(accents(f))

    return noun, adjective, verb

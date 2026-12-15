#!/usr/bin/env python3
"""Remove what is not Bible text from the imported versions in other languages. Safe to run twice.

  python -I scripts/clean-language-bibles.py [--write]

Run after import-bible-version.py. Without --write it only reports. Three kinds of fault come from the
source files: a second verse number set in the verse, "(24-2)" or "[5:27]"; a cross-reference printed
after the verse; and, in the Vietnamese 1934 text, capitals left in an old font's coding ("Aùp-ra-ham").
"""
import glob, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
BIBLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'bible')
MARK = dict(zip('ùøûõï', ('\u0301', '\u0300', '\u0309', '\u0303', '\u0323')))   # acute, grave, hook, tilde, dot
import unicodedata

def vietnamese(t):
    t = re.sub(r'([AEOUÂÊÔƠƯ])([ùøûõï])', lambda m: unicodedata.normalize('NFC', m[1] + MARK[m[2]]), t)
    return re.sub(r'(?<!\w)ỗch', 'Ích', t)

# Single verses damaged past a rule; the words are the same, only the letters are restored.
VERSES = {
    ('VIE1934', 'genesis', '40', '12'): 'Giô-sép nói: -nghĩa chiêm bao đó là thể nầy: Ba nhành nho tức là ba ngày.',
    ('VIE1934', 'genesis', '40', '18'): 'Giô-sép đáp rằng: -nghĩa chiêm bao nầy là, ba giỏ, tức là ba ngày.',
}
NUMBER = r'\(\s*0*\d+-\d+\)\s*'
TRAILING_REF = r'\s*\([^()]*\d+:\d+[^()]*\)'
RULES = {
    'AYT': [(NUMBER, '')],
    'VIE1934': [(NUMBER, ''), (r'\(\d+:\d+\)\s*', '')],
    'LUT1912': [(r'\[\d+:\d+\]\s*', '')],
    'HINIRV': [(TRAILING_REF, '')],
    'BENIRV': [(r'\s*তেল ও ধুপের নির্মাণ' + TRAILING_REF, '')],
    'TLULB': [(r'\s*\*', '')],
    'BLIVRE': [(r'perseguem, perseguem”\. Comparar com Lucas 6:27,28', 'perseguem'), (r'\s*\}', ''), (r'\s+([,.;:!?])', r'\1'), (r'([,;])(?=[^\W\d])', r'\1 ')],
    'BUNGO': [(r'\]\(ゆき\)\}', '')],
    'VBL': [(r'(\d):000', r'\1.000')],
}

def main():
    write = '--write' in sys.argv
    for ver, rules in RULES.items():
        n, shown = 0, []
        for f in sorted(glob.glob(os.path.join(BIBLE, ver, '*.json'))):
            raw = open(f, encoding='utf-8').read(); d = json.loads(raw); hit = False
            book = os.path.basename(f)[:-5]
            for ch, vs in d['chapters'].items():
                for v, t in vs.items():
                    new = VERSES.get((ver, book, ch, v), t)
                    for a, b in rules: new = re.sub(a, b, new)
                    if ver == 'VIE1934': new = vietnamese(new)
                    new = new.strip()
                    if new != t:
                        assert new, (ver, book, ch, v)
                        vs[v] = new; n += 1; hit = True
                        if n % 97 == 1 or ver not in ('AYT', 'VIE1934', 'LUT1912'): shown.append(f'{book} {ch}:{v}  {t[:60]} … {t[-45:]}  =>  {new[:45]} … {new[-35:]}')
            if hit and write:
                json.dump(d, open(f, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
        print(ver, n, 'verses', 'changed' if write else 'to change'); print('\n'.join('   ' + s for s in shown[:16]))
main()

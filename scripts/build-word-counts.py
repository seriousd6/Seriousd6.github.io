"""How often each Hebrew and Greek word occurs in the whole Bible, for ranking key words.

  python scripts/build-word-counts.py          write data/strongs/counts-greek.json and counts-hebrew.json
  python scripts/build-word-counts.py --check  fail if either file is out of date with data/interlinear

Counts every token of data/interlinear/<book>.json by its Strong's number, so the counts match the
ones Passage Study makes for a chapter (study-desk.js, _fillKeywords). "_tokens" is the total number
of tokens in that language; in the Hebrew file "_aramaic" is the number of tokens of the Aramaic words
(their Strong's derivation begins "(Aramaic)"), so a word in Daniel 2-7 or Ezra 4-7 is measured
against the Bible's Aramaic, not against all of the Hebrew. Run it again after the interlinear changes.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
OUT = {'G': os.path.join(DATA, 'strongs', 'counts-greek.json'),
       'H': os.path.join(DATA, 'strongs', 'counts-hebrew.json')}


def build():
    books = json.load(open(os.path.join(DATA, 'bible', 'books.json'), encoding='utf-8'))
    cnt = {'G': {}, 'H': {}}
    for b in books:
        f = os.path.join(DATA, 'interlinear', b['id'] + '.json')
        if not os.path.exists(f):
            continue
        for ch in json.load(open(f, encoding='utf-8')).values():
            for toks in ch.values():
                for t in toks or []:
                    s = t.get('s') if isinstance(t, dict) else None
                    if s and s[0] in cnt:
                        cnt[s[0]][s] = cnt[s[0]].get(s, 0) + 1
    heb = json.load(open(os.path.join(DATA, 'strongs', 'hebrew.json'), encoding='utf-8'))
    aram = sum(n for k, n in cnt['H'].items() if ((heb.get(k) or {}).get('deriv') or '').startswith('(Aramaic)'))
    out = {}
    for lang, c in cnt.items():
        d = {'_source': 'Counted from data/interlinear by scripts/build-word-counts.py',
             '_tokens': sum(c.values())}
        if lang == 'H':
            d['_aramaic'] = aram
        for k in sorted(c, key=lambda k: (len(k), k)):
            d[k] = c[k]
        out[lang] = json.dumps(d, ensure_ascii=False, separators=(',', ':')) + '\n'
    return out


def main():
    out = build()
    if '--check' in sys.argv:
        stale = [OUT[l] for l in out if not os.path.exists(OUT[l]) or open(OUT[l], encoding='utf-8').read() != out[l]]
        if stale:
            sys.exit('Out of date (run scripts/build-word-counts.py): ' + ', '.join(os.path.relpath(p, ROOT) for p in stale))
        print('Word counts are up to date.')
        return
    for lang, text in out.items():
        with open(OUT[lang], 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        print(os.path.relpath(OUT[lang], ROOT), len(text) // 1024, 'KB')


main()

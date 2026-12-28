#!/usr/bin/env python3
"""
check-plain-refs.py: keep plain Bible references from slipping back into data that is already linked.

INTENT: scripts/link-refs.py stored <a class="ref"> links in these datasets (refs and concepts, B3).
  New or re-imported text must arrive linked too. For each dataset this counts the strings the linker
  would still change (a plain reference, or an old wrong link it repairs) and fails when the count
  rises above the baseline in scripts/plain-refs-baseline.json.
CHANGE? A dataset linked with other settings (--latin, --keys) must use the same ones here, or the
  count measures something else. Add a newly linked dataset to SETS and run --update.
VERIFY: python scripts/check-plain-refs.py  ->  one line per dataset, exit 0.
  Add "see Rom 8:28" to a catena verse and run it again: the catena line fails.
  To fix a failure: python scripts/link-refs.py FILES [--latin] [--keys html] --write
  After linking more (Job in the catena, say): python scripts/check-plain-refs.py --update
"""
import glob, importlib.util, json, os, re, sys
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASELINE = os.path.join(ROOT, 'scripts', 'plain-refs-baseline.json')

# name: (globs, keys whose strings are prose (None = every string), latin)
SETS = {
    'catena (commentary/cow)': (['data/commentary/cow/*/*.json'], None, False),
    'MKT commentaries': (['data/commentary/mkt-*/*.json', 'data/commentary/mkt-*/*/*.json'], None, False),
    'Church Fathers': (['data/commentary/fathers/*/*.json'], None, True),
    "Smith's dictionary": (['data/smith/*.json'], {'html'}, False),
    'ISBE': (['data/isbe/*.json'], {'html'}, False),
    'Easton (dictionary)': (['data/dictionary/*.json'], {'html'}, False),
    'Biblepedia articles': (['data/biblepedia/articles/*.json'], None, False),
}

_lr = None
def lr():
    global _lr
    if _lr is None:
        sp = importlib.util.spec_from_file_location('link_refs', os.path.join(ROOT, 'scripts', 'link-refs.py'))
        _lr = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(_lr)
    return _lr

ANCHOR = re.compile(r'<a\b[^>]*>.*?</a>', re.S)
# A string can only change if, outside its links, it still has a number pair ("3:16", "iii. 15",
# "3. 16"), or if it holds a lone 1-4 link the linker repairs. Everything else is skipped unparsed.
CAND = re.compile(r'\d\s*[:.,]\s*\d|\b[ivxlcIVXLC]+\.?\s*\d|\d\s*[:.]\s*[ivxlc]')
LONE = re.compile(r'>[1-4]</a>')

def count_file(job):
    path, keys, latin = job
    m = lr()
    try:
        d = json.load(open(path, encoding='utf-8'))
    except Exception:
        return 0                                          # validate-data reports unreadable files itself
    n = [0]
    def fn(s):
        if not (LONE.search(s) or CAND.search(ANCHOR.sub(' ', s))):
            return s
        new = m.link_html(s, latin)
        if new != s and not m.WHOLE.match(new):
            n[0] += 1
        return s
    m.walk(d, fn, keys, keys is None)
    return n[0]

def counts():
    jobs, owner = [], []
    for name, (globs, keys, latin) in SETS.items():
        for g in globs:
            for f in sorted(glob.glob(os.path.join(ROOT, g))):
                jobs.append((f, keys, latin)); owner.append(name)
    with Pool(min(8, os.cpu_count() or 1)) as p:
        res = p.map(count_file, jobs, chunksize=32)
    out = {name: 0 for name in SETS}
    files = {name: {} for name in SETS}
    for name, (f, _, _), r in zip(owner, jobs, res):
        out[name] += r
        if r:
            files[name][os.path.relpath(f, ROOT).replace('\\', '/')] = r
    return out, files

def main():
    out, files = counts()
    if '--update' in sys.argv:
        json.dump(out, open(BASELINE, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        print('baseline updated:', out)
        return 0
    base = json.load(open(BASELINE, encoding='utf-8')) if os.path.exists(BASELINE) else {}
    bad = 0
    for name, n in out.items():
        b = base.get(name, 0)
        if n > b:
            bad += 1
            worst = sorted(files[name].items(), key=lambda kv: -kv[1])[:5]
            print(f'FAIL  {name}: {n} strings with plain references (baseline {b}); link them with '
                  f'scripts/link-refs.py. Most in: ' + ', '.join(f'{f} ({c})' for f, c in worst))
        else:
            note = f' (below the baseline {b}: run --update)' if n < b else ''
            print(f'  ok  {name}: {n} strings with plain references{note}')
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main())

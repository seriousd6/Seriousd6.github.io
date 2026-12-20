"""
Give each verse's strongest cross-references a short reason: the words the two passages share.

Step 10 of docs/plans/site-evaluation-and-improvement.md. For the top five cross-references of
every verse, this adds a third element to the entry in data/crossrefs/<book>.json:

    ["Genesis 12:10", 16, "famine"]

The reason comes from the word data (data/interlinear): Hebrew or Greek words the two passages
share, by Strong's number, named by their short English gloss. Between the testaments, where
Hebrew and Greek numbers differ, it uses the English glosses of the original words instead.
Words found in more than 2% of all verses are too common to explain a link and are skipped;
the two rarest shared words are named. When nothing qualifies the entry keeps two elements.

Run from repo root:
    python -X utf8 scripts/build-crossref-reasons.py          rewrite the reasons
    python -X utf8 scripts/build-crossref-reasons.py --check  exit 1 if the files are out of date
"""

import collections, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
if not (ROOT / 'data').exists():
    ROOT = pathlib.Path.cwd()
TOP = 5
MAX_SHARE = 0.02

books = json.loads((ROOT / 'data/bible/books.json').read_text(encoding='utf-8'))
books = books if isinstance(books, list) else books['books']
by_name = {b['name']: b for b in books}
by_name['Psalm'] = by_name['Psalms']

STOP = set('''a an the and or but nor of to in on at by for from with without into onto upon over under
about above after against along among around as because before behind below beneath beside between
beyond during except inside near off out outside since through throughout till toward towards until
unto up within i me my mine myself we us our ours you your yours he him his himself she her hers it its
they them their theirs this that these those who whom whose which what whoever whatever be am is are
was were been being have has had having do does did doing shall will should would may might must can
could not no yes so then than there here when where why how all any both each every few more most
other some such only own same too very also even just yet now thus therefore lo behold o oh ye thee
thou thy thine hath doth art unto said says say saying let one two upon go went come came made make
things thing man men'''.split())

def stem(w):
    for suf in ('ings', 'ing', 'ed', 'es', 's'):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[:-len(suf)]
    return w

glosses = {}
for f, pre in (('hebrew.json', 'H'), ('greek.json', 'G')):
    for k, v in json.loads((ROOT / 'data/strongs' / f).read_text(encoding='utf-8')).items():
        short = (v.get('short') or '').split(',')[0].strip()
        if short:
            glosses[k] = short

# verse -> (set of Strong's numbers, set of English stems), from nouns, verbs and adjectives only
CONTENT = {'N', 'V', 'Adj'}
words, testament = {}, {}
caps, form = collections.defaultdict(collections.Counter), {}  # names keep their capital
for b in books:
    p = ROOT / 'data/interlinear' / (b['id'] + '.json')
    if not p.exists():
        continue
    for ch, vs in json.loads(p.read_text(encoding='utf-8')).items():
        for v, toks in vs.items():
            nums, eng = set(), set()
            for t in toks or []:
                parts = [x.strip().split('-')[0] for x in str(t.get('p', '')).split('|')]
                if not any(x in CONTENT for x in parts):
                    continue          # only nouns, verbs, adjectives and names explain a link
                nums_t = re.findall(r'[HG]\d+', str(t.get('s', '')))
                if nums_t:
                    nums.add(nums_t[-1])
                for w0 in re.findall(r"[A-Za-z]+", re.sub(r'\[[^\]]*\]', ' ', str(t.get('text', '')))):
                    w = w0.lower()
                    if w not in STOP and len(w) > 2:
                        eng.add(stem(w))
                        caps[stem(w)][w0[0].isupper()] += 1
                        form.setdefault(stem(w), w)
            words[(b['id'], int(ch), int(v))] = (nums, eng)
            testament[b['id']] = b['testament']

# How common a word is, counted within its own testament (Hebrew and Greek numbers never mix).
n_t = collections.Counter(testament[k[0]] for k in words)
df_num, df_eng = collections.Counter(), collections.Counter()
for nums, eng in words.values():
    df_num.update(nums)
    df_eng.update(eng)
def too_common(s):
    return df_num[s] > MAX_SHARE * n_t['OT' if s[0] == 'H' else 'NT']
cap = MAX_SHARE * len(words)
# Words of speech and motion are everywhere in narrative; they never explain a link.
WEAK = {'say', 'speak', 'answer', 'tell', 'go', 'come', 'walk', 'give', 'take', 'make', 'do',
        'be', 'have', 'see', 'call', 'put', 'set', 'bring', 'return', 'turn', 'send', 'stand',
        'arise', 'sit', 'still', 'only', 'but', 'for', 'also'}

def passage(ref):
    m = re.match(r'^(.+?) (\d+):(\d+)(?:-(\d+)(?::(\d+))?)?$', ref)
    if not m or m.group(1) not in by_name:
        return None
    bid, ch, v = by_name[m.group(1)]['id'], int(m.group(2)), int(m.group(3))
    end = v
    if m.group(4) and not m.group(5):
        end = int(m.group(4))
    nums, eng = set(), set()
    for x in range(v, min(end, v + 4) + 1):
        if (bid, ch, x) in words:
            nums |= words[(bid, ch, x)][0]
            eng |= words[(bid, ch, x)][1]
    return nums, eng

def reason(a, b):
    shared = [s for s in a[0] & b[0] if not too_common(s) and s in glosses and glosses[s].lower() not in WEAK]
    if shared:
        shared.sort(key=lambda s: (df_num[s], s))
        names = []
        for s in shared:
            g = glosses[s]
            if g not in names:
                names.append(g)
            if len(names) == 2:
                break
        return ', '.join(names)
    eng = sorted((w for w in a[1] & b[1] if df_eng[w] <= cap and w not in WEAK), key=lambda w: (df_eng[w], w))
    def show(w):
        f = form.get(w, w)
        return f[0].upper() + f[1:] if caps[w][True] > caps[w][False] else f
    return ', '.join(show(w) for w in eng[:2])

check = '--check' in sys.argv
stale, total, given = [], 0, 0
for b in books:
    p = ROOT / 'data/crossrefs' / (b['id'] + '.json')
    if not p.exists():
        continue
    raw = p.read_text(encoding='utf-8')
    data = json.loads(raw)
    for ch, vs in data.items():
        for v, entries in vs.items():
            src = words.get((b['id'], int(ch), int(v)))
            order = sorted(range(len(entries)), key=lambda i: -(entries[i][1] if len(entries[i]) > 1 else 1))
            top = set(order[:TOP])
            for i, e in enumerate(entries):
                base = e[:2]
                r = ''
                if i in top and src:
                    tgt = passage(e[0])
                    if tgt:
                        r = reason(src, tgt)
                    total += 1
                    given += bool(r)
                entries[i] = base + [r] if r else base
    new = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    if new != raw.strip():
        stale.append(b['id'])
        if not check:
            p.write_text(new, encoding='utf-8', newline='\n') if sys.version_info >= (3, 10) else p.write_text(new, encoding='utf-8')
print(f'{given} of {total} top cross-references have a reason; {len(stale)} files {"out of date" if check else "rewritten"}')
if check and stale:
    sys.exit(1)

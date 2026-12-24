"""How strong each cross-reference is: the signals for every link, then (later steps) a judged sample and a fitted tier.

    python -X utf8 scripts/crossrefs/build-strength.py signals [--work DIR]

David 2026-12-23: "we will build our own curated strong set from open source, and our own evaluation".
Plan and method: docs/plans/crossref-strength.md.

signals: every link once, as an unordered pair of start verses (the two directions of a TSK link merged), from
  OpenBible (data/crossrefs), the BSB's own references (data/crossrefs-curated/bsb.json) and the site's kinds
  (data/crossrefs-ways kinds). Writes DIR/signals.tsv (default ../kbs-xr-work, outside the repo: ~340k rows) with:
    a, b          the two passages as the site writes them ("Isaiah 53:5", "1 Peter 2:24-25")
    votes         readers' votes (the larger of the two directions; 0 when only the BSB or the notes have it)
    mutual        1 when the TSK lists it from both sides
    bsb           q quotation, n note, h section heading, '' not in the BSB's references
    kinds         the site's kinds (q w f t a h p, as in build-ways.py)
    tp            OO, ON or NN: which Testaments the two sides are in
    blen          verses on the longer side (a whole-chapter target is vaguer)
    run           the longest run of words the two share, in the BSB (2..8; 0 below two)
    en, enmax     shared English words, weighted by rarity: the overlap (0..1) and the rarest one's weight
    st, stmax     the same for the Hebrew or Greek words (Strong's numbers) when both sides are in one Testament
  A side longer than three verses is read by its first three, as the explorer's card does.
"""
import argparse, collections, json, math, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA = os.path.join(ROOT, "data")
REF = re.compile(r"^(.+?) (\d+):(\d+)(?:-(\d+)(?::(\d+))?)?$")

def fid(name): return re.sub(r"[^a-z0-9]", "", name.lower())
BOOKS = json.load(open(os.path.join(DATA, "bible", "books.json"), encoding="utf8"))
TESTAMENT = {b["id"]: b["testament"] for b in BOOKS}
ORDER = {b["id"]: i for i, b in enumerate(BOOKS)}
NAMES = {}
for b in BOOKS:
    for ch in json.load(open(os.path.join(DATA, "crossrefs", b["id"] + ".json"), encoding="utf8")).values():
        for items in ch.values():
            for it in items:
                m = REF.match(it[0])
                if m: NAMES.setdefault(fid(m.group(1)), m.group(1))
ALIAS = {"psalm": "psalms", "songofsongs": "songofsolomon"}

def parse(ref):
    """'Romans 5:6-8' -> (book id, ch, v, v2); a range into another chapter keeps its first chapter."""
    m = REF.match(ref.strip())
    if not m: return None
    b = fid(m.group(1)); b = ALIAS.get(b, b)
    if b not in TESTAMENT: return None
    v = int(m.group(3)); v2 = int(m.group(4)) if m.group(4) and not m.group(5) else v
    return b, int(m.group(2)), v, max(v, v2)

def show(p): return f"{NAMES.get(p[0], p[0])} {p[1]}:{p[2]}" + (f"-{p[3]}" if p[3] != p[2] else "")

# ── The words of every verse ──
STOP = set("""a an and are as at be been but by for from had has have he her him his i in into is it its me my not
now o of on or our out shall she so that the their them then there these they this those thy thee thou to up us was
we were what when which who whom will with you your ye all also because before did do does even every let may no one
over said say says than through unto upon very yet if about after again against am any came come comes go goes went
made make man men like more most must nor only other own same should such take than too under until while would""".split())

def stem(w):
    if w.endswith("'s"): w = w[:-2]
    if len(w) > 4 and w.endswith("ies"): return w[:-3] + "y"
    if len(w) > 4 and re.search(r"(ss|x|ch|sh)es$", w): return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"): w = w[:-1]
    if len(w) > 5 and w.endswith("ing"): return w[:-3]
    if len(w) > 4 and w.endswith("ed"): return w[:-2]
    return w

TEXT, TOK, STRONG, GLOSS = {}, {}, {}, {}     # (book, ch, v) -> text / all words / Strong's numbers / {number: (word, gloss)}
for b in BOOKS:
    bid = b["id"]
    for ch, vs in json.load(open(os.path.join(DATA, "bible", "BSB", bid + ".json"), encoding="utf8"))["chapters"].items():
        for v, t in vs.items():
            t = re.sub(r"<[^>]+>", "", str(t))
            TEXT[(bid, int(ch), int(v))] = t
            TOK[(bid, int(ch), int(v))] = re.findall(r"[a-z]+(?:'[a-z]+)?", t.lower().replace("\u2019", "'"))
    p = os.path.join(DATA, "interlinear", bid + ".json")
    if os.path.exists(p):
        for ch, vs in json.load(open(p, encoding="utf8")).items():
            for v, ws in vs.items():
                STRONG[(bid, int(ch), int(v))] = {re.sub(r"[a-z]$", "", w["s"]) for w in ws if w.get("s")}
                GLOSS[(bid, int(ch), int(v))] = {re.sub(r"[a-z]$", "", w["s"]): (w.get("w", ""), w.get("text", "")) for w in ws if w.get("s")}

def idf_of(sets):
    df = collections.Counter()
    for s in sets: df.update(s)
    n = len(sets)
    return {w: math.log(n / c) for w, c in df.items()}

CONTENT = {k: {stem(w) for w in ws if w not in STOP and len(w) > 2} for k, ws in TOK.items()}
IDF_EN = idf_of(list(CONTENT.values()))
IDF_ST = idf_of(list(STRONG.values()))

def verses(p):
    b, ch, v, v2 = p
    return [(b, ch, i) for i in range(v, min(v2, v + 2) + 1) if (b, ch, i) in TEXT]

def bag(p, table):
    out = set()
    for k in verses(p): out |= table.get(k, set())
    return out

def overlap(a, b, idf):
    if not a or not b: return 0.0, 0.0
    sh = a & b
    if not sh: return 0.0, 0.0
    wa = sum(idf.get(w, 0) for w in a); wb = sum(idf.get(w, 0) for w in b)
    s = sum(idf.get(w, 0) for w in sh)
    return (s / math.sqrt(wa * wb) if wa and wb else 0.0), max(idf.get(w, 0) for w in sh)

def grams(p, k):
    ws = [w for key in verses(p) for w in TOK.get(key, [])]
    return {tuple(ws[i:i + k]) for i in range(len(ws) - k + 1)}

def run_len(a, b):
    best = 0
    for k in range(2, 9):
        if grams(a, k) & grams(b, k): best = k
        else: break
    return best

# ── Every link once ──
def signals(work):
    links = {}                                # (start a, start b) sorted -> record

    def rec(pa, pb):
        ka, kb = pa[:3], pb[:3]
        if ka == kb: return None
        key = (ka, kb) if (ORDER[ka[0]], ka[1], ka[2]) <= (ORDER[kb[0]], kb[1], kb[2]) else (kb, ka)
        r = links.get(key)
        if r is None:
            r = links[key] = {"a": pa, "b": pb, "votes": 0, "dirs": set(), "bsb": "", "kinds": set()}
        return r

    for b in BOOKS:
        for ch, vs in json.load(open(os.path.join(DATA, "crossrefs", b["id"] + ".json"), encoding="utf8")).items():
            for v, items in vs.items():
                pa = (b["id"], int(ch), int(v), int(v))
                for it in items:
                    pb = parse(it[0])
                    if not pb: continue
                    r = rec(pa, pb)
                    if not r: continue
                    if it[1] > r["votes"]: r["votes"] = it[1]
                    r["dirs"].add(pa[:3])
        ways = os.path.join(DATA, "crossrefs-ways", b["id"] + ".json")
        if os.path.exists(ways):
            for ch, vs in json.load(open(ways, encoding="utf8")).get("kinds", {}).items():
                for v, items in vs.items():
                    pa = (b["id"], int(ch), int(v), int(v))
                    for it in items:
                        pb = parse(it[0])
                        r = pb and rec(pa, pb)
                        if r: r["kinds"].update(it[1])

    # The BSB's references: a quotation or note by its two verses; a heading by its section and its target range
    rank = {"q": 3, "n": 2, "h": 1, "": 0}
    bsb = json.load(open(os.path.join(DATA, "crossrefs-curated", "bsb.json"), encoding="utf8"))["pairs"]
    spans = collections.defaultdict(list)     # (book a, ch a, book b) -> [(a v, a v2, b ch, b v, b v2, kind)]
    for fa, fb, kind in bsb:
        pa, pb = parse(fa), parse(fb)
        if not pa or not pb: continue
        for x, y in ((pa, pb), (pb, pa)):
            spans[(x[0], x[1], y[0])].append((x[2], x[3], y[1], y[2], y[3], kind))
        if kind in "qn":                      # a link of its own when OpenBible lacks it
            r = rec(pa, pb)
            if r and rank[kind] > rank[r["bsb"]]: r["bsb"] = kind
    for r in links.values():
        for x, y in ((r["a"], r["b"]), (r["b"], r["a"])):
            for av, av2, bch, bv, bv2, kind in spans.get((x[0], x[1], y[0]), ()):
                if av <= x[2] <= av2 and bch == y[1] and (bv <= y[2] <= bv2 or y[2] <= bv <= y[3]):
                    if kind == "h" or (x[2] == av or y[2] == bv):
                        if rank[kind] > rank[r["bsb"]]: r["bsb"] = kind

    os.makedirs(work, exist_ok=True)
    out = os.path.join(work, "signals.tsv")
    cols = ["a", "b", "votes", "mutual", "bsb", "kinds", "tp", "blen", "run", "en", "enmax", "st", "stmax"]
    n = 0
    with open(out, "w", encoding="utf8") as f:
        f.write("\t".join(cols) + "\n")
        for r in links.values():
            a, b = r["a"], r["b"]
            ta, tb = TESTAMENT[a[0]], TESTAMENT[b[0]]
            tp = "".join(sorted([ta[0], tb[0]], key=lambda c: c != "O"))
            en, enmax = overlap(bag(a, CONTENT), bag(b, CONTENT), IDF_EN)
            st, stmax = overlap(bag(a, STRONG), bag(b, STRONG), IDF_ST) if ta == tb else (0.0, 0.0)
            row = [show(a), show(b), r["votes"], int(len(r["dirs"]) == 2), r["bsb"],
                   "".join(c for c in "qwftahp" if c in r["kinds"]), tp,
                   max(a[3] - a[2], b[3] - b[2]) + 1, run_len(a, b), f"{en:.3f}", f"{enmax:.2f}", f"{st:.3f}", f"{stmax:.2f}"]
            f.write("\t".join(map(str, row)) + "\n"); n += 1
    c = collections.Counter(r["bsb"] for r in links.values())
    k = sum(1 for r in links.values() if r["kinds"])
    print(f"signals: {n} links; in the BSB's references {sum(v for x, v in c.items() if x)} ({dict(c)}); "
          f"with a kind {k}; -> {out}")

def read_signals(work):
    import csv
    return list(csv.DictReader(open(os.path.join(work, "signals.tsv"), encoding="utf8"), delimiter="\t"))

def band(v):
    v = int(v)
    return "0" if v == 0 else "1-2" if v <= 2 else "3-9" if v <= 9 else "10-49" if v <= 49 else "50+"

EVAL = os.path.join(DATA, "crossrefs-curated", "eval")

def passage(ref):
    p = parse(ref)
    ks = verses(p)
    t = " ".join(f"[{k[2]}] {TEXT[k]}" for k in ks)
    return t + (" …" if p[3] > p[2] + 2 else "")

def shared_words(ra, rb, n=5, floor=2.2):
    """The rarest Hebrew or Greek words both passages use (one Testament only), each with how each side renders it:
    what a careful reader would see in an interlinear. Words in more than about 1 verse in 9 (LORD, and, to) are left out."""
    pa, pb = parse(ra), parse(rb)
    if TESTAMENT[pa[0]] != TESTAMENT[pb[0]]: return []
    ga, gb = {}, {}
    for k in verses(pa): ga.update(GLOSS.get(k, {}))
    for k in verses(pb): gb.update(GLOSS.get(k, {}))
    sh = sorted((s for s in set(ga) & set(gb) if IDF_ST.get(s, 0) >= floor), key=lambda s: -IDF_ST[s])[:n]
    return [{"strongs": s, "word": ga[s][0], "a_renders": ga[s][1], "b_renders": gb[s][1]} for s in sh]

# ── The judged sample: 25 links from each vote band x Testament pairing, plus BSB-backed and noted links ──
def sample(work, seed=20261223, per=25, extra=50):
    import random
    rows = read_signals(work)
    rnd = random.Random(seed)
    cells = collections.defaultdict(list)
    for r in rows: cells[(band(r["votes"]), r["tp"])].append(r)
    picked, seen = [], set()
    def take(xs, n, why):
        xs = [r for r in xs if (r["a"], r["b"]) not in seen]
        for r in rnd.sample(xs, min(n, len(xs))):
            seen.add((r["a"], r["b"])); picked.append((why, r))
    for key in sorted(cells): take(cells[key], per, "cell " + "/".join(key))
    take([r for r in rows if r["bsb"]], extra, "bsb")
    take([r for r in rows if r["kinds"]], extra, "kinds")
    rnd.shuffle(picked)
    os.makedirs(EVAL, exist_ok=True)
    items = []
    for i, (why, r) in enumerate(picked):
        it = {"id": i + 1, "a": r["a"], "b": r["b"], "a_text": passage(r["a"]), "b_text": passage(r["b"])}
        sw = shared_words(r["a"], r["b"])
        if sw: it["shared_original_words"] = sw
        items.append(it)
    json.dump({"note": "Cross-references to judge, blind to votes and sources. Rubric: docs/plans/crossref-strength.md.",
               "items": items}, open(os.path.join(EVAL, "sample.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    json.dump({str(i + 1): why for i, (why, r) in enumerate(picked)},
              open(os.path.join(EVAL, "sample-strata.json"), "w", encoding="utf8"), indent=0)
    print(f"sample: {len(items)} links -> {os.path.relpath(os.path.join(EVAL, 'sample.json'), ROOT)}; "
          + ", ".join(f"{k}: {v}" for k, v in sorted(collections.Counter(w.split(' ')[0] for w, _ in picked).items())))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["signals", "sample"])
    ap.add_argument("--work", default=os.path.join(ROOT, "..", "kbs-xr-work"))
    a = ap.parse_args()
    if a.step == "signals": signals(os.path.abspath(a.work))
    if a.step == "sample": sample(os.path.abspath(a.work))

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

SHOW = 8  # verses of a range a reader sees; signals still use the first 3 (verses())

def passage(ref):
    """Reader text: up to SHOW verses of the range. Readers saw only 3 until Isaiah, so a long passage whose
    point lies past verse 3 (Isaiah 34:1-17 is about Edom, named in 34:5) looked unrelated."""
    b, ch, v, v2 = parse(ref)
    ks = [(b, ch, i) for i in range(v, min(v2, v + SHOW - 1) + 1) if (b, ch, i) in TEXT]
    t = " ".join(f"[{k[2]}] {TEXT[k]}" for k in ks)
    return t + (" …" if v2 > v + SHOW - 1 else "")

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

# ── The evaluation: the judges' agreement, a score fitted to their verdicts, tiers measured on links held out ──
def features(r):
    k = r["kinds"]
    return [1.0, math.log1p(int(r["votes"])), float(r["mutual"]),
            float(r["bsb"] == "q"), float(r["bsb"] == "n"), float(r["bsb"] == "h"),
            float("q" in k or "w" in k), float("f" in k), float("t" in k), float("a" in k), float("h" in k), float("p" in k),
            float(r["tp"] == "ON"), float(r["tp"] == "NN"), math.log(int(r["blen"])),
            min(int(r["run"]), 8) / 8, float(int(r["run"]) >= 4),
            float(r["en"]), float(r["enmax"]) / 10, float(r["st"]), float(r["stmax"]) / 10]
FEATURES = ["bias", "log votes", "both sides", "BSB quotation", "BSB note", "BSB heading", "kind quotation/same words",
            "kind prophecy", "kind type", "kind allusion", "kind theme", "kind parallel", "OT-NT", "NT-NT", "log length",
            "word run", "run 4+", "English overlap", "rarest English", "original overlap", "rarest original"]

def fit(X, y, w, l2=1.0, steps=60):
    """Weighted logistic regression by Newton's method, with an L2 penalty (not on the bias)."""
    import numpy as np
    b = np.zeros(X.shape[1]); P = np.eye(X.shape[1]) * l2; P[0, 0] = 0
    for _ in range(steps):
        p = 1 / (1 + np.exp(-X @ b))
        g = X.T @ (w * (p - y)) + P @ b
        Hs = (X * (w * p * (1 - p))[:, None]).T @ X + P
        b -= np.linalg.solve(Hs, g)
    return b

def kappa(a, b, cats=(0, 1, 2, 3)):
    """Cohen's kappa, linearly weighted for an ordered scale."""
    n = len(a); k = len(cats)
    wgt = lambda i, j: 1 - abs(i - j) / (k - 1)
    po = sum(wgt(x, y) for x, y in zip(a, b)) / n
    ca, cb = collections.Counter(a), collections.Counter(b)
    pe = sum(wgt(i, j) * ca[i] * cb[j] for i in cats for j in cats) / n / n
    return (po - pe) / (1 - pe)

def evaluate(work, folds=5, seed=7):
    import numpy as np
    sample_items = {it["id"]: it for it in json.load(open(os.path.join(EVAL, "sample.json"), encoding="utf8"))["items"]}
    judges = {}
    for j in ("a", "b", "c"):
        p = os.path.join(EVAL, f"judge-{j}.json")
        if os.path.exists(p): judges[j] = {it["id"]: it["score"] for it in json.load(open(p, encoding="utf8"))["items"]}
    both = sorted(set(judges["a"]) & set(judges["b"]))
    A = [judges["a"][i] for i in both]; B = [judges["b"][i] for i in both]
    exact = sum(x == y for x, y in zip(A, B)) / len(both)
    wide = [i for i in both if abs(judges["a"][i] - judges["b"][i]) > 1]
    print(f"judged by both: {len(both)}; exact agreement {exact:.0%}; weighted kappa {kappa(A, B):.2f}; "
          f"apart by 2 or more: {len(wide)} (third read: {sum(1 for i in wide if i in judges.get('c', {}))})")
    # The verdict: the two judges' mean; where they are 2+ apart and a third read exists, the median of the three
    verdict = {}
    for i in both:
        s = [judges["a"][i], judges["b"][i]]
        if i in wide and i in judges.get("c", {}): s = sorted(s + [judges["c"][i]])[1:2]
        verdict[i] = sum(s) / len(s)
    # The signals of each judged link, and its weight: links its vote band x Testament cell stands for
    rows = read_signals(work)
    by = {(r["a"], r["b"]): r for r in rows}
    cellsize = collections.Counter((band(r["votes"]), r["tp"]) for r in rows)
    ids = [i for i in both if (sample_items[i]["a"], sample_items[i]["b"]) in by]
    R = [by[(sample_items[i]["a"], sample_items[i]["b"])] for i in ids]
    # Only the random draws of each cell measure the whole (the BSB and noted extras are not random within a cell):
    # they carry the weights every reported share uses; the extras join the fit at their cell's weight.
    strata = json.load(open(os.path.join(EVAL, "sample-strata.json"), encoding="utf8"))
    rnd_draw = np.array([strata[str(i)].startswith("cell") for i in ids])
    cell = [(band(r["votes"]), r["tp"]) for r in R]
    drawn = collections.Counter(c for c, d in zip(cell, rnd_draw) if d)
    wfit = np.array([cellsize[c] / drawn[c] for c in cell]); wfit = wfit / wfit.mean()
    w = np.where(rnd_draw, wfit, 0.0)
    X = np.array([features(r) for r in R]); V = np.array([verdict[i] for i in ids])
    y2, y3 = (V >= 2).astype(float), (V >= 2.5).astype(float)
    # Held out: each link scored by a model fitted without its fold
    rnd = np.random.default_rng(seed); fold = rnd.permutation(len(ids)) % folds
    p2, p3 = np.zeros(len(ids)), np.zeros(len(ids))
    for f in range(folds):
        tr, te = fold != f, fold == f
        p2[te] = 1 / (1 + np.exp(-X[te] @ fit(X[tr], y2[tr], wfit[tr])))
        p3[te] = 1 / (1 + np.exp(-X[te] @ fit(X[tr], y3[tr], wfit[tr])))
    floor = np.array([bool(set("qft") & set(r["kinds"])) for r in R])
    def tier(a2, a3, t2, t3): return np.where(a3 >= t3, 2, np.where((a2 >= t2) | floor, 1, 0))
    def report(t2, t3, label):
        T = tier(p2, p3, t2, t3)
        out = []
        for t, name in ((2, "Strong"), (1, "Good"), (0, "Loose")):
            m = T == t
            if not m.any(): out.append(f"{name}: none"); continue
            share = w[m].sum() / w.sum()
            ok2 = (w[m] * y2[m]).sum() / w[m].sum(); ok3 = (w[m] * y3[m]).sum() / w[m].sum()
            out.append(f"{name}: {share:.0%} of links, {ok2:.0%} judged Real or Strong, {ok3:.0%} Strong")
        kept = T >= 1
        rec = (w * y2 * kept).sum() / (w * y2).sum()
        print(f"  {label}: " + "; ".join(out) + f"; of the Real-or-Strong links, {rec:.0%} are kept (Strong or Good)")
    base = (w * y2).sum() / w.sum()
    print(f"all links (weighted): {base:.0%} judged Real or Strong, {(w * y3).sum() / w.sum():.0%} Strong")
    for t2, t3 in ((0.5, 0.5), (0.4, 0.5), (0.35, 0.45), (0.6, 0.6)):
        report(t2, t3, f"thresholds Good {t2}, Strong {t3}")
    # Votes alone, for comparison: what the explorer could do without the score
    for vmin in (3, 10):
        m = np.array([int(r["votes"]) >= vmin for r in R])
        print(f"  votes {vmin}+ alone: {w[m].sum() / w.sum():.0%} of links, {(w[m] * y2[m]).sum() / w[m].sum():.0%} judged Real or Strong; "
              f"keeps {(w * y2 * m).sum() / (w * y2).sum():.0%} of the Real-or-Strong")
    b2, b3 = fit(X, y2, wfit), fit(X, y3, wfit)
    print("weights (Good or better / Strong):")
    for n, x, z in zip(FEATURES, b2, b3): print(f"  {n:28s} {x:+.2f}  {z:+.2f}")
    json.dump({"features": FEATURES, "good": list(map(float, b2)), "strong": list(map(float, b3)),
               "judged": len(ids), "kappa": round(kappa(A, B), 3)},
              open(os.path.join(EVAL, "model.json"), "w", encoding="utf8"), indent=1)

# ── The tiers, for every link ──
GOOD_AT, STRONG_AT = 0.4, 0.5                 # held out, random draws only (2026-12-23): Strong + Good = 48% of links, 67%
                                              # of them judged Real or Strong (all links: 41%), keeping 80% of those; votes
                                              # 3+ alone shows 61% at 53% and keeps 78%. Strong alone: 6% of links, 98%.
FLOOR = set("qft")                            # N - theology 2026-12-23: a link the notes mark as a quotation, prophecy or
                                              # type (stated in Scripture) is never below Good, whatever the blind judges saw
OUT_TIERS = os.path.join(DATA, "crossrefs-strength")

# ── The reading loop: book by book, every link in scope read once against the rubric ──
# David 2026-12-23: "i do like the direction, fortunately, it is a candle burned at both ends, so by the end most of the
# work would have been done in the earlier passes". A link is read once, from whichever book reaches it first.
REVIEW = os.path.join(DATA, "crossrefs-curated", "review")
# N - theology 2026-12-24: the readers' rule stays; a short named list is raised to at least clear when the tiers are
# fitted, each entry with its kind (t/f: a type or fulfilment a third passage of Scripture states, named in "third";
# w: a distinctive word or naming the readers missed; s: the same specific sin as a link already scored 2) and reason.
FLOORS = os.path.join(DATA, "crossrefs-curated", "floors.json")

def floors():
    if not os.path.exists(FLOORS): return set()
    return {(it["a"], it["b"]) for it in json.load(open(FLOORS, encoding="utf-8-sig"))["items"]}
SCOPE_VOTES = 5                               # read: every Strong or Clear link, and a left-out one with this many votes

def reviewed(skip=None):
    """(a, b) -> {score, why} from every reading so far; a second reader's audit is kept apart. skip: a book still
    being read, whose readings so far are left out (tiers <book>)."""
    out = {}
    if not os.path.isdir(REVIEW): return out
    for f in sorted(os.listdir(REVIEW)):
        if skip and f.startswith(fid(skip) + "-"): continue
        if f.endswith(".json") and "-audit" not in f:
            for it in json.load(open(os.path.join(REVIEW, f), encoding="utf-8-sig"))["items"]:
                out[(it["a"], it["b"])] = it
    return out

def score_rows(rows):
    import numpy as np
    m = json.load(open(os.path.join(EVAL, "model.json"), encoding="utf8"))
    X = np.array([features(r) for r in rows])
    p2, p3 = 1 / (1 + np.exp(-X @ np.array(m["good"]))), 1 / (1 + np.exp(-X @ np.array(m["strong"])))
    return [2 if x3 >= STRONG_AT else 1 if x2 >= GOOD_AT else 0 for x2, x3 in zip(p2, p3)]

def queue(work, book, size=300, audit=0.1, seed=11):
    """Write the next readings for a book to WORK/queue/: batches of SIZE, and an audit list (one in ten, read again
    by the reader of the other batch)."""
    import random
    name = NAMES.get(fid(book), book)
    rows = read_signals(work)
    done = reviewed()
    ts = score_rows(rows)
    todo = [r for r, t in zip(rows, ts) if (t or int(r["votes"]) >= SCOPE_VOTES) and (r["a"], r["b"]) not in done
            and name in (REF.match(r["a"]).group(1), REF.match(r["b"]).group(1))]
    qdir = os.path.join(work, "queue"); os.makedirs(qdir, exist_ok=True)
    for f in os.listdir(qdir):
        if f.startswith(fid(name) + "-"): os.remove(os.path.join(qdir, f))
    def item(r):
        it = {"a": r["a"], "b": r["b"], "a_text": passage(r["a"]), "b_text": passage(r["b"])}
        sw = shared_words(r["a"], r["b"])
        if sw: it["shared_original_words"] = sw
        return it
    rnd = random.Random(seed); rnd.shuffle(todo)
    batches = [todo[i:i + size] for i in range(0, len(todo), size)]
    for k, b in enumerate(batches, 1):
        json.dump({"book": name, "batch": k, "items": [item(r) for r in b]},
                  open(os.path.join(qdir, f"{fid(name)}-{k}.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    # The audit: one link in ten of batch k is read again, blind, by the reader of batch k+2 (wrapping). A reader takes
    # two batches (1-2, 3-4, ...), so k+2 is always someone else. A book of two batches gives each batch its own reader,
    # who reads the other's picks; a book of one batch has none.
    for f in os.listdir(qdir):
        if f.startswith(fid(name) + "-audit"): os.remove(os.path.join(qdir, f))
    n_audit = 0
    if len(batches) >= 2:
        for k, b in enumerate(batches, 1):
            picks = [r for r in b if rnd.random() < audit]
            to = 3 - k if len(batches) == 2 else (k + 1) % len(batches) + 1
            json.dump({"book": name, "note": "audit: read blind, a second time", "items": [item(r) for r in picks]},
                      open(os.path.join(qdir, f"{fid(name)}-audit-for-{to}.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
            n_audit += len(picks)
    print(f"queue {name}: {len(todo)} to read in {len(batches)} batch(es) of up to {size}; audit {n_audit}; "
          f"already read: {len(done)} -> {qdir}")

def report(work, book):
    """What the readings changed for a book: each read link's tier by the score alone against its tier after reading,
    and the audit (links read twice, blind) as the readers' agreement."""
    name = NAMES.get(fid(book), book)
    rows = read_signals(work); ts = score_rows(rows); done = reviewed()
    move = collections.Counter(); n = 0
    for r, t in zip(rows, ts):
        rv = done.get((r["a"], r["b"]))
        if not rv or name not in (REF.match(r["a"]).group(1), REF.match(r["b"]).group(1)): continue
        after = 2 if rv["score"] >= 3 else 1 if rv["score"] >= 2 else 0
        if after == 0 and FLOOR & set(r["kinds"]): after = 1
        move[(t, after)] += 1; n += 1
    label = ["left out", "Clear", "Strong"]
    print(f"{name}: {n} links read")
    for (a, b), c in sorted(move.items(), key=lambda x: (-x[0][0], -x[0][1])):
        print(f"  {label[a]:>8} -> {label[b]:<8} {c:5d}" + ("" if a == b else "  (moved)"))
    first = {}
    for f in sorted(os.listdir(REVIEW)):
        if f.startswith(fid(name) + "-audit"):
            for it in json.load(open(os.path.join(REVIEW, f), encoding="utf-8-sig"))["items"]:
                first[(it["a"], it["b"])] = it["score"]
    pairs = [(done[k]["score"], v) for k, v in first.items() if k in done]
    if pairs:
        same = sum(x == y for x, y in pairs); near = sum(abs(x - y) <= 1 for x, y in pairs)
        side = sum((x >= 2) == (y >= 2) for x, y in pairs)
        print(f"  audit: {len(pairs)} read twice; same score {same / len(pairs):.0%}, within one {near / len(pairs):.0%}, "
              f"same side of shown/left out {side / len(pairs):.0%}; weighted kappa {kappa([x for x, _ in pairs], [y for _, y in pairs]):.2f}")

def tiers(work, skip=None):
    import numpy as np
    m = json.load(open(os.path.join(EVAL, "model.json"), encoding="utf8"))
    b2, b3 = np.array(m["good"]), np.array(m["strong"])
    rows = read_signals(work)
    X = np.array([features(r) for r in rows])
    p2, p3 = 1 / (1 + np.exp(-X @ b2)), 1 / (1 + np.exp(-X @ b3))
    per = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
    count = collections.Counter()
    done = reviewed(skip)
    named = floors()
    for r, x2, x3 in zip(rows, p2, p3):
        t = 2 if x3 >= STRONG_AT else 1 if x2 >= GOOD_AT else 0
        rv = done.get((r["a"], r["b"]))
        if rv: t = 2 if rv["score"] >= 3 else 1 if rv["score"] >= 2 else 0; count["read"] += 1
        if t == 0 and FLOOR & set(r["kinds"]): t = 1
        if t == 0 and (r["a"], r["b"]) in named: t = 1; count["named"] += 1
        count[t] += 1
        if not t: continue
        a, b = parse(r["a"]), parse(r["b"])
        per[a[0]][a[1]][a[2]].append([show(b[:3] + (b[2],)), t])
        per[b[0]][b[1]][b[2]].append([show(a[:3] + (a[2],)), t])
    os.makedirs(OUT_TIERS, exist_ok=True)
    for f in os.listdir(OUT_TIERS):
        if f.endswith(".json"): os.remove(os.path.join(OUT_TIERS, f))
    size = 0
    for bid, chs in per.items():
        out = {str(c): {str(v): items for v, items in sorted(vs.items())} for c, vs in sorted(chs.items())}
        p = os.path.join(OUT_TIERS, bid + ".json")
        json.dump(out, open(p, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
        size += os.path.getsize(p)
    n = sum(count.values())
    read = count.pop("read", 0); raised = count.pop("named", 0); n = sum(count.values())
    print(f"tiers: Strong {count[2]} ({count[2] / n:.0%}), Good {count[1]} ({count[1] / n:.0%}), the rest {count[0]}; read {read}; raised by the named list {raised}; "
          f"{len(per)} books, {size / 1e6:.1f} MB -> {os.path.relpath(OUT_TIERS, ROOT)}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["signals", "sample", "evaluate", "tiers", "queue", "report"])
    ap.add_argument("book", nargs="?")
    ap.add_argument("--work", default=os.path.join(ROOT, "..", "kbs-xr-work"))
    a = ap.parse_args()
    if a.step == "signals": signals(os.path.abspath(a.work))
    if a.step == "sample": sample(os.path.abspath(a.work))
    if a.step == "evaluate": evaluate(os.path.abspath(a.work))
    if a.step == "tiers": tiers(os.path.abspath(a.work), a.book)   # tiers <book>: leave out a book still being read
    if a.step == "queue": queue(os.path.abspath(a.work), a.book)
    if a.step == "report": report(os.path.abspath(a.work), a.book)

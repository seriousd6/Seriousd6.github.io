"""Both sides of every cross-reference, and what kind of link it is, for the explorer (/biblepedia/crossrefs/<book>/).

    python -X utf8 scripts/crossrefs/build-ways.py

David 2026-12-23: "I'd like both sides of the cross reference available, and if we can reuse, what type of reference?
a prophecy? a fulfillment? a type? a direct callout?"

OpenBible's links (data/crossrefs/<book>.json) are stored on one side only for three in four of them, so a book's own
file misses most of the links pointing into it. This writes data/crossrefs-ways/<book>.json:

    {"in":    {ch: {v: [["Matthew 1:23", votes], ...]}},   links other books' files hold into this verse, not already
                                                            in this book's own file
     "kinds": {ch: {v: [["Matthew 1:23", "qf"], ...]}}}    the kind of a link, read from the site's own study notes:
                                                            q quotation, w same words, f prophecy and fulfilment,
                                                            t type, a allusion, h shared theme, p parallel account

The kinds come from data/ot-in-nt/quotations.json (fulfillment_type), data/echoes/<book>.json (type) and
data/parallels/<book>.json (type): AI-assisted notes, badged as such on the site. They are matched to a link by the
start verse of each side; a kinded pair OpenBible does not have becomes a link of its own in the explorer.
"""
import json, os, re, collections

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
XR = os.path.join(ROOT, "data", "crossrefs")
OUT = os.path.join(ROOT, "data", "crossrefs-ways")
ORDER = "qwftahp"

def fid(name): return re.sub(r"[^a-z0-9]", "", name.lower())
IDS = sorted(f[:-5] for f in os.listdir(XR) if f.endswith(".json"))
NAMES = {}                                    # file id -> the name OpenBible writes ("1 Chronicles", "Psalms")
REF = re.compile(r"^(.+?) (\d+):(\d+)(?:-(\d+))?$")
for b in IDS:
    for ch in json.load(open(os.path.join(XR, b + ".json"), encoding="utf8")).values():
        for items in ch.values():
            for it in items:
                m = REF.match(it[0])
                if m: NAMES.setdefault(fid(m.group(1)), m.group(1))
ABBR = {"gen": "genesis", "exod": "exodus", "lev": "leviticus", "deut": "deuteronomy", "2sam": "2samuel", "ps": "psalms",
        "isa": "isaiah", "jer": "jeremiah", "dan": "daniel", "hos": "hosea", "mic": "micah", "hab": "habakkuk",
        "zech": "zechariah", "mal": "malachi", "matt": "matthew", "rom": "romans", "gal": "galatians", "eph": "ephesians",
        "heb": "hebrews", "1pet": "1peter", "rev": "revelation", "psalm": "psalms", "song": "songofsolomon"}
def parse(ref):
    """'Isa 7:14' / 'Romans 5:6-8' -> (book id, ch, v, v2) or None; a chapter range keeps its first chapter."""
    m = re.match(r"^(.+?) (\d+):(\d+)(?:-(\d+)(?::(\d+))?)?", ref.strip())
    if not m: return None
    b = fid(m.group(1)); b = ABBR.get(b, b)
    if b not in NAMES: return None
    v = int(m.group(3)); v2 = int(m.group(4)) if m.group(4) and not m.group(5) else v
    return b, int(m.group(2)), v, max(v, v2)
def show(p): return f"{NAMES[p[0]]} {p[1]}:{p[2]}" + (f"-{p[3]}" if p[3] != p[2] else "")

# ── 1. The links each book's own file holds, by start verse on both sides ──
own = set()                                   # (book, ch, v, other book, other ch, other v)
links = []
for b in IDS:
    for ch, vs in json.load(open(os.path.join(XR, b + ".json"), encoding="utf8")).items():
        for v, items in vs.items():
            for it in items:
                p = parse(it[0])
                if not p: continue
                own.add((b, int(ch), int(v), p[0], p[1], p[2]))
                links.append((b, int(ch), int(v), p, int(it[1]) if len(it) > 1 else 0))
inn = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(dict)))
for b, ch, v, p, votes in links:
    if (p[0], p[1], p[2], b, ch, v) in own: continue     # the other book already lists it
    r = f"{NAMES[b]} {ch}:{v}"
    d = inn[p[0]][p[1]][p[2]]
    d[r] = max(d.get(r, 0), votes)

# ── 2. Kinds, both directions ──
kinds = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(dict)))
def kind(a, b, codes):
    if not a or not b or a[:3] == b[:3]: return
    for x, y in ((a, b), (b, a)):
        d = kinds[x[0]][x[1]][x[2]]
        r = show(y)
        k = next((k for k in d if parse(k)[:3] == y[:3]), r)   # one entry per other start verse, the widest range kept
        if k != r and y[3] > parse(k)[3]: d[r] = d.pop(k); k = r
        d[k] = "".join(c for c in ORDER if c in d.get(k, "") + codes)

# A quotation only where the entry shows one (its words "as it is written", or the Greek set beside the Old Testament);
# the later entries explain uses such as "according to the Scriptures" (1 Corinthians 15:3) and keep only f or t.
# Where an entry shows neither, the words decide: a quotation repeats a run of the Old Testament's words in the BSB (Luke
# 22:37 and Isaiah 53:12 share "was numbered with the transgressors"): 5 words in a row, two of them not small words.
# Shorter shared phrases ("on the third day", "stretches out the heavens") are not counted as quoting.
_BSB = {}
def words(p):
    if p[0] not in _BSB:
        f = os.path.join(ROOT, "data", "bible", "BSB", p[0] + ".json")
        _BSB[p[0]] = json.load(open(f, encoding="utf8"))["chapters"] if os.path.exists(f) else {}
    ch = _BSB[p[0]].get(str(p[1]), {})
    t = " ".join(re.sub(r"<[^>]+>", " ", str(ch.get(str(v), ""))) for v in range(p[2], min(p[3], p[2] + 11) + 1))
    return re.findall(r"[a-z]+", t.lower().replace("\u2019", "'"))
SMALL = set("a an and the of to in on for with by as at is was be he his him i you your my me we our us they them their "
            "it its that this who which will shall not no from all have has had so but or are were".split())
def quotes(a, b):
    wa, wb = words(a), words(b)
    grams = {tuple(wb[i:i + 5]) for i in range(len(wb) - 4)}
    return any(tuple(wa[i:i + 5]) in grams and sum(w not in SMALL for w in wa[i:i + 5]) >= 2 for i in range(len(wa) - 4))
QT = {"direct-predictive": "f", "typological": "t", "typological-predictive": "tf"}
for x in json.load(open(os.path.join(ROOT, "data", "ot-in-nt", "quotations.json"), encoding="utf8")):
    a, b = parse(x["nt_ref"]), parse(x["ot_ref"])
    q = "q" if x.get("quotation_marker") or x.get("nt_greek") or (a and b and quotes(a, b)) else ""
    if q or QT.get(x.get("fulfillment_type")): kind(parse(x["nt_ref"]), parse(x["ot_ref"]), q + QT.get(x.get("fulfillment_type"), ""))
EC = {"quote": "q", "fulfillment": "f", "type": "t", "allusion": "a", "theme": "h", "parallel": "p"}
PA = {"parallel": "p", "prophecy-source": "f", "fulfillment": "f", "quotation": "q", "quotation-source": "q",
      "allusion": "a", "allusion-source": "a"}
for folder, table, key in (("echoes", EC, "target"), ("parallels", PA, None)):
    for b in IDS:
        path = os.path.join(ROOT, "data", folder, b + ".json")
        if not os.path.exists(path): continue
        for ch, vs in json.load(open(path, encoding="utf8")).items():
            for v, items in vs.items():
                for it in items:
                    c = table.get(it.get("type"))
                    if not c: continue
                    here = (b, int(ch), int(v), int(it.get("end") or v))
                    for t in ([it.get(key)] if key else [r.get("passage") for r in it.get("refs", [])]):
                        if t: kind(here, parse(t), c)

# Kinds put right by hand after a read (N - theology): (book, ch, v) pairs, either order -> codes, "" to drop the kind.
FIX = {(("proverbs", 7, 22), ("isaiah", 53, 7)): "",   # the young man "as an ox to the slaughter" is no type of the Servant
       (("judges", 19, 25), ("isaiah", 53, 7)): "",     # no reader sets the concubine's abuse beside the Servant's silence
       (("isaiah", 11, 4), ("proverbs", 31, 9)): "h",   # "type" keeps its exact sense: these four are shared themes
       (("isaiah", 35, 5), ("proverbs", 31, 8)): "h",
       (("exodus", 3, 14), ("genesis", 32, 29)): "h",
       (("genesis", 24, 15), ("isaiah", 65, 24)): "h",
       (("genesis", 19, 2), ("judges", 19, 15)): "p",   # Sodom and Gibeah: the text draws the likeness (Hosea 9:9; 10:9)
       (("genesis", 19, 4), ("judges", 19, 22)): "p"}
for (x, y), codes in FIX.items():
    for a, b in ((x, y), (y, x)):
        d = kinds[a[0]][a[1]][a[2]]
        for r in [r for r in d if parse(r)[:3] == b]:
            if codes: d[r] = codes
            else: del d[r]

# Any other kinded pair that shares the words (the echoes call Acts 8:32-33 a fulfilment of Isaiah 53:7-8; it quotes it)
# is marked w, "same words": the test cannot tell a quotation from a shared saying ("like sheep without a shepherd"), so
# it does not say "quotation". Parallel accounts are left out: they tell the same events in the same words.
added_q = []
for b, cv in kinds.items():
    for c, vd in cv.items():
        for v, d in vd.items():
            for r, k in list(d.items()):
                if "q" in k or "w" in k or "p" in k: continue
                o = parse(r)
                if o and quotes((b, c, v, v), o):
                    d[r] = "".join(x for x in ORDER if x in k + "w"); added_q.append(f"{NAMES[b]} {c}:{v} ~ {r}")

# ── 3. Write ──
os.makedirs(OUT, exist_ok=True)
tot_in = tot_k = size = 0
for b in IDS:
    doc = {"in": {str(c): {str(v): sorted(([r, n] for r, n in d.items()), key=lambda x: -x[1]) for v, d in sorted(cv.items())}
                  for c, cv in sorted(inn[b].items())},
           "kinds": {str(c): {str(v): [[r, k] for r, k in d.items()] for v, d in sorted(cv.items())}
                     for c, cv in sorted(kinds[b].items())}}
    tot_in += sum(len(x) for cv in doc["in"].values() for x in cv.values())
    tot_k += sum(len(x) for cv in doc["kinds"].values() for x in cv.values())
    s = json.dumps(doc, ensure_ascii=False, separators=(",", ":"))
    size += len(s.encode("utf8"))
    open(os.path.join(OUT, b + ".json"), "w", encoding="utf8").write(s)
cnt = collections.Counter(c for b in kinds.values() for cv in b.values() for d in cv.values() for k in d.values() for c in k)
print(f"{len(IDS)} books: {tot_in} links in from other books, {tot_k} kinded (both sides), {size / 1e6:.1f} MB -> {OUT}")
print("kinds (both sides):", " ".join(f"{c}={cnt[c]}" for c in ORDER))
print(f"same words found: {len(added_q)} sides")
if os.environ.get("SHOW_Q"): print("\n".join(added_q))

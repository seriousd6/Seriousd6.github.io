"""Cards: a teaching drawing as a grid of cards, each with a small line drawing (a glyph), a title, the words of Scripture
it rests on, and a few labelled lines. Used for the teaching drawings (docs/plans/article-visualizations/teaching-drawings.md):
the I AM sayings, the signs in John, the armor of God, the Beatitudes and the like.

card(...) checks its quote against the BSB at its reference, and every "quoted words" (Book c:v) in a caption or a line is
checked the same way, so a card can never misquote the text it cites."""
import json, os, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ART = os.path.join(ROOT, "data", "biblepedia", "articles")
def has(a): return bool(a) and os.path.exists(f"{ART}/{a}.json")

FILES = {}   # book name as written in a reference -> BSB file name; filled by use()
_JS = open(os.path.join(ROOT, "assets", "js", "biblepedia-diagrams.js"), encoding="utf8").read()
_G = _JS[_JS.index("var GLYPH = {"):]
GLYPHS = set(re.findall(r"^\s+'?([a-z-]+)'?: '", _G[:_G.index("};")], re.M))   # the line drawings the renderer has

def use(books):
    """books: (name, file, article, kind) for all 66, from the build script's bookshelf."""
    FILES.clear()
    FILES.update({n: f for n, f, a, k in books})
    FILES.update({"Psalm": FILES["Psalms"], "Song of Solomon": FILES["Song of Songs"]})

_CACHE = {}
def _chapters(f):
    if f not in _CACHE:
        _CACHE[f] = json.load(open(os.path.join(ROOT, "data", "bible", "BSB", f + ".json"), encoding="utf8"))["chapters"]
    return _CACHE[f]

def _norm(t):
    t = t.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"').replace("\u2014", " ").replace("\u2013", " ")
    return re.sub(r"\s+", " ", re.sub(r"[\"'.,;:!?()]", "", t.lower())).strip()

_REF = re.compile(r"^((?:[1-3] )?[A-Z][A-Za-z ]*?) (\d+):(\d+)(?:-(\d+)(?::(\d+))?)?((?:, ?\d+(?:-\d+)?)*)$")
def verses(ref):
    """The BSB text of a reference such as "John 6:35", "John 10:7, 9", "Matthew 5:3-12" or "Luke 15:3-16:13"."""
    m = _REF.match(ref.strip())
    assert m, f"cannot read the reference {ref!r}"
    book, c, v, a, b, more = m.groups()
    assert book in FILES, f"{ref}: no book {book!r}"
    ch = _chapters(FILES[book])
    c, v = int(c), int(v)
    out = []
    if a and b:          # c:v-c2:v2
        c2, v2 = int(a), int(b)
    elif a:
        c2, v2 = c, int(a)
    else:
        c2, v2 = c, v
    for cc in range(c, c2 + 1):
        assert str(cc) in ch, f"{ref}: no chapter {cc}"
        lo = v if cc == c else 1
        hi = v2 if cc == c2 else max(map(int, ch[str(cc)]))
        for vv in range(lo, hi + 1):
            assert str(vv) in ch[str(cc)], f"{ref}: no verse {cc}:{vv}"
            out.append(ch[str(cc)][str(vv)])
    for part in re.findall(r"\d+(?:-\d+)?", more or ""):
        lo, _, hi = part.partition("-")
        for vv in range(int(lo), int(hi or lo) + 1):
            assert str(vv) in ch[str(c2)], f"{ref}: no verse {c2}:{vv}"
            out.append(ch[str(c2)][str(vv)])
    return " ".join(out)

def check_quote(q, ref, where=""):
    """Every piece of q (split at "...") must be in the BSB text of ref."""
    text = _norm(verses(ref))
    for piece in re.split(r"\.\.\.|\u2026", q):
        p = _norm(piece)
        assert not p or p in text, f"{where}: \"{piece.strip()}\" is not in the BSB at {ref}"

def check_quotes(text, where):
    """Every "quoted words" (Book c:v[, ...]) in a caption or line is checked against the BSB; a bracket that names
    no book (a creed, a catechism, a writer) is skipped."""
    for m in re.finditer(r'"([^"]+)"\s*\(([^)]*)\)', text or ""):
        refs = m.group(2)
        first = re.match(r"((?:[1-3] )?[A-Z][A-Za-z ]*?) (\d+:\d+(?:-\d+(?::\d+)?)?(?:, ?\d+(?:-\d+)?)*)", refs)
        if not first or first.group(1) not in FILES: continue
        check_quote(m.group(1), first.group(1) + " " + first.group(2), where)

def card(glyph, title, quote, ref, lines=(), a=None, tone=None, note=None, sub=None):
    """lines: (label, text[, ref]) rows under the quote. tone: one of the drawing's own tones, named in its legend."""
    assert glyph in GLYPHS, f"{title}: no glyph {glyph!r}"
    if quote: check_quote(quote, ref, title)
    for ln in lines:
        check_quotes(ln[1], title)
        if len(ln) > 2 and ln[2]:      # a "quote" with no (reference) of its own is checked at the line's reference
            for m in re.finditer(r'"([^"]+)"', ln[1]):
                if not re.match(r"\s*\(", ln[1][m.end():]):
                    check_quote(m.group(1), ln[2], f"{title}: {ln[0]}")
    if note: check_quotes(note, title)
    return {"g": glyph, "title": title, **({"sub": sub} if sub else {}), **({"q": quote} if quote else {}), **({"ref": ref} if ref else {}),
            **({"lines": [{"k": ln[0], "t": ln[1], **({"ref": ln[2]} if len(ln) > 2 and ln[2] else {})} for ln in lines]} if lines else {}),
            **({"a": a} if has(a) else {}), **({"tone": tone} if tone else {}), **({"note": note} if note else {})}

def cards(id, title, caption, groups, **kw):
    """groups: (label, sub, [card, ...]); a single unlabelled group may have label None. kw: refs, articles, first_on, members,
    views, links, legend (tone -> words), cols (cards a row on a wide screen, default 3)."""
    check_quotes(caption, id + " caption")
    for v in kw.get("views", []): check_quotes(v["text"], id + " view")
    return {"id": id, "kind": "cards", "title": title, "caption": caption,
            "groups": [{**({"label": g[0]} if g[0] else {}), **({"sub": g[1]} if g[1] else {}), "cards": g[2]} for g in groups], **kw}

# ── The teaching drawings, one file each in scripts/diagrams/teaching/ ──
# A file sets DIAGRAM (usually cards(...), or any kind the renderer draws), BLURB (one line for the browse page),
# ORDER (a number: where it sits in its period) and, if it is not a "Teaching pictures" one, PERIOD (another browse period).
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "teaching")
PERIOD = "Passages drawn"          # the default; PLACE puts most drawings in the browse period that fits them
PLACE = {
    "Jesus' life": ["i-am-sayings", "signs-in-john", "parables-of-jesus", "kingdom-parables-matthew-13", "miracles-of-jesus", "names-of-jesus",
                    "beatitudes", "sermon-on-the-mount", "lords-prayer", "three-temptations", "vine-and-branches", "sayings-from-the-cross"],
    "The gospel": ["salvation-pictures", "law-and-gospel", "romans-road", "two-ways", "two-adams"],
    "The Bible as a whole": ["bible-story-arc", "promise-thread", "law-prophets-psalms", "shadow-and-substance", "christ-in-every-book",
                             "bible-in-numbers", "translation-spectrum", "how-we-got-our-bible", "manuscript-families", "covenant-signs"],
    "Doctrine and the church": ["apostles-creed", "chalcedon-guard-rails", "attributes-of-god", "five-solas", "justification-views",
                                "atonement-views", "dort-and-remonstrance", "human-nature-views", "after-death-views", "scripture-and-tradition",
                                "church-government", "sacraments-count", "marks-of-the-church", "growing-in-holiness", "three-uses-of-the-law",
                                "faith-works-and-james", "catechism-shapes", "dispensational-and-covenant", "prophet-priest-and-king", "pictures-of-the-spirit", "pictures-of-the-church"],
    "The Christian life": ["topical-prayer", "body-of-christ", "means-of-growth", "prayers-in-the-bible", "great-commission", "one-another"],
}
NEW_PERIODS = ["The gospel", "Passages drawn", "The Christian life"]   # added to the browse page's "Across Scripture" section
_PLACE = {i: per for per, ids in PLACE.items() for i in ids}

def load(name, folder=None):
    path = os.path.join(folder or DIR, name + ".py")
    ns = {"card": card, "cards": cards, "check_quote": check_quote, "check_quotes": check_quotes, "verses": verses, "has": has}
    exec(compile(open(path, encoding="utf8").read(), path, "exec"), ns)
    d = ns["DIAGRAM"]
    assert d["id"] == name, f"{path}: the diagram inside is {d['id']}"
    assert isinstance(ns.get("BLURB"), str) and ns["BLURB"], f"{path}: no BLURB"
    assert isinstance(ns.get("ORDER"), (int, float)), f"{path}: no ORDER"
    for a in d.get("articles", []) + d.get("first_on", []):
        assert has(a), f"{path}: no article {a}"
    return d, ns["BLURB"], ns.get("PERIOD", _PLACE.get(name, PERIOD)), ns["ORDER"]

def files():
    return sorted(f[:-3] for f in os.listdir(DIR) if f.endswith(".py") and not f.startswith("_")) if os.path.isdir(DIR) else []

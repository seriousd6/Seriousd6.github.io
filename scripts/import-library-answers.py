"""Pass 4 of the Christian response layer: the answering works the critics of wave 4 still lacked.

    python -I scripts/import-library-answers.py fetch
    python -I scripts/import-library-answers.py build [ID ...]
    python -I scripts/import-library-answers.py list

  * Richard Watson, An Apology for Christianity, in letters to Edward Gibbon (1776): the reply to
    Gibbon's chapters XV-XVI, from the 1816 reprint (archive.org OCR, no long s), cut with the OCR
    helpers of scripts/import-library-missions-b.py.
  * John Henry Newman, An Essay in Aid of a Grammar of Assent (1870): Project Gutenberg #34022;
    chapter X answers Gibbon's five causes of the spread of Christianity.
  * Charles Hodge, Systematic Theology, vol. I (1872): CCEL ThML; the Introduction (on method,
    rationalism and the mystical theory of Schleiermacher) and Part I, Theology Proper (the
    theistic arguments, Hume's objections among them).

Every edition is pre-1931. The response files that cite them are data/library/responses/*.json
(scripts/build-christian-responses.py). Plan: docs/plans/library-quality-and-expansion.md §7.1, pass 4.
"""
import importlib.util
import os
import re
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "scratchpad", "library-sources")
UA = "library-import/1.0 (offline Bible study site)"


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "scripts", file))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


mi = _load("mi", "import-library-missions.py")
mb = _load("mb", "import-library-missions-b.py")
gut, ccel, isl = mi.gut, mi.ccel, mi.isl


def split_notes(wid, limit=15000, target=10000):
    """Sections over `limit` words -> parts of about `target`, each cut just before a paragraph so
    a paragraph's note asides stay with it; headed 'Head, part N'."""
    p = os.path.join(mi.LIB, "html", f"{wid}.html")
    secs = re.findall(r'<section data-heading="[^"]*">\n  <h2 class="lib-section__title">(.*?)</h2>\n(.*?)\n</section>',
                      open(p, encoding="utf-8").read(), re.S)
    out = []
    for h, body in secs:
        lines = [x.strip() for x in body.split("\n") if x.strip()]
        words = len(gut.plain(" ".join(lines)).split())
        if words <= limit:
            out.append(mi.section(h, lines)); continue
        k = round(words / target); goal = words / k
        parts, cur, n = [], [], 0
        for y in lines:
            if n >= goal and len(parts) < k - 1 and (y.startswith("<p") or y.startswith("<h3")):
                parts.append(cur); cur, n = [], 0
            cur.append(y); n += len(gut.plain(y).split())
        parts.append(cur)
        out += [mi.section(f"{gut.plain(h)}, part {i}", part) for i, part in enumerate(parts, 1)]
    return mi.write(wid, out)


# ── Watson, An Apology for Christianity (1776), 1816 reprint ──────────────────────────────────
WATSON_FN = "twoapologiesonef00watsiala.txt"
WATSON = [("Preface to the Edition of 1791", 148, 190), ("Letter I", 201, 832), ("Letter II", 832, 1453),
          ("Letter III", 1453, 1852), ("Letter IV", 1852, 2154), ("Letter V", 2154, 3152),
          ("Letter VI", 3152, 4940)]


def build_watson(wid):
    return mb.build(wid, WATSON_FN, WATSON, (148, 4940),
                    fixes=[(r"<p>without the imputation of vanity", "<p>I know not whether I may be allowed, without the imputation of vanity"),
                           (r"importance reThe celebrity", "importance requires. The celebrity"),
                           (r"hope,, that", "hope, that"), (r"(\w)\*(\w)", r"\1\2"),
                           (r"(?<=[a-z]) j(?=\s)", ";"), (r"\bpafissions\b", "passions"), (r"\bthehr\b", "their"),
                           (r"\bconctrned\b", "concerned"), (r"\btht notice\b", "the notice")])


# ── Paley, Natural Theology (1802), the twelfth edition (London: Faulder, 1809), Wellcome scan ─────────────────────────────────────
#    The library's earlier copy of this id held the wrong book (a German novel in translation);
#    this rebuilds it from Paley's own text, no editor's notes.
PALEY_FN = "b22036660.txt"
PALEY_HEADS = [
    (443, "State of the Argument"), (712, "State of the Argument Continued"),
    (1057, "Application of the Argument"), (2242, "Of the Succession of Plants and Animals"),
    (2468, "Application of the Argument Continued"), (3143, "The Argument Cumulative"),
    (3234, "Of the Mechanical and Immechanical Parts and Functions of Animals and Vegetables"),
    (3741, "Of Mechanical Arrangement in the Human Frame"), (4893, "Of the Muscles"),
    (5855, "Of the Vessels of Animal Bodies"), (7216, "Of the Animal Structure Regarded as a Mass"),
    (8194, "Comparative Anatomy"), (9342, "Peculiar Organizations"), (9755, "Prospective Contrivances"),
    (10095, "Relations"), (10635, "Compensation"), (11223, "The Relation of Animated Bodies to Inanimate Nature"),
    (11522, "Instincts"), (12300, "Of Insects"), (13336, "Of Plants"), (14218, "The Elements"),
    (14607, "Astronomy"), (15727, "Of the Personality of the Deity"),
    (17005, "Of the Natural Attributes of the Deity"), (17288, "The Unity of the Deity"),
    (17500, "The Goodness of the Deity"), (20589, "Conclusion"),
]
ROMAN = "I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV XXV XXVI XXVII".split()
PALEY = [(f"Chapter {ROMAN[i]}. {t}", a, (PALEY_HEADS[i + 1][0] if i + 1 < len(PALEY_HEADS) else 21098))
         for i, (a, t) in enumerate(PALEY_HEADS)]


PALEY_RAW = [(r"([a-z])_([a-z])", r"\1 \2"), (r"([\w.,;:])[\^*]+(?=\s|$)", r"\1"),
             (r"\s+[\\/]\s*$", ""), (r"^\s*[\\/]\s*$", "")]


PALEY_FIXES = [(r"<p>or THE mechanical and immechanical parts and ", "<p>"), (r"<p>[.\s]+(?=[A-Z])", "<p>"),
               (r"\b([a-z]+)- ([a-z]+)\b", r"\1\2"), (r"(\w)[■•«»♦✓®©]+", r"\1"), (r"\s[■•«»♦✓®©]+(?=\s)", ""),
               # slips in the passages the notes on Hume quote
               (r"\bany aing\b", "any thing"), (r"\bmanv\b", "many"), (r"combinations ot being", "combinations of being"),
               (r"lapse ol infinite", "lapse of infinite"), (r"\btlieie\b", "there"), (r"conjecture m any", "conjecture in any"),
               (r"no -such", "no such"), (r"different terms; tints:", "different terms; thus:"), (r"\bli (?=The same argument)", ""),
               (r"personality, for\. they", "personality, for they"), (r"require\.a centre", "require a centre"),
               (r"\s*Priestley’s Letters to a Philosophical Unbeliever, p\. 163,", ""), (r"finite,- and", "finite, and"),
               (r"In all die planets", "In all the planets"), (r"froma fixed", "from a fixed"), (r"firstsupposition", "first supposition"),
               (r"perfect, -in order", "perfect, in order")]


def build_paley(wid):
    """OCR slips mended in the raw lines first (the cleaners drop a word that carries a stray
    symbol: "watch_as", "it.^"). No footnote stripper: on these small pages it takes the text
    after each page break for a note. Paley has no sub-headings, so every h3 the helper finds is
    a misread running head, and goes."""
    def fix(raw):
        for a, b in PALEY_RAW:
            raw = [re.sub(a, b, l) for l in raw]
        return raw
    secs = mb.bb.ocr_book(PALEY_FN, mb.pol.parts_of(PALEY_FN, PALEY), fix=fix)
    secs = [mb.fix_heads(x, {}, drop=r".") for x in mb.pol.tidy(secs, [mb.JUNK])]
    for a, b in PALEY_FIXES:
        secs = [re.sub(a, b, x) for x in secs]
    return mb.bb.write_ocr(wid, mb.split_big(secs))


def build_newman(wid):
    """Gutenberg, then the long chapters split; Newman's closing Note (an h2 the builder passes
    over) gets its own sub-heading."""
    mi.build_gut(wid)
    p = os.path.join(mi.LIB, "html", f"{wid}.html")
    t = open(p, encoding="utf-8").read()
    t = t.replace("<p>1. On the first publication of this volume", "<h3>Note</h3>\n  <p>1. On the first publication of this volume", 1)
    open(p, "w", encoding="utf-8", newline="\n").write(t)
    return split_notes(wid)


GUT = {
    "newman-grammar-of-assent": dict(
        n=34022, sec=3, start=["Chapter I. Modes Of Holding"], stop=["Footnotes"],
        drop_heads=["Footnotes"], head=lambda s: gut.heading_case(" ".join(gut.plain(s).split()).rstrip(".")),
        edition="An Essay in Aid of a Grammar of Assent (London: Burns, Oates, 1870; the text of the "
                "1889 edition), both parts and Newman's closing Note",
        source="Project Gutenberg #34022"),
}

HODGE_PARTS = {"iii": "Introduction", "iv": "Part I"}

CCEL = {
    "hodge-systematic-theology-vol1": dict(
        src="hodge_theology1.xml", parts=[("iii", 2), ("iv", 2)],
        head=lambda i, a: f"{HODGE_PARTS[a['id'].split('.')[0]]}, {ccel.titled(i, a)}",
        edition="Systematic Theology, vol. I (New York: Scribner, 1872): the Introduction and Part I, "
                "Theology Proper; long chapters in parts", source="CCEL, Hodge, Systematic Theology, vol. 1"),
}

OTHER = {
    "watson-apology-for-christianity": dict(
        build=build_watson,
        edition="An Apology for Christianity, in a Series of Letters Addressed to Edward Gibbon "
                "(Cambridge, 1776), as reprinted in Two Apologies (London, 1816), with the preface of "
                "1791; the footnotes left out",
        source="archive.org OCR (twoapologiesonef00watsiala)"),
    "paley-natural-theology": dict(
        build=build_paley,
        edition="Natural Theology: or, Evidences of the Existence and Attributes of the Deity, "
                "Collected from the Appearances of Nature, twelfth edition (London: Faulder, 1809), all twenty-seven "
                "chapters; the footnotes and plates left out",
        source="archive.org OCR (b22036660, Wellcome Collection)"),
}

CATALOG = {
    "watson-apology-for-christianity": dict(
        abbrev="WatsXn", title="An Apology for Christianity, in Letters to Edward Gibbon", year=1776,
        type="apologetics", tradition="anglican", era="modern", author="Richard Watson",
        desc="The Cambridge professor's courteous reply to the fifteenth and sixteenth chapters of "
             "Gibbon's Decline and Fall: that the zeal, the hope of a future life, the miracles, the "
             "virtue and the discipline of the first Christians were not 'secondary causes' that "
             "explain the spread of the faith without God, and that Gibbon had made light of the "
             "persecutions. Gibbon thought it the most gentlemanly of his critics."),
    "newman-grammar-of-assent": dict(
        abbrev="NewGA", title="An Essay in Aid of a Grammar of Assent", year=1870, type="philosophy",
        tradition="roman-catholic", era="modern", author="John Henry Newman",
        desc="How a person comes to be certain of what cannot be proved by demonstration: notional "
             "and real assent, informal inference and the 'illative sense' by which converging "
             "probabilities become certitude; then belief in God through conscience, and the case for "
             "revealed religion, answering Gibbon's five 'secondary causes' of the rise of "
             "Christianity."),
    "hodge-systematic-theology-vol1": dict(
        abbrev="HodgeST1", title="Systematic Theology, Vol. I", year=1872, type="treatise",
        tradition="reformed", era="modern", author="Charles Hodge",
        desc="The Princeton theologian on method (theology as the science of the facts of "
             "Scripture), against rationalism, the mystical theory of Schleiermacher and the Roman "
             "rule of faith; then the knowledge of God, the theistic arguments with Hume's and Kant's "
             "objections, the anti-theistic systems, the attributes of God, the Trinity, the decrees, "
             "creation, providence and miracles."),
    "paley-natural-theology": dict(
        abbrev="PalNT", title="Natural Theology", year=1802, type="apologetics", tradition="anglican",
        era="modern", author="William Paley",
        desc="The classic design argument: a watch found on a heath proves a maker, and the eye, the "
             "joints, the instincts of animals and the frame of the heavens prove a designer the "
             "more. Paley then argues for the personality, unity and goodness of God and meets the "
             "objection from pain. Written after Hume's Dialogues, it answers them without naming "
             "them, and it was Darwin's chief target."),
}

BUILDERS = {"watson-apology-for-christianity": build_watson,
            "newman-grammar-of-assent": build_newman,
            "paley-natural-theology": build_paley,
            "hodge-systematic-theology-vol1": lambda w: (mi.build_ccel(w), split_notes(w))[1]}


def update_index(built):
    mi.CATALOG.update(CATALOG); mi.GUT.update(GUT); mi.CCEL.update(CCEL); mi.OTHER.update(OTHER)
    mi.update_index(built)


def fetch():
    want = {"gutenberg/pg34022.html": "https://www.gutenberg.org/cache/epub/34022/pg34022-images.html",
            "ccel/hodge_theology1.xml": "https://ccel.org/ccel/h/hodge/theology1.xml"}
    for rel, url in want.items():
        path = os.path.join(SRC, rel)
        if os.path.exists(path) and os.path.getsize(path) > 50_000:
            continue
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=300) as r:
            open(path, "wb").write(r.read())
        print("fetched", rel)
        time.sleep(2)
    print("archive.org: python -I scratchpad/ia_fetch.py twoapologiesonef00watsiala")


mi.GUT.update(GUT); mi.CCEL.update(CCEL)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "fetch":
        fetch()
    elif cmd == "list":
        for w in BUILDERS:
            print(w, "-", (GUT.get(w) or CCEL.get(w) or OTHER[w])["source"])
    elif cmd == "build":
        ids = sys.argv[2:] or list(BUILDERS)
        update_index({w: BUILDERS[w](w) for w in ids})
    else:
        sys.exit(__doc__)

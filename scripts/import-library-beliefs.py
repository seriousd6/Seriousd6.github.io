"""Wave 3 of the library expansion: other beliefs.

    python -I scripts/import-library-beliefs.py fetch
    python -I scripts/import-library-beliefs.py build [ID ...]
    python -I scripts/import-library-beliefs.py list

Batch A, the works with clean electronic texts:
  - CCEL ThML, through scripts/import-ccel-works.py: Clement's Exhortation to the Greeks,
    Lactantius' Divine Institutes and Deaths of the Persecutors, Athanasius Against the Heathen,
    Symmachus and Ambrose on the Altar of Victory, Hippolytus' Refutation of All Heresies,
    Augustine's Reply to Faustus, the Acts of Archelaus, Ephrem and Aphrahat, the Testaments of
    the Twelve Patriarchs, Josephus (Whiston), Philo (Yonge, selections), Edersheim's Life and
    Times of Jesus the Messiah, and The Way of a Pilgrim (French 1930).
  - Other clean texts are added by their own builders below.

Translators' introductions and prefaces are left out; the translators' notes are kept as
<aside class="lib-fn">. Works by Jews, pagans and Manichaeans carry their own tradition tags
(`jewish`, `classical`), and works before about AD 100 the era `ancient`; a polemic or a legendary text carries a `perspective` line (plan §5,
balance rule). Non-Christian scripture (the Avesta, the Sacred Books of the East, the Mishnah's
Sayings of the Fathers) is not imported here: it goes to the NOMAD box only (plan §7.2).

Plan: docs/plans/library-quality-and-expansion.md §5, wave 3. Every edition is pre-1931.
"""
import importlib.util
import json
import os
import re
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "data", "library")
SRC = os.path.join(ROOT, "scratchpad", "library-sources")
S = re.S
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "scripts", file))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


ccel = _load("ccel", "import-ccel-works.py")
isl = _load("isl", "import-library-islam.py")
gut, ws, hist = isl.gut, isl.ws, isl.hist
inline, heading_case, plain, esc = gut.inline, gut.heading_case, gut.plain, gut.esc
roman, titled, section, write = ccel.roman, ccel.titled, isl.section, isl.write
unroman = ccel.imp.unroman


# ── helpers on a built file ──────────────────────────────────────────────────────────────────
def html_path(wid):
    return os.path.join(LIB, "html", f"{wid}.html")


def edit(wid, fn):
    p = html_path(wid)
    s = open(p, encoding="utf-8").read()
    open(p, "w", encoding="utf-8", newline="\n").write(fn(s))


def drop_title_pages(s):
    """A sub-division titled 'Title Page' (the translator's name, a contents list) is dropped
    with everything under it, up to the next heading."""
    return re.sub(r"\n  <h3>Title Page</h3>(?:\n  (?!<h[234]>|<aside)[^\n]*)*", "", s)


def rename_groups(word):
    """A grouped section is named from the chapter numbers of its first and last <h3> (CCEL's own
    numbering can skip, as the Acts of Archelaus does at VII): 'Chapters 1–13'."""
    def num(h):
        m = re.search(r"\b([IVXLC]+|\d+)\b", h)
        return "" if not m else (m.group(1) if m.group(1).isdigit() else str(unroman(m.group(1))))

    def fix(m):
        h3 = re.findall(r"<h3>(.*?)</h3>", m.group(0))
        a, b = (num(h3[0]), num(h3[-1])) if h3 else ("", "")
        if not a:
            return m.group(0)
        t = f"{word} {a}–{b}" if a != b else f"{word[:-1]} {a}"
        return re.sub(r'(data-heading="|lib-section__title">)§§ [^"<]*', rf"\g<1>{t}", m.group(0))
    return lambda s: re.sub(r"<section .*?</section>", fix, s, flags=S)


def generic_tidy(s):
    """Every CCEL work: dashes in headings, '--' for a dash, and the translator's credit line."""
    s = dash_titles(s)
    s = re.sub(r"(<h[234]>[^<]*?)\s*:?--\s*", r"\1: ", s)
    s = re.sub(r"\n  <p>\[?Translated by [^<]{0,80}\]?</p>", "", s)
    s = re.sub(r"\n  <p>Book [IVXL]+\.</p>", "", s)
    s = re.sub(r"\n  <p>Contents\.?</p>", "", s)
    # the chapter's summary printed again under its own heading: '§1. <em>Introduction:—…</em>'
    s = re.sub(r"(<h3>[^\n]*</h3>)\n  <p>§\s?\d+\.\s*<em>[^\n]*?</em>\.?</p>", r"\1", s)
    s = re.sub(r"<h3>Chap\. ([IVXLC]+)\b\.?", r"<h3>Chapter \1", s)
    return s


def drop_first_para(pattern):
    """A title line printed as the first paragraph of a section ('Against the Heathen.')."""
    return lambda s: re.sub(r'(<h2 class="lib-section__title">.*?</h2>(?:\n  <h3>.*?</h3>)?)\n  <p>'
                            + pattern + r"</p>", r"\1", s)


def aphrahat_tidy(s):
    """'<p>Demonstration I.—Of Faith.</p>' under the section heading becomes the heading."""
    def fix(m):
        num, title = m.group(2), m.group(3).strip().rstrip(".")
        h = esc(f"Demonstration {num} — {title}")
        return f'<section data-heading="{h}">\n  <h2 class="lib-section__title">{h}</h2>'
    return re.sub(r'<section data-heading="[^"]*">\n  <h2 class="lib-section__title">(.*?)</h2>\n  '
                  r'<p>(?:<em>)?Demonstration ([IVXL]+)\.(?:</em>)?\s*[—–-]+\s*(.*?)</p>', fix, s)


def josephus_tidy(s):
    s = re.sub(r"<h3>CHAPTER (\d+)\.?</h3>", r"<h3>Chapter \1</h3>", s)
    s = re.sub(r"<p>I ([A-Z])([A-Z]+)\b", lambda m: "<p>I " + m.group(1).lower() + m.group(2).lower(), s)
    # 'THOSE who undertake' → 'Those who undertake' at a paragraph's start (after its number)
    return re.sub(r"(<p>(?:\d+\.\s*(?:<sup>.*?</sup>\s*)?)?)([A-Z])([A-Z]+)\b(?![.,]? [A-Z]{2})",
                  lambda m: m.group(1) + m.group(2) + m.group(3).lower(), s)


def edersheim_tidy(s):
    def fix(m):
        t = m.group(2)
        t = re.sub(r"^(Book [IVX]+, )?(Chapter|APPENDIX) ([IVXL]+)\. (['‘]?)(\w)",
                   lambda k: f"{k.group(1) or ''}{'Appendix' if k.group(2) == 'APPENDIX' else 'Chapter'} "
                             f"{k.group(3)}. {k.group(4)}{k.group(5).upper()}", t)
        t = re.sub(r"( — ['‘]?)(\w)", lambda k: k.group(1) + k.group(2).upper(), t)
        return m.group(1) + t + m.group(3)
    return re.sub(r'(<h2 class="lib-section__title">|data-heading=")(.*?)(</h2>|")', fix, s)


def dash_titles(s):
    """'Chapter I.—Exhortation' → 'Chapter I — Exhortation' in headings."""
    def fix(m):
        t = re.sub(r"\.\s*[—–]+\s*|\s*—\s*", " — ", m.group(2), count=1)
        t = re.sub(r"(--|-) ?", " — ", t, count=1) if " — " not in t and re.search(r"\.--|\. - ", t) else t
        return m.group(1) + t + m.group(3)
    return re.sub(r'(<h[23][^>]*>|data-heading=")(.*?)(</h[23]>|")', fix, s)


def chap_numbers(s):
    """'Chap. I' → 'Chapter I'."""
    return re.sub(r"<h3>Chap\. ([IVXLC]+)\.?</h3>", r"<h3>Chapter \1</h3>", s)


def leads(wid, texts):
    """Put an italic summary under each section heading, in order (NPNF gives Augustine's
    books against Faustus only as long descriptive titles)."""
    it = iter(texts)

    def add(m):
        t = next(it, "")
        return m.group(0) + (f"\n  <p><em>{esc(t)}</em></p>" if t else "")
    edit(wid, lambda s: re.sub(r'<h2 class="lib-section__title">.*?</h2>', add, s))


def ccel_titles(src, parent, level, skip=()):
    xml = open(os.path.join(ccel.CACHE, src), encoding="utf-8").read()
    return [a.get("title", "").strip() for a in ccel.children(xml, parent, level)
            if not any(a.get("title", "").strip().startswith(k) for k in skip)]


def sentence_case_head(t):
    """'CHAPTER I. THE JEWISH WORLD - THE DISPERSION' → 'Chapter I. The Jewish World — The Dispersion'."""
    t = re.sub(r"\s+", " ", t).strip().rstrip(".")
    if t.upper() == t:
        t = ccel.imp.title_case(t)
    t = re.sub(r"\s+-+\s+", " — ", t)
    return re.sub(r"\b(Ii|Iii|Iv|Vi|Vii|Viii|Ix|Xi|Xii|Xiii|Xiv|Xv|Xvi|Xvii|Xviii|Xix|Xx)\b",
                  lambda m: m.group(1).upper(), t)


# ── CCEL ─────────────────────────────────────────────────────────────────────────────────────
CCEL_SRC = {f: f"https://ccel.org/ccel/{p}.xml" for f, p in {
    "schaff_anf02.xml": "s/schaff/anf02", "schaff_anf05.xml": "s/schaff/anf05",
    "schaff_anf06.xml": "s/schaff/anf06", "schaff_anf07.xml": "s/schaff/anf07",
    "schaff_anf08.xml": "s/schaff/anf08", "schaff_npnf104.xml": "s/schaff/npnf104",
    "schaff_npnf204.xml": "s/schaff/npnf204", "schaff_npnf210.xml": "s/schaff/npnf210",
    "schaff_npnf213.xml": "s/schaff/npnf213", "edersheim_lifetimes.xml": "e/edersheim/lifetimes",
    "josephus_complete.xml": "j/josephus/complete", "philo_works.xml": "philo/works",
    "philip_allan_pilgrim.xml": "philip_allan/pilgrim",
}.items()}

PHILO = [("iii.i", "On the Creation of the World"), ("iii.xxv", "On the Life of Moses, Book I"),
         ("iii.xxvi", "On the Life of Moses, Book II"), ("iii.xxvii", "On the Decalogue"),
         ("iii.xxxiv", "Every Good Man Is Free"), ("iii.xxxv", "On the Contemplative Life"),
         ("iii.xxxvii", "Against Flaccus"), ("iii.xli", "On the Embassy to Gaius")]


# Gwynn's selection keeps Aphrahat's own numbers only on the first; these are the others'.
APHRAHAT = {"Of Wars": "V", "Of Monks": "VI", "Of the Resurrection of the Dead": "VIII",
            "Of Pastors": "X", "Of Christ the Son of God": "XVII", "Of Persecution": "XXI",
            "Of Death and the Latter Times": "XXII"}


def ephrem_head(i, a):
    return re.sub(r"^Ephraim Syrus:\W*", "", titled(i, a)).strip()


def edersheim_head(i, a):
    return sentence_case_head(titled(i, a))


def josephus_head(i, a):
    t = titled(i, a)
    t = re.sub(r"(?i)^(Antiquities of the Jews|The Wars of the Jews)\s*-+\s*", "", t).strip()
    if t == "BOOK 1" or t == "Flavius Josephus Against Apion":
        return f"Against Apion, Book {'I' if t == 'BOOK 1' else 'II'}"
    if t == "Life Of Flavius Josephus":
        return "The Life of Flavius Josephus"
    return t


CC = {
    "clement-exhortation-to-greeks": dict(
        src="schaff_anf02.xml", parts=("vi.ii", 3), head=titled, tidy=[dash_titles],
        edition="Tr. William Wilson (ANF II, 1885), all twelve chapters",
        source="CCEL, Schaff, Ante-Nicene Fathers II"),
    "lactantius-divine-institutes": dict(
        src="schaff_anf07.xml", parts=("iii.ii", 3), head=titled,
        edition="Tr. William Fletcher (ANF VII, 1886), all seven books and the Epitome",
        source="CCEL, Schaff, Ante-Nicene Fathers VII"),
    "lactantius-deaths-of-persecutors": dict(
        src="schaff_anf07.xml", parts=("iii.v", 3), head=titled, group=13,
        tidy=[rename_groups("Chapters"), chap_numbers],
        edition="Tr. William Fletcher (ANF VII, 1886), all fifty-two chapters",
        source="CCEL, Schaff, Ante-Nicene Fathers VII"),
    "athanasius-against-heathen": dict(
        src="schaff_npnf204.xml", parts=[("vi.ii.i", 4), ("vi.ii.ii", 4), ("vi.ii.iii", 4)],
        head=lambda i, a: f"§ {i} — " + titled(i, a), group=8,
        tidy=[drop_first_para(r"Against the Heathen\.")],
        edition="Tr. Archibald Robertson (NPNF II.4, 1892), complete",
        source="CCEL, Schaff, Nicene and Post-Nicene Fathers II.4"),
    "symmachus-ambrose-altar-of-victory": dict(
        src="schaff_npnf210.xml", parts=["v.ii", "v.iii", "v.iv"], head=titled,
        edition="Tr. H. de Romestin (NPNF II.10, 1896): Ambrose's Letter XVII, the Memorial of "
                "Symmachus, and Ambrose's reply, Letter XVIII; the editor's summaries kept",
        source="CCEL, Schaff, Nicene and Post-Nicene Fathers II.10"),
    "hippolytus-refutation": dict(
        src="schaff_anf05.xml", parts=("iii.iii", 3), skip=["Elucidations", "General Note"],
        head=titled,
        edition="Tr. J. H. MacMahon (ANF V, 1886), Books I and IV–X (Books II and III are lost); "
                "the American editor's elucidations left out",
        source="CCEL, Schaff, Ante-Nicene Fathers V"),
    "augustine-reply-to-faustus": dict(
        src="schaff_npnf104.xml", parts=("iv.ix", 3), skip=["Title Page", "Preface"],
        head=lambda i, a: f"Book {roman(i)}", lead=("iv.ix", 3, ["Title Page", "Preface"]),
        edition="Tr. Richard Stothert (NPNF I.4, 1887), all thirty-three books",
        source="CCEL, Schaff, Nicene and Post-Nicene Fathers I.4"),
    "acts-of-archelaus": dict(
        src="schaff_anf06.xml", parts=[("vii.iii", 3), "vii.iv"], head=titled, group=9,
        tidy=[rename_groups("Chapters")],
        edition="Tr. S. D. F. Salmond (ANF VI, 1886), the Acts of the Disputation and the fragment "
                "of the same disputation",
        source="CCEL, Schaff, Ante-Nicene Fathers VI"),
    "ephrem-hymns-homilies": dict(
        src="schaff_npnf213.xml", parts=["iii.iv", "iii.v", "iii.vi", "iii.vii", "iii.viii"],
        head=ephrem_head, tidy=[drop_title_pages], textType="selections",
        edition="Tr. J. T. Sarsfield Stopford, A. Edward Johnston and J. B. Morris (NPNF II.13, "
                "1898): the Nisibene Hymns, the hymns on the Nativity and the Epiphany, the Pearl, "
                "and three homilies",
        source="CCEL, Schaff, Nicene and Post-Nicene Fathers II.13"),
    "aphrahat-demonstrations": dict(
        src="schaff_npnf213.xml", parts=("iii.ix", 3), skip=["Title Page"],
        head=lambda i, a: (f"Demonstration {APHRAHAT[titled(i, a)]} — " if titled(i, a) in APHRAHAT else "")
        + titled(i, a),
        tidy=[drop_first_para(r"The .Demonstrations. of Aphrahat\."), aphrahat_tidy],
        textType="selections",
        edition="Tr. John Gwynn (NPNF II.13, 1898): the inquirer's letter and eight of the twenty-"
                "three Demonstrations",
        source="CCEL, Schaff, Nicene and Post-Nicene Fathers II.13"),
    "testaments-twelve-patriarchs": dict(
        src="schaff_anf08.xml", parts=("iii", 2),
        skip=["Title Page", "Introductory Notice", "Note by the American Editor"], head=titled,
        edition="Tr. Robert Sinker (ANF VIII, 1886), all twelve testaments",
        source="CCEL, Schaff, Ante-Nicene Fathers VIII"),
    "josephus-antiquities": dict(
        src="josephus_complete.xml", tidy=[josephus_tidy], parts=("ii", 2), head=josephus_head,
        drop=["Antiquities of the Jews"],
        edition="Tr. William Whiston (1737), the preface and all twenty books",
        source="CCEL, The Works of Flavius Josephus"),
    "josephus-jewish-war": dict(
        src="josephus_complete.xml", tidy=[josephus_tidy], parts=("iii", 2), head=josephus_head,
        drop=["The Wars of the Jews"],
        edition="Tr. William Whiston (1737), the preface and all seven books",
        source="CCEL, The Works of Flavius Josephus"),
    "josephus-life-against-apion": dict(
        src="josephus_complete.xml", tidy=[josephus_tidy], parts=["i", ("iv", 2)], head=josephus_head,
        drop=["Flavius Josephus Against Apion"],
        edition="Tr. William Whiston (1737): the Life and both books Against Apion",
        source="CCEL, The Works of Flavius Josephus"),
    "philo-selected-works": dict(
        src="philo_works.xml", parts=[d for d, _ in PHILO],
        head=lambda i, a: PHILO[i - 1][1], textType="selections",
        edition="Tr. C. D. Yonge (Bohn, 1854–55): eight treatises — On the Creation, the Life of "
                "Moses, the Decalogue, Every Good Man Is Free, the Contemplative Life, Against "
                "Flaccus and the Embassy to Gaius",
        source="CCEL, The Works of Philo"),
    "edersheim-life-times-jesus": dict(
        src="edersheim_lifetimes.xml",
        parts=[("vi", 2), ("vii", 2), ("viii", 2), ("ix", 2), ("x", 2), ("xi", 2)],
        head=edersheim_head, prefix_book=True, tidy=[edersheim_tidy],
        edition="Edersheim's text (8th ed., Longmans, 1896), all five books and the appendices "
                "(VI, a table of the Maccabees and Herods, left out); the prefaces, lists of authorities and indexes left out",
        source="CCEL, Edersheim, The Life and Times of Jesus the Messiah"),
    "way-of-a-pilgrim": dict(
        src="philip_allan_pilgrim.xml", parts=("iv", 2),
        head=lambda i, a: ["The First Narrative", "The Second Narrative", "The Third Narrative",
                           "The Fourth Narrative"][i - 1],
        edition="Tr. R. M. French (Philip Allan, 1930), the four narratives; the translator's "
                "introduction left out",
        source="CCEL, The Way of a Pilgrim"),
}

EDERSHEIM_BOOKS = {"vi": "Book I", "vii": "Book II", "viii": "Book III", "ix": "Book IV",
                   "x": "Book V", "xi": "Appendices"}


def build_ccel(wid):
    cfg = dict(CC[wid])
    if cfg.get("prefix_book"):                   # Edersheim: 'Book II, Chapter V. Title'
        xml = open(os.path.join(ccel.CACHE, cfg["src"]), encoding="utf-8").read()
        owner = {}
        for parent, lvl in cfg["parts"]:
            for a in ccel.children(xml, parent, lvl):
                owner[a["id"]] = EDERSHEIM_BOOKS[parent]
        base = cfg["head"]
        cfg["head"] = lambda i, a: (f"{owner[a['id']]}, " if owner[a["id"]] != "Appendices" else "") + base(i, a)
    ccel.WORKS[wid] = cfg
    n = ccel.build(wid)
    for fn in cfg.get("tidy", []) + [generic_tidy]:
        edit(wid, fn)
    if cfg.get("lead"):
        parent, lvl, skip = cfg["lead"]
        leads(wid, ccel_titles(cfg["src"], parent, lvl, skip))
    return n


# ── tertullian.org (Roger Pearse's Additional Texts) ────────────────────────────────────────
TERT = os.path.join(SRC, "tertullian")


def tert_page(fn, start, chapter=None, titles=None):
    """One tertullian.org page → (blocks, asides). The text runs from the regex `start` to the
    notes list ('<p><A NAME="#1"></A>1.&nbsp; …'); page markers ('|321') are dropped; note calls
    become markers. `chapter` matches a paragraph that is only a chapter number ('CHAPTER IV'),
    which becomes an <h3>, titled from `titles` (roman numeral → title) where given."""
    s = isl.read_any(os.path.join(TERT, fn))
    notes = {}
    for m in re.finditer(r'<p[^>]*>\s*<A NAME="#?(\d+)"></A>\s*\d+\.(?:&nbsp;|\s)*(?:<sup>\d+</sup>)?\s*(.*?)</p>',
                         s, S | re.I):
        notes[m.group(1)] = m.group(2).strip()
    a = re.search(start, s, S | re.I).end()
    ends = [m.start() for k in notes for m in [re.compile(f'<A NAME="#?{k}">', re.I).search(s, a)] if m]
    ends = [e for e in ends if e > 0]
    b = min(ends) if ends else s.find("<hr", a)
    body = s[a:b]
    body = re.sub(r'<A NAME="p\d+">\s*<SPAN CLASS=pb>\|\d+</SPAN>\s*</A>|<SPAN CLASS=pb>\|\d+</SPAN>', " ", body, flags=re.I)
    body = re.sub(r'<A HREF="#(\d+)">\s*<SUP>(?:<b>)?\d+(?:</b>)?</SUP>\s*</A>',
                  lambda m: f"\x03{m.group(1)}\x04" if m.group(1) in notes else "", body, flags=re.I)
    body = re.sub(r"<table\b.*?</table>", "", body, flags=S | re.I)      # a book's contents list
    blocks, used = [], []

    def marks(h):
        def rep(m):
            used.append(m.group(1))
            return f'<sup><span class="lib-fn__marker">{m.group(1)}</span></sup>'
        return re.sub(r"\x03(\d+)\x04", rep, h)
    inq = False
    for m in re.finditer(r"<(/?)blockquote\b[^>]*>|<(h[1-6])[^>]*>(.*?)</\2>|<p([^>]*)>(.*?)</p>", body, S | re.I):
        if m.group(0)[:11].lower().startswith("<blockquote") or m.group(0).lower().startswith("</blockquote"):
            inq = not m.group(1)
            continue
        if m.group(2):
            t = re.sub(r"\s+", " ", plain(re.sub(r"\x03\d+\x04", "", inline(m.group(3))))).strip()
            if t:
                blocks.append(f"<h3>{esc(heading_case(t) if t.isupper() else t)}</h3>")
            continue
        x = re.sub(r"\s+", " ", inline(m.group(5))).strip()
        t = plain(re.sub(r"\x03\d+\x04", "", x)).strip()
        if not t or re.fullmatch(r"[-–—_*.\s]+", t):
            continue
        if chapter and re.fullmatch(chapter, t, re.I):
            num = re.search(r"([IVXLC]+)\.?\s*$", t).group(1)
            title = (titles or {}).get(num)
            blocks.append(f"<h3>Chapter {num}{' — ' + esc(title) if title else ''}</h3>")
            continue
        x = re.sub(r"-{3,}", "—", x)
        blocks.append(f'<blockquote class="lib-quote"><p>{marks(x)}</p></blockquote>' if inq else f"<p>{marks(x)}</p>")
    asides = [f'<aside class="lib-fn"><p><sup>{k}</sup> {inline(notes[k])}</p></aside>' for k in dict.fromkeys(used)]
    return blocks, asides


def pe_titles(fn):
    """Book contents table: 'IV. Our adoption of belief…' → {'IV': 'Our adoption of belief…'}."""
    s = isl.read_any(os.path.join(TERT, fn))
    m = re.search(r"<table\b.*?</table>", s, S | re.I)
    out = {}
    for td in re.findall(r'<td valign="top">(.*?)</td>', m.group(0) if m else "", S | re.I):
        t = re.sub(r"\s+", " ", plain(inline(td))).strip()
        k = re.match(r"([IVXLC]+)\.\s+(.*)", t)
        if k:
            out[k.group(1)] = k.group(2).rstrip(".")
    return out


PE_BOOKS = ["Of the pagan theologies, and why Christians left them", "The myths of the Phoenicians, Egyptians and Greeks",
            "The physical theology of the Greeks", "The oracles", "The oracles and the daemons",
            "Fate and free will", "The Hebrews", "The Law of Moses", "Pagan witnesses to the Hebrews",
            "The Greeks borrowed from the Hebrews", "Plato and Moses", "Plato and the Scriptures",
            "Plato and Moses compared", "The disagreements of the philosophers", "The Peripatetics, Stoics and others"]


def build_eusebius_pe(wid):
    out = []
    for n in range(1, 16):
        fn = f"eusebius_pe_{n:02d}_book{n}.htm"
        blocks, asides = tert_page(fn, r"<H1[^>]*>\s*BOOK\s+[IVXL]+\s*</H1>", r"CHAPTER\s+[IVXLC]+\.?", pe_titles(fn))
        blocks = ["<h3>Preface</h3>" if b in ("<p>PREFACE</p>", "<p>Preface</p>") else b
                  for b in blocks if b != "<p>CONTENTS</p>"]
        out.append(section(f"Book {roman(n)}", blocks + asides))
    n = write(wid, out)
    edit(wid, josephus_tidy)                     # 'SUCH were the opinions' → 'Such were'
    return n


def build_julian(wid):
    blocks, asides = tert_page("julian_apostate_galileans_1_text.htm", r"<h1[^>]*>.*?</h1>")
    blocks = [b for b in blocks if not b.startswith("<p>[Translated by") and b != "<h3>Book I</h3>"]
    k = next(i for i, b in enumerate(blocks) if b.startswith("<h3>Fragments from Other Sources"))

    def notes_for(bl):
        ids = re.findall(r'lib-fn__marker">(\d+)<', "".join(bl))
        return [x for x in asides if re.match(r'<aside class="lib-fn"><p><sup>(\d+)</sup>', x).group(1) in ids]
    return write(wid, [section("Book I", blocks[:k] + notes_for(blocks[:k])),
                       section("Fragments from Other Sources", blocks[k + 1:] + notes_for(blocks[k + 1:]))])


# ── Project Gutenberg: Plato (Jowett) ───────────────────────────────────────────────────────
PLATO = [(1656, "APOLOGY", "The Apology of Socrates"), (1658, "PHAEDO", "Phaedo"),
         (1572, "TIMAEUS.", "Timaeus")]


def build_plato(wid):
    """Each dialogue from its own heading to the Gutenberg licence; Jowett's introductions and
    analyses are left out. Speakers' names ('PHAEDO:') are set in bold."""
    out = []
    for n, head, title in PLATO:
        s = open(os.path.join(gut.CACHE, f"pg{n}.html"), encoding="utf-8").read()
        a = re.search(r"<h2[^>]*>\s*(?:<a [^>]*></a>)?\s*" + re.escape(head) + r"\s*</h2>", s).end()
        b = s.find('id="pg-footer-heading"', a)
        b = s.rfind("<h2", a, b)
        blocks = []
        for m in re.finditer(r"<p\b[^>]*>(.*?)</p>", s[a:b], S):
            x = re.sub(r"\s+", " ", inline(m.group(1))).strip()
            if not plain(x).strip():
                continue
            x = re.sub(r"^([A-Z][A-Z ]+[A-Z]):", r"<strong>\1:</strong>", x)
            x = re.sub(r"^(PERSONS OF THE DIALOGUE|SCENE|PLACE OF THE NARRATION):",
                       lambda k: f"<strong>{k.group(1).capitalize()}:</strong>", x.replace("<strong>", "").replace("</strong>", "")) \
                if re.match(r"^(<strong>)?(PERSONS OF THE DIALOGUE|SCENE|PLACE OF THE NARRATION):", x) else x
            blocks.append(f"<p>{x}</p>")
        out.append(section(title, blocks))
    return write(wid, out)


# ── Khomiakov, The Church Is One (Birkbeck 1895) ────────────────────────────────────────────
def build_khomiakov(wid):
    """Eleven numbered sections. A long section title ('The Church—Her visible manifestation—
    Baptism—…') is cut at its first dash for the heading; the whole stays as an italic summary."""
    s = isl.read_any(os.path.join(SRC, "misc", "khomiakov_uo.htm"))
    notes = {m.group(1): re.sub(r"\s+", " ", inline(m.group(2))).strip()
             for m in re.finditer(r"<LI id=foot(\d+)>(.*?)(?=<LI|</LI>|</OL>)", s, S | re.I)}
    s = re.sub(r'<SUP>\s*<A [^>]*#foot(\d+)">\s*\d+\s*</A>\s*</SUP>|<A [^>]*#foot(\d+)">\s*<SUP>\s*\d+\s*</SUP>\s*</A>',
               lambda m: f"\x03{m.group(1) or m.group(2)}\x04", s, flags=re.I)
    s = s[:s.find("<H2>Footnotes")]
    parts = re.split(r"<H2>\W*(\d+)\.\s*(.*?)</H2>", s, flags=S)
    out = []
    for k in range(1, len(parts), 3):
        num, title, body = parts[k], re.sub(r"\s+", " ", inline(parts[k + 1])).strip(), parts[k + 2]
        segs = re.split(r"\s*[—–]\s*", title)
        short = segs[0] if len(segs[0].split()) > 2 or len(segs) == 1 else f"{segs[0]}: {segs[1][0].lower()}{segs[1][1:]}"
        blocks, used, inq = [], [], False
        if short != title:
            blocks.append(f"<p><em>{title}</em></p>")
        for m in re.finditer(r"<(/?)BLOCKQUOTE>|<P\b[^>]*>(.*?)(?=<P\b|</P>|<BLOCKQUOTE|</BLOCKQUOTE|$)", body, S | re.I):
            if m.group(0).upper().startswith(("<BLOCKQUOTE", "</BLOCKQUOTE")):
                inq = not m.group(1)
                continue
            x = re.sub(r"\s+", " ", inline(m.group(2))).strip()
            if not plain(re.sub(r"\x03\d+\x04", "", x)).strip():
                continue
            used += re.findall(r"\x03(\d+)\x04", x)
            x = re.sub(r"\x03(\d+)\x04", r'<sup><span class="lib-fn__marker">\1</span></sup>', x)
            blocks.append(f'<blockquote class="lib-quote"><p>{x}</p></blockquote>' if inq else f"<p>{x}</p>")
        asides = [f'<aside class="lib-fn"><p><sup>{n}</sup> {notes[n]}</p></aside>' for n in used]
        out.append(section(f"§ {num}. {plain(short)}", blocks + asides))
    return write(wid, out)


# ── sacred-texts.com (archive mirror; John Bruno Hare's proofed scans) ─────────────────────
SACRED = os.path.join(SRC, "sacred")


def st_order(book):
    return open(os.path.join(SACRED, book, "_order.txt")).read().split()


def st_page(book, name):
    """One sacred-texts page → ([(kind, text)], {note id: html}). kind is 'h1'…'h6', 'p',
    'center' (a centred paragraph) or 'quote'. The site's navigation, the book's running
    credit line, page markers ('p. 35') and the footnote list are dropped; note calls become
    \\x03id\\x04 (ids are unique within a book). A paragraph broken by a page marker is joined."""
    s = isl.read_any(os.path.join(SACRED, book, name))
    m = re.search(r"at sacred-texts\.com\s*(?:</FONT>)?\s*</P>\s*<HR>", s, re.I) or \
        re.search(r"</div>\s*<HR>", s, re.I) or re.search(r"<HR>", s, re.I)
    a = m.end()
    ends = [x.start() for x in [re.compile(r'<H3 ALIGN="CENTER">\s*Footnotes', re.I).search(s, a),
                                re.compile(r'<div class="filenav">', re.I).search(s, a)] if x]
    b = min(ends) if ends else len(s)
    notes = {}
    tag = re.sub(r"\W", "", name)
    # a note's anchor and its call share a key: fn_3 / fr_3, page_2_note_3 / page_2_fr_3
    key = lambda x: f"{tag}." + re.sub(r"_(?:fn|fr|note)_?", "_", "_" + x)
    for k in re.finditer(r'<A NAME="((?:fn_|page_\w+?_note_)\d+)"></A>\s*<A HREF="[^"]*#(?:fr_|page_\w+?_fr_)\d+">[^<]*</A>'
                         r'\s*(.*?)(?=<P>|<p>|</P>|<div|$)', s[b:], S | re.I):
        notes[key(k.group(1))] = re.sub(r"\s+", " ", inline(k.group(2))).strip()
    body = s[a:b]
    body = re.sub(r'<A NAME="((?:fr_|page_\w+?_fr_)\d+)"></A>\s*<A HREF="#(?:fn_|page_\w+?_note_)\d+">\s*'
                  r'(?:<(?:FONT|SUP|SMALL)[^>]*>\s*)*[^<]*(?:</(?:FONT|SUP|SMALL)>\s*)*</A>',
                  lambda k: f"\x03{key(k.group(1))}\x04" if key(k.group(1)) in notes else "", body, flags=re.I)
    # names in small capitals ('<SMALL>GREGORY</SMALL>') → 'Gregory'
    def small(k):
        t = k.group(1)
        t = re.sub(r"[A-Z][A-Z'’]+", lambda w: w.group(0).capitalize(), t)
        if len(t.split()) > 3:                   # a whole opening line in small capitals
            t = re.sub(r"(?<=\w )(The|Of|And|In|To|A|An|By|For|From|Unto|With|Through|Whom|Is|Was)\b",
                       lambda w: w.group(1).lower(), t)
        return t
    body = re.sub(r"<SMALL>([^<]*[A-Z]{2}[^<]*)</SMALL>", small, body)
    body = re.sub(r'<A NAME="page_[^"]*">\s*<FONT[^>]*>\s*p\.\s*[\divxlc]+\s*</FONT>\s*</A>', "\x07", body, flags=re.I)
    body = re.sub(r"</?small\b[^>]*>", "", body, flags=re.I)
    body = re.sub(r"</?(dir|center|font)\b[^>]*>", "", body, flags=re.I)
    out, inq = [], False
    for k in re.finditer(r"<(/?)blockquote\b[^>]*>|<(h[1-6])\b[^>]*>(.*?)</\2>|<p\b([^>]*)>(.*?)(?=<p\b|</p>|<h[1-6]\b|<blockquote|</blockquote|$)",
                         body, S | re.I):
        if k.group(0)[:12].lower().startswith(("<blockquote", "</blockquote")):
            inq = not k.group(1)
            continue
        if k.group(2):
            t = re.sub(r"\s+", " ", inline(k.group(3).replace("\x07", ""))).strip()
            if plain(re.sub(r"\x03[^\x04]+\x04", "", t)).strip():
                out.append((k.group(2).lower(), t))
            continue
        raw = k.group(5)
        brk = "\x07" in raw
        x = re.sub(r"\s+", " ", inline(raw.replace("\x07", " "))).strip()
        if not plain(re.sub(r"\x03[^\x04]+\x04", "", x)).replace("\xa0", " ").strip():
            if brk and out and out[-1][0] in ("p", "quote"):
                out[-1] = (out[-1][0], out[-1][1] + "\x08")     # a page break after this paragraph
            continue
        kind = "quote" if inq else ("center" if re.search(r'align="?center', k.group(4), re.I) else "p")
        if out and out[-1][1].endswith("\x08") and out[-1][0] == kind and re.match(r"[a-z(]", plain(x)):
            prev = out[-1][1][:-1]
            out[-1] = (kind, (prev[:-1] if prev.endswith("-") else prev + " ") + x)
            continue
        if out and out[-1][1].endswith("\x08"):
            out[-1] = (out[-1][0], out[-1][1][:-1])
        out.append((kind, x))
    return [(kd, t.rstrip("\x08")) for kd, t in out], notes


def st_blocks(items, notes, used):
    """Items → v2 blocks; note calls → markers numbered through the section (the note ids are
    recorded in `used`, in order)."""
    def marks(h):
        def rep(m):
            used.append(m.group(1))
            return f'<sup><span class="lib-fn__marker">{len(used)}</span></sup>'
        return re.sub(r"\x03([^\x04]+)\x04", rep, h)
    out = []
    for kind, t in items:
        if kind.startswith("h"):
            out.append(f"<h3>{marks(t)}</h3>")
        elif kind == "center":
            out.append(f'<p class="lib-center">{marks(t)}</p>')
        elif kind == "quote":
            out.append(f'<blockquote class="lib-quote"><p>{marks(t)}</p></blockquote>')
        else:
            out.append(f"<p>{marks(t)}</p>")
    return out


def st_asides(notes, used):
    return [f'<aside class="lib-fn"><p><sup>{i}</sup> {notes[k]}</p></aside>'
            for i, k in enumerate(used, 1) if k in notes]


def build_kuzari(wid):
    """Five parts and the conclusion, one page each on sacred-texts."""
    out = []
    for name in ["khz01.htm", "khz02.htm", "khz03.htm", "khz04.htm", "khz05.htm", "khz06.htm"]:
        items, notes = st_page("jud_khz", name)
        head = next((t for k, t in items if k.startswith("h") and not t.startswith("THE BOOK")), name)
        items = [(k, t) for k, t in items if not k.startswith("h") and not re.match(r"Sacred Texts \|", plain(t))]
        if not items:                                  # khz06.htm holds only the site's footer
            continue
        used = []
        blocks = st_blocks(items, notes, used)
        out.append(section(heading_case(plain(head)).rstrip("."), blocks + st_asides(notes, used)))
    n = write(wid, out)
    edit(wid, josephus_tidy)
    return n


ENOCH_PARTS = {"boe004.htm": "The Book of the Watchers (Chapters I–XXXVI)",
               "boe040.htm": "The Parables (Chapters XXXVII–LXXI)",
               "boe075.htm": "The Book of the Heavenly Luminaries (Chapters LXXII–LXXXII)",
               "boe086.htm": "The Dream-Visions (Chapters LXXXIII–XC)",
               "boe094.htm": "The Concluding Section: the Epistle of Enoch (Chapters XCI–CV)",
               "boe110.htm": "Fragment of the Book of Noah (Chapters CVI–CVII)",
               "boe112.htm": "An Appendix to the Book of Enoch (Chapter CVIII)"}


def chapter_h3(t):
    m = re.fullmatch(r"CHAPTERS?\s+([IVXLC]+(?:\s*[-–]\s*[IVXLC]+)?)\.?", plain(t).strip(), re.I)
    return f"Chapter {m.group(1).replace('-', '–')}" if m else None


def build_enoch(wid):
    """Charles' five books and the two appendices are the sections; chapters are <h3>; the
    editors' short summaries ('LII. The Seven Metal Mountains …') stay as centred lines."""
    names = st_order("bib_boe")
    names = names[names.index("boe004.htm"):names.index("boe112.htm") + 1]
    out, cur = [], None
    for name in names:
        items, notes = st_page("bib_boe", name)
        if name in ENOCH_PARTS:
            cur = [ENOCH_PARTS[name], [], []]
            out.append(cur)
        for k, t in items:
            if k in ("h1", "h2"):
                continue
            if k.startswith("h"):
                ch = chapter_h3(t)
                cur[1].append(f"<h3>{ch}</h3>" if ch else f'<p class="lib-center"><em>{t}</em></p>')
                continue
            cur[1] += st_blocks([(k, t)], notes, cur[2])
        cur.append(notes)                        # [head, blocks, used, notes of each page …]
    sections = []
    for c in out:
        head, blocks, used = c[0], c[1], c[2]
        notes = {}
        for d in c[3:]:
            notes.update(d)
        sections.append(section(head, blocks + st_asides(notes, used)))
    return write(wid, sections)


def build_jubilees(wid):
    """Charles' translation is printed in topical units ('God commands the Angel to write
    (i. 27-29)'); each is an <h3>, and every five chapters make a section."""
    names = st_order("bib_jub")
    names = names[names.index("jub11.htm"):names.index("jub87.htm") + 1]
    groups = {}
    last = 1
    for name in names:
        items, notes = st_page("bib_jub", name)
        items = [(k, t) for k, t in items if k != "h1"]
        ch = re.search(r"\(([ivxl]+)\.\s*\d", " ".join(plain(t) for k, t in items[:3]))
        last = unroman(ch.group(1).upper()) if ch else last
        g = groups.setdefault((last - 1) // 5, [[], [], {}])
        g[0] += st_blocks(items, notes, g[1])
        g[2].update(notes)
    out = []
    for k in sorted(groups):
        blocks, used, notes = groups[k]
        a, b = 5 * k + 1, min(5 * k + 5, 50)
        out.append(section(f"Chapters {roman(a)}–{roman(b)}", blocks + st_asides(notes, used)))
    n = write(wid, out)
    edit(wid, josephus_tidy)
    return n


def build_kebra_nagast(wid):
    """The 117 chapters and the colophon; every ten chapters make a section. Budge's
    introduction (revised for the 1932 edition) is left out."""
    names = [f"kn{i:03d}.htm" for i in range(1, 119)]
    out = []
    for k in range(0, len(names), 10):
        blocks, used, notes = [], [], {}
        for name in names[k:k + 10]:
            items, nt = st_page("chr_kn", name)
            notes.update(nt)
            items = [(kd, t) for kd, t in items if kd != "h1"]
            blocks += st_blocks(items, nt, used)
        last = min(k + 10, 117)
        head = f"Chapters {k + 1}–{last}" + (" and the Colophon" if k + 10 >= 118 else "")
        out.append(section(head, blocks + st_asides(notes, used)))
    n = write(wid, out)
    edit(wid, josephus_tidy)                     # 'IN Praising' → 'In Praising'
    return n


GUIDE_PARTS = {"gfp011.htm": "Part One", "gfp087.htm": "Part Two", "gfp136.htm": "Part Three"}


def build_guide(wid):
    """Maimonides' own introduction (with his letter to Joseph ibn Aknin), then each Part in
    even sections of at most fifteen chapters; a Part's introduction (Part Two's twenty-six propositions) is a
    section of its own. Friedländer's life of Maimonides, survey and analysis are left out."""
    names = st_order("jud_gfp")
    names = names[names.index("gfp007.htm"):names.index("gfp190.htm") + 1]
    units, part = [], "Introduction"          # (part, chapter number or 0, blocks, used, notes)
    for name in names:
        items, notes = st_page("jud_gfp", name)
        part = GUIDE_PARTS.get(name, part)
        num = 0
        for k, t in items:
            ch = chapter_h3(t) if k.startswith("h") else None
            if ch:
                num = unroman(ch.split()[-1])
        if not units or num or name in GUIDE_PARTS:
            units.append([part, num, [], [], {}])
        u = units[-1]
        u[4].update(notes)
        for k, t in items:
            if k in ("h1", "h2") or (k.startswith("h") and plain(t).strip().upper() == "INTRODUCTION"):
                continue
            ch = chapter_h3(t) if k.startswith("h") else None
            u[2] += [f"<h3>{ch}</h3>"] if ch else st_blocks([(k, t)], notes, u[3])
    groups = []
    count = {}
    for u in units:
        count[u[0]] = count.get(u[0], 0) + (1 if u[1] else 0)
    size = {p: -(-c // -(-c // 15)) if c else 1 for p, c in count.items()}   # even groups of ≤ 15
    for u in units:
        if (not groups or groups[-1][0] != u[0] or u[1] == 0 or groups[-1][1][0] == 0
                or len(groups[-1][1]) >= size[u[0]]):
            groups.append([u[0], [], [], [], {}])
        g = groups[-1]
        g[1].append(u[1]); g[2] += u[2]; g[3] += u[3]; g[4].update(u[4])
    out = []
    for part, nums, blocks, used, notes in groups:
        if part == "Introduction":
            head = "Introduction"
        elif nums == [0]:
            head = f"{part}: Introduction" + (" (the twenty-six propositions)" if part == "Part Two" else "")
        else:
            head = f"{part}, Chapters {roman(nums[0])}–{roman(nums[-1])}"
        # notes were numbered per page: renumber through the section
        seq = iter(range(1, len(used) + 1))
        blocks = [re.sub(r'(?<=lib-fn__marker">)\d+', lambda m: str(next(seq)), b) for b in blocks]
        out.append(section(head, blocks + st_asides(notes, used)))
    n = write(wid, out)
    edit(wid, josephus_tidy)
    return n


BUILDERS = {wid: build_ccel for wid in CC}
BUILDERS["khomiakov-church-is-one"] = build_khomiakov
BUILDERS["plato-apology-phaedo-timaeus"] = build_plato
BUILDERS.update({"eusebius-preparation-gospel": build_eusebius_pe,
                 "julian-against-galileans": build_julian})
EDITIONS = {wid: (c["edition"], c["source"]) for wid, c in CC.items()}
EDITIONS.update({
    "eusebius-preparation-gospel": (
        "Tr. E. H. Gifford (Oxford, 1903), all fifteen books with Gifford's source notes; his "
        "introduction left out",
        "tertullian.org, Early Church Fathers — Additional Texts (transcribed by Peter Kirby and "
        "Roger Pearse, 2003)"),
    "julian-against-galileans": (
        "Tr. Wilmer Cave Wright (Loeb, Works of the Emperor Julian III, 1923): the fragments of Book "
        "I preserved by Cyril of Alexandria", "tertullian.org, Early Church Fathers — Additional Texts"),
})

CATALOG = {
    "clement-exhortation-to-greeks": dict(
        abbrev="ClemEx", title="Exhortation to the Greeks", year=195, type="apologetics",
        tradition="patristic", era="patristic", author="Clement of Alexandria",
        desc="Clement calls the Greeks from the mysteries, the myths and the idols to the Word: "
             "the philosophers and poets glimpsed the truth, the prophets declare it, and Christ "
             "is the new song. A learned tour of Greek religion by a convert who knew it well."),
    "lactantius-divine-institutes": dict(
        abbrev="LactDI", title="The Divine Institutes", year=311, type="apologetics",
        tradition="patristic", era="patristic", author="Lactantius",
        desc="The first systematic Latin account of Christianity, written for educated pagans "
             "during the Great Persecution: the falsity of the gods and the philosophers, true "
             "wisdom and religion, justice, worship and the life to come, with the author's "
             "own Epitome."),
    "lactantius-deaths-of-persecutors": dict(
        abbrev="LactMP", title="On the Deaths of the Persecutors", year=315, type="history",
        tradition="patristic", era="patristic", author="Lactantius",
        desc="A contemporary's account of the persecuting emperors from Nero to Diocletian, "
             "Galerius and Maximin, and their ends; the main source for the Great Persecution and "
             "for the edicts of Galerius and of Milan."),
    "athanasius-against-heathen": dict(
        abbrev="AthCG", title="Against the Heathen", year=318, type="apologetics",
        tradition="patristic", era="patristic", author="Athanasius of Alexandria",
        desc="The first half of Athanasius' double work, before On the Incarnation: how evil and "
             "idolatry arose, the folly of the gods of Greece and Egypt, and how the soul and the "
             "order of creation lead to the knowledge of God and his Word."),
    "symmachus-ambrose-altar-of-victory": dict(
        abbrev="AltVic", title="The Altar of Victory: Symmachus and Ambrose", year=384,
        type="history", tradition="patristic", era="patristic",
        author="Quintus Aurelius Symmachus and Ambrose of Milan",
        desc="The last great plea for the old religion of Rome — the prefect Symmachus asking the "
             "emperor to restore the Altar of Victory to the Senate House — with Ambrose's two "
             "letters against it. Both sides in their own words."),
    "hippolytus-refutation": dict(
        abbrev="HipRef", title="The Refutation of All Heresies", year=225, type="apologetics",
        tradition="patristic", era="patristic", author="Hippolytus of Rome",
        desc="Hippolytus traces each heresy of his day to a Greek philosophy, mystery cult or "
             "astrology: a survey of the philosophers, then the Naassenes, Simon Magus, "
             "Valentinus, Basilides, Marcion and others, with much quoted from lost Gnostic books."),
    "augustine-reply-to-faustus": dict(
        abbrev="AugFau", title="Reply to Faustus the Manichaean", year=400, type="apologetics",
        tradition="patristic", era="patristic", author="Augustine of Hippo",
        desc="Augustine quotes the Manichaean bishop Faustus' attack on the Old Testament, the "
             "genealogies and the Incarnation point by point, and answers each — the fullest "
             "record of how Manichaeans read the Bible, by a former member of the sect."),
    "acts-of-archelaus": dict(
        abbrev="ArchAc", title="The Acts of the Disputation with Manes", year=340,
        type="apologetics", tradition="patristic", era="patristic", author="Hegemonius (attributed to Archelaus)",
        desc="A dramatised debate between Mani and the bishop Archelaus of Carchar, with an "
             "account of Mani's life and teaching; the chief Greek source on Manichaeism for "
             "centuries.",
        perspective="A fourth-century Christian polemic presented as the record of a real "
                    "debate. Its story of Mani's life and predecessors is largely legendary, and "
                    "scholars now read Mani's own teaching from the Manichaean texts found in "
                    "Egypt and Central Asia since 1900. Read it as what the church believed about "
                    "the Manichaeans."),
    "ephrem-hymns-homilies": dict(
        abbrev="EphH", title="Hymns and Homilies", year=373, type="devotional",
        tradition="patristic", era="patristic", author="Ephrem the Syrian",
        desc="The great poet of the Syriac church: hymns on the sieges of Nisibis by the "
             "Persians, on the Nativity and the Epiphany, the Pearl hymns on the faith, and three "
             "homilies."),
    "aphrahat-demonstrations": dict(
        abbrev="AphD", title="Select Demonstrations", year=345, type="father",
        tradition="patristic", era="patristic", author="Aphrahat the Persian Sage",
        desc="The earliest Syriac Christian writer whose works survive, writing in Persia under "
             "Shapur II: on faith, love, fasting, prayer, wars, the sons of the covenant, "
             "penitents and the resurrection."),
    "testaments-twelve-patriarchs": dict(
        abbrev="T12P", title="The Testaments of the Twelve Patriarchs", year=-100, type="apocrypha",
        tradition="jewish", era="ancient", author="Unknown",
        desc="The dying words of Jacob's twelve sons, each on a virtue or a vice, with visions of "
             "the last days: a Jewish work of the second century BC, with later Christian "
             "additions."),
    "josephus-antiquities": dict(
        abbrev="JosAnt", title="Antiquities of the Jews", year=94, type="history",
        tradition="jewish", era="ancient", author="Flavius Josephus",
        desc="The history of the Jews from creation to the eve of the revolt against Rome, written "
             "for Greek and Roman readers: the Bible retold, then the Maccabees, the Herods, John "
             "the Baptist, James and the much-debated passage on Jesus."),
    "josephus-jewish-war": dict(
        abbrev="JosWar", title="The Wars of the Jews", year=75, type="history",
        tradition="jewish", era="ancient", author="Flavius Josephus",
        desc="An eyewitness history of the Jewish revolt against Rome, AD 66–73, by a Jewish "
             "general who went over to the Romans: the siege and fall of Jerusalem, the burning of "
             "the Temple and Masada."),
    "josephus-life-against-apion": dict(
        abbrev="JosAp", title="The Life and Against Apion", year=97, type="apologetics",
        tradition="jewish", era="ancient", author="Flavius Josephus",
        desc="Josephus' account of his own career, and his defence of the antiquity and laws of "
             "the Jews against the Greek writers who slandered them — with a list of the books of "
             "the Hebrew Scriptures."),
    "philo-selected-works": dict(
        abbrev="Philo", title="Selected Works", year=40, type="philosophy",
        tradition="jewish", era="ancient", author="Philo of Alexandria",
        desc="The Jewish philosopher of Alexandria, contemporary of Jesus and Paul: Genesis read "
             "with Plato, the life of Moses, the Ten Commandments, the Therapeutae, and his "
             "eyewitness accounts of the riots of 38 and the embassy to Caligula."),
    "edersheim-life-times-jesus": dict(
        abbrev="EdLT", title="The Life and Times of Jesus the Messiah", year=1883, type="history",
        tradition="ecumenical", era="modern", author="Alfred Edersheim",
        desc="The life of Jesus set in its Jewish world, by a Jewish convert and scholar of the "
             "rabbinic writings: the dispersion, the synagogue and the Temple, and each event of "
             "the Gospels read beside Jewish custom and teaching."),
    "way-of-a-pilgrim": dict(
        abbrev="WayP", title="The Way of a Pilgrim", year=1884, type="devotional",
        tradition="orthodox", era="modern", author="Anonymous Russian pilgrim",
        desc="A Russian wanderer tells how he learned to pray without ceasing with the Jesus "
             "Prayer and the Philokalia, and whom he met on the roads of Russia and Siberia."),
}


ORDINAL = {w: i for i, w in enumerate(["FIRST", "SECOND", "THIRD", "FOURTH", "FIFTH", "SIXTH",
                                       "SEVENTH", "EIGHTH", "NINTH"], 1)}


def build_plotinus(wid):
    """Porphyry's Life, then each of the fifty-four tractates as a section ('Ennead I,
    Tractate 1 — The Animate and the Man'). sacred-texts gives every numbered section of a
    tractate its own page; the sections run on, each paragraph keeping its number."""
    names = st_order("cla_plotenn")
    names = names[names.index("enn001.htm"):]
    out, cur, ennead = [], None, 0
    for name in names:
        items, notes = st_page("cla_plotenn", name)
        items = [(k, t) for k, t in items
                 if not re.match(r"(Next:|Sacred Texts \||from Plotinus: The Enneads|Typed by)", plain(t))]
        if name == "enn001.htm":
            used = []
            body = [(k, t) for k, t in items if k != "h1"]
            out.append(section("Porphyry, On the Life of Plotinus and the Arrangement of His Work",
                               st_blocks(body, notes, used) + st_asides(notes, used)))
            continue
        heads = [plain(t).strip().rstrip(".") for k, t in items if k.startswith("h")]
        m = next((re.match(r"THE (\w+) ENNEAD", h) for h in heads if re.match(r"THE \w+ ENNEAD", h)), None)
        if m:
            ennead = ORDINAL[m.group(1)]
            continue
        t = next((re.match(r"(\w+) TRACTATE", h) for h in heads if re.match(r"\w+ TRACTATE", h)), None)
        if t:
            title = next((plain(x).strip().rstrip(".:; ").strip("\"“”").rstrip(".") for k, x in items if k == "p"), "")
            cur = [f"Ennead {roman(ennead)}, Tractate {ORDINAL[t.group(1)]}"
                   + (f" — {heading_case(title) if title.isupper() else title}" if title else ""), [], [], {}]
            out.append(cur)
            body = [(k, x) for k, x in items if k == "p"][1:]   # a short tractate printed on its title page
            cur[1] += st_blocks(body, notes, cur[2])
            cur[3].update(notes)
            continue
        if cur is None:
            continue
        body = [(k, t) for k, t in items if not k.startswith("h")]
        cur[1] += st_blocks(body, notes, cur[2])
        cur[3].update(notes)
    sections = [o if isinstance(o, str) else section(o[0], o[1] + st_asides(o[3], o[2])) for o in out]
    n = write(wid, sections)
    edit(wid, lambda s: re.sub(r"<p>(\d+)\.\s", r"<p><strong>\1.</strong> ", s))
    return n


BUILDERS.update({"plotinus-enneads": build_plotinus})
EDITIONS["plotinus-enneads"] = (
    "Tr. Stephen MacKenna and B. S. Page (Medici Society, 1917–30), all six Enneads, with "
    "Porphyry's Life of Plotinus", "sacred-texts.com (formatted by J. B. Hare, 2003)")
BUILDERS.update({"halevi-kuzari": build_kuzari, "book-of-enoch": build_enoch,
                 "book-of-jubilees": build_jubilees, "kebra-nagast": build_kebra_nagast,
                 "maimonides-guide-perplexed": build_guide})
EDITIONS.update({
    "plato-apology-phaedo-timaeus": (
        "Tr. Benjamin Jowett (The Dialogues of Plato, 3rd ed., Oxford, 1892): the Apology, Phaedo and "
        "Timaeus complete; Jowett's introductions and analyses left out",
        "Project Gutenberg #1656, #1658, #1572"),
    "khomiakov-church-is-one": (
        "Tr. in W. J. Birkbeck, Russia and the English Church during the Last Fifty Years, vol. I "
        "(1895), ch. XXIII, all eleven sections",
        "University of Oregon course text (Stephen Shoemaker), from Birkbeck"),
    "halevi-kuzari": (
        "Tr. Hartwig Hirschfeld from the Arabic (Dutton, 1905), all five parts",
        "sacred-texts.com (scanned and proofed by J. B. Hare, 2006)"),
    "book-of-enoch": (
        "Tr. R. H. Charles (SPCK, 1917), all 108 chapters; the editors' preface, W. O. E. Oesterley's "
        "introduction and the abbreviations left out",
        "sacred-texts.com (scanned and proofed by J. B. Hare, 2004)"),
    "book-of-jubilees": (
        "Tr. R. H. Charles from the Ethiopic (SPCK, 1917), all fifty chapters with Charles' notes; "
        "G. H. Box's introduction left out",
        "sacred-texts.com (scanned by J. B. Hare, 2004)"),
    "kebra-nagast": (
        "Tr. E. A. Wallis Budge (1922), all 117 chapters and the colophon, with his notes, from the "
        "second edition (Oxford, 1932); the introduction left out",
        "sacred-texts.com"),
    "maimonides-guide-perplexed": (
        "Tr. M. Friedländer from the Arabic (2nd ed., Routledge, 1904), complete; the translator's "
        "life of Maimonides, survey of the literature and analysis left out",
        "sacred-texts.com (OCR by Andrew Meit and David Reed, proofed by Richard Hartzman and "
        "J. B. Hare)"),
})
CATALOG_MORE = {
    "eusebius-preparation-gospel": dict(
        abbrev="EusPE", title="Preparation for the Gospel", year=315, type="apologetics",
        tradition="patristic", era="patristic", author="Eusebius of Caesarea",
        desc="Why Christians left the religion of the Greeks for the Scriptures of the Hebrews, "
             "argued from the pagans' own books: Phoenician, Egyptian and Greek theology, the "
             "oracles, fate, Moses and Plato — preserving long extracts from Porphyry, Philo of "
             "Byblos, Numenius and dozens of lost writers."),
    "julian-against-galileans": dict(
        abbrev="JulGal", title="Against the Galileans", year=363, type="apologetics",
        tradition="classical", era="patristic", author="Julian the Apostate",
        desc="The last pagan emperor's attack on Christianity, written on campaign in 362–63: the "
             "Christians abandoned both the gods of the Greeks and the law of the Jews. Only the "
             "parts Cyril of Alexandria quoted in order to refute survive.",
        perspective="The words of the Church's most powerful pagan opponent, preserved only in "
                    "fragments chosen by his Christian critic Cyril of Alexandria; the order and "
                    "wording of the lost whole are partly reconstruction."),
    "plato-apology-phaedo-timaeus": dict(
        abbrev="Plato", title="Apology, Phaedo and Timaeus", year=-380, type="philosophy",
        tradition="classical", era="ancient", author="Plato",
        desc="The three dialogues the early Christians knew best: Socrates' defence at his trial, "
             "his last conversation on the immortality of the soul, and Timaeus' account of the "
             "making of the world by a divine craftsman."),
    "khomiakov-church-is-one": dict(
        abbrev="KhomCh", title="The Church Is One", year=1850, type="apologetics",
        tradition="orthodox", era="modern", author="Aleksei Khomiakov",
        desc="The Russian lay theologian's short essay on the unity of the Church: one in grace and "
             "love, holding Scripture, tradition and the sacraments in freedom, kept whole in the "
             "Orthodox East. A founding text of modern Orthodox thought on the Church."),
    "halevi-kuzari": dict(
        abbrev="Kuzari", title="The Kuzari (Kitab al Khazari)", year=1140, type="philosophy",
        tradition="jewish", era="medieval", author="Judah Halevi",
        desc="The king of the Khazars hears a philosopher, a Christian and a Muslim, and then a "
             "rabbi, who wins him for Judaism: a medieval defence of revealed religion and of "
             "Israel's history, law and land."),
    "book-of-enoch": dict(
        abbrev="1En", title="The Book of Enoch (1 Enoch)", year=-200, type="apocrypha",
        tradition="jewish", era="ancient", author="Unknown",
        desc="Visions given to Enoch: the fall of the Watchers, his journeys through heaven and "
             "Sheol, the Son of Man in the Parables, the courses of the stars and the history of "
             "Israel in animal figures. Quoted in Jude 14–15; Scripture in the Ethiopian church."),
    "book-of-jubilees": dict(
        abbrev="Jub", title="The Book of Jubilees", year=-150, type="apocrypha",
        tradition="jewish", era="ancient", author="Unknown",
        desc="Genesis and the first half of Exodus retold as an angel's revelation to Moses on "
             "Sinai, dated in jubilees of forty-nine years, with the law kept by the patriarchs "
             "before it was given. Scripture in the Ethiopian church."),
    "kebra-nagast": dict(
        abbrev="KebN", title="The Kebra Nagast (The Glory of Kings)", year=1320, type="history",
        tradition="orthodox", era="medieval", author="Ethiopian tradition (compiled by Yeshaq of Aksum)",
        desc="Ethiopia's national epic: the Queen of Sheba's visit to Solomon, the birth of their son "
             "Menelik, and the bringing of the Ark of the Covenant to Aksum, with prophecies of "
             "Christ. The charter of the Solomonic kings and of the Ethiopian church's claim to the "
             "Ark.",
        perspective="A 14th-century compilation of legend, Scripture and apocrypha written to "
                    "support the Solomonic dynasty. It is sacred history to many Ethiopian "
                    "Christians, but its story of Menelik and the Ark is not history in the modern "
                    "sense; read it as the Ethiopian church's own account of itself."),
    "maimonides-guide-perplexed": dict(
        abbrev="Guide", title="The Guide for the Perplexed", year=1190, type="philosophy",
        tradition="jewish", era="medieval", author="Moses Maimonides",
        desc="The great medieval Jewish philosopher's guide for believers troubled by philosophy: "
             "the Bible's language about God, God's unity and attributes, creation against the "
             "eternity of the world, prophecy, providence and the reasons for the commandments. "
             "Read closely by Aquinas."),
}
CATALOG_MORE["plotinus-enneads"] = dict(
    abbrev="Plot", title="The Enneads", year=270, type="philosophy", tradition="classical",
    era="patristic", author="Plotinus",
    desc="The founder of Neoplatonism on the One, Intellect and Soul, beauty, evil, providence and "
         "the soul's return to its source, arranged by his pupil Porphyry, whose life of his master "
         "comes first. The philosophy through which Augustine, the Cappadocians and "
         "Pseudo-Dionysius read Plato.")
CATALOG["aphrahat-demonstrations"]["desc"] = (
    "The earliest Syriac Christian writer whose works survive, writing in Persia under Shapur II: "
    "on faith, wars, the 'sons of the covenant', the resurrection, pastors, Christ the Son of God, "
    "persecution, and death and the last times.")
CATALOG.update(CATALOG_MORE)


def update_index(built):
    isl.CATALOG.update(CATALOG)
    isl.EDITIONS.update(EDITIONS)
    isl.update_index(built)
    p = os.path.join(LIB, "index.json")
    idx = json.loads(open(p, encoding="utf-8").read())
    for e in idx:
        if e["id"] in built and e["id"] in CC and CC[e["id"]].get("textType"):
            e["textType"] = CC[e["id"]]["textType"]
    ko = hist.KEY_ORDER
    idx = [{k: e[k] for k in ko if k in e} | {k: v for k, v in e.items() if k not in ko} for e in idx]
    open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(idx, ensure_ascii=False, indent=2) + "\n")


def fetch():
    os.makedirs(ccel.CACHE, exist_ok=True)
    for f, url in CCEL_SRC.items():
        path = os.path.join(ccel.CACHE, f)
        if os.path.exists(path) and os.path.getsize(path) > 50_000:
            continue
        req = urllib.request.Request(url, headers={"User-Agent": ccel.UA})
        with urllib.request.urlopen(req, timeout=300) as r, open(path, "wb") as fh:
            fh.write(r.read())
        print("fetched", f)
        time.sleep(1)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "fetch":
        fetch()
    elif cmd == "list":
        for w in BUILDERS:
            print(w)
    elif cmd == "build":
        ids = sys.argv[2:] or list(BUILDERS)
        update_index({w: BUILDERS[w](w) for w in ids})
    else:
        sys.exit(__doc__)

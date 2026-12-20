"""Library works from proofread Wikisource transcriptions, as v2 HTML and catalog entries.

    python -I scripts/import-wikisource-works.py fetch
    python -I scripts/import-wikisource-works.py build [ID ...]
    python -I scripts/import-wikisource-works.py list

Each work's pages are fetched with the MediaWiki API (action=parse, prop=text) and cached in
scratchpad/library-sources/wikisource/. A section is one Wikisource page, or a page and the
documents linked from it (`children`), in the order the parent page links them. Wikisource's
headers, page numbers and editorial apparatus are dropped; footnotes become
<aside class="lib-fn"> (scripts/clean-library-texts.py then places each beside its paragraph).

Plan: docs/plans/library-quality-and-expansion.md §5 (wave 1). Every edition is pre-1931.
"""
import html
import importlib.util
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "data", "library")
CACHE = os.path.join(ROOT, "scratchpad", "library-sources", "wikisource")
UA = "library-import/1.0 (offline Bible study site)"
API = "https://en.wikisource.org/w/api.php"

_spec = importlib.util.spec_from_file_location(
    "gut", os.path.join(ROOT, "scripts", "import-gutenberg-works.py"))
gut = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(gut)
esc, plain, inline, heading_case = gut.esc, gut.plain, gut.inline, gut.heading_case
S = re.S


def cache_path(title):
    return os.path.join(CACHE, re.sub(r"[^A-Za-z0-9]+", "_", title).strip("_") + ".html")


def page(title):
    """The rendered HTML of a Wikisource page (cached)."""
    p = cache_path(title)
    if os.path.exists(p):
        return open(p, encoding="utf-8").read()
    q = urllib.parse.urlencode({"action": "parse", "page": title, "prop": "text",
                                "format": "json", "redirects": 1})
    req = urllib.request.Request(f"{API}?{q}", headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                d = json.loads(r.read())
            break
        except Exception:
            time.sleep(5 * (attempt + 1))
    else:
        raise SystemExit(f"could not fetch {title}")
    if "error" in d:
        raise SystemExit(f"{title}: {d['error'].get('info')}")
    text = d["parse"]["text"]["*"]
    os.makedirs(CACHE, exist_ok=True)
    open(p, "w", encoding="utf-8").write(text)
    time.sleep(3)
    return text


def forward(title):
    """The page the Wikisource header's "next" arrow points to."""
    m = re.search(r'<div class="wst-header-forward-link"><a href="/wiki/([^"#]+)"', page(title))
    return urllib.parse.unquote(m.group(1)).replace("_", " ") if m else None


def chained_children(title):
    """The documents under `title`, in reading order: follow the header's "next" links while
    they stay below `title`."""
    out, t = [], forward(title)
    while t and t.startswith(title + "/") and t not in out:
        out.append(t)
        t = forward(t)
    return out


def remove_balanced(h, opener):
    """Remove every element whose start tag matches `opener`, with all it contains."""
    while True:
        m = re.search(opener, h)
        if not m:
            return h
        tag = re.match(r"<(\w+)", m.group(0)).group(1)
        depth, i = 0, m.start()
        for t in re.finditer(rf"<(/?){tag}\b[^>]*>", h[m.start():]):
            depth += -1 if t.group(1) else 1
            if depth == 0:
                i = m.start() + t.end()
                break
        h = h[:m.start()] + h[i:]


def strip_apparatus(h):
    h = re.sub(r"<style\b.*?</style>", "", h, flags=S)
    h = remove_balanced(h, r'<div[^>]*class="[^"]*ws-noexport[^"]*"[^>]*>')
    h = remove_balanced(h, r'<span[^>]*class="[^"]*mw-editsection[^"]*"[^>]*>')
    h = re.sub(r'<span[^>]*class="[^"]*(?:pagenum|ws-pagenum)[^"]*"[^>]*>.*?</span>', " ", h, flags=S)
    h = re.sub(r"<!--.*?-->", "", h, flags=S)
    h = re.sub(r'<sup[^>]*class="reference"[^>]*>(.*?)</sup>', r"\1", h, flags=S)
    return h


def notes_of(h):
    """(html without the references list, {id: [label, html]})."""
    notes = {}
    for m in re.finditer(r'<li id="(cite_note-[^"]+)"[^>]*>(.*?)</li>', h, S):
        body = re.search(r'<span class="reference-text">(.*)</span>', m.group(2), S)
        notes[m.group(1)] = ["", body.group(1) if body else m.group(2)]
    h = re.sub(r'<ol class="references">.*?</ol>', "", h, flags=S)
    h = re.sub(r'<div[^>]*class="[^"]*(?:reflist|mw-references-wrap)[^"]*"[^>]*>\s*</div>', "", h, flags=S)
    return h, notes


def blocks_of(h, drop_first=()):
    """v2 blocks and the note ids they cite, from one page's HTML."""
    h = strip_apparatus(h).replace("&#95;", "_")
    h, notes = notes_of(h)

    def anchor(m):
        nid = m.group(1)
        if nid in notes:
            if not notes[nid][0]:
                notes[nid][0] = plain(m.group(2)).strip("[] ")
            return f"\x03{nid}\x04"
        return m.group(2)
    h = re.sub(r'<a\b[^>]*href="#([^"]+)"[^>]*>(.*?)</a>', anchor, h, flags=S)
    blocks, used = [], []
    tok = re.compile(r"<h([1-6])\b[^>]*>(.*?)</h\1>|<(p|li|dd)\b[^>]*>(.*?)</\3>"
                     r"|<div class=\"poem\">(.*?)</div>", S)
    drop = {gut.norm(x) for x in drop_first}

    def marks(x):
        def rep(m):
            used.append(m.group(1))
            return f'<sup><span class="lib-fn__marker">{esc(notes[m.group(1)][0])}</span></sup>'
        return re.sub(r"\x03([^\x04]+)\x04", rep, x)
    for m in tok.finditer(h):
        if m.group(1):
            t = inline(re.sub(r"\x03[^\x04]+\x04", "", m.group(2)))
            if gut.norm(t) and gut.norm(t) not in drop:
                blocks.append(f"<h4>{marks(inline(m.group(2)))}</h4>")
            continue
        if m.group(5) is not None:
            for line in re.split(r"<br\s*/?>", m.group(5)):
                x = inline(line)
                if plain(x).strip():
                    blocks.append(f'<p class="lib-verse">{marks(x)}</p>')
            continue
        x = inline(m.group(4))
        bare = plain(re.sub(r"\x03[^\x04]+\x04", "", x)).strip()
        if not bare:
            continue
        if len(blocks) < 4 and (gut.norm(bare) in drop or (len(bare) < 60 and bare.upper() == bare)
                                or re.fullmatch(r"chapter [ivxlc]+", gut.norm(bare))):
            continue                     # the page's own centred title lines
        if re.match(r"\[?\s*To face page", bare):
            continue                     # an illustration's caption
        blocks.append(f"<p>{marks(x)}</p>")
    asides = [f'<aside class="lib-fn"><p><sup>{esc(notes[n][0])}</sup> {inline(notes[n][1])}</p></aside>'
              for n in dict.fromkeys(used)]
    return blocks, asides


def build(wid):
    cfg = WORKS[wid]
    out = []
    for head, title, kids in cfg["sections"]():
        blocks, asides = blocks_of(page(title), cfg.get("drop", []) + [head]) if title else ([], [])
        for kid_head, kid in kids:
            b, a = blocks_of(page(kid), cfg.get("drop", []) + [kid_head])
            blocks += [f"<h3>{esc(kid_head)}</h3>"] + b
            asides += a
        if cfg.get("fix"):
            blocks = [x for x in (cfg["fix"](b) for b in blocks) if x]
        body = "\n".join("  " + x for x in blocks + asides)
        out.append(f'<section data-heading="{esc(head).replace(chr(34), "&quot;")}">\n'
                   f'  <h2 class="lib-section__title">{esc(head)}</h2>\n{body}\n</section>')
    text = rejoin("\n\n".join(out) + "\n")
    for head, first in cfg.get("split", []):       # one page cut into parts, by each part's first words
        if text.count(f"  <p>{first}") != 1:
            raise SystemExit(f"{wid}: the part '{head}' does not start once with: {first}")
        text = text.replace(f"  <p>{first}", f'</section>\n\n<section data-heading="{esc(head)}">\n'
                            f'  <h2 class="lib-section__title">{esc(head)}</h2>\n  <p>{first}')
    if cfg.get("post"):
        text = cfg["post"](text)
    out = re.findall(r"<section ", text)
    open(os.path.join(LIB, "html", f"{wid}.html"), "w", encoding="utf-8", newline="\n").write(text)
    words = len(plain(re.sub(r'<aside class="lib-fn">.*?</aside>', "", text, flags=S)).split())
    print(f"{wid}: {len(out)} sections, {words:,} words of text, {text.count('<aside class=\"lib-fn\">')} notes")
    return len(out)


_VOCAB = None


def vocab():
    """Word frequencies over the library's texts, lower-cased (the library's own OCR-damaged
    files left out)."""
    global _VOCAB
    if _VOCAB is None:
        import collections
        import glob
        c = collections.Counter()
        for f in glob.glob(os.path.join(LIB, "html", "*.html")):
            if os.path.basename(f).startswith(("bede-commentary", "gregory-morals", "zwingli")):
                continue
            t = re.sub(r"<[^>]+>", " ", open(f, encoding="utf-8").read())
            c.update(w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ]+", t))
        _VOCAB = c
    return _VOCAB


def rejoin(text):
    """A word the printed page broke at a line end ("institu- tion"): joined when the whole word
    is one the library uses, otherwise kept as a hyphenated compound ("petit-serjeanty")."""
    v = vocab()

    def j(m):
        a, b = m.group(1), m.group(2)
        return a + b if v[(a + b).lower()] >= 2 else f"{a}-{b}"
    return re.sub(r"\b([A-Za-z]+)- ([a-z]+)\b", j, text)


# ── the works ────────────────────────────────────────────────────────────────────────────────
HUS = "De Ecclesia. The Church"
HEN = "Select Historical Documents of the Middle Ages"
HEN_BOOKS = [("Book I", "Book I. Documents of English History"),
             ("Book II", "Book II. Documents of German and Frankish History"),
             ("Book III", "Book III. Documents of the Church and of the Crusades"),
             ("Book IV", "Book IV. Documents of the Struggle between Empire and Papacy")]


def hus_sections():
    return [(f"Chapter {gut.imp.roman(n)}", f"{HUS}/Chapter {n}", []) for n in range(1, 24)]


def henderson_sections():
    out = []
    for key, head in HEN_BOOKS:
        kids = [k for k in chained_children(f"{HEN}/{key}") if k.count("/") == 2]
        out.append((head, f"{HEN}/{key}", [(k.rsplit("/", 1)[1], k) for k in kids]))
    return out


TRENT = "Canons and Decrees of the Council of Trent"
TRENT_TITLES = {
    "I": "Opening of the council", "II": "Manner of living", "III": "The creed",
    "IV": "Scripture and tradition", "V": "Original sin", "VI": "Justification",
    "VII": "The sacraments, baptism and confirmation", "VIII": "Translation of the council",
    "IX": "Prorogation", "X": "Prorogation", "XI": "The council resumed", "XII": "Prorogation",
    "XIII": "The eucharist", "XIV": "Penance and extreme unction", "XV": "Prorogation",
    "XVI": "Suspension of the council", "XVII": "The council resumed", "XVIII": "The choice of books",
    "XIX": "Prorogation", "XX": "Prorogation", "XXI": "Communion in both kinds",
    "XXII": "The sacrifice of the mass", "XXIII": "Holy orders", "XXIV": "Matrimony",
    "XXV": "Purgatory, saints, images and indulgences"}


def trent_sections():
    """The bull of summons and the twenty-five sessions; the index page gives their parts."""
    out = [("The Bull of Summons", f"{TRENT}/Bull of Indiction", [])]
    parts = {}
    for m in re.finditer(r'href="[^"]*Council_of_Trent/Session_([IVX]+)/([^"#?]+)"', page(TRENT)):
        name = urllib.parse.unquote(html.unescape(m.group(2))).replace("_", " ")
        if name not in parts.setdefault(m.group(1), []):
            parts[m.group(1)].append(name)
    for s, name in TRENT_TITLES.items():
        out.append((f"Session {s} — {name}", None,
                    [(k, f"{TRENT}/Session {s}/{k}") for k in parts[s]]))
    return out


TRIGLOT_SC = "Concordia Triglotta/The Small Catechism"
VATICAN = "The Decrees of the Vatican Council"
_CAT_SKIP = {"V.", "Enchiridion.", "ENCHIRIDION.", "Der Kleine Katechismus", "D. Martini Lutheri",
             "für die gemeinen Pfarrherren und Prediger.", "CATECHISMUS MINOR",
             "pro Parochis et Concionatoribus.", "THE SMALL CATECHISM", "of Dr. Martin Luther",
             "for Ordinary Pastors and Preachers.", "Preface of Dr. Martin Luther.", "Layout 2"}


def catechism_fix(b):
    """The Triglot page's trilingual title lines are dropped, the appendix titles joined into one
    heading, and two slips of the transcription put right against the printed book."""
    t = re.sub(r"\[ (.*?) \]", r"[\1]", plain(b).strip())
    if t in _CAT_SKIP or t == "HOW THE HEAD OF THE FAMILY":
        return ""
    if t.startswith("Should Teach His Household"):
        return f"<h4>How the Head of the Family {esc(t.replace('Ask a. Blessing', 'Ask a Blessing'))}</h4>"
    if re.fullmatch(r"(?:[IVX]+\. [A-Z' ]+[,.]|\[Appendix I+\.\]|TABLE OF DUTIES,)", t):
        return f"<p>{esc(t)}</p>"            # a part's title: the split below finds it
    for a, z in (("Whhat is the benefit", "What is the benefit"), ("cross and Bay:", "cross and say:"),
                 ("all ani mals", "all animals"), ("Thy hountiful", "Thy bountiful"),
                 ("inculeates", "inculcates"), ("the Tord's", "the Lord's"), ("hegotten", "begotten"),
                 ("no baptiam", "no baptism"), ("helieves", "believes"), ("Wicked Foc", "Wicked Foe"),
                 ("is tanght", "is taught"), ("trihute", "tribute")):
        b = b.replace(a, z)
    return b


def catechism_post(text):
    """Each part's title, now its section heading, is taken out of the text below it."""
    title = r"  <p>(?:[IVX]+\. [A-Z' ]+[,.]|\[Appendix I+\.\]|TABLE OF DUTIES,)</p>\n"
    text = re.sub(rf'(<h2 class="lib-section__title">[^<]*</h2>\n)(?:{title})+', r"\1", text)
    salute = ("<p><em>Martin Luther</em> to All Faithful and Godly Pastors and Preachers: Grace, Mercy, "
              "and Peace in Jesus Christ, our Lord.</p>")    # a <div> on the page, which blocks_of skips
    return text.replace('Preface of Dr. Martin Luther</h2>\n', f'Preface of Dr. Martin Luther</h2>\n  {salute}\n', 1)


def vatican_sections():
    v = VATICAN
    return [("Dogmatic Constitution on the Catholic Faith (Dei Filius)", f"{v}/Part 1/Prologue",
             [(f"Chapter {r}. {t}", f"{v}/Part 1/Chapter {n}") for n, r, t in VAT_CH1]),
            ("Canons of the Constitution on the Catholic Faith", None,
             [(f"{r}. {t}", f"{v}/Part 2/Chapter {n}") for n, r, t in VAT_CH1]),
            ("First Dogmatic Constitution on the Church of Christ (Pastor Aeternus)",
             f"{v}/Part 3/Prologue",
             [(f"Chapter {r}. {t}", f"{v}/Part 3/Chapter {n}") for n, r, t in VAT_CH3])]


VAT_CH1 = [(1, "I", "Of God the Creator of All Things"), (2, "II", "Of Revelation"),
           (3, "III", "Of Faith"), (4, "IV", "Of Faith and Reason")]
VAT_CH3 = [(1, "I", "Of the Institution of the Apostolic Primacy in Blessed Peter"),
           (2, "II", "Of the Perpetuity of the Primacy of Blessed Peter in the Roman Pontiffs"),
           (3, "III", "Of the Power and Nature of the Primacy of the Roman Pontiff"),
           (4, "IV", "Concerning the Infallible Teaching of the Roman Pontiff")]


WORKS = {
    # 2026-12-19: the CCEL text was Smith's 1994 translation (under copyright, and without the
    # Preface and the Table of Duties); the Triglot is complete and public domain.
    "luther-small-catechism": dict(
        sections=lambda: [("Preface of Dr. Martin Luther", TRIGLOT_SC, [])],
        fix=catechism_fix, drop=["The Small Catechism"],
        post=catechism_post,
        split=[("I. The Ten Commandments", "I. THE TEN COMMANDMENTS,"),
               ("II. The Creed", "II. THE CREED,"),
               ("III. The Lord’s Prayer", "III. THE LORD'S PRAYER,"),
               ("IV. The Sacrament of Holy Baptism", "IV. THE SACRAMENT OF HOLY BAPTISM,"),
               ("V. How the Unlearned Should Be Taught to Confess", "V. HOW THE UNLEARNED"),
               ("VI. The Sacrament of the Altar", "VI. THE SACRAMENT OF THE ALTAR,"),
               ("Appendix I. Morning and Evening Prayers; Grace at Table", "[Appendix I.]"),
               ("Appendix II. The Table of Duties", "[Appendix II.]")],
        edition="Concordia Triglotta (Concordia, 1921), English text, complete with the Preface "
                "and the Table of Duties", source="Wikisource, Concordia Triglotta"),
    # 2026-12-19: the old file quoted Tanner's 1990 translation (under copyright) and was partial.
    "vatican-i": dict(
        sections=vatican_sections, drop=[VATICAN] + [t for _, _, t in VAT_CH1 + VAT_CH3],
        edition="Ed. Vincent McNabb (Benziger, 1907), both dogmatic constitutions with their "
                "canons; the editor's introduction and chronology left out",
        source="Wikisource, The Decrees of the Vatican Council"),
    "trent-council": dict(
        sections=trent_sections, drop=[TRENT],
        edition="Tr. Theodore Alois Buckley (Routledge, 1851), the summons and all twenty-five "
                "sessions", source="Wikisource, Canons and Decrees of the Council of Trent"),
    "rerum-novarum": dict(
        sections=lambda: [("I. The Social Question", "The Great Encyclical Letters of Pope Leo XIII/"
                           "The Condition of the Working Classes", [])],
        split=[("II. Against Socialism — The Right to Private Property", "To remedy these wrongs"),
               ("III. The Church and Social Harmony", "We approach the subject with confidence"),
               ("IV. The Role of the State", "It cannot, however, be doubted"),
               ("V. Workers\u2019 Associations", "In the last place")],
        edition="The translation in The Great Encyclical Letters of Pope Leo XIII (Benziger, 1903), "
                "with its notes", source="Wikisource, The Great Encyclical Letters of Pope Leo XIII"),
    "hus-the-church": dict(
        sections=hus_sections, drop=["De Ecclesia", "The Church"],
        edition="Tr. David S. Schaff (Scribner, 1915), all twenty-three chapters; the translator's "
                "introduction left out", source="Wikisource, De Ecclesia. The Church (1915)"),
    "henderson-select-documents": dict(
        sections=henderson_sections, drop=[HEN],
        edition="Ed. and tr. Ernest F. Henderson (Bell, 1892; 1903 printing), the four books of "
                "documents", source="Wikisource, Select Historical Documents of the Middle Ages"),
}

CATALOG = {
    "hus-the-church": dict(
        abbrev="HusCh", title="The Church (De Ecclesia)", year=1413, type="apologetics",
        tradition="ecumenical", era="medieval", author="Jan Hus",
        desc="The Bohemian reformer's treatise on the church as the body of the predestined, "
             "with Christ, not the pope, as its head: the book for which the Council of Constance "
             "condemned and burned him in 1415, and which Luther later read with astonishment."),
    "henderson-select-documents": dict(
        abbrev="HendSD", title="Select Historical Documents of the Middle Ages", year=1892,
        type="history", tradition="ecumenical", era="modern", author="Ernest F. Henderson",
        desc="Charters, laws, bulls and letters in English: Magna Carta, the Donation of "
             "Constantine, the Rule of St. Benedict, the Dictatus Papae, Canossa, the Concordat of "
             "Worms, Clericis Laicos and Unam Sanctam, the Golden Bull."),
}


def update_index(built):
    gut.update_index.__globals__["hist"].WORKS.update(WORKS)
    gut.update_index.__globals__["hist"].CATALOG.update(CATALOG)
    gut.hist.update_index({w: n for w, n in built.items() if w in CATALOG})
    p = os.path.join(LIB, "index.json")            # works already in the catalog: keep their entry
    idx = json.loads(open(p, encoding="utf-8").read())
    for e in idx:
        if e["id"] in built and e["id"] not in CATALOG:
            e.update(html_url=f"{e['id']}.html", totalSections=built[e["id"]],
                     edition=WORKS[e["id"]]["edition"], source=WORKS[e["id"]]["source"])
            e.pop("textType", None)
    open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(idx, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "fetch":
        for w in WORKS.values():
            for _, t, kids in w["sections"]():
                page(t)
                for _, k in kids:
                    page(k)
    elif cmd == "build":
        ids = sys.argv[2:] or list(WORKS)
        update_index({w: build(w) for w in ids})
    else:
        for k, c in WORKS.items():
            print(f"{k}: {CATALOG[k]['title']} — {c['edition']}")

"""Import complete public-domain texts into the library, replacing abridged or wrong files.

    python -I scripts/import-library-texts.py fetch            # download sources to the cache
    python -I scripts/import-library-texts.py build [ID ...]   # write data/library/docs|html
    python -I scripts/import-library-texts.py list             # what each ID is built from

Sources are cached in scratchpad/library-sources/ (ignored by git). Every source is a
pre-1931 (US public domain) edition; each work's edition and source go into index.json
(`edition`, `source`, `extent`) through scripts/update-library-index.py.

Why this exists: the confessions in data/library/docs/ had every article heading but were cut
short inside the articles, and html/butler-analogy.html held another book entirely
(docs/plans/library-quality-and-expansion.md, §2).

Standard library only. Downloaded files are parsed as data, never executed.
"""
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "data", "library")
CACHE = os.path.join(ROOT, "scratchpad", "library-sources")
UA = "library-import/1.0 (offline Bible study site; contact via repository)"

CREEDS_JSON = "https://raw.githubusercontent.com/NonlinearFruit/Creeds.json/master/creeds/{}.json"
WIKISOURCE = ("https://en.wikisource.org/w/api.php?action=parse&prop=text&format=json&page={}")
SOURCES = {
    "wcf.json": CREEDS_JSON.format("westminster_confession_of_faith"),
    "wlc.json": CREEDS_JSON.format("westminster_larger_catechism"),
    "lbc.json": CREEDS_JSON.format("london_baptist_1689"),
    "dort.json": CREEDS_JSON.format("canons_of_dort"),
    "schaff-creeds3.xml": "https://ccel.org/ccel/s/schaff/creeds3.xml",
    "augsburg.txt": "https://www.gutenberg.org/cache/epub/275/pg275.txt",
    "smalcald.txt": "https://www.gutenberg.org/cache/epub/273/pg273.txt",
    "butler.txt": "https://www.gutenberg.org/cache/epub/53346/pg53346.txt",
    "39-articles.json": WIKISOURCE.format(urllib.parse.quote(
        "Book of Common Prayer (1863)/Articles of Religion")),
    "dordrecht.json": WIKISOURCE.format(urllib.parse.quote("Dordrecht Confession of Faith")),
    "mcglothlin.txt": "https://archive.org/download/cu31924029452566/cu31924029452566_djvu.txt",
}

# What each library ID is built from, for index.json and for `list`.
EDITIONS = {
    "westminster-confession": (
        "Original 1647 text (the American revision of 1788 alters XX.4, XXIII.3 and XXXI.1–2), "
        "with the Assembly's proof texts", "Creeds.json, transcribed from The Humble Advice of "
        "the Assembly of Divines (1647), archive.org humbleadviceofas00west"),
    "westminster-larger-catechism": (
        "Original 1647/48 text with the Assembly's proof texts",
        "Creeds.json, transcribed from the 1648 printing, archive.org humbleadviceofas200west"),
    "london-baptist-confession": (
        "Text of 1677/1689, original spelling and capitals",
        "Creeds.json, transcribed from the 1689 printing"),
    "canons-of-dort": (
        "The older English translation, with the Rejection of Errors",
        "Creeds.json (apostles-creed.org edition of the public-domain translation)"),
    "belgic-confession": (
        "Revision of the Synod of Dort (1619); English of the Reformed (Dutch) Church in America; "
        "proof texts from the French text of 1580 (its Psalm references left out: French "
        "Psalm verse numbers differ from English)",
        "Schaff, The Creeds of Christendom, vol. III (1877), CCEL"),
    "39-articles": (
        "The Articles as printed in the Book of Common Prayer (1863 printing of the 1662 book)",
        "Wikisource, Book of Common Prayer (1863)/Articles of Religion"),
    "augsburg-confession": (
        "Translation of the Latin text, Bente and Dau, Triglot Concordia (1921)",
        "Project Gutenberg #275"),
    "smalcald-articles": (
        "Bente and Dau, Triglot Concordia (1921)", "Project Gutenberg #273"),
    "dordrecht-confession": (
        "Translated by Joseph F. Sohm, Martyrs Mirror (1886)",
        "Wikisource, Dordrecht Confession of Faith"),
    "schleitheim-confession": (
        "English of Zwingli's 1527 Latin version, W. J. McGlothlin, Baptist Confessions of Faith "
        "(1911), pp. 3–9; Sattler's covering letter is not in this version",
        "archive.org cu31924029452566"),
    "butler-analogy": (
        "Butler's text of 1736 (Advertisement, Introduction, Parts I–II, Dissertations), "
        "ed. Howard Malcolm (1860); the editor's introduction, outline and indexes are left out",
        "Project Gutenberg #53346"),
}

# ── Bible references ──────────────────────────────────────────────────────────────────────
OSIS = ("Gen Exod Lev Num Deut Josh Judg Ruth 1Sam 2Sam 1Kgs 2Kgs 1Chr 2Chr Ezra Neh Esth Job "
        "Ps Prov Eccl Song Isa Jer Lam Ezek Dan Hos Joel Amos Obad Jonah Mic Nah Hab Zeph Hag "
        "Zech Mal Matt Mark Luke John Acts Rom 1Cor 2Cor Gal Eph Phil Col 1Thess 2Thess 1Tim "
        "2Tim Titus Phlm Heb Jas 1Pet 2Pet 1John 2John 3John Jude Rev").split()
SHORT = {"Gen": "Gen.", "Exod": "Exod.", "Lev": "Lev.", "Num": "Num.", "Deut": "Deut.",
         "Josh": "Josh.", "Judg": "Judg.", "1Sam": "1 Sam.", "2Sam": "2 Sam.", "1Kgs": "1 Kings",
         "2Kgs": "2 Kings", "1Chr": "1 Chron.", "2Chr": "2 Chron.", "Neh": "Neh.", "Esth": "Esth.",
         "Ps": "Ps.", "Prov": "Prov.", "Eccl": "Eccl.", "Song": "Song", "Isa": "Isa.",
         "Jer": "Jer.", "Lam": "Lam.", "Ezek": "Ezek.", "Dan": "Dan.", "Hos": "Hos.",
         "Obad": "Obad.", "Mic": "Mic.", "Nah": "Nah.", "Hab": "Hab.", "Zeph": "Zeph.",
         "Hag": "Hag.", "Zech": "Zech.", "Mal": "Mal.", "Matt": "Matt.", "Rom": "Rom.",
         "1Cor": "1 Cor.", "2Cor": "2 Cor.", "Gal": "Gal.", "Eph": "Eph.", "Phil": "Phil.",
         "Col": "Col.", "1Thess": "1 Thess.", "2Thess": "2 Thess.", "1Tim": "1 Tim.",
         "2Tim": "2 Tim.", "Phlm": "Philem.", "Heb": "Heb.", "Jas": "James", "1Pet": "1 Pet.",
         "2Pet": "2 Pet.", "1John": "1 John", "2John": "2 John", "3John": "3 John", "Rev": "Rev."}
_NAMES = None


def book_name(osis):
    global _NAMES
    if _NAMES is None:
        books = json.load(open(os.path.join(ROOT, "data", "bible", "books.json"), encoding="utf-8"))
        books.sort(key=lambda b: b["bookNumber"])
        _NAMES = {o: b["name"] for o, b in zip(OSIS, books[:66])}
        _NAMES["Ps"] = "Psalm"  # the form the existing library uses
    return _NAMES.get(osis)


def ref_link(book, ch, v, ech=None, ev=None):
    """One <a class="ref">; book is an OSIS id. Returns '' for an unknown book."""
    name = book_name(book)
    if not name:
        return ""
    data = f"{name} {ch}:{v}"
    disp = f"{SHORT.get(book, book)} {ch}:{v}"
    if ev and (ech is None or ech == ch):
        if ev != v:
            data += f"-{ev}"; disp += f"–{ev}"
    elif ev and ech:
        data += f"-{ech}:{ev}"; disp += f"–{ech}:{ev}"
    return f'<a class="ref" data-ref="{data}">{disp}</a>'


def osis_link(r):
    """'Ps.73.24-Ps.73.28' / 'Rom.1.32-Rom.2.1' / 'Heb.1.1' → link."""
    m = re.match(r"^(\w+)\.(\d+)\.(\d+)(?:-(\w+)\.(\d+)\.(\d+))?$", r.strip())
    if not m:
        return ""
    b, c, v, _, c2, v2 = m.groups()
    return ref_link(b, int(c), int(v), int(c2) if c2 else None, int(v2) if v2 else None)


def parsed_links(parsed):
    """Schaff/CCEL parsed="|Isa|40|28|0|0" (several joined by ';') → [link, ...]."""
    out = []
    for one in parsed.split(";"):
        p = one.strip().strip("|").split("|")
        if len(p) < 5 or not all(x.isdigit() for x in p[1:5]):
            continue
        b, c, v, c2, v2 = p[0], int(p[1]), int(p[2]), int(p[3]), int(p[4])
        if v:
            link = ref_link(b, c, v, c2 or None, v2 or None)
            if link:
                out.append(link)
    return out


def parsed_link(parsed):
    return "; ".join(parsed_links(parsed))


def printed_chapters(text):
    """Chapter numbers a printed citation names: 'Psa. cxix. 11' → {119}; 'Rom. 3:1' → {3}."""
    found = set()
    for tok in re.findall(r"\b([ivxlc]+)\b\.?|(\d+)\s*[:.]", text, re.I):
        r, a = tok
        if r:
            try:
                found.add(unroman(r))
            except KeyError:
                pass
        elif a:
            found.add(int(a))
    return found


def scrip_links(el):
    """Links for one <scripRef …>text</scripRef>, keeping only those whose chapter matches the
    printed text: CCEL's machine `parsed` value is sometimes wrong ('Psa. cxix. 11' is parsed
    as Ps 19:11 and Ps 50)."""
    m = re.search(r'parsed="([^"]*)"', el)
    if not m:
        return []
    shown = re.sub(r"<[^>]+>", "", el)
    chs = printed_chapters(shown)
    out = []
    for link in parsed_links(m.group(1)):
        ch = int(re.search(r'data-ref="[^"]*?(\d+):', link).group(1))
        if not chs or ch in chs:
            out.append(link)
    return out


# ── Text helpers ──────────────────────────────────────────────────────────────────────────
ROMAN = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"),
         (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]


def roman(n):
    out = ""
    for v, s in ROMAN:
        while n >= v:
            out += s; n -= v
    return out


def unroman(s):
    vals = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    s = s.upper(); total = 0
    for i, ch in enumerate(s):
        v = vals[ch]
        total += -v if i + 1 < len(s) and vals[s[i + 1]] > v else v
    return total


SMALL = {"a", "an", "and", "as", "at", "but", "by", "for", "from", "in", "into", "nor", "of",
         "on", "or", "the", "to", "unto", "upon", "with"}


def title_case(s):
    words = s.lower().split()
    out = []
    for i, w in enumerate(words):
        core = w.strip(".,;:")
        out.append(w if (i and core in SMALL) else w[:1].upper() + w[1:])
    t = " ".join(out)
    return re.sub(r"\bgod\b", "God", t).rstrip(".")


def esc(s):
    return html.escape(s, quote=False)


def inline_html(fragment, keep_refs=True):
    """Reduce a source HTML fragment to the library's inline set: <em>, <strong>, ref links."""
    s = re.sub(r"<(style|script)\b.*?</\1>", "", fragment, flags=re.S)
    s = re.sub(r"<note\b.*?</note>", "", s, flags=re.S)
    s = re.sub(r"<link[^>]*>", "", s)
    # Wikisource drop capitals: <span class="dropinitial…">…G…</span></span></span>ENERAL
    s = re.sub(r'<span class="dropinitial[^"]*">.*?<span class="dropinitial-initial">(\w)</span>'
               r"\s*</span>\s*</span>", r"\1", s, flags=re.S)
    keep = []

    def stash(x):
        keep.append(x); return f"\x00{len(keep) - 1}\x00"
    if keep_refs:
        # a scripRef whose machine reading disagrees with its printed text stays as plain text
        s = re.sub(r"<scripRef\b.*?</scripRef>",
                   lambda m: stash("; ".join(scrip_links(m.group(0))))
                   if scrip_links(m.group(0)) else esc(re.sub(r"<[^>]+>", "", m.group(0))),
                   s, flags=re.S)
    s = re.sub(r"<(i|em)\b[^>]*>", lambda m: stash("<em>"), s)
    s = re.sub(r"</(i|em)>", lambda m: stash("</em>"), s)
    s = re.sub(r"<(b|strong)\b[^>]*>", lambda m: stash("<strong>"), s)
    s = re.sub(r"</(b|strong)>", lambda m: stash("</strong>"), s)
    s = re.sub(r"<[^>]+>", "", s)
    s = esc(html.unescape(s))
    s = re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"<em>\s*</em>|<strong>\s*</strong>", "", s)
    return fix_scan(s)


def fix_scan(s):
    """CCEL's scan of Schaff reads some v's as l’ ('Persel’erance', 'Gol’ernment')."""
    return re.sub(r"(?<=[A-Za-z])([lL])’(?=[A-Za-z])",
                  lambda m: "v" if m.group(1) == "l" else "V", s)


def first_word_caps(s):
    """'GENERAL Councils' → 'General Councils' (a drop-cap opening set in capitals)."""
    return re.sub(r"^([A-Z])([A-Z]{2,})\b", lambda m: m.group(1) + m.group(2).lower(), s)


def gutenberg_body(txt):
    a = txt.find("*** START OF"); a = txt.find("\n", a) + 1
    b = txt.find("*** END OF")
    return txt[a:b].replace("\r\n", "\n")


def gut_inline(s):
    s = esc(s)
    s = re.sub(r"_([^_]+)_", r"<em>\1</em>", s)
    s = re.sub(r"=([^=]+)=", r"<strong>\1</strong>", s)
    return re.sub(r"\s+", " ", s).strip()


def paragraphs(block):
    return [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", block) if p.strip()]


def plain(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


# ── Renderers (the classes the existing JSON docs use) ───────────────────────────────────────
def refs_text(groups):
    """groups: list of (marker or None, [link, ...]) → '(<sup>a</sup> link; link · …)'."""
    parts = []
    for mark, links in groups:
        links = [l for l in links if l]
        if not links:
            continue
        parts.append((f"<sup>{mark}</sup> " if mark else "") + "; ".join(links))
    return f'({" · ".join(parts)})' if parts else ""


def refs_span(groups):
    t = refs_text(groups)
    return f' <span class="lib-refs">{t}</span>' if t else ""


def article(num, text_html, groups=()):
    return (f'<div class="lib-article"><div class="lib-article__num">{num}</div>'
            f'<div class="lib-article__text">{text_html}{refs_span(groups)}</div></div>')


def chapter(idx, heading, body_parts, sub=None):
    inner = "\n".join(body_parts)
    return (f'<section class="lib-chapter" id="ch{idx}">\n'
            f'<h2 class="lib-chapter__title">{esc(heading)}</h2>\n{inner}\n</section>')


def para(h):
    return f'<p class="lib-article__text">{h}</p>'


def with_proofs(content_with_proofs, proofs):
    """Creeds.json '…inexcusable;[1] yet…' + Proofs → (html with <sup>a</sup>, ref groups)."""
    by_id = {p["Id"]: p["References"] for p in proofs or []}
    order, groups = {}, []

    def mark(m):
        i = int(m.group(1))
        if i not in order:
            order[i] = chr(ord("a") + len(order))
            groups.append((order[i], [osis_link(r) for r in by_id.get(i, [])]))
        return f"<sup>{order[i]}</sup>"
    text = esc(content_with_proofs)
    text = re.sub(r"\[(\d+)\]", mark, text)
    return text, groups


# ── Builders ─────────────────────────────────────────────────────────────────────────────
def cache(name):
    return os.path.join(CACHE, name)


def load_json(name):
    return json.load(open(cache(name), encoding="utf-8"))


def build_wcf():
    secs = []
    for ch in load_json("wcf.json")["Data"]:
        n = int(ch["Chapter"]); parts = []
        for i, s in enumerate(ch["Sections"], 1):
            t, g = with_proofs(s.get("ContentWithProofs") or s["Content"], s.get("Proofs"))
            parts.append(article(f"{roman(i)}.", t, g))
        head = f"Chapter {roman(n)} — {ch['Title'].strip().rstrip('.')}"
        secs.append({"ref": str(n), "heading": head, "html": chapter(n, head, parts)})
    return secs


def build_wlc():
    secs = []
    for q in load_json("wlc.json")["Data"]:
        n = q["Number"]
        t, g = with_proofs(q.get("AnswerWithProofs") or q["Answer"], q.get("Proofs"))
        h = (f'<div class="lib-qa" id="q{n}">\n<span class="lib-qa__num">{n}</span>\n'
             f'<p class="lib-qa__q">{esc(q["Question"])}</p>\n'
             f'<p class="lib-qa__a">{t}{refs_span(g)}</p>\n</div>')
        secs.append({"ref": str(n), "heading": f"Q{n}. {q['Question']}", "html": h})
    return secs


def build_lbc():
    secs = []
    for ch in load_json("lbc.json")["Data"]:
        n = int(ch["Chapter"])
        parts = [article(f"{s.get('Section', i)}.", esc(re.sub(r'\s+', ' ', s["Content"]).strip()))
                 for i, s in enumerate(ch["Sections"], 1)]
        head = f"Chapter {n} — {ch['Title'].strip().rstrip('.')}"
        secs.append({"ref": str(n), "heading": head, "html": chapter(n, head, parts)})
    return secs


HEADS = ["First Head of Doctrine", "Second Head of Doctrine", "Third and Fourth Heads of Doctrine",
         "Fifth Head of Doctrine"]


def build_dort():
    secs = []
    for i, ch in enumerate(load_json("dort.json")["Data"]):
        arts = [s for s in ch["Sections"] if s["Section"].startswith("A")]
        rejs = [s for s in ch["Sections"] if s["Section"].startswith("R")]
        parts = [article(f"Article {s['Section'][1:]}", esc(s["Content"].strip())) for s in arts]
        if rejs:
            parts.append('<h3 class="lib-chapter__sub">Rejection of Errors</h3>')
            parts += [article(f"{roman(int(s['Section'][1:]))}.", esc(s["Content"].strip()))
                      for s in rejs]
        head = f"{HEADS[i]} — {ch['Title'].strip().rstrip('.')}"
        secs.append({"ref": str(i + 1), "heading": head, "html": chapter(i + 1, head, parts)})
    return secs


def schaff_div(div_id):
    t = open(cache("schaff-creeds3.xml"), encoding="utf-8").read()
    m = re.search(r'<div(\d)[^>]*id="' + re.escape(div_id) + '"', t)
    return t[m.start():t.find(f"</div{m.group(1)}>", m.start())]


def build_belgic():
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", schaff_div("iv.viii"), re.S)
    arts, cur = [], None
    for row in rows:
        tds = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
        if len(tds) < 2:
            continue
        fr, en = tds[0], tds[-1]
        # tags removed without a space: small capitals split words ("A<span>rt.</span>")
        en_txt = re.sub(r"\s+", " ", html.unescape(re.sub(
            r"<[^>]+>", "", re.sub(r"<note\b.*?</note>", "", en, flags=re.S)))).strip()
        m = re.match(r"^Art\.\s*([IVXL]+)\.?$", en_txt)
        if m:
            cur = {"n": unroman(m.group(1)), "title": None, "paras": [], "proofs": []}
            arts.append(cur)
            continue
        if cur is None or not en_txt:
            continue
        if cur["title"] is None and en_txt.upper() == en_txt:
            t = re.sub(r"^OP ", "OF ", en_txt)                     # scan error in the source
            t = t.replace("CHRIST' ", "CHRIST'S ")
            cur["title"] = title_case(t); continue
        body = inline_html(en)
        if cur["paras"] and (not re.search(r"[.:;?!”\"')\]]$", plain(cur["paras"][-1]))
                             or re.match(r"^[a-z(]", en_txt)):
            cur["paras"][-1] += " " + body
        else:
            cur["paras"].append(body)
        for el in re.findall(r"<scripRef\b.*?</scripRef>", fr, re.S):
            for link in scrip_links(el):
                # French Bibles count a psalm's title as verse 1, so these are off by one
                # against English Bibles: left out rather than shifted by guesswork.
                if 'data-ref="Psalm ' in link:
                    continue
                if link not in cur["proofs"]:
                    cur["proofs"].append(link)
    secs = []
    for a in arts:
        parts = [para(p) for p in a["paras"]]
        if a["proofs"]:
            parts.append(f'<p class="lib-refs">({"; ".join(a["proofs"])})</p>')
        head = f"Article {a['n']} — {a['title']}"
        secs.append({"ref": str(a["n"]), "heading": head, "html": chapter(a["n"], head, parts)})
    return secs


def wikisource_html(name):
    return load_json(name)["parse"]["text"]["*"]


def build_39():
    h = wikisource_html("39-articles.json")
    pat = re.compile(r'<div class="wst-center[^"]*">\s*<p>\s*([IVXL]+)\.\s*(.*?)</p>\s*</div>', re.S)
    heads = list(pat.finditer(h))
    secs = []
    for i, m in enumerate(heads):
        n = unroman(m.group(1)); title = plain(m.group(2)).rstrip(".")
        end = heads[i + 1].start() if i + 1 < len(heads) else len(h)
        body = h[m.end():end]
        if i + 1 == len(heads):  # stop the last article at the next centred block
            cut = re.search(r'<div class="wst-center|<table|<div class="printfooter', body)
            body = body[:cut.start()] if cut else body
        head = f"Article {roman(n)} — {title}"
        secs.append({"ref": str(n), "heading": head, "html": chapter(n, head, blocks_39(body))})
    return secs


def blocks_39(body):
    """Paragraphs, centred sub-headings, and the lists (canonical books, homilies) in order."""
    body = re.sub(r"<style\b.*?</style>", "", body, flags=re.S)
    out = []
    tok = re.compile(r'<div class="wst-center[^"]*">\s*<p>(.*?)</p>\s*</div>|<ol>(.*?)</ol>'
                     r'|<div class="poem">\s*<p>(.*?)</p>\s*</div>|<p>(.*?)</p>', re.S)
    for m in tok.finditer(body):
        sub, ol, poem, p = m.groups()
        if sub is not None:
            t = plain(sub)
            if t:
                out.append(f'<h3 class="lib-chapter__sub">{esc(t[:1] + t[1:].lower())}</h3>')
        elif ol is not None:
            items = [inline_html(li) for li in re.findall(r"<li>(.*?)</li>", ol, re.S)]
            items = [re.sub(r"^(\w)\s+(\w)", r"\1\2", first_word_caps(i)) for i in items if i]
            out.append("<ol>" + "".join(f"<li>{i}</li>" for i in items) + "</ol>")
        elif poem is not None:
            lines = [inline_html(x) for x in re.split(r"<br\s*/?>", poem)]
            lines = [first_word_caps(re.sub(r"^(\w)\s+(\w)", r"\1\2", x)) for x in lines if x]
            out.append("<ul>" + "".join(f"<li>{x}</li>" for x in lines) + "</ul>")
        else:
            t = first_word_caps(inline_html(p))
            if t:
                out.append(para(t))
    return out


def build_dordrecht():
    h = wikisource_html("dordrecht.json")
    h = re.sub(r'<div id="toc".*?</ul>\s*</div>', "", h, flags=re.S)
    heads = list(re.finditer(r"<h2[^>]*>(.*?)</h2>", h, re.S))
    secs = []
    intro = [inline_html(p) for p in re.findall(r"<p>(.*?)</p>", h[:heads[0].start()], re.S)]
    intro = [p for p in intro if len(p) > 40]
    for i, m in enumerate(heads):
        title = plain(m.group(1))
        end = heads[i + 1].start() if i + 1 < len(heads) else len(h)
        ps = [inline_html(p) for p in re.findall(r"<p>(.*?)</p>", h[m.end():end], re.S)]
        ps = [p for p in ps if p]
        if not ps or title.lower() in ("external links", "references", "notes", "see also"):
            continue
        mm = re.match(r"^([IVXL]+)\.\s*(.*)$", title)
        n = unroman(mm.group(1)) if mm else len(secs) + 1
        head = f"Article {mm.group(1)} — {mm.group(2)}" if mm else title
        if i == 0 and intro:
            ps = intro + ps
        secs.append({"ref": str(n), "heading": head,
                     "html": chapter(len(secs) + 1, head, [para(p) for p in ps])})
    return secs


def gut_sections(body, heads, inline=gut_inline):
    """Split Gutenberg body at line positions; heads: [(line_regex, heading_fn)] in order."""
    lines = body.split("\n")
    marks = []
    for i, ln in enumerate(lines):
        for rx, fn in heads:
            m = re.match(rx, ln.strip())
            if m:
                marks.append((i, fn(m))); break
    out = []
    for k, (i, head) in enumerate(marks):
        j = marks[k + 1][0] if k + 1 < len(marks) else len(lines)
        ps = [inline(p) for p in paragraphs("\n".join(lines[i + 1:j]))]
        out.append((head, [p for p in ps if p]))
    return out


def build_augsburg():
    body = gutenberg_body(open(cache("augsburg.txt"), encoding="utf-8").read())
    body = body[body.find("PREFACE TO THE EMPEROR"):]
    heads = [(r"^PREFACE TO THE EMPEROR CHARLES V\.$", lambda m: "Preface to the Emperor Charles V"),
             (r"^Article ([IVXL]+): (.*?)\.?$",
              lambda m: f"Article {m.group(1)} — {m.group(2)}"),
             (r"^ARTICLES IN WHICH ARE REVIEWED THE ABUSES WHICH HAVE BEEN CORRECTED\.$",
              lambda m: "Articles in Which Are Reviewed the Abuses Which Have Been Corrected")]
    secs = []
    for k, (head, ps) in enumerate(gut_sections(body, heads)):
        ps = [p for p in ps if not re.match(r"^(End of|\*\*\*)", p)]
        mm = re.match(r"^Article ([IVXL]+)", head)
        ref = str(unroman(mm.group(1))) if mm else ("pref" if k == 0 else "abuses")
        secs.append({"ref": ref, "heading": head,
                     "html": chapter(k + 1, head, [para(p) for p in ps])})
    return secs


def build_smalcald():
    body = gutenberg_body(open(cache("smalcald.txt"), encoding="utf-8").read())
    body = body[body.find("THE SMALCALD ARTICLES"):]
    heads = [(r"^THE SMALCALD ARTICLES$", lambda m: "Preface of Dr. Martin Luther"),
             (r"^THE FIRST PART\.?$", lambda m: "Part I — The Sublime Articles of the Divine Majesty"),
             (r"^THE SECOND PART\.?$",
              lambda m: "Part II, Article I — The Office and Work of Jesus Christ, or Our Redemption"),
             (r"^Article ([IVX]+): (.*?)\.?$", lambda m: f"Part II, Article {m.group(1)} — {m.group(2)}"),
             (r"^THE THIRD PART OF THE ARTICLES\.?$", lambda m: "Part III — Articles for Discussion"),
             (r"^([IVX]+)\. ((?:Of|How) .{3,70}?)\.?$",
              lambda m: f"Part III, {m.group(1)} — {m.group(2)}")]
    secs = []
    for k, (head, ps) in enumerate(gut_sections(body, heads)):
        if not ps:
            continue
        secs.append({"ref": str(len(secs) + 1), "heading": head,
                     "html": chapter(len(secs) + 1, head, [para(p) for p in ps])})
    return secs


SCHLEITHEIM_FIX = {"sms": "sins", "wish_ to": "wish to", "Afore- over": "Moreover",
                   "Afore-over": "Moreover", "frorn": "from", "Pontif.": "Pontiff."}


def build_schleitheim():
    txt = open(cache("mcglothlin.txt"), encoding="utf-8").read()
    a = txt.find('" The Articles, which we have drawn up')
    b = txt.find("II. Other Articles from Bern")
    concl_a = txt.find("Dear brethren and sisters, these are the articles")
    concl_b = txt.find("A copy is also found in Bern")
    def clean(block):
        lines = [ln for ln in block.split("\n")
                 if not re.match(r"^\s*(\d+\s+)?(Baptist Confessions of Faith|The Anabaptists)(\s+\d+)?\s*$", ln)]
        s = "\n".join(lines)
        s = re.sub(r"(\w)- *\n\s*(\w)", r"\1\2", s)          # rejoin words split at line ends
        s = re.sub(r"\s*\n\s*", " ", s)
        for k, v in SCHLEITHEIM_FIX.items():
            s = s.replace(k, v)
        s = re.sub(r"\s\d+ Baptist Confessio ?ns of Faith\s", " ", s)   # a running head
        s = s.replace("■ ", "")
        s = re.sub(r"\s+([:;,.!?])", r"\1", s)                          # 'Christ :' → 'Christ:'
        s = re.sub(r"(^|\s)' (\w)", r"\1'\2", s)                        # "' Behold" → "'Behold"
        return re.sub(r"\s+", " ", s).strip()
    body = clean(txt[a:b]).strip('" ')
    concl = clean(txt[concl_a:concl_b])
    parts = re.split(r"\s(?=(?:First learn concerning|Second|Third|Fourth|Fifth|Sixth|Seventh)\s?:? )", body)
    names = ["Preamble", "I. Baptism", "II. The Ban", "III. The Breaking of Bread",
             "IV. Separation from Evil", "V. Shepherds in the Church", "VI. The Sword", "VII. The Oath"]
    secs = []
    for i, p in enumerate(parts):
        p = p.strip().rstrip('"').strip()
        secs.append({"ref": str(i), "heading": names[i] if i < len(names) else f"Part {i}",
                     "html": chapter(i + 1, names[i] if i < len(names) else f"Part {i}",
                                     [para(esc(p))])})
    secs.append({"ref": "concl", "heading": "Conclusion (from the Pressburg manuscript)",
                 "html": chapter(len(secs) + 1, "Conclusion (from the Pressburg manuscript)",
                                 [para(esc(concl))])})
    return secs


# Butler → v2 HTML (html/butler-analogy.html), footnotes restored as <aside class="lib-fn">.
def build_butler():
    body = gutenberg_body(open(cache("butler.txt"), encoding="utf-8").read())
    fn_at = body.find("\nFOOTNOTES\n")
    notes_txt = body[fn_at:body.find("INDEX TO PART I", fn_at)] if fn_at > 0 else ""
    notes = {}
    for m in re.finditer(r"^\[(\d+)\]\s+(.*?)(?=^\[\d+\]|\Z)", notes_txt, re.S | re.M):
        notes[int(m.group(1))] = gut_inline(m.group(2))
    # Butler's own text begins at the Advertisement, after the editor's outline ("Conspectus").
    start = body.find("Advertisement prefixed to the First Edition.")
    text = body[start:fn_at]
    stop = re.search(r"^INDEX TO PART I\.?$", text, re.M)
    text = text[:stop.start()] if stop else text
    lines = text.split("\n")
    sections, cur, part = [], None, ""
    for ln in lines:
        s = ln.strip()
        head = None
        if s == "Advertisement prefixed to the First Edition.":
            head = "Advertisement Prefixed to the First Edition"
        elif s == "Advertisement." and not part:
            head = "Dissertations — Advertisement"
        elif re.match(r"^INTRODUCTION\.$", s):
            head = "Introduction"
        elif re.match(r"^PART (I|II)\.$", s):
            part = s.rstrip("."); continue
        elif re.match(r"^CHAPTER ([IVX]+)\.(\[\d+\])?$", s):
            head = f"{part.title().replace('Ii', 'II')}, Chapter {re.match(r'^CHAPTER ([IVX]+)', s).group(1)}"
            fn = re.search(r"\[\d+\]", s)
            if fn:  # a note on the chapter heading: it goes before the first paragraph
                cur = {"head": head, "lines": [], "lead": fn.group(0)}; sections.append(cur)
                continue
        elif s == "CONCLUSION." and part:
            head = f"{part.title().replace('Ii', 'II')}, Conclusion"
        elif s == "DISSERTATIONS.":
            part = ""; continue
        elif re.match(r"^DISSERTATION (I|II)\.$", s):
            head = f"Dissertation {s.split()[1].rstrip('.')}"
        if head:
            cur = {"head": head, "lines": []}; sections.append(cur)
        elif cur is not None:
            cur["lines"].append(ln)
    out = []
    for sec in sections:
        ps = paragraphs("\n".join(sec["lines"]))
        # the first all-caps paragraph after a chapter heading is its title; a footnote marker
        # in it moves to the start of the first paragraph
        lead = sec.get("lead", "")
        if ps and re.sub(r"\[\d+\]", "", ps[0]).upper() == re.sub(r"\[\d+\]", "", ps[0]) \
                and len(ps[0]) < 300 and not ps[0].startswith("["):
            marks = re.findall(r"\[\d+\]", ps[0])
            sec["head"] += " — " + title_case(re.sub(r"\[\d+\]", "", ps[0]))
            lead += "".join(marks); ps = ps[1:]
        if lead and ps:
            ps[0] = lead + " " + ps[0]
        used, html_ps = [], []
        for p in ps:
            h = gut_inline(p)
            def mark(m):
                n = int(m.group(1))
                if n in notes:
                    used.append(n)
                    return f'<sup><span class="lib-fn__marker">{n}</span></sup>'
                return ""
            h = re.sub(r"\[(\d+)\]", mark, h)
            html_ps.append(f"  <p>{h}</p>")
        asides = [f'  <aside class="lib-fn"><p><sup>{n}</sup> {notes[n]}</p></aside>' for n in used]
        head = esc(sec["head"])
        out.append(f'<section data-heading="{head}">\n  <h2 class="lib-section__title">{head}</h2>\n'
                   + "\n".join(html_ps + asides) + "\n</section>")
    return "\n\n".join(out) + "\n"


def build_schaff_articles(div_id, proofs):
    """Schaff English-only creeds: centred bold '<p>IV. OF THE HOLY GHOST.</p>' then body
    paragraphs. With proofs, each <note> of Scripture becomes a lettered proof group."""
    b = schaff_div(div_id)
    arts, cur = [], None
    for m in re.finditer(r"<p\b([^>]*)>(.*?)</p>", b, re.S):
        attrs, inner = m.groups()
        txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", re.sub(
            r"<note\b.*?</note>", "", inner, flags=re.S)))).strip()
        txt = fix_scan(txt)
        hm = re.match(r"^([IVXL]+)\.\s+(.+?)\.?$", txt)
        if "text-align:center" in attrs and hm:
            cur = {"n": unroman(hm.group(1)), "title": title_case(hm.group(2)), "paras": [],
                   "groups": []}
            arts.append(cur); continue
        if cur is None or not txt:
            continue
        body = inner
        if proofs:
            def note(nm):
                links = [l for el in re.findall(r"<scripRef\b.*?</scripRef>", nm.group(0), re.S)
                         for l in scrip_links(el)]
                if not links:
                    return ""
                mark = chr(ord("a") + len(cur["groups"]))
                cur["groups"].append((mark, links))
                return f"\x01{mark}\x02"
            body = re.sub(r"<note\b.*?</note>", note, body, flags=re.S)
        h = inline_html(body).replace("\x01", "<sup>").replace("\x02", "</sup>")
        cur["paras"].append(h)
    secs = []
    for a in arts:
        parts = [para(p) for p in a["paras"]]
        if a["groups"]:
            parts.append(f'<p class="lib-refs">{refs_text(a["groups"])}</p>')
        head = f"Article {roman(a['n'])} — {a['title']}"
        secs.append({"ref": str(a["n"]), "heading": head, "html": chapter(a["n"], head, parts)})
    return secs


EDITIONS.update({
    "methodist-articles-of-religion": (
        "The twenty-five Articles as adopted in 1784", "Schaff, The Creeds of Christendom, vol. III "
        "(1877), CCEL"),
    "new-hampshire-confession": (
        "Text of 1833 with its proof texts", "Schaff, The Creeds of Christendom, vol. III (1877), "
        "CCEL"),
})


BUILDERS = {
    "methodist-articles-of-religion": lambda: build_schaff_articles("v.vi", proofs=False),
    "new-hampshire-confession": lambda: build_schaff_articles("v.ii.ii", proofs=True),
    "westminster-confession": build_wcf, "westminster-larger-catechism": build_wlc,
    "london-baptist-confession": build_lbc, "canons-of-dort": build_dort,
    "belgic-confession": build_belgic, "39-articles": build_39,
    "augsburg-confession": build_augsburg, "smalcald-articles": build_smalcald,
    "dordrecht-confession": build_dordrecht, "schleitheim-confession": build_schleitheim,
}


# ── Scripture references the site had added to the abridged files ──────────────────────────
# The Thirty-Nine Articles, Augsburg, Dort and the 1689 have no proof texts in these editions,
# but the old abridged files carried references per article (added for the site; they feed the
# Bible reader's verse panel). They are kept, keyed by section ref, in a tracked file and shown
# under each article as "Scripture references added for this site".
SITE_REFS = os.path.join(ROOT, "scripts", "library-site-refs.json")
CARRY = {"39-articles": "roman-article", "augsburg-confession": "arabic-article",
         "canons-of-dort": "head", "london-baptist-confession": "chapter"}


def extract_site_refs(commit="b51e08ee4"):
    """One-time: read the old abridged files from git and write SITE_REFS."""
    import subprocess
    out = {}
    for wid, mode in CARRY.items():
        old = json.loads(subprocess.run(
            ["git", "show", f"{commit}:data/library/docs/{wid}.json"], cwd=ROOT,
            capture_output=True, check=True).stdout)
        refs = {}
        for si, s in enumerate(old["sections"]):
            chunks = re.split(r"(?=<h[234][^>]*>)", s["html"])
            for ch in chunks:
                hm = re.match(r"<h[234][^>]*>(.*?)</h[234]>", ch, re.S)
                head = plain(hm.group(1)) if hm else s.get("heading", "")
                key = None
                if mode == "roman-article":
                    m = re.match(r"Article ([IVXL]+)", head); key = m and str(unroman(m.group(1)))
                elif mode == "arabic-article":
                    m = re.match(r"Articles? (\d+)", head); key = m and m.group(1)
                elif mode == "chapter":
                    m = re.match(r"Chapter (\d+)", head); key = m and m.group(1)
                elif mode == "head":
                    m = re.match(r"(First|Second|Third|Fifth)", head)
                    key = m and str({"First": 1, "Second": 2, "Third": 3, "Fifth": 4}[m.group(1)])
                if not key:
                    continue
                for dr, disp in re.findall(r'<a class="ref" data-ref="([^"]+)">(.*?)</a>', ch):
                    pair = [dr, plain(disp)]
                    if pair not in refs.setdefault(key, []):
                        refs[key].append(pair)
        out[wid] = refs
    with open(SITE_REFS, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1); f.write("\n")
    print("wrote", SITE_REFS, {k: sum(len(v) for v in d.values()) for k, d in out.items()})


def add_site_refs(wid, secs):
    if wid not in CARRY or not os.path.exists(SITE_REFS):
        return secs
    refs = json.load(open(SITE_REFS, encoding="utf-8")).get(wid, {})
    for s in secs:
        pairs = refs.get(s["ref"])
        if not pairs:
            continue
        links = "; ".join(f'<a class="ref" data-ref="{esc(d)}">{esc(t)}</a>' for d, t in pairs)
        note = (f'<p class="lib-refs" title="Not part of the historic text">'
                f'Scripture references added for this site: {links}</p>')
        s["html"] = s["html"].replace("\n</section>", f"\n{note}\n</section>")
    return secs


def fetch():
    os.makedirs(CACHE, exist_ok=True)
    for name, url in SOURCES.items():
        path = cache(name)
        if os.path.exists(path) and os.path.getsize(path) > 1000:
            continue
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
            f.write(r.read())
        print("fetched", name, os.path.getsize(path))


def build(ids):
    for wid in ids or list(BUILDERS) + ["butler-analogy"]:
        if wid == "butler-analogy":
            out = build_butler()
            open(os.path.join(LIB, "html", "butler-analogy.html"), "w", encoding="utf-8",
                 newline="\n").write(out)
            print(f"{wid}: {out.count('<section ')} sections, {len(plain(out).split()):,} words")
            continue
        path = os.path.join(LIB, "docs", f"{wid}.json")
        old = json.load(open(path, encoding="utf-8"))
        secs = add_site_refs(wid, BUILDERS[wid]())
        doc = {k: old[k] for k in ("id", "abbrev", "title", "year", "type") if k in old}
        doc["totalSections"] = len(secs)
        doc["sections"] = secs
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write("\n")
        words = sum(len(plain(s["html"]).split()) for s in secs)
        print(f"{wid}: {len(secs)} sections, {words:,} words")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "fetch":
        fetch()
    elif cmd == "build":
        build(sys.argv[2:])
    elif cmd == "extract-site-refs":
        extract_site_refs()
    else:
        for k, (ed, src) in EDITIONS.items():
            print(f"{k}\n    {ed}\n    {src}")

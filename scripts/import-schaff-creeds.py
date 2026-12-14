"""Wave 1 of the library expansion: the rest of Schaff's *Creeds of Christendom*.

    python -I scripts/import-schaff-creeds.py build [ID ...]
    python -I scripts/import-schaff-creeds.py list

Four English texts from Schaff, The Creeds of Christendom (4th ed., 1877, 1905, 1919; CCEL
ThML, cached in scratchpad/library-sources/): the Irish Articles (1615), the Second Helvetic
Confession (1566; English text from the appendix to vol. III), the Formula of Concord (the
Epitome, English column of Schaff's Latin-English table) and Philaret's Longer Catechism of
the Orthodox Church (1839). Schaff prints the headings of these documents as centred
paragraphs, not as divisions, so each has a small reader of its own here. Schaff's
introductions are left out; notes on the English text are kept as <aside class="lib-fn">.

Mogila's Orthodox Confession is in Schaff only in Greek and Latin, and the Confession of
Dositheus is already in the library (jerusalem-1672).

Plan: docs/plans/library-quality-and-expansion.md §5, wave 1.
"""
import html
import importlib.util
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "data", "library")
CACHE = os.path.join(ROOT, "scratchpad", "library-sources")


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "scripts", file))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


lt = _load("lt", "import-library-texts.py")
hist = _load("hist", "import-library-history.py")
esc, roman, unroman, title_case = lt.esc, lt.roman, lt.unroman, lt.title_case

SRC = {"creeds2": os.path.join(CACHE, "ccel", "schaff_creeds2.xml"),
       "creeds3": os.path.join(CACHE, "schaff-creeds3.xml")}


def div(src, did):
    t = open(SRC[src], encoding="utf-8").read()
    m = re.search(r'<div(\d)[^>]*id="' + re.escape(did) + '"', t)
    return t[m.start():t.find(f"</div{m.group(1)}>", m.start())]


def plain(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", re.sub(
        r"<note\b.*?</note>", "", h, flags=re.S)))).strip()


class Notes:
    """Notes on the English text, numbered per section, as lib-fn asides."""

    def __init__(self):
        self.items = []

    def mark(self, frag):
        def rep(m):
            body = " ".join(lt.inline_html(p) for p in re.findall(r"<p\b[^>]*>(.*?)</p>", m.group(1), re.S)) \
                or lt.inline_html(m.group(1))
            self.items.append(body)
            return f"\x01{len(self.items)}\x02"
        frag = re.sub(r"<note\b[^>]*>(.*?)</note>", rep, frag, flags=re.S)
        h = lt.inline_html(frag)
        h = re.sub(r"\x01(\d+)\x02(?=\w)", "\x01\\1\x02 ", h)   # '36.¹When' → '36.¹ When'
        return re.sub(r"\x01(\d+)\x02", r'<sup><span class="lib-fn__marker">\1</span></sup>', h)

    def asides(self):
        out = [f'<aside class="lib-fn"><p><sup>{i}</sup> {b}</p></aside>'
               for i, b in enumerate(self.items, 1)]
        self.items = []
        return out


def section(head, blocks):
    h = esc(head)
    body = "\n".join("  " + b for b in blocks)
    return (f'<section data-heading="{h.replace(chr(34), "&quot;")}">\n'
            f'  <h2 class="lib-section__title">{h}</h2>\n{body}\n</section>')


def tokens(b):
    """Paragraphs, headings and tables of a fragment, in order: (kind, attrs, inner)."""
    for m in re.finditer(r"<(p|h\d)\b([^>]*)>(.*?)</\1>|<table\b[^>]*>(.*?)</table>", b, re.S):
        if m.group(4) is not None:
            yield "table", "", m.group(4)
        else:
            yield m.group(1), m.group(2), m.group(3)


def table_text(inner):
    """A two-column list of books (Irish Art. 2): read down the left column, then the right."""
    rows = [[plain(c) for c in re.findall(r"<td\b[^>]*>(.*?)</td>", r, re.S)]
            for r in re.findall(r"<tr\b.*?</tr>", inner, re.S)]
    cols = max((len(r) for r in rows), default=0)
    items = [r[c] for c in range(cols) for r in rows if c < len(r) and r[c]]
    return esc(" ".join(items))


# ── The Irish Articles ──────────────────────────────────────────────────────────────────────
def build_irish():
    b = div("creeds3", "iv.xiv")
    b = b[b.find("OF THE HOLY SCRIPTURE AND THE THREE CREEDS") - 300:]
    b = b[b.find("<p"):]
    secs, cur, notes = [], None, Notes()
    for kind, attrs, inner in tokens(b):
        txt = plain(inner)
        if kind == "table":
            cur[1].append(f"<p>{table_text(inner)}</p>")
            continue
        if not txt:
            continue
        if "text-align:center" in attrs and txt.upper() == txt:
            if cur:
                cur[1] += notes.asides()
            cur = [title_case(txt).replace("God's", "God’s").replace("Lord's", "Lord’s"), []]
            secs.append(cur)
            continue
        if "text-align:center" in attrs:
            cur[1].append(f'<p class="lib-center"><em>{esc(txt)}</em></p>')
            continue
        cur[1].append(f"<p>{notes.mark(inner)}</p>")
    cur[1] += notes.asides()
    return [section(h, bl) for h, bl in secs]


# ── The Second Helvetic Confession (English appendix) ───────────────────────────────────────
def build_helvetic():
    b = div("creeds3", "v.ix")
    b = b[b.rfind("<p", 0, b.find("CHAPTER I.")):]
    secs, cur, notes = [], None, Notes()
    for kind, attrs, inner in tokens(b):
        txt = plain(inner)
        if not txt:
            continue
        m = re.match(r"^CHAPTER ([IVXL]+)\.\s*[—-]\s*(.+?)\.?$", txt)
        if m:
            if cur:
                cur[1] += notes.asides()
            t = title_case(m.group(2).replace("HOUR8", "HOURS")).replace("Christ's", "Christ’s")
            t = t.replace("Man's", "Man’s").replace(" Being ", " being ")
            cur = [f"Chapter {m.group(1)} — {t}", []]
            secs.append(cur)
            continue
        if cur is None:
            continue
        if "text-align:center" in attrs and len(txt) < 120:
            cur[1].append(f"<h3>{esc(txt.rstrip('.'))}</h3>")
            continue
        cur[1].append(f"<p>{notes.mark(inner)}</p>")
    cur[1] += notes.asides()
    return [section(h, bl) for h, bl in secs]


# ── The Formula of Concord, Epitome (English column) ────────────────────────────────────────
def build_concord():
    b = div("creeds3", "iii.iv")
    secs, cur, notes = [], None, Notes()
    lead = []                        # the title phrase before the first heading
    art = None                       # 'Art. IV.' seen; the next capitals row is its title
    rule_tail = False                # the next row ends the 'Rule and Norm' heading
    last_open = False                # the last English paragraph runs on to the next row
    for r in re.findall(r"<tr\b.*?</tr>", b, re.S):
        ths = re.findall(r"<th\b[^>]*>(.*?)</th>", r, re.S)
        tds = re.findall(r"<td\b[^>]*>(.*?)</td>", r, re.S)
        if ths:
            t = plain(ths[-1]).rstrip(",")
            last_open = False
            if not t:
                continue
            m = re.match(r"^Art\.\s*([IVX]+)\.?$", t)
            if m:
                art = m.group(1)
                continue
            if art and t.upper() == t:
                if cur:
                    cur[1] += notes.asides()
                tt = title_case(t).replace("Lord's", "Lord’s").replace("God", "God")
                cur = [f"Article {art} — {tt}", []]
                secs.append(cur); art = None
            elif "Rule and Norm" in t:
                cur = ["Of the Compendious Rule and Norm", []]
                secs.append(cur)
                cur[1].append(f'<p class="lib-center"><em>{esc(" ".join(lead))}</em></p>')
                rule_tail = True
            elif cur is None:
                lead.append(t.capitalize() if not lead else t.lower())
            else:
                cur[1].append(f"<h3>{esc(t.rstrip('.'))}</h3>")
            continue
        if not tds:
            continue
        if cur is None:
            lead.append(plain(tds[-1]))
            continue
        if rule_tail:                # '…Rule and Norm, according to which all dogmas …'
            rule_tail = False
            cur[1].append(f'<p class="lib-center"><em>Of the compendious rule and norm, '
                          f'{esc(plain(tds[-1]))}</em></p>')
            continue
        en = tds[-1]
        ps = re.findall(r"<p\b[^>]*>(.*?)</p>", en, re.S) or [en]
        for k, p in enumerate(ps):
            txt = plain(p)
            if not txt:
                continue
            h = notes.mark(p)
            if k == 0 and (last_open or txt[:1].islower()) and cur[1] and cur[1][-1].startswith("<p>"):
                cur[1][-1] = cur[1][-1][:-4] + " " + h + "</p>"
            elif re.fullmatch(r"(Affirmativa|Affirmative|Negative|Negativa)\.?", txt):
                cur[1].append(f"<h3>{esc(txt.rstrip('.'))}</h3>")
            else:
                cur[1].append(f"<p>{h}</p>")
            last_open = not re.search(r"[.:;?!’”)\]]\s*$", txt)
    if cur:
        cur[1] += notes.asides()
    return [section(h, bl) for h, bl in secs]


# ── Philaret's Longer Catechism ─────────────────────────────────────────────────────────────
CAT_PARTS = [("vi.iii.i", "Introduction"), ("vi.iii.ii", "The First Part — On Faith"),
             ("vi.iii.iii", "The Second Part — On Hope"), ("vi.iii.iv", "The Third Part — On Love"),
             ("vi.iii.v", "Conclusion")]


def build_catechism():
    out = []
    for did, head in CAT_PARTS:
        b = div("creeds2", did)
        blocks, notes = [], Notes()
        for kind, attrs, inner in tokens(b):
            txt = plain(inner)
            if kind != "p" or not txt:
                continue
            if "text-align:center" in attrs:
                blocks.append(f"<h3>{esc(txt.rstrip('.'))}</h3>")
                continue
            m = re.match(r'^\s*<(?:b|span\b[^>]*font-weight:bold[^>]*)>\s*(\d+)\.\s*</(?:b|span)>\s*(.*)$',
                         inner, re.S)
            if m and "font-size:smaller" in attrs:
                blocks.append(f"<p><strong>{m.group(1)}. {notes.mark(m.group(2))}</strong></p>")
                continue
            blocks.append(f"<p>{notes.mark(inner)}</p>")
        out.append(section(head, blocks + notes.asides()))
    return out


WORKS = {
    "irish-articles": dict(
        builder=build_irish,
        edition="The 104 Articles of 1615 and the Decree of the Synod, in modern spelling (Schaff, "
        "from the original edition as reprinted in Ussher's Works, 1847)",
        source="Schaff, The Creeds of Christendom, vol. III (1877; 4th ed. 1919), CCEL"),
    "second-helvetic-confession": dict(
        builder=build_helvetic,
        edition="English version of the 1566 Latin text, all thirty chapters (Schaff's appendix, "
        "partly from the Harmony of Reformed Confessions, 1586)",
        source="Schaff, The Creeds of Christendom, vol. III (3rd ed. 1882; 4th ed. 1919), CCEL"),
    "formula-of-concord": dict(
        builder=build_concord,
        edition="The Epitome, complete, in Schaff's translation from the German and Latin; the "
        "Solid Declaration is not included",
        source="Schaff, The Creeds of Christendom, vol. III (1877; 4th ed. 1919), CCEL"),
    "orthodox-longer-catechism": dict(
        builder=build_catechism,
        edition="English translation as given by Schaff (after R. W. Blackmore, 1845), complete",
        source="Schaff, The Creeds of Christendom, vol. II (1877; 4th ed. 1919), CCEL"),
}

CATALOG = {
    "irish-articles": dict(
        abbrev="IrishA", title="Irish Articles of Religion", year=1615, type="confession",
        tradition="anglican", era="post-reformation", author="James Ussher (attributed)",
        desc="The 104 articles of the Church of Ireland's convocation of 1615: Calvinist in "
        "doctrine, they include the Lambeth Articles on predestination and were the chief source "
        "of the Westminster Confession's order and wording."),
    "second-helvetic-confession": dict(
        abbrev="2Helv", title="Second Helvetic Confession", year=1566, type="confession",
        tradition="reformed", era="reformation", author="Heinrich Bullinger",
        desc="Bullinger's personal confession, adopted by the Swiss Reformed churches in 1566 and "
        "received in Scotland, Hungary, Poland and France; thirty chapters on Scripture, God, "
        "salvation, the church, sacraments, worship and civil life."),
    "formula-of-concord": dict(
        abbrev="FCon", title="Formula of Concord (Epitome)", year=1577, type="confession",
        tradition="lutheran", era="reformation", author="Jakob Andreae, Martin Chemnitz and others",
        desc="The settlement of the disputes among Lutheran theologians after Luther's death — "
        "original sin, free will, justification, good works, law and gospel, the Lord's Supper, "
        "the person of Christ, predestination — in its shorter form, the Epitome."),
    "orthodox-longer-catechism": dict(
        abbrev="PhilCat", title="Longer Catechism of the Orthodox Church", year=1839,
        type="catechism", tradition="orthodox", era="modern",
        author="Philaret (Drozdov), Metropolitan of Moscow",
        desc="The standard Russian Orthodox catechism, approved by the Holy Synod in 1839: "
        "questions and answers on faith (the Nicene Creed and the sacraments), hope (prayer, "
        "the Lord's Prayer, the Beatitudes) and love (the Ten Commandments)."),
}


# Scan slips in Schaff's text ('II. Corinthians' is his: the two epistles, as 'St. John III.')
FIXES = {"irish-articles": [("Books of, the Old", "Books of the Old"),
                            ("II. Timothy Titus.", "II. Timothy. Titus.")]}


def build(wid):
    secs = WORKS[wid]["builder"]()
    text = "\n\n".join(secs) + "\n"
    for a, b in FIXES.get(wid, []):
        assert a in text, (wid, a)
        text = text.replace(a, b)
    open(os.path.join(LIB, "html", f"{wid}.html"), "w", encoding="utf-8", newline="\n").write(text)
    words = len(plain(re.sub(r'<aside class="lib-fn">.*?</aside>', "", text, flags=re.S)).split())
    print(f"{wid}: {len(secs)} sections, {words:,} words of text, "
          f"{text.count('<aside class=\"lib-fn\">')} notes")
    return len(secs)


def update_index(built):
    p = os.path.join(LIB, "index.json")
    idx = json.loads(open(p, encoding="utf-8").read())
    by_id = {e["id"]: e for e in idx}
    for wid, n in built.items():
        e = by_id.get(wid)
        if e is None:
            e = {"id": wid}
            idx.append(e); by_id[wid] = e
        e.update(CATALOG[wid])
        e.update(totalSections=n, edition=WORKS[wid]["edition"], source=WORKS[wid]["source"],
                 html_url=f"{wid}.html")
    abbrevs = [e["abbrev"] for e in idx]
    dup = {a for a in abbrevs if abbrevs.count(a) > 1}
    if dup:
        sys.exit(f"duplicate abbrevs: {sorted(dup)}")
    ko = hist.KEY_ORDER
    idx = [{k: e[k] for k in ko if k in e} | {k: v for k, v in e.items() if k not in ko} for e in idx]
    open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(idx, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        for w in WORKS:
            print(w)
    elif cmd == "build":
        ids = sys.argv[2:] or list(WORKS)
        update_index({w: build(w) for w in ids})
    else:
        sys.exit(__doc__)

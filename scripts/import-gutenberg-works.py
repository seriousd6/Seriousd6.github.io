"""Library works from Project Gutenberg HTML editions, as v2 HTML and catalog entries.

    python -I scripts/import-gutenberg-works.py fetch
    python -I scripts/import-gutenberg-works.py build [ID ...]
    python -I scripts/import-gutenberg-works.py list

Sources are cached in scratchpad/library-sources/gutenberg/pg<N>.html. A work is cut into
sections at one heading level (`sec`); deeper headings become <h3>/<h4>, footnotes become
<aside class="lib-fn"> (scripts/clean-library-texts.py then puts each beside its paragraph),
page numbers, side-notes and the Gutenberg licence are dropped. Front and back matter (title
pages, contents, editors' indexes) are left out by `start`/`stop`/`skip`.

Plan: docs/plans/library-quality-and-expansion.md §5 (wave 1). Every edition is pre-1931.
"""
import html
import importlib.util
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "data", "library")
CACHE = os.path.join(ROOT, "scratchpad", "library-sources", "gutenberg")
UA = "library-import/1.0 (offline Bible study site)"

_spec = importlib.util.spec_from_file_location(
    "imp", os.path.join(ROOT, "scripts", "import-library-texts.py"))
imp = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(imp)
esc, plain, title_case = imp.esc, imp.plain, imp.title_case
_spec = importlib.util.spec_from_file_location(
    "hist", os.path.join(ROOT, "scripts", "import-library-history.py"))
hist = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(hist)

S = re.S


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", plain(s).lower()).strip()


def inline(h):
    """Source inline HTML → the library's inline subset (em, strong, sup, markers)."""
    h = re.sub(r'<span class="(?:pagenum|tei tei-pb)"[^>]*>.*?</span>|\[[Pp]g \d+\]', " ", h, flags=S)
    h = re.sub(r"<(em|strong|sup)\b[^>]*>", r"<\1>", h)
    h = re.sub(r'<span[^>]*font-style:\s*italic[^>]*>(.*?)</span>', r"<em>\1</em>", h, flags=S)
    h = re.sub(r'<span[^>]*font-weight:\s*(bold|700)[^>]*>(.*?)</span>', r"<strong>\2</strong>", h, flags=S)
    h = re.sub(r"<(i|cite)\b[^>]*>(.*?)</\1>", r"<em>\2</em>", h, flags=S)
    h = re.sub(r"<(b)\b[^>]*>(.*?)</\1>", r"<strong>\2</strong>", h, flags=S)
    h = re.sub(r'<span class="smcap">(.*?)</span>', lambda m: m.group(1).upper() if m.group(1).islower()
               else m.group(1), h, flags=S)
    h = re.sub(r"<br\s*/?>", " ", h)
    h = re.sub(r"<(?!/?(em|strong|sup)\b)[^>]+>", "", h)
    h = re.sub(r"<em>\s*</em>|<strong>\s*</strong>", "", h)
    h = html.unescape(h)
    h = h.replace("&", "&amp;").replace("<em>", "\x01em\x02").replace("</em>", "\x01/em\x02")
    h = re.sub(r"<(/?)(strong|sup)>", lambda m: f"\x01{m.group(1)}{m.group(2)}\x02", h)
    h = h.replace("<", "&lt;").replace(">", "&gt;").replace("\x01", "<").replace("\x02", ">")
    return re.sub(r"\s+", " ", h).strip()


def collect_notes(body):
    """Return (body without note blocks, {id: (label, html)})."""
    notes = {}
    # TEI-style list: <dt><a id="note_1">1.</a></dt><dd class="tei tei-notetext">…</dd>
    for m in re.finditer(r'<dt[^>]*>\s*<a[^>]*\bid="([^"]+)"[^>]*>(.*?)</a>\s*</dt>\s*'
                         r'<dd[^>]*tei-notetext[^>]*>(.*?)</dd>', body, S):
        notes[m.group(1)] = (plain(m.group(2)).strip(".[]{} "), m.group(3))
    body = re.sub(r'<dl[^>]*tei-list-footnotes.*?</dl>', "", body, flags=S)

    # Gutenberg style: <p class="footnote" [id=X]><a id=X class=label>[1]</a> or <span class="fnnumber">
    def fn(m):
        whole, attrs_, inner = m.group(0), m.group(1), m.group(2)
        mid = re.search(r'\bid="([^"]+)"', attrs_)
        lab = re.match(r'\s*<a[^>]*\bid="([^"]+)"[^>]*>(.*?)</a>', inner, S)
        num = re.match(r'\s*<span class="fnnumber">(.*?)</span>', inner, S)
        if lab:
            nid, label, text = lab.group(1), lab.group(2), inner[lab.end():]
        elif mid and num:
            nid, label, text = mid.group(1), num.group(1), inner[num.end():]
        else:
            return whole
        notes[nid] = (plain(label).strip("[]{}. "), text)
        return ""
    body = re.sub(r'<p class="footnote"([^>]*)>(.*?)</p>', fn, body, flags=S)
    body = re.sub(r"<h3>\s*FOOTNOTES:\s*</h3>", "", body)
    return body, notes


def tokens(body, notes):
    """Yield ('h', level, html) / ('p', kind, html) / ('q', open?) in reading order."""
    def anchor(m):
        nid = m.group(1)
        if nid in notes:
            return f"\x03{nid}\x04"
        if re.search(r'class="[^"]*(fnanchor|fnmark|noteref)', m.group(0)):
            return ""                      # a call to an end-note this edition leaves out
        return m.group(2)                  # an ordinary cross-reference: keep its words
    body = re.sub(r'<a\b[^>]*href="#([^"]+)"[^>]*>(.*?)</a>', anchor, body, flags=S)
    body = re.sub(r'<span class="(?:pagenum|tei tei-pb)"[^>]*>.*?</span>', " ", body, flags=S)
    body = re.sub(r'<p class="sidenote">.*?</p>|<div class="sidenote">.*?</div>', "", body, flags=S)
    body = re.sub(r"<table\b.*?</table>", "", body, flags=S)
    body = re.sub(r'<ul class="tei tei-index tei-index-toc">.*?</ul>', "", body, flags=S)
    tok = re.compile(r"<h([1-6])\b([^>]*)>(.*?)</h\1>"
                     r"|<(p|li|dd)\b([^>]*)>(.*?)</\4>"
                     r'|<span class="tei tei-l"[^>]*>(.*?)</span>(?=\s*(?:<br|<span class="tei tei-l"|</))'
                     r'|<div\b[^>]*class="[^"]*(?:tei-quote|blockquot|quote)[^"]*"[^>]*>(.*?)</div>', S)
    for m in tok.finditer(body):
        if m.group(1):
            if "display: none" in m.group(2) and False:
                continue
            yield ("h", int(m.group(1)), m.group(3))
        elif m.group(4):
            yield ("p", "p", m.group(6))
        elif m.group(7) is not None:
            yield ("p", "verse", m.group(7))
        else:
            inner = m.group(8)
            parts = re.findall(r"<p\b[^>]*>(.*?)</p>", inner, S) or [inner]
            for x in parts:
                yield ("p", "quote", x)


def build(wid):
    cfg = WORKS[wid]
    raw = open(os.path.join(CACHE, cfg["src"]), encoding="utf-8").read()
    a = raw.find("*** START OF")
    a = raw.find("\n", a) if a >= 0 else 0
    b = raw.find("*** END OF")
    body = raw[a:b if b > 0 else len(raw)]
    body = re.sub(r'<section class="pg-boilerplate.*?</section>', "", body, flags=S)
    body, notes = collect_notes(body)
    sections, cur, started, used = [], None, False, []
    shift, sec_head = 0, ""         # inside a chapter that became its own section

    def marks(h):
        def rep(m):
            used.append(m.group(1))
            return f'<sup><span class="lib-fn__marker">{esc(notes[m.group(1)][0])}</span></sup>'
        return re.sub(r"\x03([^\x04]+)\x04", rep, h)
    for kind, lvl, h in tokens(body, notes):
        if kind == "h":
            title = inline(re.sub(r"\x03[^\x04]+\x04", "", h))
            t = norm(title)
            if lvl <= cfg["sec"]:
                if cfg.get("stop") and any(t.startswith(norm(x)) for x in cfg["stop"]) and started:
                    break
                if not started and any(t.startswith(norm(x)) for x in cfg["start"]):
                    started = True
                if not started:
                    continue
                if lvl < cfg["sec"]:
                    cfg.get("parent_hook", lambda *_: None)(title)
                    if cfg.get("parent_as_h3"):
                        pass
                    else:
                        continue
                skip = any(t.startswith(norm(x)) for x in cfg.get("skip", []))
                sec_head = cfg.get("head", lambda s: s)(title)
                cur = None if skip else [sec_head, [], []]
                shift = 0
                if cur:
                    sections.append(cur)
                    used = []
                continue
            if cur is None and not sec_head:
                continue
            if any(t.startswith(norm(x)) for x in cfg.get("drop_heads", [])):
                continue
            # a chapter heading one level down starts a section of its own ("Period III, Chapter I")
            if cfg.get("chapter_re") and lvl == cfg["sec"] + 1 and re.match(cfg["chapter_re"], title):
                cur = [cfg.get("chapter_head", lambda p, c: f"{p}, {c}")(sec_head, title), [], []]
                sections.append(cur)
                shift = 1
                continue
            if cur is None:
                continue
            level = 3 if lvl - shift <= cfg["sec"] + 1 else 4
            before = len(used)
            hh = marks(inline(h))
            cur[2].extend(used[before:])
            cur[1].append(f"<h{level}>{hh}</h{level}>")
            continue
        if cur is None:
            continue
        text = inline(h)
        if not plain(re.sub(r"\x03[^\x04]+\x04", "", text)).strip():
            continue
        before = len(used)
        text = marks(text)
        cur[2].extend(used[before:])
        if lvl == "verse":
            cur[1].append(f'<p class="lib-verse">{text}</p>')
        elif lvl == "quote":
            cur[1].append(f'<blockquote class="lib-quote"><p>{text}</p></blockquote>')
        else:
            cur[1].append(f"<p>{text}</p>")
    out = []
    for head, blocks, nids in sections:
        if not blocks:
            continue
        for fn in cfg.get("fixes", []):
            blocks = fn(blocks)
        asides = [f'<aside class="lib-fn"><p><sup>{esc(notes[n][0])}</sup> {inline(notes[n][1])}</p></aside>'
                  for n in dict.fromkeys(nids)]
        body_ = "\n".join("  " + x for x in blocks + asides)
        out.append(f'<section data-heading="{esc(head).replace(chr(34), "&quot;")}">\n'
                   f'  <h2 class="lib-section__title">{esc(head)}</h2>\n{body_}\n</section>')
    text = "\n\n".join(out) + "\n"
    open(os.path.join(LIB, "html", f"{wid}.html"), "w", encoding="utf-8", newline="\n").write(text)
    words = len(plain(re.sub(r'<aside class="lib-fn">.*?</aside>', "", text, flags=S)).split())
    print(f"{wid}: {len(out)} sections, {words:,} words of text, {text.count('<aside class=\"lib-fn\">')} notes")
    return len(out)


ROMAN_WORD = re.compile(r"\b(Ii|Iii|Iv|Vi|Vii|Viii|Ix|Xi|Xii|Xiii|Xiv|Xv|Xvi|Xvii|Xviii|Xix|Xx|Xxi)\b")
SMALL = r"(Of|And|The|In|To|From|With|Its|At|By|Between|For|Till|Before|Upon|Or|On|Under|Until|A|An)"


def heading_case(s):
    """'CHAPTER II. THE ROMAN EMPIRE' / 'The Age Of The Consolidation Of The Church' →
    'Chapter II. The Roman Empire' / 'The Age of the Consolidation of the Church'."""
    s = re.sub(r"\s+", " ", s).strip().rstrip(".")
    if s.upper() == s and re.search(r"[A-Z]{3}", s):
        s = title_case(s)
    s = ROMAN_WORD.sub(lambda m: m.group(1).upper(), s)
    s = re.sub(r"\bA\. ?D\.?(?=\s|$|,)", "A.D.", s)
    s = re.sub(r"(?<=[a-z0-9,'’] )" + SMALL + r"\b(?!\.)", lambda m: m.group(1).lower(), s)
    s = re.sub(r"(?<=[IVX]\. )([a-z])", lambda m: m.group(1).upper(), s)
    s = re.sub(r"(?<=: )([a-z])", lambda m: m.group(1).upper(), s)
    s = re.sub(r"([.:]?—)([a-z])", lambda m: m.group(1) + m.group(2).upper(), s)
    return s[:1].upper() + s[1:]


_ayer = {"div": 0}


def ayer_parent(title):
    if "division" in title.lower():
        _ayer["div"] += 1


def ayer_head(s):
    part = ["Part One", "Part Two"][max(_ayer["div"], 1) - 1]
    return f"{part}, " + heading_case(s).replace("Period I:", "Period I.")


WORKS = {
    "ayer-source-book": dict(
        src="pg24979.html", n=24979, sec=2, start=["The First Division"], stop=["Footnotes", "Index"],
        head=ayer_head, parent_hook=ayer_parent, chapter_re=r"Chapter [IVX]+",
        chapter_head=lambda p, c: re.sub(r"^(Part \w+, Period [IVX]+)\..*", r"\1", p) + ", "
        + heading_case(c),
        edition="Ayer, A Source Book for Ancient Church History (Scribner, 1913), complete; the "
                "general bibliography and index left out",
        source="Project Gutenberg #24979"),
    "thatcher-mcneal-source-book": dict(
        src="pg42707.html", n=42707, sec=2, start=["I. The Germans"], stop=["Index"],
        skip=["Bibliography"],
        head=heading_case,
        edition="Thatcher and McNeal, A Source Book for Mediæval History (Scribner, 1905), complete; "
                "the index left out", source="Project Gutenberg #42707"),
    "bryce-holy-roman-empire": dict(
        src="pg44101.html", n=44101, sec=2, start=["Chapter I"], stop=["Appendix", "Index"],
        head=heading_case,
        edition="Bryce, The Holy Roman Empire (new ed., Macmillan, 1904 printing), all chapters; "
                "the chronological tables and index left out", source="Project Gutenberg #44101"),
    "gregory-tours-history-franks": dict(
        src="pg74955.html", n=74955, sec=2, start=["First Book"], stop=["Notes", "Genealogy"],
        head=lambda s: s.replace("Nineth", "Ninth"),
        edition="Tr. Ernest Brehaut (Columbia University Press, 1916), Records of Civilization; "
                "Brehaut's abridgment of the ten books with selections from the Miracles",
        source="Project Gutenberg #74955"),
}

CATALOG = {
    "ayer-source-book": dict(
        abbrev="AyerSB", title="A Source Book for Ancient Church History", year=1913,
        type="history", tradition="anglican", era="modern", author="Joseph Cullen Ayer",
        desc="The early church in its own documents, from Nero's persecution to the end of the "
             "conciliar age: imperial edicts, letters, creeds, canons and the Fathers, each "
             "introduced and dated by an Episcopal church historian."),
    "thatcher-mcneal-source-book": dict(
        abbrev="ThMcSB", title="A Source Book for Mediæval History", year=1905, type="history",
        tradition="ecumenical", era="modern", author="Oliver J. Thatcher and Edgar H. McNeal",
        desc="Documents of the Middle Ages in English: the Germanic peoples, the empire and the "
             "papacy (Dictatus Papae, the Concordat of Worms, Unam Sanctam), feudalism, the "
             "crusades, the towns and the universities."),
    "bryce-holy-roman-empire": dict(
        abbrev="BryHRE", title="The Holy Roman Empire", year=1904, type="history",
        tradition="ecumenical", era="modern", author="James Bryce",
        desc="The classic account of the idea of a Christian Roman Empire in the West, from "
             "Charlemagne's coronation in 800 to the end of the empire in 1806, and of its "
             "partnership and rivalry with the papacy."),
    "gregory-tours-history-franks": dict(
        abbrev="GrTHF", title="History of the Franks", year=594, type="history",
        tradition="patristic", era="medieval", author="Gregory of Tours", textType="selections",
        desc="The bishop of Tours on Gaul under the Merovingian kings: Clovis' baptism, the "
             "church among the Franks, bishops, saints and miracles in a violent age. Brehaut's "
             "translation abridges the ten books."),
}


# ── Evagrius from tertullian.org (Roger Pearse's 2002 transcription of Walford, 1846) ─────────
TERT = os.path.join(ROOT, "scratchpad", "library-sources", "tertullian")


def build_evagrius(wid):
    """Six books; Walford's notes (mostly margin dates, "[A.D. 431.]") as footnotes; each chapter
    an <h3> made of its number and its capitalised title line."""
    out = []
    for n in range(1, 7):
        s = open(os.path.join(TERT, f"evagrius_{n}.htm"), encoding="utf-8").read()
        notes = {}
        for m in re.finditer(r'<p[^>]*>\s*<A NAME="#(\d+)"></A>\s*\d+\.(?:&nbsp;)?\s*(.*?)</p>', s, S | re.I):
            notes[m.group(1)] = re.sub(r"^\*\s*", "", m.group(2).strip())
        start = re.search(r'<h3 align="center">\s*THE\s+\w+\s+BOOK', s).end()
        end = min([s.find(f'<A NAME="#{k}">') for k in notes] or [s.find("<hr>", start)])
        body = s[s.find("</h3>", start) + 5:end]
        body = re.sub(r'<A NAME="p\d+"><SPAN CLASS=pb>\|\d+</SPAN></A>', " ", body, flags=re.I)
        body = re.sub(r'<A HREF="#(\d+)">\s*<SUP>\d+</SUP>\s*</A>',
                      lambda m: f"\x03{m.group(1)}\x04" if m.group(1) in notes else "", body, flags=re.I)
        blocks, used, pending = [], [], None

        def marks(h):
            def rep(m):
                used.append(m.group(1))
                return f'<sup><span class="lib-fn__marker">{m.group(1)}</span></sup>'
            return re.sub(r"\x03(\d+)\x04", rep, h)
        for m in re.finditer(r"<(h[45])[^>]*>(.*?)</\1>|<p([^>]*)>(.*?)</p>", body, S | re.I):
            if m.group(1):
                t = heading_case(inline(m.group(2)))
                pending = re.sub(r"^Chapter\s+([IVXL]+)\.?$", r"\1.", t, flags=re.I)
                continue
            x = inline(m.group(4))
            if not plain(re.sub(r"\x03\d+\x04", "", x)).strip() or re.fullmatch(r"-+", plain(x)):
                continue
            if pending is not None and "center" in m.group(3).lower():
                title = heading_case(re.sub(r"\s+", " ", x))
                blocks.append(f"<h3>{marks(pending + ' ' + title if pending.endswith('.') and pending[:-1].isupper() else title)}</h3>")
                pending = None
                continue
            if pending is not None:
                blocks.append(f"<h3>{marks(pending)}</h3>")
                pending = None
            blocks.append(f"<p>{marks(x)}</p>")
        asides = [f'<aside class="lib-fn"><p><sup>{k}</sup> {inline(notes[k])}</p></aside>'
                  for k in dict.fromkeys(used)]
        head = f"Book {imp.roman(n)}"
        body_ = "\n".join("  " + x for x in blocks + asides)
        out.append(f'<section data-heading="{head}">\n  <h2 class="lib-section__title">{head}</h2>\n{body_}\n</section>')
    text = "\n\n".join(out) + "\n"
    open(os.path.join(LIB, "html", f"{wid}.html"), "w", encoding="utf-8", newline="\n").write(text)
    words = len(plain(re.sub(r'<aside class="lib-fn">.*?</aside>', "", text, flags=S)).split())
    print(f"{wid}: {len(out)} sections, {words:,} words of text, {text.count('<aside class=\"lib-fn\">')} notes")
    return len(out)


WORKS["evagrius-church-history"] = dict(
    builder=build_evagrius,
    edition="Tr. E. Walford (Bagster, 1846), all six books, with Walford's notes",
    source="tertullian.org, Early Church Fathers — Additional Texts (transcribed by Roger Pearse, 2002)")
CATALOG["evagrius-church-history"] = dict(
    abbrev="EvaH", title="Ecclesiastical History", year=594, type="history", tradition="patristic",
    era="patristic", author="Evagrius Scholasticus",
    desc="Six books on the church from the Council of Ephesus (431) to 594: Chalcedon and the "
         "long quarrel over it, Justinian, the plague and the Persian wars, by a lawyer of "
         "Antioch who saw much of it. It takes up where Socrates, Sozomen and Theodoret end.")


def update_index(built):
    hist.WORKS.update(WORKS)
    hist.CATALOG.update(CATALOG)
    hist.update_index(built)


def fetch():
    os.makedirs(CACHE, exist_ok=True)
    for cfg in WORKS.values():
        if "src" not in cfg:
            continue
        path = os.path.join(CACHE, cfg["src"])
        if os.path.exists(path) and os.path.getsize(path) > 50_000:
            continue
        url = f"https://www.gutenberg.org/cache/epub/{cfg['n']}/pg{cfg['n']}-images.html"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=180) as r, open(path, "wb") as fh:
            fh.write(r.read())
        print("fetched", cfg["src"])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "fetch":
        fetch()
    elif cmd == "build":
        ids = sys.argv[2:] or list(WORKS)
        update_index({w: (WORKS[w]["builder"] if "builder" in WORKS[w] else build)(w) for w in ids})
    else:
        for k, c in WORKS.items():
            print(f"{k}: {CATALOG[k]['title']} — {c['edition']}")

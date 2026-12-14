"""Wave 2 of the library expansion: Christianity and Islam.

    python -I scripts/import-library-islam.py fetch
    python -I scripts/import-library-islam.py build [ID ...]
    python -I scripts/import-library-islam.py list

Batch A, the works with clean electronic texts:
  - Project Gutenberg HTML, through scripts/import-gutenberg-works.py: al-Ghazali's
    Confessions (Field), Arnold's Preaching of Islam, Macdonald's Development of Muslim
    Theology, Villehardouin (Marzials), Pears' Destruction of the Greek Empire, Hughes'
    Dictionary of Islam. Each source is first rewritten (`prep_*`): footnotes into the form the
    converter reads, and each chapter heading into one heading.
  - Wikisource, through scripts/import-wikisource-works.py: al-Ghazali's Alchemy of Happiness
    (Field).
  - CCEL ThML, through scripts/import-ccel-works.py: Aquinas, Summa contra Gentiles (Rickaby's
    abridged translation, Of God and His Creatures).
  - tertullian.org: Timothy I's Apology before the Caliph al-Mahdi (Mingana).
  - The Internet Medieval Sourcebook: Anna Comnena's Alexiad (Dawes).

Translators' introductions and prefaces are left out; the translators' notes are kept as
<aside class="lib-fn">. Muslim authors carry tradition "muslim"; a polemic or a partisan
reference carries a `perspective` line, shown in the reader (plan §5, balance rule).
Non-Christian scripture (Pickthall's Qur'an) is not imported here: it goes to the NOMAD box
only (plan §7.2).

Plan: docs/plans/library-quality-and-expansion.md §5, wave 2. Every edition is pre-1931.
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


gut = _load("gut", "import-gutenberg-works.py")
ws = _load("ws", "import-wikisource-works.py")
ccel = _load("ccel", "import-ccel-works.py")
hist = _load("hist", "import-library-history.py")
inline, heading_case, plain = gut.inline, gut.heading_case, gut.plain
esc = gut.esc
roman = ccel.roman


def write(wid, out):
    text = "\n\n".join(out) + "\n"
    text = re.sub(r'(<span class="lib-fn__marker">[^<]*</span></sup>)(?=\w)', r"\1 ", text)
    open(os.path.join(LIB, "html", f"{wid}.html"), "w", encoding="utf-8", newline="\n").write(text)
    words = len(plain(re.sub(r'<aside class="lib-fn">.*?</aside>', "", text, flags=S)).split())
    print(f"{wid}: {len(out)} sections, {words:,} words of text, {text.count('<aside class=\"lib-fn\">')} notes")
    return len(out)


def section(head, blocks):
    h = esc(head)
    body = "\n".join("  " + b for b in blocks)
    return (f'<section data-heading="{h.replace(chr(34), "&quot;")}">\n'
            f'  <h2 class="lib-section__title">{h}</h2>\n{body}\n</section>')


def group_sections(wid, n):
    """Many short chapters (Villehardouin's 115): every n become one section, each chapter an
    <h3> numbered in reading order, so the reader's sections are a sensible length."""
    p = os.path.join(LIB, "html", f"{wid}.html")
    secs = re.findall(r'<section data-heading="[^"]*">\n  <h2 class="lib-section__title">(.*?)</h2>\n(.*?)\n</section>',
                      open(p, encoding="utf-8").read(), S)
    out = []
    for k in range(0, len(secs), n):
        chunk = secs[k:k + n]
        blocks, asides = [], []
        for j, (h, body) in enumerate(chunk, k + 1):
            lines = [x.strip() for x in body.split("\n")]
            blocks.append(f"<h3>{j}. {h}</h3>")
            blocks += [x for x in lines if not x.startswith('<aside class="lib-fn">')]
            asides += [x for x in lines if x.startswith('<aside class="lib-fn">')]
        out.append(section(f"Chapters {k + 1}–{k + len(chunk)}", blocks + asides))
    return write(wid, out)


# ── Project Gutenberg ───────────────────────────────────────────────────────────────────────
def prepared(n, fn):
    """Write pg<n>.prepared.html, the source with fn applied, and return its file name."""
    raw = open(os.path.join(gut.CACHE, f"pg{n}.html"), encoding="utf-8").read()
    name = f"pg{n}.prepared.html"
    open(os.path.join(gut.CACHE, name), "w", encoding="utf-8").write(fn(raw))
    return name


def prep_notes(s):
    """Footnotes into the form gut.collect_notes reads, <p class="footnote" id=X><span
    class="fnnumber">N</span> text</p>, from the two layouts these books use:
      <div class="footnote"><p><a id="Footnote_1"></a><a …><span class="label">[1]</span></a> …</p></div>
      <div class="fndiv" id="X"><p class="footnote"><span class="fnlabel"><a …>1</a></span> … <a class="fnarrow">↑</a></p></div>
    A note of several paragraphs becomes one."""
    def join(inner):
        ps = re.findall(r"<p\b[^>]*>(.*?)</p>", inner, S)
        return " ".join(ps) if ps else inner

    def a(m):
        body = join(m.group(1))
        n = re.match(r'\s*<a id="([^"]+)"></a>\s*<a [^>]*>\s*<span class="label">\[?([^<\]]*)\]?</span>\s*</a>', body, S)
        if not n:
            return m.group(0)
        return f'<p class="footnote" id="{n.group(1)}"><span class="fnnumber">{n.group(2)}</span>{body[n.end():]}</p>'

    def b(m):
        body = join(m.group(2))
        body = re.sub(r'<a class="fnarrow[^"]*"[^>]*>.*?</a>', "", body, flags=S)
        n = re.match(r'\s*<span class="fnlabel">\s*<a [^>]*>(.*?)</a>\s*</span>', body, S)
        if not n:
            return m.group(0)
        return f'<p class="footnote" id="{m.group(1)}"><span class="fnnumber">{n.group(1)}</span>{body[n.end():]}</p>'
    s = re.sub(r'<div class="footnote">(.*?)</div>', a, s, flags=S)
    return re.sub(r'<div class="fndiv" id="([^"]+)"[^>]*>(.*?)</div>', b, s, flags=S)


def prep_arnold(s):
    """<h2 class="super">THE PREACHING OF ISLAM</h2><h2 class="label">CHAPTER I.</h2>
    <h2 class="main">INTRODUCTION.</h2> → one heading."""
    s = re.sub(r'<h2 class="super">.*?</h2>', "", s, flags=S)
    return re.sub(r'<h2 class="label">(.*?)</h2>\s*<h2 class="main">(.*?)</h2>', r"<h2>\1 \2</h2>", s, flags=S)


def prep_pears(s):
    """Pears' chapters have no titles, only an argument under the number ('CONDITION OF AND
    DIFFICULTIES IN RECONSTRUCTING THE EMPIRE: DIFFICULTIES ARISING …'). The heading becomes the
    number and the argument's first clause (or the chapter's own title, 'THE SIEGE'); the whole
    argument stays, in italics, as the chapter's first paragraph. Appendix titles join their
    number."""
    def chap(m):
        num, title, close, arg = m.group(1), m.group(2), m.group(3) or "", m.group(4)
        argt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", arg)).strip().rstrip(".")
        short = title or re.split(r"[:;]", argt)[0]
        return f"<h2>{num}. {short}</h2>{close}<p><i>{heading_case(argt) if argt.isupper() else argt}.</i></p>"
    s = re.sub(r'<h2>(CHAPTER [IVXL]+)(?:<br>\s*<i>(.*?)</i>)?</h2>(\s*</div>)?\s*<p class="(?:indent|center[^"]*)">(.*?)</p>',
               chap, s, flags=S)
    return re.sub(r'<h2>(APPENDIX [IVXL]+)</h2>(\s*</div>)?\s*<p class="center[^"]*">(.*?)</p>',
                  r"<h2>\1. \3</h2>\2", s, flags=S)


def prep_hughes(s):
    """Captions of the tables and figures, which the converter drops, would become headings."""
    return re.sub(r"<h4\b.*?</h4>", "", s, flags=S)


HEADWORD = re.compile(r"^<p>((?=[^<]*[A-Z]{3})[^a-z<]{2,70}?)(?=\.|\s\(|,\s)")


def bold_headwords(blocks):
    """Hughes: 'AARON. Arabic Hārūn …' → '<strong>AARON</strong>. Arabic …'."""
    out = []
    for b in blocks:
        m = HEADWORD.match(b)
        if m and not re.fullmatch(r"[IVXLC]+", m.group(1).strip()):
            b = f"<p><strong>{m.group(1)}</strong>" + b[m.end():]
        out.append(b)
    return out


def villehardouin_notes():
    """Marzials' notes are printed in the text: 'Innocent*' and then a paragraph '[Note: …]'.
    Each becomes a numbered lib-fn aside, its asterisk the marker (numbered through the book)."""
    count = [0]

    def fix(blocks):
        out = []
        for b in blocks:
            # '[Note: …]' answers a '*'; '[* …]' and '[** …]' answer '*' and '**'
            m = re.match(r"^<p>\[(?:Note:|(\*+))\s*(.*?)\]?</p>$", b, S)
            if not m:
                out.append(b)
                continue
            count[0] += 1
            n = count[0]
            star = re.compile(r"(?<!\*)" + re.escape(m.group(1) or "*") + r"(?!\*)")
            for k in range(len(out) - 1, -1, -1):          # the nearest paragraph with that mark
                if out[k].startswith("<p>") and star.search(out[k]):
                    out[k] = star.sub(f'<sup><span class="lib-fn__marker">{n}</span></sup>', out[k], 1)
                    break
            out.append(f'<aside class="lib-fn"><p><sup>{n}</sup> {m.group(2).strip()}</p></aside>')
        return out
    return fix


def macdonald_head(s):
    s = heading_case(re.sub(r"^PART\b", "Part", s))
    return re.sub(r"^(Part [IVX]+)\.?\s+", r"\1 — ", s)


def macdonald_chapter(p, c):
    part, _, title = p.partition(" — ")
    return f"{part}, {heading_case(c)} — {title}" if title else f"{p}, {heading_case(c)}"


GUT = {
    "ghazali-confessions": dict(
        n=58977, sec=2, start=["Ghazzali’s Search for Truth", "Ghazzali's Search for Truth"],
        stop=["Footnotes"], head=heading_case,
        edition="Tr. Claud Field (Wisdom of the East, John Murray, 1909), complete; the editors' note "
                "and the translator's introduction left out",
        source="Project Gutenberg #58977"),
    "arnold-preaching-of-islam": dict(
        n=66960, prep=prep_arnold, sec=2, start=["Chapter I."],
        stop=["Titles of Works Cited", "Index"], head=heading_case,
        edition="Second edition, revised and enlarged (Constable, 1913), all thirteen chapters and the "
                "three appendices; the prefaces, list of works cited and index left out",
        source="Project Gutenberg #66960"),
    "macdonald-muslim-theology": dict(
        n=59135, sec=2, start=["Introduction"], stop=["Footnotes", "Index of Names"],
        head=macdonald_head, chapter_re=r"(?i)Chapter [IVX]+", chapter_head=macdonald_chapter,
        edition="Scribner, 1903 (Semitic Series), complete with the appendices of translated creeds; "
                "the preface and index left out",
        source="Project Gutenberg #59135"),
    "villehardouin-conquest-constantinople": dict(
        n=6032, sec=2, start=["The First Preaching of the Crusade"], stop=["Footnotes"],
        head=heading_case, group=12, fixes=[villehardouin_notes()],
        edition="Tr. Frank T. Marzials, Memoirs of the Crusades (Everyman, Dent, 1908), Villehardouin's "
                "chronicle complete",
        source="Project Gutenberg #6032"),
    "pears-destruction-greek-empire": dict(
        n=58119, prep=prep_pears, sec=2, start=["Chapter I."], stop=["Footnotes", "Index"],
        skip=["Appendices"], head=heading_case,
        edition="Longmans, Green, 1903, all twenty chapters and the four appendices; the preface, "
                "illustrations, maps and index left out",
        source="Project Gutenberg #58119"),
    "hughes-dictionary-of-islam": dict(
        n=61526, prep=prep_hughes, sec=3, start=["A."], stop=["Index"],
        head=lambda s: s.strip().rstrip("."), fixes=[bold_headwords],
        edition="W. H. Allen, 1885, every article A–Z; the Arabic index, tables and illustrations left out",
        source="Project Gutenberg #61526"),
}


def build_gut(wid):
    cfg = dict(GUT[wid])
    prep = cfg.get("prep", lambda x: x)
    cfg["src"] = prepared(cfg["n"], lambda x: prep(prep_notes(x)))
    gut.WORKS[wid] = cfg
    n = gut.build(wid)
    if cfg.get("group"):
        n = group_sections(wid, cfg["group"])
    return n


# ── Wikisource: The Alchemy of Happiness (Field) ────────────────────────────────────────────
ALCHEMY = "The Alchemy of Happiness (Field)"
ALCHEMY_CH = ["The Knowledge of Self", "The Knowledge of God", "The Knowledge of This World",
              "The Knowledge of the Next World", "Concerning Music and Dancing as Aids to the Religious Life",
              "Concerning Self-Examination and the Recollection of God",
              "Marriage as a Help or Hindrance to the Religious Life", "The Love of God"]


def build_alchemy(wid):
    ws.WORKS[wid] = dict(
        sections=lambda: [(f"Chapter {roman(i)} — {t}", f"{ALCHEMY}/Chapter {roman(i)}", [])
                          for i, t in enumerate(ALCHEMY_CH, 1)],
        drop=[ALCHEMY, "The Alchemy of Happiness"] + ALCHEMY_CH + [f"Chapter {roman(i)}" for i in range(1, 9)])
    return ws.build(wid)


# ── CCEL: Aquinas, Summa contra Gentiles (Rickaby) ──────────────────────────────────────────
def build_aquinas(wid):
    ccel.WORKS[wid] = dict(
        src="aquinas_gentiles.xml", parts=["iv", "v", "vi", "vii"],
        head=lambda i, a: re.sub(r"^(Book [IVX]+)\.\s*", r"\1 — ", ccel.titled(i, a)))
    return ccel.build(wid)


# ── tertullian.org: Timothy I, Apology (Mingana) ────────────────────────────────────────────
def read_any(path):
    b = open(path, "rb").read()
    try:
        return b.decode("utf-8")
    except UnicodeDecodeError:
        return b.decode("cp1252")


def build_timothy(wid):
    """One page: the letter and the first day's debate, then the second day. Mingana's notes are
    numbered through (1–187) and keep that number."""
    s = read_any(os.path.join(SRC, "tertullian", "timothy_i_apology_01_text.htm"))
    notes = {}
    for m in re.finditer(r'<p[^>]*>\s*<A NAME="(\d+)"></A>\s*\d+\.(?:&nbsp;|\s)*<sup>[^<]*</sup>(?:&nbsp;|\s)*(.*?)</p>',
                         s, S | re.I):
        notes[m.group(1)] = m.group(2).strip()
    a = s.find("[Translated by Alphonse Mingana]"); a = s.find("</p>", a) + 4
    b = s.find("[Footnotes moved to the end")
    body = s[a:b]
    body = re.sub(r'<A NAME="p\d+"><SPAN CLASS=pb>\|\d+</SPAN></A>|\|\d+', " ", body, flags=re.I)
    body = re.sub(r'<A HREF="#(\d+)">\s*<sup>[^<]*</sup>\s*</A>(?:<sup>\s*</sup>)?',
                  lambda m: f"\x03{m.group(1)}\x04" if m.group(1) in notes else "", body, flags=re.I)
    cur = ["The First Day", [], []]
    secs = [cur]

    def marks(h):
        def rep(m):
            cur[2].append(m.group(1))
            return f'<sup><span class="lib-fn__marker">{m.group(1)}</span></sup>'
        return re.sub(r"\x03(\d+)\x04", rep, h)
    for m in re.finditer(r"<p([^>]*)>(.*?)</p>", body, S | re.I):
        x = inline(m.group(2))
        t = plain(re.sub(r"\x03\d+\x04", "", x)).strip()
        if not t or re.fullmatch(r"[-–—_*\s]+", t):
            continue
        if t.startswith("The Questions and Answers of the Second Day"):
            cur = ["The Second Day", [], []]
            secs.append(cur)
            continue
        if t.startswith("Here End the Questions and Answers of the First Day"):
            cur[1].append(f'<p class="lib-center"><em>{esc(t.rstrip(". "))}.</em></p>')
            continue
        cur[1].append(f"<p>{marks(x)}</p>")
    out = []
    for head, blocks, nids in secs:
        asides = [f'<aside class="lib-fn"><p><sup>{k}</sup> {inline(notes[k])}</p></aside>'
                  for k in dict.fromkeys(nids)]
        out.append(section(head, blocks + asides))
    return write(wid, out)


# ── The Internet Medieval Sourcebook: Anna Comnena, Alexiad (Dawes) ─────────────────────────
def build_alexiad(wid):
    """One long page. Books start at <a name="BOOK N">, followed by a bold subtitle line; the
    chapters are the Roman numerals that open paragraphs ('I. The Emperor Alexius …'); the
    bracketed numbers are the printed pages."""
    s = read_any(os.path.join(SRC, "fordham", "alexiad.html"))
    a = s.find('name="PREFACE"')
    b = s.find("This text is part of the", a)
    b = s.rfind("<hr", a, b)
    body = s[a:b].replace("</font>", "")
    toc = {}                          # the subtitles, from the page's own contents list
    for m in re.finditer(r'<a href="#(BOOK [IVXL]+)">BOOK [IVXL]+</a>(.*?)</p>', s, S):
        t = plain(inline(m.group(2))).strip(" .\u00a0")
        t = t.replace(" : ", "; ").replace(" - ", " — ").replace("Conpiracy", "Conspiracy")
        toc[m.group(1)] = re.sub(r"\s+", " ", t)
    parts = re.split(r'<p[^>]*>\s*(?:<b>\s*)?<a name="(BOOK [IVXL]+)"[^>]*>.*?</p>', body, flags=S | re.I)
    out = []
    for k in range(0, len(parts), 2):
        chunk = parts[k]
        if k == 0:
            head, blocks = "Preface", []
        else:
            label = "Book " + parts[k - 1].split()[1]
            sub = toc.get(parts[k - 1].upper(), "")
            m = re.match(r'\s*<p[^>]*>(.*?)</p>', chunk, S)
            first = re.sub(r"\W", "", plain(inline(m.group(1))).lower()) if m else ""
            if m and sub and first[:12] == re.sub(r"\W", "", sub.lower())[:12]:
                chunk = chunk[m.end():]       # the subtitle line under the book heading
            head = f"{label} — {sub}" if sub else label
            blocks = []
        last = 0                      # chapter numbers run in order; 'I In this wise' vs 'I am'
        for p in re.finditer(r"<p[^>]*>(.*?)</p>", chunk, S):
            x = inline(p.group(1))
            x = re.sub(r"\s*\[\d+\]\s*", " ", x).strip()
            t = plain(x)
            if not t or t in ("THE ALEXIAD OF ANNA COMNENA",):
                continue
            cm = re.match(r"^([IVXL]+)\.?\s+(?=[A-Z‘“\"'(])", x)
            if cm and ccel.imp.unroman(cm.group(1)) in (last + 1, last + 2):
                last = ccel.imp.unroman(cm.group(1))
                blocks.append(f"<h3>Chapter {cm.group(1)}</h3>")
                x = x[cm.end():]
                x = re.sub(r"^([A-Z])([A-Z]+)\b", lambda m: m.group(1) + m.group(2).lower(), x)
            blocks.append(f"<p>{x}</p>")
        out.append(section(head, blocks))
    return write(wid, out)


BUILDERS = {wid: build_gut for wid in GUT}
BUILDERS.update({"ghazali-alchemy-of-happiness": build_alchemy,
                 "aquinas-summa-contra-gentiles": build_aquinas,
                 "timothy-apology-al-mahdi": build_timothy,
                 "anna-comnena-alexiad": build_alexiad})

EDITIONS = {wid: (c["edition"], c["source"]) for wid, c in GUT.items()}
EDITIONS.update({
    "ghazali-alchemy-of-happiness": (
        "Tr. Claud Field (Wisdom of the East, John Murray, 1910), all eight chapters; the editors' "
        "note, preface and introduction left out", "Wikisource, The Alchemy of Happiness (Field)"),
    "aquinas-summa-contra-gentiles": (
        "Tr. Joseph Rickaby, Of God and His Creatures (Burns and Oates, 1905): an annotated "
        "translation with some abridgement, all four books", "CCEL, Aquinas, Summa contra Gentiles"),
    "timothy-apology-al-mahdi": (
        "Tr. Alphonse Mingana, Woodbrooke Studies 2 (Heffer, 1928), the whole debate with Mingana's "
        "notes; his introduction left out",
        "tertullian.org, Early Church Fathers — Additional Texts (transcribed by Roger Pearse, 2008)"),
    "anna-comnena-alexiad": (
        "Tr. Elizabeth A. S. Dawes (Kegan Paul, 1928), the preface and all fifteen books; the "
        "translator's introduction left out",
        "Internet Medieval Sourcebook, Fordham University (ed. Paul Halsall)"),
})

CATALOG = {
    "ghazali-confessions": dict(
        abbrev="GhazC", title="The Confessions (Deliverance from Error)", year=1108, type="apologetics",
        tradition="muslim", era="medieval", author="al-Ghazali",
        desc="The great Sunni theologian's account of his own search for certainty — through "
             "scholastic theology, the philosophers and the Ismaili teachers to the mystics — and "
             "of why he left his chair at Baghdad for the Sufi way."),
    "ghazali-alchemy-of-happiness": dict(
        abbrev="GhazA", title="The Alchemy of Happiness", year=1105, type="devotional",
        tradition="muslim", era="medieval", author="al-Ghazali",
        desc="Al-Ghazali's Persian handbook of the inner life, in Field's abridged English: knowing "
             "oneself, God, this world and the next; self-examination, marriage and the love of God."),
    "arnold-preaching-of-islam": dict(
        abbrev="ArnPI", title="The Preaching of Islam", year=1896, type="history",
        tradition="ecumenical", era="modern", author="T. W. Arnold",
        desc="How Islam spread by persuasion and settlement rather than by the sword: among the "
             "Christians of the Near East, Africa, Spain and the Balkans, and across Persia, India, "
             "China and the Malay world. Still cited; the appendices include the letter of "
             "al-Hashimi to al-Kindi."),
    "macdonald-muslim-theology": dict(
        abbrev="MacMT", title="Development of Muslim Theology, Jurisprudence, and Constitutional Theory",
        year=1903, type="history", tradition="ecumenical", era="modern", author="Duncan Black Macdonald",
        desc="The caliphate and the sects, the schools of law, and the growth of Muslim theology from "
             "the Mutazilites through al-Ashari to al-Ghazali, by a Hartford Seminary scholar; the "
             "appendices translate short creeds by al-Ashari, al-Ghazali and an-Nasafi."),
    "villehardouin-conquest-constantinople": dict(
        abbrev="VilleC", title="The Conquest of Constantinople", year=1213, type="history",
        tradition="roman-catholic", era="medieval", author="Geoffrey de Villehardouin",
        desc="A leader of the Fourth Crusade tells how the army raised to fight in Egypt was turned "
             "to Zara and then to Constantinople, which it took and sacked in 1204, and what followed "
             "in the Latin empire to 1207."),
    "pears-destruction-greek-empire": dict(
        abbrev="PearsGE", title="The Destruction of the Greek Empire", year=1903, type="history",
        tradition="ecumenical", era="modern", author="Edwin Pears",
        desc="Byzantium from the Latin conquest of 1204 to the Ottoman capture of Constantinople in "
             "1453: the rise of the Turks, the failed union of the churches, and a full account of "
             "the siege, by a lawyer who lived in the city for forty years."),
    "hughes-dictionary-of-islam": dict(
        abbrev="HughDI", title="A Dictionary of Islam", year=1885, type="reference",
        tradition="anglican", era="modern", author="Thomas Patrick Hughes",
        desc="A cyclopaedia of the doctrines, rites, ceremonies, customs and technical terms of "
             "Islam, with articles on the Qur'an, the traditions, law, sects and history.",
        perspective="Written by a Church Missionary Society missionary in Peshawar for missionaries "
                    "and officials. Its accounts of doctrine and practice draw on the classical "
                    "Muslim sources and are still useful, but the articles on Muhammad, the Qur'an "
                    "and Muslim life judge Islam from a Christian missionary's standpoint. Read it "
                    "beside al-Ghazali's own works in this library."),
    "aquinas-summa-contra-gentiles": dict(
        abbrev="AqSCG", title="Summa contra Gentiles (Of God and His Creatures)", year=1264,
        type="apologetics", tradition="roman-catholic", era="medieval", author="Thomas Aquinas",
        textType="selections",
        desc="Aquinas' summary of the faith for those who do not accept the Scriptures — traditionally "
             "said to be written for missionaries among Muslims and Jews in Spain — arguing from reason "
             "about God, creation, providence and last ends, then from revelation about the Trinity, "
             "the Incarnation and the sacraments."),
    "timothy-apology-al-mahdi": dict(
        abbrev="TimAp", title="Apology for Christianity before the Caliph al-Mahdi", year=781,
        type="apologetics", tradition="patristic", era="medieval",
        author="Timothy I, Patriarch of the Church of the East",
        desc="The patriarch's own account, in a letter, of two days of questions from the Abbasid "
             "caliph al-Mahdi at Baghdad: the Trinity, the Incarnation, the cross, Muhammad and the "
             "Qur'an, answered courteously and frankly. One of the earliest Christian–Muslim dialogues."),
    "anna-comnena-alexiad": dict(
        abbrev="Alex", title="The Alexiad", year=1148, type="history", tradition="orthodox",
        era="medieval", author="Anna Comnena",
        desc="A Byzantine princess's history of her father, the emperor Alexius I (1081–1118): wars "
             "with the Normans, Pechenegs and Seljuk Turks, the Bogomil heresy, and the First Crusade "
             "seen from Constantinople."),
}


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
        ed, src = EDITIONS[wid]
        e.update(totalSections=n, edition=ed, source=src, html_url=f"{wid}.html")
    abbrevs = [e["abbrev"] for e in idx]
    dup = {a for a in abbrevs if abbrevs.count(a) > 1}
    if dup:
        sys.exit(f"duplicate abbrevs: {sorted(dup)}")
    ko = hist.KEY_ORDER
    idx = [{k: e[k] for k in ko if k in e} | {k: v for k, v in e.items() if k not in ko} for e in idx]
    open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(idx, ensure_ascii=False, indent=2) + "\n")


FETCH = {
    os.path.join("tertullian", "timothy_i_apology_01_text.htm"):
        "https://www.tertullian.org/fathers/timothy_i_apology_01_text.htm",
    os.path.join("fordham", "alexiad.html"): "https://sourcebooks.fordham.edu/basis/AnnaComnena-Alexiad00.asp",
    os.path.join("ccel", "aquinas_gentiles.xml"): "https://ccel.org/ccel/a/aquinas/gentiles.xml",
}
FETCH.update({os.path.join("gutenberg", f"pg{c['n']}.html"):
              f"https://www.gutenberg.org/cache/epub/{c['n']}/pg{c['n']}-images.html" for c in GUT.values()})


def fetch():
    for rel, url in FETCH.items():
        path = os.path.join(SRC, rel)
        if os.path.exists(path):
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=300) as r:
            open(path, "wb").write(r.read())
        print("fetched", rel)
        time.sleep(2)
    for i in range(1, 9):                       # Wikisource pages are cached by ws.page
        ws.page(f"{ALCHEMY}/Chapter {roman(i)}")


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

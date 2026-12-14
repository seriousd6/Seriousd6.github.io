"""Wave 3 of the library expansion, batch B: other beliefs and the churches of the East from
harder sources (scans, half-transcribed books, very large editions).

    python -I scripts/import-library-beliefs-b.py fetch
    python -I scripts/import-library-beliefs-b.py build [ID ...]
    python -I scripts/import-library-beliefs-b.py list

Sources, work by work (each edition is pre-1931, so US public domain):
  * Project Gutenberg HTML (Marco Polo, Yule–Cordier): Yule's chapter notes kept as notes.
  * Wikisource proofread transcriptions (Budge's Paradise; most of M. R. James' Apocryphal New
    Testament), read with scripts/import-wikisource-works.py.
  * archive.org OCR (`<identifier>_djvu.txt`, cached in scratchpad/library-sources/archive/),
    cleaned by scripts/import-scanned-works.py (`clean_ocr`) and cut at the book's own headings
    with the helpers of scripts/import-library-islam-ocr.py. OCR footnotes cannot be tied back
    to their calls and are left out; each edition line says so.

A polemical or legendary text carries a `perspective` line (plan §5, balance rule).
Plan: docs/plans/library-quality-and-expansion.md §5, wave 3.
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
SRC = os.path.join(ROOT, "scratchpad", "library-sources")
OUT = os.path.join(LIB, "html")
S = re.S


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "scripts", file))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


gut = _load("gut", "import-gutenberg-works.py")
ws = _load("ws", "import-wikisource-works.py")
ocr = _load("ocr", "import-library-islam-ocr.py")
sw = ocr.sw
isl = ocr.isl
hist = isl.hist
esc, plain, inline = gut.esc, gut.plain, gut.inline


def section(head, blocks):
    h = esc(head).replace('"', "&quot;")
    body = "\n".join("  " + b for b in blocks)
    return f'<section data-heading="{h}">\n  <h2 class="lib-section__title">{esc(head)}</h2>\n{body}\n</section>'


def write(wid, secs):
    text = "\n\n".join(secs) + "\n"
    open(os.path.join(OUT, f"{wid}.html"), "w", encoding="utf-8", newline="\n").write(text)
    words = len(plain(re.sub(r'<aside class="lib-fn">.*?</aside>', "", text, flags=S)).split())
    print(f"{wid}: {len(secs)} sections, {words:,} words of text, "
          f"{text.count('<aside class=\"lib-fn\">')} notes")
    return len(secs)


def balanced_end(h, start):
    """Index just past the element that starts at `start` (nested same-name tags counted)."""
    tag = re.match(r"<(\w+)", h[start:]).group(1)
    depth = 0
    for t in re.finditer(rf"<(/?){tag}\b[^>]*>", h[start:]):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            return start + t.end()
    return len(h)


# ── Marco Polo (Yule, 3rd edition revised by Cordier, 1903) ──────────────────────────────────
POLO = [  # (file, start id, end id, heading)
    ("pg10636.html", "PROLOGUE", "BOOK_FIRST", "Prologue"),
    ("pg10636.html", "BOOK_FIRST", "BOOK_SECOND",
     "Book I. From the Lesser Armenia to the Court of the Great Kaan at Chandu"),
    ("pg10636.html", "BOOK_SECOND", "INDEX", "Book II, Part I. The Kaan, His Court and Capital"),
    ("pg12410.html", "BOOK_II_PART_II", "BOOK_II_PART_III",
     "Book II, Part II. Journey to the West and South-West of Cathay"),
    ("pg12410.html", "BOOK_II_PART_III", "BOOK_THIRD",
     "Book II, Part III. Journey Southward through the Eastern Provinces of Cathay and Manzi"),
    ("pg12410.html", "BOOK_THIRD", "BOOK_IVA",
     "Book III. Japan, the Archipelago, Southern India, and the Coasts and Islands of the Indian Sea"),
    ("pg12410.html", "BOOK_IVA", "APPENDICES",
     "Book IV. Wars among the Tartar Princes, and Some Account of the Northern Countries"),
]
POLO_TOKEN = re.compile(r'<h4\b|<div class="subh4"|<blockquote\b|<p\b|<div class="center-container"'
                        r'|<div class="poetry"|<table\b|<div class="fig')


def polo_tokens(h):
    """(kind, html) for each top-level block of a stretch of the Gutenberg file."""
    i = 0
    while True:
        m = POLO_TOKEN.search(h, i)
        if not m:
            return
        s = m.start()
        if m.group(0) in ("<h4", "<p"):
            tag = m.group(0)[1:]
            e = h.find(f"</{tag}>", s) + len(tag) + 3
        else:
            e = balanced_end(h, s)
        kind = {"<h4": "h4", '<div class="subh4"': "sub", "<blockquote": "bq", "<p": "p",
                "<table": "table"}.get(m.group(0), "verse" if "poetry" in m.group(0) or "center-container" in m.group(0) else "fig")
        yield kind, h[s:e]
        i = e


ANCHOR = re.compile(r'<a class="fnanchor[^"]*" href="#([^"]+)"[^>]*>.*?</a>', S)


def polo_inline(x):
    x = ANCHOR.sub(lambda m: f"\x03{m.group(1)}\x04", x)
    return inline(x)


def verse_lines(x):
    out = []
    for line in re.findall(r'<div class="i\d+">(.*?)</div>', x, S):
        t = polo_inline(line)
        if plain(t).strip():
            out.append(t)
    return out


def note_blocks(bq):
    """Paragraphs of a notes blockquote, grouped by note: [(id or None, [html, ...])]."""
    inner = bq[bq.find(">") + 1:bq.rfind("</blockquote>")]
    notes, cur = [], None
    for kind, x in polo_tokens(inner):
        if kind == "fig":
            continue
        if kind == "bq":                                  # a quotation inside a note
            paras = [polo_inline(p) for k, p in polo_tokens(x[x.find(">") + 1:]) if k == "p"]
        elif kind == "verse":
            paras = [" / ".join(verse_lines(x))]
        elif kind == "table":
            rows = []
            for r in re.findall(r"<tr\b.*?</tr>", x, S):
                cells = [polo_inline(c) for c in re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", r, S)]
                cells = [c for c in cells if plain(c).strip()]
                if cells:
                    rows.append(" — ".join(cells))
            paras = rows
        else:
            lab = re.search(r'<a class="label[^"]*" href="#[^"]*" id="([^"]+)"', x)
            if lab:
                cur = (lab.group(1), [])
                notes.append(cur)
                x = re.sub(r'<a class="label[^"]*"[^>]*>.*?</a>\s*(?:—|-)?', "", x, count=1, flags=S)
            paras = [polo_inline(x)]
        paras = [p for p in paras if plain(p).strip()]
        if not paras:
            continue
        if cur is None:
            cur = (None, [])
            notes.append(cur)
        cur[1].extend(paras)
    return notes


def build_polo(wid):
    secs = []
    files = {}
    for fn, a, b, head in POLO:
        if fn not in files:
            files[fn] = open(os.path.join(SRC, "gutenberg", fn), encoding="utf-8").read()
        h = files[fn]
        s = re.search(rf'<h3[^>]*id="{a}"', h).start()
        e = re.search(rf'<h[23][^>]*id="{b}"', h).start()
        chunk = h[s:e]
        chunk = re.sub(r'<span class="pagenum"[^>]*>.*?</span>', " ", chunk, flags=S)
        chunk = re.sub(r'<p class="footnote".*?</p>', "", chunk, flags=S)   # the editors' own few
        blocks, notes, order = [], {}, []
        chapter_notes = []          # notes of the current chapter, for orphans
        cited = set()
        last_p = None

        def flush_orphans():
            nonlocal chapter_notes
            if last_p is not None:
                for nid in chapter_notes:
                    if nid not in cited:
                        blocks[last_p] = blocks[last_p].replace("</p>", f"\x03{nid}\x04</p>")
            chapter_notes = []
        pending_head = None
        for kind, x in polo_tokens(chunk):
            if kind == "h4":
                flush_orphans()
                num = re.search(r"(?i)chapter\s+([IVXLC]+)", plain(inline(x)))
                pending_head = f"Chapter {num.group(1).upper()}"
                blocks.append(f"<h3>{esc(pending_head)}</h3>")
                continue
            if kind == "sub":
                sub = plain(inline(ANCHOR.sub("", x))).strip()
                sub = re.sub(r"\s*\[\d+\]$", "", sub).rstrip(".")
                if pending_head and blocks and blocks[-1] == f"<h3>{esc(pending_head)}</h3>":
                    blocks[-1] = f"<h3>{esc(pending_head)}. {esc(sub)}</h3>"
                continue
            if kind == "fig":
                continue
            if kind == "bq":
                nb = note_blocks(x)
                if any(nid for nid, _ in nb):
                    for nid, paras in nb:
                        if nid is None:              # a lead-in before the first numbered note
                            if chapter_notes:
                                notes[chapter_notes[-1]].extend(paras)
                            else:
                                blocks.extend(f"<p>{p}</p>" for p in paras)
                            continue
                        notes[nid] = paras
                        chapter_notes.append(nid)
                    continue
                quote = [p for _, ps in nb for p in ps]
                if quote:
                    blocks.append("<blockquote>" + "".join(f"<p>{p}</p>" for p in quote) + "</blockquote>")
                    cited.update(re.findall(r"\x03([^\x04]+)\x04", "".join(quote)))
                continue
            if kind == "verse":
                for line in verse_lines(x):
                    blocks.append(f'<p class="lib-verse">{line}</p>')
                    cited.update(re.findall(r"\x03([^\x04]+)\x04", line))
                continue
            if kind == "table":
                continue
            t = polo_inline(x)
            if not plain(re.sub(r"\x03[^\x04]+\x04", "", t)).strip():
                continue
            if not any(b and b.startswith("<h3>") for b in blocks):
                if re.fullmatch(r"(?:BOOK|PART) [IVX]+\.?.*", plain(t).strip()) or plain(t).isupper():
                    continue
            blocks.append(f"<p>{t}</p>")
            cited.update(re.findall(r"\x03([^\x04]+)\x04", t))
            last_p = len(blocks) - 1
        flush_orphans()
        out, asides = [], []

        def mark(m):
            nid = m.group(1)
            if nid not in notes or nid in order:
                return ""
            order.append(nid)
            label = re.search(r"(\d+)$", nid).group(1) if re.search(r"(\d+)$", nid) else "*"
            body = "".join(f"<p>{'<sup>' + label + '</sup> ' if k == 0 else ''}{p}</p>"
                           for k, p in enumerate(notes[nid]))
            asides.append(f'<aside class="lib-fn">{body}</aside>')
            return f'<sup><span class="lib-fn__marker">{label}</span></sup>'
        for b in blocks:
            out.append(re.sub(r"\x03([^\x04]+)\x04", mark, b))
        secs.append(section(head, out + asides))
    return write(wid, secs)


# ── shared OCR helpers ───────────────────────────────────────────────────────────────────────
def roman_value(r):
    vals = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    return sum(-vals[c] if i + 1 < len(r) and vals[r[i + 1]] > vals[c] else vals[c] for i, c in enumerate(r))


def to_roman(n):
    out = ""
    for v, r in ((100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out += r; n -= v
    return out


def caps_line(l):
    """A running head: a line of two or more words, mostly capitals."""
    letters = [c for c in l if c.isalpha()]
    return len(l.split()) >= 2 and len(letters) >= 6 and sum(c.isupper() for c in letters) / len(letters) > 0.8


def group_sections(chs, n, label):
    """[(number, h3 title, blocks)] → sections of about n, headed '<label> a–b'."""
    secs = []
    k = len(chs)
    parts = max(1, round(k / n))
    size = -(-k // parts)
    for i in range(0, k, size):
        part = chs[i:i + size]
        a, b = part[0][0], part[-1][0]
        blocks = []
        for _, t, bl in part:
            blocks += [ocr.h3(t)] + bl
        secs.append(sw.section(f"{label} {a}–{b}" if a != b else f"{label} {a}", blocks))
    return secs


# ── Isaac of Nineveh, Mystic Treatises (Wensinck, 1923) ──────────────────────────────────────
ISAAC_FN = "IsaacOfNinevehMysticTreatises.txt"
ISAAC_MISREAD = {749: 3, 9647: 37, 16285: 68}      # "Ill", "XXXVll", "LXVJII"
ISAAC_END = 19812                                  # the General Register


def isaac_titles():
    """The 82 titles, from the Wikisource transcription's table of contents."""
    h = ws.page("Mystic Treatises")
    h = re.sub(r"<style.*?</style>", "", h, flags=S)
    t = html.unescape(re.sub(r"<[^>]+>", "\n", h))
    ls = [re.sub(r"\s+", " ", l).strip() for l in t.split("\n")]
    ls = [l for l in ls if l]
    out = []
    for l in ls[ls.index("Contents") + 1:]:
        if l.startswith("This work is a translation"):
            break
        l = re.sub(r"(\s*\.\s*){3,}.*$", "", l).strip()
        if not l or re.fullmatch(r"[\d\s.]+", l):
            continue
        if l == "Will Strengthen You." or l.startswith("Rope To"):
            continue                                 # stray lines on the contents page
        if out and l[0].islower():
            out[-1] += " " + l                       # a title the contents page wrapped
            continue
        out.append(l)
    out = [gut.heading_case(re.sub(r"\|", "]", x).upper()).replace("’S ", "’s ") for x in out]
    out = [re.sub(r"'S\b", "'s", x) for x in out]
    out = [re.sub(r"(?<=[.(] )([a-z])|(?<=\()([a-z])", lambda m: (m.group(1) or m.group(2)).upper(), x) for x in out]
    short = []
    for n, x in enumerate(out, 1):
        if n == 7:
            x = "On the Character of Trust in God, and for Whom It Is Becoming to Trust in God"
        elif len(x) > 150:
            x = re.split(r"(?<=[.?]) ", x)[0]
        if len(x) > 160:
            cut = max(x.rfind(j, 0, 140) for j in (" and ", ", ", "; ", " with ", " which "))
            if cut < 60:
                cut = x.rfind(" ", 0, 140)
            x = re.sub(r"(?:\s+(?:the|of|a|an|in|to|from|and|by|for|with|that|which))+$", "", x[:cut].rstrip(",;")) + " …"
        short.append(x.rstrip("."))
    return short


def isaac_body(raw):
    ls = []
    for l in raw.split("\n"):
        if caps_line(l):
            continue                                 # running head ("ON THE SPEECH OF … 151")
        l = re.sub(r'^[\d"\',]{1,4}\s+(?=[A-Za-z(\[])', "", l)   # Bedjan's page in the margin
        l = re.sub(r"(?<=\S)\s?\d\)", "", l)          # a note call
        ls.append(l)
    return "\n".join(ls)


def build_isaac(wid):
    raw = open(os.path.join(sw.CACHE, ISAAC_FN), encoding="utf-8").read().replace("\r", "").split("\n")
    starts = {}
    for i, l in enumerate(raw[:ISAAC_END - 1], 1):
        m = re.fullmatch(r"\s*([IVXLC]{1,7})\s*\.?\s*", l)
        if m and i >= 31:
            starts[i] = roman_value(m.group(1))
    starts.update(ISAAC_MISREAD)
    order = sorted(starts)
    nums = [starts[i] for i in order]
    if nums != list(range(1, 83)):
        sys.exit(f"isaac: treatise numbers out of order: {nums}")
    titles = isaac_titles()
    if len(titles) != 82:
        sys.exit(f"isaac: {len(titles)} titles in the contents")
    chs = []
    for k, a in enumerate(order):
        b = order[k + 1] if k + 1 < len(order) else ISAAC_END
        body = "\n".join(raw[a:b - 1])
        n = k + 1
        if n >= 7:
            _, body = ocr.head_lines(body, max_lines=14)
        blocks = ocr.paras(isaac_body(body), drop=[r"^Completed are the six treatises"])
        if n == 6:
            blocks.append("<p>Completed are the six treatises on the behaviour of excellence.</p>")
        t = to_roman(n) if n <= 6 else f"{to_roman(n)}. {titles[k]}"
        chs.append((to_roman(n), t, blocks))
    secs = [sw.section("Six Treatises on the Behaviour of Excellence", sum(([ocr.h3(t)] + bl for _, t, bl in chs[:6]), []))]
    secs += group_sections(chs[6:], 12, "Treatises")
    return ocr.write(wid, secs)


# ── M. R. James, The Apocryphal New Testament (Oxford, 1924) ─────────────────────────────────
# Wikisource has proofread most of the book; the Bartholomew and Assumption texts and the great
# Acts (John, Peter, Andrew, Thomas, Philip) are not yet transcribed there and come from the OCR.
JAMES = "The Apocryphal New Testament (1924)"
JAMES_FN = "JAMESApocryphalNewTestament1924.txt"
JAMES_PARTS = [  # (section heading, [(h3 or None, "ws:<subpage>" | (first line, end line, {line: h4}))])
    ("Preface", [(None, "ws:Preface")]),
    ("Fragments of Early Gospels and Lost Heretical Books", [
        (None, "ws:Fragments of Early Gospels"),
        ("Lost Heretical Books", "ws:Lost Heretical Books"),
        ("The Fayoum Gospel-Fragment", "ws:Fragments of Gospels/The Fayoum Gospel-Fragment"),
        ("The Oxyrhynchus Sayings of Jesus", "ws:Fragments of Gospels/The Oxyrhynchus Sayings of Jesus"),
        ("Fragment of a Gospel", "ws:Fragments of Gospels/Fragment of a Gospel"),
        ("Fragment of Another Gospel", "ws:Fragments of Gospels/Fragment of another Gospel"),
        ("Coptic Fragments", "ws:Fragments of Gospels/Coptic Fragments"),
        ("Agrapha", "ws:Agrapha")]),
    ("Infancy Gospels", [
        (None, "ws:Infancy Gospels"),
        ("The Book of James, or Protevangelium", "ws:Infancy Gospels/The Book of James"),
        ("The Gospel of Thomas", "ws:Infancy Gospels/The Gospel of Thomas"),
        ("Appendixes to the Gospel of Thomas", "ws:Infancy Gospels/Appendixes to the Gospel of Thomas"),
        ("The Gospel of Pseudo-Matthew", "ws:Infancy Gospels/Gospel of Pseudo-Matthew"),
        ("The Gospel of the Birth of Mary", "ws:Infancy Gospels/The Gospel of the Birth of Mary"),
        ("The Arabic Gospel of the Infancy", "ws:Infancy Gospels/The Arabic Gospel of the Infancy"),
        ("The Armenian Gospel of the Infancy", "ws:Infancy Gospels/The Armenian Gospel of the Infancy"),
        ("The History of Joseph the Carpenter", "ws:Infancy Gospels/The History of Joseph the Carpenter"),
        ("Coptic Lives of the Virgin", "ws:Infancy Gospels/Coptic Lives"),
        ("A Modern Infancy Gospel, and Other Modern Forgeries", "ws:Infancy Gospels/A modern Infancy Gospel")]),
    ("Passion Gospels", [
        (None, "ws:Passion Gospels"),
        ("The Gospel of Peter", "ws:Passion Gospels/The Gospel of Peter"),
        ("The Gospel of Nicodemus, or Acts of Pilate", "ws:Passion Gospels/The Gospel of Nicodemus"),
        ("Coptic Narratives of the Ministry and Passion",
         "ws:Passion Gospels/Coptic Narratives of the Ministry and Passion"),
        ("Other Appendixes to the Acts of Pilate", "ws:Passion Gospels/Other Appendixes to the Acts of Pilate"),
        ("The Gospel of Bartholomew", (12466, 13441, {})),
        ("The Book of the Resurrection of Christ by Bartholomew the Apostle", (13443, 13762, {})),
        ("The Book of John the Evangelist", (13762, 13887, {13783: None, 13829: None, 13855: None})),
        ("The Assumption of the Virgin", (13888, 16055, {13950: None}))]),
    ("The Acts of John", [(None, (16055, 18696, {16076: "The Acts of John"}))]),
    ("The Acts of Paul", [(None, "ws:Acts/The Acts of Paul")]),
    ("The Acts of Peter", [(None, (20638, 22866, {}))]),
    ("The Acts of Andrew", [(None, (22867, 24606, {}))]),
    ("The Acts of Thomas", [(None, (24607, 28841, {}))]),
    ("The Secondary Acts", [
        (None, (28842, "The next, and most famous of the secondary romances", {28867: "The Acts of Philip"})),
        ("The Acts of Andrew and Matthias", "ws:The Secondary Acts/The Acts of Andrew and Matthias"),
        ("The Acts of Peter and Andrew", "ws:The Secondary Acts/The Acts of Peter and Andrew"),
        ("The Martyrdom of Matthew", "ws:The Secondary Acts/The Martyrdom of Matthew"),
        ("The Apostolic History of Pseudo-Abdias", "ws:The Secondary Acts/The Apostolic History of Pseudo-Abdias"),
        ("Notices of Minor Acts", "ws:The Secondary Acts/Notices of Minor Acts")]),
    ("Epistles", [
        (None, "ws:Epistles"),
        ("The Letters of Christ and Abgarus", "ws:Epistles/The Letters of Christ and Abgarus"),
        ("The Letter of Lentulus", "ws:Epistles/The Letter of Lentulus"),
        ("The Epistle to the Laodiceans", "ws:Epistles/The Epistle to the Laodiceans"),
        ("A Fragment, Perhaps of an Epistle", "ws:Epistles/A fragment"),
        ("The Correspondence of Paul and Seneca", "ws:Epistles/The correspondence of Paul and Seneca"),
        ("The Epistle of the Apostles", "ws:Epistles/The Epistle of the Apostles")]),
    ("Apocalypses", [
        (None, "ws:Apocalypses"),
        ("The Apocalypse of Peter", "ws:Apocalypses/The Apocalypse of Peter"),
        ("The Apocalypse of Paul", "ws:Apocalypses/The Apocalypse of Paul"),
        ("The Apocalypse of Thomas", "ws:Apocalypses/The Apocalypse of Thomas"),
        ("The Apocalypse of the Virgin", "ws:Apocalypses/The Apocalypse of the Virgin"),
        ("The Revelation of Stephen", "ws:Apocalypses/The Revelation of Stephen")]),
]


def ocr_segment(raw, a, b, heads, counts):
    """OCR lines a … b-1 → blocks: the book's one-off capital lines (and `heads`) become <h4>
    sub-headings; running heads (repeated, carrying a page number, or a misreading of a repeated
    one) are dropped."""
    import difflib
    key = lambda l: re.sub(r"\s+", " ", re.sub(r"[^A-Z ]", "", l.upper())).strip()
    frequent = [k for k, n in counts.items() if n >= 3 and len(k) >= 8]

    def running(l, seen):
        k = key(l)
        if counts[k] >= 3 or re.search(r"\b\d{2,}\b|\d[a-z]?\s", l) or k in seen or len(k) < 8:
            return True
        return any(f in k or difflib.SequenceMatcher(None, k, f).ratio() > 0.8 for f in frequent)

    def junk(l):
        t = re.sub(r"\s", "", l)
        return sum(c.isalpha() for c in t) < 0.6 * len(t)
    chunks, cur, seen = [], [], set()
    n = a
    while n < b:
        l = raw[n - 1]
        if n in heads:
            if heads[n]:
                chunks.append(("text", cur)); cur = []
                chunks.append(("head", heads[n]))
            n += 1
            continue
        if caps_line(l) or (junk(l) and l.strip() and len(l.strip()) > 6):
            group = [l]
            while n + 1 < b and raw[n].strip() and (caps_line(raw[n]) or re.fullmatch(r"\s*[A-Z][A-Z-]{5,}\s*", raw[n])):
                n += 1
                group.append(raw[n - 1])
            keep = []
            for g in group:
                if junk(g) or running(g, seen):
                    seen.add(key(g))
                    continue
                seen.add(key(g))
                keep.append(g.strip())
            if keep:
                chunks.append(("text", cur)); cur = []
                chunks.append(("head", ocr.title(" ".join(keep))))
            n += 1
            continue
        cur.append(l)
        n += 1
    chunks.append(("text", cur))
    blocks = []
    for kind, x in chunks:
        if kind == "head":
            blocks.append(f"<h4>{esc(x.replace('Gardeners', 'Gardener’s'))}</h4>")
        else:
            blocks += ocr.paras("\n".join(x))
    out = []
    for blk in blocks:
        if out and out[-1].startswith("<h4>") and blk.startswith("<h4>"):
            out[-1] = out[-1][:-5] + ": " + blk[4:]
            continue
        out.append(blk)
    return out


def build_james(wid):
    import collections
    raw = open(os.path.join(sw.CACHE, JAMES_FN), encoding="utf-8").read().replace("\r", "").split("\n")
    key = lambda l: re.sub(r"\s+", " ", re.sub(r"[^A-Z ]", "", l.upper())).strip()
    counts = collections.Counter(key(l) for l in raw if caps_line(l))
    secs = []
    for head, items in JAMES_PARTS:
        blocks, asides = [], []
        for h3, src in items:
            if h3:
                blocks.append(ocr.h3(h3))
            if isinstance(src, str):
                b, a = ws.blocks_of(ws.page(f"{JAMES}/{src[3:]}"), [head, h3 or ""])
                blocks += b; asides += a
            else:
                a, b, heads = src
                if isinstance(b, str):
                    b = next(i for i, l in enumerate(raw, 1) if i > a and l.strip().startswith(b))
                blocks += ocr_segment(raw, a, b, heads, counts)
        secs.append(sw.section(head, blocks + asides))
    text = ws.rejoin("\n\n".join(secs) + "\n")
    text = re.sub(r"(\w)¬\s+(\w)", r"\1\2", text).replace("Pseudo-melito", "Pseudo-Melito")
    for x, y in sw.OCR_WORDS.items():
        text = text.replace(x, y) if not x.startswith("re:") else re.sub(x[3:], y, text)
    open(os.path.join(OUT, f"{wid}.html"), "w", encoding="utf-8", newline="\n").write(text)
    words = len(plain(re.sub(r'<aside class="lib-fn">.*?</aside>', "", text, flags=S)).split())
    print(f"{wid}: {len(secs)} sections, {words:,} words, {text.count('<aside class=\"lib-fn\">')} notes")
    return len(secs)


# ── Budge, The Paradise or Garden of the Holy Fathers (1907) ─────────────────────────────────
PAR = "The Paradise/Volume "
PAR_PAL = "1/Book 1/The Paradise of Palladius/"
PAR_TITLE_FIX = [(r"\bBow a Man\b", "How a Man"), (r"the Interior of Every Man", "the Inferior of Every Man")]
# Wikisource has not transcribed p. 282 of vol. I: the heading and first lines of Jerome's
# chapter on John of Diolcos come from the scan's OCR (theparadiseorgar01unkwuoft), corrected.
PAR_PATCH = {"1/The history of the Monks/Chapter 28": (
    "<p>Chapter xxviij: The Triumph of John</p>",
    "AND we saw another blessed man whose name was John, and he was an Abbâ of the monks in the city "
    "of Dikâpolis; and grace clung to him even as unto Abraham, and his beard flowed down like that of "
    "Aaron. He worked ")}


PAR_HEAD = re.compile(r"<p>(?:Chapter|History)\s+([ivxlcj]+|[IVXLCJ]+|\d+)(?:<sup>[^<]*</sup>)?\s*[.:]\s*(.*)</p>$", S)


def par_run(rels):
    """[(h3 title, blocks, asides)] for a run of Wikisource pages, cut at the book's own chapter
    headings ("Chapter ix. …"): the pages break in mid-chapter, so the run is joined first."""
    out, intro = [], []
    for rel in rels:
        b, a = ws.blocks_of(ws.page(PAR + rel))
        if rel.endswith("Further Remarks by Palladius"):
            out.append(["Further Remarks by Palladius", [], []])
        if rel in PAR_PATCH:
            head, lead = PAR_PATCH[rel]
            b = [head, b[0].replace("<p>", "<p>" + lead, 1)] + b[1:]
        for x in b:
            m = PAR_HEAD.match(x)
            if m and len(plain(x)) < 400:
                num = m.group(1)
                num = num if num.isdigit() else str(roman_value(num.upper().replace("J", "I")))
                t = f"{num}. " + gut.heading_case(plain(m.group(2)).strip())
                for y, z in PAR_TITLE_FIX:
                    t = re.sub(y, z, t)
                out.append([t, [], []])
            elif out:
                out[-1][1].append(x)
            elif not (len(plain(x)) < 60 and not plain(x).rstrip().endswith(".")) or plain(x).startswith("Here"):
                intro.append(x)
        (out[-1][2] if out else []).extend(a)
    if out and intro:
        out[0][1][:0] = intro
    return [tuple(c) for c in out]


def par_sections(run, size, label):
    secs = []
    step = -(-len(run) // max(1, round(len(run) / size)))
    for i in range(0, len(run), step):
        part = run[i:i + step]
        blocks, asides = [], []
        for t, b, a in part:
            blocks += [ocr.h3(t)] + b; asides += a
        nums = [re.match(r"(\d+)\.", t) for t, _, _ in part]
        nums = [m.group(1) for m in nums if m]
        first, last = (nums[0], nums[-1]) if nums else (None, None)
        head = f"{label} {first}–{last}" if first and first != last else label
        secs.append(sw.section(head, blocks + asides))
    return secs


def build_paradise(wid):
    secs = []
    for head, rel in (("Preface", "1/Preface"), ("Introduction, by E. A. Wallis Budge", "1/Introduction")):
        b, a = ws.blocks_of(ws.page(PAR + rel), [head, "Preface", "Introduction"])
        secs.append(sw.section(head, b + a))
    b, a = ws.blocks_of(ws.page(PAR + "1/The Life of St. Anthony"), ["The Life of St. Anthony"])
    secs.append(sw.section("The Life of St. Anthony, by Athanasius", b + a))
    epistle = []
    for n, t in ((1, "The Epistle of Palladius to Lausus"), (2, "The Plan of the Book of Paradise"), (3, "Counsels to Lausus")):
        b, a = ws.blocks_of(ws.page(PAR + PAR_PAL + f"Chapter {n}"), ["The Paradise of Palladius", "The First History"])
        epistle.append((t, b, a))
    hist = par_run([PAR_PAL + f"The Histories of the Holy Men/History {n}" for n in range(1, 69)])
    first = par_sections(hist[:23], 23, "The Paradise of Palladius, Book I: Histories")
    blocks = sum(([ocr.h3(t)] + b for t, b, a in epistle), [])
    first[0] = first[0].replace('<h2 class="lib-section__title">', "\x00", 1)
    head_end = first[0].index("\n", first[0].index("\x00"))
    first[0] = first[0][:head_end + 1].replace("\x00", '<h2 class="lib-section__title">') + \
        "\n".join("  " + x for x in blocks) + "\n" + first[0][head_end + 1:]
    secs += first + par_sections(hist[23:], 23, "The Paradise of Palladius, Book I: Histories")
    book2 = par_run([f"1/Book 2/Chapter {n}" for n in range(1, 45)])
    secs += par_sections(book2, 22, "The Paradise of Palladius, Book II: Histories")
    rule = par_run([f"1/The Rule of Pachomius at Tabenna/Chapter {n}" for n in range(1, 22)]
                   + ["1/The Rule of Pachomius at Tabenna/Further Remarks by Palladius"])
    secs += par_sections(rule, 30, "The Rule of Pachomius at Tabenna")
    secs[-1] = re.sub(r"The Rule of Pachomius at Tabenna \d+–\d+", "The Rule of Pachomius at Tabenna", secs[-1])
    monks = par_run([f"1/The history of the Monks/Chapter {n}" for n in range(1, 31)])
    secs += par_sections(monks, 15, "St. Jerome's History of the Monks: Chapters")
    sayings = par_run([f"2/Book 1/Chapter {n}" for n in range(1, 15)])
    for a, b in ((0, 4), (4, 7), (7, 8), (8, 10), (10, 14)):
        blocks, asides = [], []
        for t, bl, asd in sayings[a:b]:
            blocks += [ocr.h3(t)] + bl; asides += asd
        secs.append(sw.section(f"The Sayings of the Fathers: Chapters {to_roman(a + 1)}–{to_roman(b)}"
                               if b - a > 1 else f"The Sayings of the Fathers: Chapter {to_roman(b)}", blocks + asides))
    for rel, head in (("Questions And Answers On The Rule Of Life Of The Holy Men",
                       "Questions and Answers on the Rule of Life of the Holy Men"),
                      ("Questions By The Pupils And The Answers To The Same By The Holy Fathers And Monks",
                       "Questions by the Pupils and Answers by the Holy Fathers"),
                      ("Questions And Answers On The Vision Of The Mind", "Questions and Answers on the Vision of the Mind"),
                      ("Appendix", "Appendix: Questions of the Brethren and Answers of the Fathers")):
        b, a = ws.blocks_of(ws.page(PAR + "2/Book 2/" + rel), [head, rel])
        secs.append(sw.section(head, b + a))
    return write(wid, [ws.rejoin(s) for s in secs])


# ── shared: OCR books cut at their own headings ──────────────────────────────────────────────
GARBLED = re.compile(r"\s*\((?=[^()]{0,40}\))(?=[^()]*[§|^$%#@{}<>~£¥*\\]|[^()]*\b[A-Za-z]{1,2}\s+[A-Za-z]{1,2}\b"
                     r"(?![^()]*[a-z]{4}))[^()]*\)")


def ungarble(blocks):
    """Chinese (or Syriac) characters quoted in brackets come out of the OCR as noise:
    "(ffj jg 3§)". Such a bracket is dropped; "(7)", "(i.e. …)" and "(A.D. 781)" stay."""
    return [GARBLED.sub("", b) for b in blocks]


def ocr_book(fn, parts, words=None, promote=True):
    """parts: [(section heading, first line, end line, {line: h4 or None})] → sections, each cut
    with ocr_segment; one-off capital lines become sub-headings (<h3> when `promote`)."""
    import collections
    raw = open(os.path.join(sw.CACHE, fn), encoding="utf-8").read().replace("\r", "").split("\n")
    key = lambda l: re.sub(r"\s+", " ", re.sub(r"[^A-Z ]", "", l.upper())).strip()
    counts = collections.Counter(key(l) for l in raw if caps_line(l))
    secs = []
    for head, a, b, heads in parts:
        if isinstance(b, str):
            b = next(i for i, l in enumerate(raw, 1) if i > a and l.strip().startswith(b))
        blocks = ungarble(ocr_segment(raw, a, b, heads, counts))
        if promote:
            blocks = [re.sub(r"^<h4>(.*)</h4>$", r"<h3>\1</h3>", x) for x in blocks]
        secs.append(sw.section(head, blocks))
    return secs


def write_ocr(wid, secs, words=None):
    text = "\n\n".join(secs) + "\n"
    text = re.sub(r"(\w)¬\s+(\w)", r"\1\2", text)
    return ocr.write(wid, [text], words)


# ── Saeki, The Nestorian Monument in China (SPCK, 1916) ───────────────────────────────────────
SAEKI_FN = "nestorianmove00saekuoft.txt"
SAEKI = [
    ("Introductory Note, Prefaces", 117, 364, {}),
    ("Part I. Introduction", 370, 8193, {}),
    ("Part II. The Translation of the Inscription", 8200, "*  This is the Syriac name Hanan-isho", {}),
    ("Part III. Notes on the Text", 10499, 13986, {}),
    ("Appendices", 13986, 15145, {}),
]


def build_saeki(wid):
    return write_ocr(wid, ocr_book(SAEKI_FN, SAEKI))


# ── registry ─────────────────────────────────────────────────────────────────────────────────
BUILDERS = {
    "marco-polo-travels": build_polo,
    "budge-paradise-holy-fathers": build_paradise,
    "james-apocryphal-new-testament": build_james,
    "isaac-nineveh-mystic-treatises": build_isaac,
}
EDITIONS = {
    "marco-polo-travels": (
        "Tr. Sir Henry Yule, 3rd edition revised by Henri Cordier (John Murray, 1903), all four "
        "books with Yule's and Cordier's notes; the introductory notices, memoir, appendices and "
        "illustrations left out",
        "Project Gutenberg #10636, #12410"),
    "budge-paradise-holy-fathers": (
        "Tr. E. A. Wallis Budge from the Syriac compilation of ʿAnan-Ishoʿ (The Paradise or Garden of "
        "the Holy Fathers, 2 vols., Chatto & Windus, 1907), complete: Budge's preface and introduction, "
        "Athanasius' Life of Antony, the two books of Palladius, the Rule of Pachomius, Jerome's History "
        "of the Monks, the Sayings of the Fathers and the Questions and Answers; the indexes left out",
        "Wikisource (proofread transcription); the opening of vol. I p. 282, not yet transcribed there, "
        "from the archive.org scan"),
    "james-apocryphal-new-testament": (
        "M. R. James, The Apocryphal New Testament (Clarendon Press, Oxford, 1924), complete but for the "
        "two short appendices and the indexes. The gospels, the Acts of Paul, the secondary Acts, the "
        "epistles and the apocalypses with James's notes come from Wikisource; the Bartholomew and "
        "Assumption texts and the Acts of John, Peter, Andrew, Thomas and Philip, not yet transcribed "
        "there, from the scan's OCR, without their footnotes",
        "Wikisource; archive.org (JAMESApocryphalNewTestament1924)"),
    "isaac-nineveh-mystic-treatises": (
        "Tr. A. J. Wensinck from Bedjan's Syriac text (Verhandelingen der Koninklijke Akademie van "
        "Wetenschappen te Amsterdam, n.r. XXIII.1, 1923), all eighty-two treatises; the introduction "
        "(not in the scan), the registers and the footnotes left out; the titles follow the contents "
        "page of the Wikisource transcription, the longest shortened",
        "archive.org OCR (IsaacOfNinevehMysticTreatises); titles from Wikisource"),
}
CATALOG = {
    "marco-polo-travels": dict(
        abbrev="Polo", title="The Book of Ser Marco Polo", year=1298, type="history",
        tradition="roman-catholic", era="medieval", author="Marco Polo (with Rustichello of Pisa)",
        desc="The Venetian merchant's account of twenty-four years in Asia, dictated in a Genoese "
             "prison: Kublai Khan's court, the Mongol empire, the Church of the East's communities "
             "from Persia to China, Muslim and Buddhist lands, India and the Indian Ocean. Yule's "
             "notes are a small encyclopedia of medieval Asia."),
    "budge-paradise-holy-fathers": dict(
        abbrev="PardHF", title="The Paradise of the Holy Fathers", year=420, type="devotional",
        tradition="patristic", era="patristic", author="Palladius, Jerome and the Desert Fathers",
        desc="The Syriac church's great book of the desert: Athanasius' Life of Antony, Palladius' "
             "histories of the monks and nuns of Egypt and Palestine, the Rule of Pachomius, Jerome's "
             "History of the Monks, and hundreds of sayings of the fathers on prayer, humility, "
             "watchfulness and love, gathered in the seventh century by ʿAnan-Ishoʿ."),
    "james-apocryphal-new-testament": dict(
        abbrev="JamANT", title="The Apocryphal New Testament", year=200, type="apocrypha",
        tradition="patristic", era="patristic", author="Various (tr. M. R. James)",
        desc="The gospels, acts, epistles and apocalypses that circulated beside the New Testament but "
             "were never received into it: the Protevangelium, the infancy gospels, the Gospel of Peter "
             "and Acts of Pilate, the Acts of John, Paul, Peter, Andrew and Thomas, the Apocalypses of "
             "Peter and Paul, with James's introductions to each.",
        perspective="These books are not Scripture. The church set them aside as spurious, and several "
                    "(the Acts of John and of Thomas, parts of the Bartholomew texts) teach Gnostic or "
                    "Docetic ideas. James collected them for what they show of early Christian legend, "
                    "piety and imagination, and of how the canon was distinguished from them."),
    "isaac-nineveh-mystic-treatises": dict(
        abbrev="IsNin", title="Mystic Treatises", year=680, type="devotional",
        tradition="patristic", era="patristic", author="Isaac of Nineveh (Isaac the Syrian)",
        desc="The ascetic homilies of the seventh-century bishop of Nineveh and hermit of the Church of "
             "the East: on solitude, prayer, tears, humility, temptation and the love of God. Read "
             "across the churches of the East, Greek and Syriac alike, ever since."),
}


def update_index(built):
    isl.CATALOG.update(CATALOG)
    isl.EDITIONS.update(EDITIONS)
    isl.update_index(built)
    p = os.path.join(LIB, "index.json")
    idx = json.loads(open(p, encoding="utf-8").read())
    for e in idx:
        if e["id"] in built and e["id"] in TEXT_TYPE:
            e["textType"] = TEXT_TYPE[e["id"]]
    ko = hist.KEY_ORDER
    idx = [{k: e[k] for k in ko if k in e} | {k: v for k, v in e.items() if k not in ko} for e in idx]
    open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(idx, ensure_ascii=False, indent=2) + "\n")


TEXT_TYPE = {}


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        for wid in BUILDERS:
            print(wid, "—", EDITIONS[wid][0][:90])
    elif cmd == "build":
        ids = sys.argv[2:] or list(BUILDERS)
        built = {wid: BUILDERS[wid](wid) for wid in ids}
        update_index(built)
    else:
        sys.exit(__doc__)

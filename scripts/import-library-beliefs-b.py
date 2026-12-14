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
        if re.match(r"\s*(?:[ivxlcIVXLC]{1,5}|Mil|Vlll?)\s+\S", l) or re.search(r"\s(?:[ivxlcIVXLC]{1,5})\s*$", l):
            return True                          # a page number in roman figures beside the head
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
            while n + 1 < b and n + 1 not in heads and raw[n].strip() \
                    and (caps_line(raw[n]) or re.fullmatch(r"\s*[A-Z][A-Z-]{5,}\s*", raw[n])):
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
            blocks += ocr.paras("\n".join(x).strip(), drop=[r"^[\[{(]?\s*To\s*face\b", r"^\(The title is translated"])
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
def ungarble(blocks):
    """Chinese (or Syriac) characters quoted in brackets come out of the OCR as noise:
    "(ffj jg 3§)". A bracket with no English word, number or note numeral in it is dropped;
    "(7)", "(i.e. …)" and "(A.D. 781)" stay. A stray run of symbols goes too."""
    v = sw.vocab()

    def bracket(m):
        c = m.group(1)
        if re.fullmatch(r"\s*(?:[ivxlcIVXLC]{1,6}|\d{1,3}[a-z]?)\s*", c) or re.search(r"\d{2,}", c):
            return m.group(0)
        if any(w.lower() in v for w in re.findall(r"[A-Za-z]{3,}", c)):
            return m.group(0)
        return ""
    out = []
    for blk in blocks:
        blk = re.sub(r"\s*\(([^()<>]{0,60})\)", bracket, blk)
        blk = re.sub(r"\s*\(?\S*[$%§|^#@£¥]\S*", "", blk)
        out.append(blk)
    return out


def ocr_book(fn, parts, words=None, promote=True, fix=None):
    """parts: [(section heading, first line, end line, {line: h4 or None})] → sections, each cut
    with ocr_segment; one-off capital lines become sub-headings (<h3> when `promote`)."""
    import collections
    raw = open(os.path.join(sw.CACHE, fn), encoding="utf-8").read().replace("\r", "").split("\n")
    if fix:
        raw = fix(raw)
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
    secs = [re.sub(r"(\w)¬\s+(\w)", r"\1\2", x) for x in secs]
    return ocr.write(wid, secs, words)


# ── Saeki, The Nestorian Monument in China (SPCK, 1916) ───────────────────────────────────────
SAEKI_FN = "nestorianmove00saekuoft.txt"
SAEKI = [
    ("Introductory Note and Prefaces", 117, 364, {
        117: "Introductory Note, by Lord William Gascoyne-Cecil", 161: None, 164: "Preface, by A. H. Sayce",
        225: None, 228: "The Author's Preface", 346: None, 357: None}),
    ("Part I. Introduction", 370, 8193, {548: None, 2136: None, 2427: None, 3309: None, 3310: None}),
    ("Part II. The Translation of the Inscription", 8200, 8814, {8233: None}),
    ("Part III. Notes on the Text", 10499, 13986, {}),
    ("Appendix I. The Inscription of A-lo-han (A.D. 710)", 14025, 14093, {}),
]


def build_saeki(wid):
    return write_ocr(wid, ocr_book(SAEKI_FN, SAEKI))


# ── Rockhill, The Journey of William of Rubruck (Hakluyt Society, 1900) ──────────────────────
RUB_FN = "journeyofwilliam00ruys.txt"
RUB_TEXT = (2712, 16300)                 # the two journeys; the "(213)" page numbers of the Latin go
RUB_INITIALS = {                         # chapter openings whose decorated initial the OCR lost
    4177: ("N", "IN"), 4495: ("O", "TO"), 6724: ("HEN", "WHEN"), 6853: ("SN", "IN"),
    10525: ("JN", "IN"), 11079: ("^|N", "IN"), 11641: ("T", "AT"), 12046: ("T", "IT"),
    13569: ("HAD", "I HAD"), 15523: ("HEN", "WHEN"), 16144: ("T", "I"), 2729: (",HEN", "WHEN")}
RUB_INITIALS_TEXT = [("<p>N publishing", "<p>IN publishing"), ("<p>HE country", "<p>THE country"),
                     ("<p>T the time when", "<p>AT the time when"), ("<p>N 1222", "<p>IN 1222")]
RUB_CITES = re.compile(
    r"op\.\s*ci|d'Avezac|\b(?:supra|infra|ibid)\b|Yule|Hakluyt|Bretschneider|\b[Cc]onf\.?\s|Joinville|"
    r"Ibn Batuta|Klaproth|Marco Polo|\b[PR]lan de Carpi|\bpp?\.\s*\d|e[ti] seq|Rockhill|\bMSS?\.|"
    r"\b[ivx]{1,5},\s+\d{2,}")
RUB = [
    ("Rockhill's Preface", 172, 322, {}),
    ("Introductory Notice", 322, 1842, {}),
    ("The Journey of John of Pian de Carpine, 1245–1247", 2712, 4165, {
        **{n: None for n in range(2712, 2721)},
        2722: "Chapter I. Of the Route We Went, and of the Countries through Which We Passed",
        3537: "Chapter II. Concerning the Arrangement of the Emperor's Court",
        4081: "Chapter III. Concerning the Route We Travelled in Coming Back"}),
    ("The Narrative of Friar Benedict the Pole", 4165, 4478, {n: None for n in range(4165, 4174)}),
    ("Rubruck I. To the Crimea; the Tartars and Their Ways", 4478, 6724, {n: None for n in range(4478, 4492)}),
    ("Rubruck II. To Scacatai, Sartach and Baatu", 6724, 8929, {}),
    ("Rubruck III. From Baatu's Camp across Asia to Mangu Chan", 8929, 11079, {}),
    ("Rubruck IV. At the Court of Mangu Chan", 11079, 13569, {}),
    ("Rubruck V. The Debate before the Chan, and the Road Back to Baatu", 13569, 15523, {}),
    ("Rubruck VI. Through Armenia and Turkey to Syria", 15523, 16300, {}),
]


def rub_fix(raw):
    raw = list(raw)
    for n, (old, new) in RUB_INITIALS.items():
        if raw[n - 1].lstrip().startswith(old):
            raw[n - 1] = new + raw[n - 1].lstrip()[len(old):]
        else:
            print(f"  rubruck: line {n} does not open with {old!r}: {raw[n - 1][:40]!r}")
    # each page is laid out: body, two blank lines, the footnotes, the next page's running head.
    # A block after two blank lines that opens with anything but a capital is a footnote (or a
    # note carried over from the page before); everything from it to the running head goes.
    notes = False
    for i in range(171, RUB_TEXT[1] - 1):
        l = raw[i]
        if caps_line(l) or re.fullmatch(r"\s*[\dIl]{1,3}\s+[A-Z][A-Z\s.,'’]+|[A-Z][A-Z\s.,'’]+\s[\dIlO]{1,3}\s*", l):
            notes = False                # a running head
        elif l.strip() and not raw[i - 1].strip() and (
                not raw[i - 2].strip() and re.match(r"\s*(?:[^A-Z(\s]|\((?!\d{3}\))|[1-9I]\s)", l)
                or re.match(r"\s*(?:[1-9]|\^\|?|[*■-])\s{1,3}[A-Z(]", l)):
            notes = True
        elif l.strip() and not raw[i - 1].strip() and i >= RUB_TEXT[0] - 1:
            j = i
            while j < len(raw) and raw[j].strip():
                j += 1
            if RUB_CITES.search(" ".join(x.strip() for x in raw[i:j])):
                notes = True             # the friars never cite Yule or "op. cit."; the editor does
        if notes:
            raw[i] = ""
    for i in range(171, 1842):           # the preface's and the notice's running heads, its signature
        if re.fullmatch(r"\s*\S{0,8}\s*(?:PREFACE|INTRODUCTORY\s+NOTICE)\.?\s*\S{0,8}\s*|\s*W\.\s+WOODVILLE\s+ROCKHILL\.\s*", raw[i]):
            raw[i] = ""
    a, b = RUB_TEXT
    for i in range(a - 1, b - 1):
        l = raw[i]
        if l.strip() and not re.fullmatch(r"\s*\(\d{3}\)\S?\s*", l):
            l = re.sub(r"\s*\(\d{3}\)'?(?=[\s,.;:)]|$)", "", l)
            l = re.sub(r"\(\d{3}\)(?=[A-Za-z])", "", l)
        if re.fullmatch(r"\s*[A-Z]{1,2}\s*\d{0,2}\s*", l):
            l = ""                       # a printer's signature at the foot of the page ("G 3")
        elif not raw[i - 1].strip() and not caps_line(l) \
                and re.match(r"\s*(?:[-*]|\^\|?|[1-9])\s+[A-Z(]", l):
            l = re.sub(r"^\s*(?:[-*]|\^\|?|[1-9])\s+", "* ", l)   # a footnote's mark
        raw[i] = l
    return raw


def build_rubruck(wid):
    secs = ocr_book(RUB_FN, RUB, fix=rub_fix)
    out = []
    for x in secs:
        for a, b in RUB_INITIALS_TEXT:
            x = x.replace(a, b)
        x = re.sub(r"\s*<p>(?:\d|\* )[^<]{0,200}</p>", "", x)     # a stray short note
        x = re.sub(r"(?<=[\w.,;:?!)\"'’])\*(?=[\s<])", "", x)          # a call to a note left out
        x = re.sub(r"\s+\d\s+[A-Z][a-z]+(?: [A-Z][a-z]+)?, op\. ?ci[^<]{0,40}?\.(?=</p>)", "", x)
        out.append(x)
    return write_ocr(wid, out)


# ── Elishe, The History of Vartan, tr. C. F. Neumann (Oriental Translation Fund, 1830) ─────────
VARTAN_FN = "thehistoryofvartan.txt"
VARTAN_TEXT = (1141, 4931)               # the history itself; Neumann's endnotes follow
VARTAN = [
    ("Neumann's Preface", 168, 1073, {168: None}),
    ("Dedication: To the Priest David, of the House of the Mamigonians", 1073, 1141, {1073: None, 1076: None}),
    ("Chapter I. A Review of the Times", 1141, 1439, {n: None for n in range(1141, 1153)}),
    ("Chapter II. Events in the Country towards the East", 1439, 2610, {1439: None, 1442: None}),
    ("Chapter III. Of the Union for the Holy Belief of the Church", 2610, 3609, {2610: None, 2613: None}),
    ("Chapter IV. Of the Apostasy of the Prince of Siunik and His Ungodly Friends", 3609, 3858,
     {3609: None, 3612: None}),
    ("Chapter V. Of the Insurrection in the Country towards the East", 3858, 4074, {n: None for n in range(3858, 3863)}),
    ("Chapter VI. The Second Battle of the Armenians against the King of the Persians", 4074, 4326,
     {n: None for n in range(4074, 4082)}),
    ("Chapter VII. A Further Account of the Bravery of the Armenians, and of the Iniquity of the "
     "Godless Vasag", 4326, 4931, {n: None for n in range(4326, 4330)}),
]


def vartan_fix(raw):
    raw = list(raw)
    for i, l in enumerate(raw):
        if re.search(r"Digitized by", l):
            raw[i] = ""
            continue
        if VARTAN_TEXT[0] <= i + 1 < VARTAN_TEXT[1]:
            l = re.sub(r"\s*\b[aA]\s*[.\-]\s*[dD]\s*[.\-]\s*\d{3}\s*[.<,]?(?=\s|$)", " ", l)   # margin dates
        l = re.sub(r"\s*/?\s*\(\s*[\d*]{1,2}\s*\)|(?<=\w)\s*[/?]\s*[\d\s*\"”'’®]{1,6}\)|C?\*+\)", "", l)  # note calls
        l = re.sub(r"^\s*(?:[/•'_]\s*)+(?=[A-Z])", "", l).replace(" • ", " ")
        raw[i] = l
    return raw


def build_vartan(wid):
    secs = ocr_book(VARTAN_FN, VARTAN, fix=vartan_fix)
    secs = [s.replace("<p>When* the", "<p>When the").replace(" • ", " ") for s in secs]
    secs = [re.sub(r"\s*<p>[•*]?\s*Here some spiritual reflections are omitted\.</p>", "", s) for s in secs]
    return write_ocr(wid, secs)


# ── Mingana, The Early Spread of Christianity in Central Asia (1925) and in India (1926) ──────
MING_CA_FN = "earlyspreadofchr00ming.txt"
MING_CA = [
    ("Part I. The Peoples beyond the Oxus and Their Conversion", 53, 1145, {}),
    ("Part I (continued). The Bishoprics of Central Asia", 1145, 1811, {
        1145: None, 1147: "A. Western Banks of the River", 1285: None, 1287: "B. Eastern Banks of the River"}),
    ("Part I (continued). Monuments, Gravestones and Writings", 1811, 2469, {
        1811: None, 1813: "A. The Monument of Si-ngan-fu", 1976: None, 1978: "B. Gravestones",
        2096: None, 2098: "C. Liturgical Manuscripts", 2232: None, 2234: "D. Manichaean Writings",
        2373: None, 2375: "E. Central Asian Alphabets", 2385: None, 2387: "F. Miscellanies"}),
    ("Part II. The Letter of Philoxenus: Introduction", 2469, 2940, {2469: None}),
    ("Part III. The Letter of Philoxenus to Abu ʿAfr: Translation", 2940, 3716, {2940: None, 2942: None}),
    ("Appendices", 3716, 3889, {
        3716: None, 3718: "Appendix I. Strength of Christianity beyond the Oxus in A.D. 650",
        3756: None, 3758: "Appendix II. Statement of the Canonists on the Episcopal Sees beyond the Oxus",
        3771: None, 3773: "A. Ibn at-Tayyib", 3833: None, 3835: "B. ʿAbdishoʿ"}),
]
MING_IN_FN = "earlyspreadofchr00ming_0.txt"
MING_IN = [
    ("Part I. Thomas, Persia and the Earliest Witnesses", 53, 1014, {}),
    ("Part I (continued). India in the Writers of East and West", 1014, 1774, {}),
    ("Part I (continued). The Malabar Church and the Coming of the Portuguese", 1774, 2810, {}),
    ("Part II. Synods and Bishoprics", 2810, 3402, {
        2810: None, 2868: None, 2870: "A. Bishoprics in the Proximity of India", 3174: None,
        3176: "B. Bishoprics in India Proper"}),
    ("Part III. Remaining Traces and Monuments", 3402, 3988, {
        3402: None, 3404: None, 3406: "A. Liturgical Manuscripts", 3705: None, 3707: "B. Monuments and Inscriptions"}),
]


def drop_short_notes(secs):
    """A footnote that slipped past clean_ocr: a short paragraph opening with its number."""
    return [re.sub(r"\s*<p>[’']?\s*\d{1,2}\s+[A-Z][^<]{0,350}</p>", "", x) for x in secs]


def build_mingana_ca(wid):
    return write_ocr(wid, drop_short_notes(ocr_book(MING_CA_FN, MING_CA)))


def build_mingana_in(wid):
    return write_ocr(wid, drop_short_notes(ocr_book(MING_IN_FN, MING_IN)))


# ── Stewart, Nestorian Missionary Enterprise (T. & T. Clark, 1928) ─────────────────────────────
STEWART_FN = "nestorianmission0000revj.txt"
STEWART = [  # (heading, first line, end line, lines of the printed heading)
    ("Foreword, by Samuel M. Zwemer", 91, 191, 1),
    ("Introduction", 885, 1274, 1),
    ("Chapter I. The Church in Persia, Its Missionary Centre", 1274, 1886, 3),
    ("Chapter II. Contributing Factors: Persecution and Monastic Bible Training Schools", 1886, 3259, 3),
    ("Chapter III. Nestorianism in Arabia", 3259, 4309, 2),
    ("Chapter IV. Expansion in Central and Eastern Asia", 4309, 5377, 2),
    ("Chapter V. Syrian Christians of South-West India", 5377, 6801, 2),
    ("Chapter VI. Nestorian Missionary Enterprise in Further Asia", 6801, 8063, 3),
    ("Chapter VII. The Nestorian Sino-Syriac Monument at Hsi-an-fu and the Spread of Christianity in "
     "China and Japan", 8063, 9330, 4),
    ("Chapter VIII. Semiryechensk Cemetery Inscriptions", 9330, 10012, 2),
    ("Chapter IX. Factors in the Decadence of Nestorian Missionary Activity: Persecution, Deception, "
     "Compromise", 10012, 11849, 4),
    ("Chapter X. Additional Factors in Nestorian Decadence: Extermination by Mongols and Tamerlane, "
     "Absorption by Roman Catholicism", 11849, 13417, 5),
    ("Chapter XI. By-Products of Nestorianism", 13417, 13877, 2),
    ("Chapter XII. Present Condition. Conclusion", 13877, 15313, 2),
]


def counted_heads(fn, table):
    """[(heading, a, b, n)] → ocr_book parts, the printed heading's first n lines (blank ones not
    counted) dropped."""
    raw = open(os.path.join(sw.CACHE, fn), encoding="utf-8").read().replace("\r", "").split("\n")
    parts = []
    for head, a, b, n in table:
        heads, i = {}, a
        while len(heads) < n:
            if raw[i - 1].strip():
                heads[i] = None
            i += 1
        parts.append((head, a, b, heads))
    return parts


def strip_page_notes(raw, a, b, start=r"\s*(?:[^A-Z(\s]|\((?!\d{3}\))|[1-9I]\s)"):
    """Blank each page's footnotes in raw lines a … b-1. The pages are laid out: body, two blank
    lines, the notes, the next page's running head; a block after two blank lines that opens with
    a note mark (or anything but a capital) begins the notes, which run to the running head."""
    raw = list(raw)
    notes, after_head = False, False
    for i in range(a - 1, b - 1):
        l = raw[i]
        if not l.strip():
            continue
        if caps_line(l) or re.fullmatch(r"\s*[\dIl]{1,3}\s+[A-Z][A-Z\s.,'’]+|[A-Z][A-Z\s.,'’]+\s[\dIlO]{1,3}\s*", l):
            notes, after_head = False, True      # a running head; the body follows it
            continue
        if not after_head and not raw[i - 1].strip() and not raw[i - 2].strip() and re.match(start, l):
            notes = True
        after_head = False
        if notes:
            raw[i] = ""
    return raw


def build_stewart(wid):
    parts = counted_heads(STEWART_FN, STEWART)
    out = []
    fix = lambda raw: strip_page_notes(raw, 91, 15313)
    for x in drop_short_notes(ocr_book(STEWART_FN, parts, fix=fix)):
        x = re.sub(r"\*\s?(?=[A-Z][^<’*]{0,400}’)", "‘", x)          # the OCR reads an opening ‘ as *
        x = re.sub(r"\s*<p>[^<]{0,300}</p>",
                   lambda m: "" if re.search(r"\bpp?[.,]\s*[\dIl]|Vol\.|[Ii]bid|op\.\s*cit", m.group(0)) else m.group(0), x)
        x = re.sub(r"\s*<h3>(?:Enterprise|Xxviii Introduction)</h3>", "", x)
        x = x.replace("<h3>The Name</h3>", "<h3>Appendix A. The Name</h3>").replace(
            "<h3>The Bible of the Nestorians", "<h3>Appendix B. The Bible of the Nestorians")
        out.append(x)
    return write_ocr(wid, out)


# ── Legge, The Religions of China (Hodder & Stoughton, 1880) ───────────────────────────────────
LEGGE_FN = "thereligionsofch00legguoft.txt"
LEGGE = [  # the four lectures; Legge's notes after each are left out
    ("Lecture I. Confucianism: Its Doctrine and Worship of God", 242, 2178),
    ("Lecture II. Confucianism: Its Worship of the Dead, and Teaching about Man", 2496, 5365),
    ("Lecture III. Taoism, as a Religion and a Philosophy", 5645, 8137),
    ("Lecture IV. The Chinese Religions, as Compared with Christianity", 8390, 10773),
]


def legge_fix(raw):
    """The lecture's own title goes (the section heading carries it); each numbered division
    ("II." over a title in ordinary type) becomes one capital line, which ocr_segment makes a
    sub-heading."""
    raw = list(raw)
    for _, a, b in LEGGE:
        i = a - 1
        raw[i] = ""
        i += 1
        while not raw[i].strip() or caps_line(raw[i]):
            raw[i] = ""
            i += 1
        while i < b - 1:
            if re.fullmatch(r"\s*[IVXL]{1,5}\.\s*", raw[i]):
                j, title = i + 1, []
                while j < b - 1 and not raw[j].strip():
                    j += 1
                while j < b - 1 and raw[j].strip() and len(title) < 4:
                    title.append(raw[j].strip())
                    j += 1
                t = " ".join(title)
                if len(t) < 160 and t.endswith("."):
                    raw[i] = (raw[i].strip() + " " + re.sub(r"(\w) (\w)", r"\1 \2", t)).upper()
                    for k in range(i + 1, j):
                        raw[k] = ""
                    i = j
                    continue
            i += 1
    return raw


def build_legge(wid):
    secs = ocr_book(LEGGE_FN, [(h, a, b, {}) for h, a, b in LEGGE], fix=legge_fix)
    out = []
    for x in secs:
        x = re.sub(r"<p>(?:[\dIil]{1,3}|[ivx]{1,4})\.\s+['~\-*•p]*", "<p>", x)    # Legge's paragraph numbers
        x = re.sub(r"<p>v?HE ", "<p>THE ", x).replace(" -*• ", " ")
        x = re.sub(r"\s*<h3>[^<]*</h3>|\s*<p>[A-Z]{4,}\.</p>", "", x)     # one division a lecture: no need
        out.append(x)
    return write_ocr(wid, drop_short_notes(out))


# ── World Missionary Conference 1910, Report of Commission IV ──────────────────────────────────
WMC_FN = "in.ernet.dli.2015.167824.txt"
WMC = [
    ("Chapter I. Introduction", 748, 1000, 2),
    ("Chapter II. Animistic Religions", 1000, 2464, 2),
    ("Chapter III. Chinese Religions", 2464, 4154, 2),
    ("Chapter IV. The Religions of Japan", 4154, 6497, 2),
    ("Chapter V. Islam", 6497, 8117, 2),
    ("Chapter VI. Hinduism", 8117, 10927, 2),
    ("Chapter VII. General Conclusions", 10927, 13723, 2),
    ("Concluding Note", 13723, 13973, 1),
    ("Appendix A. Burma, Siam, Ceylon", 13973, 14422, 2),
    ("Appendix B. Bahaism", 14422, 14480, 2),
    ("Supplement: Presentation and Discussion of the Report in the Conference, 18 June 1910", 14480, 16496, 1),
]


def build_wmc(wid):
    """A sub-heading printed on two lines loses a line in ocr_segment when that line is also a
    frequent one ("HINDRANCES IN THE WAY OF CONVERSION TO" / "CHRISTIAN FAITH"); such pairs are
    given whole here."""
    raw = open(os.path.join(sw.CACHE, WMC_FN), encoding="utf-8").read().replace("\r", "").split("\n")
    parts = []
    for head, a, b, heads in counted_heads(WMC_FN, WMC):
        for i in range(a + 3, b - 1):
            l, nxt = raw[i - 1], raw[i]
            caps = lambda x: re.fullmatch(r"\s*[A-Z][A-Z ,;:'’-]+\s*", x)
            if caps(l) and caps(nxt) and len(l.split()) >= 3 and "MISSIONARY MESSAGE" not in l + nxt:
                heads[i] = ocr.title(l.strip() + " " + nxt.strip())
                heads[i + 1] = None
        parts.append((head, a, b, heads))
    secs = ocr_book(WMC_FN, parts)
    secs = [re.sub(r"\s*<h3>Com\. IV[^<]*</h3>", "", x) for x in secs]
    return write_ocr(wid, drop_short_notes(secs), WMC_WORDS)


WMC_WORDS = {"<h3>To Christianity</h3>": "<h3>Hindrances in the Way of Conversion to Christianity</h3>",
             "Attraciion": "Attraction", "Immortal Itv": "Immortality", "Subreme God": "Supreme God",
             "Repulsloxx": "Repulsion", "Especial Ly": "Especially", "<h3>Jhe ": "<h3>The "}


# ── The Russian Primary Chronicle, tr. S. H. Cross (Harvard Studies and Notes XII, 1930) ───────
CROSS_FN = "doncarlosthemeha0000fred.txt"
CROSS_END = 16258
CROSS = [
    ("Cross's Introduction", 4305, 7291, {
        4298: None, 4301: None, 4305: None, 4308: "Manuscripts and Editions", 4479: "Authorship",
        4813: "Composition", 5420: "Sources", 5948: "Chronology", 6266: "The Traditional Origin of Rus",
        7196: None}),
    ("The Chronicle I. The Origins of Rus", 7291, 7711, {7291: None, 7292: None}),
    ("The Chronicle II. Rurik, Oleg and Igor (859–945)", 7711, 8666, {}),
    ("The Chronicle III. Olga and Svyatoslav (945–972)", 8666, 9292, {}),
    ("The Chronicle IV. Yaropolk and Vladimir; the Conversion of Rus (973–1015)", 9292, 10968, {}),
    ("The Chronicle V. Boris and Gleb; Yaroslav the Wise (1015–1054)", 10968, 11882, {}),
    ("The Chronicle VI. The Sons of Yaroslav (1054–1093)", 11882, 13501, {}),
    ("The Chronicle VII. Svyatopolk and Vladimir Monomakh (1093–1110)", 13501, 15102, {}),
    ("Appendix I. The Testament of Vladimir Monomakh", 15210, 15696, {15210: None, 15213: None, 15216: None}),
    ("Appendix II. Monomakh's Letter to Oleg, and a Prayer", 15696, 15906, {
        15696: None, 15699: "A. Letter of Vladimir Monomakh to Oleg, Son of Svyatoslav",
        15851: "B. Prayer Attributed to Vladimir Monomakh"}),
    ("Appendix III. Events of 1110–1113 from the Hypatian Text", 15906, CROSS_END, {15906: None, 15909: None}),
]


def cross_fix(raw):
    return [re.sub(r"\s*\[\s*(?:H\s*\d?\s*)?\d{1,3}\s*\]\s*", " ", l) if 7291 <= i + 1 < CROSS_END else l
            for i, l in enumerate(raw)]                                   # Karski's page numbers


def build_cross(wid):
    secs = ocr_book(CROSS_FN, CROSS, fix=cross_fix)
    secs = [re.sub(r"\s*<p>Note\. The pages of the latest diplomatic text[^<]*</p>", "", x) for x in secs]
    secs = [x.replace("<p>HE earliest", "<p>THE earliest").replace("<p>Tuts letter", "<p>This letter")
            for x in secs]
    secs[0] = re.sub(r"\s*<p>[’‘']?\s*\d{1,2}\s*[A-Z][^<]*</p>", "", secs[0])      # the introduction's notes
    return write_ocr(wid, drop_short_notes(secs))


# ── Budge, The Book of the Saints of the Ethiopian Church (Cambridge, 1928), 4 vols. ──────────
SYN_V1, SYN_V2, SYN_V34 = "bookofsaintsofet0001unse.txt", "bookofsaintsofet0002unse.txt", "bookofsaintsofet00yait.txt"
SYN = [  # (file, heading, first line, end line, month name or None); vols. III–IV only on the microfilm
    (SYN_V1, "Budge's Preface", 224, 374, None),
    (SYN_V1, "Budge's Introduction", 374, 5609, None),
    (SYN_V1, "The First Month: Maskaram (September 8 – October 7)", 6488, 11220, "Maskaram"),
    (SYN_V1, "The Second Month: Tekemt (October 8 – November 6)", 11220, 15513, "Tekemt"),
    (SYN_V1, "The Third Month: Hedar (November 7 – December 6)", 15513, 20254, "Khedar"),
    (SYN_V2, "The Fourth Month: Takhshash (December 7 – January 5)", 1103, 6694, "Takhshash"),
    (SYN_V2, "The Fifth Month: Ter (January 6 – February 4)", 6694, 12821, "Ter"),
    (SYN_V2, "The Sixth Month: Yakatit (February 5 – March 6)", 12821, 16872, "Yakatit"),
    (SYN_V34, "The Seventh Month: Magabit (March 7 – April 5)", 18593, 23779, "Magabit"),
    (SYN_V34, "The Eighth Month: Miyazya (April 6 – May 5)", 23779, 27208, "Miyazya"),
    (SYN_V34, "The Ninth Month: Genbot (May 6 – June 4)", 27208, 32417, "Genbot"),
    (SYN_V34, "The Tenth Month: Sane (June 5 – July 4)", 33504, 37955, "Sane"),
    (SYN_V34, "The Eleventh Month: Hamle (July 5 – August 3)", 37955, 44115, "Hamle"),
    (SYN_V34, "The Twelfth Month: Nahase (August 4 – September 2)", 44115, 48452, "Nahasse"),
    (SYN_V34, "The Intercalary Month: Paguemen (September 3 – 7)", 48452, 49418, "Paguemen"),
]
SYN_SHOW = {"Khedar": "Hedar", "Nahasse": "Nahase"}
SYN_DAYS = {"Paguemen": 6}


SYN_INVOKE = re.compile(r"\bNAME\s+OF\s+\w+\s+FATHER|IN\s+\w+\s+NAME\s+OF|FATHER\s+AND\W+\w+\s+SON|"
                        r"SON\s+AND\s+THE\s+HOLY|AND\s+THE\s+HOLY\s+GHOST|HOLY\s+GHOS|GHOST,\s+ONE\s+GOD")
SYN_FURNITURE = re.compile(r"MONTH\s*[—-]|SYNAXARIUM|CAMBRIDGE\s*:|^\s*\(?[A-Za-z]{3,5}\.?\s*\d{1,2}\s*[-–]|End\s+of\s+Volume", re.I)


def syn_day(raw, i, month):
    """Line i (1-based) heads a day ('XIII. Magabit', 'I. TAKHSHASH', 'Ik YARATIT'): a short line
    whose last word is like the month's name, or any short line just before the invocation that
    opens each day. → the day's number (0 when the numeral is unreadable), or None."""
    import difflib
    l = raw[i - 1].strip()
    if not l or len(l) > 26 or SYN_INVOKE.search(l) or SYN_FURNITURE.search(l):
        return None
    m = re.fullmatch(r"\[?([A-Za-z1]{1,8})[.,]?\s+([A-Za-z£ffi0-9\\]{2,12})[.,;:\]^]{0,2}", l)
    like = m and difflib.SequenceMatcher(None, m.group(2).lower(), month.lower()).ratio() >= 0.6
    j = i
    while j < len(raw) and not raw[j].strip():
        j += 1
    before_invocation = j < len(raw) and SYN_INVOKE.search(raw[j])
    if not (like or before_invocation and len(l.split()) <= 4 and not l.endswith(".")):
        return None
    toks = l.split()
    if l.startswith("(") or not re.search(r"[A-Za-z]{2}", l) or re.search(r"[“”\"]", l):
        return None                      # "(JUNE 5-JULY 4)", "979", "•"
    if l.endswith(".") and re.fullmatch(r"[a-z]{2,}", toks[0]) and toks[0] in sw.vocab():
        return None                      # prose ending just before the invocation: "baptized PETER."
    if len(toks) == 1 and difflib.SequenceMatcher(None, toks[0].lower()[-len(month):], month.lower()).ratio() < 0.4:
        return None                      # "SON", "iki"
    if m:
        r = m.group(1).upper().replace("L", "I").replace("J", "I").replace("1", "I").replace("T", "I")
        if re.fullmatch(r"[IVX]+", r):
            try:
                return roman_value(r)
            except Exception:
                pass
    return 0


def syn_names():
    """Names the clean volumes print in capitals (AHAB, PETER), for the microfilm, whose OCR
    reads them in lower case ("ahab", "peter"): any word in capitals there that the clean volumes
    never use in lower case."""
    caps, lower = set(), set()
    for fn in (SYN_V1, SYN_V2):
        text = open(os.path.join(sw.CACHE, fn), encoding="utf-8").read()
        caps |= {w.lower() for w in re.findall(r"\b[A-Z]{3,}\b", text) if not re.fullmatch(r"[IVXLCDM]+", w)}
        lower |= set(re.findall(r"(?<![A-Za-z])[a-z]{3,}(?![A-Za-z])", text))
    SYN_LOWER.update(lower)
    return caps - lower


SYN_LOWER = set()            # words the clean volumes use in lower case (filled by syn_names)
SYN_TITLE = re.compile(r"\b(Saint|Saints|Mar|Anba|Abba|Apa|Abuna|King|Queen|Emperor|Bishop|Archbishop) ([a-z][a-z1]{2,})\b")
SYN_MONTHS = "january|february|march|april|may|june|july|august|september|october|november|december|sept|oct|nov|dec|jan|feb|aug"


def syn_case(x, names=None):
    """In running text, a name in capitals becomes Elias; on the microfilm, a known name read
    in lower case becomes Ahab."""
    def para(m):
        t = m.group(1)
        t = re.sub(r"\b([A-Z])([A-Z]+)\b", lambda w: w.group(0) if re.fullmatch(r"[IVXLCDM]+", w.group(0))
                   else w.group(1) + w.group(2).lower(), t)
        t = re.sub(r"(?<![\w’'])[A-Za-z]*[a-z][A-Z][A-Za-z]*|(?<![\w’'])[A-Z]{2,}[a-z]+[A-Za-z]*",
                   lambda w: w.group(0).capitalize(), t)                  # small capitals half read: ARius, ToBit
        if names:
            t = re.sub(r"(?<![\w’'])([a-z]{3,})\b", lambda w: w.group(1).capitalize() if w.group(1) in names else w.group(1), t)
            t = SYN_TITLE.sub(lambda w: w.group(0) if w.group(2) in SYN_LOWER
                              else w.group(1) + " " + w.group(2).replace("1", "i").capitalize(), t)   # Abba simon
        return "<p>" + t + "</p>"
    return re.sub(r"<p>(.*?)</p>", para, x, flags=re.S)


SYN_GEEZ = re.compile(r"(?:[^\s<>]{1,12}[:;]\s+){3,}[^\s<>]{0,12}[:;]?")


def syn_ethiopic(m):
    """Ethiopic script read as Latin letters ("Ber: hav: Ke-U=: Mhhav-t-:"), its word dividers
    as colons: a paragraph mostly of it goes; otherwise the runs go, and the scraps before the
    English that follows."""
    t = m.group(1)
    junk = sum(len(r.group(0)) for r in SYN_GEEZ.finditer(t))
    if not junk:
        return m.group(0)
    if junk > 0.4 * len(t):
        return ""
    t = SYN_GEEZ.sub(" ", t)
    t = re.sub(r"^\s*(?:\S{1,10}\s+){0,6}?(?=(?:The|And|On|In|This|Salutation|Now)\s+[a-z])", "", t)
    return "<p>" + re.sub(r"\s{2,}", " ", t).strip() + "</p>"


def build_synaxarium(wid):
    names = syn_names()
    secs = []
    for fn, head, a, b, month in SYN:
        raw = open(os.path.join(sw.CACHE, fn), encoding="utf-8").read().replace("\r", "").split("\n")
        heads, day, text_caps, last = {a: None}, 0, set(), a
        for i in range(a, b):
            l = raw[i - 1]
            n = syn_day(raw, i, month) if month and i > a + 1 else None
            if n is not None and day and all(not x.strip() or SYN_INVOKE.search(x) or SYN_FURNITURE.search(x)
                                             or (j + last + 1) in heads for j, x in enumerate(raw[last:i - 1])):
                n = None                         # a second marker with no text since the first
            if n is not None:
                last = i
                day = n if day < n <= day + 3 else day + 1
                heads[i] = f"{SYN_SHOW.get(month, month)} {day}"
            elif SYN_INVOKE.search(l) or (i < a + 8 and re.match(r"\s*\(", l)) or re.search(r"CAMBRIDGE\s*:", l):
                heads[i] = None
            elif month and caps_line(l) and not SYN_FURNITURE.search(l):
                text_caps.add(i)             # a line of names in capitals: text, not a heading

        days = [i for i, h in sorted(heads.items()) if h]
        if month and len(days) == SYN_DAYS.get(month, 30):           # all found: number them in order
            for k, i in enumerate(days, 1):
                heads[i] = f"{SYN_SHOW.get(month, month)} {k}"

        def fix(raw, text_caps=text_caps):
            raw = list(raw)
            for i in text_caps:
                raw[i - 1] = re.sub(r"[A-Z][A-Z’']+", lambda w: w.group(0) if re.fullmatch(r"[IVXLCDM]+", w.group(0))
                                    else w.group(0)[0] + w.group(0)[1:].lower(), raw[i - 1])
            return raw
        part = ocr_book(fn, [(head, a, b, heads)], fix=fix)[0]
        part = re.sub(r"\s*\[\s*fol\.[^\]]{0,14}\]\s*", " ", part)                    # folio references
        part = syn_case(part, names if fn == SYN_V34 else None)
        part = re.sub(r"\s*<p>([^<]{0,90})</p>", lambda m: "" if re.search(
            r"(?i)name\W+of\W+the|holy\W*ghos|ghost|one\W+\(?god", m.group(1)) else m.group(0), part)   # the invocation
        if not month:                                            # running heads, Ethiopic, the signature
            part = re.sub(r"\s*<h3>(?:[^<]*Introduction|[^<]*:[^<]*:[^<]*|[^<]*Has Been|E\. a\. Wallis Budge)</h3>", "", part)
        part = re.sub(r"\s*<h3>[^<]*\((?i:sept)\.[^<]*</h3>", "", part)
        part = re.sub(r"<h3>([IVXLivxl]+)\.", lambda m: "<h3>" + m.group(1).upper() + ".", part)    # Xxii. Sane
        part = re.sub(r"(<h3>[^<]*)</h3>", lambda m: re.sub(rf"\(({SYN_MONTHS})\b|-({SYN_MONTHS})\b",
                      lambda w: w.group(0)[0] + w.group(0)[1:].capitalize(), m.group(1)) + "</h3>", part)
        part = part.replace("<h3>Tlie ", "<h3>The ").replace(": Wo on Dubrw Nh</h3>", "</h3>")
        part = re.sub(r"\s*<h3>The Patriarchs of Alexandria</h3>.*?(?=\s*<h3>Commemoration of)", "", part,
                      flags=re.S)                     # Budge's lists of patriarchs: columns the OCR scrambled
        part = re.sub(r"\b[Ff]yasts\s+M[o6]’(?:[Aa]\b)?", "Iyasus Mo’a", part)        # the OCR's Iyasu
        part = re.sub(r"\b(?:[Ff]yasts|[Ff]yasus|iyasus)\b", "Iyasus", part)
        part = re.sub(r"\b(?:[Ff]yas(?:t|v|b|bt)?|Iyast|Iyasi|fy Ast)\b", "Iyasu", part)
        part = part.replace("<h3>Mary Ut (mareotis)</h3>", "<h3>Maryut (Mareotis)</h3>")
        part = part.replace("Iyasu I ’adyam Sagad: V. Tekemt (1)</h3>", "Iyasu I ’Adyam Sagad (V. Tekemt)</h3>")
        if not month:                                            # a running head over several pages
            seen = set()
            def once(m):
                if m.group(1) in seen:
                    return ""
                seen.add(m.group(1))
                return m.group(0)
            part = re.sub(r"\s*<h3>([^<]*)</h3>", once, part)
        part = re.sub(r"\s*<h3>(?:Adtbab[^<]*|Salutations to the Saints and Martyrs Xxxix)</h3>", "", part)
        part = re.sub(r"<p>(.*?)</p>", syn_ethiopic, part, flags=re.S)
        part = re.sub(r"\s*<p>\s*</p>", "", part)
        secs.append(part)
    return write_ocr(wid, drop_short_notes(secs))


# ── registry ─────────────────────────────────────────────────────────────────────────────────
BUILDERS = {
    "marco-polo-travels": build_polo,
    "budge-paradise-holy-fathers": build_paradise,
    "james-apocryphal-new-testament": build_james,
    "isaac-nineveh-mystic-treatises": build_isaac,
    "saeki-nestorian-monument": build_saeki,
    "rubruck-journey": build_rubruck,
    "elishe-history-vartan": build_vartan,
    "mingana-early-spread-central-asia": build_mingana_ca,
    "mingana-early-spread-india": build_mingana_in,
    "stewart-nestorian-missionary-enterprise": build_stewart,
    "legge-religions-of-china": build_legge,
    "wmc-1910-commission-iv": build_wmc,
    "russian-primary-chronicle": build_cross,
    "budge-ethiopian-synaxarium": build_synaxarium,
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
    "saeki-nestorian-monument": (
        "P. Y. Saeki, The Nestorian Monument in China (SPCK, London, 1916): the introductory note and "
        "prefaces, Saeki's introduction, his translation of the inscription, his notes on the text and "
        "the A-lo-han inscription of 710; the Chinese text, the plates and the later appendices (mostly "
        "Chinese characters the OCR cannot read) left out, as are characters quoted in the running text",
        "archive.org OCR (nestorianmove00saekuoft)"),
    "rubruck-journey": (
        "Tr. and ed. W. W. Rockhill, The Journey of William of Rubruck to the Eastern Parts of the World, "
        "1253–55, with Two Accounts of the Earlier Journey of John of Pian de Carpine (Hakluyt Society, "
        "1900): Rockhill's preface and introductory notice, Carpini's own account of his journey (the "
        "ninth chapter of his History of the Mongols), Benedict the Pole's narrative and Rubruck's whole "
        "report to King Louis. Rockhill's footnotes, itinerary and index left out; section titles added "
        "at the stages of the journey, as the edition has no chapter titles",
        "archive.org OCR (journeyofwilliam00ruys)"),
    "elishe-history-vartan": (
        "Tr. C. F. Neumann from the Armenian, The History of Vartan and of the Battle of the Armenians "
        "(Oriental Translation Fund, London, 1830): Neumann's preface, Elishe's dedication and all seven "
        "chapters; Neumann's endnotes and his calls to them left out. Neumann himself passed over "
        "some of Elishe's \"spiritual reflections\"",
        "archive.org OCR (thehistoryofvartan)"),
    "mingana-early-spread-central-asia": (
        "Reprinted with additions from the Bulletin of the John Rylands Library 9.2 (Manchester "
        "University Press, 1925): the whole study, Mingana's translation of the letter of Philoxenus "
        "and the two appendices; the Syriac text and the footnotes left out; sub-headings follow "
        "Mingana's lettered divisions, section titles added",
        "archive.org OCR (earlyspreadofchr00ming)"),
    "mingana-early-spread-india": (
        "Reprinted from the Bulletin of the John Rylands Library 10.2 (Manchester University Press, "
        "1926): the whole study; the appendix of unpublished Syriac texts and the footnotes left out; "
        "the long first part divided at its turns of subject, section titles added",
        "archive.org OCR (earlyspreadofchr00ming_0)"),
    "stewart-nestorian-missionary-enterprise": (
        "John Stewart, Nestorian Missionary Enterprise: The Story of a Church on Fire (T. & T. Clark, "
        "Edinburgh, 1928), with Samuel M. Zwemer's foreword: the introduction, all twelve chapters and "
        "the appendices; the analytical contents, chronology, bibliography, index, maps and footnotes "
        "left out",
        "archive.org OCR (nestorianmission0000revj)"),
    "legge-religions-of-china": (
        "James Legge, The Religions of China: Confucianism and Taoism Described and Compared with "
        "Christianity (Hodder and Stoughton, London, 1880), the four lectures complete; Legge's notes "
        "to the lectures, his paragraph numbers and the Chinese characters left out",
        "archive.org OCR (thereligionsofch00legguoft)"),
    "wmc-1910-commission-iv": (
        "World Missionary Conference, 1910: Report of Commission IV, The Missionary Message in Relation "
        "to Non-Christian Religions (Oliphant, Anderson & Ferrier, Edinburgh, and Revell, New York, "
        "1910): all seven chapters, the concluding note, both appendices and the supplement reporting "
        "the presentation and discussion in the Conference; the lists of members and correspondents "
        "and the index left out",
        "archive.org OCR (in.ernet.dli.2015.167824)"),
    "russian-primary-chronicle": (
        "Tr. Samuel Hazzard Cross from the Laurentian text, in Harvard Studies and Notes in Philology "
        "and Literature XII (Harvard University Press, 1930), pp. 77–320: Cross's introduction, the whole "
        "chronicle to 1110 with Sylvester's colophon, and the three appendices (the Testament of Vladimir "
        "Monomakh, his letter to Oleg and a prayer, and the Hypatian entries for 1110–1113); the notes, "
        "Karski's page numbers and the map left out; section titles added at the reigns",
        "archive.org OCR (doncarlosthemeha0000fred, the volume that opens with a study of Don Carlos)"),
    "budge-ethiopian-synaxarium": (
        "Tr. E. A. Wallis Budge from the Ethiopic Mashafa Senkesar (The Book of the Saints of the "
        "Ethiopian Church, 4 vols., Cambridge University Press, 1928), complete: Budge's preface and "
        "introduction and the commemorations for every day of the "
        "thirteen months, Maskaram to Paguemen, with the salutation verses in English; the plates, "
        "the Ethiopic text Budge quotes, his lists of the patriarchs and the indexes left out; each day given its own heading",
        "archive.org OCR (bookofsaintsofet0001unse and bookofsaintsofet0002unse for vols. I–II; "
        "bookofsaintsofet00yait, a microfilm of the whole set, for vols. III–IV)"),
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
    "saeki-nestorian-monument": dict(
        abbrev="Saeki", title="The Nestorian Monument in China", year=1916, type="history",
        tradition="ecumenical", era="modern", author="P. Y. Saeki",
        desc="The stone set up at Xi'an in 781 to record the coming of the Church of the East to Tang "
             "China in 635, translated with a long introduction on the mission, the emperors who "
             "welcomed it and its later disappearance, and notes on every line of the inscription."),
    "rubruck-journey": dict(
        abbrev="Rubr", title="The Journey of William of Rubruck", year=1255, type="history",
        tradition="roman-catholic", era="medieval", author="William of Rubruck (and John of Pian de Carpine)",
        desc="A Franciscan friar's report to Louis IX of France on two years among the Mongols, "
             "1253–55: the steppe peoples and their ways, the court of Mangu Khan at Karakorum, the "
             "Church of the East's priests there, and the debate he held before the Khan with Muslims "
             "and Buddhists. With the account of Carpini's earlier embassy to Guyuk Khan."),
    "elishe-history-vartan": dict(
        abbrev="Elishe", title="The History of Vartan and the Battle of the Armenians", year=465,
        type="history", tradition="patristic", era="patristic", author="Elishe (Elisaeus) the Armenian",
        desc="An eyewitness account of Armenia's stand in 450–451 against the Persian king Yazdegerd II, "
             "who demanded that the Christian nation return to Zoroastrian fire-worship: the bishops' "
             "reply, the covenant of the princes, the betrayal by Vasak and the battle of Avarayr, "
             "where Vartan Mamikonian and his companions fell, remembered ever since as martyrs."),
    "mingana-early-spread-central-asia": dict(
        abbrev="MingCA", title="The Early Spread of Christianity in Central Asia and the Far East",
        year=1925, type="history", tradition="ecumenical", era="modern", author="Alphonse Mingana",
        desc="The Syriac scholar's survey of the Church of the East among the Turks and Mongols: the "
             "conversion of the Keraits and others, the bishoprics beyond the Oxus, the Xi'an monument, "
             "the gravestones of Semirechye, and a Syriac letter (ascribed to Philoxenus, a hostile "
             "witness) on the spread of the faith among the Turkish peoples."),
    "mingana-early-spread-india": dict(
        abbrev="MingIn", title="The Early Spread of Christianity in India", year=1926, type="history",
        tradition="ecumenical", era="modern", author="Alphonse Mingana",
        desc="The evidence, Syriac above all, for Christianity in India from the Thomas tradition to "
             "the Portuguese: the Persian church's missions, Indian bishoprics in the synods, the letters "
             "of the Malabar bishops of 1504, and the manuscripts and stone crosses that remain."),
    "stewart-nestorian-missionary-enterprise": dict(
        abbrev="StewNME", title="Nestorian Missionary Enterprise", year=1928, type="history",
        tradition="reformed", era="modern", author="John Stewart",
        desc="A Scottish missionary's history of the Church of the East as a missionary church: its "
             "Persian centre and schools, its spread through Arabia, Central Asia, India, China and "
             "Mongolia, the Xi'an monument and the Semirechye gravestones, and the persecution, "
             "compromise and Mongol and Timurid destruction that brought it down."),
    "legge-religions-of-china": dict(
        abbrev="LegRC", title="The Religions of China", year=1880, type="apologetics",
        tradition="congregationalist", era="modern", author="James Legge",
        desc="Four lectures by the missionary scholar who translated the Chinese classics: the "
             "worship of God and of ancestors in the old Confucian religion, Taoism as philosophy and "
             "as popular religion, and a careful comparison of both with Christianity, fair to China "
             "and plain about where he believed the gospel goes further."),
    "wmc-1910-commission-iv": dict(
        abbrev="WMC4", title="The Missionary Message in Relation to Non-Christian Religions", year=1910,
        type="history", tradition="ecumenical", era="modern",
        author="World Missionary Conference, Edinburgh 1910 (Commission IV, chaired by D. S. Cairns)",
        desc="The Edinburgh conference's report on how missionaries in the field understood the "
             "religions they met: animism, the religions of China and Japan, Islam and Hinduism, what "
             "missionaries found of value in each, where they met the gospel and where they resisted "
             "it, and what the encounter taught the church about its own faith."),
    "russian-primary-chronicle": dict(
        abbrev="RPC", title="The Russian Primary Chronicle", year=1113, type="history",
        tradition="orthodox", era="medieval", author="Nestor and Sylvester of Kiev (tr. S. H. Cross)",
        desc="The Tale of Bygone Years, the Kievan monks' history of Rus from the Flood to 1110: the "
             "coming of the Varangians, Olga's baptism, Vladimir's search among the faiths and the "
             "baptism of Kiev in 988, the martyr princes Boris and Gleb, the Caves Monastery and the "
             "wars of the princes, with Vladimir Monomakh's Testament."),
    "budge-ethiopian-synaxarium": dict(
        abbrev="EthSyn", title="The Book of the Saints of the Ethiopian Church", year=1400,
        type="devotional", tradition="orthodox", era="medieval",
        author="The Ethiopic Synaxarium (tr. E. A. Wallis Budge)",
        desc="The Synaxarium read day by day in the Ethiopian Orthodox Church: for every day of the "
             "year the lives of the prophets, apostles, martyrs, monks, patriarchs of Alexandria and "
             "Ethiopian saints remembered on it, with the hymn of salutation. Translated from the "
             "Arabic Coptic Synaxarium in the fourteenth and fifteenth centuries and enlarged with "
             "Ethiopia's own saints, from Frumentius and the Nine Saints to Takla Haymanot.",
        perspective="A book of church tradition, not history in the modern sense. Many of the lives are "
                    "legendary, with miracles and martyrdoms told as the medieval church loved to tell "
                    "them, and some saints are honoured only in the Coptic and Ethiopian churches, which "
                    "reject the Council of Chalcedon. It shows how the Ethiopian church remembered its "
                    "past and taught its people through the year."),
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

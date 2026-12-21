"""Reference encyclopedias for the dictionary page (library plan §5, wave 5).

    python -X utf8 scripts/import-encyclopedias.py fetch CODE
    python -X utf8 scripts/import-encyclopedias.py build CODE [CODE ...]
    python -X utf8 scripts/import-encyclopedias.py check
    python -X utf8 scripts/import-encyclopedias.py list

Each encyclopedia is written to data/encyclopedia/CODE/:
    index.json       [{"id", "term", "s"}]   sorted by term; s = the shard that holds the article
    s/N.json.gz      {"id": "<article html>"}  gzip, about 60 articles a shard
and listed in data/encyclopedia/index.json (code, title, badge, credit line, perspective, count),
which the dictionary page reads to build its source chips. The articles are compressed because
the five encyclopedias run to tens of millions of words; the page decompresses a shard only if it
begins with the gzip signature, so a server that decodes .gz itself works too.

Article html uses the library's inline set (<em>, <strong>, ref links) in <p>, <h4>, <h5>,
<blockquote>, <table>; cross-references to another article of the same work are
<a class="enc-xref" data-id="ID" href="?src=CODE&entry=ID">.
"""
import gzip
import html
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("ENC_OUT") or os.path.join(ROOT, "data", "encyclopedia")   # ENC_OUT: a trial build
SRC = os.path.join(ROOT, "scratchpad", "library-sources", "encyc")
UA = "library-import/1.0 (offline Bible study site)"


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "scripts", file))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


_imp = None


def _texts():
    """import-library-texts.py's inline converter, loaded on first use (`check` needs none of it)."""
    global _imp
    if _imp is None:
        _imp = _load("imp", "import-library-texts.py")
    return _imp


def inline_html(frag):
    return _texts().inline_html(frag)


def esc(s):
    return _texts().esc(s)

SHARD_ARTICLES = 60
SHARD_BYTES = 400_000

# ── the works ────────────────────────────────────────────────────────────────────────────────
WORKS = {
    "dcb": {
        "title": "A Dictionary of Christian Biography and Literature to the End of the Sixth Century",
        "short": "Wace", "badge": "DCB", "color": "#6b4f2a",
        "meta": "Wace & Piercy, Dictionary of Christian Biography (1911)",
        "credit": "Henry Wace and William C. Piercy, eds. London: John Murray, 1911. "
                  "Text from the Christian Classics Ethereal Library.",
        "perspective": "Anglican and Protestant scholarship of 1911 on the people and writings of "
                       "the church's first six centuries.",
        "files": {"biodict.xml": "https://ccel.org/ccel/w/wace/biodict.xml"},
        "kind": "ccel",
    },
    "ce": {
        "title": "The Catholic Encyclopedia",
        "short": "Catholic Enc.", "badge": "CE", "color": "#7a2e2e",
        "meta": "The Catholic Encyclopedia (1907–1914)",
        "credit": "Charles G. Herbermann et al., eds. New York: Robert Appleton Company, 1907–1914. "
                  "Text from Wikisource (the 1913 reissue).",
        "perspective": "Written by Roman Catholic scholars under ecclesiastical approval; it teaches "
                       "Catholic doctrine, and its articles on Protestants, the Reformation and the "
                       "papacy argue the Catholic side.",
        "kind": "wikisource",
        "prefix": "Catholic Encyclopedia (1913)/",
        "pages": "Page:Catholic Encyclopedia, volume ",
        "jsonl": "ce-pages.jsonl",
    },
    "nsh": {
        "title": "The New Schaff-Herzog Encyclopedia of Religious Knowledge",
        "short": "Schaff-Herzog", "badge": "NSH", "color": "#2f5873",
        "meta": "The New Schaff-Herzog Encyclopedia of Religious Knowledge (1908–1912)",
        "credit": "Samuel Macauley Jackson, ed. New York: Funk and Wagnalls, 1908–1912. Volumes I, II and "
                  "IX from the Christian Classics Ethereal Library; the other nine read by machine (OCR) "
                  "from scans at the Internet Archive, so their text has misreadings and lost italics.",
        "perspective": "American and German Protestant scholarship of 1908–1912, built on Hauck's German "
                       "Realencyklopädie; broad and mostly mainline, and its Old Testament articles "
                       "generally follow the critical scholarship of the day.",
        "kind": "ocr",
        "files": {f"encyc{v}.xml": f"https://ccel.org/ccel/schaff/encyc{v}.xml" for v in ("01", "02", "09")},
        # archive.org scans of the first printings, one per volume: its first headword, and the page
        # (in the scan) where the articles end if back matter follows
        "ocr": [("newschaffherzoge0003samu_s1t6", "CHAMIER"), ("newschaffherzogo0004samu", "DRAESEKE"),
                ("newschaffherzoge0005samu", "GOAR"), ("newschaffherzoge0006samu_g7w2", "INNOCENTS"),
                ("schaffherzogency0007samu", "LIUTPRAND"), ("newschaffherzoge0000unse_u3y3", "MOR"),
                ("newschaffherzoge0010samu", "REUSCH"), ("newschaffherzoge0011samu", "SON OF MAN"),
                ("newschaffherzoge0012samu", "TRENCH", 607)],     # page 607 on: the list of contributors
    },
    "je": {
        "title": "The Jewish Encyclopedia",
        "short": "Jewish Encyclopedia", "badge": "JE", "color": "#6b4f1d",
        "meta": "The Jewish Encyclopedia (1901–1906)",
        "credit": "Isidore Singer, managing ed. New York: Funk and Wagnalls, 1901–1906. Read by machine "
                  "(OCR) from scans at the Internet Archive, so the text has misreadings, lost italics, "
                  "and no Hebrew.",
        "perspective": "Jewish scholarship of 1901–1906, Reform and traditional writers together; it speaks "
                       "for Judaism, often follows the critical Bible scholarship of the day, and its "
                       "articles on Jesus, Paul and the New Testament argue against Christian claims.",
        "kind": "ocr",
        "heads": {"CHSAREA": "CÆSAREA", "EDGE SOT URIAH, URIJAH": "URIAH, URIJAH"},   # titles the OCR misread
        "bands": False,             # no full-width headings: those capitals are captions and running heads
        # archive.org scans, one per volume: (identifier, first headword[, page where the articles
        # end, headword to stop before]). Volume II's scan lacks the page where APOCRYPHA begins,
        # so that article comes from Cornell's scan. Volumes I and VII: the Toronto and New York
        # scans read better than Cornell's; IX has only Cornell's.
        "ocr": [("jewishencycloped01newy", "AACH"),
                ("cu31924091768196", "APOCRYPHA", None, "APOLANT"),
                ("jewishencycloped0000vari_i9f4", "APOLANT"),
                ("jewishencycloped0003isid", "BENCEMERO"), ("jewishencycloped0004isid", "CHAZARS"),
                ("jewishencycloped0005isid", "DREYFUS-BRISAC"), ("jewishencycloped0006isid", "GOD"),
                ("jewishencyclopedia07sing", "ITALY"), ("jewishencycloped0008vari", "LEON"),
                ("cu31924091768261", "MORAWCZYK"), ("jewishencycloped0010unse", "PHILIPSON"),
                ("jewishencycloped0000unse_z6d8", "SAMSON"),
                ("jewishencycloped0012talm", "TALMUD", 748)],    # page 748 on: the list of patrons
    },
    "ere": {
        "title": "Encyclopaedia of Religion and Ethics",
        "short": "Hastings' ERE", "badge": "ERE", "color": "#5b3d6e",
        "meta": "Encyclopaedia of Religion and Ethics (1908–1921)",
        "credit": "James Hastings, ed., with John A. Selbie and Louis H. Gray. Edinburgh: T. & T. Clark; "
                  "New York: Scribner, 1908–1921 (twelve volumes; the index volume of 1926 is left out). "
                  "Read by machine (OCR) from scans at the Internet Archive, so the text has misreadings, "
                  "lost italics, and garbled Greek, Hebrew and other scripts.",
        "perspective": "British and American scholarship of 1908–1921, much of it by Christian scholars but "
                       "written as comparative religion: it describes each faith on its own terms, and its "
                       "articles generally follow the critical and evolutionary scholarship of the day.",
        "kind": "ocr",
        "qual": True,               # composite articles: keep "(Hindu)", "(Christian)" in the title
        # archive.org scans with good OCR word boxes, one per volume: (identifier, first headword)
        "ocr": [("encyclopdiaofrel0001unse", "ABANDONMENT"), ("encyclopdiaofrel0002unse", "ARTHUR"),
                ("encyclopdiaofrel0003unse", "BURIAL"), ("encyclopdiaofrel0004unse", "CONFIRMATION"),
                ("encyclopdiaofrel0005unse", "DRAVIDIANS"), ("encyclopdiaofrel0006unse", "FICTION"),
                ("encyclopdiaofrel0007unse", "HYMNS"), ("encyclopdiaofrel0008unse", "LIFE AND DEATH (Biological)"),
                ("encyclopdiaofrel0009unse", "MUONDAS"), ("encyclopdiaofrel0010unse", "PICTS"),
                ("encyclopdiaofrel0011unse", "SACRIFICE"), ("encyclopaediaofr0012unse", "SUFFERING")],
    },
}


# ── helpers ──────────────────────────────────────────────────────────────────────────────────
def slug(term):
    s = unicodedata.normalize("NFKD", term).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s[:80].rstrip("-") or "entry"


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def clean_term(t):
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    if "´" in t:                                   # a syllabified pronunciation: A-bar´ba-nel
        t = t.replace("´", "").replace("-", "")
    t = t.replace("_", " ")
    t = re.sub(r"\s+", " ", t).strip(" .:;,")
    if t == t.upper() and re.search(r"[A-Z]{3}", t):
        # [^\W\d_] is any letter, accented ones too: [A-Za-z] split "LIPSCHÜTZ" into "LipschÜTz".
        t = re.sub(r"[^\W\d_]+", lambda m: m.group(0).capitalize()
                   if m.group(0).lower() not in ("and", "of", "the", "in", "de", "von", "to")
                   else m.group(0).lower(), t)
        t = t[0].upper() + t[1:]
    return t


DUMP = "https://dumps.wikimedia.org/enwikisource/latest/enwikisource-latest-pages-articles-multistream"


def fetch_wikisource(code):
    """Only the dump's bz2 streams that hold the work's pages, by HTTP Range (the API allows a few
    requests a minute; the dump's title index says which streams to read)."""
    import bz2
    w = WORKS[code]
    ws = os.path.join(SRC, "ws")
    out = os.path.join(ws, w["jsonl"])
    if os.path.exists(out) and os.path.getsize(out) > 0:
        return
    os.makedirs(ws, exist_ok=True)
    idx = os.path.join(ws, "index.txt.bz2")
    if not os.path.exists(idx):
        req = urllib.request.Request(DUMP + "-index.txt.bz2", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=600) as r, open(idx, "wb") as f:
            f.write(r.read())
    want = (w["prefix"], w["pages"])
    offs, need = set(), set()
    with bz2.open(idx, "rt", encoding="utf8") as f:
        for line in f:
            off, _, title = line.rstrip("\n").split(":", 2)
            offs.add(int(off))
            if title.startswith(want):
                need.add(int(off))
    allo = sorted(offs)
    nxt = dict(zip(allo, allo[1:]))
    page = re.compile(r"<page>.*?<title>(.*?)</title>.*?<ns>(\d+)</ns>.*?<text[^>]*?(?:/>|>(.*?)</text>)", re.S)
    with open(out + ".part", "w", encoding="utf8") as o:
        for i, off in enumerate(sorted(need)):
            rng = f"bytes={off}-{nxt[off] - 1}" if off in nxt else f"bytes={off}-"
            for a in range(6):
                try:
                    req = urllib.request.Request(DUMP + ".xml.bz2", headers={"User-Agent": UA, "Range": rng})
                    data = urllib.request.urlopen(req, timeout=120).read()
                    break
                except Exception as e:
                    print("retry", off, e); time.sleep(10 * (a + 1))
            for m in page.finditer(bz2.decompress(data).decode("utf8")):
                title = html.unescape(m.group(1))
                if title.startswith(want):
                    o.write(json.dumps({"title": title, "ns": int(m.group(2)),
                                        "text": html.unescape(m.group(3) or "")}, ensure_ascii=False) + "\n")
            if i % 100 == 0:
                print(f"{code}: stream {i} of {len(need)}")
            time.sleep(0.3)
    os.replace(out + ".part", out)


def fetch(code):
    os.makedirs(SRC, exist_ok=True)
    if WORKS[code]["kind"] == "wikisource":
        return fetch_wikisource(code)
    for ident, *_ in WORKS[code].get("ocr", []):
        path = os.path.join(SRC, code, "xml", f"{ident}_djvu.xml")
        if os.path.exists(path) and os.path.getsize(path) > 0:
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        url = f"https://archive.org/download/{ident}/{ident}_djvu.xml"
        print("fetch", url)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=900) as r, open(path + ".part", "wb") as f:
            f.write(r.read())
        with open(path + ".part", "rb") as f:
            if not f.read(5) == b"<?xml":              # archive.org answers an overload with a page
                raise SystemExit(f"{url}: not XML; try again later")
        os.replace(path + ".part", path)
        time.sleep(2)
    for fn, url in WORKS[code].get("files", {}).items():
        path = os.path.join(SRC, fn)
        if os.path.exists(path) and os.path.getsize(path) > 0:
            continue
        print("fetch", url)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=300) as r, open(path, "wb") as f:
            f.write(r.read())
        time.sleep(2)


# ── CCEL ThML glossaries: <glossary><term>…</term><def>…</def> ───────────────────────────────
XREF = re.compile(r'<a\b([^>]*)>(.*?)</a>', re.S)
BLOCK = re.compile(r"<h(\d)\b[^>]*>(.*?)</h\1>|<(p|l|li)\b([^>]*)>(.*?)</\3>|<(/?)blockquote\b[^>]*>"
                   r"|<table\b[^>]*>(.*?)</table>", re.S)


def ccel_articles(xml):
    """Yield (term, def-inner) in book order."""
    for m in re.finditer(r"<term\b[^>]*>(.*?)</term>\s*<def\b[^>]*>(.*?)</def>", xml, re.S):
        yield m.group(1), m.group(2)


def ccel_html(inner, xrefs):
    """One article's ThML → html. xrefs collects (marker, href-target, text) for resolving later."""
    notes = []

    def nt(m):
        body = " ".join(inline_html(p) for p in re.findall(r"<p\b[^>]*>(.*?)</p>", m.group(2), re.S)) \
            or inline_html(m.group(2))
        n = re.search(r'\bn="([^"]+)"', m.group(1))
        notes.append((n.group(1) if n else str(len(notes) + 1), body))
        return f"\x03{len(notes) - 1}\x04"
    s = re.sub(r"<pb\b[^>]*/?>|<img\b[^>]*>|<br\s*/?>|<hr\b[^>]*>|<col\b[^>]*>|</?colgroup[^>]*>", " ", inner)
    s = re.sub(r"<note\b([^>]*)>(.*?)</note>", nt, s, flags=re.S)

    def xr(m):
        href = re.search(r'href="([^"]*)"', m.group(1))
        text = re.sub(r"<[^>]+>", "", m.group(2))
        xrefs.append(((href.group(1) if href else "").lstrip("#"), html.unescape(text)))
        return f"\x01{len(xrefs) - 1}\x02{m.group(2)}\x01\x02"
    s = XREF.sub(xr, s)

    def inl(frag):
        h = inline_html(frag)
        h = re.sub(r"\x03(\d+)\x04", lambda m: f"<sup>{esc(notes[int(m.group(1))][0])}</sup>", h)
        return h.strip()
    out, inq = [], False
    for m in BLOCK.finditer(s):
        if m.group(1):
            h = inl(m.group(2))
            if h:
                out.append(f"<h{4 if int(m.group(1)) <= 3 else 5}>{h}</h{4 if int(m.group(1)) <= 3 else 5}>")
        elif m.group(3):
            h = inl(m.group(5))
            if not h or re.fullmatch(r"[\W_]*", re.sub(r"<[^>]+>", "", h)):
                continue
            cls = re.search(r'class="([^"]+)"', m.group(4) or "")
            cls = cls.group(1) if cls else ""
            if inq:
                out.append(f'<blockquote><p>{h}</p></blockquote>')
            elif m.group(3) == "l":
                out.append(f'<p class="enc-verse">{h}</p>')
            elif cls.lower() == "author":
                out.append(f'<p class="enc-sign">{h}</p>')
            elif cls.lower().startswith("bib"):
                out.append(f'<p class="enc-bib">{h}</p>')
            else:
                out.append(f"<p>{h}</p>")
        elif m.group(7):
            rows = []
            for tr in re.findall(r"<tr\b[^>]*>(.*?)</tr>", m.group(7), re.S):
                cells = [inl(c) for c in re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", tr, re.S)]
                if any(cells):
                    rows.append("<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
            if rows:
                out.append('<table class="enc-table">' + "".join(rows) + "</table>")
        else:
            inq = m.group(6) == ""
    for i, (n, body) in enumerate(notes):
        out.append(f'<p class="enc-note"><sup>{esc(n)}</sup> {body}</p>')
    return "".join(out)


def build_ccel(code):
    w = WORKS[code]
    arts = []
    for fn in w["files"]:
        xml = open(os.path.join(SRC, fn), encoding="utf8").read()
        for term, inner in ccel_articles(xml):
            xrefs = []
            body = ccel_html(inner, xrefs)
            if not body:
                continue
            arts.append({"term": clean_term(term), "html": body, "xrefs": xrefs, "raw": term})
    return arts


def build_ocr(code):
    """Transcribed volumes from CCEL if any (the NSH's I, II, IX), then the rest from the Internet
    Archive's OCR (scripts/encyclopedia_ocr.py)."""
    w = WORKS[code]
    ocr = _load("encyclopedia_ocr", "encyclopedia_ocr.py")
    arts = build_ccel(code) if w.get("files") else []
    oarts = []
    for ident, first, *rest in w["ocr"]:
        last, stop = (list(rest) + [None, None])[:2]
        vol = ocr.articles(os.path.join(SRC, code, "xml", f"{ident}_djvu.xml"), first, last,
                           bands=w.get("bands", True), stop=stop, qual=w.get("qual", False))
        print(f"{code}: {ident}: {len(vol)} articles")
        oarts += vol
    for a in oarts:
        if a["head"] in w.get("heads", {}):                # a title the OCR misread
            a["raw"] = a["raw"].replace(a["head"], w["heads"][a["head"]])
            a["head"] = w["heads"][a["head"]]
        a["term"] = clean_term(a["head"])
        a["xrefs"] = []
    everything = arts + oarts
    seen = {}
    for n, a in sorted(enumerate(everything), key=lambda x: (norm(x[1]["term"]), x[0])):
        base = slug(a["term"]); i = seen.get(base, 0) + 1; seen[base] = i
        a["id"] = base if i == 1 else f"{base}-{i}"
    by_norm, by_first = {}, {}
    for a in everything:
        n = norm(a["term"])
        by_norm.setdefault(n, a["id"])
        if n:
            by_first.setdefault(n.split()[0], []).append((n, a["id"]))

    def link(text):
        """'VESTMENTS AND INSIGNIA, ECCLESIASTICAL' or 'Martin Chemnitz' → the article's id."""
        n = norm(text)
        if not n or len(n) < 3:
            return None
        if n in by_norm:
            return by_norm[n]
        words = n.split()
        cands = {i for t, i in by_first.get(words[0], []) if t.startswith(n + " ")}
        if len(cands) == 1:
            return cands.pop()
        if len(words) > 1:                                 # a name in natural order: surname last
            rows = [(t, i) for t, i in by_first.get(words[-1], []) if set(words[:-1]) <= set(t.split())]
            exact = {i for t, i in rows if set(t.split()) == set(words)}
            cands = exact if len(exact) == 1 else {i for t, i in rows}
            if len(cands) == 1:
                return cands.pop()
        return None
    freq = ocr.word_freq(oarts)
    out = list(arts)
    for a in oarts:
        a["html"] = ocr.article_html(a, freq, link)
        if re.sub(r"<[^>]+>", "", a["html"]).strip():
            out.append(a)
    return out


# ── Wikisource: articles that hold their text, or transclude it from proofread page scans ───
UNKNOWN = {}                       # template name → count, reported after a build
SYMBOL_T = {"0": "", "fsp": "", "em": " ", "ad": "A.D.", "'": "'", "' \"": "'\"", "\" '": "\"'",
            "ae": "æ", "...": "…", "ditto": "\"", "brace2": "", "bar": "", "raw image": "",
            "missing table": "", "section": "", "pb": "", "incomplete": "", "ce needs hebrew": "",
            "hebrew missing": "", "#tag:pages": "", "symbol image": "", "cleanup": "", "oe": "œ",
            "longdash": "——", "table missing": "", "score missing": "", "np2": ""}
DROP_T = {"rh", "running header", "rh/2", "pagequality", "nop", "ce13", "similar", "header",
          "header2", "dhr", "nopt", "anchor", "anchor+", "pline", "clear", "-", "gap", "hr",
          "rule", "loop", "dotted tc", "missing image", "img float", "fs", "pg", "ce disambig",
          "ce header", "featured", "versions", "other versions", "ppoem", "custom rule",
          "ce wikipedia", "wikipedia", "wpbox", "plain sister", "textquality", "ce misc",
          "dent", "ce sidebar", "authority control", "cl-act-p", "cl-act-p ", "sic", "sp",
          "nowrap", "nw", "page break", "ldash", "ce footnote", "smallrefs", "reflist"}
TEXT_T = {"sc", "smallcaps", "small-caps", "lang", "polytonic", "greek", "hebrew", "center",
          "c", "larger", "x-larger", "smaller", "small", "fine", "uc", "lc", "nowrap", "nw",
          "bold", "italic", "i", "u", "nobold", "noitalic", "font", "fs90", "fs85", "abbr",
          "tooltip", "hi", "hanging indent", "block center", "bc", "float right", "fr",
          "float left", "fl", "ls", "gr", "sm", "di", "dropinitial", "drop initial", "ts",
          "overfloat left", "overfloat right", "sub", "sup", "nu", "transl", "lang-he", "lang-el",
          "hebrew text", "smaller block", "dtpl", "asc", "overline", "left", "x-smaller",
          "blockquote", "rotate", "x-larger", "xx-larger"}


def _split_params(inner):
    """Split a template's inside on top-level pipes (not inside [[ ]] or nested markers)."""
    parts, depth, cur, i = [], 0, [], 0
    while i < len(inner):
        two = inner[i:i + 2]
        if two == "[[":
            depth += 1; cur.append(two); i += 2; continue
        if two == "]]" and depth:
            depth -= 1; cur.append(two); i += 2; continue
        if inner[i] == "|" and depth == 0:
            parts.append("".join(cur)); cur = []; i += 1; continue
        cur.append(inner[i]); i += 1
    parts.append("".join(cur))
    return parts


def _template(inner, title_ids):
    parts = _split_params(inner)
    name = re.sub(r"\s+", " ", parts[0].strip().lower().replace("_", " "))
    pos = [p for p in parts[1:] if not re.match(r"^\s*[\w -]+\s*=", p)]
    named = {k.strip().lower(): v for k, v in (p.split("=", 1) for p in parts[1:] if re.match(r"^\s*[\w -]+\s*=", p))}
    if name in ("hws", "hyphenated word start"):
        return (pos[1] if len(pos) > 1 else pos[0] if pos else "").strip()
    if name in ("hwe", "hyphenated word end"):
        return ""
    if name in ("ce lksc", "ce lkpl", "ce lk", "ce link", "ce lkfw", "ce lkfn", "ce article link",
                "ce lkqv", "dnb lkpl"):
        target = pos[0].strip() if pos else ""
        shown = (pos[1] if len(pos) > 1 else target).strip()
        tid = title_ids.get(target) if name != "dnb lkpl" else None
        tail = " (q.v.)" if name == "ce lkqv" else ""
        return (f"\x01={tid}\x02{shown}\x01\x02" if tid else shown) + tail
    if name in SYMBOL_T:
        return SYMBOL_T[name]
    if name == "sfrac":
        return "/".join(p.strip() for p in pos)
    if name.endswith(("/s", "/e")):              # a block split across pages: the text lies between
        return ""
    if name in ("fine block", "smaller block", "small block", "ce bibliography"):
        return "\n\n\x0bbib\x0c" + (pos[0] if pos else "") + "\n\n"
    if name in ("right", "float right", "align right", "rj"):
        return "\n\n\x0bsign\x0c" + (pos[-1] if pos else "") + "\n\n"
    if name in DROP_T or name.startswith(("ce13", "rh", "running header", "defaultsort", "page:")):
        return ""
    if name in TEXT_T:
        return (pos[-1] if pos else named.get("1", "")) if name in ("lang", "lang-he", "lang-el", "font", "tooltip", "abbr") and len(pos) > 1 \
            else (pos[0] if pos else named.get("text", ""))
    UNKNOWN[name] = UNKNOWN.get(name, 0) + 1
    return pos[0] if pos else ""


def _expand(text, title_ids):
    """Expand templates innermost first."""
    pat = re.compile(r"\{\{([^{}]*)\}\}")
    for _ in range(12):
        new = pat.sub(lambda m: _template(m.group(1), title_ids), text)
        if new == text:
            break
        text = new
    return re.sub(r"\{\{|\}\}", "", text)


def _links(text, title_ids, prefix):
    def link(m):
        target, _, shown = m.group(1).partition("|")
        t = target.strip()
        if re.match(r"(?i)(file|image|category):", t):
            return ""
        if not shown:
            shown = re.sub(r"^.*[:/]", "", t)
        if t.startswith(prefix):
            tid = title_ids.get(t[len(prefix):])
            if tid:
                return f"\x01={tid}\x02{shown}\x01\x02"
        return shown
    text = re.sub(r"\[\[([^\[\]]*)\]\]", link, text)
    return re.sub(r"\[(?:https?:)?//\S+\s+([^\]]*)\]|\[(?:https?:)?//\S+\]", lambda m: m.group(1) or "", text)


def _inline(s):
    """Escape, then wiki bold/italic → <strong>/<em>; keep the \x01id\x02…\x01\x02 link markers."""
    s = html.unescape(s)
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = re.sub(r"'''''(.+?)'''''", r"<strong><em>\1</em></strong>", s)
    s = re.sub(r"'''(.+?)'''", r"<strong>\1</strong>", s)
    s = re.sub(r"''(.+?)''", r"<em>\1</em>", s)
    s = s.replace("'''", "").replace("''", "")
    return re.sub(r"\s+", " ", s).strip()


def wiki_html(text, title_ids, prefix):
    notes = []

    def ref(m):
        notes.append(m.group(1)); return f"\x03{len(notes)}\x04"
    s = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    s = re.sub(r"<ref\b[^>/]*/>", "", s)
    s = re.sub(r"<ref\b[^>]*>(.*?)</ref>", ref, s, flags=re.S)
    s = re.sub(r"</?(?:noinclude|includeonly|onlyinclude)>|<section\b[^>]*/>|<references\s*/>", "", s)
    s = re.sub(r"<math\b.*?</math>|<score\b.*?</score>|<gallery\b.*?</gallery>", "", s, flags=re.S)
    s = re.sub(r"<poem\b[^>]*>(.*?)</poem>", lambda m: "\n\n" + "\n\n".join(
        "\x0bverse\x0c" + l for l in m.group(1).split("\n") if l.strip()) + "\n\n", s, flags=re.S)
    s = _expand(s, title_ids)
    s = _links(s, title_ids, prefix)
    s = re.sub(r"\{\|.*?\|\}", lambda m: "\n\n" + "\n\n".join(
        "\x0brow\x0c" + " — ".join(c.strip() for c in re.split(r"\|\||!!", r.strip().lstrip("|!")) if c.strip())
        for r in re.split(r"\n\|-[^\n]*", m.group(0)[2:-2])[1:] if r.strip()) + "\n\n", s, flags=re.S)
    s = re.sub(r"<br\s*/?>", " ", s)
    s = re.sub(r"</?(?:div|span|center|small|big|font|p|sup|sub|u|s|tt|abbr|blockquote)\b[^>]*>", "", s)
    s = re.sub(r"<[a-z][^>]*>|</[a-z]+>", "", s)
    out = []
    for block in re.split(r"\n\s*\n", s):
        b = block.strip()
        if not b:
            continue
        hm = re.fullmatch(r"(={2,6})\s*(.*?)\s*\1", b)
        if hm:
            out.append(f"<h{4 if len(hm.group(1)) <= 3 else 5}>{_inline(hm.group(2))}</h{4 if len(hm.group(1)) <= 3 else 5}>")
            continue
        kind = None
        km = re.match(r"\x0b(\w+)\x0c", b)
        if km:
            kind, b = km.group(1), b[km.end():].strip()
        if b.startswith(":"):
            kind = kind or "quote"; b = re.sub(r"(?m)^:+\s*", "", b)
        b = re.sub(r"(?m)^[*#;]+\s*", "", b)
        h = _inline(b)
        if not re.sub(r"<[^>]+>|\W", "", h):
            continue
        h = re.sub(r"\x03(\d+)\x04", r"<sup>\1</sup>", h)
        plain = re.sub(r"<[^>]+>", "", h)
        if kind is None and re.fullmatch(r"<strong>[^<]{2,80}</strong>", h) and plain.upper() == plain:
            out.append(f"<h4>{plain.strip().title() if len(plain) > 3 else plain}</h4>")
        elif kind == "bib":
            out.append(f'<p class="enc-bib">{h}</p>')
        elif kind == "sign":
            out.append(f'<p class="enc-sign">{h}</p>')
        elif kind == "verse":
            out.append(f'<p class="enc-verse">{h}</p>')
        elif kind == "quote":
            out.append(f"<blockquote><p>{h}</p></blockquote>")
        elif kind == "row":
            out.append(f'<p class="enc-row">{h}</p>')
        else:
            out.append(f"<p>{h}</p>")
    for i, n in enumerate(notes, 1):
        nh = _inline(_links(_expand(n, title_ids), title_ids, prefix))
        out.append(f'<p class="enc-note"><sup>{i}</sup> {nh}</p>')
    return "".join(out)


# The Catholic Encyclopedia cites Scripture by Douay names and Roman chapters: "Ex., xxxii, 21",
# "III Kings, viii, 2". Link the first verse of each. Left as text: the Psalms (Vulgate numbering),
# the deuterocanonical books, and Daniel iii (the Douay chapter is longer).
DOUAY = {
    "gen": "Genesis", "ex": "Exodus", "exod": "Exodus", "lev": "Leviticus", "num": "Numbers",
    "deut": "Deuteronomy", "jos": "Joshua", "josue": "Joshua", "judges": "Judges", "judg": "Judges",
    "ruth": "Ruth", "i kings": "1 Samuel", "ii kings": "2 Samuel", "iii kings": "1 Kings",
    "iv kings": "2 Kings", "i par": "1 Chronicles", "ii par": "2 Chronicles", "i paral": "1 Chronicles",
    "ii paral": "2 Chronicles", "i esd": "Ezra", "ii esd": "Nehemiah", "neh": "Nehemiah",
    "esth": "Esther", "job": "Job", "prov": "Proverbs", "eccl": "Ecclesiastes", "eccles": "Ecclesiastes",
    "cant": "Song of Solomon", "is": "Isaiah", "isa": "Isaiah", "jer": "Jeremiah", "lam": "Lamentations",
    "ezech": "Ezekiel", "ez": "Ezekiel", "dan": "Daniel", "os": "Hosea", "osee": "Hosea", "joel": "Joel",
    "amos": "Amos", "abd": "Obadiah", "jon": "Jonah", "jonas": "Jonah", "mich": "Micah", "nah": "Nahum",
    "hab": "Habakkuk", "soph": "Zephaniah", "agg": "Haggai", "zach": "Zechariah", "mal": "Malachi",
    "matt": "Matthew", "mark": "Mark", "marc": "Mark", "luke": "Luke", "luc": "Luke", "john": "John",
    "joan": "John", "acts": "Acts", "rom": "Romans", "i cor": "1 Corinthians", "ii cor": "2 Corinthians",
    "gal": "Galatians", "eph": "Ephesians", "phil": "Philippians", "col": "Colossians",
    "i thess": "1 Thessalonians", "ii thess": "2 Thessalonians", "i tim": "1 Timothy",
    "ii tim": "2 Timothy", "tit": "Titus", "philem": "Philemon", "heb": "Hebrews", "jas": "James",
    "james": "James", "jac": "James", "i pet": "1 Peter", "ii pet": "2 Peter", "i john": "1 John",
    "ii john": "2 John", "iii john": "3 John", "jude": "Jude", "apoc": "Revelation",
}
_ROM = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}
DOUAY_RE = re.compile(r"\b((?:I{1,3}V?|IV)\s+)?([A-Z][a-z]{1,6})\.?,?\s+([ivxlc]{1,8}),\s*(\d{1,3})\b")


def _unroman(r):
    n = 0
    for a, b in zip(r, r[1:] + " "):
        v = _ROM[a]; n += -v if b != " " and _ROM.get(b, 0) > v else v
    return n


_BOOKS = sorted(set(DOUAY.values()), key=len, reverse=True)   # no Psalms: Vulgate numbering
ENGLISH_RE = re.compile(r"\b(" + "|".join(re.escape(b) for b in _BOOKS) + r")\s+(\d{1,3}):(\d{1,3})\b")


def douay_refs(h):
    def rep(m):
        book = ((m.group(1) or "").strip() + " " + m.group(2)).strip().lower()
        name = DOUAY.get(book)
        ch = _unroman(m.group(3))
        if not name or not 0 < ch < 151 or (name == "Daniel" and ch == 3):
            return m.group(0)
        return f'<a class="ref" data-ref="{name} {ch}:{m.group(4)}">{m.group(0)}</a>'
    parts = re.split(r"(<[^>]+>)", h)
    inside_a = False
    for i, p in enumerate(parts):
        if p.startswith("<a"):
            inside_a = True
        elif p == "</a>":
            inside_a = False
        elif not p.startswith("<") and not inside_a:
            p = DOUAY_RE.sub(rep, p)
            # modern citations in the older transcriptions: "Matthew 11:27; John 10:36"
            pieces = re.split(r"(<a\b.*?</a>)", p)
            parts[i] = "".join(x if x.startswith("<a") else ENGLISH_RE.sub(
                lambda m: f'<a class="ref" data-ref="{"Psalm" if m.group(1).startswith("Psalm") else m.group(1)} '
                          f'{m.group(2)}:{m.group(3)}">{m.group(0)}</a>', x) for x in pieces)
    return "".join(parts)


def _page_text(t):
    t = re.sub(r"<noinclude>.*?</noinclude>", "", t, flags=re.S)
    # "## Name ##" section syntax → <section begin/end>
    parts = re.split(r"(?m)^##\s*(.+?)\s*##\s*$", t)
    if len(parts) > 1:
        t = parts[0] + "".join(f'<section begin="{parts[i]}"/>{parts[i + 1]}<section end="{parts[i]}"/>'
                               for i in range(1, len(parts), 2))
    return t


def _section(t, name, edge):
    """The part of a page that belongs to section `name` (edge = 'from' or 'to' page)."""
    if not name:
        return t
    q = re.escape(name)
    b = re.search(r'<section\s+begin\s*=\s*"?' + q + r'"?\s*/>', t)
    e = re.search(r'<section\s+end\s*=\s*"?' + q + r'"?\s*/>', t)
    if b and e and e.start() > b.end():
        return t[b.end():e.start()]
    if b:
        return t[b.end():]
    if e:
        return t[:e.start()]
    return t


def _join_pages(texts):
    out = ""
    for t in texts:
        t = t.strip("\n")
        if not out:
            out = t
        elif re.search(r"\n\s*$", out) or re.match(r"\s*\n", t):
            out += "\n\n" + t
        else:
            out += " " + t if not out.endswith("-") else t
    return out


def build_wikisource(code):
    w = WORKS[code]
    prefix = w["prefix"]
    pages, mains = {}, {}
    with open(os.path.join(SRC, "ws", w["jsonl"]), encoding="utf8") as f:
        for line in f:
            r = json.loads(line)
            if r["title"].startswith(w["pages"]):
                pages[r["title"][len("Page:"):]] = r["text"]
            elif r["title"].startswith(prefix) and r["ns"] == 0:
                mains[r["title"][len(prefix):]] = r["text"]
    arts, skipped = [], {"redirect": 0, "no header": 0, "empty": 0}
    names = [n for n, t in mains.items() if not re.match(r"\s*#redirect", t, re.I)
             and "/" not in n and not re.match(r"(Volume \d+|Index|Header|Front Matter)\b", n)]
    title_ids, seen = {}, {}
    for n in sorted(names):
        base = slug(n); i = seen.get(base, 0) + 1; seen[base] = i
        title_ids[n] = base if i == 1 else f"{base}-{i}"
    # a redirect title links to its target
    for n, t in mains.items():
        m = re.match(r"\s*#redirect\s*\[\[" + re.escape(prefix) + r"([^\]|#]+)", t, re.I)
        if m and m.group(1).strip() in title_ids:
            title_ids.setdefault(n, title_ids[m.group(1).strip()])
    missing_pages = 0
    for n in sorted(names):
        t = mains[n]
        hdr = re.search(r"\{\{\s*CE13\b(.*?)\}\}", t, re.S | re.I)
        if not hdr:
            skipped["no header"] += 1
            continue
        contributor = re.search(r"\|\s*contributor\s*=\s*([^|\n}]*)", hdr.group(1))
        body = t[hdr.end():]

        def trans(m):
            nonlocal missing_pages
            a = dict(re.findall(r'(\w+)\s*=\s*"([^"]*)"', m.group(0)))
            a.update({k: v for k, v in re.findall(r"(\w+)\s*=\s*([^\s\"/>]+)", m.group(0)) if k not in a})
            idx, lo, hi = a.get("index", ""), int(a.get("from", 0) or 0), int(a.get("to", a.get("from", 0)) or 0)
            if idx.endswith(".djvu"):
                key = lambda p: f"{idx}/{p}"
            else:
                key = lambda p: f"{idx}/{p}"
            plist = list(range(lo, hi + 1)) if lo else []
            for part in (a.get("include") or "").replace(" ", "").split(","):
                if re.fullmatch(r"\d+-\d+", part):
                    x, y = map(int, part.split("-")); plist += range(x, y + 1)
                elif part.isdigit():
                    plist.append(int(part))
            drop = {int(x) for x in re.findall(r"\d+", a.get("exclude") or "")}
            plist = sorted(set(plist) - drop)
            lo, hi = (plist[0], plist[-1]) if plist else (0, -1)
            texts = []
            for p in plist:
                pt = pages.get(key(p))
                if pt is None:
                    missing_pages += 1
                    continue
                pt = _page_text(pt)
                if p == lo:
                    pt = _section(pt, a.get("fromsection") or a.get("onlysection"), "from")
                if p == hi:
                    pt = _section(pt, a.get("tosection") or a.get("onlysection"), "to")
                texts.append(pt)
            return "\n" + _join_pages(texts) + "\n"
        body = re.sub(r"<pages\b[^>]*?(?:/>|>\s*</pages>)", trans, body, flags=re.S)
        h = wiki_html(body, title_ids, prefix)
        if code == "ce":
            h = douay_refs(h)
        if not h:
            skipped["empty"] += 1
            continue
        h = re.sub(r"\[\[Category:[^\]]*\]+", "", h)
        h = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]?", r"\1", h).replace("[[", "").replace("]]", "")
        h = re.sub(r"<p>\s*</p>", "", h)
        who = contributor.group(1).strip() if contributor else ""
        if who and "enc-sign" not in h:
            # older articles end with the author in capitals ("A. VAN HOVE"): name him once
            last = re.search(r"<p>([^<]{2,60})</p>$", h)
            if last and norm(last.group(1)) and norm(last.group(1)).split()[-1] in norm(who).split():
                h = h[:last.start()]
            h += f'<p class="enc-sign">{esc(who)}</p>'
        arts.append({"term": n, "html": h, "xrefs": [], "id": title_ids[n]})
    print(f"{code}: {len(mains)} main pages, {len(pages)} scan pages; skipped {skipped}; "
          f"page scans missing {missing_pages}")
    if UNKNOWN:
        print("unhandled templates:", sorted(UNKNOWN.items(), key=lambda x: -x[1])[:40])
    return arts


# ── assemble ─────────────────────────────────────────────────────────────────────────────────
def resolve_xrefs(code, arts):
    """Turn each \x01i\x02text\x01\x02 marker into a link to the article it names, or plain text."""
    by_norm, rows = {}, []
    for a in arts:
        n = norm(a["term"])
        by_norm.setdefault(n, a["id"])
        num = re.search(r"\((\d+)\)", a["term"])                 # "Gregorius (13) …"
        rows.append((norm(re.sub(r"\(\d+\)", " ", a["term"])), num.group(1) if num else None, a["id"]))

    def find(text, target):
        """An exact title; else the one article whose title starts with the name, after dropping
        those numbered differently ("Hippolytus_2" is never "Hippolytus (5)"). CCEL's targets
        follow the full DCB's numbering, so a number only rules candidates out."""
        if norm(text) in by_norm:
            return by_norm[norm(text)]
        num = re.search(r"\((\d+)\)", text) or re.search(r"_(\d+)$", target or "")
        head = norm(re.sub(r"\(\d+\)", " ", text))
        if not head:
            return None
        cands = [(n, k, i) for n, k, i in rows if n == head or n.startswith(head + " ")]
        if num:
            same = [c for c in cands if c[1] == num.group(1)]
            if len(same) == 1:
                return same[0][2]
            cands = [c for c in cands if c[1] is None]
        return cands[0][2] if len(cands) == 1 else None
    ids = {a["id"] for a in arts}
    linked = unlinked = 0
    for a in arts:
        def rep(m):
            nonlocal linked, unlinked
            target, text = a["xrefs"][int(m.group(1))]
            hit = find(text, target)
            if hit and hit != a["id"]:
                linked += 1
                return (f'<a class="enc-xref" data-id="{hit}" href="?src={code}&amp;entry={hit}">'
                        f'{m.group(2)}</a>')
            unlinked += 1
            return m.group(2)
        a["html"] = re.sub(r"\x01(\d+)\x02(.*?)\x01\x02", rep, a["html"], flags=re.S)
        a["html"] = re.sub(r"\x01=([^\x02]+)\x02(.*?)\x01\x02", lambda m: (
            f'<a class="enc-xref" data-id="{m.group(1)}" href="?src={code}&amp;entry={m.group(1)}">{m.group(2)}</a>'
            if m.group(1) in ids and m.group(1) != a["id"] else m.group(2)), a["html"], flags=re.S)
        a["html"] = a["html"].replace("\x01", "").replace("\x02", "")
    return linked, unlinked


def write(code, arts):
    w = WORKS[code]
    seen = {}
    for a in arts:
        if a.get("id"):                          # the Wikisource path assigns ids itself
            continue
        base = slug(a["term"]); i = seen.get(base, 0) + 1; seen[base] = i
        a["id"] = base if i == 1 else f"{base}-{i}"
    linked, unlinked = resolve_xrefs(code, arts)
    arts.sort(key=lambda a: (norm(a["term"]), a["id"]))
    d = os.path.join(OUT, code)
    sd = os.path.join(d, "s")
    os.makedirs(sd, exist_ok=True)
    for f in os.listdir(sd):
        os.remove(os.path.join(sd, f))
    index, shard, size, n = [], {}, 0, 0

    def flush():
        nonlocal shard, size, n
        if not shard:
            return
        raw = json.dumps(shard, ensure_ascii=False, separators=(",", ":")).encode("utf8")
        buf = io.BytesIO()
        with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=9, mtime=0) as g:
            g.write(raw)
        open(os.path.join(sd, f"{n}.json.gz"), "wb").write(buf.getvalue())
        shard, size, n = {}, 0, n + 1
    for a in arts:
        if len(shard) >= SHARD_ARTICLES or size + len(a["html"]) > SHARD_BYTES:
            flush()
        shard[a["id"]] = a["html"]; size += len(a["html"])
        index.append({"id": a["id"], "term": a["term"], "s": n})
    flush()
    with open(os.path.join(d, "index.json"), "w", encoding="utf8") as f:
        json.dump(index, f, ensure_ascii=False, separators=(",", ":"))
    words = sum(len(re.sub(r"<[^>]+>", " ", a["html"]).split()) for a in arts)
    reg_path = os.path.join(OUT, "index.json")
    reg = json.load(open(reg_path, encoding="utf8")) if os.path.exists(reg_path) else []
    reg = [r for r in reg if r["code"] != code]
    reg.append({"code": code, "title": w["title"], "short": w["short"], "badge": w["badge"],
                "color": w["color"], "meta": w["meta"], "credit": w["credit"],
                "perspective": w["perspective"], "count": len(arts), "shards": n, "words": words})
    reg.sort(key=lambda r: list(WORKS).index(r["code"]) if r["code"] in WORKS else 99)
    with open(reg_path, "w", encoding="utf8") as f:
        json.dump(reg, f, ensure_ascii=False, indent=1)
    print(f"{code}: {len(arts)} articles, {words:,} words, {n} shards; "
          f"cross-references linked {sum(a['html'].count('class="enc-xref"') for a in arts)}"
          + (f" (Wace-style: {linked} resolved, {unlinked} left as text)" if linked or unlinked else ""))


# ── The Christian response layer (plan §7.1): a work's articles that argue against the faith ──
RESP_ENC = os.path.join(ROOT, "data", "encyclopedia", "responses")
ENC_ASIDE = re.compile(r'<aside class="lib-response enc-response[^"]*">.*?</aside>', re.S)


def respond(code, check_only=False):
    """data/encyclopedia/responses/<code>.json → panels and passage notes in the built shards.

        {"note": "what the panels are", "articles": {"<article id>": {
            "note": "how the church answers this article",
            "responses": [{"id": "<library work>", "section": "words of a heading", "label": "..."}],
            "notes": [{"at": "words of the article's paragraph", "from": "<library work>",
                       "section": "...", "quote": "the work's own words; ' … ' joins two pieces"}]}}}

    Quotations are checked word for word against the library works, as the library's own
    response layer checks them (scripts/build-christian-responses.py); any fault writes nothing."""
    path = os.path.join(RESP_ENC, f"{code}.json")
    if not os.path.exists(path):
        return 0
    cr = _load("christian_responses", "build-christian-responses.py")
    lib = cr.Library()
    spec = json.load(open(path, encoding="utf8"))
    idx = json.load(open(os.path.join(OUT, code, "index.json"), encoding="utf8"))
    where_s = {e["id"]: e["s"] for e in idx}
    shards, faults, notes = {}, 0, 0
    for aid, r in spec["articles"].items():
        where = f"responses/{code}.json {aid}"
        if aid not in where_s:
            print(f"FAULT {where}: no such article"); faults += 1; continue
        n = where_s[aid]
        if n not in shards:
            shards[n] = json.loads(gzip.decompress(open(os.path.join(OUT, code, "s", f"{n}.json.gz"), "rb").read()))
        doc = ENC_ASIDE.sub("", shards[n][aid])
        try:
            for k, note in enumerate(r.get("notes", [])):
                w = f"{where} note {k + 1}"
                i, heading = cr.check_quote(lib, note, w)
                block = cr.aside(lib, note, i, heading).replace('<aside class="lib-response">',
                                                                '<aside class="lib-response enc-response">')
                want = cr.norm(note["at"])
                hits = [m for m in re.finditer(r"<p\b[^>]*>.*?</p>", doc, re.S) if want in cr.norm(m.group(0))]
                if len(hits) != 1:
                    raise ValueError(f"{w}: 'at' {note['at'][:60]!r} is in {len(hits)} paragraphs")
                doc = doc[:hits[0].end()] + block + doc[hits[0].end():]
                notes += 1
            items = []
            for k, resp in enumerate(r.get("responses", [])):
                e = lib.by_id.get(resp["id"])
                if not e:
                    raise ValueError(f"{where} response {k + 1}: {resp['id']} is not in the library")
                sec = cr.find_section(cr.sections(lib.text(resp["id"])), resp["section"], f"{where} response {k + 1}") \
                    if resp.get("section") is not None else 0
                href = f'/library/read/{e["id"]}/' + (f"?section={sec}" if sec else "")
                items.append(f'<li><a href="{href}">{html.escape(e["title"])}</a>'
                             + (f', {html.escape(e["author"])}' if e.get("author") else "")
                             + (f' — {html.escape(resp["label"])}' if resp.get("label") else "") + "</li>")
            panel = ('<aside class="lib-response enc-response enc-response--panel">'
                     '<p class="lib-response__label">Christian response</p>'
                     f'<p>{html.escape(r["note"])}</p>'
                     + (f'<ul class="enc-response__list">{"".join(items)}</ul>' if items else "")
                     + "</aside>")
            m = re.search(r"<p\b[^>]*>.*?</p>", doc, re.S)           # after the article's opening paragraph
            doc = doc[:m.end()] + panel + doc[m.end():] if m else panel + doc
        except (ValueError, KeyError, OSError) as ex:
            print(f"FAULT {ex}"); faults += 1; continue
        if check_only and doc != shards[n][aid]:
            print(f"FAULT {where}: the shard holds an older response; run import-encyclopedias.py respond {code}")
            faults += 1
        shards[n][aid] = doc
    if faults:
        print("nothing written" if not check_only else f"{faults} fault(s)")
        return faults
    if not check_only:
        for n, shard in shards.items():
            raw = json.dumps(shard, ensure_ascii=False, separators=(",", ":")).encode("utf8")
            buf = io.BytesIO()
            with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=9, mtime=0) as g:
                g.write(raw)
            open(os.path.join(OUT, code, "s", f"{n}.json.gz"), "wb").write(buf.getvalue())
    print(f"{code}: Christian responses on {len(spec['articles'])} articles, {notes} passage notes"
          + (" (checked)" if check_only else ""))
    return 0


def check():
    """The registry, each index and its shards agree; every cross-reference lands."""
    bad = 0
    reg = json.load(open(os.path.join(OUT, "index.json"), encoding="utf8"))
    for r in reg:
        code = r["code"]
        idx = json.load(open(os.path.join(OUT, code, "index.json"), encoding="utf8"))
        ids = {e["id"] for e in idx}
        if len(ids) != len(idx) or len(idx) != r["count"]:
            print(f"FAULT {code}: {len(idx)} index rows, {len(ids)} ids, registry says {r['count']}"); bad += 1
        have = {}
        for n in range(r["shards"]):
            have.update({k: (n, v) for k, v in json.loads(gzip.decompress(
                open(os.path.join(OUT, code, "s", f"{n}.json.gz"), "rb").read())).items()})
        for e in idx:
            if e["id"] not in have or have[e["id"]][0] != e["s"]:
                print(f"FAULT {code}: {e['id']} not in shard {e['s']}"); bad += 1
        for k, (n, h) in have.items():
            for t in re.findall(r'class="enc-xref" data-id="([^"]+)"', h):
                if t not in ids:
                    print(f"FAULT {code}: {k} links to missing {t}"); bad += 1
        print(f"{code}: {len(idx)} articles in {r['shards']} shards (checked)")
        bad += respond(code, check_only=True)
    return bad


def main(argv):
    if not argv or argv[0] == "list":
        for k, w in WORKS.items():
            print(k, w["title"])
        return 0
    cmd, codes = argv[0], argv[1:]
    if cmd == "check":
        return 1 if check() else 0
    for code in codes or list(WORKS):
        if cmd == "fetch":
            fetch(code)
        elif cmd == "build":
            fetch(code)
            arts = {"ccel": build_ccel, "wikisource": build_wikisource, "ocr": build_ocr}[WORKS[code]["kind"]](code)
            write(code, arts)
            if code == "ere":                  # Scripture links where the run-together digits read one way
                subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "link-ere-scripture.py"), "--write"], check=True)
            if WORKS[code]["kind"] == "ocr":   # OCR letter confusions ("tlie", "jiroposed"), logged
                subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "fix-encyclopedia-ocr.py"), code, "--write"],
                               check=True)
            if respond(code):
                return 1
        elif cmd == "respond":
            if respond(code):
                return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

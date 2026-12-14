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
import sys
import time
import unicodedata
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "encyclopedia")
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
        t = re.sub(r"[A-Za-z]+", lambda m: m.group(0).capitalize()
                   if m.group(0).lower() not in ("and", "of", "the", "in", "de", "von", "to")
                   else m.group(0).lower(), t)
        t = t[0].upper() + t[1:]
    return t


def fetch(code):
    os.makedirs(SRC, exist_ok=True)
    for fn, url in WORKS[code]["files"].items():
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
        a["html"] = a["html"].replace("\x01", "").replace("\x02", "")
    return linked, unlinked


def write(code, arts):
    w = WORKS[code]
    seen = {}
    for a in arts:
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
          f"cross-references linked {linked}, left as text {unlinked}")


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
            arts = {"ccel": build_ccel}[WORKS[code]["kind"]](code)
            write(code, arts)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Audit the library (data/library): size, reading level, archaic language, scan/OCR and
encoding damage, section sizes, Scripture links and metadata for every work on disk, indexed
or not. Writes metrics.json and metrics.csv. Standard library only; reads, never writes data/.

    python scripts/audit-library.py [LIBRARY_DIR] [OLD_INDEX_JSON or -] [OUT_DIR]

Defaults: data/library, none, scratchpad/library-audit. OLD_INDEX_JSON is an earlier
index.json (e.g. `git show 5e0e867b4:data/library/index.json`) so works dropped from the
index keep their titles. Findings and their meaning: docs/plans/library-quality-and-expansion.md.
Reading-level numbers (Flesch-Kincaid) understate the difficulty of archaic prose: read them
together with archaic_per_k.
"""
import csv, html, json, os, re, statistics, sys
from html.parser import HTMLParser

args = sys.argv[1:] + [None] * 3
LIB = args[0] or "data/library"
OLD_INDEX = args[1] if args[1] not in (None, "-") else None
OUT = args[2] or "scratchpad/library-audit"


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self.refs, self.fns, self.heads, self.skip = [], 0, 0, 0, 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and "data-ref" in a:
            self.refs += 1
        if tag == "aside" and "lib-fn" in (a.get("class") or ""):
            self.fns += 1
        if tag in ("h2", "h3", "h4"):
            self.heads += 1
        if tag in ("p", "li", "div", "br", "h2", "h3", "h4", "blockquote", "section", "td"):
            self.parts.append("\n")

    def handle_data(self, d):
        self.parts.append(d)


def parse(h):
    p = Text()
    p.feed(h)
    return "".join(p.parts), p.refs, p.fns, p.heads


def sections_of(path):
    raw = open(path, encoding="utf-8").read()
    if path.endswith(".json"):
        d = json.loads(raw)
        return [s.get("html", "") for s in d.get("sections", [])]
    return re.split(r"(?=<section\b)", raw)[1:] or [raw]


VOWELS = re.compile(r"[aeiouy]+")


def syllables(w):
    w = w.lower()
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    return max(1, len(VOWELS.findall(w)))


ARCHAIC = re.compile(r"\b(thee|thou|thy|thine|hath|doth|dost|hast|ye|unto|saith|shalt|wilt|"
                     r"art|wherefore|whence|thither|hither|whither|verily|betwixt|ere)\b", re.I)
ETH = re.compile(r"\b[a-z]{3,}eth\b", re.I)
ETH_OK = {"teeth", "beneath", "seventh", "eighteenth", "elizabeth", "nineteenth", "twentieth",
          "thirtieth", "fortieth", "fiftieth", "sixtieth", "seventieth", "eightieth", "ninetieth",
          "hundredth", "japheth", "seth", "nazareth", "meth", "kenneth", "macbeth", "bequeath",
          "sabbath", "methuselah", "gath", "baalbeth", "bethlehem", "seventeenth", "fourteenth",
          "fifteenth", "sixteenth", "thirteenth", "eleventh", "twelfth"}
OCR = re.compile(r"\b(tbe|tlie|aud|ihe|wliich|wbich|tho\b|liis|bim|tbat|tiie|thc|ofthe|tothe|"
                 r"andthe|inthe)\b")
PAGE = re.compile(r"\[(?:Page|p\.)\s*\d+\]|\bPage \d+\b|\[\d{1,4}\]")
HYPH = re.compile(r"\b[a-z]{2,}- [a-z]{2,}\b")
MOJI = re.compile("â€|Ã[\x80-\xbf]|Â\xa0|Â |�")
GREEK = re.compile("[Ͱ-Ͽἀ-῿]")
HEBREW = re.compile("[֐-׿]")


def measure(path):
    secs = sections_of(path)
    texts, refs, fns, heads = [], 0, 0, 0
    for s in secs:
        t, r, f, h = parse(s)
        texts.append(html.unescape(t))
        refs += r; fns += f; heads += h
    full = "\n".join(texts)
    words = re.findall(r"[A-Za-z][A-Za-z'’]*", full)
    nw = max(1, len(words))
    sents = [s for s in re.split(r"(?<=[.!?;:])\s+", full) if re.search(r"[A-Za-z]", s)]
    ns = max(1, len(sents))
    syl = sum(syllables(w) for w in words)
    fre = 206.835 - 1.015 * (nw / ns) - 84.6 * (syl / nw)
    fk = 0.39 * (nw / ns) + 11.8 * (syl / nw) - 15.59
    sec_words = [len(re.findall(r"[A-Za-z]+", t)) for t in texts]
    eth = sum(1 for m in ETH.findall(full) if m.lower() not in ETH_OK)
    per_k = lambda n: round(1000 * n / nw, 2)
    return {
        "words": nw,
        "sections": len(secs),
        "sec_median_words": int(statistics.median(sec_words)) if sec_words else 0,
        "sec_max_words": max(sec_words) if sec_words else 0,
        "sec_tiny": sum(1 for w in sec_words if w < 80),
        "sec_huge": sum(1 for w in sec_words if w > 15000),
        "avg_sentence_words": round(nw / ns, 1),
        "flesch_ease": round(fre, 1),
        "fk_grade": round(fk, 1),
        "archaic_per_k": per_k(len(ARCHAIC.findall(full)) + eth),
        "long_s": full.count("ſ"),
        "ocr_per_k": per_k(len(OCR.findall(full))),
        "page_marks": len(PAGE.findall(full)),
        "split_hyphens": len(HYPH.findall(full)),
        "mojibake": len(MOJI.findall(full)),
        "greek_chars": len(GREEK.findall(full)),
        "hebrew_chars": len(HEBREW.findall(full)),
        "scripture_links_per_k": per_k(refs),
        "footnotes": fns,
        "subheads": heads,
    }


def main():
    idx = {x["id"]: x for x in json.load(open(os.path.join(LIB, "index.json"), encoding="utf-8"))}
    old = ({x["id"]: x for x in json.load(open(OLD_INDEX, encoding="utf-8"))}
           if OLD_INDEX else {})
    rows = []
    for sub in ("docs", "html"):
        for f in sorted(os.listdir(os.path.join(LIB, sub))):
            wid = f.rsplit(".", 1)[0]
            meta = idx.get(wid) or old.get(wid) or {}
            status = "indexed" if wid in idx else ("dropped-from-index" if wid in old else "not-indexed")
            r = {"id": wid, "file": f"{sub}/{f}", "status": status,
                 "title": meta.get("title", ""), "year": meta.get("year"),
                 "type": meta.get("type", ""), "tradition": meta.get("tradition", ""),
                 "era": meta.get("era", ""), "author": meta.get("author", ""),
                 "has_desc": bool(meta.get("desc")), "overview": wid.endswith("-overview") or
                 (sub == "docs" and "html_url" not in meta and meta.get("type") == "father"
                  and "-" not in wid)}
            r.update(measure(os.path.join(LIB, sub, f)))
            rows.append(r)
    os.makedirs(OUT, exist_ok=True)
    json.dump(rows, open(os.path.join(OUT, "metrics.json"), "w", encoding="utf-8"), indent=1,
              ensure_ascii=False)
    with open(os.path.join(OUT, "metrics.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(len(rows), "works measured ->", OUT)


main()

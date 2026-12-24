"""The Berean Standard Bible's own cross-references, as pairs, for the curated strong set of cross-references.

    curl -sSLO https://bereanbible.com/bsb_usfm.zip
    python -X utf8 scripts/crossrefs/build-bsb-refs.py bsb_usfm.zip

David 2026-12-23: "check the BSB cross references, and we will build our own curated strong set from open source, and
our own evaluation". Plan: docs/plans/crossref-strength.md.

The BSB (public domain since 2023-04-30; Berean's terms: "All files offered for download via BereanBible.com ... are
dedicated to the public domain") marks cross-references in its USFM three ways, and this keeps all three:

    q  quotation   a footnote that cites the passage quoted: "Cited in Romans 9:29" on the Old Testament verse, or a
                   New Testament footnote that opens with the passage it quotes ("Micah 5:2")
    n  note        a footnote's "see ...": the same person under another name, the same feast or place, a textual note
    h  heading     the passages a section heading lists beside its section: parallel accounts, a prophecy and its event

Writes data/crossrefs-curated/bsb.json: {"source", "pairs": [[from, to, kind], ...]}, "from" and "to" written as
OpenBible names them ("Psalms 6:1", "Isaiah 7:10-16"), so they match data/crossrefs. A heading's "from" is its section:
the first verse after the heading to the last before the next one (its first chapter only when it runs on).
"""
import json, os, re, sys, zipfile, collections

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
XR = os.path.join(ROOT, "data", "crossrefs")
OUT = os.path.join(ROOT, "data", "crossrefs-curated", "bsb.json")

def fid(name): return re.sub(r"[^a-z0-9]", "", name.lower())
NAMES = {}                                    # file id -> the name OpenBible writes
for f in os.listdir(XR):
    if not f.endswith(".json"): continue
    for ch in json.load(open(os.path.join(XR, f), encoding="utf8")).values():
        for items in ch.values():
            for it in items:
                m = re.match(r"^(.+?) \d+:\d+", it[0])
                if m: NAMES.setdefault(fid(m.group(1)), m.group(1))
ALIAS = {"psalm": "psalms", "songofsongs": "songofsolomon"}

def name_of(book):
    b = fid(book); b = ALIAS.get(b, b)
    return NAMES.get(b)

def norm(ref):
    """'Leviticus 23:33–36' -> 'Leviticus 23:33-36'; a range into another chapter keeps its first chapter's verse."""
    ref = ref.replace("\u2013", "-").replace("\u2014", "-").strip()
    m = re.match(r"^(.+?) (\d+):(\d+)(?:-(\d+)(?::(\d+))?)?$", ref)
    if not m: return None
    n = name_of(m.group(1))
    if not n: return None
    v, v2 = m.group(3), m.group(4) if m.group(4) and not m.group(5) else None
    return f"{n} {m.group(2)}:{v}" + (f"-{v2}" if v2 and v2 != v else "")

REFM = re.compile(r"\\ref ([^|\\]+)\|[^\\]*\\ref\*")

def footnote_pairs(book, body):
    """The refs in one footnote, each with its kind: a running mode set by 'cited in' (q) or 'see' (n)."""
    fr = re.search(r"\\fr (\d+):(\d+)", body)
    if not fr: return []
    here = f"{book} {fr.group(1)}:{fr.group(2)}"
    text = re.sub(r"\\fr [^\\]*", "", body)
    text = re.sub(r"\\f(?:t|qa|q|v|k|l|w|p)\*? ?", " ", text)
    out, pos, mode = [], 0, None
    first = REFM.search(text)
    lead = text[:first.start()].strip() if first else ""
    if first and not lead.strip(" ;,(") and book in NT: mode = "q"      # a New Testament note opening with its source
    for m in REFM.finditer(text):
        seg = text[pos:m.start()].lower()
        if re.search(r"cited in|quoted in", seg): mode = "q"
        elif re.search(r"\bsee\b|\bcompare\b|\bcf\.", seg): mode = "n"
        pos = m.end()
        to = norm(m.group(1))
        if to: out.append([here, to, mode or "n"])
    return out

NT = set()

def main(zpath):
    z = zipfile.ZipFile(zpath)
    pairs, skipped = [], collections.Counter()
    files = sorted(n for n in z.namelist() if n.lower().endswith(".usfm"))
    texts = {}
    for n in files:
        s = z.read(n).decode("utf-8-sig")
        h = re.search(r"^\\h (.+)$", s, re.M).group(1).strip()
        book = name_of(h)
        if not book: skipped["book " + h] += 1; continue
        texts[book] = s
    for b in json.load(open(os.path.join(ROOT, "data", "bible", "books.json"), encoding="utf8")):
        if b.get("testament") == "NT" and b["id"] in NAMES: NT.add(NAMES[b["id"]])
    for book, s in texts.items():
        # footnotes
        for m in re.finditer(r"\\f \+ (.*?)\\f\*", s, re.S):
            if "\\ref" in m.group(1): pairs.extend(footnote_pairs(book, m.group(1)))
        # section headings and their \r lines: the section runs to the next heading
        ch, last, sect = 0, None, None
        heads = []                            # [[refs, start (ch, v), end (ch, v)]]
        for line in s.splitlines():
            if line.startswith("\\c "): ch = int(line.split()[1])
            if re.match(r"\\s1\b", line):
                if heads and heads[-1][2] is None: heads[-1][2] = last
            if line.startswith("\\r "):
                refs = [norm(r) for r in REFM.findall(line)]
                if heads and heads[-1][2] is None: heads[-1][2] = last
                heads.append([[r for r in refs if r], None, None])
            for v in re.findall(r"\\v (\d+)", line):
                last = (ch, int(v))
                if heads and heads[-1][1] is None: heads[-1][1] = last
        if heads and heads[-1][2] is None: heads[-1][2] = last
        for refs, a, b in heads:
            if not a: continue
            frm = f"{book} {a[0]}:{a[1]}" + (f"-{b[1]}" if b and b[0] == a[0] and b[1] != a[1] else "")
            for r in refs: pairs.append([frm, r, "h"])
    seen, out = set(), []
    for p in pairs:
        k = (p[0], p[1])
        if k in seen or p[0].split(":")[0] == p[1].split(":")[0] and p[0] == p[1]: continue
        seen.add(k); out.append(p)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"source": "Berean Standard Bible USFM (https://bereanbible.com/bsb_usfm.zip), public domain; "
                         "built by scripts/crossrefs/build-bsb-refs.py",
               "kinds": {"q": "quotation", "n": "note", "h": "heading"},
               "pairs": out}, open(OUT, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    c = collections.Counter(p[2] for p in out)
    print(f"bsb refs: {len(out)} pairs ({dict(c)}); skipped {dict(skipped) or 'none'} -> {os.path.relpath(OUT, ROOT)}")

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1])

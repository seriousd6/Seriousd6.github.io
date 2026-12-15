#!/usr/bin/env python3
"""Import a whole Bible translation into data/bible/<ID>/<bookId>.json.

  python scripts/import-bible-version.py ID --usfm DIR     eBible.org USFM files (any language)
  python scripts/import-bible-version.py ID --tsv FILE     "Book C:V<tab>text" lines (Berean, MSB)
  python scripts/import-bible-version.py ID --osis FILE    one OSIS XML file (Japanese, Korean)

Only import texts whose licence allows public redistribution: record it in data/SOURCES.md and
data/provenance.json, then add the ID to tools/check-bible-versions.mjs and .gitignore.
The words are kept exactly; only markup, word tags, notes and extra spaces are removed.
"""
import argparse, json, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODES = ("GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER "
         "LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH "
         "PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV").split()
OSIS = ("Gen Exod Lev Num Deut Josh Judg Ruth 1Sam 2Sam 1Kgs 2Kgs 1Chr 2Chr Ezra Neh Esth Job Ps Prov Eccl Song Isa Jer "
        "Lam Ezek Dan Hos Joel Amos Obad Jonah Mic Nah Hab Zeph Hag Zech Mal Matt Mark Luke John Acts Rom 1Cor 2Cor Gal Eph "
        "Phil Col 1Thess 2Thess 1Tim 2Tim Titus Phlm Heb Jas 1Pet 2Pet 1John 2John 3John Jude Rev").split()
# Headings, titles and book introductions: never verse text.
SKIP = re.compile(r"\\(?:id|ide|h\d?|toc\w*|mt\w*|ms\d?|mr|s\d?|r|sr|d|sp|qa|rem|cl|cp|cd|sts|usfm|i(?!t\b)[a-z]+\d?)\b")


def clean(text):
    text = re.sub(r"\\(fe|f|x|ef|rq|fig)\b.*?\\\1\*", "", text, flags=re.S)                  # notes
    text = re.sub(r"\\(bdit|it) ?\([^()\\]*\d+:\s*\d[^()\\]*\)\s*\\\1\*", "", text)  # references set into the verse
    text = re.sub(r"\\\+?w ([^|\\]*)(?:\|[^\\]*)?\\\+?w\*", r"\1", text)              # word tags
    text = re.sub(r"\\\+?[a-z]+\d*\*", "", text)                                      # closing marks
    text = re.sub(r"\\\+?[a-z]+\d* ?", "", text)                                      # opening marks
    return re.sub(r"\s+", " ", text).strip()


def from_usfm(folder):
    out = {}
    for path in sorted(Path(folder).glob("*.usfm")):
        raw = path.read_text(encoding="utf-8-sig")
        code = re.search(r"\\id\s+(\w{3})", raw).group(1).upper()
        if code not in CODES:
            continue
        body = "\n".join(l for l in raw.splitlines() if not SKIP.match(l))
        chapters = out.setdefault(CODES.index(code), {})
        for part in re.split(r"\\c\s+(?=\d)", body)[1:]:
            ch, rest = re.match(r"(\d+)(.*)", part, re.S).groups()
            for v in re.split(r"\\v\s+(?=\d)", rest)[1:]:
                num, text = re.match(r"(\d+)\S*\s*(.*)", v, re.S).groups()
                if clean(text):
                    chapters.setdefault(ch, {})[num] = clean(text)
    return out


# The Greek and Russian tradition joins or divides these Psalms: English number -> its own number(s).
def lxx_psalms(own):
    get = lambda n: [own[str(n)][v] for v in sorted(own[str(n)], key=int)]
    out = {}
    for n in range(1, 151):
        if n <= 8 or n >= 148:
            out[n] = get(n)
        elif n in (9, 10):
            out[n] = get(9)[:21] if n == 9 else get(9)[21:]
        elif n in (114, 115):
            out[n] = get(113)[:8] if n == 114 else get(113)[8:]
        elif n == 116:
            out[n] = get(114) + get(115)
        elif n == 147:
            out[n] = get(146) + get(147)
        else:
            out[n] = get(n - 1)
    return {str(n): {str(i + 1): t for i, t in enumerate(v)} for n, v in out.items()}


def align(text, books, lxx):
    """Number the verses as the site's English Bibles do, so commentary and cross-references match.

    No words change. A Psalm title counted as its own verse joins verse 1, and verses that a tradition
    puts across a chapter line go back over it. Anything else is left alone and reported.
    """
    for i, b in enumerate(books):
        want = {c: len(v) for c, v in json.loads(
            (ROOT / f"data/bible/KJV/{b['id']}.json").read_text(encoding="utf-8"))["chapters"].items()}
        have = text[i]
        if b["id"] == "psalms":
            if lxx:
                have = text[i] = lxx_psalms(have)
            for c, n in want.items():
                verses = [have[c][v] for v in sorted(have[c], key=int)]
                extra = len(verses) - n
                if extra in (1, 2):
                    verses = [" ".join(verses[: extra + 1])] + verses[extra + 1:]
                    have[c] = {str(k + 1): t for k, t in enumerate(verses)}
        else:
            chapters = sorted(want, key=int)
            at = 0
            while at < len(chapters):
                if len(have[chapters[at]]) != want[chapters[at]]:
                    for end in range(at + 1, min(at + 4, len(chapters))):
                        run = chapters[at: end + 1]
                        # A chapter of the right length in between means two separate changes, not one move.
                        if any(len(have[c]) == want[c] for c in run):
                            break
                        if sum(len(have[c]) for c in run) == sum(want[c] for c in run):
                            flow = iter([have[c][v] for c in run for v in sorted(have[c], key=int)])
                            for c in run:
                                have[c] = {str(k + 1): next(flow) for k in range(want[c])}
                            print(f"  moved verses across chapters: {b['id']} {run[0]}-{run[-1]}")
                            at = end
                            break
                at += 1
        off = [f"{c} ({len(have[c])} for {n})" for c, n in want.items() if len(have[c]) != n]
        if off:
            print(f"  different count: {b['id']} " + ", ".join(off))


def from_tsv(path, books):
    names = {b["name"]: i for i, b in enumerate(books)}
    names.update({"Psalm": 18, "Song of Songs": 21})
    raw = Path(path).read_bytes()
    try:
        raw = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raw = raw.decode("cp1252")
    out = {}
    for line in raw.splitlines():
        m = re.match(r"(.+?) (\d+):(\d+)\t(.*)", line)
        if m:
            book, ch, v, text = m.groups()
            if book not in names:
                sys.exit(f"unknown book name: {book}")
            chapters = out.setdefault(names[book], {})
            text = re.sub(r"\s+", " ", text).strip()
            if text:
                chapters.setdefault(ch, {})[v] = text
    return out


def from_osis(path):
    out, at = {}, None

    def put(s):
        if at and s:
            book, ch, v = at
            chapter = out.setdefault(OSIS.index(book), {}).setdefault(ch, {})
            chapter[v] = chapter.get(v, "") + s

    def walk(e):
        nonlocal at
        tag = e.tag.split("}")[-1]
        if tag in ("note", "title", "head", "header"):
            return
        if tag == "verse":
            if e.get("eID"):
                at = None
            elif e.get("osisID"):
                at = e.get("osisID").split()[0].split(".")
        put(e.text)
        for child in e:
            walk(child)
            put(child.tail)
        if tag == "verse" and not e.get("sID"):
            at = None

    walk(ET.parse(path).getroot())
    return {b: {c: {v: re.sub(r"\s+", " ", t.replace("\\", "")).strip() for v, t in ch.items() if t.strip()} for c, ch in book.items()}
            for b, book in out.items()}


def pull_back(text, books, places):
    """A source put the last verse of a chapter at the head of the next: move it back.

    The source joined the next chapter's last two verses to keep its count, so its last number stays empty.
    """
    for place in places:
        book, ch = place.split(":")
        chapters = text[[b["id"] for b in books].index(book)]
        nxt = str(int(ch) + 1)
        verses = [chapters[nxt][v] for v in sorted(chapters[nxt], key=int)]
        chapters[ch][str(max(map(int, chapters[ch])) + 1)] = verses[0]
        chapters[nxt] = {str(i + 1): t for i, t in enumerate(verses[1:])}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id")
    ap.add_argument("--usfm")
    ap.add_argument("--tsv")
    ap.add_argument("--osis")
    ap.add_argument("--pull-back", nargs="*", default=[], metavar="BOOK:CH")
    ap.add_argument("--no-cjk-spaces", action="store_true", help="drop spaces the markup left between Chinese or Japanese characters")
    ap.add_argument("--align", choices=["std", "lxx"], help="number verses as in English; lxx for Russian Psalms")
    ap.add_argument("--out", default=str(ROOT / "data/bible"))
    a = ap.parse_args()
    books = json.loads((ROOT / "data/bible/books.json").read_text(encoding="utf-8"))
    text = from_usfm(a.usfm) if a.usfm else from_osis(a.osis) if a.osis else from_tsv(a.tsv, books)
    pull_back(text, books, a.pull_back)
    if a.no_cjk_spaces:
        cjk = "\u3000-\u30ff\u3400-\u9fff\uff00-\uffef“”‘’"
        for b in text.values():
            for c in b.values():
                for v in c:
                    c[v] = re.sub(f"(?<=[{cjk}]) (?=[{cjk}])", "", c[v])
    bad = [b["id"] for i, b in enumerate(books) if len(text.get(i, {})) != b["chapters"]]
    if bad:
        sys.exit("missing or extra chapters: " + ", ".join(bad))
    # A bare "||" is real text: the LSV prints it between the lines of poetry.
    if a.align:
        align(text, books, a.align == "lxx")
    if any(re.search(r"\\|\|\w+=", t) for b in text.values() for c in b.values() for t in c.values()):
        sys.exit("markup left in the text")
    dest = Path(a.out) / a.id
    dest.mkdir(parents=True, exist_ok=True)
    for i, b in enumerate(books):
        data = {"version": a.id, "book": b["name"], "bookId": b["id"], "chapters": text[i]}
        (dest / f"{b['id']}.json").write_text(
            json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    print(f"{a.id}: {len(text)} books, {sum(len(c) for b in text.values() for c in b.values())} verses")


main()

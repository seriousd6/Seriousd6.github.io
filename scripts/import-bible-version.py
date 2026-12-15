#!/usr/bin/env python3
"""Import a whole Bible translation into data/bible/<ID>/<bookId>.json.

  python scripts/import-bible-version.py ID --usfm DIR     eBible.org USFM files (any language)
  python scripts/import-bible-version.py ID --tsv FILE     "Book C:V<tab>text" lines (Berean, MSB)

Only import texts whose licence allows public redistribution: record it in data/SOURCES.md and
data/provenance.json, then add the ID to tools/check-bible-versions.mjs and .gitignore.
The words are kept exactly; only markup, word tags, notes and extra spaces are removed.
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODES = ("GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER "
         "LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH "
         "PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV").split()
# Headings, titles and book introductions: never verse text.
SKIP = re.compile(r"\\(?:id|ide|h\d?|toc\w*|mt\w*|ms\d?|mr|s\d?|r|sr|rem|cl|cp|cd|sts|usfm|i[a-z]+\d?)\b")


def clean(text):
    text = re.sub(r"\\(f|fe|x|ef)\b.*?\\\1\*", "", text, flags=re.S)                  # notes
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id")
    ap.add_argument("--usfm")
    ap.add_argument("--tsv")
    ap.add_argument("--out", default=str(ROOT / "data/bible"))
    a = ap.parse_args()
    books = json.loads((ROOT / "data/bible/books.json").read_text(encoding="utf-8"))
    text = from_usfm(a.usfm) if a.usfm else from_tsv(a.tsv, books)
    bad = [b["id"] for i, b in enumerate(books) if len(text.get(i, {})) != b["chapters"]]
    if bad:
        sys.exit("missing or extra chapters: " + ", ".join(bad))
    # A bare "||" is real text: the LSV prints it between the lines of poetry.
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

#!/usr/bin/env python3
"""Rebuilds data/library/search-index.json: the opening words of each section of each work.

The site search uses it to find works by subject and to link to the right section. `ref` is the
1-based number of the section, as the search page expects (it subtracts 1 for ?section=N).
Run it after any change to the texts (the build versions the data cache by itself).

  python3 scripts/update-library-search-index.py           write the file
  python3 scripts/update-library-search-index.py --check   fail if the file is out of date
"""
import html
import json
import os
import re
import sys

LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "library")
OUT = os.path.join(LIB, "search-index.json")
LETTERS = 240


def plain(s):
    s = re.sub(r"<!--.*?-->|<(aside|script|style)\b.*?</\1>", " ", s, flags=re.S)
    s = re.sub(r"<sup\b[^>]*>.*?</sup>", "", s, flags=re.S)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s)).split())


def sections(entry):
    """[(heading, html)], numbered as the reader numbers them."""
    if entry.get("html_url"):
        text = open(os.path.join(LIB, "html", entry["html_url"]), encoding="utf-8").read()
        parts = re.split(r'(?=<section\b[^>]*\bdata-heading=")', text)[1:]
        return [(html.unescape(re.search(r'data-heading="([^"]*)"', p).group(1)), p) for p in parts] \
            or [(entry["title"], text)]
    doc = json.loads(open(os.path.join(LIB, "docs", entry["id"] + ".json"), encoding="utf-8").read())
    return [(s.get("heading") or "", s.get("html") or "") for s in doc.get("sections", [])]


def build():
    out = []
    for entry in json.loads(open(os.path.join(LIB, "index.json"), encoding="utf-8").read()):
        for n, (heading, body) in enumerate(sections(entry), 1):
            out.append({"docId": entry["id"], "ref": str(n), "heading": " ".join(heading.split()),
                        "text": plain(body)[:LETTERS]})
    return json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n"


if __name__ == "__main__":
    new = build()
    if "--check" in sys.argv:
        if open(OUT, encoding="utf-8").read() != new:
            sys.exit("search-index.json is out of date: run scripts/update-library-search-index.py")
        print("search-index.json is up to date")
    else:
        open(OUT, "w", encoding="utf-8", newline="\n").write(new)
        print(f"{new.count(chr(34) + 'docId' + chr(34)):,} sections, {len(new.encode()):,} bytes")

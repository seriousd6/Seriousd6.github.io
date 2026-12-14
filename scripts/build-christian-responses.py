#!/usr/bin/env python3
"""The Christian response layer in non-Christian works (plan section 7.1; David, 2026-12-14).

    python -X utf8 scripts/build-christian-responses.py            build every work in data/library/responses/
    python -X utf8 scripts/build-christian-responses.py ID ...     only these works
    python -X utf8 scripts/build-christian-responses.py --check    verify only; exit 1 on any fault

One file per work, data/library/responses/<work-id>.json:

    {"id": "ameer-ali-spirit-of-islam",
     "note": "Two or three sentences: how the church has answered this work.",
     "responses": [{"id": "pfander-mizan-ul-haqq", "section": "Part II", "label": "on the Trinity"}],
     "notes": [{"at": "words of the work's paragraph the note follows",
                "in": "optional: part of the heading of the work's section holding it",
                "from": "pfander-mizan-ul-haqq", "section": "Part II",
                "quote": "the polemic's own words; ' … ' joins two pieces of one section"}]}

Every quotation must stand word for word in the named section of the polemic's file in
data/library/html/ (tags, entities, quote styles and spacing aside), and every "at" must name
exactly one paragraph of the work: otherwise nothing is written and the fault is printed. The notes
are drawn from the polemics, not written here.

What it writes: in the work's HTML, an <aside class="lib-response"> after the paragraph (and after
that paragraph's own footnote asides), replacing all such asides from an earlier run; in index.json,
the entry's "responseNote" and "responses" (each with the answering work's title and author and its
section number, 0-based as the reader's ?section= takes it).
"""
import html
import json
import os
import re
import sys

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "library")
RESP = os.path.join(LIB, "responses")
ASIDE = re.compile(r'\s*<aside class="lib-response">.*?</aside>', re.S)


def norm(text):
    """Words only: no tags, entities resolved, one kind of quote mark and dash, single spaces."""
    t = html.unescape(re.sub(r"<[^>]+>", " ", text))
    t = t.translate(str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "—": "-",
                                   "–": "-", " ": " ", "­": None}))
    return " ".join(t.split())


def sections(doc_html):
    """[(heading, html)] of a library file."""
    parts = re.split(r'(?=<section\s+data-heading=")', doc_html)
    out = []
    for p in parts:
        m = re.match(r'<section\s+data-heading="([^"]*)"', p)
        if m:
            out.append((html.unescape(m.group(1)), p))
    return out


def find_section(secs, want, where):
    """The 0-based index of the section named by `want` (an int, or words of its heading)."""
    if isinstance(want, int):
        if 0 <= want < len(secs):
            return want
        raise ValueError(f"{where}: no section {want}")
    words = re.compile(r"(?<!\w)" + re.escape(norm(want).lower()) + r"(?!\w)")   # "Chapter I" is not "Chapter II"
    hits = [i for i, (h, _) in enumerate(secs) if words.search(norm(h).lower())]
    exact = [i for i in hits if norm(secs[i][0]).lower() == norm(want).lower()]
    if len(exact) == 1:
        return exact[0]
    if len(hits) != 1:
        raise ValueError(f"{where}: section {want!r} matches {len(hits)} headings")
    return hits[0]


class Library:
    def __init__(self):
        self.index = json.load(open(os.path.join(LIB, "index.json"), encoding="utf-8"))
        self.by_id = {e["id"]: e for e in self.index}
        self._files = {}

    def text(self, wid):
        if wid not in self._files:
            e = self.by_id.get(wid)
            if not e or not e.get("html_url"):
                raise ValueError(f"{wid}: not a library work with an HTML file")
            self._files[wid] = open(os.path.join(LIB, "html", e["html_url"]), encoding="utf-8").read()
        return self._files[wid]


def check_quote(lib, note, where):
    """The polemic's section index, and the quotation as it will be shown."""
    secs = sections(lib.text(note["from"]))
    i = find_section(secs, note["section"], where)
    body = norm(secs[i][1])
    pos = 0
    for piece in re.split(r"\s*(?:…|\.\.\.)\s*", note["quote"]):
        piece = norm(piece)
        if not piece:
            continue
        at = body.find(piece, pos)
        if at < 0:
            raise ValueError(f"{where}: quotation not in {note['from']} section {i} ({secs[i][0]!r}): {piece[:80]!r}")
        pos = at + len(piece)
    return i, secs[i][0]


def aside(lib, note, sec_index, heading):
    e = lib.by_id[note["from"]]
    cite = f'<a href="/library/read/{e["id"]}/{"?section=" + str(sec_index) if sec_index else ""}">{html.escape(e["title"])}</a>'
    if e.get("author"):
        cite += ", " + html.escape(e["author"])
    if heading and heading != e["title"]:
        cite += " · " + html.escape(heading)
    quote = html.escape(" ".join(note["quote"].split()))
    return ('<aside class="lib-response"><p class="lib-response__label">Christian response</p>'
            f'<blockquote><p>{quote}</p></blockquote><p class="lib-response__cite">— {cite}</p></aside>')


def place(doc, note, block, where):
    """`doc` with `block` after the one paragraph holding note['at'] (in section note['in'], if given)."""
    secs = sections(doc)
    if not secs:
        raise ValueError(f"{where}: the work has no sections")
    span = [(0, len(doc))]
    if note.get("in"):
        i = find_section(secs, note["in"], where)
        start = sum(len(s) for _, s in secs[:i]) + doc.find(secs[0][1])
        span = [(start, start + len(secs[i][1]))]
    want = norm(note["at"])
    hits = [m for a, b in span for m in re.finditer(r"<p\b[^>]*>.*?</p>", doc[a:b], re.S)
            if want in norm(m.group(0))]
    if len(hits) != 1:
        raise ValueError(f"{where}: 'at' {note['at'][:60]!r} is in {len(hits)} paragraphs")
    end = span[0][0] + hits[0].end()
    while True:                                          # after the paragraph's own footnotes
        m = re.match(r'\s*<aside class="lib-fn">.*?</aside>', doc[end:], re.S)
        if not m:
            break
        end += m.end()
    return doc[:end] + "\n" + block + doc[end:]


def build(lib, rid):
    r = json.load(open(os.path.join(RESP, rid + ".json"), encoding="utf-8"))
    wid = r["id"]
    where = f"responses/{rid}.json"
    if wid != rid:
        raise ValueError(f"{where}: id {wid!r} differs from the file name")
    entry = lib.by_id.get(wid)
    if not entry:
        raise ValueError(f"{where}: {wid} is not in the catalog")
    present = len(ASIDE.findall(lib.text(wid)))            # what the file holds now, for --check
    stale = (present, lib.by_id[wid].get("responses"))
    doc = ASIDE.sub("", lib.text(wid))
    for k, note in enumerate(r.get("notes", [])):
        w = f"{where} note {k + 1}"
        i, heading = check_quote(lib, note, w)
        doc = place(doc, note, aside(lib, note, i, heading), w)
    listed = []
    for k, resp in enumerate(r["responses"]):
        e = lib.by_id.get(resp["id"])
        if not e:
            raise ValueError(f"{where} response {k + 1}: {resp['id']} is not in the catalog")
        sec = None
        if resp.get("section") is not None:
            sec = find_section(sections(lib.text(resp["id"])), resp["section"], f"{where} response {k + 1}")
        listed.append({k2: v for k2, v in (("id", e["id"]), ("title", e["title"]), ("author", e.get("author")),
                                           ("section", sec or None), ("label", resp.get("label"))) if v})
    lib._files[wid] = doc                                 # later works quote the new text, if they quote this one
    return (wid, doc, r["note"], listed, stale), len(r.get("notes", [])), len(listed)


def main(argv):
    check = "--check" in argv
    ids = [a for a in argv if not a.startswith("--")]
    if not ids and os.path.isdir(RESP):
        ids = sorted(f[:-5] for f in os.listdir(RESP) if f.endswith(".json"))
    lib = Library()
    faults, done = 0, []
    for rid in ids:
        try:
            out, n, m = build(lib, rid)
            done.append(out)
            if check and (out[4][0] != n or out[4][1] != out[3]):     # e.g. an importer rewrote the work
                raise ValueError(f"responses/{rid}.json: the library holds {out[4][0]} of its {n} notes or an older "
                                 "panel; run scripts/build-christian-responses.py")
            print(f"{rid}: {n} passage notes, {m} answering works{' (checked)' if check else ''}")
        except (ValueError, KeyError, OSError) as e:
            faults += 1
            print(f"FAULT {e}", file=sys.stderr)
    if faults:
        print("nothing written" if not check else f"{faults} fault(s)", file=sys.stderr)
        return 1
    if not check and done:                               # all or nothing
        for wid, doc, note, listed, _ in done:
            e = lib.by_id[wid]
            open(os.path.join(LIB, "html", e["html_url"]), "w", encoding="utf-8", newline="\n").write(doc)
            e["responseNote"] = note
            e["responses"] = listed
        open(os.path.join(LIB, "index.json"), "w", encoding="utf-8", newline="\n").write(
            json.dumps(lib.index, ensure_ascii=False, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

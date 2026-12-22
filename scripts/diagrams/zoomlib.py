"""Book zooms: level 2 of the book plan (David chose option C as the zoom, 2026-12-22).

One file a book in scripts/diagrams/zooms/<file>.py, where <file> is the BSB file's name (genesis, 1samuel, songofsolomon).
Each file sets BLURB (the browse page's line) and ZOOM = zoom(...). The build script loads every file in Bible order;
scripts/diagrams/zoom-check.py checks one book alone, without a build. The method is in docs/agents/biblepedia-diagrams.md
under "Book zooms".

A row is one of the book's own patterns; each block starts where the text's own words start it (the phrase is checked
in the BSB at that verse) and runs to the verse before the next block. Rows are drawn to scale in verses within the row;
the strip at the foot is the whole book. The renderer is _zoomSvg in assets/js/biblepedia-diagrams.js.
"""
import json, os, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ART = os.path.join(ROOT, "data", "biblepedia", "articles")
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "zooms")
def has(a): return bool(a) and os.path.exists(f"{ART}/{a}.json")
def _bn(t): return t.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"').lower()

BOOKS = {}   # file -> (name, article, shelf kind), in Bible order

def use(books):
    """books: (name, file, article, kind) for all 66, in Bible order, from the build script's bookshelf."""
    BOOKS.clear()
    BOOKS.update({f: (n, a, k) for n, f, a, k in books})

def books_from_build():
    """The same table read from the build script's text, for zoom-check.py (which runs without a build)."""
    src = open(os.path.join(ROOT, "scripts", "build-biblepedia-diagrams.py"), encoding="utf8").read()
    rows = re.findall(r'bk\("[^"]+", "([^"]+)", "([^"]+)", "([^"]+)", "([^"]+)"\)', src)
    assert len(rows) == 66, f"found {len(rows)} books in the build script's bookshelf"
    return [(n, f, a, k) for n, f, a, k in rows]

def _zoom_book(f):
    ch = json.load(open(os.path.join(ROOT, "data", "bible", "BSB", f + ".json"), encoding="utf8"))["chapters"]
    order = [(int(c), int(v)) for c in sorted(ch, key=int) for v in sorted(ch[c], key=int)]
    return ch, order, {cv: i for i, cv in enumerate(order)}

def zoom(f, name, a, k, title, caption, rows, cover=True, check="BSB", whole=False, **kw):
    """check: the version whose words the phrases are checked in (MSB keeps the psalm titles); whole: blocks are whole
    chapters (psalms), and a block's range is shown as chapter numbers."""
    assert f in BOOKS, f"{f}: not a BSB file name of the bookshelf"
    _, a0, k0 = BOOKS[f]
    assert k == k0, f"{f}: kind {k} is not the bookshelf's kind for this book ({k0})"
    assert a == a0, f"{f}: article {a} is not the bookshelf's article for this book ({a0})"
    ch, order, pos = _zoom_book(f)
    cw = ch if check == "BSB" else json.load(open(os.path.join(ROOT, "data", "bible", check, f + ".json"), encoding="utf8"))["chapters"]
    def at(r):
        c, v = map(int, r.split(":"))
        assert (c, v) in pos, f"{f}: there is no verse {r}"
        return pos[(c, v)]
    def has_phrase(r, p):
        if p is None: return    # a bracket about the Hebrew itself, which no English phrase can show
        c, v = r.split(":")
        assert c in cw and v in cw[c], f"{f}: there is no verse {r}"
        assert _bn(p) in _bn(cw[c][v]), f"{f} {r}: \"{p}\" is not in the {check}"
    def qn(t): return re.sub(r"\s+", " ", _bn(t).replace('"', "").replace("'", ""))
    def quotes(text, where):
        # every "quoted words" (ref, ref) must be in each of those verses of this book (pieces either side of "...");
        # a reference to another book ("Acts 3:22") inside the brackets is skipped
        for m in re.finditer(r'"([^"]+)"\s*\(([^)]*)\)', text):
            for r in re.findall(r"(?<![A-Za-z] )\b\d+:\d+", m.group(2)):
                c, v = r.split(":")
                assert c in cw and v in cw[c], f"{f}: there is no verse {r} ({where})"
                for piece in re.split(r"\.\.\.|\u2026", m.group(1)):
                    q = qn(piece).strip(" ,.;:!?")
                    assert not q or q in qn(cw[c][v]), f"{f} {r}: quote \"{q}\" in the {where} is not in the {check}"
    quotes(caption, "caption")
    out = []
    for row in rows:
        quotes(row["quote"], "row quote")
        bl = row["blocks"]
        for b in bl: has_phrase(b[1], b[2])
        starts = [at(b[1]) for b in bl]
        assert starts == sorted(starts) and len(set(starts)) == len(starts), f"{f}: blocks out of order in {row['label']}"
        end = at(row["end"])
        assert end >= starts[-1], f"{f}: {row['label']} ends before its last block starts"
        blocks = []
        for i, b in enumerate(bl):
            t = starts[i + 1] - 1 if i + 1 < len(bl) else end
            fr, to = order[starts[i]], order[t]
            r = f"{fr[0]}:{fr[1]}" + ("" if t == starts[i] else ("\u2013" + (str(to[1]) if to[0] == fr[0] else f"{to[0]}:{to[1]}")))
            if whole:   # whole psalms: a block starts at a verse 1 and ends at a chapter's last verse
                assert fr[1] == 1 and to[1] == len(ch[str(to[0])]), f"{f}: {b[0]} is not whole chapters"
                rr = r
                r = str(fr[0]) + ("" if to[0] == fr[0] else f"\u2013{to[0]}")
            blocks.append({"label": b[0], "r": r, "ref": name + " " + (rr if whole else r).replace("\u2013", "-"), "f": starts[i], "t": t,
                           **({"tone": b[3]} if len(b) > 3 and b[3] else {}), **({"title": b[4]} if len(b) > 4 else {})})
        for b in blocks:
            assert b.get("tone") in (None, "accent", "near", "story", "hope"), f"{f}: {b['label']}: tone {b.get('tone')} is not one of accent, near, story, hope"
        br = []
        for text, i, j, refs, phrase in row.get("brackets", []):
            assert 0 <= i <= j < len(blocks), f"{f}: bracket \"{text}\" in {row['label']} names blocks {i}-{j}, but the row has {len(blocks)}"
            if refs is None:    # the bracket's own blocks are its verses
                refs = " ".join(blocks[k]["ref"].split(" ", 1)[1] for k in range(i, j + 1))
            for r in refs.split(): has_phrase(r, phrase)
            br.append({"text": text, "i": i, "j": j, "refs": [name + " " + r for r in refs.split()]})
        see = []    # a line under the row pointing elsewhere in Scripture: (text, file, book, ref, phrase checked there)
        for text, sf, sn, sr, phrase in row.get("see", []):
            sc = json.load(open(os.path.join(ROOT, "data", "bible", "BSB", sf + ".json"), encoding="utf8"))["chapters"]
            c, v = sr.split("-")[0].split(":")
            assert _bn(phrase) in _bn(sc[c][v]), f"{f}: \"{phrase}\" is not in {sn} {sr}"
            see.append({"text": text, "ref": sn + " " + sr})
        out.append({"label": row["label"], "short": row["short"], "quote": row["quote"], "blocks": blocks,
                    **({"brackets": br} if br else {}), **({"see": see} if see else {}),
                    **({"bare": True} if row.get("bare") else {})})
    if cover:   # the rows together hold every verse of the book, in order
        assert out[0]["blocks"][0]["f"] == 0 and out[-1]["blocks"][-1]["t"] == len(order) - 1, f"{f}: rows do not cover the book"
        for p, q in zip(out, out[1:]): assert q["blocks"][0]["f"] == p["blocks"][-1]["t"] + 1, f"{f}: gap or overlap before {q['label']}"
    return {"id": "zoom-" + f, "kind": "zoom", "title": title, "caption": caption, "book": name, "a": a, "k": k, "v": len(order),
            "ch": [len(ch[c]) for c in sorted(ch, key=int)], "rows": out, **kw}

def load(f, folder=None):
    """Run one book's file (from scripts/diagrams/zooms/, or a drafts folder): returns (diagram, blurb)."""
    path = os.path.join(folder or DIR, f + ".py")
    ns = {"zoom": zoom, "has": has, "ROOT": ROOT, "json": json, "os": os, "re": re}
    exec(compile(open(path, encoding="utf8").read(), path, "exec"), ns)
    d = ns["ZOOM"]
    assert d["id"] == "zoom-" + f, f"{path}: the zoom inside is {d['id']}"
    assert isinstance(ns.get("BLURB"), str) and ns["BLURB"], f"{path}: no BLURB"
    return d, ns["BLURB"]

def files():
    """The books that have a zoom file, in Bible order."""
    return [f for f in BOOKS if os.path.exists(os.path.join(DIR, f + ".py"))]

# The layout, as _zoomSvg draws it (assets/js/biblepedia-diagrams.js): keep these numbers in step with it.
W, X0, X1 = 760, 176, 752
PW = X1 - X0

def layout(d):
    """What the drawing will cut or crowd: a list of warnings (empty when it draws cleanly)."""
    warn = []
    for r in d["rows"]:
        bl = r["blocks"]
        if len(r["label"]) * 6.6 > X0 - 6:   # 13px bold; "In the Spirit: wilderness" (25 letters) just fits
            warn.append(f"row label \"{r['label']}\" is too long for the left column ({len(r['label'])} letters; 25 at most)")
        lines = [""]   # the quote wraps at 29 letters under the row's name, as _zoomSvg's wrap() does
        for w in r["quote"].split(" "):
            if lines[-1] and len(lines[-1] + " " + w) > 29: lines.append(w)
            else: lines[-1] = (lines[-1] + " " + w) if lines[-1] else w
        if len(lines) > 4:
            warn.append(f"{r['label']}: the quote takes {len(lines)} lines under the row's name (4 at most): give one or two references, not a list")
        need = [max(len(b["label"]) * 6.6, 0 if r.get("bare") else len(b["r"]) * 5.3) + 12 for b in bl]
        n = sum(b["t"] - b["f"] + 1 for b in bl)
        ws = [PW * (b["t"] - b["f"] + 1) / n for b in bl]
        for _ in range(4):
            small = [w < need[i] for i, w in enumerate(ws)]
            fixed = sum(x for i, x in enumerate(need) if small[i])
            rest = sum(w for i, w in enumerate(ws) if not small[i])
            if not rest: break
            ws = [need[i] if small[i] else w * (PW - fixed) / rest for i, w in enumerate(ws)]
        if sum(ws) > PW + 1:
            warn.append(f"{r['label']}: the boxes need {sum(ws):.0f}px but the row has {PW}: shorten labels, or split the row")
        for i, b in enumerate(bl):   # _bdFit: a label keeps floor(room / px) letters, or is dropped under six
            w = ws[i] - 2
            if (w - 6) // 6 < len(b["label"]):
                warn.append(f"{r['label']}: \"{b['label']}\" is cut to {max(0, int((w - 6) // 6) - 1)} letters (box {w:.0f}px)")
            elif not r.get("bare") and (w - 4) // 5.4 < len(b["r"]):
                warn.append(f"{r['label']}: the range {b['r']} under \"{b['label']}\" is cut (box {w:.0f}px)")
        xs = [X0]
        for w in ws: xs.append(xs[-1] + w)
        spans = []
        for k in r.get("brackets", []):
            x1, x2 = xs[k["i"]] + 3, xs[k["j"] + 1] - 3
            tw = len(k["text"]) * 5.6
            lx = max(X0 + tw / 2, min(X1 - tw / 2, (x1 + x2) / 2))
            spans.append((lx - tw / 2, lx + tw / 2, k["text"]))
        spans.sort()
        for p, q in zip(spans, spans[1:]):
            if q[0] < p[1] + 6:
                warn.append(f"{r['label']}: bracket texts \"{p[2]}\" and \"{q[2]}\" run into each other")
        for k in r.get("see", []):
            if len(k["text"] + ": " + k["ref"]) * 5.0 + 10 > W - X0:   # 10.5px: about 4.9px a letter
                warn.append(f"{r['label']}: the see line \"{k['text']}\" is too long for one line")
        if len(r.get("see", [])) > 1:
            warn.append(f"{r['label']}: only one see line a row can be drawn")
    for r in d["rows"]:   # the whole-book strip: each row's short name over its share, as _bdFit(r.short, w - 4, 5.6) cuts it
        bl = r["blocks"]
        w = PW * (bl[-1]["t"] + 1 - bl[0]["f"]) / d["v"] - 4
        if 6 <= w // 5.6 < len(r["short"]):   # under six letters' room it is dropped, which is fine; a cut name ends in "..."
            warn.append(f"{r['label']}: the strip name \"{r['short']}\" is cut (share {w:.0f}px holds {int(w // 5.6)} letters)")
    return warn

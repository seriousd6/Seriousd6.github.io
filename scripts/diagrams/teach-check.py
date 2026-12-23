"""Check teaching-drawing files without a build: every quote against the BSB, every glyph and article, and a few layout limits.

    python -X utf8 scripts/diagrams/teach-check.py [--dir C:/path/to/drafts] all | name [name ...]

With --dir the files are read from that folder (helpers' drafts); without it, from scripts/diagrams/teaching/."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zoomlib, cardlib

cardlib.use(zoomlib.books_from_build())
args = sys.argv[1:]
folder = None
if args[:1] == ["--dir"]:
    folder, args = args[1], args[2:]
names = sorted(f[:-3] for f in os.listdir(folder or cardlib.DIR) if f.endswith(".py") and not f.startswith("_")) if args in ([], ["all"]) else args
bad = 0
for n in names:
    try:
        d, blurb, period, order = cardlib.load(n, folder)
    except Exception as e:                      # one bad file should not hide the others
        bad += 1
        print(f"FAIL {n}: {e}")
        continue
    warn = []
    if len(d["title"]) > 60: warn.append(f"title is {len(d['title'])} letters")
    if len(blurb) > 200: warn.append(f"blurb is {len(blurb)} letters")
    if d["kind"] == "cards":
        cs = [c for g in d["groups"] for c in g["cards"]]
        for c in cs:
            if len(c["title"]) > 44: warn.append(f"card title \"{c['title']}\" is {len(c['title'])} letters")
            if len(c.get("q", "")) > 200: warn.append(f"quote on \"{c['title']}\" is {len(c['q'])} letters")
            if len(c.get("lines", [])) > 4: warn.append(f"\"{c['title']}\" has {len(c['lines'])} lines")
        dots = sum(c["g"] == "dot" for c in cs)
        if dots > len(cs) // 2: warn.append(f"{dots} of {len(cs)} cards use the plain dot glyph")
        info = f"{len(cs)} cards in {len(d['groups'])} groups"
    else:
        info = d["kind"]
    if not d.get("articles"): warn.append("no articles: it will show only on the browse page")
    # quotes the checks could not test (no (Book c:v) after them, and not on a line with its own reference): read these by hand
    import re as _re
    texts = [d["caption"]] + [v["text"] for v in d.get("views", [])]
    if d["kind"] == "cards":
        for g in d["groups"]:
            texts.append(g.get("sub", ""))
            for c in g["cards"]:
                texts += [c.get("note", "")] + [l["t"] for l in c.get("lines", []) if not l.get("ref")]
    for t in texts:
        for m in _re.finditer(r'"([^"]+)"', t or ""):
            after = (t or "")[m.end():]
            if not _re.match(r"\s*\((?:[1-3] )?[A-Z][a-z]+(?: of [A-Z][a-z]+)? \d", after) and len(m.group(1).split()) >= 3:
                warn.append(f"unchecked quote: \"{m.group(1)}\"")
    print(f"ok   {n}  {info}  [{period}, {order}]" + "".join(f"\n     warn: {w}" for w in warn))
sys.exit(1 if bad else 0)

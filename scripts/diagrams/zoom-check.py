"""Check book zooms without a build: python -X utf8 scripts/diagrams/zoom-check.py exodus [leviticus ...]   (or: all)

For each book file in scripts/diagrams/zooms/ this runs the same checks the build does (every phrase in its verse, every
quoted "words" (ref) in a row's quote, rows covering the whole book in order, the kind and article the bookshelf gives),
then prints the rows as they will be drawn, and warns about anything the drawing would cut or crowd.
--dir PATH checks drafts kept outside the repo (the build only loads scripts/diagrams/zooms/).
Exit 0: all clean. Exit 1: a check failed or a warning is left (fix it, or say in the file why it stays).
"""
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zoomlib

zoomlib.use(zoomlib.books_from_build())
args = sys.argv[1:]
folder = None
if "--dir" in args:
    i = args.index("--dir"); folder = args[i + 1]; del args[i:i + 2]
args = args or ["all"]
if args == ["all"]:
    books = [f for f in zoomlib.BOOKS if os.path.exists(os.path.join(folder, f + ".py"))] if folder else zoomlib.files()
else:
    books = args
bad = 0
for f in books:
    try:
        d, blurb = zoomlib.load(f, folder)
    except Exception as e:
        bad += 1
        last = traceback.extract_tb(e.__traceback__)[-1]
        print(f"FAIL {f}: {e}" + ("" if isinstance(e, AssertionError) else f"  ({type(e).__name__}, line {last.lineno} of {os.path.basename(last.filename)})"))
        continue
    print(f"ok   {f}: {d['title']} ({len(d['ch'])} chapter{'s' if len(d['ch']) > 1 else ''}, {d['v']} verses, {len(d['rows'])} rows)")
    for r in d["rows"]:
        print(f"  {r['label']}  [{r['short']}]  {r['quote']}")
        print("    " + " | ".join(b["label"] + " " + b["r"] + (" (" + b["tone"] + ")" if b.get("tone") else "") for b in r["blocks"]))
        for k in r.get("brackets", []): print(f"    bracket {k['i']}-{k['j']}: {k['text']}  ({'; '.join(k['refs'])})")
        for k in r.get("see", []): print(f"    see: {k['text']}: {k['ref']}")
    if not any(zoomlib.has(a) for a in d.get("articles", [d["a"]])):
        print(f"  WARN none of the articles {d.get('articles')} exists"); bad += 1
    for w in zoomlib.layout(d):
        print("  WARN " + w); bad += 1
    print(f"  blurb: {blurb}")
sys.exit(1 if bad else 0)

"""Read a book of the BSB as plain text, for drafting a zoom.

  python -X utf8 scripts/diagrams/bsb.py exodus                 the whole book, a verse a line ("3:14 God said to Moses ...")
  python -X utf8 scripts/diagrams/bsb.py exodus 19-24           chapters 19 to 24
  python -X utf8 scripts/diagrams/bsb.py exodus 3:14            one verse (3:1-6: a run of verses)
  python -X utf8 scripts/diagrams/bsb.py exodus "/I am the LORD" every verse holding the phrase (case and curly quotes ignored)
  V=MSB python -X utf8 scripts/diagrams/bsb.py psalms 51:1      another version in data/bible/ (MSB keeps the psalm titles)
In Git Bash put MSYS_NO_PATHCONV=1 before a "/phrase" search, or the shell turns it into a path.
"""
import json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
f = sys.argv[1]
ch = json.load(open(os.path.join(ROOT, "data", "bible", os.environ.get("V", "BSB"), f + ".json"), encoding="utf8"))["chapters"]
def norm(t): return re.sub(r"[\u2018\u2019]", "'", re.sub(r"[\u201c\u201d]", '"', t)).lower()
def verses(cs): return [(c, v) for c in cs for v in sorted(ch[c], key=int)]
allc = sorted(ch, key=int)
for a in sys.argv[2:] or [""]:
    if a.startswith("/"):
        p = norm(a[1:])
        hits = [f"{c}:{v}" for c, v in verses(allc) if p in norm(ch[c][v])]
        print(f"{a[1:]!r}: {len(hits)} verses: " + " ".join(hits))
    elif ":" in a:   # 3:14, or a run of verses in one chapter, 3:1-6
        c, v = a.split(":"); lo, _, hi = v.partition("-")
        for n in range(int(lo), int(hi or lo) + 1): print(f"{c}:{n} {ch[c][str(n)]}")
    else:
        lo, _, hi = a.partition("-")
        cs = [c for c in allc if (not lo or int(c) >= int(lo)) and (not lo or int(c) <= int(hi or lo))]
        for c, v in verses(cs): print(f"{c}:{v} {ch[c][v]}")

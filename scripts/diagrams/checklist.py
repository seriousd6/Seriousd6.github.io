"""Rewrite the table in docs/agents/biblepedia-diagrams-checklist.md from the diagram catalog and git history.

Run after building diagrams, before committing:  python -X utf8 scripts/diagrams/checklist.py
"Built in" is the commit that first added the diagram's JSON; a diagram not yet committed shows "this push".
Everything from the first "## " heading down (Open, Parked, ...) is kept as it is: edit that part by hand.
"""
import json, os, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DOC = os.path.join(ROOT, "docs", "agents", "biblepedia-diagrams-checklist.md")
cat = json.load(open(os.path.join(ROOT, "data", "biblepedia", "diagrams", "index.json"), encoding="utf8"))["catalog"]
EARLY = None  # commits before this session's first push were B - Biblepedia's
rows = []
for c in cat:
    log = subprocess.run(["git", "log", "--diff-filter=A", "--format=%h %an %ad", "--date=short", "--",
                          f"data/biblepedia/diagrams/{c['id']}.json"], cwd=ROOT, capture_output=True, text=True).stdout.split("\n")
    first = [l for l in log if l.strip()]
    h = first[-1].split()[0] if first else "this push"
    ans = ", ".join(a[0] for a in c.get("answers", [])) or ""
    rows.append(f"| {c['section']} | {c['title']} | `{c['id']}` | {c['kind']} | {ans} | {h} |")
head = """# Biblepedia diagrams: checklist

Every diagram on the browse page (Biblepedia > Diagrams; the Section column is its browse section). Lane guide: [biblepedia-diagrams.md](biblepedia-diagrams.md). The table is written by
`scripts/diagrams/checklist.py`; run it with every push. Held by: the Biblepedia diagrams session (all of them, since
2026-12-21, called B - Visuals by other sessions; the first 23 were built by B - Biblepedia). "Built in" is the commit that
first added the diagram; later fixes are in git log. "Answers pages" are the /answers/ pages it is drawn on (its `answers`
list); the others open only in Biblepedia articles and the browse page. Live = on master; the box follows when B - Mgr refreshes.

| Section | Diagram | Id | Kind | Answers pages | Built in |
|---|---|---|---|---|---|
"""
old = open(DOC, encoding="utf8").read() if os.path.exists(DOC) else ""
_cut = old.find("\n## ")                     # every section after the table ("Open...", "Parked", ...) is kept as written
tail = old[_cut + 1:] if _cut >= 0 else "## Parked\n\n## Picked, not built\n"
open(DOC, "w", encoding="utf8", newline="\n").write(head + "\n".join(rows) + "\n\n" + tail)
print(len(rows), "diagrams in", os.path.relpath(DOC, ROOT))

"""Merge the checked people-name splits into data/biblepedia/people-split.json (docs/agents/people-split-guide.md).

    python -X utf8 scripts/people/build-split.py IN_DIR OUT_DIR

Runs check-split.py's checks first and stops if any file fails. The result is keyed by the article that carries the
Nave heading: {id: {people: [{key, label, article, verses}], not_people, unsure, disputed}}. The people-network
build (scripts/build-biblepedia-diagrams.py, section 69) reads it.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
spec = importlib.util.spec_from_file_location("check_split", os.path.join(os.path.dirname(os.path.abspath(__file__)), "check-split.py"))
cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)

ind, outd = sys.argv[1], sys.argv[2]
merged, bad = {}, []
for f in sorted(os.listdir(outd)):
    if not f.endswith(".json"): continue
    n = f[:-5]
    inp = json.load(open(os.path.join(ind, f), encoding="utf8"))
    out = json.load(open(os.path.join(outd, f), encoding="utf8"))
    errs, _ = cs.check(inp, out)
    if errs: bad.append(n); continue
    merged[n] = {k: out.get(k, []) for k in ("people", "not_people", "unsure", "disputed")}
if bad:
    print("not merged, failing checks:", " ".join(bad)); sys.exit(1)

# People the split files cannot join themselves, checked by hand (B - Visuals): an article under another name, or one
# person split under two headings. key -> article id, or "=" + the key they are.
ALSO = {
    "azariah-abednego": "abednego",                    # Daniel 1:6-7
    "daniel-son-of-david": "chileab",                  # 1 Chronicles 3:1 and 2 Samuel 3:3
    "jehoahaz-king-of-judah": "=ahaziah-king-of-judah",       # 2 Chronicles 21:17 and 22:1
    "azariah-ahaziah-king-of-judah": "=ahaziah-king-of-judah",  # 2 Chronicles 22:6
    "simeon-peter": "peter",                            # Acts 15:14
}
ARTICLES = {f[:-5] for f in os.listdir("data/biblepedia/articles")}
keys = {p["key"]: p for v in merged.values() for p in v["people"]}
for k, t in ALSO.items():
    if k not in keys: print(f"ALSO: no person {k}"); sys.exit(1)
    if t.startswith("="):
        if t[1:] not in keys: print(f"ALSO: no person {t[1:]}"); sys.exit(1)
    elif t not in ARTICLES: print(f"ALSO: no article {t}"); sys.exit(1)
    elif keys[k].get("article") is None: keys[k]["article"] = t
for v in merged.values():                               # node: the article, or the person's own key, or the person they are
    for p in v["people"]:
        t = ALSO.get(p["key"], "")
        q = keys[t[1:]] if t.startswith("=") else p
        p["node"] = q.get("article") or q["key"]
doc = {"_about": "People who share a name, split person by person from Nave's Topical Bible headings, with Easton's and "
                 "Smith's dictionaries; see docs/agents/people-split-guide.md.", "names": merged}
path = "data/biblepedia/people-split.json"
json.dump(doc, open(path, "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(f"{len(merged)} names, {sum(len(v['people']) for v in merged.values())} people -> {path}")

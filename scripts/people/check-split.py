"""Check the people-name split files against their inputs (docs/agents/people-split-guide.md).

    python -X utf8 scripts/people/check-split.py IN_DIR OUT_DIR [--names]

IN_DIR holds the input files, one a name: {id, verses: [{ref, text}], other_articles: [{id}]}.
OUT_DIR holds the splits, one a name: {id, people: [{key, label, article, verses}], not_people, unsure, shared, disputed}.
Exit code 1 if any file breaks a rule. With --names, also list the verses whose text lacks the person's name.
"""
import json, os, re, sys

KEY = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ARTICLES = {f[:-5] for f in os.listdir("data/biblepedia/articles") if f.endswith(".json")}


def check(inp, out):
    errs, notes = [], []
    want = [v["ref"] for v in inp["verses"]]
    text = {v["ref"]: v.get("text") or "" for v in inp["verses"]}
    placed = []
    keys = set()
    arts_used = set()
    for p in out.get("people", []):
        k = p.get("key", "")
        if not KEY.match(k): errs.append(f"bad key {k!r}")
        if k in keys: errs.append(f"key twice: {k}")
        keys.add(k)
        if not p.get("label"): errs.append(f"{k}: no label")
        if len(p.get("label") or "") > 40: errs.append(f"{k}: label over 40 characters")
        a = p.get("article")
        if a is not None and a not in ARTICLES: errs.append(f"{k}: article {a!r} does not exist")
        if a is not None and a in arts_used: errs.append(f"{k}: article {a!r} given to two people (it is one person's)")
        arts_used.add(a)
        if not p.get("verses"): errs.append(f"{k}: no verses")
        placed += [(r, k) for r in p.get("verses", [])]
    placed += [(x.get("ref"), "not_people") for x in out.get("not_people", [])]
    placed += [(x.get("ref"), "unsure") for x in out.get("unsure", [])]
    for x in out.get("shared", []):                      # a verse that names two of the name (Acts 1:13: both Jameses)
        ks = x.get("keys", [])
        if len(ks) < 2 or any(k not in keys for k in ks): errs.append(f"shared {x.get('ref')}: needs two or more known keys")
        if not x.get("why"): errs.append(f"shared {x.get('ref')}: no 'why'")
        placed.append((x.get("ref"), ks[0] if ks else "shared"))
    for x in out.get("not_people", []):
        if not x.get("what"): errs.append(f"not_people {x.get('ref')}: no 'what'")
    for x in out.get("unsure", []):
        if not x.get("why"): errs.append(f"unsure {x.get('ref')}: no 'why'")
    for d in out.get("disputed", []):
        for k in d.get("keys", []):
            if k not in keys: errs.append(f"disputed names unknown key {k}")
    # every input reference exactly once (a reference Nave lists twice may be placed twice)
    from collections import Counter
    cw, cp = Counter(want), Counter(r for r, _ in placed)
    for r in cw:
        if cp[r] < cw[r]: errs.append(f"not placed: {r}")
        if cp[r] > cw[r]: errs.append(f"placed {cp[r]} times: {r}")
    for r in cp:
        if r not in cw: errs.append(f"not in the input: {r}")
    # where the name is missing from the text (a reader's look, not an error)
    stem = inp["term"].split(" (")[0].split()[0].lower()
    for r, k in placed:
        if k in ("not_people", "unsure"): continue
        t = text.get(r, "").lower()
        if stem[:4] not in t: notes.append(f"{k}: {r}: no '{stem}' in the text")
    return errs, notes


def main():
    ind, outd = sys.argv[1], sys.argv[2]
    show = "--names" in sys.argv
    bad = 0
    names = sorted(f[:-5] for f in os.listdir(ind) if f.endswith(".json"))
    done = [n for n in names if os.path.exists(os.path.join(outd, n + ".json"))]
    for n in done:
        inp = json.load(open(os.path.join(ind, n + ".json"), encoding="utf8"))
        try:
            out = json.load(open(os.path.join(outd, n + ".json"), encoding="utf8"))
        except Exception as e:
            print(f"FAIL {n}: not JSON ({e})"); bad += 1; continue
        errs, notes = check(inp, out)
        ppl = len(out.get("people", []))
        if errs:
            bad += 1
            print(f"FAIL {n}: " + "; ".join(errs[:8]) + (f" (+{len(errs) - 8})" if len(errs) > 8 else ""))
        else:
            print(f"ok   {n}: {ppl} people, {len(out.get('not_people', []))} not people, {len(out.get('unsure', []))} unsure, {len(notes)} without the name")
        if show:
            for x in notes: print("       " + x)
    print(f"{len(done)} of {len(names)} names split; {bad} failing")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()

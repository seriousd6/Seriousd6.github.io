"""Check the Library's reading paths and work out how long each reading takes.

    python scripts/update-library-paths.py            fill `minutes` in data/library/paths.json
    python scripts/update-library-paths.py --check    fail if a link is wrong or minutes are stale

data/library/paths.json feeds /library/ (subject cards) and /library/subjects/<id>/. A work's
`section` is 0-based, as in /library/read/<id>/?section=N. A re-imported work can change its
section numbers, so `heading` keeps the linked section's own heading: when the two no longer
agree, --check fails and the path must be looked at again.
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "data", "library")
PATHS = os.path.join(LIB, "paths.json")
WPM = 230


def words(fragment):
    fragment = re.sub(r"<aside\b.*?</aside>", " ", fragment, flags=re.S)
    return len(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def sections(entry):
    """[(heading, words)] of a work, in the order the reader numbers them."""
    if entry.get("html_url"):
        text = open(os.path.join(LIB, "html", entry["html_url"]), encoding="utf-8").read()
        out = []
        for part in re.split(r"(?=<section\b)", text)[1:]:
            h = re.search(r"<h[1-6]\b[^>]*>(.*?)</h[1-6]>", part, re.S)
            out.append((html.unescape(re.sub(r"<[^>]+>", "", h.group(1))) if h else "", words(part)))
        return [(" ".join(h.split()), n) for h, n in out]
    doc = json.load(open(os.path.join(LIB, "docs", entry["id"] + ".json"), encoding="utf-8"))
    return [(" ".join((s.get("heading") or "").split()), words(s.get("html") or json.dumps(s)))
            for s in doc["sections"]]


def main():
    check = "--check" in sys.argv
    index = {e["id"]: e for e in json.load(open(os.path.join(LIB, "index.json"), encoding="utf-8"))}
    data = json.load(open(PATHS, encoding="utf-8"))
    before, bad, cache = json.dumps(data), [], {}
    for sub in data["subjects"]:
        if not (sub.get("title") and sub.get("intro") and 4 <= len(sub["works"]) <= 10):
            bad.append(f"{sub['id']}: needs a title, an intro and four to ten works")
        for w in sub["works"]:
            where = f"{sub['id']} / {w['id']}"
            entry = index.get(w["id"])
            if not entry:
                bad.append(f"{where}: not in the catalog"); continue
            if entry.get("textType") == "overview":
                bad.append(f"{where}: a summary, not the work itself")
            if not w.get("why"):
                bad.append(f"{where}: no reason given")
            secs = cache.setdefault(w["id"], sections(entry))
            if "section" in w:
                if not 0 <= w["section"] < len(secs):
                    bad.append(f"{where}: no section {w['section']}"); continue
                if not w.get("part"):
                    bad.append(f"{where}: a linked section needs a `part` name")
                heading, n = secs[w["section"]]
                if w.setdefault("heading", heading) != heading:
                    bad.append(f"{where}: section {w['section']} is now \"{heading}\", not \"{w['heading']}\"")
            else:
                n = sum(k for _, k in secs)
            w["minutes"] = max(1, round(n / WPM))
    if bad:
        print("\n".join(bad)); sys.exit(1)
    if check:
        if json.dumps(data) != before:
            print("data/library/paths.json is stale: run scripts/update-library-paths.py"); sys.exit(1)
    else:
        with open(PATHS, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    print(f"{len(data['subjects'])} reading paths, {sum(len(s['works']) for s in data['subjects'])} readings: ok")


if __name__ == "__main__":
    main()

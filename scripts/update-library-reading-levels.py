"""Give every library entry a reading level and a language note, for the reader's badge.

    python -I scripts/update-library-reading-levels.py [--check]

Measured on the file the reader serves (html_url, else docs/<id>.json), notes left out:
- readingGrade: Flesch–Kincaid grade, rounded.
- readingLevel: "Easier" (grade 8 or below), "Moderate" (9–12), "Demanding" (13 or above). Old
  prose reads harder than its grade suggests, so heavy archaic language moves a work up a level.
- language: "Modern English", "Older English", "Archaic English (thee, thou, -eth)" or
  "16th-century spelling".
Works under 500 words get no badge. Uses scripts/audit-library.py's measures.
"""
import importlib.util
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "data", "library")
sys.argv_saved = sys.argv
sys.argv = [sys.argv[0], LIB, "-", os.path.join(ROOT, "scratchpad", "_unused")]
_spec = importlib.util.spec_from_file_location("audit", os.path.join(ROOT, "scripts", "audit-library.py"))
audit = importlib.util.module_from_spec(_spec)
_src = open(os.path.join(ROOT, "scripts", "audit-library.py"), encoding="utf-8").read()
exec(compile(_src.replace("\nmain()\n", "\n"), "audit-library.py", "exec"), audit.__dict__)
sys.argv = sys.argv_saved

EARLY_MODERN = re.compile(r"\b(euery|haue|vnto|vpon|bene|doe|iudge\w*|reuel\w*|giue\w*|liue\w*|"
                          r"loue\w*|selfe|onely|beleeue\w*|vs|wyth|whiche|sayde|hys|thys|bycause)\b", re.I)


def served_path(e):
    if e.get("html_url"):
        return os.path.join(LIB, "html", e["html_url"])
    return os.path.join(LIB, "docs", f"{e['id']}.json")


def level_for(e):
    p = served_path(e)
    if not os.path.exists(p):
        return None
    raw = open(p, encoding="utf-8").read()
    tmp = os.path.join(ROOT, "scratchpad", "_level.html")
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    if p.endswith(".json"):
        doc = json.loads(raw)
        raw = "".join(f"<section>{s.get('html', '')}</section>" for s in doc.get("sections", []))
    raw = re.sub(r'<aside class="lib-fn">.*?</aside>|<span class="lib-refs">.*?</span>', "", raw, flags=re.S)
    open(tmp, "w", encoding="utf-8").write(raw)
    m = audit.measure(tmp)
    if m["words"] < 500:
        return None
    grade = round(m["fk_grade"])
    arch = m["archaic_per_k"]
    em = 1000 * len(EARLY_MODERN.findall(re.sub(r"<[^>]+>", " ", raw))) / max(1, m["words"])
    step = 0 if grade <= 8 else 1 if grade <= 12 else 2
    if arch >= 25 or em >= 5:
        step = min(2, step + 1)
    lang = ("16th-century spelling" if em >= 5 else
            "Archaic English (thee, thou, -eth)" if arch >= 25 else
            "Older English" if arch >= 5 else "Modern English")
    return {"readingGrade": grade, "readingLevel": ["Easier", "Moderate", "Demanding"][step],
            "language": lang}


def main(check):
    p = os.path.join(LIB, "index.json")
    raw = open(p, encoding="utf-8").read()
    idx = json.loads(raw)
    counts = {}
    for e in idx:
        lv = level_for(e)
        for k in ("readingGrade", "readingLevel", "language"):
            e.pop(k, None)
        if lv:
            e.update(lv)
            counts[lv["readingLevel"]] = counts.get(lv["readingLevel"], 0) + 1
    print(f"{sum(counts.values())} of {len(idx)} entries levelled: {counts}")
    out = json.dumps(idx, ensure_ascii=False, indent=2) + "\n"
    if not check and out != raw:
        open(p, "w", encoding="utf-8", newline="\n").write(out)


if __name__ == "__main__":
    main("--check" in sys.argv)

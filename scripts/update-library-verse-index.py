"""Rebuild data/library/verse-index/ entries for the works rebuilt by import-library-texts.py,
and give every confessional entry the fields the Bible reader's Confessions tab reads.

    python -I scripts/update-library-verse-index.py

Each entry is {doc, slug, ref, text, section, heading, idx}:
- doc/ref/text: as before ("WCF 3.I", the start of the passage citing the verse);
- section/heading: what library.js renderModalConfessions shows (it read these two fields,
  which the old entries did not have, so the tab showed "WCF undefined");
- idx: the section's position, for the reader's ?section= deep link.
A range ("Psalm 73:24-28") is indexed at its first verse, as the existing index does.
"""
import json
import os
import re
import html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "data", "library")
VIDX = os.path.join(LIB, "verse-index")
REBUILT = ["westminster-confession", "westminster-larger-catechism", "london-baptist-confession",
           "canons-of-dort", "belgic-confession", "39-articles", "augsburg-confession",
           "smalcald-articles", "dordrecht-confession", "schleitheim-confession",
           "methodist-articles-of-religion", "new-hampshire-confession"]


def plain(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def book_lookup():
    books = json.load(open(os.path.join(ROOT, "data", "bible", "books.json"), encoding="utf-8"))
    look = {}
    for b in books:
        for k in [b["name"], b["id"], *b.get("abbrevs", [])]:
            look[k.lower()] = b["id"]; look[k.lower().replace(" ", "")] = b["id"]
    look["psalm"] = look.get("psalms", "psalms")
    look["song of songs"] = look.get("song of solomon", look.get("songofsolomon"))
    return look


def locate(look, data_ref):
    m = re.match(r"^(.+?)\s+(\d+):(\d+)", data_ref.replace("–", "-"))
    if not m:
        return None
    b = look.get(m.group(1).lower()) or look.get(m.group(1).lower().replace(" ", ""))
    return (b, m.group(2), m.group(3)) if b else None


def entries_for(slug, abbrev, look):
    doc = json.load(open(os.path.join(LIB, "docs", f"{slug}.json"), encoding="utf-8"))
    out = []
    for i, s in enumerate(doc["sections"]):
        blocks = re.findall(r'<div class="lib-article">.*?</div></div>|<div class="lib-qa".*?</div>'
                            r'|<p\b.*?</p>', s["html"], re.S)
        for b in blocks:
            refs = re.findall(r'data-ref="([^"]+)"', b)
            if not refs:
                continue
            text = plain(re.sub(r'<span class="lib-refs">.*?</span>|<sup>.*?</sup>'
                                r'|<div class="lib-article__num">.*?</div>|<span class="lib-qa__num">.*?</span>',
                                "", b, flags=re.S))
            if text.startswith("Scripture references added") or text.startswith("("):
                text = plain(re.sub(r"<[^>]+>", " ", s["html"]))[len(s["heading"]):].strip()
            for r in refs:
                loc = locate(look, r)
                if loc:
                    out.append((loc, {"doc": abbrev, "slug": slug, "ref": f"{abbrev} {s['ref']}",
                                      "text": text[:200], "section": s["ref"],
                                      "heading": s["heading"], "idx": i}))
    return out


def section_for(slug, token, cache):
    """Resolve an old entry's "HC 11" / "WCF 3.I" / "Belg art7" to (ref, heading, idx)."""
    if slug not in cache:
        p = os.path.join(LIB, "docs", f"{slug}.json")
        cache[slug] = json.load(open(p, encoding="utf-8"))["sections"] if os.path.exists(p) else []
    secs = cache[slug]
    m = re.search(r"(\d+)", token or "")
    if not m or not secs:
        return None
    n = m.group(1)
    for i, s in enumerate(secs):
        if s.get("ref") == n or re.match(rf"^Q{n}\.", s.get("heading", "")):
            return n, s["heading"], i
    i = int(n) - 1
    return (n, secs[i]["heading"], i) if 0 <= i < len(secs) else None


def main():
    look = book_lookup()
    index = {e["id"]: e for e in json.load(open(os.path.join(LIB, "index.json"), encoding="utf-8"))}
    new = []
    for slug in REBUILT:
        new += entries_for(slug, index[slug]["abbrev"], look)
    files = {f[:-5]: json.load(open(os.path.join(VIDX, f), encoding="utf-8"))
             for f in os.listdir(VIDX) if f.endswith(".json")}
    removed = added = patched = 0
    cache = {}
    for book, data in files.items():
        for ch in data.values():
            for v, es in ch.items():
                keep = []
                for e in es:
                    if e.get("slug") in REBUILT:
                        removed += 1; continue
                    if "section" not in e and e.get("ref"):
                        found = section_for(e["slug"], e["ref"].split(" ", 1)[-1], cache)
                        if found:
                            e["section"], e["heading"], e["idx"] = found; patched += 1
                    keep.append(e)
                ch[v] = keep
    for (book, c, v), e in new:
        data = files.setdefault(book, {})
        lst = data.setdefault(c, {}).setdefault(v, [])
        if not any(x.get("slug") == e["slug"] and x.get("ref") == e["ref"] for x in lst):
            lst.append(e); added += 1
    for book, data in files.items():
        for c in list(data):
            for v in list(data[c]):
                if not data[c][v]:
                    del data[c][v]
            if not data[c]:
                del data[c]
        with open(os.path.join(VIDX, f"{book}.json"), "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(data, ensure_ascii=False) + "\n")
    print(f"removed {removed} old entries of the rebuilt works, added {added}, "
          f"gave {patched} other entries section/heading/idx")
    refresh_manifest()


def refresh_manifest():
    """Keep the offline manifest's Library group listing every library data file it should
    (new verse-index files included), with its count and bytes recomputed. The manifest's own
    generator was lost with the working/ tree; this touches only the Library group."""
    path = os.path.join(ROOT, "data", "offline-manifest.json")
    man = json.load(open(path, encoding="utf-8"))
    g = next(x for x in man["groups"] if x["id"] == "library")
    files = set(g["files"])
    for sub in ("docs", "html", "verse-index"):
        for f in os.listdir(os.path.join(LIB, sub)):
            files.add(f"data/library/{sub}/{f}")
    files.add("data/library/index.json")
    files = sorted(f for f in files if os.path.exists(os.path.join(ROOT, f)))
    g["files"], g["count"] = files, len(files)
    g["bytes"] = sum(os.path.getsize(os.path.join(ROOT, f)) for f in files)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(man, ensure_ascii=False, separators=(",", ":")))  # compact, as stored
    print(f"offline manifest: library group {g['count']} files, {g['bytes']:,} bytes")


if __name__ == "__main__":
    main()

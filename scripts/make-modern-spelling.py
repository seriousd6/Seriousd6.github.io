"""Make modern-spelling copies of the library's 16th-century texts, beside the originals.

    python -I scripts/make-modern-spelling.py [--check] [--show N]

For each work in WORKS, html/<id>-modern.html is written with the spelling regularised and the
original left untouched; index.json gains an entry "<title> (modern spelling)" with
textType "modern-spelling" and `modernOf`, and the original gains `modernVersion`, so the reader
can switch between them. Words, punctuation and order are never changed — only spellings.

A word is changed only when one of a few period spelling rules (u/v and i/j exchange, a final
-e, -ee- for -ie-, y for i, a doubled consonant, -cke) turns it into a word the library's own
post-1700 texts use far more often than the original form; otherwise it is left as printed.
--show N prints the N commonest changes for review.
"""
import collections
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "data", "library")
WORKS = ["tyndale-obedience", "cranmer-defence", "bullinger-decades", "book-of-common-prayer"]


def plain(h):
    return html.unescape(re.sub(r"<[^>]+>", " ", h))


def modern_vocab(idx):
    c = collections.Counter()
    for e in idx:
        if (e.get("year") or 0) < 1700 or e.get("textType") == "modern-spelling":
            continue
        p = (os.path.join(LIB, "html", e["html_url"]) if e.get("html_url")
             else os.path.join(LIB, "docs", f"{e['id']}.json"))
        if os.path.exists(p):
            c.update(w.lower() for w in re.findall(r"[A-Za-z]+", plain(open(p, encoding="utf-8").read())))
    return c


def kjv_vocab():
    """Every word of the site's KJV (1769 standard spelling): the test of 'a real word'."""
    words = set()
    d = os.path.join(ROOT, "data", "bible", "KJV")
    for f in os.listdir(d):
        if f.endswith(".json") and f != "books.json":
            doc = json.load(open(os.path.join(d, f), encoding="utf-8"))
            for ch in doc.get("chapters", {}).values():
                for v in ch.values():
                    words.update(w.lower() for w in re.findall(r"[A-Za-z]+", v))
    return words


# Middle English forms whose nearest modern spelling is a different word than the rules find,
# decided by reading them in context ("herde" is "heard" in these texts, not "herd").
OVERRIDE = {"herde": "heard", "sone": "soon", "gode": "good", "cyte": "city", "profe": "proof",
            "comme": "come", "wylle": "will", "sease": "cease", "dere": "dear", "dewe": "due",
            "tipe": "type", "fede": "feed", "lede": "lead", "wete": "wit", "rede": "read",
            "lese": "lose", "lyte": "little", "wylde": "wild", "deree": "degree", "bede": "bede",
            "mee": "me", "bee": "be", "shee": "she", "hee": "he", "wee": "we", "doe": "do",
            "goe": "go", "yer": "ere", "yee": "ye", "loe": "lo", "soe": "so"}


def variants(w):
    """Spellings one or two period rules away from w (lower case)."""
    out = set()

    def step(x):
        r = set()
        for i, ch in enumerate(x):                 # u <-> v anywhere
            if ch == "u":
                r.add(x[:i] + "v" + x[i + 1:])
            elif ch == "v":
                r.add(x[:i] + "u" + x[i + 1:])
        if x.startswith("i") and len(x) > 2 and x[1] in "aeiou":
            r.add("j" + x[1:])                       # iudge -> judge
        if x.endswith("e") and len(x) > 2:
            r.add(x[:-1])                            # selfe -> self, doe -> do
        if x.endswith("ie"):
            r.add(x[:-2] + "y")                      # onlie -> only
        r.add(x.replace("ee", "ie"))                 # beleeue -> believe (with u->v)
        r.add(x.replace("y", "i"))                   # hym -> him
        if x.endswith("cke"):
            r.add(x[:-3] + "c"); r.add(x[:-3] + "ck")
        r |= {re.sub(r"([bcdfgklmnprst])\1$", r"\1", x)}      # sinn -> sin (after -e)
        r |= {x[:-1] + "l"} if x.endswith("l") and not x.endswith("ll") else set()   # shal -> shall
        return r - {x}
    first = step(w) - {w}
    second = set()
    for x in first:
        second |= step(x)
    return first, second - first - {w}


# Archaic forms that are real words, kept as printed ("thee" is not a misspelling of "the").
KEEP = {"thee", "thou", "thy", "thine", "ye", "hath", "doth", "dost", "hast", "art", "shalt",
        "wilt", "saith", "unto", "wherefore", "whence", "thither", "hither", "verily", "ere",
        "betwixt", "amongst", "whilst", "spake", "brethren", "gape", "stripe", "haste", "bade",
        "lade", "ware", "mete", "sate"}


ROMAN_OR_ABBREV = re.compile(r"^[ivxlcdm]+$|^[a-z]{1,2}$")


def modernise_word(w, vocab, cache, kjv):
    lw = w.lower()
    if lw in cache:
        best = cache[lw]
    elif lw in OVERRIDE:
        best = cache[lw] = OVERRIDE[lw]
    else:
        orig = vocab[lw]
        best = None
        # A real word (in the KJV, or common in the modern texts), an archaic form, a numeral or a
        # one- or two-letter token stays as printed — except the plain u/v and i/j ones below.
        two_letter_ok = lw in {"vs", "vp", "yt", "yf", "ys"}
        if (lw not in KEEP and lw not in kjv and orig < 20
                and (not ROMAN_OR_ABBREV.match(lw) or two_letter_ok)):
            for tier in variants(lw):            # one rule away first, then two
                # a replacement is a KJV word, or a common word of four letters or more, and at
                # least three letters long ("ite" is not "it"); KJV words win ties ("deck", not "dec")
                cands = sorted(((v in kjv, vocab[v], v) for v in tier
                                if (len(v) >= 3 or len(lw) <= 2)
                                and (v in kjv or (vocab[v] >= 30 and len(v) >= 4))), reverse=True)
                if cands and cands[0][1] >= 5 * max(orig, 1):
                    best = cands[0][2]
                    break
        cache[lw] = best
    if not best:
        return w
    if w.isupper() and len(w) > 1:
        return best.upper()
    if w[0].isupper():
        return best[0].upper() + best[1:]
    return best


def modernise_html(h, vocab, cache, changes, kjv):
    parts = re.split(r"(<[^>]+>)", h)
    for i in range(0, len(parts), 2):
        def rep(m):
            new = modernise_word(m.group(0), vocab, cache, kjv)
            if new != m.group(0):
                changes[(m.group(0).lower(), new.lower())] += 1
            return new
        parts[i] = re.sub(r"[A-Za-z]+", rep, parts[i])
    return "".join(parts)


def main(check, show):
    p = os.path.join(LIB, "index.json")
    idx = json.loads(open(p, encoding="utf-8").read())
    by = {e["id"]: e for e in idx}
    vocab = modern_vocab(idx)
    kjv = kjv_vocab()
    cache = {}
    for wid in WORKS:
        e = by[wid]
        src = open(os.path.join(LIB, "html", e["html_url"]), encoding="utf-8").read()
        changes = collections.Counter()
        out = modernise_html(src, vocab, cache, changes, kjv)
        n_words = len(re.findall(r"[A-Za-z]+", plain(src)))
        print(f"{wid}: {sum(changes.values()):,} of {n_words:,} words respelled "
              f"({len(changes)} distinct)")
        if show:
            print("   " + ", ".join(f"{a}>{b} ({n})" for (a, b), n in changes.most_common(show)))
        if check:
            continue
        mid = f"{wid}-modern"
        open(os.path.join(LIB, "html", f"{mid}.html"), "w", encoding="utf-8", newline="\n").write(out)
        entry = {k: v for k, v in e.items() if k not in ("modernVersion",)}
        entry.update(id=mid, title=f"{e['title']} (modern spelling)", html_url=f"{mid}.html",
                     abbrev=(e.get("abbrev") or wid[:4]) + "M", textType="modern-spelling",
                     modernOf=wid,
                     desc=(e.get("desc") or "") + " Spelling regularised by script; the words "
                     "are the original's.")
        entry.pop("readingGrade", None); entry.pop("readingLevel", None); entry.pop("language", None)
        e["modernVersion"] = mid
        if mid in by:
            idx[[x["id"] for x in idx].index(mid)] = entry
        else:
            idx.insert([x["id"] for x in idx].index(wid) + 1, entry)
            by[mid] = entry
    if not check:
        open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(idx, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    a = sys.argv
    main("--check" in a, int(a[a.index("--show") + 1]) if "--show" in a else 0)

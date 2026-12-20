"""Correct OCR letter confusions in the built shards of the OCR encyclopedias (NSH, JE, ERE).

Library plan §5, wave 5, "proofread the worst pages", phase A (2026-12-20). Run after every
`import-encyclopedias.py build` of these works (for the ERE, after link-ere-scripture.py).

A word is changed only when all of these hold:
  - it is unknown: not in the Catholic Encyclopedia's vocabulary (proofread Wikisource text of the
    same age and field) and seen fewer than 3 times in the work;
  - it is all lowercase and six letters or more (proper names and capitals are left alone);
    or it is a systematic misreading seen 3 times or more whose correction is at least 20 times
    as common ("tlie" the, "liis" his, "froin" from), with its capitalised form ("Tlie");
  - one known OCR confusion (CONF: "li" for "h", "ii" for "ü", "rn" for "m" ...) turns it into
    exactly one dictionary word that occurs at least 20 times, in lowercase, in the work;
  - the words either side are known (not inside Greek or Hebrew read as letters; not asked of
    the systematic misreadings), and it is not the second half of a word broken over the line.
Sampled by hand on 2026-12-20: about 97% of changes right ("jiroposed" proposed, "lieroes"
heroes, "obedierice" obedience).

usage: fix-encyclopedia-ocr.py CODE... [--write]
Every change is logged in docs/plans/encyclopedia-ocr-fixes.tsv (work, article, old, new). To undo
a bad correction, add the old word to SKIP and rebuild the work. A second run changes nothing.
"""
import collections
import gzip
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data", "encyclopedia")
LOG = os.path.join(ROOT, "docs", "plans", "encyclopedia-ocr-fixes.tsv")
SKIP = {"liated",                    # "af-liated": the first half lost
        "trailing", "clogs", "anion", "fein", "clone", "inania", "earried",   # real words, or the wrong guess
        "ilie", "Ilie", "deni", "nient", "ilin", "Ilin", "arin", "Arin", "aiil", "liid", "Siii", "rior",   # ambiguous ("rior": "prior" lost its p)
        "nian", "siii", "Inet", "Unil", "Hini"}   # "Lithua nian", "causa siii", a name
WORK_SKIP = {"ere": {"liad", "Anil"}}   # the Iliad; Mas d'Azil
WORD = re.compile(r"(?<![\w’'-])[A-Za-zÀ-ÿ]{3,}(?![\w’'-])")
LETTERS = re.compile(r"[A-Za-zÀ-ÿ]+")
CONF = [("li", "h"), ("ii", "ü"), ("ii", "u"), ("ii", "n"), ("rn", "m"), ("m", "rn"), ("cl", "d"), ("ri", "n"),
        ("vv", "w"), ("tli", "th"), ("ji", "p"), ("il", "d"), ("ni", "m"), ("in", "m"), ("iu", "m"), ("iy", "ly"),
        ("ug", "ng"), ("uu", "un"), ("uu", "nn"), ("aud", "and"), ("tbe", "the"), ("tlie", "the")]


def text(h):
    return re.sub(r"<[^>]+>", " ", h)


def vocabulary():
    ce = set()
    for f in os.listdir(os.path.join(D, "ce", "s")):
        for h in json.loads(gzip.open(os.path.join(D, "ce", "s", f)).read()).values():
            ce.update(w.lower() for w in LETTERS.findall(text(h)))
    return ce


def edits(w):
    out = set()
    for a, b in CONF:
        i = w.find(a)
        while i >= 0:
            out.add(w[:i] + b + w[i + len(a):])
            i = w.find(a, i + 1)
    return out


def fix_work(code, ce, write):
    sd = os.path.join(D, code, "s")
    shards = {f: json.loads(gzip.open(os.path.join(sd, f)).read()) for f in os.listdir(sd)}
    freq = collections.Counter(w for d in shards.values() for h in d.values() for w in WORD.findall(text(h)))
    lfreq = collections.Counter()
    for w, n in freq.items():
        lfreq[w.lower()] += n

    def known(w):
        return w.lower() in ce or lfreq[w.lower()] >= 3

    fixes, often = {}, set()
    for w in freq:
        if w in SKIP or w in WORK_SKIP.get(code, ()):
            continue
        if not w.islower() or w.lower() in ce:
            continue
        if freq[w] >= 3:             # a systematic misreading: "tlie" 2,488 times in the JE
            cands = {x for x in edits(w) if x in ce and freq[x] >= 20 * freq[w]}
            if len(cands) == 1:
                fixes[w] = cands.pop(); often.add(w)
                cap = w[0].upper() + w[1:]
                if cap in freq and cap.lower() not in ce and cap not in SKIP and cap not in WORK_SKIP.get(code, ()):   # "Tlie" at the head of a sentence
                    fixes[cap] = fixes[w][0].upper() + fixes[w][1:]; often.add(cap)
            continue
        if known(w) or len(w) < 6:
            continue
        cands = {x for x in edits(w) if x in ce and freq[x] >= 20}
        if len(cands) == 1:
            fixes[w] = cands.pop()

    def sound(t, i, j, w):
        if re.search(r"[-~]\s*[-~.\s]*$", t[max(0, i - 6):i]):
            return False                                   # "se- nior"
        if w in often:
            return True                                    # its neighbours are often misread too
        ns = [x for x in LETTERS.findall(t[max(0, i - 40):i])[-2:] + LETTERS.findall(t[j:j + 40])[:2] if len(x) >= 3]
        return len(ns) >= 2 and all(known(x) for x in ns)

    rows, changed = [], 0
    for f, d in shards.items():
        dirty = False
        for k, h in d.items():
            parts = re.split(r"(<[^>]+>)", h)
            for n, p in enumerate(parts):
                if p.startswith("<"):
                    continue

                def rep(m):
                    w = m.group(0)
                    if w in fixes and sound(m.string, m.start(), m.end(), w):
                        rows.append((code, k, w, fixes[w]))
                        return fixes[w]
                    return w
                parts[n] = WORD.sub(rep, p)
            nh = "".join(parts)
            if nh != h:
                d[k] = nh
                dirty = True
        if dirty and write:
            raw = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode("utf8")
            buf = io.BytesIO()
            with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=9, mtime=0) as g:
                g.write(raw)
            open(os.path.join(sd, f), "wb").write(buf.getvalue())
            changed += 1
    print(f"{code}: {len(rows)} corrections ({len(set(r[2] for r in rows))} distinct words)"
          + (f", {changed} shards rewritten" if write else " (dry run)"))
    return rows


def main(argv):
    write = "--write" in argv
    codes = [a for a in argv if not a.startswith("--")] or ["nsh", "je", "ere"]
    ce = vocabulary()
    rows = [r for code in codes for r in fix_work(code, ce, write)]
    if write and rows:
        old = []
        if os.path.exists(LOG):
            old = [l for l in open(LOG, encoding="utf8").read().splitlines()[1:] if l.split("\t")[0] not in codes]
        with open(LOG, "w", encoding="utf8", newline="\n") as f:
            f.write("work\tarticle\told\tnew\n")
            f.write("".join(l + "\n" for l in old))
            f.write("".join("\t".join(r) + "\n" for r in sorted(rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

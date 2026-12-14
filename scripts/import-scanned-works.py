"""Library works from scanned books (archive.org OCR text), cleaned, as v2 HTML.

    python -I scripts/import-scanned-works.py build [ID ...]
    python -I scripts/import-scanned-works.py list

Used only where no proofread transcription exists. Sources: archive.org `_djvu.txt` files,
cached in scratchpad/library-sources/archive/<identifier>.txt. The cleaning, in order:
- running heads and page numbers: short lines that recur through the book, bare numbers,
  date-range heads ("[518-555"), signature lines ("C. MED. H. VOL. II. CH. I.");
- footnotes: blocks at the foot of a page that start with a note number or mark; they are left
  out (the edition line says so), since OCR text cannot tie them back to their call;
- words broken at line ends are rejoined, paragraphs broken by a page turn are rejoined;
- OCR letter confusions (j/i, rn/m, li/h, tl/d …) are corrected only where the result is a
  word the library already uses often and the OCR form is not one.
Then the text is cut into chapters at the configured heading lines. Where some chapters exist
as proofread Wikisource pages, those are used and the OCR fills only the rest (`wikisource`).

Plan: docs/plans/library-quality-and-expansion.md §5 (wave 1). Every edition is pre-1931.
"""
import collections
import glob
import importlib.util
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "data", "library")
CACHE = os.path.join(ROOT, "scratchpad", "library-sources", "archive")

_spec = importlib.util.spec_from_file_location(
    "ws", os.path.join(ROOT, "scripts", "import-wikisource-works.py"))
ws = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(ws)
gut = ws.gut
esc, plain, heading_case = gut.esc, gut.plain, gut.heading_case

_VOCAB = None


def vocab():
    """Word frequencies over the library's clean texts (the CCEL, Gutenberg and Wikisource
    imports), lower-cased."""
    global _VOCAB
    if _VOCAB is None:
        c = collections.Counter()
        for f in glob.glob(os.path.join(LIB, "html", "*.html")):
            name = os.path.basename(f)
            if name.startswith(("bede-commentary", "gregory-morals", "zwingli")):
                continue                   # the library's own OCR-damaged files
            t = re.sub(r"<[^>]+>", " ", open(f, encoding="utf-8").read())
            c.update(w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ]+", t))
        _VOCAB = c
    return _VOCAB


CONFUSIONS = [("j", "i"), ("rn", "m"), ("li", "h"), ("tl", "d"), ("cl", "d"), ("ii", "u"),
              ("1", "l"), ("1", "i"), ("0", "o"), ("c", "e"), ("e", "c"), ("ri", "n"),
              ("vv", "w"), ("f", "t"), ("t", "f"), ("h", "b"), ("b", "h"), ("u", "n"), ("n", "u"),
              ("I", "l"), ("l", "I"), ("5", "s"), ("8", "s"), ("$", "s"), ("}", "y"), ("j", "y"),
              ("i", "l"), ("l", "i"), ("o", "e"), ("a", "o"), ("y", "j"), ("u", "li"), ("h", "li"),
              ("h", "b"), ("ll", "il")]


def fix_word(w, v):
    lw = w.lower()
    if v[lw] >= 3 or len(w) < 3 or not re.search(r"[a-z]", lw):
        return w
    best = None
    for a, b in CONFUSIONS:
        i = lw.find(a)
        while i >= 0:
            cand = lw[:i] + b + lw[i + len(a):]
            if v[cand] >= 20 and (best is None or v[cand] > v[best]):
                best = cand
            i = lw.find(a, i + 1)
    if not best:
        return w
    if w[0].isupper():
        best = best[0].upper() + best[1:]
    return best


def clean_ocr(text):
    """OCR page text → list of paragraph strings."""
    text = text.replace("\r", "").replace("\x0c", "\n\n")
    text = text.replace("¬\n", "-\n")
    lines = text.split("\n")
    keyf = lambda s: re.sub(r"[^a-z]+", " ", s.lower()).strip()
    counts = collections.Counter(keyf(l) for l in lines if 0 < len(l.split()) <= 8)
    heads = {k for k, n in counts.items() if n >= 4 and k and len(k) > 3}

    def is_furniture(l):
        s = l.strip()
        if not s:
            return False
        if re.fullmatch(r"[\[\(]?\d{1,4}[\]\)]?\.?|[ivxlc]{1,6}\.?", s, re.I):
            return True                                  # page number
        date = r"\[?\s*\d{3,4}\s*[-–]\s*[\dA-Z]{2,4}\s*\]?"   # "[518-555", "551-5G5]"
        if re.fullmatch(date, s) or (len(s) < 80 and (re.fullmatch(date + r"\s+\D.*", s)
                                                      or re.fullmatch(r".*\D\s+" + date, s))):
            return True                                  # running head with its dates
        if re.search(r"\bVOL\.\s*[IVX]+\.?\s*CH\.", s) or re.fullmatch(r"[CO]H\.\s*[IVXLT]+\.?", s) \
                or re.fullmatch(r"\d{1,2}\s*[—–-]\s*\d{1,2}", s):
            return True                                  # signature line
        if len(s.split()) <= 8 and keyf(s) in heads:
            return True
        return False
    # blocks, remembering which ones end a page (followed by furniture)
    blocks, cur, page_end, after_furn = [], [], [], []
    last_furn = True
    for l in lines:
        if is_furniture(l):
            if cur:
                blocks.append(cur); page_end.append(True); after_furn.append(last_furn); cur = []
            elif blocks:
                page_end[-1] = True
            last_furn = True
            continue
        if not l.strip():
            if cur:
                blocks.append(cur); page_end.append(False); after_furn.append(last_furn); cur = []
                last_furn = False
            continue
        cur.append(l.strip())
    if cur:
        blocks.append(cur); page_end.append(True); after_furn.append(last_furn)
    # footnotes: blocks starting with a note number or mark, at a page's foot
    keep = []
    for i, b in enumerate(blocks):
        first = b[0]
        # a page's own running head ("Arabia before Islam"): one short line between page furniture
        if len(b) == 1 and after_furn[i] and page_end[i] and len(first.split()) <= 8 \
                and not re.search(r"[.?!]$", first):
            continue
        # …or one that interrupts a sentence: a short line at a page turn, the text before it
        # unfinished; with its page number glued on ("104 Imprisonment. Admissible witnesses")
        prev = " ".join(keep[-1][0]) if keep else ""
        if len(b) == 1 and len(first.split()) <= 9 and (after_furn[i] or page_end[i]) \
                and (prev and not re.search(r"[.?!:\"”’)]$", prev)
                     or re.match(r"^\d{1,3}\s+[A-Z]", first) or re.search(r"[a-z]\s+\d{1,3}$", first)):
            continue
        foot = re.match(r"^(\d{1,2}|[*†‡§^]|\(\d\))\s+\S", first) and (
            page_end[i] or (i + 1 < len(blocks) and re.match(r"^(\d{1,2}|[*†‡§^])\s", blocks[i + 1][0])))
        if foot and len(" ".join(b)) < 1500:
            continue
        keep.append((b, page_end[i]))
    paras = []
    for b, _ in keep:
        s = ""
        for l in b:
            if s.endswith("-") and re.match(r"[a-z]", l):
                s = s[:-1] + l
            else:
                s = (s + " " + l).strip()
        s = re.sub(r"\s+", " ", s)
        # left-over running heads ("Serfs", "The Army") and footnote crumbs ("168 a. 3 lb. vii. 707.")
        if (len(s.split()) <= 6 and not re.search(r"[.?!:;\"”’)]$", s) and re.match(r"[A-Z\[%]", s)) \
                or (len(s) < 60 and len(re.findall(r"\d", s)) * 3 > len(re.sub(r"\W", "", s))):
            continue
        # a paragraph broken by the page turn: the text before it has no closing punctuation
        if paras and not re.search(r"[.?!:;\"”’)\]]$", paras[-1]) and len(paras[-1].split()) > 9 \
                and (re.match(r"[a-z(]", s) or not re.match(r"[A-Z][A-Z ]{6,}$", s)):
            paras[-1] = (paras[-1][:-1] + s) if paras[-1].endswith("-") else paras[-1] + " " + s
        else:
            paras.append(s)
    v = vocab()
    out = []
    for p in paras:
        p = p.replace("{", "(").replace("}", ")").replace("^", "")
        p = re.sub(r"(?<=[a-z.,;:”’)])\d{1,2}(?=[\s,;.]|$)", "", p)   # calls to footnotes left out
        p = re.sub(r"(\w)\\(?=\s)", r"\1)", p)            # OCR's "\" for a closing bracket
        p = re.sub(r"[A-Za-z][A-Za-z0-9}$]+", lambda m: fix_word(m.group(0), v), p)
        p = re.sub(r"\s+([,;:.?!])", r"\1", p)
        p = p.replace(" ,", ",")
        out.append(p)
    return out


def chapters(text, start_re, first_after=0):
    """Split OCR text at chapter heading lines (after the contents list)."""
    ms = [m for m in re.finditer(start_re, text, re.M) if m.start() >= first_after]
    out = []
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(text)
        out.append((m.group(0).strip(), text[m.end():end]))
    return out


def para_html(p):
    return "<p>" + esc(p) + "</p>"


def section(head, blocks, asides=()):
    body = "\n".join("  " + b for b in list(blocks) + list(asides))
    return (f'<section data-heading="{esc(head).replace(chr(34), "&quot;")}">\n'
            f'  <h2 class="lib-section__title">{esc(head)}</h2>\n{body}\n</section>')


# single OCR misreadings the general rules cannot reach
OCR_WORDS = {"Hturgically": "liturgically", "G044": "604,"}


def write(wid, secs):
    text = "\n\n".join(secs) + "\n"
    for a, b in OCR_WORDS.items():
        text = text.replace(a, b)
    text = ws.rejoin(text)
    open(os.path.join(LIB, "html", f"{wid}.html"), "w", encoding="utf-8", newline="\n").write(text)
    words = len(plain(re.sub(r'<aside class="lib-fn">.*?</aside>', "", text, flags=re.S)).split())
    print(f"{wid}: {len(secs)} sections, {words:,} words of text, {text.count('<aside class=\"lib-fn\">')} notes")
    return len(secs)


def title_lines(body, n_max=4):
    """The capitalised title lines at the head of a chapter's OCR text, and the rest."""
    lines = body.lstrip("\n").split("\n")
    title, i = [], 0
    while i < len(lines) and len(title) < n_max:
        s = lines[i].strip()
        if not s:
            i += 1
            continue
        if s.upper() == s and re.search(r"[A-Z]{3}", s) and len(s) < 90:
            title.append(s); i += 1
            continue
        break
    return " ".join(title), "\n".join(lines[i:])


def ocr_chapter_blocks(body):
    return [para_html(p) for p in clean_ocr(body) if len(p) > 1]


# ── the works ────────────────────────────────────────────────────────────────────────────────
# Chapter titles and authors from the volume's own contents pages (the OCR mangles some).
CMH2 = {
    "I": ("Justinian: The Imperial Restoration in the West", "Charles Diehl"),
    "II": ("Justinian's Government in the East", "Charles Diehl"),
    "III": ("Roman Law", "H. J. Roby"),
    "IV": ("Gaul under the Merovingian Franks: Narrative of Events", "Christian Pfister"),
    "V": ("Gaul under the Merovingian Franks: Institutions", "Christian Pfister"),
    "VI": ("Spain under the Visigoths", "Rafael Altamira"),
    "VII": ("Italy under the Lombards", "L. M. Hartmann"),
    "VIII": ("Imperial Italy and Africa; Gregory the Great", None,
             [("(A) Imperial Italy and Africa: Administration", "L. M. Hartmann"),
              ("(B) Gregory the Great", "W. H. Hutton")]),
    "IX": ("The Successors of Justinian", "Norman H. Baynes"),
    "X": ("Mahomet and Islam", "A. A. Bevan"),
    "XI": ("The Expansion of the Saracens: The East", "C. H. Becker"),
    "XII": ("The Expansion of the Saracens: Africa and Europe", "C. H. Becker"),
    "XIII": ("The Successors of Heraclius to 717", "E. W. Brooks"),
    "XIV": ("The Expansion of the Slavs", "T. Peisker"),
    "XV": ("Keltic Heathenism", None,
           [("(A) Keltic Heathenism in Gaul", "Camille Jullian"),
            ("(B) Keltic Heathenism in the British Isles", "Edward Anwyl")]),
    "XVI (A)": ("Conversion of the Kelts", "F. E. Warren"),
    "XVI (B)": ("Conversion of the Teutons", "J. P. Whitney"),
    "XVII": ("England (to c. 800) and English Institutions", "W. J. Corbett"),
    "XVIII": ("The Carlovingian Revolution, and Frankish Intervention in Italy", "G. L. Burr"),
    "XIX": ("Conquests and Imperial Coronation of Charles the Great", "Gerhard Seeliger"),
    "XX": ("Foundations of Society (Origins of Feudalism)", "Paul Vinogradoff"),
    "XXI": ("Legislation and Administration of Charles the Great", "Gerhard Seeliger"),
    "XXII": ("The Papacy, to Charles the Great", "F. J. Foakes-Jackson"),
}


def build_cmh2(wid):
    raw = open(os.path.join(CACHE, "CambridgeMedievalHistoryV2.txt"), encoding="utf-8").read()
    first = raw.find("CHAPTER I \n\n\n\nJUSTINIAN")
    end = raw.find("LIST OF ABBREVIATIONS", first)
    secs = []
    for head, body in chapters(raw[first:end], r"^CHAPTER [IVXL]+\.?(?: \([AB]\))?\s*$"):
        num = re.sub(r"\s+", " ", head.replace("CHAPTER", "").strip().rstrip("."))
        entry = CMH2[num]
        if len(entry) == 3:                       # a chapter in two parts by two authors
            blocks = []
            pieces = re.split(r"^\((?:A|B)\)\s*$", body, flags=re.M)[1:]
            for (ptitle, pauth), piece in zip(entry[2], pieces):
                _, rest = title_lines(piece)
                blocks += [f"<h3>{esc(ptitle)}</h3>", f"<p><em>By {esc(pauth)}</em></p>"]
                blocks += ocr_chapter_blocks(rest)
        else:
            _, rest = title_lines(body)
            blocks = [f"<p><em>By {esc(entry[1])}</em></p>"] + ocr_chapter_blocks(rest)
        secs.append(section(f"{num}. {entry[0]}", blocks))
    return write(wid, secs)


def ws_and_ocr(wid):
    """Chapters from Wikisource where proofread, the rest from the cleaned OCR. The OCR text's
    chapters are found by their "CHAPTER N" lines between `body` (a line number) and `end`."""
    cfg = WORKS[wid]
    raw = open(os.path.join(CACHE, cfg["ocr"]), encoding="utf-8").read()
    lines = raw.split("\n")
    start = sum(len(l) + 1 for l in lines[:cfg["body"] - 1])
    stop = raw.find(cfg["end"], start)
    ocr = chapters(raw[start:stop], r"^\s*CHAPTER\s+[IVXLJn1l]+\s*$")
    if len(ocr) != cfg["n"]:
        raise SystemExit(f"{wid}: found {len(ocr)} OCR chapters, expected {cfg['n']}")
    secs, src = [], []
    for name, head in cfg.get("ws_front", []):
        blocks, asides = ws.blocks_of(ws.page(f"{cfg['ws']}/{name}"), [head, name])
        secs.append(section(head, blocks, asides))
    for n in range(1, cfg["n"] + 1):
        num = gut.imp.roman(n)
        title, rest = title_lines(ocr[n - 1][1])
        title = cfg.get("titles", {}).get(n) or heading_case(title)
        if n in cfg["ws_chapters"]:
            blocks, asides = ws.blocks_of(ws.page(f"{cfg['ws']}/Chapter {n}"), [title, f"Chapter {num}"])
            src.append("ws")
        else:
            blocks, asides = ocr_chapter_blocks(rest), []
            first = plain(blocks[0]) if blocks else ""
            if sum(c.isupper() for c in first) > sum(c.islower() for c in first):
                blocks = blocks[1:]              # a title line the OCR broke out of capitals
            src.append("ocr")
        secs.append(section(f"{num}. {title}", blocks, asides))
    print(wid, "chapters from Wikisource:", src.count("ws"), "from OCR:", src.count("ocr"))
    return write(wid, secs)


WORKS = {
    "cambridge-medieval-history-vol2": dict(
        builder=build_cmh2,
        edition="Cambridge Medieval History, vol. II: The Rise of the Saracens and the Foundation "
                "of the Western Empire (Cambridge, 1913), all chapters, from the archive.org scan "
                "with OCR cleaned by script; bibliographies and footnotes left out",
        source="archive.org, CambridgeMedievalHistoryV2"),
    "fortescue-orthodox-eastern-church": dict(
        builder=ws_and_ocr, ocr="orthodoxeasternc00fort.txt", body=1100, end="\nINDEX", n=14,
        ws="The Orthodox Eastern Church", ws_chapters={1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 14},
        ws_front=[("Introduction", "Introduction")],
        edition="Fortescue, The Orthodox Eastern Church (Catholic Truth Society, 1907): the "
                "introduction and chapters I–XI and XIV from the proofread Wikisource text, "
                "chapters XII–XIII from the archive.org scan (OCR cleaned by script, their "
                "footnotes left out)",
        source="Wikisource and archive.org (orthodoxeasternc00fort)"),
    "fortescue-lesser-eastern-churches": dict(
        builder=ws_and_ocr, ocr="lessereasternchu00fortuoft.txt", body=510, end="\nINDEX", n=14,
        ws="The Lesser Eastern Churches", ws_chapters={1, 2, 3, 4, 5},
        edition="Fortescue, The Lesser Eastern Churches (Catholic Truth Society, 1913): chapters "
                "I–V from the proofread Wikisource text, VI–XIV from the archive.org scan (OCR "
                "cleaned by script, their footnotes left out)",
        source="Wikisource and archive.org (lessereasternchu00fortuoft)"),
    "wigram-assyrian-church": dict(
        builder=ws_and_ocr, ocr="introductiontohi0000wawi.txt", body=980, end="INDEX OF NAMES", n=14,
        ws="An Introduction to the History of the Assyrian Church", ws_chapters=set(range(1, 9)),
        titles={1: "The Sassanid Empire", 2: "The Church under Arsacid Kings",
                3: "The Episcopate of Papa", 4: "The Great Persecution of Sapor II",
                5: "Reorganization of the Church — Council of Mar Isaac",
                6: "The Councils of Yahb-Alaha and Dad-Ishu",
                7: "The Patriarchate of Dad-Ishu — Persecution of Yezdegerd II",
                8: "Bar-Soma and Acacius",
                9: "Disorder and Reform — Patriarchates of Babai, Silas, Mar Aba",
                10: "The Patriarchates of Joseph, Ezekiel, Ishu-Yahb I, Sabr-Ishu (552–604)",
                11: "The State of the Church in the Sixth Century",
                12: "The Vacancy in the Patriarchate — Struggle with Monophysitism",
                13: "Official Christology of the Assyrian Church",
                14: "Last Efforts at Reconciliation — Ishu-Yahb and Sahdona"},
        edition="Wigram, An Introduction to the History of the Assyrian Church, 100–640 A.D. "
                "(SPCK, 1910): chapters I–VIII from the proofread Wikisource text, IX–XIV from the "
                "archive.org scan (OCR cleaned by script, their footnotes left out)",
        source="Wikisource and archive.org (introductiontohi0000wawi)"),
}

CATALOG = {
    "cambridge-medieval-history-vol2": dict(
        abbrev="CMH2", title="Cambridge Medieval History, Vol. II: The Rise of the Saracens and the "
        "Foundation of the Western Empire", year=1913, type="history", tradition="ecumenical",
        era="modern", author="H. M. Gwatkin and J. P. Whitney (eds.)",
        desc="Justinian, the Lombards, the Slavs, Muhammad and the Arab conquests, the Iconoclast "
             "controversy, Charlemagne and the Carolingian church: chapters by the period's "
             "specialists, including Charles Diehl, A. A. Bevan and C. H. Becker on Islam."),
    "fortescue-orthodox-eastern-church": dict(
        abbrev="FortOEC", title="The Orthodox Eastern Church", year=1907, type="history",
        tradition="roman-catholic", era="modern", author="Adrian Fortescue",
        desc="The Eastern Orthodox churches from the great patriarchates through the schisms of "
             "Photius and Cerularius, the reunion councils, the crusades and the Turkish conquest "
             "to their faith, rites and organisation in 1907. By a Catholic scholar, candid about "
             "faults on both sides."),
    "fortescue-lesser-eastern-churches": dict(
        abbrev="FortLEC", title="The Lesser Eastern Churches", year=1913, type="history",
        tradition="roman-catholic", era="modern", author="Adrian Fortescue",
        desc="The churches that left the imperial church after Ephesus and Chalcedon: the Church "
             "of the East ('Nestorians'), the Copts, Abyssinians, Jacobites, Malabar Christians "
             "and Armenians — their history, beliefs and rites, by a Catholic scholar who visited "
             "many of them."),
    "wigram-assyrian-church": dict(
        abbrev="WigAC", title="An Introduction to the History of the Assyrian Church, 100–640",
        year=1910, type="history", tradition="anglican", era="modern", author="W. A. Wigram",
        desc="The Church of the East under the Persian kings: its founding from Edessa, the great "
             "persecution of Sapor II, its councils and patriarchs, the Christological schism "
             "and the eve of the Arab conquest, by the head of the Archbishop of Canterbury's "
             "mission to the Assyrian Christians."),
}


def update_index(built):
    ws.gut.hist.WORKS.update(WORKS)
    ws.gut.hist.CATALOG.update(CATALOG)
    ws.gut.hist.update_index(built)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "build":
        ids = sys.argv[2:] or list(WORKS)
        update_index({w: WORKS[w]["builder"](w) for w in ids})
    else:
        for k, c in WORKS.items():
            print(f"{k}: {CATALOG[k]['title']} — {c['edition']}")

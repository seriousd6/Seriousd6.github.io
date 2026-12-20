"""Articles from the OCR of a two-column encyclopedia scan (archive.org `_djvu.xml`, word boxes).

Written for the New Schaff-Herzog (library plan §5, wave 5), whose volumes III–VIII and X–XII
have no transcription. Used by import-encyclopedias.py:

    arts = articles(path, first="CHAMIER")   # [{"head", "raw", "blocks", "notes", "page"}]
    html = article_html(art, freq, link)     # link(text) → article id or None

The layout step reads each page as the printer set it: two columns split at the emptiest strip
near the middle (scans are not centered), the running head and catchwords dropped, full-width
headings ("CHRISTOLOGY.") cutting the page into bands, and the side headings that NSH sets in a
box cut into the column ("1. Pre- / theological / Activity.") lifted out of the lines they sit
beside. The assembly step finds headwords (indented capitals before a colon, or a centered
heading over a "(§ 1)" outline), paragraphs (first-line indent), bibliographies (small type,
hanging indent), signatures (capitals set right) and foot-notes.
"""
import os
import collections
import difflib
import html
import re
import statistics

OBJ = re.compile(r"<OBJECT\b[^>]*width=\"(\d+)\" height=\"(\d+)\"[^>]*>(.*?)</OBJECT>", re.S)
LINE = re.compile(r"<LINE\b[^>]*>(.*?)</LINE>", re.S)
WORD = re.compile(r'<WORD coords="(\d+),(\d+),(\d+),(\d+)"[^>]*>([^<]*)</WORD>')
CAPS = "A-ZÀ-ÖØ-ÞŒŠŽ"
LOWER = "a-zß-öø-ÿœšž"


def _unesc(s):
    return html.unescape(s)


def _caps_share(s):
    letters = re.findall(rf"[{CAPS}{LOWER}]", s)
    return sum(1 for c in letters if re.match(rf"[{CAPS}]", c)) / len(letters) if letters else 0


# ── layout ───────────────────────────────────────────────────────────────────────────────────
OVERRIDE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "plans", "encyclopedia-ocr-lines.tsv")
_overrides = None


def _load_overrides():
    """Line readings that replace the OCR (Greek and Hebrew set in their own type, which the OCR
    read as Latin letters). Tab-separated: ident, page, x1, y1, script, ocr, reading; keyed on
    the first word's corner of the line as _page_lines builds it."""
    global _overrides
    if _overrides is None:
        _overrides = {}
        if os.path.exists(OVERRIDE_FILE):
            for row in open(OVERRIDE_FILE, encoding="utf8").read().splitlines()[1:]:
                f = row.split("\t")
                if len(f) >= 7 and f[6].strip():
                    _overrides.setdefault((f[0], int(f[1])), {})[(int(f[2]), int(f[3]))] = f[6].strip()
    return _overrides


def _page_lines(body, W, ov=None):
    lines_ = []
    for lm in LINE.finditer(body):
        ws = [(int(a), int(d), int(c), int(b), _unesc(t)) for a, b, c, d, t in WORD.findall(lm.group(1))]
        ws = sorted((w for w in ws if w[4].strip()), key=lambda w: w[0])
        if ws:
            lines_.append(ws)
    # the gutter: the emptiest vertical strip in the middle of the page
    cov = [0] * (W // 4 + 2)
    for ws in lines_:
        for w in ws:
            for x in range(max(w[0], 0) // 4, min(w[2], W) // 4 + 1):
                cov[x] += 1
    lo, hi = int(0.3 * W) // 4, int(0.7 * W) // 4
    mid = W / 2
    if hi > lo:
        best = min(cov[lo:hi])
        runs, cur = [], []
        for x in range(lo, hi):
            if cov[x] <= best + 1:
                if cur and x != cur[-1] + 1:
                    runs.append(cur); cur = []
                cur.append(x)
        if cur:
            runs.append(cur)
        r = max(runs, key=len)
        mid = (r[0] + r[-1]) / 2 * 4
    raw = []
    for ws in lines_:
        t = " ".join(w[4] for w in ws)
        if len(t) < 60 and _caps_share(t) > 0.8 and ws[-1][2] - ws[0][0] < 0.6 * W:
            raw.append(ws)                             # a heading centered across the gutter
            continue
        cur = [ws[0]]                                  # else split a line that runs across the gutter
        for w in ws[1:]:
            if cur[-1][2] <= mid + 0.01 * W and w[0] >= mid - 0.01 * W and w[0] - cur[-1][2] > 0.012 * W:
                raw.append(cur); cur = [w]
            else:
                cur.append(w)
        raw.append(cur)
    # a heading centered across the gutter that the OCR read as two lines ("HEROD AND" | "HIS FAMILY.")
    raw.sort(key=lambda ws: statistics.median(w[1] for w in ws))
    k = 0
    while k + 1 < len(raw):
        a, b = raw[k], raw[k + 1]
        if a[0][0] > b[0][0]:
            a, b = b, a
        ta, tb = " ".join(w[4] for w in a), " ".join(w[4] for w in b)
        ha = statistics.median(w[3] - w[1] for w in a)
        if abs(statistics.median(w[1] for w in a) - statistics.median(w[1] for w in b)) < 0.5 * ha \
                and a[0][0] > 0.25 * W and a[-1][2] < mid and b[0][0] > mid and b[-1][2] < mid + 0.25 * W \
                and 0 < b[0][0] - a[-1][2] < 0.12 * W and len(ta) + len(tb) < 60 \
                and min(_caps_share(ta), _caps_share(tb)) > 0.8 and re.search(r"[A-Z]{2}", ta) and re.search(r"[A-Z]{2}", tb):
            raw[k:k + 2] = [a + b]
        k += 1
    out = []
    for ws in raw:
        if ov and (ws[0][0], ws[0][1]) in ov:         # a corrected reading: one word over the line's box
            ws = [(ws[0][0], min(w[1] for w in ws), ws[-1][2], max(w[3] for w in ws), ov[(ws[0][0], ws[0][1])])]
        x1, x2 = ws[0][0], ws[-1][2]
        col = -1 if x1 < mid - 0.02 * W and x2 > mid + 0.02 * W else (0 if (x1 + x2) / 2 < mid else 1)
        out.append({"ws": ws, "x1": x1, "x2": x2, "y": statistics.median(w[1] for w in ws),
                    "h": statistics.median(w[3] - w[1] for w in ws), "col": col})
    return out


def _boxes(cl, left, right, cw, sp, hmed):
    """Side-heading boxes: (top, bottom, x where the column text resumes)."""
    boxes = []
    for l in cl:                                       # lines set short beside the box
        if 0.17 * cw < l["x1"] - left < 0.40 * cw and l["x2"] > right - 0.06 * cw:
            if boxes and l["y"] - boxes[-1][1] < 9 * sp:
                boxes[-1][1] = l["y"]; boxes[-1][2].append(l["x1"])
            else:
                boxes.append([l["y"], l["y"], [l["x1"]]])
    cands = []                                         # boxes whose every line carries side words
    for l in cl:
        ws = l["ws"]
        for a, b in zip(ws, ws[1:]):
            if 0.19 * cw < b[0] - left < 0.38 * cw and b[0] - a[2] > 0.04 * cw and a[0] - left < 0.2 * cw \
                    and l["h"] > 0.9 * hmed:
                cands.append((l["y"], b[0])); break
    groups = []
    for y, x in cands:
        for g in groups:
            if y - g[1] < 3.5 * sp and abs(x - statistics.median(g[2])) < 0.008 * cw:
                g[1] = y; g[2].append(x); break
        else:
            groups.append([y, y, [x]])
    for g in groups:
        if len(g[2]) >= 3 and not any(b0 - sp <= g[0] <= b1 + sp for b0, b1, _ in boxes):
            boxes.append([g[0], g[1], [min(g[2])]])
    return [(b0, b1, min(xs)) for b0, b1, xs in boxes]


def lines(path, bands=True):
    """Text lines in reading order: page, col, ind/right (shares of the column width), y,
    hpx (median word height), gpx (distance from the previous line), text, side.
    bands=False: no full-width headings (the Jewish Encyclopedia sets none; its full-width
    capitals are captions and running heads), so those lines are dropped."""
    xml = open(path, encoding="utf8").read()
    ident = os.path.basename(path).replace("_djvu.xml", "")
    ovs = _load_overrides()
    for pno, m in enumerate(OBJ.finditer(xml)):
        W = int(m.group(1))
        ls = _page_lines(m.group(3), W, ovs.get((ident, pno)))
        body = [l for l in ls if l["col"] >= 0]
        if len(body) < 12:
            continue                                   # a plate, a blank or a title page
        hmed = sorted(l["h"] for l in body)[len(body) // 2]
        # Older OCR (Cornell's scans) gives each word a box running up to the next word, and
        # the first word after a hyphenated line a start too far right
        pairs = [(a, b) for l in body for a, b in zip(l["ws"], l["ws"][1:])]
        abut = bool(pairs) and sum(1 for a, b in pairs if b[0] - a[2] <= 1) > 0.5 * len(pairs)
        # the page's head: running head and catchwords, the lines at the top of the page that
        # stand together before the first gap of a line or more
        ys = sorted(l["y"] for l in ls)
        head_y = ys[0]
        for y in ys[1:]:
            if y - head_y > 1.8 * hmed:
                break
            head_y = y
        cols = {}
        for col in (0, 1):
            cl = sorted((l for l in body if l["col"] == col), key=lambda l: l["y"])
            if len(cl) < 4:
                continue
            xs1 = sorted(l["x1"] for l in cl); xs2 = sorted(l["x2"] for l in cl)
            left, right = xs1[len(xs1) // 5], xs2[len(xs2) * 4 // 5]
            cw = max(right - left, 1)
            if abut:
                for a, b in zip(cl, cl[1:]):
                    if a["ws"][-1][4].rstrip().endswith("-") and 0 < b["x1"] - left < 0.2 * cw:
                        w0 = b["ws"][0]
                        b["ws"][0] = (left, w0[1], w0[2], w0[3], w0[4]); b["x1"] = left
            wide = [l for l in cl if l["x2"] - l["x1"] > 0.75 * cw]
            if not wide:
                continue
            gaps = [b["y"] - a["y"] for a, b in zip(wide, wide[1:]) if 0 < b["y"] - a["y"] < 4 * hmed]
            sp = statistics.median(gaps) if gaps else 2 * hmed
            # catchwords and running head off; a heading and its outline set at the top of the
            # column, below the page's head, stay ("CHARLES V." over "Charles's Policy (§ 1).")
            cl = [l for l in cl if l["y"] >= wide[0]["y"] - 1.6 * sp or l["y"] > head_y + 1.5 * hmed]
            cols[col] = (cl, left, right, cw, sp, _boxes(cl, left, right, cw, sp, hmed))
        if not cols:
            continue
        top = min(x["y"] for x in ls) + 3 * hmed
        seps = sorted((l["y"], " ".join(w[4] for w in l["ws"]).strip()) for l in ls
                      if l["col"] == -1 and l["y"] > top)
        seps = [(y, t) for y, t in seps if bands and len(t) <= 70 and len(re.findall(r"[^\W\d_]", t)) >= 3
                and _caps_share(t) > 0.7]
        edges = [-1e9] + [y for y, _ in seps] + [1e9]
        for bi in range(len(edges) - 1):
            if bi > 0:
                yield {"page": pno, "col": -1, "ind": 0.3, "right": 0.7, "text": seps[bi - 1][1], "side": "",
                       "hpx": hmed * 1.2, "gpx": None}
            for col, (cl, left, right, cw, sp, boxes) in cols.items():
                band = [l for l in cl if edges[bi] < l["y"] < edges[bi + 1]]
                if bi > 0:                             # the outline under a full-width heading
                    while band and ("§" in " ".join(w[4] for w in band[0]["ws"])
                                    or band[0]["x2"] - band[0]["x1"] < 0.75 * cw):
                        band.pop(0)
                prev_y = None
                for l in band:
                    side, ws = "", l["ws"]
                    for b0, b1, x in boxes:
                        if b0 - 0.5 * sp <= l["y"] <= b1 + 0.5 * sp:
                            cut = x - 0.012 * cw
                            sw = [w for w in ws if w[0] < cut]
                            if sw and len(sw) < len(ws):
                                side = " ".join(w[4] for w in sw)
                                ws = [w for w in ws if w[0] >= cut]
                            break
                    yield {"page": pno, "col": col, "ind": (ws[0][0] - left) / cw,
                           "right": (ws[-1][2] - left) / cw, "text": " ".join(w[4] for w in ws).strip(" |"),
                           "side": side, "hpx": l["h"], "gpx": (l["y"] - prev_y) if prev_y is not None else None}
                    prev_y = l["y"]


# ── assembly ─────────────────────────────────────────────────────────────────────────────────
PRON = re.compile(r",\s*[^,:()]*?[’'´‘\"”/][^,:()]*?(?=\s*[,(:.]|$)"
                  r"|,\s*[^,:()A-ZÀ-Þ]*[a-zß-ÿ][^,:()A-ZÀ-Þ]*?(?=\s*[,(:]|$)")
LOWER_WORDS = re.compile(r"\b(?:or|and|de|du|des|von|van|der|den|la|le|of|the|à|y|e|da|di|ben|ibn)\b")


def _strip_pron(head):
    """'CHYTRAUS, kai-tri’us (KOCHHAFE), DAVID' → 'CHYTRAUS (KOCHHAFE), DAVID'."""
    return re.sub(r"\s+,", ",", PRON.sub(
        lambda m: m.group(0) if re.search(rf"[{CAPS}]{{2}}", m.group(0)) else "", head)).strip(" ,")


BIB_SEP = re.compile(r"\s*(?::|\.\s*[—–]|[—–])\s*")


def _bib_word(t):
    """'Bibliography' or 'Literature' if t opens a bibliography ("LITERATURE.—", the ERE's), else None."""
    m = BIB_SEP.search(t[:18])
    w = t[:m.start()].split() if m else []
    if not w or len(w) != 1 or not 9 <= len(w[0]) <= 14:
        return None
    if difflib.SequenceMatcher(None, w[0].upper(), "LITERATURE").ratio() > 0.75:
        return "Literature"
    return "Bibliography"


def _is_bib(t, l=None):
    if not _bib_word(t):
        return False
    w = BIB_SEP.split(t, 1)[0].split()
    if _bib_word(t) == "Literature":
        return True
    r = difflib.SequenceMatcher(None, w[0].upper(), "BIBLIOGRAPHY").ratio()
    return r > 0.6 or (r > 0.3 and w[0][0] in "BR" and l is not None and l["h"] < 0.93 and l["ind"] < 0.02)


OUTLINE = re.compile(r"\((?:§|\$|S|8|3)\s*\d+\)")


SHEET = re.compile(r"(?:VOL\.\s*)?[IVXLTl1t]{1,5}\.?\s*[—-]\s*\d{1,3}(?=\s|$)")     # a sheet signature at a page foot: "VIII.—25"


def _qualifier(q):
    """'Hindu', 'Psychological and Ethical', 'II.': a part of a composite article, not an etymology."""
    q = q.strip()
    if re.fullmatch(r"[IVXl1]{1,4}\.?", q):
        return True
    words = q.split()
    return bool(words) and len(words) <= 6 and re.match(r"[A-Z][a-z]", q) and not re.search(r"[\[\]'‘’\"“”\d;=]", q) \
        and not re.fullmatch(r"[A-Z][a-z]{0,4}\.", words[0])


def _headword(l, nxt=None, loose=False, qual=False, runon=False):
    """(title, printed heading, rest of line) if this line opens an article, else None.
    loose (the JE): also capitals before a parenthesis that runs on ("ESSENES (etymology..."),
    and a place qualifier after the capitals ("GALICIA, Austria:")."""
    t = re.sub(rf"^[*•'‘\"“]+(?=[{CAPS}])", "", l["text"].strip())      # "*AFRICA :" (a speck read as a mark)
    if qual:
        t = re.sub(r"(?<=[)A-Z])\.\d(?=\s*[—–])", ".", t, count=1)        # "(Greek).2—A writer": a footnote's number
        t = re.sub(rf"^([{CAPS}][{CAPS} ,'’-]{{3,60}}),\s*(?=[—–])", r"\1.", t)              # "AVICENNA, AVICENNISM,—1. Life"
        if 0.03 < l["ind"] < 0.08:
            t = re.sub(rf"^([{CAPS}]{{5,}}), (?=the [a-z])", r"\1.—", t)  # "EURIPIDES, the last of the three"
    if SHEET.match(t):
        return None                                    # also joined to the line below: "VIII.—25 in 1869."
    if l["col"] == -1 and _caps_share(t) > 0.8:        # a full-width heading
        t = t.rstrip(" ,;") + ("" if t.rstrip(" ,;").endswith((".", ":")) else ".")
    centered = l["ind"] > 0.012 and abs(l["ind"] - (1 - l["right"])) < 0.12 and l["right"] < 0.985
    outline_next = bool(nxt and (OUTLINE.search(nxt["text"]) or re.match(r"[IVX]+\.\s+[A-Z]", nxt["text"])))
    end, depth = None, 0
    for k, ch in enumerate(t[:160]):
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(depth - 1, 0)
        elif depth == 0 and k >= 3:
            if ch == ":" or (ch == "." and (k == len(t) - 1 or re.match(r"\.\s+(?:See|SEE)\b|\.\s+[A-Z][a-z]|\.\s*[—–]\s*(?:\S|$)", t[k:]))):
                end = k; break
            if ch == " " and t[k:].strip() == "See":
                end = k; break
    if end is None:
        m = loose and re.match(rf"([{CAPS}][{CAPS}\s,'’.-]{{2,80}}?),?\s*\((?![^)]*\)\s*$)", t)
        if qual and runon:                             # the ERE, last resort: "CHERUB, CHERUBIM (Heb. ...", "DOUKHOBORS [in ..."
            m = re.match(rf"([{CAPS}][{CAPS}\s,'’.-]{{3,80}}?),?\s*[(\[](?=[a-z]|[A-Z][a-z]{{0,5}}\.\s)(?![^)\]]*[)\]]\s*$)", t)
            if m and (len(re.findall(rf"[{CAPS}]", m.group(1))) < 4 or l["h"] < 0.95       # an etymology opens it:
                      or re.match(r"(?:[IVXL]+|[A-H])[.,]\s|AND\s|OR\s", m.group(1))):          # "(Heb. ...", "[in ..."
                m = None
        if not m or not 0.012 < l["ind"] < 0.08 or l["h"] < 0.88:
            return None
        head = m.group(1).strip(" ,")
        if len(re.findall(rf"[{CAPS}]", head)) < 3 or not re.search(rf"[{CAPS}]{{3}}", head) or _is_bib(head) \
                or _caps_share(LOWER_WORDS.sub("", head)) < 0.9 or re.search(r"\d", head):
            return None
        return head, head, t[m.end(1):].strip(" ,")
    if l["ind"] < 0.012 and not (l["ind"] > -0.04 and (outline_next or (t[end] == ":" and l["h"] >= 1.1))):
        return None
    if t[:end].count(")") > t[:end].count("(") and t[:end].rstrip().endswith(")"):
        return None                                    # the end of a parenthesis run over from the line above
    head = _strip_pron(t[:end].strip())
    test = re.sub(rf"\s*\([^)]*[{LOWER}]{{2}}[^)]*\)?", "", head).strip(" ,")
    if loose:                                          # Hebrew type read as "(7w)" or "(533)"
        test = re.sub(rf"\s*\((?=[^)]*[\d{LOWER}])[^)]{{1,8}}\)", "", test).strip(" ,")
    first = test.split()[0] if test.split() else ""
    alone = len(head.split()) == 1                     # not "LITERATURE, HEBREW", "LITERATURE (Buddhist)"
    if _is_bib(test) or difflib.SequenceMatcher(None, test.upper(), "BIBLIOGRAPHY").ratio() > 0.8 \
            or alone and difflib.SequenceMatcher(None, first.upper().strip(".:"), "LITERATURE").ratio() > 0.8 \
            or re.fullmatch(("" if qual else r"(?!IL$)") + r"[IVXLl1]+[.,]?|\d+\.?|\(.*", first) or (loose and re.match(r"[A-Z][.,]\s", test)):
        return None                                    # loose: "A. FEAPS H:" is debris from a plate or table
    capt = re.sub(r"(?:,\s*[A-Z][a-z]+(?:\s+[A-Za-z]+){0,2})+$", "", re.sub(r"\([^)]*\)", "", test)) if loose else test
    if len(re.findall(rf"[{CAPS}]", test)) < 3 or _caps_share(LOWER_WORDS.sub("", capt)) < 0.9 \
            or re.search(r"[;\d]|\b(?:D\.D|LL\.D|PH\.D|TH\.D)", re.sub(r"\([^)]*\)", "", test), re.I):
        return None
    if not re.match(rf"[{CAPS}]", test) or not re.search(rf"[{CAPS}]{{2}}", test) or l["h"] < 0.88:
        return None
    if loose and l["h"] > 2.0:
        return None                                    # Hebrew type in a facsimile read as capitals ("WINDY :")
    if l["ind"] > 0.12 and not centered:
        return None                                    # a signature, a table, a side heading
    if len(re.findall(rf"(?:^|\s)[{CAPS}]{{1,2}}\.", test)) >= max(2, len(test.split()) / 2) \
            or (loose and re.fullmatch(rf"(?:[{CAPS}]{{1,3}}[.:]?\s+){{1,3}}[{CAPS}]\.\s*[{CAPS}]{{2,4}}\.?", test)):
        return None                                    # signature initials: "T. M. SEL."
    if l["ind"] > 0.25 and l["right"] > 0.9 and head == t[:end].strip() and not outline_next:
        return None
    if qual and (re.match(r"[A-H][.,]\s", test) or test in ("INTRODUCTION", "INTRODUCTORY", "CONCLUSION", "SUMMARY")
                 or re.fullmatch(rf"[{CAPS}][{CAPS} ,'’-]+\s*[—–]\s*[{CAPS}][{CAPS} ,'’-]+", test)):   # "ATONEMENT—ATROPHY": a running head
        return None                                    # "A. SWITZERLAND AND FRANCE.—": a section of a long article
    if qual:                                           # the ERE: keep "(Hindu)", "(Mount)", "(II.)", drop etymologies
        head = re.sub(r"\s*\(([^()]*)\)?", lambda m: m.group(0) if _qualifier(m.group(1)) else "", head).strip(" ,")
    rest = t[end:].lstrip(":. —–")
    if qual:
        rest = re.sub(r"^(?:xz?|tr|rz?|z)\.\s*(?=[A-Z]|$)", "1. ", rest)      # ".—1. The family": the 1 misread
        if re.match(rf"[{LOWER}]{{2}}", rest or (nxt["text"] if nxt else "")) and not PARTS.search(nxt["text"] if nxt else "") \
                and not re.match(r"[.:]?\s*[—–]", t[end:]):  # ".—his is the name": only the T is lost
            return None                                # text running on: a caption or a running head
        if len(set(re.sub(r"[\W\d_]", "", head).upper())) < 3 and head not in ("ISIS", "EVE") or re.search(r"[AEIOU]{5}", head):
            return None                                # "SSS SS", "EEIEIU": a ruled line read as letters
    return (head if qual else test), t[:end + 1].strip(), rest


ABBR = set("lat gk heb ger fr eng st ed eds vol vols cf ib ibid transl chap comp sq sqq viz rev dr mr mrs gen ex "
           "lev num deut josh judg sam chron neh ps prov eccl isa jer ezek dan matt rom cor gal eph phil col thess "
           "tim tit jas pet b d m n s e w c ca ff pp p no hist eccl ant ser pt bk art cap sect".split())
SIGN_END = re.compile(r"\s*[\[(]([^()\[\]]{3,70}?)\.?\s*[)\]]\s*$")


SUBHEAD = re.compile(r"\s*(\d{1,2}\.\s*)?(?:[—–-]{1,2}\s*((?:[A-Z][a-z’']+|in|the|and|of|to)(?:\s+(?:[A-Z][a-z’']+|in|the|and|of|to)){0,5})"
                     r"|(Biblical Data|Critical View|In Rabbinical Literature|In Rabbinic Literature|In Arabic Literature"
                     r"|In Mohammedan Literature|In Hellenistic Literature|In the Talmud))\s*:\s*")


ROMAN_SEC = re.compile(r"\s*([IVXl1]{1,5}|[A-H])[.,]\s+([A-Z][A-Za-z0-9 ,'’&()-]{2,80}?)\.?\s*[—–]\s*")


SEC_WORD = re.compile(r"\s*()(INTRODUCTION|INTRODUCTORY|CONCLUSION|SUMMARY)\.?\s*[—–]\s*")


def _split_sign(t):
    m = SIGN_END.search(t)
    if m and _caps_share(m.group(1)) > 0.6 and len(re.findall(rf"[{CAPS}]", m.group(1))) >= 4:
        return t[:m.start()].rstrip(), m.group(1).strip()
    return t, None


PARTS = re.compile(r"\([A-Z]\. ?[A-Z][^)]*\),? p{1,2}\. ?\d")      # a composite article's list: "Buddhist (T. W. RHYS DAVIDS), p. 271."


def _running_head(ls, i, qual):
    """The running head read as a full-width heading: the first line of its page. The ERE's own
    full-width titles end in a period ("CELIBACY."); its running heads do not."""
    l = ls[i]
    t = l["text"].strip()
    if _running_head_words(t):
        return True                                    # wherever it was read on the page
    if l["col"] != -1 or (i and ls[i - 1]["page"] == l["page"]):
        return False
    if i + 1 < len(ls) and PARTS.search(ls[i + 1]["text"]):
        return False
    if re.search(r"ENCYCLOP|RELIGION AND ETHICS", t):
        return True
    return qual and (not t.endswith((".", ":")) or "continued" in t
                     or bool(i + 1 < len(ls) and re.match(rf"[{LOWER}]", ls[i + 1]["text"])))


RUNNING_HEADS = ("RELIGIOUS ENCYCLOPEDIA", "THE NEW SCHAFF-HERZOG", "THE JEWISH ENCYCLOPEDIA")


def _running_head_words(t):
    """'15 RELIGIOUS ENCYCLOPEDIA', 'THE NEW SCHAFF-HERZOG i': a running head read lower on the
    page than its first line (a speck above it), so taken for an article's heading."""
    t = re.sub(r"[^A-Z -]", "", t.upper()).strip(" -")
    return 12 <= len(t) <= 30 and any(difflib.SequenceMatcher(None, t, h).ratio() > 0.85 for h in RUNNING_HEADS)


def articles(path, first=None, last_page=None, bands=True, stop=None, qual=False):
    """bands=False (the Jewish Encyclopedia): headwords only at the column's left, and a line
    centered in its column is a caption, not text."""
    ls = [l for l in lines(path, bands) if l["text"] and (last_page is None or l["page"] < last_page)
          and not (SHEET.fullmatch(l["text"].strip()) and re.search(r"[IVXL]", l["text"]))]
    ls = [l for i, l in enumerate(ls) if not _running_head(ls, i, qual)]
    if not bands:
        ls = [l for l in ls if not (l["ind"] > 0.08 and l["right"] < 0.92 and abs(l["ind"] - (1 - l["right"])) < 0.08)]
    # sizes against the whole volume: a page or a column all in small type is not normal on its own scale
    hv = sorted(l["hpx"] for l in ls)
    gv = sorted(l["gpx"] for l in ls if l["gpx"] and l["gpx"] > 0)
    H0, G0 = hv[len(hv) // 2], gv[len(gv) // 2]
    for l in ls:
        l["h"] = l["hpx"] / H0
        l["gap"] = l["gpx"] / G0 if l["gpx"] else 9.0
    arts, cur, para, kind = [], None, [], "p"
    side_block, side_wait, last_side, prev_small, prev_ind, foot_col = None, False, -9, False, -1, None
    outline = False

    def flush():
        nonlocal para, kind
        if cur is not None and para:
            cur["blocks"].append((kind, para))
        para, kind = [], "p"
    i = 0
    while i < len(ls):
        l = ls[i]; i += 1
        t = l["text"]
        colkey = (l["page"], l["col"])
        if foot_col is not None:
            if colkey == foot_col and (l["h"] < 0.93 or l["gap"] < 0.9):
                cur and cur["notes"][-1].append(t)
                continue
            foot_col = None
        hw = _headword(l, ls[i] if i < len(ls) else None, not bands, qual)
        if not hw and -0.03 < l["ind"] < 0.3 and re.match(rf"[{CAPS}]{{3}}", t) and not re.search(r":|\.$", t) \
                and (l["ind"] > 0.012 or _caps_share(_strip_pron(t)) > 0.9):
            t2 = t                                     # a headword over two or three lines
            for k in (0, 1):
                if i + k >= len(ls):
                    break
                nt = ls[i + k]["text"]
                t2 = (t2[:-1] + nt) if t2.endswith("-") else (t2 + " " + nt)
                hw = _headword(dict(l, text=t2), ls[i + k + 1] if i + k + 1 < len(ls) else None, not bands, qual)
                if hw or ":" in nt:
                    break
            if hw:
                i += k + 1
        if not hw and qual:                            # a heading whose etymology runs on: "DOUKHOBORS [in pro-"
            hw = _headword(l, ls[i] if i < len(ls) else None, not bands, qual, runon=True)
        if hw:
            flush()
            side_block, side_wait = None, False
            cur = {"head": re.sub(r"\s+", " ", hw[0]), "alone": not hw[2] and not re.search(r"[—–-]\s*$", t),
                   "raw": re.sub(r"\s+([:.,])", r"\1", re.sub(r"\s+", " ", hw[1])),
                   "blocks": [], "notes": [], "page": l["page"]}
            arts.append(cur)
            para = [hw[2]] if hw[2] else []
            outline = bands and not qual and not hw[2]              # a heading alone on its line: an outline may follow
            continue
        if cur is None:
            continue
        if re.fullmatch(r"[IVXLTl1t]{1,5}\.?\s*[—-]\s*\d{1,3}", t):
            continue                                   # a sheet signature at a page foot: "III.—20"
        if outline:
            if l["h"] < 0.93 or OUTLINE.search(t) or l["right"] < 0.75:
                continue
            outline = False
        small = l["gap"] < 0.9 or (l["gap"] > 3 and l["h"] < 0.9)
        if re.match(r"[*†‡]\s", t) and (l["h"] < 0.93 or l["gap"] > 1.5):
            cur["notes"].append([t[1:].strip()]); foot_col = colkey
            continue
        if l["ind"] > 0.25 and l["right"] > 0.9 and len(t) < 70 and (_caps_share(t) > (0.6 if l["ind"] > 0.4 else 0.7)
                or l["ind"] > 0.4 and re.fullmatch(r"(?:[A-Z‘'][\w‘’'.-]*[,.]?\s*){2,7}", t)):   # "Louis H. GRAy."
            flush(); cur["blocks"].append(("sign", [t.strip("() .")]))
            continue
        if l["side"]:
            if side_block is not None and last_side == i - 1:
                side_block.append(l["side"])
            else:
                side_block, side_wait = [l["side"]], True
            last_side = i
        if _is_bib(t, l):
            flush(); kind = "bib"; para = [_bib_word(t) + ": " + BIB_SEP.split(t, 1)[1]]
            continue
        if OUTLINE.search(t) and re.search(r"\)\.?,?$", t) and len(t) < 90:
            continue                                   # the outline under a heading: the side headings repeat it
        if kind == "bib":
            if (l["h"] < 0.97 if l["gap"] > 3 else (small or l["ind"] < 0.02 and l["gap"] < 1.3)):
                para.append(t)
                continue
            flush()
        if re.fullmatch(r"[IVX]+\.\s+[A-Z][^.]{2,70}\.", t) and l["ind"] > 0.012:
            flush(); cur["blocks"].append(("sec", [t]))
            continue
        tight = l["h"] < 0.9 or l["gap"] < 0.88
        hanging = 0.025 < l["ind"] < 0.07 and abs(l["ind"] - prev_ind) < 0.012
        newp = 0.025 < l["ind"] < 0.12 and not (tight and prev_small and l["ind"] < 0.07) and not hanging \
            and not (para and para[-1].endswith("-"))     # a word broken over the line: no new paragraph
        prev_small, prev_ind = tight, l["ind"]
        body, who = _split_sign(t)
        sub = SUBHEAD.match(body)
        rsec = ROMAN_SEC.match(body) or (qual and SEC_WORD.match(body))
        if rsec and _caps_share(rsec.group(2)) < 0.8:
            rsec = None
        if newp and para or sub or rsec:
            flush()
        if sub:                                        # "——In Rabbinical Literature:" (the JE)
            cur["blocks"].append(("sec", [((sub.group(1) or "").replace(" ", "") + " " + (sub.group(2) or sub.group(3))).strip()]))
            body = body[sub.end():]
        elif rsec:                                     # "II. THE ABSOLUTE IN METAPHYSICS.—" (the ERE)
            num = rsec.group(1).replace("l", "I").replace("1", "I")
            cur["blocks"].append(("sec", [(num + ". " if num else "") + rsec.group(2).strip().capitalize() if not num
                                          else num + ". " + rsec.group(2).strip()]))
            body = body[rsec.end():]
        if side_wait:
            if not para:
                cur["blocks"].append(("side", side_block)); side_wait = False
            else:
                sb = next((m for m in re.finditer(r"(\w+)[.?!][”’\"]?\s+(?=[A-Z“‘(])", body)
                           if m.group(1).lower() not in ABBR and not re.fullmatch(r"[A-Z]|[IVXL]+", m.group(1))), None)
                if sb:
                    para.append(body[:sb.end()].rstrip()); flush()
                    cur["blocks"].append(("side", side_block)); side_wait = False
                    body = body[sb.end():]
        para.append(body)
        if who:
            flush(); cur["blocks"].append(("sign", [who]))
    flush()
    if qual:                                           # a caption or a running head cut an article in two: rejoin it
        whole = []
        for a in arts:
            t0 = next((ls[0] for k, ls in a["blocks"] if ls and ls[0].strip()), "")
            if whole and a["alone"] and re.match(rf"[{LOWER}]{{2}}", t0.strip()):
                whole[-1]["blocks"] += a["blocks"]; whole[-1]["notes"] += a["notes"]
            else:
                whole.append(a)
        arts = whole
    if qual:                                           # a composite title with its parts following: nothing of its own
        def own(a):                                    # but the list of its parts: "Introductory (A. E. CRAWLEY), p. 474."
            text = " ".join(t for _, ls in a["blocks"] for t in ls)
            parts = len(re.findall(r"\),?\s*p{1,2}\.\s?\d", text))
            return text.strip() and not (parts >= 2 and len(text.split()) < 12 * parts)
        arts = [a for a in arts if own(a)]
    if first:
        k = next((n for n, a in enumerate(arts)          # not the title page: "TALMUD—ZWEIFEL"
                  if a["head"].startswith(first) and not re.match(r"[—–-]", a["head"][len(first):])), 0)
        arts = arts[k:]
    k = next((n for n, a in enumerate(arts) if (a["head"].startswith(stop) if stop else re.search(r"E?ND OF VOL", a["head"]))),
             len(arts))
    return arts[:k]


# ── html ─────────────────────────────────────────────────────────────────────────────────────
def word_freq(arts):
    freq = collections.Counter()
    for a in arts:
        for _, ls in a["blocks"]:
            for t in ls:
                freq.update(re.findall(r"[\w'-]+", t.lower()))
    return freq


def join_lines(ls, freq):
    """Lines → one string, rejoining words hyphenated at a line end unless the hyphen belongs."""
    out = ""
    for t in ls:
        if not t:
            continue
        m = re.search(r"(\S+)-$", out)
        if m and (re.match(rf"[{LOWER}]", t) or (re.search(rf"[{CAPS}]{{2}}-$", out) and re.match(rf"[{CAPS}]{{2}}", t))):
            a, b = m.group(1), re.match(r"(\S+)", t).group(1)
            wa, wb = re.sub(r"[^\w-]", "", a.lower()), re.sub(r"\W", "", b.lower())
            out = out + t if "-" in wa or freq.get(wa + "-" + wb, 0) > freq.get(wa + wb, 0) else out[:-1] + t
        else:
            out += (" " if out else "") + t
    return out


# Scripture as NSH prints it: Authorized Version names, Roman chapters, "I Cor. vi. 19, xii. 4".
AV = {
    "gen": "Genesis", "ex": "Exodus", "exod": "Exodus", "lev": "Leviticus", "num": "Numbers",
    "deut": "Deuteronomy", "josh": "Joshua", "judges": "Judges", "judg": "Judges", "ruth": "Ruth",
    "i sam": "1 Samuel", "ii sam": "2 Samuel", "i kings": "1 Kings", "ii kings": "2 Kings",
    "i chron": "1 Chronicles", "ii chron": "2 Chronicles", "ezra": "Ezra", "neh": "Nehemiah",
    "esth": "Esther", "job": "Job", "ps": "Psalm", "psalm": "Psalm", "prov": "Proverbs",
    "eccl": "Ecclesiastes", "eccles": "Ecclesiastes", "cant": "Song of Solomon", "isa": "Isaiah",
    "jer": "Jeremiah", "lam": "Lamentations", "ezek": "Ezekiel", "dan": "Daniel", "hos": "Hosea",
    "joel": "Joel", "amos": "Amos", "obad": "Obadiah", "jonah": "Jonah", "mic": "Micah",
    "nah": "Nahum", "hab": "Habakkuk", "zeph": "Zephaniah", "hag": "Haggai", "zech": "Zechariah",
    "mal": "Malachi", "matt": "Matthew", "mark": "Mark", "luke": "Luke", "john": "John",
    "acts": "Acts", "rom": "Romans", "i cor": "1 Corinthians", "ii cor": "2 Corinthians",
    "gal": "Galatians", "eph": "Ephesians", "phil": "Philippians", "col": "Colossians",
    "i thess": "1 Thessalonians", "ii thess": "2 Thessalonians", "i tim": "1 Timothy",
    "ii tim": "2 Timothy", "tit": "Titus", "titus": "Titus", "philem": "Philemon", "heb": "Hebrews",
    "jas": "James", "i pet": "1 Peter", "ii pet": "2 Peter", "i john": "1 John", "ii john": "2 John",
    "iii john": "3 John", "jude": "Jude", "rev": "Revelation",
}
_ROM = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}
AV_RE = re.compile(r"\b((?:I{1,3}|[123])\s+)?([A-Z][a-z]{1,6})\.?\s+([ivxlc]{1,8})\.\s*(\d{1,3})\b")


def _unroman(r):
    n = 0
    for a, b in zip(r, r[1:] + " "):
        v = _ROM[a]; n += -v if b != " " and _ROM.get(b, 0) > v else v
    return n


def scripture(s):
    """Link verse citations in escaped text (no tags in it)."""
    out, pos = [], 0
    for m in AV_RE.finditer(s):
        if m.start() < pos:
            continue
        pre = (m.group(1) or "").strip().replace("1", "i").replace("2", "ii").replace("3", "iii").lower()
        name = AV.get((pre + " " + m.group(2).lower()).strip())
        ch = _unroman(m.group(3))
        if not name or not 0 < ch < 151:
            continue
        out.append(s[pos:m.start()])
        out.append(f'<a class="ref" data-ref="{name} {ch}:{m.group(4)}">{m.group(0)}</a>')
        pos = m.end()
        while True:                                   # "xv. 18, xx. 7" after it: the same book
            mm = re.compile(r"(,\s*|;\s*)([ivxlc]{1,8})\.\s*(\d{1,3})\b").match(s, pos)
            if not mm or not 0 < _unroman(mm.group(2)) < 151:
                break
            out.append(mm.group(1))
            out.append(f'<a class="ref" data-ref="{name} {_unroman(mm.group(2))}:{mm.group(3)}">'
                       f'{mm.group(0)[len(mm.group(1)):]}</a>')
            pos = mm.end()
    out.append(s[pos:])
    return "".join(out)


SEE = re.compile(r"\b([Ss]ee(?: also)?)\s+([^.()]{3,160}?)(?=[.)]|$)")


def cross_refs(s, link):
    """'See VESTMENTS AND INSIGNIA, ECCLESIASTICAL; MASS.' and 'Mellitus (q.v.)' → link markers."""
    def one(seg):
        lead = len(seg) - len(seg.lstrip())
        core = seg.strip()
        # drop section pointers: ", I., § 5", ", III., 2"
        name = re.sub(r"(,\s*(?:[IVX]+\.|\d+|§+\s*\d+(?:-\d+)?|vol\.[^,]*|p\.[^,]*))+\s*$", "", core)
        parts = [p.strip() for p in name.split(",")]
        for n in range(len(parts), 0, -1):
            hit = link(", ".join(parts[:n]))
            if hit:
                text = ", ".join(parts[:n])
                k = core.find(text)
                if k == 0:
                    return " " * lead + f"\x01={hit}\x02{text}\x01\x02" + core[len(text):]
        return seg

    def rep(m):
        return m.group(1) + " " + ";".join(one(seg) for seg in m.group(2).split(";"))
    s = SEE.sub(rep, s)

    def qv(m):
        words = m.group(1).split()
        for n in range(min(6, len(words)), 0, -1):
            phrase = " ".join(words[-n:])
            hit = link(phrase)
            if hit:
                head = " ".join(words[:-n])
                return (head + " " if head else "") + f"\x01={hit}\x02{phrase}\x01\x02" + m.group(2)
        return m.group(0)
    return re.sub(r"((?:[A-ZÀ-Þ][\w’'.-]*\s+){0,5}[A-ZÀ-Þ][\w’'.-]*)(\s*\(q\.v\.\))", qv, s)


def _text_html(t, link):
    h = html.escape(re.sub(r"\bS[ce][ce](?=\s+[A-Z])", "See", re.sub(r"\s+", " ", t)).strip(), quote=False)
    h = cross_refs(h, link)
    return scripture(h)


def article_html(a, freq, link):
    out = []
    first = True
    for kind, ls in a["blocks"]:
        t = join_lines(ls, freq)
        if not t.strip(" .,;:"):
            continue
        if kind == "p":
            body = _text_html(t, link)
            if first:
                body = f"<strong>{html.escape(a['raw'], quote=False)}</strong> " + body
                first = False
            out.append(f"<p>{body}</p>")
        elif kind == "side":
            out.append(f"<h5>{html.escape(t, quote=False)}</h5>")
        elif kind == "sec":
            out.append(f"<h4>{html.escape(t, quote=False)}</h4>")
        elif kind == "sign":
            out.append(f'<p class="enc-sign">{html.escape(t, quote=False)}</p>')
        elif kind == "bib":
            out.append(f'<p class="enc-bib">{_text_html(t, link)}</p>')
    if first:
        out.insert(0, f"<p><strong>{html.escape(a['raw'], quote=False)}</strong></p>")
    for n, ls in enumerate(a["notes"], 1):
        out.append(f'<p class="enc-note"><sup>*</sup> {_text_html(join_lines(ls, freq), link)}</p>')
    return "".join(out)

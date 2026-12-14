"""Wave 2 of the library expansion, batch B: Christianity and Islam from scanned books.

    python -I scripts/import-library-islam-ocr.py build [ID ...]
    python -I scripts/import-library-islam-ocr.py check [ID ...]   (build into scratchpad only)
    python -I scripts/import-library-islam-ocr.py list

These works have no clean electronic text, only archive.org scans. Their OCR text
(`<identifier>_djvu.txt`, cached in scratchpad/library-sources/archive/) is cleaned by the
pipeline in scripts/import-scanned-works.py (`clean_ocr`: running heads, page numbers and
footnotes out, broken words and paragraphs rejoined, OCR letter confusions corrected against
the library's vocabulary), then cut into chapters here, work by work, at the book's own
heading lines. Footnotes are left out (the OCR cannot tie them back to their calls); each
edition line says so. Where a book has two scans, the cleaner OCR was used.

Muslim authors carry tradition "muslim"; a polemic carries a `perspective` line (plan §5,
balance rule).

Plan: docs/plans/library-quality-and-expansion.md §5, wave 2. Every edition is pre-1931.
"""
import importlib.util
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "scripts", file))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


sw = _load("sw", "import-scanned-works.py")
isl = _load("isl", "import-library-islam.py")
esc, plain, heading_case = sw.esc, sw.plain, sw.heading_case
roman = isl.roman
OUT = os.path.join(sw.LIB, "html")


# ── helpers ──────────────────────────────────────────────────────────────────────────────────
_RAW = {}


def lines(fn, a, b=None):
    """Lines a … b-1 (1-based, as `grep -n` shows them) of a cached OCR text."""
    if fn not in _RAW:
        _RAW[fn] = open(os.path.join(sw.CACHE, fn), encoding="utf-8").read().replace("\r", "").split("\n")
    return "\n".join(_RAW[fn][a - 1:(b - 1 if b else None)])


def prefoot(text):
    """Footnote marks the OCR read as quotes or symbols (' > » ® °) become "*", so that
    clean_ocr knows the block for a footnote."""
    return re.sub(r"(?m)(?<=\n\n)\s*(?:['>»®°•■]|\*\*?|\d{1,2}[)\]])\s+(?=[A-Z(])", "* ", "\n\n" + text)[2:]


def paras(body, drop=()):
    out = []
    for p in sw.clean_ocr(prefoot(body)):
        if len(p) <= 1 or any(d.search(p) if hasattr(d, "search") else re.search(d, p) for d in drop):
            continue
        out.append("<p>" + esc(p) + "</p>")
    return out


def split(text, pat):
    return sw.chapters(text, pat)


def head_lines(body, ratio=0.6, max_lines=6):
    """The title at the head of a chapter (its lines up to the first blank line, when they are
    mostly capitals), and the rest."""
    ls = body.lstrip("\n").split("\n")
    i = 0
    while i < len(ls) and not ls[i].strip():
        i += 1
    j = i
    while j < len(ls) and ls[j].strip() and j - i < max_lines:
        j += 1
    t = " ".join(l.strip() for l in ls[i:j])
    letters = [c for c in re.sub(r"[({][^)]*\)", "", t) if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) >= ratio and len(t) < 400:
        return t, "\n".join(ls[j:])
    return "", body


def head_blocks(body, max_blocks=3, max_lines=3):
    """A title set in small capitals, which the OCR gives as one to three short blocks (often
    lower case); the first block of three or more lines is the text."""
    blocks = re.split(r"\n\s*\n", body.strip("\n"))
    t = []
    for b in blocks[:max_blocks]:
        ls = [l for l in b.split("\n") if l.strip()]
        if len(ls) > max_lines:
            break
        t.append(" ".join(l.strip() for l in ls))
        if re.search(r"[.;:!?]\W{0,3}$", t[-1]) and not re.search(r"[;,]$", t[-1]):
            break
    rest = "\n\n".join(blocks[len(t):])
    return " ".join(t), rest


def title(s, fixes=()):
    s = re.sub(r"\s+", " ", s).strip(" .,;:!").rstrip("'’").replace("<", "'").replace("{", "(")
    s = re.sub(r"(\w)- (\w)", r"\1\2", s)
    core = re.sub(r"\([^)]*\)", "", s)
    if sum(c.isupper() for c in core) > sum(c.islower() for c in core):
        s = s.upper()
    s = heading_case(s)
    v = sw.vocab()
    s = re.sub(r"[A-Za-z][A-Za-z0-9}$]+", lambda m: sw.fix_word(m.group(0), v), s)
    for a, b in fixes:
        s = re.sub(a, b, s)
    return s


def h3(t):
    return f"<h3>{esc(t)}</h3>"


def grouped(chs, n, label):
    """Many short chapters → sections of n chapters each, every chapter an <h3>."""
    secs = []
    for k in range(0, len(chs), n):
        part = chs[k:k + n]
        a, b = part[0][0], part[-1][0]
        blocks = []
        for num, t, bl in part:
            blocks += [h3(f"{num}. {t}" if t else f"Chapter {num}")] + bl
        secs.append(sw.section(f"{label}Chapters {a}–{b}" if a != b else f"{label}Chapter {a}", blocks))
    return secs


def write(wid, secs, words=None):
    text = "\n\n".join(secs) + "\n"
    for a, b in {**sw.OCR_WORDS, **(words or {})}.items():
        text = text.replace(a, b) if not a.startswith("re:") else re.sub(a[3:], b, text)
    text = sw.ws.rejoin(text)
    open(os.path.join(OUT, f"{wid}.html"), "w", encoding="utf-8", newline="\n").write(text)
    n = len(plain(text).split())
    print(f"{wid}: {len(secs)} sections, {n:,} words, {text.count('<h3>')} sub-headings")
    return len(secs)


# a footnote clean_ocr did not catch: a short paragraph that opens with a note number or mark
FOOT_LEFT = [r"^(?=.{0,1200}$)(?:\d{1,2}|[*§†])\s+\S"]


def _junk(p):
    """OCR of Arabic or Persian script, a picture or a smudge: few real words."""
    if len(p) > 600:
        return False
    v = sw.vocab()
    ws = re.findall(r"[A-Za-z]+", p)
    real = [w for w in ws if len(w) > 1 and v[w.lower()] >= 3]
    return len(real) < max(2, 0.6 * len(ws))


def skip_junk_lines(body):
    """Drop the lines at a chapter's head before its first line of real text: an epigraph in
    Arabic or Persian script, a vignette, a title the OCR scattered."""
    v = sw.vocab()
    ls = body.split("\n")
    for i, l in enumerate(ls):
        toks = [re.sub(r"^\W+|\W+$", "", t) for t in l.split()]
        real = [t for t in toks if re.fullmatch(r"[A-Za-z][a-z]+(?:['’-][a-z]+)?", t) and v[t.lower()] >= 3]
        if len(real) >= 5 and len(real) >= 0.85 * len([t for t in toks if t]):
            return "\n".join(ls[i:])
    return body


def restore_head(body, other_fn, max_lines=3):
    """A chapter whose first lines the scan lost under its epigraph: take them from the other
    scan of the same book — the real-text lines just before this copy's first line there."""
    body = skip_junk_lines(body)
    first = body.lstrip("\n").split("\n")[0].strip()
    if other_fn not in _RAW:
        lines(other_fn, 1, 2)
    other = _RAW[other_fn]
    key = re.sub(r"\W+", "", first.lower())[:40]
    for i, l in enumerate(other):
        if key and re.sub(r"\W+", "", l.lower()).startswith(key):
            got, j = [], i - 1
            while j >= 0 and len(got) < max_lines and (other[j].strip() or not got):
                if other[j].strip():
                    if _junk(other[j]) or len(other[j].split()) < 4:
                        break
                    got.insert(0, other[j].strip())
                j -= 1
            return "\n".join(got + [body.lstrip("\n")])
    return body


class _Junk:
    """A `drop` entry that is a test rather than a pattern."""
    def search(self, p):
        return _junk(p)


JUNK = [_Junk()]


# ── Usamah ibn Munqidh, tr. Hitti (1929) ─────────────────────────────────────────────────────
def run_in_heads(blocks):
    """Hitti's paragraph headings ("Zanki's victory near Qinnasrin. — In the course …")."""
    return [re.sub(r"^<p>((?:[A-Z‘'\"]|&#x27;)[^<]{3,110}?[.!?:]) ?[—–-]{1,2} ?(?=\S)",
                   r"<p><strong>\1</strong> — ", b) for b in blocks]


def build_usamah(wid):
    fn = "arabsyriangentle00usma.txt"
    secs = [sw.section("Introduction (by the translator)", paras(lines(fn, 505, 1470), drop=FOOT_LEFT))]
    parts = [("", 1520, 10244), ("Anecdotes: ", 10257, 11146), ("Hunting: ", 11153, 12821)]
    for pi, (pname, a, b) in enumerate(parts):
        body = lines(fn, a, b)
        chs = split(body, r"^\s*[0-9]{0,2}[.,]\s+[A-Z‘’', -]{8,}[!1]?\s*$")
        pre = body[:body.find(chs[0][0])] if chs else ""
        lead = run_in_heads(paras(pre, drop=FOOT_LEFT)) if pre.strip() else []
        for k, (head, text) in enumerate(chs):
            t = re.sub(r"^\s*[0-9.,]+\s+", "", head).rstrip("!1 ")
            if "WILD" in t and not t.endswith("ANIMALS"):
                t += " ANIMALS"
                text = re.sub(r"^\s*ANIMALS\s*\n", "", text.lstrip("\n"))
            blocks = run_in_heads(paras(text, drop=FOOT_LEFT))
            if k == 0 and lead:
                blocks = lead + blocks
            secs.append(sw.section(f"{k + 1}. {title(t)}" if not pname else pname + title(t), blocks))
    return write(wid, secs, {"Usimah": "Usamah", "Usdmah": "Usamah", "Usaimah": "Usamah",
                             "Usadmah": "Usamah", "UsAmah": "Usamah", "Nir-al-Din": "Nur-al-Din",
                             "codperation": "cooperation", "al-Zdfir": "al-Zafir"})


# ── Baha ad-Din, Life of Saladin, PPTS (1897) ────────────────────────────────────────────────
SALADIN_WORDS = {      # the scan reads a long vowel's accent as "&", "4" or a capital letter
    r"re:(?<=[A-Za-z])(?:&amp;|4)(?=[a-z])": "a", r"re:\bi(\d)(st|nd|rd|th)\b": r"1\1\2",
    r"re:(\d)ist\b": r"\g<1>1st", r"re:-D[!ftl1I]n\b": "-Din", "MeIek": "Melek", "eUMelek": "el-Melek",
    r"re:(?<=[a-z])[OQC](?=[a-z])": "u", "SaUh": "Salah", "Salih ed-Din": "Salah ed-Din"}


def chapters_of(text, fixes=()):
    """'CHAPTER N.' lines → [(roman, title, blocks)], numbered in order (the OCR mangles numerals)."""
    out = []
    for k, (head, body) in enumerate(split(text, r"^\s*CHAPTER\b.*$")):
        t, rest = head_blocks(body)
        t = re.sub(r"[\^*]|(?<=[A-Za-z])\d(?=[.,;\s]|$)|(?<=\.)[a-z\d]$", "", t).upper()
        out.append((roman(k + 1), title(t, fixes), paras(rest, drop=FOOT_LEFT)))
    return out


def build_saladin(wid):
    fn = "lifesaladin00condgoog.txt"
    secs = [sw.section("Introduction (by C. W. Wilson)", paras(lines(fn, 1096, 2215), drop=FOOT_LEFT)),
            sw.section("The Author's Preface", paras(lines(fn, 2216, 2318), drop=FOOT_LEFT))]
    p1 = lines(fn, 2323, 4200)
    first = re.search(r"(?m)^\s*CHAPTER\b", p1).start()
    blocks = paras(p1[:first], drop=FOOT_LEFT)
    for num, t, bl in chapters_of(p1[first:], SALADIN_FIX):
        blocks += [h3(f"{num}. {t}")] + bl
    secs.append(sw.section("Part I. His Birth, Character and Virtues", blocks))
    p2 = lines(fn, 4205, 19801)
    secs += grouped(chapters_of(p2, SALADIN_FIX), 12, "Part II, ")
    return write(wid, secs, SALADIN_WORDS)


def _name(m):
    return m.group(1).lower() + "-" + m.group(2) + m.group(3).upper()


SALADIN_FIX = [
    (r"\b(E[dlsnzrt]|Esh|Ed)-(['‘]?)([a-z])", _name),
    (r"-D[!ftl1Ic]?[nkr]\b", "-Din"), (r"\bOk\b", "of"), (r"\bDkath\b", "Death"),
    (r"Battlk Hetwken", "Battle between"), (r"Sult\.vn", "Sultan"), (r"Goncerning", "Concerning"),
    (r"W'e\b", "We"), (r"F0u\(;ht", "Fought"), (r"Beir0t", "Beirut"), (r"Egvpt", "Egypt"),
    (r"Jun'ction", "Junction"), (r"Sfa'eral", "Several"), (r"Durin\(;", "During"),
    (r"Intervau", "Interval"), (r"Depaktuke", "Departure"), (r"Sidox", "Sidon"),
    (r"Lkaves", "Leaves"), (r"Melkk Kl-", "Melek el-"), (r"Ascalox", "Ascalon"),
    (r"Allegl\S*xe", "Allegiance"), (r"Amijassadok", "Ambassador"), (r"\bSelf ", "Seif "),
    (r"\bConxxusion", "Conclusion"), (r"\(avctb\)", "(Ayub)"), (r"\(shirkch\)", "(Shirkuh)"),
    (r"\bUrox\b", "upon"), (r"Dm Ati I", "Death"), (r"Arncn", "Arnun"),
    (r"(?<=\w)[*\\]s\b", "'s"), (r"ed-Dfns\b", "ed-Din's"), (r"\bNer ed-Din", "Nur ed-Din"),
    (r"Mahmod", "Mahmud"), (r"Marqiis", "Marquis"), (r"Va[un]\.v", "Yaba"), (r"Beit-ncba", "Beit-Nuba"),
    (r"Elmanscr", "el-Mansur"), (r",a\.d\. Ii74-ii75\)", "(A.D. 1174–1175)"),
    (r",\d", ","), (r" -([a-z])", lambda m: " — " + m.group(1).upper()),
    (r"(?<!\w)(['‘\[])([a-z])", lambda m: m.group(1) + m.group(2).upper()),
    (r"([.!?] |\()([a-z])", lambda m: m.group(1) + m.group(2).upper()), (r" ([,;:])", r"\1"), (r"\s+—\s*$", ""), (r"^(.)", lambda m: m.group(1).upper()),
]


def by_lines(fn, starts, end):
    """The text between given heading lines: [(first heading line, body)]."""
    out = []
    for k, a in enumerate(starts):
        b = starts[k + 1] if k + 1 < len(starts) else end
        out.append((lines(fn, a, a + 1).strip(), lines(fn, a + 1, b)))
    return out


# ── Ibn Battuta, Travels in Asia and Africa, tr. Gibb (1929) ─────────────────────────────────
BATTUTA_TITLES = [
    "Tangier to Mecca: North Africa, Egypt and Syria",
    "From Mecca to Iraq and Persia",
    "Yemen, East Africa and the Persian Gulf",
    "Asia Minor and the Lands of the Golden Horde",
    "Constantinople, Khwarizm, Transoxiana and Afghanistan",
    "Sind and Delhi",
    "In the Service of the Sultan of Delhi",
    "The Embassy to China: Malabar and the Maldive Islands",
    "Ceylon, Coromandel and Bengal",
    "Sumatra and the Voyage to China",
    "China",
    "The Return Home",
    "Spain",
    "The Journey to the Negrolands",
]


def build_battuta(wid):
    fn = "travelsinasiaafr0000ibnb.txt"
    blocks = []
    for k, (head, body) in enumerate(by_lines(fn, [255, 957, 1456], 2180)):
        t = {0: "Ibn Battuta and His Work", 1: "The Historical Background of Ibn Battuta's Travels",
             2: "The Religious Background of Ibn Battuta's Travels"}[k]
        body = re.sub(r"^\s*TRAVELS\s*\n", "", body.lstrip("\n"))
        blocks += [h3(f"{k + 1}. {t}")] + paras(body, drop=FOOT_LEFT + JUNK)
    secs = [sw.section("Introduction (by H. A. R. Gibb)", blocks)]
    starts = [2197, 3958, 5214, 5996, 7998, 8683, 10052, 11261, 12145, 12617, 13040, 13896, 14323, 14592]
    for k, (head, body) in enumerate(by_lines(fn, starts, 15730)):
        book = "Book I" if k < 5 else "Book II"
        secs.append(sw.section(f"{book}, Chapter {roman(k + 1)}. {BATTUTA_TITLES[k]}",
                               paras(body, drop=FOOT_LEFT + JUNK)))
    return write(wid, secs, {"<p>I terr ": "<p>I left ", "<p>Arter ": "<p>After ", "<p>Wuewn ": "<p>When ",
                             "<p>Tur king": "<p>The king", "<p>Tue ": "<p>The ", "<p>Firreen ": "<p>Fifteen ",
                             "<p>WuEN ": "<p>When ", "<p>Arrer ": "<p>After ", "Tlie ": "The ",
                             r"re:(?<=[a-z])4(?=[a-z])": "a"})


# ── Ameer Ali, The Spirit of Islam (1922) ────────────────────────────────────────────────────
def build_ameer_ali(wid):
    fn = "spiritofislmhist0000alis.txt"
    secs = [sw.section("Introduction", paras(restore_head(lines(fn, 781, 3620), "dli.ernet.4773.txt"),
                                             drop=FOOT_LEFT + JUNK))]
    parts = [("Part I", [3621, 5593, 6094, 6327, 6827, 7730, 8138, 8555, 8986, 9661], 10200),
             ("Part II", [10206, 11327, 12803, 13610, 14483, 16268, 16766, 17838, 21266, 23359, 25884], 27134)]
    fixed = {("Part I", 3): "The Hostility of the Koreish and the Jews",
             ("Part II", 5): "Bondage (Slavery)",
             ("Part II", 7): "The Political Divisions and Schisms of Islam"}
    for pname, starts, end in parts:
        for k, (head, body) in enumerate(by_lines(fn, starts, end)):
            t, rest = head_lines(body, max_lines=3)
            t = fixed.get((pname, k)) or title(t)
            secs.append(sw.section(f"{pname}, Chapter {roman(k + 1)}. {t}",
                                   paras(restore_head(rest, "dli.ernet.4773.txt"), drop=FOOT_LEFT + JUNK)))
    return write(wid, secs, {"<p>N certain": "<p>In certain", "<p>E have already": "<p>We have already",
                             "<p>i NHE ": "<p>The ", "<p>T this time": "<p>At this time",
                             "<p>HE idea": "<p>The idea", "<p>I IKE all": "<p>Like all",
                             # openings lost in both scans, read from the page images
                             "<p>already suffered were still formidable": "<p>The Jewish tribes, in spite "
                             "of the reverses they had already suffered, were still formidable",
                             "<p>[Dents this year,! as in": "<p>During this year, as in",
                             r"re:<p>Ay je [^<]*</p>\s*<p>O every": "<p>To every",
                             "<p>of modern Persian literature": "<p>The mystical philosophy which forms the "
                             "life and soul of modern Persian literature",
                             " \\ \\) devotion to knowledge": " devotion to knowledge",
                             r"re:<p>T HESE ": "<p>These ",
                             r"re:<p>([A-Z]) ([A-Z]{2,}|[A-Z](?= [a-z]))\b": lambda m: "<p>" + (m.group(1) + m.group(2)).capitalize()})


def drop_noise_lines(text):
    """Lines with no real word at all (a smudge, a margin mark: "J CJ? J", "-A *-^")."""
    v = sw.vocab()
    keep = []
    for l in text.split("\n"):
        s = l.strip()
        if s and not re.fullmatch(r"[\divxlcIVXLC.\[\]() ]+", s) \
                and not any(v[w.lower()] >= 3 for w in re.findall(r"[A-Za-z]{3,}", s)):
            continue
        keep.append(l)
    return "\n".join(keep)


def subsplit(body, pat, first=1):
    """A chapter cut at its numbered sub-heading lines ("2. Urban's plea for a Crusade."), taking
    a line only when its number is the next one expected (the OCR reads 1 as I, l or i). A
    heading whose bracketed dates wrap onto the next line takes that line too."""
    out, cur, k = [], [], first
    head = None
    ls = body.split("\n")
    i = 0
    while i < len(ls):
        l = ls[i]
        m = re.match(pat, l)
        if m:
            n = re.sub(r"[Ilit]", "1", m.group(1)).replace("o", "0")
            if n.isdigit() and int(n) == k:
                t = m.group(2).strip()
                while (t.count("(") > t.count(")") or not re.search(r"[.)]$", t)) \
                        and i + 1 < len(ls) and ls[i + 1].strip() and len(t) < 240:
                    i += 1
                    nxt = ls[i].strip()
                    if t.endswith("-"):
                        t = t[:-1] + ("–" if t[-2:-1].isdigit() else "") + nxt
                    else:
                        t += " " + nxt
                out.append((head, "\n".join(cur)))
                head, cur, k = (k, t.rstrip(".")), [], k + 1
                i += 1
                continue
        cur.append(l)
        i += 1
    out.append((head, "\n".join(cur)))
    return out


# ── Zwemer, Raymund Lull (1902) ──────────────────────────────────────────────────────────────
LULL_TITLES = ["Europe and the Saracens in the Thirteenth Century", "Raymund Lull's Birthplace and Early Life",
               "The Vision and Call to Service", "Preparation for the Conflict", "At Montpellier, Paris, and Rome",
               "His First Missionary Journey to Tunis", "Other Missionary Journeys",
               "Raymund Lull as Philosopher and Author", "His Last Missionary Journey and His Martyrdom",
               "“Who Being Dead yet Speaketh”"]


def build_lull(wid):
    fn = "raymundlullfirst0000samu.txt"
    secs = [sw.section("Introduction (by Robert E. Speer)", paras(lines(fn, 147, 419), drop=FOOT_LEFT + JUNK)),
            sw.section("Preface", paras(lines(fn, 420, 477), drop=FOOT_LEFT + JUNK))]
    starts = [477, 1041, 1443, 1913, 2459, 2982, 3504, 4057, 4667, 5166]
    for k, (head, body) in enumerate(by_lines(fn, starts, 5462)):
        _, rest = head_lines(body, max_lines=4)
        rest = re.sub(r"^\s*\(A\.\s*D\.[^)]*\)\s*\n", "", rest.lstrip("\n"))
        secs.append(sw.section(f"Chapter {roman(k + 1)}. {LULL_TITLES[k]}", paras(rest, drop=FOOT_LEFT + JUNK)))
    return write(wid, secs)


# ── Pfander, Mizan ul Haqq, tr. Weakley (1866) ───────────────────────────────────────────────
MIZAN = [
    ("Part I", 582, [605, 690, 1026], 1582, [
        "The Books Current among Christians, the Old and New Testaments, Declared by the Koran to Be "
        "Divine Revelations",
        "The Old and New Testaments Never at Any Time Abrogated",
        "Those Holy Books Proved to Have Been Neither Corrupted nor Changed"]),
    ("Part II", 1582, [1920, 1981, 2310, 2823, 3139, 3402, 3695], 4008, [
        "The Attributes of God, and His Holy Will Concerning Mankind",
        "The Primitive Condition of Man; His Present Fallen State; and the State of Holiness and "
        "Happiness Which It Is Necessary That He Should Attain",
        "The Salvation Which Has Been Wrought Out by Christ",
        "How Man May Obtain the Blessings of This Salvation",
        "The Life and Conduct of a True Christian",
        "Several Arguments to Show That the Old and New Testaments Are the Word of God",
        "The Manner in Which Christianity Was Spread at the First"]),
    ("Part III", 4008, [4093, 4401, 4536, 5321, 6266], 6726, [
        "The Assertion of the Mohammedans, That in the Old and New Testaments the Mission of Mohammed "
        "Is Foretold, Examined",
        "Can the Language and Style of the Koran Be Accepted as Proof That It Is the Word of God?",
        "The Character of the Contents of the Koran",
        "The Personal Character of Mohammed",
        "The Manner in Which Islamism Was Spread"]),
]
MIZAN_PARTS = {"Part I": "The Scriptures of the Old and New Testaments Neither Abrogated nor Corrupted",
               "Part II": "On the Doctrines of the Old and New Testaments",
               "Part III": "The Claims of Mohammed to Be the Prophet of God, and of the Koran to Be the "
                           "Word of God, Considered"}
MIZAN_DROP = FOOT_LEFT + JUNK + [r"^(?:This Part|This part)\b", r"^Chap[.,] [IVX]+", r"^MIZAN UL HAQQ"]


def build_mizan(wid):
    fn = "mizanulhaqqorba00pfangoog.txt"
    secs = [sw.section("Introduction", paras(lines(fn, 100, 578), drop=MIZAN_DROP))]
    for pname, pstart, starts, end, titles in MIZAN:
        lead = lines(fn, pstart, starts[0])
        _, lead = head_lines(re.sub(r"^\s*PART [IV]+\.\s*\n", "", lead.lstrip("\n")), max_lines=3)
        lead_blocks = paras(lead, drop=MIZAN_DROP)
        for k, (head, body) in enumerate(by_lines(fn, starts, end)):
            _, rest = head_lines(body, max_lines=4)
            blocks = paras(rest, drop=MIZAN_DROP)
            if k == 0:
                blocks = [f"<p><em>{esc(pname)}: {esc(MIZAN_PARTS[pname])}.</em></p>"] + lead_blocks + \
                         ([h3(f"Chapter I. {titles[0]}")] if lead_blocks else []) + blocks
            secs.append(sw.section(f"{pname}, Chapter {roman(k + 1)}. {titles[k]}", blocks))
    return write(wid, secs, {"Gk>spel": "Gospel", "wGte": "were"})


# ── The Apology of al-Kindy, tr. Muir (SPCK, 1911 reprint of the 1887 2nd edition) ───────────
def build_kindy(wid):
    fn = "ldpd_7746463_000.txt"
    secs = [sw.section("Preface (by William Muir)", paras(lines(fn, 69, 347), drop=FOOT_LEFT + JUNK)),
            sw.section("An Essay on Its Age and Authorship (by William Muir)",
                       paras(drop_noise_lines(lines(fn, 556, 1654)), drop=FOOT_LEFT + JUNK))]
    # the running heads of the right-hand pages name the topic: a new head starts a sub-heading
    a, b = 1658, 5294
    cuts = [(a, "The Letter of Abdallah the Hashimite")]
    last = None
    for i in range(a, b):
        l = lines(fn, i, i + 1).strip()
        m = re.fullmatch(r"([A-Z][A-Z ;:,'’.]{5,}?)[.,]?\s*[\dIJS ]{0,6}", l)
        if not m or "APOLOGY OF" in l or "APQLOGY" in l:
            continue
        t = re.sub(r"\s*([;:])\s*", r"\1 ", m.group(1)).strip(" .,")
        t = re.sub(r"\bCO ?R ?AN\b|\bGORAN\b", "CORAN", t)
        if t != last:
            cuts.append((i, title(t)))
            last = t
    blocks = []
    for k, (i, t) in enumerate(cuts):
        j = cuts[k + 1][0] if k + 1 < len(cuts) else b
        blocks += [h3(t)] + paras(drop_noise_lines(lines(fn, i + (k > 0), j)), drop=FOOT_LEFT + JUNK)
    secs.append(sw.section("The Apology of al-Kindy (abridged by Muir)", blocks))
    return write(wid, secs, {"HAsmMiTEto": "", "Al M&mun": "Al Mamun"})


# ── Dozy, Spanish Islam, tr. Stokes (1913) ───────────────────────────────────────────────────
DOZY_BOOKS = [("Book I", "The Civil Wars", 1413, 11807), ("Book II", "Christians and Renegades", 11807, 20734),
              ("Book III", "The Khalifate", 20734, 30081), ("Book IV", "The Petty Tyrants", 30081, 37405)]


def build_dozy(wid):
    fn = "spanishislamhis00dozy.txt"
    secs = [sw.section("The Author's Preface", paras(lines(fn, 1322, 1413), drop=FOOT_LEFT + JUNK))]
    for bname, btitle, a, b in DOZY_BOOKS:
        chs = split(lines(fn, a, b), r"^\s*CHAPTER\s+\S+\s*$")
        for k, (head, body) in enumerate(chs):
            t, rest = head_lines(body, max_lines=3)
            blocks = paras(rest, drop=FOOT_LEFT + JUNK)
            if k == 0:
                blocks = [f"<p><em>{esc(bname)}: {esc(btitle)}</em></p>"] + blocks
            t = DOZY_TITLES.get((bname, k)) or title(t, DOZY_FIX)
            secs.append(sw.section(f"{bname}, Chapter {roman(k + 1)}. {t}", blocks))
    return write(wid, secs)


DOZY_FIX = [(r"\b(Abd|Ibn|Abu|Al|Ha|Er)-([a-z])", lambda m: m.group(1) + "-" + m.group(2).upper()),
            (r"-er-([a-z])", lambda m: "-er-" + m.group(1).upper()),
            (r"(?<![\w])'([a-z])", lambda m: "'" + m.group(1).upper()), (r"Ha-Levi", "ha-Levi"),
            (r"Abu L-Fotuh", "Abu-l-Fotuh"), (r"Hafstjn", "Hafsun"), (r"\bFolei\b", "Polei"),
            (r"Fltimids", "Fatimids"), (r"Ibn Abl", "Ibn Abi"), (r"Almanzok", "Almanzor"),
            (r"Tashifln", "Tashifin"), (r"Santiago De\b", "Santiago de"), (r"VI— ", "VI — "),
            (r"\(Continued\)", "(continued)"), (r"^' ", "'"), (r"-Er-r", "-er-R"),
            (r"Abu L-[Ff]otuh", "Abu-l-Fotuh")]
DOZY_TITLES = {("Book I", 12): "'Abd-er-Rahman's Wanderings"}


# ── Krey, The First Crusade: The Accounts of Eye-Witnesses and Participants (1921) ───────────
KREY_TITLES = ["The Summons", "The March to Constantinople", "Alexius and the Crusaders",
               "From Nicaea to Antioch", "Kerbogha and the Finding of the Lance", "Dissension among the Leaders",
               "Capture of Jerusalem"]


KREY_FIX = [(r" pica ", " plea "), (r"court\. May", "court (May"), (r"October\. 1097", "October, 1097"), (r"la\\s\b", "lays"), (r"vieiv", "view"), (r"Baldzvin", "Baldwin"),
            (r"Alexins", "Alexius"), (r"\^", ""), (r"(?<=[\s(])i(?=[,.)\s(])", "1"), (r"(?<=\d)i\b", "1"),
            (r"\s*—\s*", "–"), (r"\.\s*\(", " ("), (r"\.\)$", ")"), (r"\)\.$", ")"), (r",\s*\(", " (")]


def krey_blocks(text):
    out = []
    for p in paras(text, drop=FOOT_LEFT + JUNK):
        out.append(re.sub(r"^<p>\(([A-Z][\w .’'&;-]{1,40}?)\.?\)\s*", r"<p><strong>(\1.)</strong> ", p))
    return out


def build_krey(wid):
    fn = "firstcrusade00krey.txt"
    secs = [sw.section("Introduction (by August C. Krey)", paras(lines(fn, 213, 1231), drop=FOOT_LEFT + JUNK)),
            sw.section("Prologue", krey_blocks(lines(fn, 1232, 1291)))]
    starts = [1291, 2251, 3476, 5576, 8049, 9631, 12036]
    for k, (head, body) in enumerate(by_lines(fn, starts, 13914)):
        _, rest = head_lines(body, max_lines=1, ratio=0.0)          # the chapter's title line
        blocks = []
        for sub, chunk in subsplit(rest, r"^\s*(\d{1,2}|[IVli]{1,2}|[tli]o)\.\s+([A-Z](?=.{3,120}$).*?[.)]?)\s*$"):
            if sub:
                t = re.sub(r"\s+", " ", sub[1]).replace("' s ", "'s ").rstrip(" .")
                for x, y in KREY_FIX:
                    t = re.sub(x, y, t)
                blocks.append(h3(f"{sub[0]}. {t}"))
            blocks += krey_blocks(chunk)
        secs.append(sw.section(f"Chapter {roman(k + 1)}. {KREY_TITLES[k]}", blocks))
    secs.append(sw.section("Epilogue", krey_blocks(lines(fn, 13915, 13993))))
    return write(wid, secs)


# ── Joinville, The Life of St. Lewis, tr. Marzials (Everyman, 1908) ──────────────────────────
def joinville_heads(fn, a, b):
    """The translator's headings: runs of capital lines (a heading can wrap over a blank line)."""
    heads = []
    for i in range(a, b):
        l = re.sub(r"\s+", " ", lines(fn, i, i + 1).strip())
        if re.fullmatch(r"[A-Z][A-Z0-9 ,.;:'’\-—–()!?]{3,}", l) and re.search(r"[A-Z]{3}", l) \
                and l != "SECOND BOOK":
            if heads and i - heads[-1][1] <= 3:
                heads[-1] = (heads[-1][0], i, heads[-1][2] + " " + l)
            else:
                heads.append((i, i, l))
    return heads


def build_joinville(wid):
    fn = "memoirsofcrusade00villuoft.txt"
    a, second, b = 8428, 9255, 17915
    heads = joinville_heads(fn, a, b)
    chs = []
    for k, (i, j, t) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else b
        if i < second < end:
            end = second
        t = title(t, [(r"^Ther Examples", "Other Examples"), (r"\bS\b", "'s"), (r" '", "'"),
                      (r"\bFoe\b", "for"), (r"\bEng Land\b", "England"), (r"^Inville", "Joinville"),
                      (r"^Low the", "How the"), (r"^Reak\b", "Break"), (r"^Ie Envoys", "The Envoys"),
                      (r"^I New", "New"), (r"Joinvilke", "Joinville"), (r"\bHij\b", "His"),
                      (r"Cceur", "Cœur"), (r"Troves", "Troyes"),
                      (r"^First Book Beginning of the First Book ", ""), (r"—", " — "), (r"\s+", " "),
                      (r"(\d) (\d{3})", r"\1\2"), (r"Cvprus", "Cyprus"), (r"^\s*—\s*", ""),
                      (r"^Imon\b", "Simon"), (r"I24i", "1241"), (r"\bBv\b", "by"), (r"Envovs", "Envoys"),
                      (r"Damtetta", "Damietta"), (r"-joinville", "Joinville"), (r"Interviewbetween",
                      "Interview between"), (r"Attack\. the", "Attack the"), (r"^(.)", lambda m: m.group(1).upper())])
        chs.append((i, t, paras(drop_noise_lines(lines(fn, j + 1, end)), drop=FOOT_LEFT + JUNK)))
    first = [c for c in chs if c[0] < second]
    rest = [c for c in chs if c[0] > second]
    blocks = []
    for _, t, bl in first:
        blocks += [h3(t)] + bl
    secs = [sw.section("The First Book: The Holy Words and Good Deeds of St. Lewis", blocks)]
    for k in range(0, len(rest), 12):
        part = rest[k:k + 12]
        blocks = []
        for _, t, bl in part:
            blocks += [h3(t)] + bl
        secs.append(sw.section(f"The Second Book, Part {k // 12 + 1}: {part[0][1]}", blocks))
    return write(wid, secs, {"Joinville s ": "Joinville's ", r"re:\b(\w+) s\b(?= [a-z])": r"\1's"})


BUILDERS = {
    "usamah-memoirs": build_usamah,
    "zwemer-raymund-lull": build_lull,
    "pfander-mizan-ul-haqq": build_mizan,
    "al-kindy-apology": build_kindy,
    "dozy-spanish-islam": build_dozy,
    "krey-first-crusade": build_krey,
    "joinville-life-of-st-louis": build_joinville,
    "baha-ad-din-saladin": build_saladin,
    "ibn-battuta-travels": build_battuta,
    "ameer-ali-spirit-of-islam": build_ameer_ali,
    "baha-ad-din-saladin": build_saladin,
}

EDITIONS = {
    "usamah-memoirs": (
        "Tr. Philip K. Hitti, An Arab-Syrian Gentleman and Warrior in the Period of the Crusades "
        "(Columbia University Press, 1929), the whole memoir with Hitti's introduction, from the "
        "archive.org scan (OCR cleaned by script; his footnotes left out; his section and paragraph "
        "headings, which he added, kept)",
        "archive.org (arabsyriangentle00usma)"),
    "baha-ad-din-saladin": (
        "Saladin; or, What Befell Sultan Yusuf, Palestine Pilgrims' Text Society 13 (London, 1897): "
        "translated from the French of the Recueil des historiens des croisades, revised against the "
        "Arabic by C. R. Conder, edited with an introduction by C. W. Wilson; the whole Life, from the "
        "archive.org scan (OCR cleaned by script; footnotes left out; some accented names the scan "
        "garbled may remain)",
        "archive.org (lifesaladin00condgoog)"),
    "ibn-battuta-travels": (
        "Tr. H. A. R. Gibb, Travels in Asia and Africa 1325–1354 (Broadway Travellers, Routledge, 1929): "
        "Gibb's selections with his introduction; the chapter titles are added (the edition numbers its "
        "chapters only); his notes left out; from the archive.org scan of a later, unchanged "
        "impression (OCR cleaned by script)",
        "archive.org (travelsinasiaafr0000ibnb)"),
    "ameer-ali-spirit-of-islam": (
        "Revised and enlarged edition (Christophers, London, 1922): the introduction and both parts; "
        "the Arabic and Persian mottoes at the chapter heads, the footnotes and the appendices left "
        "out; from the archive.org scan (OCR cleaned by script; chapter openings the scan lost taken "
        "from a second scan, dli.ernet.4773)",
        "archive.org (spiritofislmhist0000alis)"),
    "al-kindy-apology": (
        "Tr. and abridged by William Muir, The Apology of al Kindy (SPCK, 1911 reprint of the second "
        "edition, 1887): Muir's preface and essay on the work's age and authorship, and his "
        "summary-translation of the Hashimite's letter and of al-Kindy's reply; the sub-headings follow "
        "the book's page headings, so a topic may begin a little before its heading; from the "
        "archive.org scan (OCR cleaned by script; footnotes and margin notes left out)",
        "archive.org (ldpd_7746463_000)"),
    "zwemer-raymund-lull": (
        "Raymund Lull, First Missionary to the Moslems (Funk & Wagnalls, 1902), with Robert E. Speer's "
        "introduction; the bibliography and footnotes left out; from the archive.org scan (OCR cleaned "
        "by script)",
        "archive.org (raymundlullfirst0000samu)"),
    "pfander-mizan-ul-haqq": (
        "Tr. R. H. Weakley, The Mizan ul Haqq; or, Balance of Truth (Church Missionary House, 1866), "
        "the whole treatise; footnotes left out; from the archive.org scan (OCR cleaned by script)",
        "archive.org (mizanulhaqqorba00pfangoog)"),
    "dozy-spanish-islam": (
        "Tr. Francis Griffin Stokes, Spanish Islam: A History of the Moslems in Spain (Chatto & Windus, "
        "1913), the author's preface and all four books; the translator's preface and biographical "
        "introduction, the footnotes and the list of authorities left out; from the archive.org scan "
        "(OCR cleaned by script)",
        "archive.org (spanishislamhis00dozy)"),
    "krey-first-crusade": (
        "August C. Krey, The First Crusade: The Accounts of Eye-Witnesses and Participants (Princeton "
        "University Press, 1921), the whole book with Krey's introduction and linking notes; his "
        "endnotes left out; from the archive.org scan (OCR cleaned by script)",
        "archive.org (firstcrusade00krey)"),
    "joinville-life-of-st-louis": (
        "Tr. Frank Marzials, Memoirs of the Crusades (Everyman's Library, Dent, 1908): Joinville's "
        "chronicle complete, with the translator's headings; Villehardouin, the introduction and the "
        "footnotes left out; from the archive.org scan (OCR cleaned by script)",
        "archive.org (memoirsofcrusade00villuoft)"),
}

CATALOG = {
    "usamah-memoirs": dict(
        abbrev="UsamM", title="Memoirs (Kitab al-I'tibar)", year=1183, type="history",
        tradition="muslim", era="medieval", author="Usamah ibn Munqidh",
        desc="A Syrian Arab knight and poet, aged ninety, remembers a life of fighting the "
             "Crusaders and living beside them: battles, lion hunts, the Fatimite court in Cairo, "
             "and frank, often amused, observations of Frankish medicine, justice and manners."),
    "baha-ad-din-saladin": dict(
        abbrev="BahaS", title="The Life of Saladin", year=1228, type="history",
        tradition="muslim", era="medieval", author="Baha ad-Din ibn Shaddad",
        desc="Saladin's judge and companion describes the sultan's faith, justice and generosity, then "
             "his career: Egypt, the wars with Mosul, Hattin and the taking of Jerusalem, and the long "
             "struggle with Richard of England at Acre, Arsuf and Jaffa, to his death in 1193."),
    "ibn-battuta-travels": dict(
        abbrev="IbnBat", title="Travels in Asia and Africa, 1325–1354", year=1355, type="history",
        tradition="muslim", era="medieval", author="Ibn Battuta", textType="selections",
        desc="The Moroccan traveller's journeys across the fourteenth-century Muslim world and beyond: "
             "Mecca, Persia, East Africa, Constantinople, the Golden Horde, Delhi, the Maldives, China, "
             "Spain and Mali, with what he saw of mosques, saints, courts and Christian communities."),
    "ameer-ali-spirit-of-islam": dict(
        abbrev="AmAliSI", title="The Spirit of Islam", year=1922, type="apologetics",
        tradition="muslim", era="modern", author="Syed Ameer Ali",
        desc="An Indian Shi'a jurist's life of Muhammad and account of Islam's ideals — worship, the "
             "future life, war, women, slavery, politics, learning and mysticism — written in English "
             "to answer Western critics and present Islam as a rational, liberal faith."),
    "al-kindy-apology": dict(
        abbrev="Kindy", title="The Apology of al-Kindy", year=830, type="apologetics",
        tradition="patristic", era="medieval", author="Abd al-Masih ibn Ishaq al-Kindi",
        textType="selections",
        desc="An exchange of letters said to come from the court of the caliph al-Mamun: a Muslim invites "
             "his Christian friend to Islam, and the Christian replies at length on the Trinity, "
             "Muhammad's prophethood, the compiling of the Qur'an, holy war and the gospel.",
        perspective="A Christian polemic against Islam, from the ninth or tenth century, here in the "
                    "abridgement of William Muir, a colonial administrator who wrote critically about "
                    "Islam; the Muslim's letter survives only in summary. Read it beside Ameer Ali's "
                    "Spirit of Islam and al-Ghazali's own works in this library, and beside Timothy I's "
                    "far gentler dialogue with al-Mahdi."),
    "zwemer-raymund-lull": dict(
        abbrev="ZwLull", title="Raymund Lull: First Missionary to the Moslems", year=1902, type="history",
        tradition="reformed", era="modern", author="Samuel M. Zwemer",
        desc="The life of the thirteenth-century Majorcan philosopher who learned Arabic, wrote to "
             "persuade Muslims by reason, preached in North Africa and died after his last mission to "
             "Bugia, told by a pioneer American missionary in Arabia.",
        perspective="A missionary biography, written to enlist missionaries to Muslims: its view of "
                    "Islam is the author's. Read it beside the Muslim works in this library."),
    "pfander-mizan-ul-haqq": dict(
        abbrev="PfMiz", title="The Mizan ul Haqq (Balance of Truth)", year=1835, type="apologetics",
        tradition="lutheran", era="modern", author="Karl Gottlieb Pfander",
        desc="A missionary's case to Muslim readers: that the Bible was neither abrogated nor corrupted, "
             "what it teaches of God, sin and salvation, and why Muhammad's claims and the Qur'an fail "
             "its tests. Widely circulated in Persian, Urdu and Turkish in the nineteenth century.",
        perspective="A Christian polemic written to convert Muslims. It provoked a famous public debate at "
                    "Agra in 1854 and Rahmatullah Kairanawi's reply, Izhar ul-Haqq (1864), which is not in "
                    "this library. Read it beside Ameer Ali's Spirit of Islam and al-Ghazali's own works "
                    "here."),
    "dozy-spanish-islam": dict(
        abbrev="DozySI", title="Spanish Islam: A History of the Moslems in Spain", year=1861, type="history",
        tradition="ecumenical", era="modern", author="Reinhart Dozy",
        desc="Muslim Spain from the Arab tribes and the conquest of 711 through the emirate and caliphate "
             "of Cordova — the Christian martyrs of Cordova, the renegade rebels, Almanzor — to the petty "
             "kings and the Almoravids, drawn from the Arabic chronicles by the great Dutch orientalist."),
    "krey-first-crusade": dict(
        abbrev="KreyFC", title="The First Crusade: The Accounts of Eye-Witnesses and Participants", year=1921,
        type="history", tradition="ecumenical", era="modern", author="August C. Krey",
        desc="The First Crusade from Urban II's call at Clermont to the capture of Jerusalem and the battle "
             "of Ascalon, told in the words of those who were there — the Gesta, Fulcher, Raymond of "
             "Aguilers, Anna Comnena, letters of the leaders — arranged as one narrative."),
    "joinville-life-of-st-louis": dict(
        abbrev="JoinSL", title="The Life of St. Louis", year=1309, type="history",
        tradition="roman-catholic", era="medieval", author="Jean de Joinville",
        desc="The seneschal of Champagne's memoir of Louis IX: the king's piety and justice, then the "
             "Seventh Crusade — Damietta, Mansourah, captivity among the Mamluks, four years in the Holy "
             "Land — and the king's death on crusade at Tunis."),
}


def update_index(built):
    isl.EDITIONS.update(EDITIONS)
    isl.CATALOG.update(CATALOG)
    isl.update_index(built)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    ids = sys.argv[2:] or list(BUILDERS)
    if cmd == "build":
        update_index({w: BUILDERS[w](w) for w in ids})
    elif cmd == "check":
        OUT = os.path.join(ROOT, "scratchpad", "islam-ocr-check")
        os.makedirs(OUT, exist_ok=True)
        for w in ids:
            BUILDERS[w](w)
    elif cmd == "list":
        for w in BUILDERS:
            print(w, "—", EDITIONS[w][0])
    else:
        sys.exit(__doc__)

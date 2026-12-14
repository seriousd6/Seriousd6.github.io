"""The Christian response layer, step 2: the classic Christian answers to other faiths that the
library lacked, so that every non-Christian work can be answered from a book in the library.

    python -I scripts/import-library-polemics.py build [ID ...]
    python -I scripts/import-library-polemics.py list
    python -I scripts/import-library-polemics.py trial DIR [ID ...]   (write to DIR, index untouched)

All eight are archive.org scans (`<identifier>_djvu.txt`, cached in
scratchpad/library-sources/archive/ by scratchpad/ia_fetch.py), cut at the books' own chapter
headings with the OCR helpers of scripts/import-library-beliefs-b.py. Footnotes cannot be tied
back to their calls and are left out; each edition line says so. Every edition is pre-1931.

After a build: the post-import pipeline of the plan (§6), then
`python -I scripts/build-christian-responses.py`, which re-adds the passage notes.
Plan: docs/plans/library-quality-and-expansion.md §7.1.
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


bb = _load("bb", "import-library-beliefs-b.py")
sw = bb.sw

HEAD_START = re.compile(r"\s*(?:CHAP|N[oO0][.,]?\s+[IVXLC1l]+[.,]?\*?\s*$|SECTION|SEC\.|PART\s|INTRODUCTION|PREFACE|PEBFACE|"
                        r"PEEFACE|ADVERTISEMENT|[/«|]\s*CHAPTER)")


def raw_lines(fn):
    return open(os.path.join(sw.CACHE, fn), encoding="utf-8").read().replace("\r", "").split("\n")


def heading_lines(raw, a, title_block=False):
    """The printed heading at line a: its label line and the capital lines after it (blank lines
    between them included), as an ocr_book `heads` dict of lines to drop. With `title_block`, the
    title set in ordinary type below the label goes too (it ends at a line closing with a stop or
    comma before a blank line)."""
    heads, i = {}, a
    if title_block:
        heads[i] = None
        i += 1
        while i <= len(raw) and not raw[i - 1].strip():
            heads[i] = None; i += 1
        for _ in range(8):
            heads[i] = None
            i += 1
            if re.search(r"[.,;:]\s*$", raw[i - 2]) and not raw[i - 1].strip():
                break
    while i <= len(raw):
        l = raw[i - 1]
        s = l.strip()
        if not s or re.fullmatch(r"[^A-Za-z]{1,6}", s):
            heads[i] = None
        elif i == a or HEAD_START.match(l) or bb.caps_line(l) or (s.isupper() and len(re.sub(r"\W", "", s)) >= 4):
            heads[i] = None
        else:
            break
        i += 1
    return heads


def parts_of(fn, table, title_block=False):
    """[(heading, a, b)] → ocr_book parts, each printed heading dropped."""
    raw = raw_lines(fn)
    return [(head, a, b, heading_lines(raw, a, title_block and head.startswith("Section"))) for head, a, b in table]


# a page's footnotes begin after two blank lines with a note mark; unlike the default, a block
# opening "I " or with a quotation mark is the text going on, not a note
NOTE_START = r"\s*(?:[^A-Z(\s\"'‘“]|\((?!\d{3}\))|[1-9]\s)"


def notes_out(fn, a, b, run=3):
    return lambda raw: drop_foreign(bb.strip_page_notes(raw, a, b, start=NOTE_START), a, b, run)


def clean_h3(m):
    """A sub-heading the OCR garbled: junk cut from its ends; dropped if letters and figures mix."""
    t = re.sub(r"^[^A-Za-z]+", "", m.group(1))
    t = re.split(r"\s+(?=\S*[*~\\&^#|])", t)[0]
    t = re.sub(r"[^A-Za-z)]+$", "", t)
    if not t or re.search(r"[A-Za-z]\d|\d[A-Za-z]", t) or len(t) < 6:
        return ""
    return f"<h3>{t}</h3>"


VOCAB_FROM = ["schaff-history-vol1", "schaff-history-vol2", "schaff-history-vol3", "edersheim-life-times-jesus",
              "hughes-dictionary-of-islam"]
_vocab = None


def vocab():
    """English words, from clean texts already in the library (each seen at least twice)."""
    global _vocab
    if _vocab is None:
        import collections
        c = collections.Counter()
        for wid in VOCAB_FROM:
            t = open(os.path.join(ROOT, "data", "library", "html", f"{wid}.html"), encoding="utf-8").read()
            c.update(re.findall(r"[a-z]+(?:'[a-z]+)?", re.sub(r"<[^>]+>", " ", t).lower()))
        # a short word counts only if common: the OCR's Hebrew is full of "inn", "si", "mm"
        _vocab = {w for w, n in c.items() if n >= (2 if len(w) > 3 else 300)} - {"b", "c", "d", "e", "n", "s", "t"}
    return _vocab


JUNK = re.compile(r"[«»•\\/{}|~^_=+#@$%&<>]|[A-Za-z]\d|\d[A-Za-z]|[a-z][A-Z]")


def english(tok):
    w = re.sub(r"^[^\w]+|[^\w]+$", "", tok)
    if not w:
        return None                              # punctuation: neutral
    if JUNK.search(tok.strip("\"'“”‘’()[].,;:!?*")):
        return False
    if re.fullmatch(r"\d+|[IVXLCivxlc]+", w):
        return True
    if re.fullmatch(r"[A-Z][a-z]{2,}(?:['’-][A-Za-z]+)*", w):
        return True                              # a name
    return all(p in vocab() for p in re.split(r"['’-]", w.lower()) if p)


def drop_foreign(raw, a, b, run=3):
    """Hebrew, Arabic or Sanskrit type read by the OCR as Latin letters: in lines a … b-1, runs of
    three or more tokens that are not English words go, and so does a line with no English word
    in it at all."""
    raw = list(raw)
    for i in range(a - 1, b - 1):
        toks = raw[i].split()
        if not toks:
            continue
        flags = [english(t) for t in toks]
        yes, no = sum(f is True for f in flags), sum(f is False for f in flags)
        if no and (not yes or (len(toks) <= 8 and yes < no)):
            raw[i] = ""
            continue
        keep, j = [], 0
        while j < len(toks):
            if flags[j] is False:
                k = j
                while k < len(toks) and flags[k] is not True:
                    k += 1
                if sum(f is False for f in flags[j:k]) >= run or any(JUNK.search(t) for t in toks[j:k]):
                    j = k
                    continue
                keep.extend(toks[j:k]); j = k
            else:
                keep.append(toks[j]); j += 1
        raw[i] = " ".join(keep)
    return raw


CITE = re.compile(r"\bpp?[.,]\s*[\dIlivx]|\b[Vv]ol\.|[Ii]bid|op\.\s*cit|\blib\.|\bcap\.|\bSee\s+p|\bS\.\s*\d|\bMS\.|Hist\.")


def tidy(secs, fixes=()):
    out = []
    for x in bb.drop_short_notes(secs):
        x = re.sub(r"\s*<p>(?:[*†‡§]|t\s)\s*[A-Z][^<]{0,400}</p>", "", x)  # a stray footnote, by its mark
        x = re.sub(r"(?<=[\w.,;:?!)\"'’])\s?[*†‡§]+(?=[\s<])", "", x)      # a call to a note left out
        x = re.sub(r"\s*<h3>(.*?)</h3>", lambda m: ("\n  " + h) if (h := clean_h3(m)) else "", x)
        x = re.sub(r"\s*<p>(?![A-Z0-9“\"‘'(])[^<]{0,24}</p>", "", x)           # a scrap left by drop_foreign
        x = re.sub(r"\s*<p>[A-Z]{4,}\.?</p>", "", x)                              # a stray heading ("PREFACE.")
        x = re.sub(r"\s*<p>[^<]{0,300}</p>",                                     # a footnote whose mark the OCR misread
                   lambda m: "" if CITE.search(m.group(0)) and re.match(r"\s*<p>(?:\s|[^A-Za-z(“\"]|[A-Z]\s|\d)", m.group(0))
                   else m.group(0), x)
        x = re.sub(r"(\w)-</p>\s*<p>([a-z])", r"\1\2", x)                     # a page break inside a word
        x = re.sub(r"\s*<p>\s[^<]{0,200}</p>", "", x)                            # a footnote that lost its mark
        x = re.sub(r"</p>\s*<p>(?=[a-z])", " ", x)                              # a paragraph cut at a page break
        x = re.sub(r"(?<=[a-z,])</p>\s*<p>(?=[A-Z])", " ", x)                   # … or mid-sentence before a name
        x = re.sub(r"\s*<p>(?:[^<\w]*\w{1,3}\b){1,5}[^<\w]*</p>", "", x)          # Arabic read as "J fcj J"
        x = re.sub(r"\bTlie\b", "The", re.sub(r"\btlie\b", "the", x))
        for a, b in fixes:
            x = re.sub(a, b, x)
        out.append(x)
    return out


def build(wid, fn, table, ends, fixes=(), extra=None, run=3):
    parts = parts_of(fn, table)
    if extra:
        parts = extra(parts)
    secs = bb.ocr_book(fn, parts, fix=notes_out(fn, *ends, run=run))
    return bb.write_ocr(wid, tidy(secs, fixes))


# ── S. H. Kellogg, The Light of Asia and the Light of the World (Macmillan, 1885) ──────────────
KELLOGG_FN = "lightofasialight00kell.txt"
KELLOGG = [
    ("Preface", 80, 369),
    ("Chapter I. Buddhism and Modern Unbelief", 649, 1265),
    ("Chapter II. The Comparative Historical Value of the Buddhist and the Christian Scriptures", 1265, 2622),
    ("Chapter III. The Life and the Legend of the Buddha", 2622, 3551),
    ("Chapter IV. The Legend of the Buddha and the Story of Christ", 3551, 6603),
    ("Chapter V. The Doctrine of the Buddha and the Doctrine of Christ", 6603, 10413),
    ("Chapter VI. Buddhist Ethics and the Ethics of the Gospel", 10413, 14139),
    ("Chapter VII. Retrospect and Conclusion", 14139, 14630),
]


def build_kellogg(wid):
    return build(wid, KELLOGG_FN, KELLOGG, (80, 14630), fixes=[(r"<p>1\. The Ufe\.</p>", "<p>1. The Life.</p>"), (r"<p>(\d\. [A-Z][^<]{3,60})\.</p>", r"<h3>\1</h3>"),
                  (r"\bconceining\b", "concerning"), (r"Tlie, ", "The ")])


# ── John Wilson, The Parsi Religion (American Mission Press, Bombay, 1843) ─────────────────────
WILSON_FN = "parsireligiona00wils.txt"
WILSON = [
    ("Preface", 172, 695),
    ("Chapter I. Review of the Author's Former Discussions with the Parsis of India, and Notice of "
     "the Origin of the Late Publications in Defence of the Zoroastrian Faith", 1012, 4648),
    ("Chapter II. The Parsi Notions of the Godhead, and the Relations of Zarvana-Akarana and Hormazd",
     4648, 6339),
    ("Chapter III. The Doctrine of the Two Principles, Hormazd and Ahriman", 6339, 7919),
    ("Chapter IV. The Worship of the Elements and Heavenly Bodies, and of the Amshaspands and Izads "
     "Who Are Said to Preside over Them and the Other Works of Nature", 7919, 11057),
    ("Chapter V. The General Polytheism of the Parsis", 11057, 12978),
    ("Chapter VI. Review of the Historical, Doctrinal and Ceremonial Discoveries and Institutes of "
     "the Vandidad, according to the Order of Its Fargards", 12978, 15475),
    ("Chapter VII. The Parsi Notions of the Responsibility, Depravity and Guilt of Man, and of the "
     "Means of His Salvation", 15475, 17631),
    ("Chapter VIII. The Alleged Prophetical Mission of Zoroaster Disproved, and the Divine Authority "
     "of the Christian Scriptures Established", 17631, 21348),
]


def build_wilson(wid):
    return build(wid, WILSON_FN, WILSON, (172, 21348), fixes=[(r"\bPA'RSI'S\b", "Parsis")])


# ── Nehemiah Goreh, A Rational Refutation of the Hindu Philosophical Systems, tr. Fitz-Edward
#    Hall (Calcutta, 1862) ───────────────────────────────────────────────────────────────────────
GOREH_FN = "rationalrefutati00gorerich.txt"
GOREH = [
    ("The Translator's Preface", 227, 381),
    ("Section I, Chapter 1. On the Uses of an Examination of the Hindu Philosophical Systems", 384, 713),
    ("Section I, Chapter 2. Of the Dogmas Common to Nearly All the Systems, and of the Dogmas "
     "Peculiar to Each of Them, the Vedanta Excepted", 713, 3849),
    ("Section I, Chapter 3. An Examination of the Sankhya Doctrines of the Non-existence of God, and "
     "of the Acceptance of the Veda", 3849, 4217),
    ("Section I, Chapter 4. Examination of the Sankhya Dogma, that Nature Is the Material Cause of "
     "the World", 4217, 4468),
    ("Section I, Chapter 5. Examination of the Sankhya Dogma, that Apprehension, Will, Activity, "
     "Happiness, Misery and Other Qualities Do Not Appertain to the Soul", 4468, 5235),
    ("Section I, Chapter 6. Brief Consideration of One Topic of the Mimansa, with a Few Remarks on "
     "the Intellectual Peculiarities of the Pandits", 5235, 5434),
    ("Section II, Chapter 1. Examination of the Nyaya and Vaiseshika Doctrines touching God", 5434, 5864),
    ("Section II, Chapter 2. Examination of the Nyaya and Vaiseshika Tenets Relative to the Soul", 5864, 6712),
    ("Section II, Chapter 3. Examination of the Cause of the Bondage of the Soul, and the Means of "
     "Escaping It", 6712, 7271),
    ("Section II, Chapter 4. Examination of the Views concerning the State of Emancipation", 7271, 7415),
    ("Section III, Chapter 1. The Three Sorts of Existence Held in the Vedanta", 7415, 8266),
    ("Section III, Chapter 2. Summary of the Vedanta System", 8266, 9244),
    ("Section III, Chapter 3. Examination of the Vedanta Views concerning the Supreme Spirit", 9244, 9942),
    ("Section III, Chapter 4. The Existence of Brahma Cannot Be Deduced from the Internal Organ's "
     "Need of an Illuminator", 9942, 10257),
    ("Section III, Chapter 5. The Brahma of the Vedantins, Void of Qualities, Is Reduced to Nothing",
     10257, 10997),
    ("Section III, Chapter 6. Strictures on the Position of the Vedantins that the World Is False",
     10997, 11323),
    ("Section III, Chapter 7. The Soul, Being Subject to Ignorance, Cannot Be One with the Supreme "
     "Spirit", 11323, 11892),
    ("Section III, Chapter 8. Criticism of the Vedanta Tenet of the Falseness of Ignorance", 11892, 12160),
    ("Section III, Chapter 9. Examination of the Tenet that There Are Three Kinds of Existence",
     12160, 12600),
    ("Section III, Chapter 10. Examination of the Vedantin's Emancipation; the Vedanta Not Theistic; "
     "the Faculty of Judgment", 12600, 12890),
]


def goreh_fix(raw):
    raw = drop_foreign(bb.strip_page_notes(raw, 227, 12890, start=NOTE_START), 227, 12890)
    for i in range(226, 12890):                 # running heads "SEC. I., CHAP. 6. 105"
        if re.fullmatch(r"\s*\d*\s*S[EeA][Cc]\.?\s+[IVXL1l]+[.,]*\s*C[Hh][Aa][Pp]\.?\s+\S+\s*\d*\s*", raw[i]):
            raw[i] = ""
    return raw


def build_goreh(wid):
    parts = parts_of(GOREH_FN, GOREH, title_block=True)
    secs = bb.ocr_book(GOREH_FN, parts, fix=goreh_fix)
    goreh_note = re.compile(CITE.pattern + r"|\baphorism|\bSee\b|-sutra|-gita|\bcited\b|\bquotes\b|\bnote\b")
    secs = [re.sub(r"\s*<p>[^<]{0,300}</p>", lambda m: "" if goreh_note.search(m.group(0)) else m.group(0), x)
            for x in secs]                       # Hall's notes, set in the page's foot, their marks lost
    return bb.write_ocr(wid, tidy(secs))


# ── T. E. Slater, The Higher Hinduism in Relation to Christianity (Elliot Stock, 2nd ed., 1903) ─
SLATER_FN = "thehigherhinduis00slatuoft.txt"
SLATER = [
    ("Introduction, by John Henry Barrows", 57, 117),
    ("Chapter I. The Character of Hinduism", 157, 537),
    ("Chapter II. The Hindu Revival", 537, 988),
    ("Chapter III. Periods of Hindu Literature", 988, 1512),
    ("Chapter IV. Vedic Literature", 1512, 2451),
    ("Chapter V. Vedism and Hinduism", 2451, 2837),
    ("Chapter VI. The Upanishads and Vedantism", 2837, 3442),
    ("Chapter VII. Ancient Vedantism", 3442, 4310),
    ("Chapter VIII. Practical Results of Vedantism", 4310, 5043),
    ("Chapter IX. The Bhagavad-gita", 5043, 5956),
    ("Chapter X. The Vedanta and Divine Knowledge", 5956, 6690),
    ("Chapter XI. Identity and Absorption", 6690, 7768),
    ("Chapter XII. The Doctrines of Karma and Redemption", 7768, 8785),
    ("Chapter XIII. The Doctrine of Transmigration", 8785, 10141),
    ("Chapter XIV. Hindu Asceticism", 10141, 11192),
    ("Chapter XV. Vedantism and Christianity", 11192, 11710),
]


def build_slater(wid):
    return build(wid, SLATER_FN, SLATER, (57, 11710))


# ── William Muir, The Corân: Its Composition and Teaching, and the Testimony It Bears to the Holy
#    Scriptures (SPCK, 1878) ────────────────────────────────────────────────────────────────────
MUIR_FN = "thecoraanitscomp00muiruoft.txt"
MUIR = [
    ("Preface", 42, 77),
    ("Part I, Chapter I. The Corân as Explained by the Life of Mahomet", 132, 1354),
    ("Part I, Chapter II. Compilation and Arrangement of the Corân", 1354, 1860),
    ("Part I, Chapter III. The Teaching of the Corân", 1860, 2534),
    ("Part II. The Testimony of the Corân to the Scriptures of the Old and New Testaments: "
     "Introduction", 2534, 2747),
    ("Part II, Section First. Passages from Suras Revealed at Mecca", 2747, 4991),
    ("Part II, Section Second. Passages from Suras Revealed at Medina", 4991, 7847),
    ("Part II, Section Third. Conclusion", 7847, 8737),
]
ROMAN = dict(I=1, V=5, X=10, L=50, C=100)


def roman(s):
    n = 0
    for a, b in zip(s, s[1:] + " "):
        n += -ROMAN[a] if ROMAN.get(b, 0) > ROMAN[a] else ROMAN[a]
    return n


def sura_ref(num, verse):
    num = re.sub(r"(?<=[IVX])L$", "I", num.replace("l", "I").replace("1", "I"))
    if not re.fullmatch(r"[IVXLC]+", num) or not 1 <= roman(num) <= 114:
        return None
    return f"Sura {num}, v. {verse}"


MUIR_SURA = re.compile(r"\s*(?:[IVXLCl1]{1,8}[.,]?\s*[—-]+\s*(?:Similarly,?\s*)?)?SURA\s+([IVXLCl1]+)[.,]*\s*[vV][.,]\s*(\d+)")


def muir_heads(parts):
    raw = raw_lines(MUIR_FN)
    out = []
    for head, a, b, heads in parts:
        if "Section First" in head or "Section Second" in head:
            heads = dict(heads)
            for n in range(a, b):
                m = MUIR_SURA.match(raw[n - 1])
                if m and n not in heads and (ref := sura_ref(*m.groups())):
                    heads[n] = ref
        out.append((head, a, b, heads))
    return out


def build_muir(wid):
    fixes = [(r"\bGoran\b", "Corân"), (r"\bCoran\b", "Corân")]
    return build(wid, MUIR_FN, MUIR, (42, 8737), fixes=fixes, extra=muir_heads, run=2)


# ── Alexander McCaul, The Old Paths; or, The Talmud Tested by Scripture (London Society, 1880
#    printing of the 2nd edition) ────────────────────────────────────────────────────────────────
MCCAUL_FN = "theoldpathsorthe00mcauuoft.txt"
MCCAUL_TITLES = [
    "Rabbinism Not a Safe Way of Salvation", "Implicit Faith Not Due to the Rabbies",
    "Rabbinic Injustice to Women, Slaves and Gentiles", "Rabbinic Intolerance towards Other Nations",
    "Talmudic Intolerance Contrasted with the Charity of the Bible", "Compulsory Conversion of the Gentiles",
    "The Feast of Purim", "Rabbinic Contempt for the Sons of Noah",
    "Christians Cannot Be Reckoned amongst the “Pious of the Nations of the World”",
    "Rabbinic Washing of Hands", "Rabbinic Artifices respecting Leaven at the Passover",
    "The Passover a Type of Future Deliverance", "Severity of the Rabbinic Ordinances", "Severity and Artifice",
    "Sabbath Mixture", "Intolerance of Rabbinic Prayers", "Rabbinic Legends in the Synagogue Services",
    "Rabbinic Legends Continued", "Legends in the Prayers for Pentecost", "Legends in the Prayers for Pentecost",
    "Legends in the Prayers for Pentecost", "Rabbinic Magic", "Astrology", "Amulets", "Charms",
    "Charms Continued", "Sabbatic Laws", "Fast for the Destruction of the Temple", "Sabbatic Laws Continued",
    "Sabbatic Laws Continued", "Rabbinic Excommunication", "New Year's Day", "New Year, Continued",
    "New Year, Continued", "Justification", "Day of Atonement", "Feast of Tabernacles", "Prayers for the Dead",
    "Almsgiving", "Priests and Levites", "Rabbinic Ideas of the Deity", "Title of Rabbi", "Sanhedrin",
    "Sanhedrin Continued", "Sanhedrin Continued", "Contempt for the Female Character", "Polygamy", "Divorce",
    "Rabbinic Laws concerning Meat", "The Birth of Messiah", "Slaughtering of Meat, Continued",
    "Laws concerning Meat with Milk", "Rabbinism Oppressive to the Poor", "Gentile Wine",
    "Mourning for the Dead", "Dispensation from an Oath", "Doctrine of Oaths, Continued",
    "Meritoriousness of Circumcision", "Cruelty to the Unlearned", "Recapitulation",
]
MCCAUL_EXTRA = {1: 376, 16: 6807, 20: 8587}    # the "No." lines the regular expression misses


def mccaul_table():
    raw = raw_lines(MCCAUL_FN)
    starts = dict(MCCAUL_EXTRA)
    for i in range(380, 25780):
        m = re.fullmatch(r"\s*N[oO0][.,]?\s+([IVXLC1l]+)[.,]?\s*", raw[i - 1])
        if m:
            starts[roman(re.sub(r"(?<=I)L$", "I", m.group(1).replace("1", "I").replace("l", "I")))] = i
    assert sorted(starts) == list(range(1, 61)), sorted(set(range(1, 61)) - set(starts))
    nums = [roman_str(k) for k in range(1, 61)]
    ends = [starts[k] for k in range(2, 61)] + [25780]
    return [("Advertisement to the Second Edition", 60, 370)] + [
        (f"No. {nums[k - 1]}. {MCCAUL_TITLES[k - 1]}", starts[k], ends[k - 1]) for k in range(1, 61)]


def roman_str(n):
    out = ""
    for v, s in ((50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out += s; n -= v
    return out


def build_mccaul(wid):
    return build(wid, MCCAUL_FN, mccaul_table(), (60, 25780))


# ── A. Lukyn Williams, A Manual of Christian Evidences for Jewish People, vol. I (SPCK, 1911) ───
LUKYN_FN = "manualofchristia01williala.txt"
LUKYN = [
    ("Introduction. R. Isaac of Troki and the Chizzuk Emunah", 540, 787),
    ("Chapter I. Preliminary Objections to Christianity", 787, 3085),
    ("Chapter II. Jews and Christians as the Objects of God's Affection", 3085, 4180),
    ("Chapter III. A Consideration of Certain Passages in the Law", 4180, 6573),
    ("Chapter IV. A Consideration of Certain Passages in the Prophets", 6573, 9481),
    ("Chapter V. A Few Passages in the Holy Writings", 9481, 9717),
    ("Chapter VI. A Few Additional Difficulties Adduced by R. Isaac of Troki", 9717, 10042),
]


def build_lukyn(wid):
    return build(wid, LUKYN_FN, LUKYN, (540, 10042))


# ── Gregory Nazianzen's two Invectives against Julian, tr. C. W. King, in Julian the Emperor
#    (Bohn's Classical Library, George Bell, 1888) ──────────────────────────────────────────────
KING_FN = "julianemperorcon0000king.txt"
KING = [
    ("The First Invective against Julian the Emperor", 456, 4243),
    ("The Second Invective against Julian the Emperor", 4243, 5850),
]


def build_king(wid):
    return build(wid, KING_FN, KING, (456, 5850))


BUILDERS = {
    "muir-coran-testimony": build_muir,
    "wilson-parsi-religion": build_wilson,
    "goreh-rational-refutation": build_goreh,
    "slater-higher-hinduism": build_slater,
    "kellogg-light-of-asia": build_kellogg,
    "mccaul-old-paths": build_mccaul,
    "lukyn-williams-christian-evidences-jews": build_lukyn,
    "gregory-nazianzen-invectives-julian": build_king,
}
EDITIONS = {
    "muir-coran-testimony": (
        "Sir William Muir, The Corân: Its Composition and Teaching; and the Testimony It Bears to the Holy "
        "Scriptures (SPCK, London, 1878), complete: the preface, the three chapters of Part I and the "
        "whole of Part II, the passages of the Corân on the Bible in their order with Muir's comments; "
        "the Arabic text and the footnotes left out; each passage headed by its sura and verse "
        "(Muir's numbering, which runs a verse or two behind the modern one)",
        "archive.org OCR (thecoraanitscomp00muiruoft)"),
    "wilson-parsi-religion": (
        "John Wilson, The Parsi Religion: As Contained in the Zand-Avasta, and Propounded and Defended by "
        "the Zoroastrians of India and Persia, Unfolded, Refuted, and Contrasted with Christianity "
        "(American Mission Press, Bombay, 1843): the preface and all eight chapters; the appendices "
        "(translations of Persian Zoroastrian texts), the index and the footnotes left out",
        "archive.org OCR (parsireligiona00wils)"),
    "goreh-rational-refutation": (
        "Nehemiah Nilakantha Goreh, A Rational Refutation of the Hindu Philosophical Systems, tr. "
        "Fitz-Edward Hall from the Hindi Shad-darsana-darpana (Calcutta, 1862): the translator's "
        "preface and all three sections, twenty chapters; Hall's notes, the list of Sanskrit works "
        "quoted and the emendations left out; chapter titles shortened",
        "archive.org OCR (rationalrefutati00gorerich)"),
    "slater-higher-hinduism": (
        "T. E. Slater, The Higher Hinduism in Relation to Christianity: Certain Aspects of Hindu Thought "
        "from the Christian Standpoint (Elliot Stock, London, 2nd revised edition, 1903), with John "
        "Henry Barrows' introduction: all fifteen chapters; the chapter synopses kept, the footnotes "
        "left out",
        "archive.org OCR (thehigherhinduis00slatuoft)"),
    "kellogg-light-of-asia": (
        "S. H. Kellogg, The Light of Asia and the Light of the World: A Comparison of the Legend, the "
        "Doctrine, and the Ethics of the Buddha with the Story, the Doctrine, and the Ethics of Christ "
        "(Macmillan, London, 1885): the preface and all seven chapters; the notes to the preface, the "
        "index and the footnotes left out",
        "archive.org OCR (lightofasialight00kell)"),
    "mccaul-old-paths": (
        "Alexander McCaul, The Old Paths; or, The Talmud Tested by Scripture (London Society's House, "
        "1880 printing of the second edition of 1846): the advertisement to the second edition and all "
        "sixty numbers; the Hebrew, the footnotes and the index left out",
        "archive.org OCR (theoldpathsorthe00mcauuoft)"),
    "lukyn-williams-christian-evidences-jews": (
        "A. Lukyn Williams, A Manual of Christian Evidences for Jewish People, vol. I (SPCK, London, "
        "1911): the introduction on Isaac of Troki's Chizzuk Emunah and all six chapters; the "
        "glossary, the indexes, the Hebrew and the footnotes left out. Vol. II (1919) is not yet in the "
        "library",
        "archive.org OCR (manualofchristia01williala)"),
    "gregory-nazianzen-invectives-julian": (
        "Tr. C. W. King, in Julian the Emperor (Bohn's Classical Library, George Bell, London, 1888): "
        "Gregory Nazianzen's First and Second Invectives (Orations 4 and 5) complete; the rest of the "
        "volume (Libanius' funeral oration, Julian's own works) and the footnotes left out",
        "archive.org OCR (julianemperorcon0000king)"),
}
CATALOG = {
    "muir-coran-testimony": dict(
        abbrev="MuirCor", title="The Corân: Its Composition and Teaching, and the Testimony It Bears to the "
                                "Holy Scriptures", year=1878, type="apologetics", tradition="anglican",
        era="modern", author="Sir William Muir",
        desc="The Scottish Orientalist's short account of how the Qur'an was given and collected and what "
             "it teaches, followed by every passage in it that speaks of the Torah, the Psalms and the "
             "Gospel, in order, showing that the Qur'an itself attests the Scriptures the Christians "
             "and Jews then held.",
        perspective="A nineteenth-century Christian answer to Islam, written to persuade Muslims, by an "
                    "administrator of British India. Muir reads the Qur'an and the life of Muhammad "
                    "critically and with a missionary's purpose; Muslim scholars reply that the Qur'an "
                    "confirms only the original revelation, which they hold the Scriptures no longer keep."),
    "wilson-parsi-religion": dict(
        abbrev="WilsPars", title="The Parsi Religion", year=1843, type="apologetics", tradition="reformed",
        era="modern", author="John Wilson",
        desc="The Bombay missionary's answer to the Parsi defenders of Zoroastrianism who had written "
             "against him: the Avesta's teaching on God, the two principles, the worship of the "
             "elements, the Vendidad's purity laws and sin and salvation, set beside the Bible's, with "
             "the case against Zoroaster's claim to be a prophet.",
        perspective="A missionary's polemic, written in a public controversy with Parsi priests and "
                    "laymen. Wilson knew the texts as well as anyone of his day, but Avestan studies "
                    "have moved on since 1843, and Parsis today read their scriptures differently from "
                    "the way he describes them."),
    "goreh-rational-refutation": dict(
        abbrev="Goreh", title="A Rational Refutation of the Hindu Philosophical Systems", year=1862,
        type="apologetics", tradition="anglican", era="modern", author="Nehemiah Nilakantha Goreh",
        desc="A Brahmin pandit of Benares, converted to Christ, examines the six schools of Hindu "
             "philosophy from the inside: the Sankhya's world without God, the Nyaya's soul and "
             "emancipation, and above all the Vedanta's claim that Brahma alone is real and the world "
             "and the self are illusion.",
        perspective="Written by a convert to persuade his former co-religionists, in the terms of their "
                    "own schools. Hindu philosophers have answered such arguments, and the Vedanta in "
                    "particular has many readings besides the one Goreh refutes."),
    "slater-higher-hinduism": dict(
        abbrev="Slater", title="The Higher Hinduism in Relation to Christianity", year=1903,
        type="apologetics", tradition="congregationalist", era="modern", author="T. E. Slater",
        desc="A London Missionary Society scholar's sympathetic study of the Vedas, the Upanishads, the "
             "Vedanta and the Bhagavad-gita: what in them reaches toward the truth, where karma, "
             "transmigration and absorption fall short, and how Christ fulfils India's search.",
        perspective="A missionary's comparison, of the “fulfilment” school: generous to Hindu thought "
                    "but written to commend Christ. Hindus would not accept that their scriptures point "
                    "beyond themselves to him, and later scholarship has revised some of Slater's dating "
                    "and readings."),
    "kellogg-light-of-asia": dict(
        abbrev="KellLA", title="The Light of Asia and the Light of the World", year=1885, type="apologetics",
        tradition="reformed", era="modern", author="S. H. Kellogg",
        desc="An American missionary to India answers the vogue for Buddhism that followed Edwin Arnold's "
             "poem: the sources for the Buddha's life against the Gospels', the alleged parallels between "
             "the Buddha legend and the story of Christ, and the two doctrines and ethics compared.",
        perspective="A Christian answer to Buddhism and to Western admirers of it. Kellogg worked from the "
                    "scholarship of the 1880s; Buddhist readers would describe nirvana, karma and the "
                    "Buddha's teaching in other terms than his."),
    "mccaul-old-paths": dict(
        abbrev="McCaul", title="The Old Paths", year=1837, type="apologetics", tradition="anglican",
        era="modern", author="Alexander McCaul",
        desc="Sixty weekly papers, first addressed to the Jews of London, testing the oral law of the "
             "Talmud and the rabbinic prayer book by the Law of Moses and the prophets: on the authority "
             "of the rabbis, the Sabbath, the feasts, prayers for the dead, justification, the Messiah "
             "and much else.",
        perspective="A sharp polemic against rabbinic Judaism by a missionary to the Jews, read with the "
                    "Talmud in hand; McCaul says he attacks the oral law and not the Jewish people. Jewish "
                    "readers answered that he quoted the Talmud's harshest and least followed sayings; its "
                    "tone is of its time, and the library keeps it for its argument from Scripture."),
    "lukyn-williams-christian-evidences-jews": dict(
        abbrev="LukynCE", title="A Manual of Christian Evidences for Jewish People, Volume I", year=1911,
        type="apologetics", tradition="anglican", era="modern", author="A. Lukyn Williams",
        desc="A courteous reply, objection by objection, to Isaac of Troki's Chizzuk Emunah, the classic "
             "Jewish case against Christianity: the charge of heathenism, Israel's election, and the "
             "passages of the Law, the Prophets and the Writings that Christians read of Christ.",
        perspective="A Christian answer to a Jewish apologist, written to persuade. Jewish readers hold "
                    "that Troki's readings of the same passages stand; Lukyn Williams sets out both "
                    "sides fairly before giving his own."),
    "gregory-nazianzen-invectives-julian": dict(
        abbrev="GregInv", title="The Invectives against Julian", year=364, type="apologetics",
        tradition="patristic", era="patristic", author="Gregory Nazianzen (tr. C. W. King)",
        desc="Gregory's two orations on the apostate emperor, written soon after Julian's death in 363: "
             "his schooling with Julian at Athens, his attempt to restore the temples and a pagan "
             "priesthood, his ban on Christian teachers of the classics, and his end in Persia, set "
             "against the faith he left.",
        perspective="Invective, a Greek form of oratory meant to blacken its subject. Gregory knew Julian "
                    "and wrote in grief and anger; pagan writers such as Libanius and Ammianus give a "
                    "very different picture of the emperor."),
}


def update_index(built):
    bb.CATALOG.update(CATALOG)
    bb.EDITIONS.update(EDITIONS)
    bb.update_index(built)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        for wid in BUILDERS:
            print(wid, "—", EDITIONS[wid][0][:90])
    elif cmd == "build":
        ids = sys.argv[2:] or list(BUILDERS)
        built = {wid: BUILDERS[wid](wid) for wid in ids}
        update_index(built)
    elif cmd == "trial":
        bb.ocr.OUT = sys.argv[2]
        for wid in sys.argv[3:] or list(BUILDERS):
            BUILDERS[wid](wid)
    else:
        sys.exit(__doc__)

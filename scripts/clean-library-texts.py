"""Mechanical cleanup of library texts (docs/plans/library-quality-and-expansion.md §3.5).

    python -I scripts/clean-library-texts.py [--check]

Every fix is idempotent and prints what it changed. --check changes nothing.

- Broken punctuation: UTF-8 read as Latin-1 ("Adamâ\x80\x94that") in Calvin's Institutes I–II,
  Brainerd and The Everlasting Man is decoded back ("Adam—that"). Newman's "Vitâ Suâ" is his
  own Latin spelling and is not touched.
- Notes: markers that pointed to a notes section elsewhere (the reader shows one section at a
  time, so the links went nowhere) become <aside class="lib-fn"> notes in the section that cites
  them — Calvin II, Pascal, Newman, Ryle, Spe Salvi, Deus Caritas Est (their Libreria Editrice
  Vaticana copyright line stays in the text). Divino Afflante Spiritu and
  Rerum Novarum have markers but no notes in their files: the markers are removed (listed in
  docs/TODO.md to re-import with notes).
- Pascal: the 1958 paperback's title page, the contents, the page index and the transcriber's
  notes are removed (the Trotter translation and Eliot's introduction stay).
- Headings: page numbers glued to Chrysostom headings ("314Homily XII."), "homilies of St. John
  Chrysostom, —", Origen headings that were CCEL file names ("anf09.xv.iii.iii.html") or began
  with page numbers.
- Scan damage: Zwingli's words split at line ends ("ignor- ant"), its "wTe"/"wTas" and a few
  others; Mac-Roman letters in Catherine's Dialogue ("‰ge Žnorme"); stray bullets in Luther on
  Galatians; stray ^ ■ • * in Bede and Gregory's Morals.
- The Imitation of Christ: the first letter of 114 chapters was a drop-capital image that was
  lost ("E that followeth Me"); restored from a table reviewed by reading each opening.
"""
import collections
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "data", "library")
HTML = os.path.join(LIB, "html")
CACHE = os.path.join(ROOT, "scratchpad", "library-sources")
CHECK = "--check" in sys.argv
LOG = []


def note(msg):
    LOG.append(msg); print(msg)


def path(wid):
    return os.path.join(HTML, f"{wid}.html")


def load(wid):
    return open(path(wid), encoding="utf-8").read()


def save(wid, s, before):
    if s != before and not CHECK:
        open(path(wid), "w", encoding="utf-8", newline="\n").write(s)


def plain(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def inline(h):
    """Keep <em>/<strong>/ref links; drop other tags."""
    h = re.sub(r"<(i|em)\b[^>]*>", "<em>", h); h = re.sub(r"</(i|em)>", "</em>", h)
    h = re.sub(r"<(b|strong)\b[^>]*>", "<strong>", h); h = re.sub(r"</(b|strong)>", "</strong>", h)
    keep = []

    def stash(m):
        keep.append(m.group(0)); return f"\x00{len(keep) - 1}\x00"
    h = re.sub(r'<a class="ref"[^>]*>.*?</a>', stash, h, flags=re.S)   # Scripture links stay
    h = re.sub(r"<(?!/?(em|strong)\b)[^>]+>", "", h)                       # every other tag goes
    h = re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], h)
    return re.sub(r"\s+", " ", h).strip()


def sections(s):
    """Split into (prefix, [section, ...]); each section is '<section …>…</section>'."""
    parts = re.split(r"(?=<section\b)", s)
    return parts[0], parts[1:]


# ── 1. Punctuation read as Latin-1 ─────────────────────────────────────────────────────────
def fix_mojibake(wid):
    s = load(wid); before = s

    def dec(m):
        try:
            return m.group(0).encode("latin-1").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            return m.group(0)
    s = re.sub(r"[Â-ô][\u0080-¿]{1,3}", dec, s)
    n = len(re.findall(r"[\u0080-\u009f]", before)) - len(re.findall(r"[\u0080-\u009f]", s))
    if s != before:
        note(f"{wid}: punctuation re-decoded ({n} control bytes resolved)")
    save(wid, s, before)


# ── 2. Notes into the sections that cite them ────────────────────────────────────────────────
def relink(wid, note_rx, marker_rx, label_of=None, drop_after=(), per_section=False):
    """note_rx: groups (key, body). marker_rx: groups (key, label). Notes are cut out wherever
    they are and appended, in citation order, to the section that cites them."""
    s = load(wid); before = s
    if per_section:   # note numbers restart in each section: match within the section
        pre, secs = sections(s)
        found = placed = 0
        out = []
        for sec in secs:
            notes = {}

            def take(m):
                notes[m.group(1)] = inline(m.group(2)); return ""
            sec = re.sub(note_rx, take, sec, flags=re.S)
            asides = []

            def mark(m):
                if m.group(1) not in notes:
                    return ""
                asides.append(f'  <aside class="lib-fn"><p><sup>{m.group(2)}</sup> '
                              f'{notes[m.group(1)]}</p></aside>')
                return f'<sup><span class="lib-fn__marker">{m.group(2)}</span></sup>'
            sec = re.sub(marker_rx, mark, sec)
            found += len(notes); placed += len(asides)
            if asides:
                i = sec.rfind("</section>")
                sec = sec[:i].rstrip() + "\n" + "\n".join(asides) + "\n" + sec[i:]
            out.append(sec)
        s = pre + "".join(out)
        if s != before:
            note(f"{wid}: {found} notes found, {placed} placed beside their citations (per section)")
        save(wid, s, before)
        return
    notes = {}

    def take(m):
        notes[m.group(1)] = inline(m.group(2)); return ""
    s = re.sub(note_rx, take, s, flags=re.S)
    if not notes:
        return
    for rx in drop_after:
        s = re.sub(rx, "", s, flags=re.S)
    pre, secs = sections(s)
    used = 0
    out = []
    for sec in secs:
        asides = []

        def mark(m):
            key, label = m.group(1), m.group(2)
            if key not in notes:
                return ""
            asides.append(f'  <aside class="lib-fn"><p><sup>{label}</sup> {notes[key]}</p></aside>')
            return f'<sup><span class="lib-fn__marker">{label}</span></sup>'
        sec = re.sub(marker_rx, mark, sec)
        used += len(asides)
        if asides:
            i = sec.rfind("</section>")
            sec = sec[:i].rstrip() + "\n" + "\n".join(asides) + "\n" + sec[i:]
        out.append(sec)
    s = pre + "".join(out)
    if s != before:
        note(f"{wid}: {len(notes)} notes found, {used} placed beside their citations")
    save(wid, s, before)


def strip_markers(wid):
    s = load(wid); before = s
    s, n = re.subn(r"(?<=[\w.,;:!?\"”’)])\[\d{1,3}\]", "", s)
    if n:
        note(f"{wid}: {n} note markers removed (the notes are not in the file)")
    save(wid, s, before)


def drop_sections(wid, headings, title_page_words=60):
    s = load(wid); before = s
    pre, secs = sections(s)
    keep = []
    for sec in secs:
        h = re.search(r'data-heading="([^"]*)"', sec).group(1)
        if h in headings or (h == "" and len(plain(sec).split()) < title_page_words):
            note(f"{wid}: section removed — {h or '(untitled title page)'}")
            continue
        keep.append(sec)
    s = pre + "".join(keep)
    save(wid, s, before)


def clean_pascal():
    wid = "pascal-pensees"
    gut_note = (r'<div class="footnote"><p><a href="#FNanchor_(\w+?)"><span class="label">'
                r"\[[^\]]+\]</span></a>\s*(.*?)</p></div>")
    gut_marker = r'<a class="fnanchor" href="#Footnote_(\w+?)">\[([^\]]+)\]</a>'
    relink(wid, gut_note, gut_marker)
    drop_sections(wid, {"Notes", "NOTES", "CONTENTS", "INDEX", "Transcriber's Notes"})
    s = load(wid); before = s
    for junk in [r'<p class="center"><em>A Dutton Paperback</em></p>',
                 r'<p class="center">New York<br/>\s*E\. P\. DUTTON[^<]*</p>',
                 r"<p[^>]*>[^<]*This paperback edition of[^<]*(?:<[^>]+>[^<]*)*?SBN [0-9-]+</p>"]:
        s = re.sub(junk, "", s)
    if s != before:
        note(f"{wid}: publisher's front matter removed")
    save(wid, s, before)


def clean_notes():
    gut_note = (r'<div class="footnote"><p><a href="#FNanchor_(\w+?)"><span class="label">'
                r"\[[^\]]+\]</span></a>\s*(.*?)</p></div>")
    gut_marker = r'<a class="fnanchor" href="#Footnote_(\w+?)">\[([^\]]+)\]</a>'
    relink("newman-apologia", gut_note, gut_marker)
    relink("calvin-institutes-vol2",
           r'<div class="footnote" id="(f\d+)">\s*<p><span class="label"><a href="#r\d+">\d+</a>\.\s*'
           r"</span>(.*?)</p>\s*</div>",
           r'<a href="#(f(\d+))"><sup>\[\d+\]</sup></a>',
           drop_after=[r'<div class="nf-center-c1">\s*<div class="nf-center">\s*<div><span class="large">'
                       r"Footnotes</span></div>\s*</div>\s*</div>"])
    relink("ryle-holiness",
           r'<p>\d+<cite class="wst-endnote[^"]*" id="(endnote_\d+)"><a href="#ref_\d+">↑</a></cite>'
           r"\s*(.*?)</p>",
           r'<a [^>]*href="#(endnote_(\d+))"[^>]*>\[\d+\]</a>', per_section=True)
    for wid in ("spe-salvi", "deus-caritas-est"):
        relink_plain(wid)
    for wid in ("divino-afflante-spiritu", "rerum-novarum"):
        strip_markers(wid)


def relink_plain(wid):
    """Notes as trailing '<p>[n] text</p>' paragraphs; markers as bare '[n]' in the text."""
    s = load(wid); before = s
    notes = {}

    def take(m):
        notes[m.group(1)] = inline(m.group(2)); return ""
    s = re.sub(r"<p>\s*\[(\d+)\]\s*(.*?)</p>\s*", take, s, flags=re.S)
    pre, secs = sections(s)
    out, used = [], 0
    for sec in secs:
        asides = []

        def mark(m):
            k = m.group(1)
            if k not in notes:
                return ""
            asides.append(f'  <aside class="lib-fn"><p><sup>{k}</sup> {notes[k]}</p></aside>')
            return f'<sup><span class="lib-fn__marker">{k}</span></sup>'
        sec = re.sub(r"(?<=[\w.,;:!?\"”’)])\s?\[(\d{1,3})\]", mark, sec)
        used += len(asides)
        if asides:
            i = sec.rfind("</section>")
            sec = sec[:i].rstrip() + "\n" + "\n".join(asides) + "\n" + sec[i:]
        out.append(sec)
    s = pre + "".join(out)
    if s != before:
        note(f"{wid}: {len(notes)} notes found, {used} placed beside their citations "
             "(the publisher's copyright line stays)")
    save(wid, s, before)


# ── 3. Headings ─────────────────────────────────────────────────────────────────────────────
def set_heading(sec, new):
    new_e = html.escape(new, quote=True)
    sec = re.sub(r'data-heading="[^"]*"', f'data-heading="{new_e}"', sec, count=1)
    return re.sub(r'(<h[23] class="lib-section__title">).*?(</h[23]>)',
                  lambda m: m.group(1) + html.escape(new, quote=False) + m.group(2), sec, count=1,
                  flags=re.S)


def fix_headings(wid):
    s = load(wid); before = s
    pre, secs = sections(s)
    out, n = [], 0
    for sec in secs:
        h = html.unescape(re.search(r'data-heading="([^"]*)"', sec).group(1))
        new = h.replace("\xa0", " ")
        new = re.sub(r"^\d+(?=Homily\b)", "", new)                          # "314Homily XII."
        new = re.sub(r"^homilies of St\. John Chrysostom, — Preface\.?$", "Preface", new)
        new = re.sub(r"^homilies of St\. John Chrysostom, — ", "Homily I. — ", new)
        new = re.sub(r"^\d{2,4}\s+(?=\d+\.\s)", "", new)                    # "299 5.  All Scripture"
        new = re.sub(r"\s{2,}", " ", new)
        if re.match(r"^anf\d+\.[\w.]+\.html", new):                         # a CCEL file name
            body = re.sub(r"<h[23][^>]*>.*?</h[23]>", "", sec, count=1, flags=re.S)
            first = plain(re.search(r"<p>(.*?)</p>", body, re.S).group(1))
            q = re.match(r"^\d+\.\s*[“\"]([^”\"]{5,90})[”\"]", first)
            label = q.group(1).rstrip(".,;:") if q else " ".join(first.split()[1:9]).rstrip(".,;:") + "…"
            rest = new.split(" — ", 1)
            new = f"“{label}”" if q else label
            if len(rest) == 2:
                new += " — " + rest[1]
        if new != h:
            sec = set_heading(sec, new); n += 1
        out.append(sec)
    s = pre + "".join(out)
    if n:
        note(f"{wid}: {n} headings repaired")
    save(wid, s, before)


# ── 4. Scan damage ──────────────────────────────────────────────────────────────────────────
_VOCAB = None


def vocab():
    """Word counts over the whole library, for deciding whether 'ignor- ant' is one word."""
    global _VOCAB
    if _VOCAB is None:
        c = collections.Counter()
        for sub in ("html", "docs"):
            for f in os.listdir(os.path.join(LIB, sub)):
                t = open(os.path.join(LIB, sub, f), encoding="utf-8").read()
                c.update(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z-]*[A-Za-z]", plain(t)))
        _VOCAB = c
    return _VOCAB


def fix_zwingli():
    wid = "zwingli-true-false-religion"
    s = load(wid); before = s
    v = vocab()
    joined = kept = 0

    def join(m):
        nonlocal joined, kept
        a, b = m.group(1), m.group(2)
        one, hy = (a + b).lower(), f"{a}-{b}".lower()
        if v[hy] > v[one] and v[hy] > 1:
            kept += 1; return f"{a}-{b}"
        joined += 1; return a + b
    s = re.sub(r"\b([A-Za-z]{2,})-\s+([a-z]{2,})\b", join, s)
    fixes = {"AVork": "Work", "AVritings": "Writings", "AVberum": "Alberum", "Mafthaeum": "Matthaeum"}
    for k, val in fixes.items():
        s = re.sub(rf"\b{k}\b", val, s)
    s = re.sub(r"\btThe\b", "The", s)
    s = re.sub(r"(?<=\b[a-z])T(?=[a-z]+\b)|(?<=[a-z]{2})T(?=[a-z]+\b)", "", s)  # wTe, powTer
    if s != before:
        note(f"{wid}: {joined} words rejoined at line breaks ({kept} kept hyphenated), "
             "w/T scan errors fixed")
    save(wid, s, before)


def fix_mac_roman(wid):
    s = load(wid); before = s

    def remap(m):
        w = m.group(0)
        try:
            return "".join(ch.encode("cp1252").decode("mac_roman") if ch in "‰Ž•ˆ™Šš›‹ŒœŸ" else ch
                           for ch in w)
        except UnicodeError:
            return w
    s = re.sub(r"\w*[‰Žˆ™Šš›‹ŒœŸ]\w+|\w+[‰Žˆ™Šš›‹ŒœŸ]\w*|\w+•\w+", remap, s)
    if s != before:
        note(f"{wid}: Mac-Roman letters restored")
    save(wid, s, before)


ROMAN_CH = re.compile(r"\b([ivxlc]+)\.\s*(\d+)")


def roman_note_refs(wid):
    """Scripture references in notes printed with Roman chapters ('Jer. xvii. 9; viii. 21') are
    written as 'Jer. 17:9; 8:21' so the reader can link them. Only inside <aside> notes."""
    s = load(wid); before = s
    vals = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}

    def unroman(r):
        t = 0
        for i, ch in enumerate(r):
            v = vals[ch]
            t += -v if i + 1 < len(r) and vals[r[i + 1]] > v else v
        return t
    n = 0

    def aside(m):
        nonlocal n
        body, k = ROMAN_CH.subn(lambda mm: f"{unroman(mm.group(1))}:{mm.group(2)}", m.group(0))
        n += k
        return body
    s = re.sub(r'<aside class="lib-fn">.*?</aside>', aside, s, flags=re.S)
    if n:
        note(f"{wid}: {n} Roman-numeral chapter references in notes written as chapter:verse")
    save(wid, s, before)


def fix_stray(wid, rx, desc):
    s = load(wid); before = s
    pre, secs = sections(s)
    total = 0
    out = []
    for sec in secs:
        # only in text, never inside tags
        parts = re.split(r"(<[^>]+>)", sec)
        for i in range(0, len(parts), 2):
            parts[i], n = re.subn(rx, "", parts[i]); total += n
        out.append("".join(parts))
    s = pre + "".join(out)
    if total:
        note(f"{wid}: {total} {desc} removed")
    save(wid, s, before)


# ── 5. The Imitation's lost drop capitals ────────────────────────────────────────────────────
# Each chapter of the Wikisource text began with a drop-capital image that was lost on import,
# leaving "E that followeth Me". The letter (or, for "O LORD" and "I WILL", the word) for each
# opening was decided by reading every one in context (2026-12-13), with Benham's translation
# (Project Gutenberg #1653) as a guide where its wording agrees. Keyed by the opening words that
# survived. "MY son, it is more profitable" reads correctly as it is and is not in the table.
IMITATION_INITIALS = {
    'E that followeth': 'H',
    'LL men naturally': 'A',
    'APPY is he': 'H',
    'E must not': 'W',
    'RUTH, not eloquence,': 'T',
    'LY the tumult': 'F',
    'E is vain': 'H',
    'AY not thy': 'L',
    'T is a': 'I',
    'HENSOEVER a man': 'W',
    'E might enjoy': 'W',
    'T is good': 'I',
    'O long as': 'S',
    'URN thine eyes': 'T',
    'OR no worldly': 'F',
    'HOSE things that': 'T',
    'HOU must learn': 'T',
    'ONSIDER the lively': 'C',
    'HE life of': 'T',
    'EEK a convenient': 'S',
    'F thou wilt': 'I',
    'ISERABLE thou art,': 'M',
    'ERY quickly there': 'V',
    'N all things': 'I',
    'E watchful and': 'B',
    'HE kingdom of': 'T',
    'EGARD not much': 'R',
    'IRST, keep thyself': 'F',
    'Y two wings': 'B',
    'E cannot trust': 'W',
    'HE glory of': 'T',
    'LESSED is he': 'B',
    'HEN ': 'W',
    'T is no': 'I',
    'HY seekest thou': 'W',
    'ANY love the': 'M',
    'NTO many this': 'U',
    'WILL hearken what': 'I ',
    'PEAK, Lord, for': 'S',
    'Y son, hear': 'M',
    'Y son, walk': 'M',
    'Y son, thou': 'M',
    'HALL I speak': 'S',
    'Y son, I': 'M',
    'OW I will': 'N',
    'Y son, there': 'M',
    'Y son, he': 'M',
    'HOU, Lord, thunderest': 'T',
    'Y son, say': 'M',
    'HATSOEVER I can': 'W',
    'Y son, suffer': 'M',
    'HAT is it': 'W',
    'BOVE all things,': 'A',
    'PEN, O Lord,': 'O',
    'OW will I': 'N',
    'E not curious,': 'B',
    'AKE it not': 'T',
    'LESSED be Thy': 'B',
    'AM the Lord': 'I ',
    'LORD, I stand': 'O ',
    'HOU canst not': 'T',
    'Y son, trust': 'M',
    'EHOLD! my God,': 'B',
    'HOU art never': 'T',
    'EST thy heart': 'R',
    'ORSAKE thyself, and': 'F',
    'LWAYS commit thy': 'A',
    'ORD, who is': 'L',
    'Y son, trouble': 'M',
    'F thou rest': 'I',
    'ET not the': 'L',
    'Y son, in': 'M',
    'RANT me help,': 'G',
    'Y son, stand': 'M',
    'E not dismayed': 'B',
    'MOST blessed mansion': 'O ',
    'Y son, when': 'M',
    'Y son, My': 'M',
    'Y son, mark': 'M',
    'Y son, the': 'M',
    'Y son, patience': 'M',
    'EWARE thou dispute': 'B',
    'ORD, what is': 'L',
    'HESE are Thy': 'T',
    'N confidence of': 'I',
    'EHOLD, O Lord,': 'B',
    'F thou hadst': 'I',
    'HEN I weigh': 'W',
    'S of My': 'A',
    'HINE, O Lord,': 'T',
    'HOU oughtest often': 'T',
    'HOU oughtest to': 'T',
    'ITH deep devotion': 'W',
    # the lost image was a whole one-letter word before a space
    ' BLESSED': 'O', ' BLESS': 'I', ' LORD': 'O', ' WILL': 'I', ' AM': 'I', ' HOW': 'O', ' THOU': 'O',
}


def fix_imitation():
    wid = "imitation-of-christ"
    s = load(wid); before = s
    keys = sorted(IMITATION_INITIALS, key=len, reverse=True)
    done = left = 0

    def fill(m):
        nonlocal done, left
        text = m.group(1)
        for k in keys:
            if text.startswith(k):
                done += 1
                return IMITATION_INITIALS[k] + text
        left += 1
        return m.group(0)
    s = re.sub(r'<span typeof="mw:File"></span>([^<]{0,200})', fill, s)
    if s != before:
        note(f"{wid}: {done} lost chapter initials restored from the reviewed table, {left} left as they were")
    save(wid, s, before)


# ── 7. Notes beside the paragraph that cites them ───────────────────────────────────────────
# The reader shows a long section a chapter (h3) or 50 blocks at a time. Notes gathered at the end
# of a section therefore showed only on its last page, or not at all. Each note now follows the
# block that cites it. The k-th note of a section belongs to its k-th marker (the importers write
# them in citation order); a section whose counts disagree is left as it is and reported.
BLOCK = re.compile(r"<(p|blockquote|ul|ol|h3|h4|table)\b.*?</\1>", re.S)
ASIDE = re.compile(r'\s*<aside class="lib-fn">.*?</aside>', re.S)
MARK = 'class="lib-fn__marker"'


def place_notes(wid):
    s = load(wid); before = s
    if '<aside class="lib-fn">' not in s:
        return
    pre, secs = sections(s)
    out, moved, skipped = [], 0, 0
    for sec in secs:
        asides = [a.strip() for a in ASIDE.findall(sec)]
        if not asides:
            out.append(sec); continue
        body = ASIDE.sub("", sec)
        if body.count(MARK) != len(asides):
            skipped += 1; out.append(sec); continue
        queue = list(asides)

        def after(m):
            k = m.group(0).count(MARK)
            if not k:
                return m.group(0)
            taken, queue[:k] = queue[:k], []
            return m.group(0) + "".join("\n  " + a for a in taken)
        new = BLOCK.sub(after, body)
        if new != sec:
            moved += 1
        out.append(new)
    s = pre + "".join(out)
    if s != before:
        note(f"{wid}: notes placed after their citing paragraph in {moved} sections"
             + (f" ({skipped} left: counts disagree)" if skipped else ""))
    save(wid, s, before)


# ── 8. Greek, Hebrew and Arabic marked with their language (screen readers, fonts) ─────────────────────
GREEK = "Ͱ-Ͽἀ-῿"
GREEK_RUN = re.compile(f"[{GREEK}](?:[{GREEK}̀-ͯ\\s.,;:·’'()\\-]*[{GREEK}])?")
HEBREW_RUN = re.compile("[֐-׿](?:[֐-׿\\s]*[֐-׿])?")
ARABIC = "؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿"
ARABIC_RUN = re.compile(f"[{ARABIC}](?:[{ARABIC}\\s‎‏]*[{ARABIC}])?")


def tag_lang(wid):
    s = load(wid); before = s
    parts = re.split(r"(<[^>]+>)", s)
    n = 0
    for i in range(0, len(parts), 2):
        if i and parts[i - 1].startswith('<span class="wst-lang"'):
            continue                                  # already marked
        if i and re.match(r"<(section|h2|h3)\b", parts[i - 1]) and "data-heading" in parts[i - 1]:
            continue

        def gr(m):
            nonlocal n; n += 1
            return f'<span class="wst-lang" lang="grc">{m.group(0)}</span>'

        def he(m):
            nonlocal n; n += 1
            return f'<span class="wst-lang" lang="he" dir="rtl">{m.group(0)}</span>'
        def ar(m):
            nonlocal n; n += 1
            return f'<span class="wst-lang" lang="ar" dir="rtl">{m.group(0)}</span>'
        t = GREEK_RUN.sub(gr, parts[i])
        t = HEBREW_RUN.sub(he, t)
        parts[i] = ARABIC_RUN.sub(ar, t)
    s = "".join(parts)
    if n:
        note(f"{wid}: {n} Greek/Hebrew/Arabic passages marked with their language")
    save(wid, s, before)


# ── 6. The catalog: serve the fuller Bonaventure ────────────────────────────────────────────
def fix_index():
    p = os.path.join(LIB, "index.json")
    raw = open(p, encoding="utf-8").read()
    idx = json.loads(raw)
    for e in idx:
        if e["id"] == "bonaventure-itinerarium" and e.get("html_url") != "bonaventure-itinerarium.html":
            e["html_url"] = "bonaventure-itinerarium.html"
            e["totalSections"] = len(re.findall(r"<section\b", load("bonaventure-itinerarium")))
            note("index: bonaventure-itinerarium now serves the 5,511-word chapter text, "
                 "not the 2,294-word overview")
    out = json.dumps(idx, ensure_ascii=False, indent=2) + "\n"
    if out != raw and not CHECK:
        open(p, "w", encoding="utf-8", newline="\n").write(out)


def main():
    for wid in ("calvin-institutes-vol1", "calvin-institutes-vol2", "brainerd-journal",
                "chesterton-everlasting-man"):
        fix_mojibake(wid)
    clean_pascal()
    clean_notes()
    for wid in [f[:-5] for f in os.listdir(HTML) if f.startswith(("chrysostom-", "origen-commentary"))]:
        fix_headings(wid)
    roman_note_refs("calvin-institutes-vol2")
    fix_zwingli()
    fix_mac_roman("catherine-dialogue")
    fix_stray("luther-commentary-galatians", r"(?:(?<=\n)|(?<=^))•(?=\w)", "stray bullets")
    for wid in ("bede-explanation-revelation", "gregory-morals-job"):
        fix_stray(wid, r"(?<!\w)[\^■•*]+(?!\w)|(?<=\w)[\^■•*]+|[\^■•*]+(?=\w)", "stray scan symbols")
    fix_imitation()
    fix_index()
    for f in sorted(os.listdir(HTML)):     # last: after every importer and the steps above
        place_notes(f[:-5])
        tag_lang(f[:-5])
    print(f"{len(LOG)} changes" + (" (check only)" if CHECK else ""))


if __name__ == "__main__":
    main()

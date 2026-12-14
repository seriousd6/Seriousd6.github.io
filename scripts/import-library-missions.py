"""Wave 4 of the library expansion, batch A: missions, the Americas, slavery and revival, and the
Enlightenment critics with their answers, from clean electronic texts.

    python -I scripts/import-library-missions.py fetch
    python -I scripts/import-library-missions.py build [ID ...]
    python -I scripts/import-library-missions.py list

Sources (every edition pre-1931, so US public domain):
  * Project Gutenberg HTML, through scripts/import-gutenberg-works.py: Equiano, Douglass,
    Livingstone, Bradford, Hudson Taylor's Retrospect, MacNutt's Las Casas and his translation of
    the Brevissima relacion, Erasmus' Praise of Folly (Wilson), Dante (Longfellow), Hume's
    Dialogues, Paine's Age of Reason, Hodge's What Is Darwinism?, Gibbon's chapters on the
    church (Milman's edition).
  * CCEL ThML, through scripts/import-ccel-works.py: Wesley's Journal (Parker's abridgment),
    Woolman's Journal, Finney's Lectures on Revivals, Harnack's What Is Christianity?
  * Thwaites' Jesuit Relations, vols. V-VIII (Gutenberg; the English side only), and Richard
    Allen's Life (Documenting the American South), by their own builders below. Dante is built
    line by line (lib-verse) so the tercets stay visible.

Editors' introductions and indexes are left out; authors' and editors' notes are kept as
<aside class="lib-fn">. The critics (Hume, Paine, Gibbon) carry tradition "skeptic" and a
`perspective` line naming the Christian answer; their response files (plan §7.1) are pass 4
(David, 2026-12-14; plan §5, wave 4).

Plan: docs/plans/library-quality-and-expansion.md §5, wave 4.
"""
import importlib.util
import json
import os
import re
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "data", "library")
SRC = os.path.join(ROOT, "scratchpad", "library-sources")
S = re.S
UA = "library-import/1.0 (offline Bible study site)"


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "scripts", file))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


isl = _load("isl", "import-library-islam.py")
gut, ccel, hist = isl.gut, isl.ccel, isl.hist
heading_case, plain, esc, roman, inline = gut.heading_case, gut.plain, gut.esc, ccel.roman, gut.inline
section, write = isl.section, isl.write


def ucfirst_heads(s):
    """'CHAP. II.' / 'CHAPTER II' -> 'Chapter II'."""
    s = s.strip().rstrip(".")
    s = re.sub(r"^CHAP(?:TER)?\.?\s+([IVXLC]+)\b\.?", lambda m: f"Chapter {m.group(1)}", s, flags=re.I)
    return heading_case(s) if s.isupper() else s


# ── source rewrites (`prep`) ────────────────────────────────────────────────────────────────
def prep_label_notes(s):
    """Two more footnote layouts, into the form gut.collect_notes reads:
      <div class="footnote"><p><a href=… id="Footnote_A_1"><span class="label">[A]</span></a> …</p></div>
      <div class="footnote"><p><a class="label" href=… id="Footnote_1">[1]</a> …</p>…</div>
    A note of several paragraphs becomes one."""
    def one(m):
        ps = re.findall(r"<p\b[^>]*>(.*?)</p>", m.group(1), S)
        body = " ".join(ps) if ps else m.group(1)
        if not re.match(r'\s*<a [^>]*\bid="Footnote[^"]*"', body):
            return m.group(0)
        return f'<p class="footnote">{body.strip()}</p>'
    return re.sub(r'<div class="footnote">(.*?)</div>', one, s, flags=S)


def prep_tei_lists(s):
    """MacNutt's Brevissima relacion is set as numbered lists (tables); the numbers are his and
    garbled in the e-text ('2.2.', '1919.'): each item becomes a plain paragraph. The note
    calls point at notes the e-text dropped ('pgkilled') and go."""
    s = re.sub(r'<a id="noteref_\d+" class="pgkilled">.*?</a>', "", s, flags=S)
    s = re.sub(r'<tr class="tei tei-labelitem">\s*<th class="tei tei-label">.*?</th>\s*'
               r'<td class="tei tei-item">(.*?)</td>\s*</tr>', r"<p>\1</p>", s, flags=S)
    return re.sub(r"</?(?:table|tbody)\b[^>]*>", "", s)


def prep_bradford(s):
    """Each chapter's heading is a bare number, its title the bold paragraph under it; Book II
    restarts the numbers. -> '<h2>Book I, Chapter I — Title</h2>'."""
    b2 = s.find('BOOK II</p>')
    def head(m):
        book = "II" if 0 <= b2 < m.start() else "I"
        title = " ".join(plain(m.group(2)).split()).rstrip(".")
        return f"<h2>Book {book}, Chapter {m.group(1)} — {title}</h2>"
    return re.sub(r'<h2[^>]*>\s*CHAPTER ([IVXL]+)\s*</h2>\s*(?:</div>\s*)?<p class="p1b bold(?: center)?">(.*?)</p>', head, s, flags=S)


def prep_retrospect(s):
    """<h2>CHAPTER I</h2><h3>THE POWER OF PRAYER</h3> -> one heading."""
    return re.sub(r"<h2[^>]*>\s*CHAPTER ([IVXL]+)\s*</h2>\s*<h3[^>]*>(.*?)</h3>",
                  lambda m: f"<h2>Chapter {m.group(1)} — {heading_case(plain(m.group(2)).strip())}</h2>", s, flags=S)


def prep_paine(s):
    """Part II's chapters restart at I: prefix each chapter heading with its part."""
    out, part = [], ""
    for piece in re.split(r"(<h2\b[^>]*>.*?</h2>)", s, flags=S):
        m = re.match(r"<h2\b[^>]*>(.*?)</h2>", piece, S)
        if m:
            t = " ".join(plain(m.group(1)).split())
            p = re.match(r"THE AGE OF REASON\s*[—-]+\s*PART (I+)", t, re.I)
            if p:
                part = p.group(1)
            elif part and re.match(r"CHAPTER|RECAPITULATION|PREFACE", t, re.I):
                part_ = "II" if t.upper() == "PREFACE" else part
                piece = f"<h2>Part {part_}, {heading_case(t)}</h2>"
        out.append(piece)
    return "".join(out)


GIBBON_CHAPTERS = [15, 16, 47, 48, 49, 50, 51, 52, 57, 58, 59, 68]
GIBBON_VOLS = [731, 732, 733, 734, 735, 736]


def gibbon_source():
    """The six Gutenberg volumes, cut to the chapters on the church and on Islam, as one source:
    each part heading (the e-text's own division of a long chapter) becomes
    '<h2>Chapter XV — Title, Part II</h2>', and Milman's and Gibbon's notes take the form
    gut.collect_notes reads."""
    want = {roman(n).upper() for n in GIBBON_CHAPTERS}
    body = []
    for n in GIBBON_VOLS:
        s = open(os.path.join(gut.CACHE, f"pg{n}.html"), encoding="utf-8").read()
        a, b = s.find("*** START OF"), s.find("*** END OF")
        s = s[a:b]
        parts = re.split(r"(<h2\b[^>]*>\s*(?:<a [^>]*></a>\s*)?Chapter [LXVI]+:.*?</h2>)", s, flags=S)
        for k in range(1, len(parts), 2):
            t = " ".join(plain(parts[k]).split())
            m = re.match(r"Chapter ([LXVI]+):\s*(.*?)\s*\.?\s*[—-]+\s*Part ([IVX]+)\.?$", t)
            if not m or m.group(1) not in want:
                continue
            body.append(f"<h2>Chapter {m.group(1)} — {small_words(m.group(2).rstrip('.'))}, "
                        f"Part {m.group(3)}</h2>" + parts[k + 1])
    s = "*** START OF\n" + "".join(body)
    s = re.sub(r'<p>\s*<a id="(linknote-[\d.]+)">\s*<!--\s*Note\s*-->\s*</a>\s*</p>\s*'
               r'<p class="foot">\s*(\d+)\s*\(<a [^>]*>return</a>\)\s*(?:<br\s*/?>)?(.*?)</p>',
               lambda m: f'<p class="footnote" id="{m.group(1)}"><span class="fnnumber">{m.group(2)}</span>'
                         f'{m.group(3).strip()}</p>', s, flags=S)
    return s + "\n*** END OF"


def small_words(t):
    """'Progress Of The Christian Religion' -> 'Progress of the Christian Religion'."""
    return re.sub(r"(?<=\S )(Of|The|And|To|From|By|In|On|With|For|A|An|At)\b", lambda m: m.group(1).lower(), t)


def split_long(wid, head, size):
    """One long section (Folly's single oration) -> parts of about `size` paragraphs, each
    beginning at a paragraph, headed 'Head, part N'."""
    p = os.path.join(LIB, "html", f"{wid}.html")
    secs = re.findall(r'<section data-heading="[^"]*">\n  <h2 class="lib-section__title">(.*?)</h2>\n(.*?)\n</section>',
                      open(p, encoding="utf-8").read(), S)
    out = []
    for h, body in secs:
        lines = [x.strip() for x in body.split("\n") if x.strip()]
        if not h.startswith(head) or len(lines) <= size * 1.5:
            out.append(section(h, lines))
            continue
        paras = [x for x in lines if not x.startswith('<aside class="lib-fn">')]
        asides = [x for x in lines if x.startswith('<aside class="lib-fn">')]
        n = max(1, round(len(paras) / size))
        step = -(-len(paras) // n)
        for k in range(n):
            out.append(section(f"{h}, part {k + 1}", paras[k * step:(k + 1) * step] + (asides if k == n - 1 else [])))
    return write(wid, out)


# ── the works ───────────────────────────────────────────────────────────────────────────────
GUT = {
    "equiano-narrative": dict(
        n=15399, prep=prep_label_notes, sec=2, start=["CHAPTER I"], drop_heads=["FOOTNOTES"], head=ucfirst_heads,
        edition="The Interesting Narrative of the Life of Olaudah Equiano (London, 1789; the ninth "
                "edition's text, 1794), all twelve chapters; the subscribers' list left out",
        source="Project Gutenberg #15399"),
    "douglass-narrative": dict(
        n=23, sec=2, start=["PREFACE"], skip=["FREDERICK DOUGLASS"], head=ucfirst_heads,
        edition="Narrative of the Life of Frederick Douglass, an American Slave (Boston: Anti-Slavery "
                "Office, 1845), complete, with Garrison's preface, Phillips' letter and Douglass' appendix",
        source="Project Gutenberg #23"),
    "livingstone-missionary-travels": dict(
        n=1039, sec=2, start=["Introduction"], stop=["Appendix"], head=lambda s: s.strip().rstrip("."),
        edition="Missionary Travels and Researches in South Africa (London: John Murray, 1857), "
                "the introduction and all thirty-two chapters; the illustrations left out",
        source="Project Gutenberg #1039"),
    "bradford-plymouth": dict(
        n=69871, prep=lambda s: prep_bradford(prep_label_notes(s)), sec=2, start=["Book I, Chapter I"], stop=["Index"],
        head=lambda s: s.strip(),
        edition="Bradford's History of the Plymouth Settlement, 1608–1650, rendered into modern "
                "English by Valerian Paget (London: Murray, 1909), both books; the editor's "
                "introduction and index left out",
        source="Project Gutenberg #69871"),
    "hudson-taylor-retrospect": dict(
        n=26744, prep=prep_retrospect, sec=2, start=["Chapter I"], stop=["STATIONS OF THE"],
        head=lambda s: s.strip().replace("C. I. M", "C. I. M."),
        edition="A Retrospect (China Inland Mission, 3rd ed., c. 1902), all chapters",
        source="Project Gutenberg #26744"),
    "macnutt-las-casas": dict(
        n=23466, prep=prep_tei_lists, sec=1, start=["CHAPTER I."], stop=["APPENDIX I"], head=lambda s: re.sub(r"(— |\. )([a-z])", lambda m: m.group(1) + m.group(2).upper(), ucfirst_heads(
            heading_case(re.sub(r"\s+-\s+", " — ", s.strip())))),
        edition="Bartholomew de las Casas: His Life, His Apostolate, and His Writings (New York: "
                "Putnam, 1909), all twenty-one chapters; the appendices are a separate entry or "
                "left out, and the bibliography and index",
        source="Project Gutenberg #23466"),
    "las-casas-brief-report": dict(
        n=23466, prep=prep_tei_lists, sec=2, start=["PROLOGUE OF THE BISHOP"], stop=["APPENDIX II"], head=heading_case,
        edition="Brevissima relacion de la destruccion de las Indias (1552), tr. F. A. MacNutt, "
                "Appendix I of his Bartholomew de las Casas (1909), complete with the prologue and "
                "the closing letter",
        source="Project Gutenberg #23466"),
    "erasmus-praise-of-folly": dict(
        n=9371, sec=1, start=["THE PRAISE OF FOLLY"], head=lambda s: "The Praise of Folly",
        split=("The Praise of Folly", 18),
        edition="Tr. John Wilson (1668), ed. P. S. Allen (Oxford, 1913), complete with the letter to "
                "Thomas More", source="Project Gutenberg #9371"),
    "dante-divine-comedy": dict(
        n=1004, sec=3, start=["Inferno: Canto I"], stop=["APPENDIX"], head=lambda s: s.strip(),
        edition="Tr. Henry Wadsworth Longfellow (Boston, 1867), all one hundred cantos; "
                "Longfellow's notes and illustrations left out", source="Project Gutenberg #1004"),
    "hume-dialogues-natural-religion": dict(
        n=4583, sec=3, start=["PAMPHILUS TO HERMIPPUS"], head=lambda s: heading_case(s.strip()),
        edition="Dialogues Concerning Natural Religion (London, 1779), complete",
        source="Project Gutenberg #4583"),
    "paine-age-of-reason": dict(
        n=3743, prep=prep_paine, sec=2, start=["Part I, Chapter I"],
        skip=["THE AGE OF REASON"], head=lambda s: s.strip().rstrip("."),
        edition="The Age of Reason, Parts I (1794) and II (1795), in The Writings of Thomas Paine, "
                "vol. IV, ed. Moncure D. Conway (Putnam, 1896); Conway's introduction left out",
        source="Project Gutenberg #3743"),
    "hodge-what-is-darwinism": dict(
        n=19192, sec=2, start=["WHAT IS DARWINISM?"], stop=["DR. HODGE'S THEOLOGY"],
        drop_heads=["FOOTNOTES"], skip=["Charles Hodge", "Contents"],
        head=lambda s: heading_case(" ".join(plain(s).split()).rstrip(" .")),
        edition="What Is Darwinism? (New York: Scribner, Armstrong, 1874), complete; the "
                "publisher's advertisements left out", source="Project Gutenberg #19192"),
    "gibbon-decline-fall-church": dict(
        source_fn=gibbon_source, sec=2, start=["Chapter XV"], head=lambda s: s.strip(),
        edition="The History of the Decline and Fall of the Roman Empire (1776–1789), with the "
                "notes of H. H. Milman and François Guizot (1845 edition): chapters XV–XVI (the "
                "early church), XLVII–XLVIII (the Christological controversies; Byzantium), "
                "L–LII (Muhammad and the Arab conquests), LVII–LIX (the Turks and the crusades) "
                "and LXVIII (the fall of Constantinople)",
        source="Project Gutenberg #731–736"),
}

HARNACK_BOOKS = {"iii": "Book I", "iv": "Book II", "v": "Book III"}
HARNACK_FIX = {"Missonaries": "Missionaries", "Christian's as": "Christians as", "Christiandom": "Christendom",
               "Chapter 5.": "Chapter V.", "Chapter 6.": "Chapter VI.", "Chapter 7.": "Chapter VII.",
               "Chapter 8.": "Chapter VIII.", "Chapter 9.": "Chapter IX.", "Excursus 2.": "Excursus II.",
               "Excursus 3.": "Excursus III."}


def harnack_head(i, a):
    t = " ".join(a["title"].split()).rstrip(".")
    for x, y in HARNACK_FIX.items():
        t = t.replace(x, y)
    return f"{HARNACK_BOOKS[a['id'].split('.')[0]]}, {t}"


CCEL = {
    "wesley-journal": dict(
        src="wesley_journal.xml", parts=("vi", 2),
        head=lambda i, a: ccel.titled(i, a).replace("Visits Lorg George", "Visits Lord George"),
        edition="Ed. Percy Livingstone Parker (1903), the standard one-volume abridgment, with "
                "Hugh Price Hughes' introduction and Augustine Birrell's appreciation left out",
        source="CCEL, The Journal of John Wesley"),
    "woolman-journal": dict(
        src="woolman_journal.xml", parts=("i", 2), skip=["AN APPRECIATION"],
        head=lambda i, a: ucfirst_heads(a["title"]),
        edition="The Journal of John Woolman (1774), all twelve chapters and the appendix; "
                "Whittier's appreciation (1871) left out", source="CCEL, The Journal of John Woolman"),
    "finney-lectures-revivals": dict(
        src="finney_revivals.xml", parts=("iii", 2), head=lambda i, a: ccel.titled(i, a),
        edition="Lectures on Revivals of Religion (1835; Revell edition, 1868), all twenty-two "
                "lectures", source="CCEL, Finney, Lectures on Revivals of Religion"),
    "harnack-mission-expansion": dict(
        src="harnack_mission.xml", parts=[("iii", 2), ("iv", 2), ("v", 2)], head=harnack_head,
        edition="The Mission and Expansion of Christianity in the First Three Centuries, tr. James "
                "Moffatt (2nd ed., London: Williams & Norgate, 1908), vol. I, Books I–III; Book IV "
                "(the spread, province by province, in vol. II) not yet in",
        source="CCEL, Harnack, The Mission and Expansion of Christianity"),
    "harnack-what-is-christianity": dict(
        src="harnack_christianity.xml", parts=("iii", 2), head=lambda i, a: ccel.titled(i, a),
        edition="Tr. Thomas Bailey Saunders (2nd ed., Putnam, 1908), all sixteen lectures",
        source="CCEL, Harnack, What is Christianity?"),
}

CATALOG = {
    "equiano-narrative": dict(
        abbrev="Equi", title="The Interesting Narrative of the Life of Olaudah Equiano", year=1789,
        type="history", tradition="methodist", era="modern", author="Olaudah Equiano (Gustavus Vassa)",
        desc="An Igbo boy kidnapped into slavery tells of the Middle Passage, years at sea as a "
             "slave, buying his own freedom, and his conversion to evangelical faith: one of the "
             "books that moved Britain to abolish the slave trade."),
    "douglass-narrative": dict(
        abbrev="DougN", title="Narrative of the Life of Frederick Douglass, an American Slave", year=1845,
        type="history", tradition="methodist", era="modern", author="Frederick Douglass",
        desc="A slave's own account of Maryland slavery, learning to read, resistance and escape. "
             "Its appendix distinguishes 'the Christianity of this land', which upheld slavery, from "
             "'the pure, peaceable, and impartial Christianity of Christ'."),
    "livingstone-missionary-travels": dict(
        abbrev="LivMT", title="Missionary Travels and Researches in South Africa", year=1857,
        type="history", tradition="congregationalist", era="modern", author="David Livingstone",
        desc="The London Missionary Society physician's account of sixteen years in southern and "
             "central Africa: mission work among the Bakwain, the crossing of the continent from "
             "Luanda to the Zambezi mouth, and the slave trade he set out to end."),
    "bradford-plymouth": dict(
        abbrev="BradP", title="History of the Plymouth Settlement (Of Plymouth Plantation)", year=1650,
        type="history", tradition="congregationalist", era="post-reformation", author="William Bradford",
        desc="The governor of Plymouth colony on the Separatist congregation's flight from England to "
             "Holland, the Mayflower voyage, the first winter and the colony's first thirty years. "
             "In Paget's modern-English rendering."),
    "hudson-taylor-retrospect": dict(
        abbrev="HTRet", title="A Retrospect", year=1894, type="devotional", tradition="baptist",
        era="modern", author="J. Hudson Taylor",
        desc="The founder of the China Inland Mission on his call, his early years in China, and the "
             "founding of the mission, told as a record of God's answers to prayer."),
    "macnutt-las-casas": dict(
        abbrev="MacLC", title="Bartholomew de las Casas: His Life, His Apostolate, and His Writings",
        year=1909, type="history", tradition="roman-catholic", era="modern", author="Francis Augustus MacNutt",
        desc="The life of the Dominican bishop who spent fifty years defending the Indians of the "
             "Americas against the conquerors: his conversion, his colonies, the New Laws and the "
             "Valladolid debate with Sepúlveda."),
    "las-casas-brief-report": dict(
        abbrev="LCBR", title="A Brief Report of the Destruction of the Indies", year=1552,
        type="history", tradition="roman-catholic", era="reformation", author="Bartolomé de las Casas",
        desc="Las Casas' report to the future Philip II of the conquerors' cruelties, island by island "
             "and province by province, written to stop the conquests. MacNutt's translation.",
        perspective="A plea, not a census: Las Casas wrote to move the king, and his figures for the "
                    "dead are not counts. The cruelties he names are confirmed by other witnesses; "
                    "the book was later used in Protestant countries against Spain and the Catholic "
                    "Church (the 'Black Legend'), which was not his purpose."),
    "erasmus-praise-of-folly": dict(
        abbrev="EraPF", title="The Praise of Folly", year=1511, type="devotional", tradition="roman-catholic",
        era="reformation", author="Desiderius Erasmus",
        desc="Folly praises herself, and on the way mocks theologians, monks, popes and princes, "
             "before ending in praise of the 'folly' of the cross. The satire that prepared the "
             "ground for reform."),
    "dante-divine-comedy": dict(
        abbrev="DanteDC", title="The Divine Comedy", year=1320, type="devotional", tradition="roman-catholic",
        era="medieval", author="Dante Alighieri",
        desc="The poet's journey through Hell, Purgatory and Paradise, guided by Virgil and "
             "Beatrice: the summa of medieval faith in verse. Longfellow's line-for-line translation."),
    "hume-dialogues-natural-religion": dict(
        abbrev="HumeD", title="Dialogues Concerning Natural Religion", year=1779, type="philosophy",
        tradition="skeptic", era="modern", author="David Hume",
        desc="Three speakers debate whether the order of the world proves a wise Creator: the classic "
             "sceptical attack on the argument from design, published after Hume's death.",
        perspective="A sceptic's critique of natural theology. Christian replies: Butler's Analogy "
                    "(in this library) answered the deists before Hume; Paley's Natural Theology "
                    "(1802) and later theists answered the Dialogues, and the reprint of Watson's "
                    "Apology in this library adds short answers to Hume on miracles. The library's passage-level "
                    "response is planned (pass 4)."),
    "paine-age-of-reason": dict(
        abbrev="PaineAR", title="The Age of Reason", year=1794, type="philosophy", tradition="skeptic",
        era="modern", author="Thomas Paine",
        desc="The deist revolutionary's attack on revealed religion: Part I against revelation and "
             "the churches, Part II against the Bible book by book. Widely read in America and Britain.",
        perspective="A deist polemic against Christianity. Answered at once by Bishop Richard Watson's "
                    "Apology for the Bible (1796, in this library), letter by letter against Part II, "
                    "and by many others; the library's passage-level response is planned (pass 4)."),
    "hodge-what-is-darwinism": dict(
        abbrev="HodgeD", title="What Is Darwinism?", year=1874, type="apologetics", tradition="reformed",
        era="modern", author="Charles Hodge",
        desc="The Princeton theologian distinguishes evolution from Darwin's denial of design, and "
             "concludes that natural selection without design is atheism: a key early Christian "
             "response to Darwin."),
    "gibbon-decline-fall-church": dict(
        abbrev="GibDF", title="The Decline and Fall of the Roman Empire: The Chapters on the Church",
        year=1776, type="history", tradition="skeptic", era="modern", author="Edward Gibbon",
        textType="selections",
        desc="Gibbon's famous chapters on the growth of the early church and the persecutions, the "
             "Christological controversies, Muhammad and the Arab conquests, the crusades and the "
             "fall of Constantinople, with Milman's and Guizot's corrective notes.",
        perspective="An Enlightenment sceptic's history, ironic toward the church; his explanation of "
                    "Christianity's growth by 'secondary causes' and his low counts of martyrs drew "
                    "replies from Watson, Milner and others, and Milman's and Guizot's notes here "
                    "correct him. The library's passage-level response is planned (pass 4)."),
    "jesuit-relations-1632-1635": dict(
        abbrev="JesRel", title="The Jesuit Relations, 1632–1635: Le Jeune and Brébeuf", year=1632,
        type="history", tradition="roman-catholic", era="post-reformation",
        author="Paul Le Jeune, Jean de Brébeuf and others", textType="selections",
        desc="The superior of the Jesuit mission at Quebec reports year by year to Paris: learning "
             "the Montagnais language, a winter spent hunting with a Montagnais band, the first "
             "baptisms, and Brébeuf's account of the journey to the Hurons and the founding of their "
             "mission. The first four years of the Relations, in Thwaites' translation.",
        perspective="Missionaries' reports, printed each year to win support in France: first-hand "
                    "accounts of Montagnais and Huron life, judged by French and Catholic standards. "
                    "'Savages' renders sauvages, the ordinary French word of the day."),
    "richard-allen-life": dict(
        abbrev="AllenL", title="The Life, Experience, and Gospel Labours of Richard Allen", year=1833,
        type="history", tradition="methodist", era="modern", author="Richard Allen",
        desc="The founder and first bishop of the African Methodist Episcopal Church tells of his "
             "conversion as a slave, buying his freedom, preaching, and the walk-out from St. "
             "George's that led to Bethel Church; with his and Absalom Jones' account of the Black "
             "nurses in Philadelphia's yellow fever of 1793 and his addresses against slavery."),
    "wesley-journal": dict(
        abbrev="WesJ", title="The Journal of John Wesley", year=1791, type="devotional",
        tradition="methodist", era="modern", author="John Wesley", textType="selections",
        desc="Fifty years of the evangelical revival in Wesley's own record: Georgia, Aldersgate "
             "('I felt my heart strangely warmed'), field preaching, mobs, and the societies across "
             "Britain and Ireland. Parker's abridgment."),
    "woolman-journal": dict(
        abbrev="WoolJ", title="The Journal of John Woolman", year=1774, type="devotional",
        tradition="ecumenical", era="modern", author="John Woolman",
        desc="The New Jersey Quaker's inner life and his quiet, persistent witness against slavery "
             "among Friends, which led the Society of Friends to free its slaves."),
    "finney-lectures-revivals": dict(
        abbrev="FinRev", title="Lectures on Revivals of Religion", year=1835, type="sermon",
        tradition="congregationalist", era="modern", author="Charles G. Finney",
        desc="The revivalist's lectures on what a revival is, prayer, preaching and 'new measures': "
             "the handbook of the Second Great Awakening."),
    "harnack-mission-expansion": dict(
        abbrev="HarnME", title="The Mission and Expansion of Christianity in the First Three Centuries",
        year=1902, type="history", tradition="lutheran", era="modern", author="Adolf von Harnack",
        textType="selections",
        desc="The standard study of how Christianity spread before Constantine: the Jewish dispersion "
             "and the Roman world, the preaching of salvation, healing and charity, the missionaries, "
             "catechism and baptism, the names believers took, the church's organization, and the "
             "pagan counter-movements."),
    "harnack-what-is-christianity": dict(
        abbrev="HarnWC", title="What Is Christianity?", year=1900, type="philosophy",
        tradition="lutheran", era="modern", author="Adolf von Harnack",
        desc="The Berlin church historian's lectures on the 'essence' of Christianity: the kingdom of "
             "God, the fatherhood of God and the infinite value of the soul, with the dogma of the "
             "church as a later Greek overlay. The classic of liberal Protestantism.",
        perspective="Liberal Protestant: Harnack keeps Jesus' moral teaching and sets aside his deity, "
                    "the resurrection and the creeds as later growths. Machen's Christianity and "
                    "Liberalism (in this library) answers this view; the passage-level response is "
                    "planned (pass 4)."),
}


def build_gut(wid):
    cfg = dict(GUT[wid])
    if "source_fn" in cfg:
        name = f"{wid}.prepared.html"
        open(os.path.join(gut.CACHE, name), "w", encoding="utf-8").write(cfg["source_fn"]())
        cfg["src"] = name
    else:
        prep = cfg.get("prep", lambda x: x)
        cfg["src"] = isl.prepared(cfg["n"], lambda x: prep(isl.prep_notes(x)))
    gut.WORKS[wid] = cfg
    n = gut.build(wid)
    if cfg.get("split"):
        n = split_long(wid, *cfg["split"])
    return n


def build_dante(wid):
    """Longfellow's cantos, line for line: each line a <p class="lib-verse">, the first line of
    each tercet also lib-verse--stanza (a gap before it), so the terza rima stays visible."""
    t = open(os.path.join(gut.CACHE, "pg1004.html"), encoding="utf-8").read()
    t = t[t.find("<h3><a id=\"CantoI.I\"></a>"):t.find("APPENDIX</h2>")]
    out = []
    for head, body in re.findall(r"<h3>(?:<a [^>]*></a>)?(.*?)</h3>(.*?)(?=<h3>|$)", t, S):
        blocks = []
        for stanza in re.findall(r"<p\b[^>]*>(.*?)</p>", body, S):
            lines = [gut.inline(x) for x in re.split(r"<br\s*/?>", stanza)]
            for k, line in enumerate(x for x in lines if x):
                blocks.append(f'<p class="lib-verse{" lib-verse--stanza" if k == 0 else ""}">{line}</p>')
        out.append(section(plain(head).strip(), blocks))
    return write(wid, out)


JR_VOLS = {48562: "V", 51262: "VI", 53138: "VII", 54797: "VIII"}   # Gutenberg number: Thwaites' volume
# Thwaites' document dividers -> the library's name for the document; None drops it
JR_DOCS = {
    "Le Jeune's Brieve Relation": "Brief Relation of the Journey to New France (1632)",
    "Le Jeune's Relation, 1633": "Relation of 1633",
    "Lettre du Le Jeune": "Le Jeune to the Father Provincial (1634)",
    "Le Jeune's Relation, 1634": "Relation of 1634",
    "Lettre de Paul le Jeune": "Le Jeune to Cardinal Richelieu (1635)",
    "Le Jeune's Relation, 1635": "Relation of 1635",
    "Le Jeune's Relation, 1636": None,   # continues in vol. 9, not on Gutenberg
}
JR_DROP = re.compile(r"^(Extract from the Royal License|Approbation|Table of Chapters)", re.I)


def jr_sections():
    """Thwaites' English side of vols. V-VIII: the documents of 1632-1635 whole, with his
    endnotes and Carayon's footnotes; long chapters in parts of about 5,000 words."""
    inline = gut.inline

    def clean_head(x):
        x = re.sub(r'<span class="pagenum">.*?</span>|<a [^>]*class="endanchor[^"]*"[^>]*>.*?</a>', "", x, flags=S)
        x = plain(x)
        x = re.sub(r"\[[ivx\d]+\]\s*", "", x)
        x = re.sub(r"^\d+\s+", "", x)
        return re.sub(r"\s+", " ", x).strip(" .,").replace(" ,", ",")

    out = []          # [doc, head, [blocks], [asides]]
    for n in JR_VOLS:
        t = open(os.path.join(gut.CACHE, f"pg{n}.html"), encoding="utf-8").read()
        notes = {}
        for m in re.finditer(r'<p><a id="(Endnote_[^"]+)"></a><a [^>]*><span class="label">(.*?)</span></a>\s*'
                             r'(?:\(p\. <a [^>]*>\d+</a>\)\.?)?\s*[—-]*\s*(.*?)</p>', t, S):
            notes[m.group(1)] = (m.group(2), m.group(3))
        for m in re.finditer(r'<div class="footnote">\s*<p><a id="(Footnote_[^"]+)"></a><a [^>]*><span class="label">'
                             r'\[?(.*?)\]?</span></a>\s*(.*?)</p>\s*</div>', t, S):
            notes[m.group(1)] = (m.group(2), m.group(3))
        a = t.find("</h2>", t.find("PREFACE TO VOL"))
        t = t[a:t.find("BIBLIOGRAPHICAL DATA")]
        t = t[re.search(r"<h2", t).start():]
        t = re.sub(r'<div class="footnotes">.*?(?=<div class="(?:sync|original)"|<h2)', "", t, flags=S)
        doc, cur, title_next = None, None, False
        for m in re.finditer(r'<div class="translation">(.*?)</div>\s*(?=<div class="(?:sync|original|translation|chapter)"|<h2|<hr|$)'
                             r'|<h2[^>]*>(.*?)</h2>', t, S):
            if m.group(2) is not None:
                h = clean_head(m.group(2))
                if h in JR_DOCS:
                    doc = JR_DOCS[h]
                cur = None
                continue
            if doc is None:
                continue
            for piece in re.split(r"(<h[23][^>]*>.*?</h[23]>)", m.group(1), flags=S):
                hm = re.match(r"<h[23][^>]*>(.*?)</h[23]>", piece, S)
                if hm:
                    cur = [doc, clean_head(hm.group(1)), [], []]
                    out.append(cur); title_next = True
                    continue
                for pm in re.finditer(r'<p\b([^>]*)>(.*?)</p>', piece, S):
                    p = pm.group(2)
                    if cur is None:
                        cur = [doc, "", [], []]; out.append(cur)
                    if title_next and 'class="center"' in pm.group(1) and not cur[2]:
                        cur[1] = (cur[1] + " — " + plain(p).strip(" .")) if cur[1] else plain(p).strip(" .")
                        continue
                    title_next = False
                    def mark(mm):
                        k = mm.group(1)
                        if k not in notes:
                            return ""
                        lab = f"{JR_VOLS[n]}.{notes[k][0]}" if k.startswith("Endnote") else notes[k][0]
                        cur[3].append(f'<aside class="lib-fn"><p><sup>{gut.esc(lab)}</sup> {inline(notes[k][1])}</p></aside>')
                        return f"\x03{lab}\x04"
                    p = re.sub(r'<a id="(?:endanchor|FNanchor)[^"]*"></a>', "", p)
                    p = re.sub(r'<a class="(?:endanchor|fnanchor)[^"]*" href="#([^"]+)">.*?</a>', mark, p, flags=S)
                    p = re.sub(r"\[\d+\]\s*", "", p)
                    txt = inline(p)
                    txt = re.sub("\x03(.*?)\x04", r'<sup><span class="lib-fn__marker">\1</span></sup>', txt)
                    if txt:
                        cur[2].append(f"<p>{txt}</p>")
    # headings, drops, merges
    secs = []
    for doc, head, blocks, asides in out:
        words = len(plain(" ".join(blocks)).split())
        if JR_DROP.match(head) or not blocks or (not head and words < 150 and not asides):
            continue   # licences, tables of contents, title pages
        if not head and secs and secs[-1][0].startswith(doc):   # a continuation (vol. 6 continues 1633)
            secs[-1][1].extend(blocks); secs[-1][2].extend(asides); continue
        m = re.match(r"CHAPTER ([IVXL]+|FIRST)\b\.?\s*(?:—\s*)?(.*)", head)
        if m:
            num = "I" if m.group(1) == "FIRST" else m.group(1)
            t = re.sub(r"^\d+\s+", "", m.group(2).strip())
            t = heading_case(t) if t.isupper() else t
            name = f"{doc}, Chapter {num}" + (f" — {t}" if t else "")
        elif head.startswith("Relation of what occurred among the Hurons"):
            name = f"{doc}: Brébeuf's Relation of the Hurons"
        elif head.startswith("Relation of certain details regarding the Island of Cape Breton"):
            name = f"{doc}: Perrault on Cape Breton"
        elif head.startswith("Various Sentiments"):
            name = f"{doc}: Various Sentiments of the Fathers"
        elif head.startswith("Relation of what occurred in New France") and doc != "Relation of 1633":
            name = f"{doc}: To the Father Provincial"
        elif head.startswith(("Relation of what occurred in New France", "Brief Relation")):
            name = doc
        elif head.startswith("Letter"):
            name = doc
        elif head:
            name = f"{doc}: {head.split(' — ')[0]}"
        else:
            name = doc
        secs.append([name, blocks, asides])
    # long documents and chapters into parts of about 5,000 words, at paragraph breaks
    def label(x):
        return re.search(r"<sup>([^<]+)</sup>", x).group(1)

    final = []
    for name, blocks, asides in secs:
        asides = list({label(x): x for x in reversed(asides)}.values())[::-1]   # a note cited twice: once
        words = len(plain(" ".join(blocks)).split())
        if words <= 9000:
            final.append((name, blocks + asides)); continue
        k = round(words / 5000); target = words / k
        parts, cur, cw = [], [], 0
        for b in blocks:
            cur.append(b); cw += len(plain(b).split())
            if cw >= target and len(parts) < k - 1:
                parts.append(cur); cur, cw = [], 0
        parts.append(cur)
        for i, part in enumerate(parts, 1):     # each part carries the notes it cites
            marks = set(re.findall(r'lib-fn__marker">([^<]+)<', " ".join(part)))
            mine = [x for x in asides if label(x) in marks]
            final.append((f"{name}, part {i}", part + mine))
    return final


def build_jesuit(wid):
    return write(wid, [section(h, b) for h, b in jr_sections()])

ALLEN_HEADS = {
    "LIFE, &c": "The Life and Experience of Richard Allen",
    "A NARRATIVE": "A Narrative of the Proceedings of the Black People during the Calamity in "
                   "Philadelphia, 1793 (with Absalom Jones)",
    "To Matthew Clarkson, Esq. Mayor of the City of Philadelphia": "To Matthew Clarkson, Mayor of Philadelphia",
    "AN ADDRESS": "An Address to Those Who Keep Slaves, and Approve the Practice",
    "TO THE PEOPLE OF COLOUR": "To the People of Colour",
    "A short Address to the friends of him who hath no helper":
        "A Short Address to the Friends of Him Who Hath No Helper",
}


def allen_sections():
    """Richard Allen's Life (1833) from Documenting the American South: the e-text's <H3>
    divisions; its page-break markers, which fall mid-sentence, are removed and the halves
    joined; hymns (lines ending in <br>) become verse lines."""
    t = open(os.path.join(SRC, "docsouth", "allen.html"), encoding="utf-8", errors="replace").read()
    t = t[t.rfind("<H3", 0, t.find("PREFACE.")):]
    t = re.split(r'<div class="(?:links|menu)"|Return to The Church in the Southern', t)[0]
    t = re.sub(r'\s*<hr>\s*<a name="allen\d+">\s*Page \d+\s*</a>\s*<p>\s*', " ", t, flags=re.I)
    out = []
    for head, body in re.findall(r"<H3\b[^>]*>(.*?)</H3>(.*?)(?=<H3\b|$)", t, S | re.I):
        h = plain(head).strip(" .")
        h = ALLEN_HEADS.get(h, heading_case(h) if h.isupper() else h)
        blocks = []
        for para in re.split(r"<p\b[^>]*>", body, flags=re.I):
            para = re.sub(r"</?p>|</?font[^>]*>", "", para, flags=re.I)
            if re.search(r"<br\s*/?>", para, re.I):
                for k, line in enumerate(x for x in (inline(y) for y in re.split(r"<br\s*/?>", para, flags=re.I)) if x):
                    blocks.append(f'<p class="lib-verse{" lib-verse--stanza" if k == 0 else ""}">{line}</p>')
                continue
            x = inline(para)
            if x:
                blocks.append(f"<p>{x}</p>")
        out.append([h, blocks])
    return out


def build_ccel(wid):
    ccel.WORKS[wid] = CCEL[wid]
    return ccel.build(wid)


OTHER = {
    "jesuit-relations-1632-1635": dict(
        build=build_jesuit,
        edition="The Jesuit Relations and Allied Documents, ed. R. G. Thwaites (Cleveland: Burrows, "
                "1896–1901), vols. V–VIII, the English translation: Le Jeune's Brief Relation (1632), "
                "his Relations of 1633, 1634 and 1635 (with Brébeuf's Huron Relation and Perrault on "
                "Cape Breton) and two letters, with Thwaites' notes; the French text, the Relation of "
                "1636 (continued in vol. IX) and the bibliographical data left out",
        source="Project Gutenberg #48562, #51262, #53138, #54797"),
    "richard-allen-life": dict(
        build=lambda wid: write(wid, [section(h, b) for h, b in allen_sections()]),
        edition="The Life, Experience, and Gospel Labours of the Rt. Rev. Richard Allen (Philadelphia: "
                "Martin & Boden, 1833), complete, with the Narrative of 1794 (with Absalom Jones) and "
                "the addresses printed with it",
        source="Documenting the American South, University of North Carolina (docsouth.unc.edu/neh/allen/)"),
}

BUILDERS = {**{w: build_gut for w in GUT}, **{w: build_ccel for w in CCEL}, "dante-divine-comedy": build_dante,
            **{w: c["build"] for w, c in OTHER.items()}}


def update_index(built):
    p = os.path.join(LIB, "index.json")
    idx = json.loads(open(p, encoding="utf-8").read())
    by_id = {e["id"]: e for e in idx}
    for wid, n in built.items():
        e = by_id.get(wid)
        if e is None:
            e = {"id": wid}
            idx.append(e); by_id[wid] = e
        e.update(CATALOG[wid])
        cfg = GUT.get(wid) or CCEL.get(wid) or OTHER[wid]
        e.update(totalSections=n, edition=cfg["edition"], source=cfg["source"], html_url=f"{wid}.html")
    abbrevs = [e["abbrev"] for e in idx]
    dup = {a for a in abbrevs if abbrevs.count(a) > 1}
    if dup:
        sys.exit(f"duplicate abbrevs: {sorted(dup)}")
    ko = hist.KEY_ORDER
    idx = [{k: e[k] for k in ko if k in e} | {k: v for k, v in e.items() if k not in ko} for e in idx]
    open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(idx, ensure_ascii=False, indent=2) + "\n")


def fetch():
    want = {f"gutenberg/pg{c['n']}.html": f"https://www.gutenberg.org/cache/epub/{c['n']}/pg{c['n']}-images.html"
            for c in GUT.values() if "n" in c}
    want.update({f"gutenberg/pg{n}.html": f"https://www.gutenberg.org/cache/epub/{n}/pg{n}-images.html"
                 for n in GIBBON_VOLS})
    paths = {"harnack_mission.xml": "h/harnack/mission", "wesley_journal.xml": "w/wesley/journal", "woolman_journal.xml": "w/woolman/journal",
             "finney_revivals.xml": "f/finney/revivals", "harnack_christianity.xml": "h/harnack/christianity"}
    want.update({f"ccel/{f}": f"https://ccel.org/ccel/{p}.xml" for f, p in paths.items()})
    want.update({f"gutenberg/pg{n}.html": f"https://www.gutenberg.org/cache/epub/{n}/pg{n}-images.html"
                 for n in JR_VOLS})
    want["docsouth/allen.html"] = "https://docsouth.unc.edu/neh/allen/allen.html"
    for rel, url in want.items():
        path = os.path.join(SRC, rel)
        if os.path.exists(path) and os.path.getsize(path) > 50_000:
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=300) as r:
            open(path, "wb").write(r.read())
        print("fetched", rel)
        time.sleep(2)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "fetch":
        fetch()
    elif cmd == "list":
        for w in BUILDERS:
            print(w, "-", (GUT.get(w) or CCEL.get(w) or OTHER[w])["source"])
    elif cmd == "build":
        ids = sys.argv[2:] or list(BUILDERS)
        update_index({w: BUILDERS[w](w) for w in ids})
    else:
        sys.exit(__doc__)

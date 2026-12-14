"""Wave 4 of the library expansion, batch B: the works that survive only as archive.org scans.

    python -I scripts/import-library-missions-b.py build [ID ...]
    python -I scripts/import-library-missions-b.py list
    python -I scripts/import-library-missions-b.py trial DIR [ID ...]   (write to DIR, index untouched)

Each is `<identifier>_djvu.txt`, cached in scratchpad/library-sources/archive/ by
scratchpad/ia_fetch.py, cut at the book's own headings (line numbers in the OCR text) with the
OCR helpers of scripts/import-library-polemics.py and scripts/import-library-beliefs-b.py.
Footnotes cannot be tied back to their calls and are left out; each edition line says so. Every
edition is pre-1931.

Plan: docs/plans/library-quality-and-expansion.md §5, wave 4.
"""
import importlib.util
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "scripts", file))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


pol = _load("pol", "import-library-polemics.py")
bb = pol.bb


def _junk(m):
    """A paragraph that is mostly not letters (a plate, a map, a smudge read as text) goes."""
    t = m.group(1)
    return "" if len(t) < 200 and sum(c.isalpha() or c == " " for c in t) < 0.75 * len(t) else m.group(0)


JUNK = (r"\s*<p>([^<]*)</p>", _junk)


def split_big(secs, limit=15000, target=10000):
    """A section over `limit` words -> parts of about `target` words, at paragraph breaks,
    headed 'Head, part N'."""
    import re
    out = []
    for x in secs:
        m = re.match(r'<section data-heading="[^"]*">\n  <h2 class="lib-section__title">(.*?)</h2>\n(.*)\n</section>$', x, re.S)
        lines = [y.strip() for y in m.group(2).split("\n") if y.strip()]
        words = len(bb.sw.plain(" ".join(lines)).split())
        if words <= limit:
            out.append(x); continue
        k = round(words / target); goal = words / k
        parts, cur, n = [], [], 0
        for y in lines:
            cur.append(y); n += len(bb.sw.plain(y).split())
            if n >= goal and len(parts) < k - 1 and y.startswith("<p>"):
                parts.append(cur); cur, n = [], 0
        parts.append(cur)
        out += [bb.sw.section(f"{bb.sw.plain(m.group(1))}, part {i}", part) for i, part in enumerate(parts, 1)]
    return out


def build(wid, fn, table, ends, fixes=()):
    """pol.build, with JUNK in the fixes and long sections split."""
    secs = bb.ocr_book(fn, pol.parts_of(fn, table), fix=pol.notes_out(fn, *ends))
    return bb.write_ocr(wid, split_big(pol.tidy(secs, list(fixes) + [JUNK])))


# ── Richard Watson, An Apology for the Bible, in Letters to Thomas Paine (1796; American Tract
#    Society reprint, c. 1880, with notices of Hume on miracles) ───────────────────────────────
WATSON_FN = "replytopaineorap00wats.txt"
WATSON = [
    ("Letter I", 90, 590), ("Letter II", 590, 1248), ("Letter III", 1248, 1594),
    ("Letter IV", 1594, 2356), ("Letter V", 2356, 3057), ("Letter VI", 3057, 3772),
    ("Letter VII", 3772, 4455), ("Letter VIII", 4455, 5213), ("Letter IX", 5213, 5846),
    ("Letter X", 5846, 6579),
    ("Hume's Denial of Miracles", 6579, 6698),
    ("Starkie's Examination of Hume's Argument", 6698, 6984),
    ("Gilbert West's Order of Events in the Resurrection", 6984, 7298),
]


# OCR slips in the passages the Christian-response notes on Paine quote (checked against the
# sense of the sentence; where a word is lost and not certain, the notes quote around it).
WATSON_FIXES = [
    (r"\bbehig\b", "being"), (r"\bdevourcrs\b", "devourers"), (r"\bimnatural\b", "unnatural"),
    (r"\bhisjrengeance\b", "his vengeance"), (r"\bJhat\b", "that"), (r"\bnivalidated\b", "invalidated"),
    (r"veracity\s+m\s+one\s+point", "veracity in one point"), (r"\band\.\s+this\s+proof", "and this proof"),
    (r"reality\s+of\s+faints", "reality of facts"), (r"\bmain\s+l\)art\b", "main part"),
    (r"\bauthor\s+oi\s+it", "author of it"), (r"\btliiit\b", "that"), (r"\bMouses\b", "Moses"),
    (r"Havre-dc-Grace", "Havre-de-Grace"), (r"\bIlavre-Marat", "Havre-Marat"), (r"\bwritino:", "writing"),
    (r"\bCloses\s+would\s+have\s+been\s+the\s+wfetcii\b", "Moses would have been the wretch"),
    (r"\bIiap\[\)iness\b", "happiness"), (r"\bto'all\b", "to all"), (r"\bag-es\b", "ages"),
    (r"\bcondemninjj\b", "condemning"), (r"\[Moses\b", "Moses"), (r"\barc\s+calculated", "are calculated"),
    (r"\bfin\s+his\s+abhorrence", "in his abhorrence"),
    (r"\bnodisagreement\b", "no disagreement"), (r"\btlieni\b", "them"), (r"\btlierc\b", "there"),
    (r"\bAfary\b", "Mary"), (r"\biivangel\[sts\b", "evangelists"),
    (r"\bthey\s+I\s+were\s+owned", "they were owned"), (r"\barc\s+enumerated", "are enumerated"),
    (r"\blie\s+was\s+ignorant", "He was ignorant"), (r"\bsuflfcient\b", "sufficient"),
    (r"\bHe\s+Is\s+always\s+mentioned\s+in\s+the\s+third\s+ITcrson", "he is always mentioned in the third person"),
    (r"\b1\s+did\s+not\s+think", "I did not think"), (r"\bac\s+count\b", "account"),
    (r"\bcnj\)able\b", "capable"), (r"\bliavc\b", "have"), (r"\bhccn\b", "been"), (r"\bAverc\b", "were"),
    (r"\bimpro\]\)able\b", "improbable"),
    (r"\bprcvidence\b", "providence"), (r"concern-\s+Rep-to\s+Paine-\s+13\s+ing\b", "concerning"),
    (r"\bmfetakcs\b", "mistakes"), (r"\bsul\)ject\b", "subject"), (r"—\s+iii\s+every", "— in every"),
    (r"\buirfold\b", "unfold"), (r"\bcontemphitiou\b", "contemplation"), (r"\binsufliciency\b", "insufficiency"),
    (r"\bI'ationally\b", "rationally"), (r"\bcomformable\b", "conformable"),
    (r"\bdei\)ends\b", "depends"), (r"\bui\)on\b", "upon"), (r"\binexperiena\b", "inexperience"),
    (r"\binexpcrioncc\b", "inexperience"), (r"\bviohition\b", "violation"), (r"\bpowcilul\b", "powerful"),
    (r"\bwcx'e\b", "were"), (r"\bthis\s+bo\s+not\b", "this be not"), (r"\bpincijple\b", "principle"),
    (r"\bviatter\b", "matter"), (r"\bdestntdion\b", "destruction"), (r"\bnmst\b", "must"),
    (r"\bhumnn\b", "human"), (r"\bIje\b", "be"), (r"\bwliicli\b", "which"),
    (r"\bin\s+other\s+ends,\s+it\s+is\s+plain", "in other words, it is plain"), (r"\beflfect\b", "effect"),
]


def build_watson(wid):
    return build(wid, WATSON_FN, WATSON, (90, 7298), fixes=WATSON_FIXES)


# ── Friedrich Schleiermacher, On Religion: Speeches to Its Cultured Despisers, tr. John Oman
#    (London: Kegan Paul, 1893) ──────────────────────────────────────────────────────────────────
SCHL_FN = "cu31924070675743.txt"     # Cornell's scan: the Toronto one (00schluoft) reads badly
SCHL = [
    ("First Speech: Defence", 2400, 3285),
    ("Explanations of the First Speech", 3285, 3448),
    ("Second Speech: The Nature of Religion", 3448, 6693),
    ("Explanations of the Second Speech", 6693, 7511),
    ("Third Speech: The Cultivation of Religion", 7511, 8537),
    ("Explanations of the Third Speech", 8537, 8698),
    ("Fourth Speech: Association in Religion, or Church and Priesthood", 8698, 10147),
    ("Explanations of the Fourth Speech", 10147, 11499),
    ("Fifth Speech: The Religions", 11499, 13380),
    ("Explanations of the Fifth Speech", 13380, 13931),
    ("Epilogue (1821), with Its Notes", 13931, 14292),
]


def build_schleiermacher(wid):
    return build(wid, SCHL_FN, SCHL, (2400, 14292), fixes=[(r"Ton know how tte aged", "You know how the aged")])


# ── Francisco de Vitoria, De Indis et De Iure Belli Relectiones, tr. John Pawley Bate, ed. Ernest
#    Nys (Washington: Carnegie Institution, 1917; Classics of International Law) ──────────────────
VITORIA_FN = "franciscidevicto0000vito.txt"
VITORIA = [
    ("On the Indians Lately Discovered, Section I: Whether the Indians Were True Owners", 5626, 6785),
    ("On the Indians Lately Discovered, Section II: The Unlawful Titles to Rule Them", 6785, 8371),
    ("On the Indians Lately Discovered, Section III: The Lawful Titles", 8371, 9313),
    ("On the Indians, or On the Law of War Made by the Spaniards on the Barbarians", 9313, 11340),
]


def drop_margins(a, b, short=34):
    """Bate's margin notes ("Threefold nature of this discussion.") come out of the OCR as blocks
    of short lines between blank lines; page numbers and the running head likewise. Blank them,
    keeping the line numbers."""
    import re
    def fix(raw):
        i = a - 1
        while i < b - 1:
            if not raw[i].strip():
                i += 1; continue
            j = i
            while j < b - 1 and raw[j].strip():
                j += 1
            block = [" ".join(x.split()) for x in raw[i:j]]
            if all(len(x) <= short for x in block) and not re.match(r"\d+\.\s+[A-Z]", block[0]):
                for k in range(i, j):
                    raw[k] = ""
            i = j
        return raw
    return fix


def build_vitoria(wid):
    secs = bb.ocr_book(VITORIA_FN, pol.parts_of(VITORIA_FN, VITORIA), fix=drop_margins(5626, 11340))
    return bb.write_ocr(wid, split_big(pol.tidy(secs, fixes=[
        (r"(?<=[a-z,;]) (?:3\d\d|4[0-7]\d) (?=[a-z])", " "),     # the page number, set in the line
        (r"t\\?&amp;jus gentium", "the jus gentium"), (r"onlyjust", "only just"),
        (r" p™Py®‘\"", ""), JUNK])))


# ── Samuel Crowther, Journal of an Expedition up the Niger and Tshadda Rivers (London: Church
#    Missionary House, 1855) ───────────────────────────────────────────────────────────────────
CROWTHER_FN = "journalofexpedit00crow.txt"
CROWTHER = [
    ("Preface (by the Church Missionary Society)", 175, 1050),
    ("Chapter I. From Abbeokuta to the Confluence", 1053, 2709),
    ("Chapter II. Up the Tshadda: Panda, the Bassa Country, the Mitshi, Keana", 2709, 4353),
    ("Chapter III. Zhibu and Hamaruwa, the Farthest Point", 4353, 6048),
    ("Chapter IV. The Return: Wukari, Anyishi, Panda", 6048, 7408),
    ("Chapter V. The Confluence, Idda, Onitsha and Aboh; Home", 7408, 8862),
    ("Appendix: The Countries on the Banks of the Niger and Binue (a letter of 1855)", 8862, 9247),
]


def build_crowther(wid):
    return build(wid, CROWTHER_FN, CROWTHER, (1053, 9247))   # the preface has no footnotes to strip


# ── World Missionary Conference, Edinburgh 1910, vol. I: Report of Commission I, Carrying the
#    Gospel to All the Non-Christian World (Edinburgh: Oliphant, Anderson & Ferrier, 1910) ─────
WMC_FN = "reportofcommissi01worluoft.txt"
WMC = [
    ("Introduction", 342, 479),
    ("Part I. The Opportunity and the Urgency of Carrying the Gospel to All the Non-Christian World", 479, 2483),
] + [(f"Part II. Survey of the Non-Christian World: {h}", a, b) for h, a, b in [
    ("Japan", 2483, 3297), ("Formosa", 3297, 3409), ("Korea", 3409, 3846),
    ("The Chinese Empire", 3846, 5452), ("Siam", 5452, 5577), ("British Malaya", 5577, 5695),
    ("The Dutch East Indies", 5695, 6003), ("The Philippine Islands", 6003, 6166),
    ("Australasia and Oceania", 6166, 6583), ("India", 6583, 7916), ("Ceylon", 7916, 8086),
    ("The Asiatic Levant", 8086, 9178), ("Central Asia", 9178, 9792), ("Africa", 9792, 11726),
    ("The Non-Christians of the Western Hemisphere", 11726, 12812), ("The Jews", 12812, 13434),
    ("Unoccupied Sections of the World", 13434, 13883)]] + [
    ("Part III. The Disposition of the Forces", 13883, 14269),
    ("Part III. The Relation of the Various Missionary Methods to Carrying the Gospel to All the "
     "Non-Christian World", 14269, 15189),
    ("Part III. The Church in the Mission Field as an Evangelistic Agency", 15189, 16310),
    ("Part III. The State of the Home Church in Its Bearing upon the Work", 16310, 16608),
    ("Part III. The Superhuman Factor in Carrying the Gospel to All the Non-Christian World", 16608, 17070),
    ("Part IV. Findings of the Commission", 17070, 17474),
    ("Supplement. Presentation and Discussion of the Report in the Conference", 20787, 22549),
]


def build_wmc(wid):
    return build(wid, WMC_FN, WMC, (342, 22549))


# ── Henry James Coleridge, The Life and Letters of St. Francis Xavier (London: Burns & Oates,
#    1872; 2nd ed., 1881), two volumes ───────────────────────────────────────────────────────────
XAVIER = [
    ("lifelettersofstf01coleuoft.txt", (88, 20321), [
        ("Preface", 88, 347),
        ("Book I, Chapter I. Francis Xavier at the University of Paris", 1865, 3397),
        ("Book I, Chapter II. Labours in Italy and Rome", 3397, 4278),
        ("Book I, Chapter III. Francis in Lisbon", 4278, 6399),
        ("Book II, Chapter I. Voyage to India, and First Labours at Goa", 6399, 7883),
        ("Book II, Chapter II. Francis Xavier among the Paravas", 7883, 9412),
        ("Book II, Chapter III. The Fishery Coast and Travancore", 9412, 12377),
        ("Book II, Chapter IV. Manaar, Jafanapatam and Meliapor", 12377, 16822),
        ("Book III, Chapter I. Francis at Malacca", 16822, 17557),
        ("Book III, Chapter II. The Moluccas", 17557, 19449),
        ("Book III, Chapter III. Four More Months in Malacca", 19449, 20321)]),
    ("thelifeandletter02coleuoft.txt", (1788, 26875), [
        ("Book IV, Chapter I. Francis Revisiting the Paravas", 1788, 3264),
        ("Book IV, Chapter II. Francis and Don Joam de Castro", 3264, 3948),
        ("Book IV, Chapter III. Francis Xavier and His Religious Brethren", 3948, 6071),
        ("Book IV, Chapter IV. Arrangement of the Missions in India", 6071, 8139),
        ("Book IV, Chapter V. Francis Starting for Japan", 8139, 11463),
        ("Book V, Chapter I. Voyage to Japan and Stay at Cagoxima", 11463, 13997),
        ("Book V, Chapter II. Firando, Amanguchi and Meaco", 13997, 15041),
        ("Book V, Chapter III. The King of Boungo", 15041, 16979),
        ("Book V, Chapter IV. Voyage from Japan to India", 16979, 18524),
        ("Book VI, Chapter I. Last Stay of Francis at Cochin and Goa", 18524, 23844),
        ("Book VI, Chapter II. Francis and Don Alvaro d'Ataide", 23844, 24563),
        ("Book VI, Chapter III. San Chan", 24563, 26875)]),
]


def build_xavier(wid):
    secs = []
    for fn, ends, table in XAVIER:
        # pages here often run on mid-sentence, which pol.notes_out takes for a footnote: footnotes
        # are found by tidy's own rules instead
        secs += pol.tidy(bb.ocr_book(fn, pol.parts_of(fn, table)), [JUNK])
    return bb.write_ocr(wid, split_big(secs))


# ── The Complete Works of Menno Simon (Elkhart, Indiana: John F. Funk & Brother, 1871), both
#    parts. Every page carries the treatise's name as its running head, and the OCR prints a
#    treatise's own heading the same way, so the cuts below are at the heading that is *not*
#    beside a page number: the first line of the treatise's text follows it. ──────────────────────
MENNO_FN = "completeworksofm00menn.txt"
FOUND = "Foundation of Christian Doctrine"
MENNO = [
    ("The Conversion of Menno Simon, and His Renunciation of the Church of Rome", 302, 912),
    ("An Account of the Persecutions of Menno Simon, and of His Last Years", 912, 1077),
    (f"{FOUND} (1539): Title and To the Reader", 1077, 1350),
    (f"{FOUND}: The Day of Grace", 1350, 1595),
    (f"{FOUND}: Sincere and True Repentance", 1595, 2189),
    (f"{FOUND}: A Supplication to the Magistracy", 2189, 2483),
    (f"{FOUND}: Concerning Baptism", 2483, 4409),
    (f"{FOUND}: The Lord's Holy Supper", 4409, 5890),
    (f"{FOUND}: Shunning Babylon", 5890, 6001),
    (f"{FOUND}: Sending Preachers", 6001, 6458),
    (f"{FOUND}: The Doctrine of the Preachers", 6458, 6948),
    (f"{FOUND}: The Conduct of Preachers", 6948, 7626),
    (f"{FOUND}: Counter Arguments of Babylon and Its Builders, with Their Replications", 7626, 8753),
    (f"{FOUND}: A Christian and Affectionate Exhortation to All in Authority", 8753, 10268),
    (f"{FOUND}: Appeal to the Learned", 10268, 10780),
    (f"{FOUND}: Appeal to the Common People", 10780, 11012),
    (f"{FOUND}: Appeal to Corrupt Sects", 11012, 11553),
    (f"{FOUND}: To the Bride, Kingdom, State and Church of the Lord", 11553, 11854),
    (f"{FOUND}: Conclusion of This Book", 11854, 12019),
    ("The True Christian Faith (1541, revised 1556)", 12019, 19126),
    ("The New Birth", 19126, 20297),
    ("An Exhortation to the Dispersed and Unknown Children of God", 20297, 20549),
    ("The Cross of Christ: A Consoling Admonition on the Sufferings and Persecutions of the Saints",
     20549, 24347),
    ("A Pleasing Meditation on the Twenty-fifth Psalm", 24347, 26144),
    ("The Spiritual Resurrection", 26144, 27001),
    ("A Fundamental Doctrine of Excommunication, Ban and Exclusion", 27001, 30232),
    ("A Pleasing Instruction on the Education of Children", 30232, 30808),
    ("Letters (Part I)", 30808, 31800),
    ("Reply to Gellius Faber (1554)", 32270, 44838),
    ("A Very Humble Supplication of the Poor, Despised Christians to the Magistrates", 44838, 45403),
    ("A Letter of Consolation to an Afflicted Widow", 45403, 45474),
    ("A Brief Complaint or Apology of the Despised Christians and Exiled Strangers", 45474, 45970),
    ("A Treatise on Excommunication (1558)", 45970, 47722),
    ("A Clear, Incontrovertible Confession, with a Reply to John a Lasco", 47722, 52182),
    ("A Confession of the Triune, Eternal and True God", 52182, 53053),
    ("Christian Baptism (1539)", 53053, 58015),
    ("Two Letters: A Letter of Caution on Discord, and Another Letter", 58015, 58164),
    ("The Reason Why Menno Simon Does Not Cease Teaching and Writing (1539)", 58164, 60661),
    ("A Fundamental and Clear Confession of the Poor and Distressed Christians (1552)", 60661, 62616),
    ("Questions and Answers on Separation (1550)", 62616, 63339),
    ("A Thorough Answer to Zylis and Lemmeke on the Ban (1559)", 63339, 64663),
    ("A Humble and Christian Justification and Replication (1552)", 64663, 67795),
    ("A Brief and Clear Confession of the Incarnation (1544)", 67795, 69437),
    ("An Admonishing Confession to John a Lasco and His Brethren", 69437, 70651),
    ("A Very Plain and Pointed Reply to Martin Micron (1556)", 70651, 76589),
    ("A Letter to Margaret, Wife of Rein Edes", 76589, 76780),
    ("A Very Sincere Epistle to Martin Micron (1556)", 76780, 79244),
    ("A Plain Proof that Jesus Christ Is the True, Promised, Spiritual David, against John of "
     "Leyden (1535)", 79244, 80903),
    ("A Kind Admonition on Church Discipline (1541)", 80903, 81753),
    ("A Letter, and Providential Deliverances of Menno Simon", 81753, 82090),
]


# The capital lines the OCR made sub-headings: a running head or a scrap of a title page goes
# (None); a real heading the OCR garbled is spelled out. Any not listed is kept as it is.
MENNO_H3 = {
    **{h: None for h in [
        "Of the Church of Kome", "Op the Church of Rome", "An Account of the Severe Persecutions",
        "The Day of Grace", "Sincere Teue Repentance", "Sincere", "Sincere and True Repentance",
        "Sincere Ivnd Tkue Kepentance", "Cowceknlna Baptism", "Mighty Word, His Eternal Wis",
        "Shunning Babylon", "Counter Arguments of Babylon and", "Counter Argibfents of Babylon and",
        "Counter Argibients of Babylon and", "Counter Arguments Op Babylon",
        "Affectionate Exhortation to All in Autiioeity", "To the Bride, Kingdom, State",
        "Church of the Lord, Grace and Peace", "And Church of the Lord", "Conclusion Op This Book",
        "The True Christian Faith", "A Fundamental Doctrine: From the", "An Exhortation to the Dispersed",
        "And Unknown Children Op God", "Excommunication", "The Education of Children",
        "Education of Chtlbben", "Education of Children", "John F. Funk", "Reply to a Publication",
        "A Very Humble Supplication: Of the Poor, Despised Christians", "A Very Btuivible Supplication",
        "A Brief Complaint or Apology", "A Brief Complaint Oe Apology",
        "For the Benefit of All Pious and God Fearing Children", "A Scriptural Explanation: Of Excommunication",
        "Reply to John a'lasco", "Eeply to John a'lasco", "Mejststo Simon's Confession",
        "God, Father, Son, and Holy Ghost", "A Confession of the Triune", "Eternal and True God",
        "A Confession of Fee Triune", "Does Not Cease Teaching and Writing", "B A P T I S M",
        "Tiie Swearing of Oaths", "The Swearing Op Oaths", "The Swearing of Oaths",
        "Thorough Answer: Replete Avitii", "Togethee with: Christian for a Troubled",
        "From the Word of God, Concerning the: New or Heavenly Birth",
        "A Fuidameital and Clear: Confession of the Poor, Afflicted Christians",
        "A Confession: Tiuune, Eternal, and True God, Father, Son, and Holy Ghost",
        "Oonceeiwng Thb: Sufferings, Oppressions: Word of God and His Testimony",
        "Tiie Motiier of Haklots Aisd Abominations of Tiif",
        'Hoav Both the Teachers and the Church of Christ Should Be Minded According to the Scriptures: "weitten to',
        "A Very Plain and Discreet: Anti-christian Doctrine, Akd Untrue Account of the Discussion: The "
        "Holy, Divine Scriptures"]},
    "How Christ, the Son of God, Is Also the Son of Abraham and David":
        "How Christ, the Son of God, Is Also the Son of Abraham and David, according to the Scriptures",
    "An Admonition Addressed to the Scokners of the Word": "An Admonition Addressed to the Scorners of the Word",
    "The Belief of the English or Zuixglians": "The Belief of the English or Zwinglians",
    "The True Cmistian Belief": "The True Christian Belief",
    "Xoah's Faith": "Noah's Faith",
    "The Faith of Caleb Axl) Joshua": "The Faith of Caleb and Joshua",
    "The Belief of the Pious Kixg Josiah": "The Belief of the Pious King Josiah",
    "The Faith of the Centurion of Caperxaum": "The Faith of the Centurion of Capernaum",
    "The Muiidekeji's Faith": "The Murderer's Faith",
    "To the Christiai Reader": "To the Christian Reader",
    "Tkue Apostolic Separation or Excommunication": "True Apostolic Separation or Excommunication",
    "Second Lettee": "Second Letter", "Third Lettek": "Third Letter", "Fourth Lettee": "Fourth Letter",
    "P E E R A C B": "Preface",
    "Of the Mission or Calliig of the Preachers": "Of the Mission or Calling of the Preachers",
    "Excommuncation, Ban or Separation": "Excommunication, Ban or Separation",
    "Concerning the Church, and an Instructive Comparison We May Distinguish between the Church of "
    "Christ, and the Church of Anti-christ": "Concerning the Church, and an Instructive Comparison by "
    "Which We May Distinguish between the Church of Christ and the Church of Antichrist",
    "The Signs by Which Both Churches May Be Kj(own": "The Signs by Which Both Churches May Be Known",
    "The True Signs by Which the Church Ok Christ May Be Known":
        "The True Signs by Which the Church of Christ May Be Known",
    'The True Signs by "which the Church of Anti-christ May Be Known':
        "The True Signs by Which the Church of Antichrist May Be Known",
    "The of the Learned Concerning Christ": "The Confession of the Learned Concerning Christ",
    "Incontrovertible Confession": "Part First",
    "Our Confession: Part Second": "Part Second: Our Confession",
    "Part Third": "Part Third: The Confutation",
    "Teachings of the Holy Apostles Coxcerxing Baptism IX the Water":
        "Teachings of the Holy Apostles Concerning Baptism in the Water",
    "How the Holy Ai'ostles Practiced Baptism in the Water": "How the Holy Apostles Practiced Baptism in the Water",
    "The Supper Op the Preachers: The Supper of the Preachers": "The Supper of the Preachers",
    "The Sweakikg of Oaths": "The Swearing of Oaths",
    "A True Confession: Scriptural Demonstration Op the Most Holy Incarnation Op Our: Beloved Lord "
    "Jesus Christ. Written to John a'lasco: And His Fellowlaborers at Emden":
        "A True Confession and Scriptural Demonstration of the Most Holy Incarnation of Our Beloved "
        "Lord Jesus Christ, Written to John a Lasco and His Fellow-Laborers at Emden",
    "How Partially Jhcron Kakrated Our First Discussion; How Silejstt Iie Is on the Principal Points; "
    "How He Garbles Mt Words and How He Adorns His Own":
        "How Partially Micron Narrated Our First Discussion; How Silent He Is on the Principal "
        "Points; How He Garbles My Words and How He Adorns His Own",
    "How and What Micron Confessed Durinct Our Second Discussion, and How Unfaithfully He Has Narrated It":
        "How and What Micron Confessed during Our Second Discussion, and How Unfaithfully He Has Narrated It",
    "To Show That Micron Says This, Without the Scriptures, and We That, According to Scripture":
        "Thirty-one Articles and Differences, to Show That Micron Says This without the Scriptures, "
        "and We That according to Scripture",
    "Forty-fiye Unscriptural Confessions: Explanations, False Glozings, Adulterated and Gaebled "
    "Scriptures, Presented": "Forty-five Unscriptural Confessions, Explanations, False Glozings, "
    "Adulterated and Garbled Scriptures",
    "Foullteen Inconsistencies, Which Must Result and Follow Feom the Foundation and Doctrine of Our "
    "Opponents": "Fourteen Inconsistencies, Which Must Result and Follow from the Foundation and "
    "Doctrine of Our Opponents",
    "The Foundation and Faith: Of Oxtr Opponents Conceening Citrist Jestjs, Together with Their "
    "Proper Contents: Fririts, Ends, and Prosase": "The Foundation and Faith of Our Opponents "
    "Concerning Christ Jesus, with Their Proper Contents, Fruits, End and Promise",
    "Our Doctrine and Faith in Jesus Christ: The Son of God, Together with Theie Propee Contents, "
    "Fruits, End, and Peomse": "Our Doctrine and Faith in Jesus Christ, the Son of God, with Their "
    "Proper Contents, Fruits, End and Promise",
    "And between Thy Seed and Her Seed":
        'Of Gen. 3:15, "I Will Put Enmity between Thee and the Woman, and between Thy Seed and Her Seed"',
    "Micron's Confession, in His Narrative, That Christ Is the Son of: God and of Man":
        "Micron's Confession, in His Narrative, That Christ Is the Son of God and of Man",
    "Concertino the Two Natures in Christ, How It Shottld Be Rightly Understood: According to the "
    "Scriptures": "Concerning the Two Natures in Christ, How It Should Be Rightly Understood "
    "according to the Scriptures",
    'That God the Fatkee Is Ths. Tette Tathee of the Whole Christ, His Son; and That: The "whole '
    'Christ Is a Texte Son of God, His Fathee, Which Inoeon: Oonteadicts in Jiiant Places, and Sats '
    'That It Is Not So': "That God the Father Is the True Father of the Whole Christ, His Son, and "
    "That the Whole Christ Is a True Son of God, His Father, Which Micron Contradicts in Many Places",
    "How the Diyine Word, in the Fullness of Time, Acdording to the Scriptures, Was Made Flesh":
        "How the Divine Word, in the Fullness of Time, according to the Scriptures, Was Made Flesh",
}
MENNO_LEAD = {"Letters (Part I)": "First Letter"}
MENNO_FIXES = [
    (r"\s*<p>Entered according to Act of Congress[^<]*</p>", ""),
    (r"\s*<p>[^<]{0,40}Librarian of Congress[^<]*</p>", ""),
    (r"\s*<p>JOHN F\. FUNK[^<]*</p>", ""),
    (r"\s*<p>Originally pub[^<]*</p>", ""),
    (r"\s*(?:<p>)?[^<>]*ojrijo\.ssita[^<]*</p>", ""),            # the motto, its <p> lost by the OCR helper
]


def fix_heads(sec, table, lead=None, drop=None, longest=120):
    """`table` applied to one section's sub-headings (None: the heading goes; a string: its
    spelling); one not listed goes if longer than `longest` (a title page) or if `drop` matches
    it. Where a heading that goes stood between two halves of a sentence, they are joined. A
    paragraph whose opening "[" or "|" the OCR helper took with its <p> gets them back."""
    import html as H
    import re

    def one(m):
        t = H.unescape(m.group(1))
        new = table.get(t, t)
        if new is None or (t not in table and (len(t) > longest or (drop and re.search(drop, t)))):
            return "\x00"
        return f"<h3>{H.escape(new, quote=False)}</h3>"
    sec = re.sub(r"<h3>(.*?)</h3>", one, sec)
    sec = re.sub(r"</p>\s*\x00\s*<p>(?=[a-z])", " ", sec)        # a sentence the head cut in two
    sec = re.sub(r"\s*\x00", "", sec)
    sec = re.sub(r"\n([ \t]*)(?![\s<])([^\n]*\]</p>)", r"\n\1<p>[\2", sec)
    sec = re.sub(r"\n([ \t]*)(?![\s<])([^\n]*</p>)", r"\n\1<p>\2", sec)
    sec = re.sub(r"\n[ \t]*<p>[\\\s]*(?=\n)", "", sec)                # a paragraph that is only a "\"
    sec = re.sub(r"(\n[ \t]*<p>[^\n]*?)[ \t]*(?=\n)",                  # ... and one that lost its </p>
                 lambda m: m.group(1) if m.group(1).endswith("</p>") else m.group(1) + "</p>", sec)
    for head, first in (lead or {}).items():
        sec = sec.replace(f'<h2 class="lib-section__title">{head}</h2>',
                          f'<h2 class="lib-section__title">{head}</h2>\n  <h3>{first}</h3>')
    return sec


def build_menno(wid):
    # no pol.notes_out: the two-column pages run on mid-sentence, and Menno's own notes are few
    secs = pol.tidy(bb.ocr_book(MENNO_FN, pol.parts_of(MENNO_FN, MENNO)), MENNO_FIXES + [JUNK])
    return bb.write_ocr(wid, split_big([fix_heads(x, MENNO_H3, MENNO_LEAD) for x in secs]))


# ── The Fundamentals: A Testimony to the Truth, ed. R. A. Torrey (Los Angeles: Bible Institute of
#    Los Angeles, 1917), four volumes: the ninety articles of the twelve booklets of 1910–1915, as
#    Torrey regathered them. The OCR's contents pages are illegible, so titles and authors are
#    given here, from the chapter openings. ─────────────────────────────────────────────────────
FUND_VOLS = [
    ("fundamentalstest0001unse.txt", "I", 16050, [
        (336, None, "Preface, by R. A. Torrey", 379),
        (397, "I", "The History of the Higher Criticism", "Dyson Hague"),
        (1859, "II", "The Mosaic Authorship of the Pentateuch", "George Frederick Wright"),
        (2377, "III", "Fallacies of the Higher Criticism", "Franklin Johnson"),
        (3292, "IV", "The Bible and Modern Criticism", "F. Bettex"),
        (4080, "V", "Holy Scripture and Modern Negations", "James Orr"),
        (4775, "VI", "Christ and Criticism", "Robert Anderson"),
        (5492, "VII", "Old Testament Criticism and New Testament Christianity", "W. H. Griffith Thomas"),
        (6463, "VIII", "The Tabernacle in the Wilderness: Did It Exist?", "David Heagle"),
        (8505, "IX", "The Internal Evidence of the Fourth Gospel", "G. Osborne Troop"),
        (8843, "X", "The Testimony of Christ to the Old Testament", "William Caven"),
        (9962, "XI", "The Early Narratives of Genesis", "James Orr"),
        (10503, "XII", "One Isaiah", "George L. Robinson"),
        (11318, "XIII", "The Book of Daniel", "Joseph D. Wilson"),
        (11890, "XIV", "The Doctrinal Value of the First Chapters of Genesis", "Dyson Hague"),
        (12587, "XV", "Three Peculiarities of the Pentateuch Which Are Incompatible with the "
                      "Graf-Wellhausen Theories of Its Composition", "Andrew Craig Robinson"),
        (12787, "XVI", "The Testimony of the Monuments to the Truth of the Scriptures", "George Frederick Wright"),
        (13727, "XVII", "The Recent Testimony of Archaeology to the Scriptures", "M. G. Kyle"),
        (14600, "XVIII", "Science and Christian Faith", "James Orr"),
        (15196, "XIX", "My Personal Experience with the Higher Criticism", "J. J. Reeve")]),
    ("fundamentalstest0002vari.txt", "II", 16621, [
        (354, "I", "The Inspiration of the Bible: Definition, Extent and Proof", "James M. Gray"),
        (1875, "II", "Inspiration", "L. W. Munhall"),
        (2605, "III", "The Moral Glory of Jesus Christ a Proof of Inspiration", "William G. Moorehead"),
        (3417, "IV", "The Testimony of the Scriptures to Themselves", "George S. Bishop"),
        (4165, "V", "The Testimony of the Organic Unity of the Bible to Its Inspiration", "Arthur T. Pierson"),
        (4815, "VI", "Fulfilled Prophecy a Potent Argument for the Bible", "Arno C. Gaebelein"),
        (6649, "VII", "Life in the Word", "Philip Mauro"),
        (9471, "VIII", "Is There a God?", "Thomas Whitelaw"),
        (10095, "IX", "God in Christ the Only Revelation of the Fatherhood of God", "Robert E. Speer"),
        (10725, "X", "The Deity of Christ", "Benjamin B. Warfield"),
        (11048, "XI", "The Virgin Birth of Christ", "James Orr"),
        (11641, "XII", "The God-Man", "John Stock"),
        (12519, "XIII", "The Person and Work of Jesus Christ", "John L. Nuelsen"),
        (13201, "XIV", "The Certainty and Importance of the Bodily Resurrection of Jesus Christ "
                       "from the Dead", "R. A. Torrey"),
        (14239, "XV", "The Personality and Deity of the Holy Spirit", "R. A. Torrey"),
        (14903, "XVI", "The Holy Spirit and the Sons of God", "W. J. Erdman"),
        (15558, "XVII", "Observations on the Conversion and Apostleship of St. Paul",
                        "Lord Lyttelton, condensed by J. L. Campbell"),
        (16134, "XVIII", "Christianity No Fable", "Thomas Whitelaw")]),
    ("fundamentalstest0003vari.txt", "III", 15768, [
        (236, "I", "The Biblical Conception of Sin", "Thomas Whitelaw"),
        (895, "II", "Paul's Testimony to the Doctrine of Sin", "Charles B. Williams"),
        (1556, "III", "Sin and Judgment to Come", "Robert Anderson"),
        (2131, "IV", "What Christ Teaches Concerning Future Retribution", "William C. Procter"),
        (2588, "V", "The Atonement", "Franklin Johnson"),
        (3180, "VI", "At-One-Ment by Propitiation", "Dyson Hague"),
        (4032, "VII", "The Grace of God", "C. I. Scofield"),
        (4548, "VIII", "Salvation by Grace", "Thomas Spurgeon"),
        (5324, "IX", "The Nature of Regeneration", "Thomas Boston"),
        (5537, "X", "Regeneration, Conversion, Reformation", "George W. Lasher"),
        (5876, "XI", "Justification by Faith", "H. C. G. Moule"),
        (6478, "XII", "The Doctrines That Must Be Emphasized in Successful Evangelism", "L. W. Munhall"),
        (7043, "XIII", "Preach the Word", "Howard Crosby"),
        (7466, "XIV", "Pastoral and Personal Evangelism, or Winning Men to Christ One by One",
                      "John Timothy Stone"),
        (8412, "XV", "The Sunday School's True Evangelism", "Charles Gallaudet Trumbull"),
        (9268, "XVI", "The Place of Prayer in Evangelism", "R. A. Torrey"),
        (9708, "XVII", "Foreign Missions, or World-Wide Evangelism", "Robert E. Speer"),
        (10583, "XVIII", "A Message from Missions to the Modern Ministry", "Charles A. Bowen"),
        (11241, "XIX", "What Missionary Motives Should Prevail?", "Henry W. Frost"),
        (11777, "XX", "Consecration", "Henry W. Frost"),
        (12188, "XXI", "Is Romanism Christianity?", "T. W. Medhurst"),
        (12719, "XXII", "Rome, the Antagonist of the Nation", "J. M. Foster"),
        (13277, "XXIII", "The True Church", "J. C. Ryle"),
        (13477, "XXIV", "The Testimony of Foreign Missions to the Superintending Providence of God",
                        "Arthur T. Pierson"),
        (14292, "XXV", "The Purposes of the Incarnation", "G. Campbell Morgan"),
        (15445, "XXVI", "Tributes to Christ and the Bible by Brainy Men Not Known as Active Christians",
                        None)]),
    ("fundamentalstest0004vari.txt", "IV", 15296, [
        (264, "I", "Modern Philosophy", "Philip Mauro"),
        (1223, "II", "The Knowledge of God", "David James Burrell"),
        (1670, "III", "The Wisdom of This World", "A. W. Pitzer"),
        (2050, "IV", "The Science of Conversion", "H. M. Sydenstricker"),
        (2500, "V", "The Decadence of Darwinism", "Henry H. Beach"),
        (3087, "VI", "The Passing of Evolution", "George Frederick Wright"),
        (3770, "VII", "Evolutionism in the Pulpit", "an Occupant of the Pew"),
        (4138, "VIII", "The Church and Socialism", "Charles R. Erdman"),
        (4637, "IX", "Millennial Dawn: A Counterfeit of Christianity", "William G. Moorehead"),
        (5576, "X", "Mormonism: Its Origin, Characteristics, and Doctrines", "R. G. McNiece"),
        (6366, "XI", "Eddyism, Commonly Called “Christian Science”", "Maurice E. Wilson"),
        (7110, "XII", "Modern Spiritualism Briefly Tested by Scripture", "Algernon J. Pollock"),
        (7939, "XIII", "Satan and His Kingdom", "Jessie Penn-Lewis"),
        (8641, "XIV", "Why Save the Lord's Day?", "Daniel Hoffman Martin"),
        (9202, "XV", "The Apologetic Value of Paul's Epistles", "E. J. Stobo"),
        (9540, "XVI", "The Divine Efficacy of Prayer", "Arthur T. Pierson"),
        (10297, "XVII", "The Proof of the Living God, as Found in the Prayer Life of George Müller, "
                        "of Bristol", "Arthur T. Pierson"),
        (11058, "XVIII", "Our Lord's Teachings about Money", "Arthur T. Pierson"),
        (11454, "XIX", "The Scriptures", "A. C. Dixon"),
        (11823, "XX", "What the Bible Contains for the Believer", "George F. Pentecost"),
        (12404, "XXI", "The Hope of the Church", "John McNicol"),
        (12988, "XXII", "The Coming of Christ", "Charles R. Erdman"),
        (13536, "XXIII", "The Testimony of Christian Experience", "E. Y. Mullins"),
        (13986, "XXIV", "A Personal Testimony", "Howard A. Kelly"),
        (14139, "XXV", "A Personal Testimony", "H. W. Webb-Peploe"),
        (14335, "XXVI", "The Personal Testimony of Charles T. Studd", None),
        (14661, "XXVII", "A Personal Testimony", "Philip Mauro")]),
]


def fund_heads(raw):
    """The page heads go: 'NNN The Fundamentals' on the left page, the article's title and the
    page number on the right (title case; an all-capital line with a figure is a chart)."""
    import re
    out = []
    for l in raw:
        s = l.strip()
        if re.fullmatch(r"\d{1,3}\s+The\s+Fundamentals\.?", s):
            out.append(""); continue
        m = re.fullmatch(r"(?:\d{1,3}\s+)?([A-Z][^\d]{4,90}?)\s+\d{1,3}", s)
        if m and not m.group(1).isupper():
            w = [x for x in re.findall(r"[A-Za-z’']+", m.group(1)) if len(x) > 3]
            if w and sum(x[0].isupper() for x in w) / len(w) >= 0.6:
                out.append(""); continue
        out.append(l)
    return out


FUND_H3 = {
    **{h: None for h in [
        "R. a. Torrey", "Lible Bible for an Infallible Church”, and",
        "Statement Is Correct in Words, but by Concealment Con",
        "the Bible_as We Now Have It, in-its Variouss, Translations» and Revisions, “when Freed Prom All "
        "Errors and Mistakes of: The Very Word of God, and Consequently Wholly Without Error",
        "Trine, Their Outshining Light, Their Native Radiance, the Glow of the Divine, the Witness of the Spirit",
        "Vie Pe Drans Eagabiligy © Scre Ru Res",
        "lethim Etapis Tatars T Core, and Whosoever Will: The Water/of Eife",
        "Ceris Is Aee", "Lives All the Practical Implications of This Revelation of the Father-character "
        "of Gop in Jesus Christ. for", "Ception of God Throws upon Our Life of Prayer. I Sus",
        "And Efruthfucness of the Gosper Narrad Ives", "Characteristics of the Aolnispirni",
        "Lis Re Ses Pork at", "Iva the “practical: The Power of His Death",
        "Editor “scofield Reference Bible", "Cincinnati, Ohio", "Op Onaunaons",
        "In Thus Limiting Himself to the Preaching of God's Word, the Preacher Is Not Circumscribing His Power"]},
    "Definition of “the Higher Criticism": "Definition of “the Higher Criticism”",
    "assured Results” of the Higher Criticism": "“Assured Results” of the Higher Criticism",
    "Sixth Fallacy: The Psalms Written After the": "Sixth Fallacy: The Psalms Written after the Exile",
    "Seventh Fallacy: Deuteronomy Not Written by": "Seventh Fallacy: Deuteronomy Not Written by Moses",
    "revelation in Nature": "Revelation in Nature",
    "The Disintegration of “deutero-isaiah": "The Disintegration of “Deutero-Isaiah”",
    "The Piresent State of the Question": "The Present State of the Question",
    "The Absence of the Name “jerusalem” from the Entateuch":
        "The Absence of the Name “Jerusalem” from the Pentateuch",
    "Ile. Proof of Sinspiration": "II. Proof of Inspiration",
    "Ee Christs Morae-glory the Humanity of Jesus": "Christ’s Moral Glory: The Humanity of Jesus",
    "I. The Incarnate Word, and the Written Word: Both Are “elving":
        "I. The Incarnate Word and the Written Word: Both Are “Living”",
    "Ll, Nol Debinitions of, Life": "II. No Definitions of Life",
    "VI. The Sible Is Indestructible": "VI. The Bible Is Indestructible",
    "III. The Boast of the Materialist “i Do Not Need a God, I Can Run the Universe Without One":
        "III. The Boast of the Materialist: “I Do Not Need a God, I Can Run the Universe without One”",
    "U. the Internac Proofs’ of the Tru Lheueness Oe Theitgospfelt Records":
        "The Internal Proofs of the Truthfulness of the Gospel Records",
    "U the Circumstantial E Videncespor Shere Resurrection of Christ":
        "The Circumstantial Evidences of the Resurrection of Christ",
    "Ws Surreme Excellence": "Its Supreme Excellence", "ls Perfecre Adaptation": "Its Perfect Adaptation",
    "Ims Tconspicuoustsuccess": "Its Conspicuous Success",
    "T.,, Lhe Nature, of Sin": "I. The Nature of Sin", "Ill.« the Origin of Sin": "III. The Origin of Sin",
    "Ted He Culpabiliey: Of Sin": "IV. The Culpability of Sin",
    "What Dip Our Lord Teach as to the Certainty of": "What Did Our Lord Teach as to the Certainty of",
    "I. -the Evangelico-ecclesiastical the Consensus of All the Churches":
        "I. The Evangelico-Ecclesiastical: The Consensus of All the Churches",
    "Is “grace” Definable": "Is “Grace” Definable?",
    "I. Rome Is the Nation’s Antagonist Becavse It Is a Corrupt and Corrupting Sysfee of":
        "I. Rome Is the Nation’s Antagonist because It Is a Corrupt and Corrupting System",
    "the Case Diagnosed": "The Case Diagnosed", "Summmary of the False Doctrines of Millennial Dawn":
        "Summary of the False Doctrines of Millennial Dawn",
    "seducing Spirits": "Seducing Spirits", "IV. A, Bislical Motive for Bible Study": "IV. A Biblical Motive for Bible Study",
    "he Clew to All Philosophies": "The Clew to All Philosophies", "The Mediaval View": "The Mediaeval View",
}
FUND_FIXES = [
    (r"(\w)\d{2,3}[;:,.]?\s?‘?The Fundamentals[.,:;]* (?=[a-z])", r"\1"), # con182 The Fundamentals scious
    (r"\s\d{2,3}[;:,.]?\s?‘?The Fundamentals[.,:;]*(?=[\s<])", ""),   # a page head run into the text
]


def fund_h3(sec):
    import re
    sec = fix_heads(sec, FUND_H3, drop=r"^By,? Rev\b|^article \d")
    sec = re.sub(r"<h3>(?:Ill|Il1|I1I)[.,«]?\s+", "<h3>III. ", re.sub(r"<h3>Vill\.\s", "<h3>VIII. ", sec))
    return re.sub(r"(<h3>[IVX]+\. )([a-z])", lambda m: m.group(1) + m.group(2).upper(), sec)


def build_fundamentals(wid):
    secs = []
    for fn, vol, end, table in FUND_VOLS:
        parts = []
        for i, (a, ch, title, who) in enumerate(table):
            b = table[i + 1][0] if i + 1 < len(table) else end
            if ch is None:                              # the preface: its own end line
                parts.append((title, a, who)); continue
            head = f"Vol. {vol}, ch. {ch}. {title}" + (f" ({who})" if who else "")
            parts.append((head, a, b))
        secs += pol.tidy(bb.ocr_book(fn, pol.parts_of(fn, parts), fix=fund_heads), FUND_FIXES + [JUNK])
    return bb.write_ocr(wid, split_big([fund_h3(x) for x in secs]))


BUILDERS = {
    "the-fundamentals": build_fundamentals,
    "menno-simons-complete-works": build_menno,
    "watson-apology-for-bible": build_watson,
    "schleiermacher-on-religion": build_schleiermacher,
    "vitoria-de-indis": build_vitoria,
    "crowther-niger-journal": build_crowther,
    "edinburgh-1910-commission-one": build_wmc,
    "xavier-life-letters": build_xavier,
}

EDITIONS = {
    "menno-simons-complete-works": (
        "The Complete Works of Menno Simon, translated from the original Dutch or Holland (Elkhart, "
        "Indiana: John F. Funk and Brother, 1871), both parts: every treatise and letter in it, with "
        "the accounts of his conversion, persecutions and deliverances; the publishers' preface and "
        "the subject indexes left out",
        "archive.org OCR (completeworksofm00menn)"),
    "the-fundamentals": (
        "The Fundamentals: A Testimony to the Truth, ed. R. A. Torrey (Los Angeles: Bible Institute "
        "of Los Angeles, 1917), all four volumes: Torrey's preface and the ninety articles of the "
        "twelve booklets of 1910\u20131915 as he regathered them (he left out \u201ca very few\u201d); "
        "the publisher's book lists left out",
        "archive.org OCR (fundamentalstest0001unse, fundamentalstest0002vari, "
        "fundamentalstest0003vari, fundamentalstest0004vari)"),
    "xavier-life-letters": (
        "Henry James Coleridge, S.J., The Life and Letters of St. Francis Xavier (London: Burns and "
        "Oates, 1872; 2nd ed. 1881), both volumes: his life told chiefly through his own letters, in "
        "Coleridge's translation; the footnotes left out",
        "archive.org OCR (lifelettersofstf01coleuoft, thelifeandletter02coleuoft)"),
    "edinburgh-1910-commission-one": (
        "World Missionary Conference, 1910, vol. I: Report of Commission I, Carrying the Gospel to "
        "All the Non-Christian World (Edinburgh and London: Oliphant, Anderson & Ferrier; New York: "
        "Revell, 1910): the report, the findings and the debate in the Conference; the lists of "
        "correspondents, the scheme for a world survey, the statistical tables as far as the OCR "
        "could not read them, the index and the footnotes left out",
        "archive.org OCR (reportofcommissi01worluoft)"),
    "crowther-niger-journal": (
        "Samuel Crowther, Journal of an Expedition up the Niger and Tshadda Rivers, Undertaken by "
        "Macgregor Laird in Connection with the British Government, in 1854 (London: Church "
        "Missionary House, 1855): the Society's preface, the five chapters and the first appendix; "
        "the word lists and Bleek's note on them left out, and the footnotes",
        "archive.org OCR (journalofexpedit00crow)"),
    "vitoria-de-indis": (
        "Francisco de Vitoria, De Indis et De Iure Belli Relectiones (lectures of 1539), tr. John "
        "Pawley Bate, ed. Ernest Nys (Washington: Carnegie Institution, 1917; Classics of "
        "International Law): both relectiones in English; Nys's introduction, the Latin text and "
        "the footnotes left out",
        "archive.org OCR (franciscidevicto0000vito)"),
    "watson-apology-for-bible": (
        "Richard Watson, An Apology for the Bible, in a Series of Letters Addressed to Thomas Paine "
        "(1796), as reprinted by the American Tract Society, New York (c. 1880) under the title Reply "
        "to Paine, with its appended notices of Hume's denial of miracles, Starkie's examination of "
        "Hume's argument and Gilbert West's order of the Resurrection appearances; all ten letters; "
        "the footnotes left out",
        "archive.org OCR (replytopaineorap00wats)"),
    "schleiermacher-on-religion": (
        "Friedrich Schleiermacher, On Religion: Speeches to Its Cultured Despisers, tr. John Oman "
        "(London: Kegan Paul, Trench, Trübner, 1893): the five speeches (third edition, 1821) with "
        "Schleiermacher's own Explanations and the Epilogue; Oman's introduction, his account of the "
        "first edition and the index left out, and the footnotes",
        "archive.org OCR (cu31924070675743)"),
}

CATALOG = {
    "menno-simons-complete-works": dict(
        abbrev="MennoCW", title="The Complete Works of Menno Simons", year=1539, type="treatise",
        tradition="anabaptist", era="reformation", author="Menno Simons",
        desc="The Dutch priest who left Rome in 1536 and gathered the scattered, persecuted "
             "Anabaptists after the M\u00fcnster disaster, in his own words: his conversion, the "
             "Foundation of Christian Doctrine, The True Christian Faith, The New Birth, The Cross of "
             "Christ, on baptism, the Lord's Supper, discipline and the ban, nonresistance and the "
             "oath, and his debates with Gellius Faber, John a Lasco and Martin Micron. Written "
             "1535\u20131561, while a price was on his head.",
        perspective="Menno's teaching that Christ's flesh came from heaven and not from Mary (the "
                    "subject of his replies to a Lasco and Micron) was rejected by Catholic, "
                    "Lutheran and Reformed churches alike, and most later Mennonites let it drop. "
                    "His opponents' side is in Calvin and the Reformed confessions in this library."),
    "the-fundamentals": dict(
        abbrev="Fund", title="The Fundamentals: A Testimony to the Truth", year=1910, type="apologetics",
        tradition="evangelical", era="modern",
        author="R. A. Torrey, A. C. Dixon (eds.); James Orr, B. B. Warfield, H. C. G. Moule, J. C. Ryle and others",
        desc="Ninety articles sent free to some 300,000 ministers and missionaries, 1910\u20131915, "
             "defending the inspiration of Scripture against the higher criticism, the deity, virgin "
             "birth and bodily resurrection of Christ, the atonement and justification, and the "
             "missionary task; with answers to evolutionism, Rome, Mormonism, Christian Science, "
             "Millennial Dawn and spiritualism, and personal testimonies.",
        perspective="The work that gave Fundamentalism its name: conservative Protestant apologetics "
                    "of 1910\u20131915. Its pieces against Rome, Mormonism, Christian Science and "
                    "other movements are polemic of their time. Its writers differ among themselves: "
                    "Orr and Wright allow an old earth and some development of species."),
    "xavier-life-letters": dict(
        abbrev="XavLL", title="The Life and Letters of St. Francis Xavier", year=1872, type="history",
        tradition="roman-catholic", era="reformation", author="Francis Xavier; Henry James Coleridge",
        desc="The first Jesuit missionary's own letters from Goa, the pearl-fishers' coast of India, "
             "Malacca, the Moluccas and Japan, 1541–1552, set in a life of him: baptizing thousands, "
             "learning languages, pleading with the Portuguese governors, and dying on an island off "
             "China while waiting to enter it.",
        perspective="A Jesuit's life of a Jesuit saint, written for devotion as well as history: "
                    "Coleridge accepts the miracle stories of the canonization process, which "
                    "Xavier's own letters do not claim."),
    "edinburgh-1910-commission-one": dict(
        abbrev="Edin1", title="Carrying the Gospel to All the Non-Christian World (Edinburgh 1910, "
                              "Commission I)", year=1910, type="history", tradition="ecumenical",
        era="modern", author="World Missionary Conference, Commission I (chairman John R. Mott)",
        desc="The first report of the Edinburgh conference that began the modern ecumenical "
             "movement: why the gospel could and should reach every people within a generation, a "
             "survey of the whole non-Christian world field by field in 1910, the forces and methods "
             "of missions, the 'native church' as the chief evangelist, and the debate on the floor."),
    "crowther-niger-journal": dict(
        abbrev="CrowNig", title="Journal of an Expedition up the Niger and Tshadda Rivers", year=1855,
        type="history", tradition="anglican", era="modern", author="Samuel Ajayi Crowther",
        desc="The Yoruba missionary, rescued from a slave ship as a boy and later the first African "
             "Anglican bishop, keeps the journal of the 1854 Pleiad voyage up the Niger and the Benue: "
             "the peoples, kings, markets and languages along the river, the ravages of the slave "
             "raids, and the openings he found for missions led by Africans."),
    "vitoria-de-indis": dict(
        abbrev="VitInd", title="On the Indians and On the Law of War", year=1539, type="treatise",
        tradition="roman-catholic", era="reformation", author="Francisco de Vitoria",
        desc="The Dominican professor at Salamanca asks by what right Spain rules the Indians of the "
             "Americas: they were true owners of their lands, neither emperor nor pope is lord of the "
             "world, unbelief and sin are no ground for conquest; then what makes a war just. The "
             "founding text of international law, given within a generation of the conquest."),
    "watson-apology-for-bible": dict(
        abbrev="WatsAp", title="An Apology for the Bible, in Letters to Thomas Paine", year=1796,
        type="apologetics", tradition="anglican", era="modern", author="Richard Watson",
        desc="The Bishop of Llandaff answers Part II of Paine's Age of Reason letter by letter: the "
             "authorship and dates of the books of Moses, the histories and prophets, the Gospels and "
             "the Resurrection, written courteously and widely reprinted as the standard reply. With "
             "short pieces on Hume's argument against miracles."),
    "schleiermacher-on-religion": dict(
        abbrev="SchlRel", title="On Religion: Speeches to Its Cultured Despisers", year=1799,
        type="philosophy", tradition="reformed", era="modern", author="Friedrich Schleiermacher",
        desc="Five speeches to the educated Romantics of Berlin who had given up religion: religion is "
             "neither doctrine nor morality but the 'sense and taste for the Infinite', lived in "
             "communities and in the historical religions, Christianity above all. The founding book "
             "of liberal Protestant theology, with the notes he added in 1821.",
        perspective="The founding work of liberal Protestantism: Schleiermacher grounds religion in "
                    "feeling rather than in revelation and doctrine. Hodge and Machen (both in this "
                    "library) answer the theology it began; the library's passage-level response is "
                    "planned (pass 4)."),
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
        update_index({wid: BUILDERS[wid](wid) for wid in ids})
    elif cmd == "trial":
        bb.ocr.OUT = sys.argv[2]
        for wid in sys.argv[3:] or list(BUILDERS):
            BUILDERS[wid](wid)
    else:
        sys.exit(__doc__)

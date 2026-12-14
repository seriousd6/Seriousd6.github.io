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


def build_watson(wid):
    return build(wid, WATSON_FN, WATSON, (90, 7298))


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


BUILDERS = {
    "watson-apology-for-bible": build_watson,
    "schleiermacher-on-religion": build_schleiermacher,
    "vitoria-de-indis": build_vitoria,
    "crowther-niger-journal": build_crowther,
    "edinburgh-1910-commission-one": build_wmc,
    "xavier-life-letters": build_xavier,
}

EDITIONS = {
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

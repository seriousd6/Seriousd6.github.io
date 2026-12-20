"""Replace excerpted library works with complete texts from CCEL (ThML XML), as v2 HTML.

    python -I scripts/import-ccel-works.py fetch
    python -I scripts/import-ccel-works.py build [ID ...]
    python -I scripts/import-ccel-works.py list

Sources (all pre-1931 editions, US public domain) are cached in scratchpad/library-sources/ccel/.
Each work's parts are taken from the source's own divisions; translators' and editors' prefaces,
prolegomena and indexes are left out, the editors' notes are kept as <aside class="lib-fn">.
The catalog entry gets `html_url`, `edition`, `source` and `totalSections`; a `textType` of
"selections" or "overview" is removed, since the work is now whole.

Why: the plan's §2.2 (docs/plans/library-quality-and-expansion.md) — The City of God was 2,214
words of about 430,000, Eusebius 8,386 of about 150,000, and so on.
"""
import html
import importlib.util
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "data", "library")
CACHE = os.path.join(ROOT, "scratchpad", "library-sources", "ccel")
UA = "library-import/1.0 (offline Bible study site)"

_spec = importlib.util.spec_from_file_location(
    "imp", os.path.join(ROOT, "scripts", "import-library-texts.py"))
imp = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(imp)
inline_html, esc, plain, roman = imp.inline_html, imp.esc, imp.plain, imp.roman

SOURCES = {f: f"https://ccel.org/ccel/{p}.xml" for f, p in {
    "schaff_npnf102.xml": "s/schaff/npnf102", "schaff_npnf103.xml": "s/schaff/npnf103",
    "schaff_npnf107.xml": "s/schaff/npnf107", "schaff_npnf201.xml": "s/schaff/npnf201",
    "schaff_npnf204.xml": "s/schaff/npnf204", "schaff_npnf207.xml": "s/schaff/npnf207",
    "schaff_npnf209.xml": "s/schaff/npnf209", "schaff_npnf212.xml": "s/schaff/npnf212", "schaff_npnf110.xml": "s/schaff/npnf110",
    "schaff_npnf211.xml": "s/schaff/npnf211", "schaff_npnf210.xml": "s/schaff/npnf210",
    "schaff_creeds2.xml": "s/schaff/creeds2", "schaff_npnf214.xml": "s/schaff/npnf214",
    "luther_bondage.xml": "l/luther/bondage", "catherine_dialog.xml": "c/catherine/dialog",
    "dionysius_works.xml": "d/dionysius/works", "john_cross_dark_night.xml": "j/john_cross/dark_night",
    "teresa_castle2.xml": "t/teresa/castle2", "owen_mort.xml": "o/owen/mort",
    "bonaventure_mindsroad.xml": "b/bonaventure/mindsroad", "watson_divinity.xml": "w/watson/divinity",
    "bunyan_pilgrim.xml": "b/bunyan/pilgrim", "eckhart_sermons.xml": "e/eckhart/sermons",
    "schaff_anf03.xml": "s/schaff/anf03", "edwards_affections.xml": "e/edwards/affections",
    "anselm_basic_works.xml": "a/anselm/basic_works", "luther_smallcat.xml": "l/luther/smallcat",
    "law_serious_call.xml": "l/law/serious_call", "anonymous2_cloud.xml": "a/anonymous2/cloud",
    "benedict_rule.xml": "b/benedict/rule", "murray_deeper.xml": "m/murray/deeper",
    "ignatius_exercises.xml": "i/ignatius/exercises", "taylor_holy_living.xml": "t/taylor/holy_living",
}.items()}


NAZ_ORATIONS = ["I", "II", "III", "VII", "VIII", "XII", "XVI", "XVIII", "XXI", "XXVII", "XXVIII",
                "XXIX", "XXX", "XXXI", "XXXIII", "XXXIV", "XXXVII", "XXXVIII", "XXXIX", "XL", "XLI",
                "XLII", "XLIII", "XLV"]


def book(prefix="Book"):
    return lambda i, a: f"{prefix} {roman(i)}"


def titled(i, a):
    return a["title"].strip().rstrip(".")


def john_ref(title):
    """NPNF's 'Chapter II. 23–25; III. 1–5.' → 'John 2:23–25; 3:1–5'."""
    t = re.sub(r"^Chapter\s+", "", title.strip().rstrip("."))
    t = re.sub(r"\b([IVXL]+)\.\s*(\d)", lambda m: f"{imp.unroman(m.group(1))}:{m.group(2)}", t)
    return "John " + t


def clean_head(h):
    h = re.sub(r"\s+", " ", h.replace("\xa0", " ")).strip()
    if h.upper() == h and re.search(r"[A-Z]{3}", h):
        h = imp.title_case(h)
    return h


TITLE_LINE = re.compile(r"^(book|chapter|part|section|oration)\s+[ivxlc\d]+\b|^[ivxlc\d]+$"
                        r"|^the (first|second|third|fourth|"
                        r"fifth|sixth|seventh|eighth|ninth|tenth) (book|part)\b")


CYRIL = ["Procatechesis (Prologue)", "Lecture I — To those who are to be enlightened",
         "Lecture II — On repentance and the remission of sins", "Lecture III — On baptism",
         "Lecture IV — On the ten points of doctrine", "Lecture V — Of faith",
         "Lecture VI — Of the unity of God", "Lecture VII — The Father", "Lecture VIII — Almighty",
         "Lecture IX — Maker of heaven and earth", "Lecture X — One Lord Jesus Christ",
         "Lecture XI — The only-begotten Son of God", "Lecture XII — Incarnate, and made man",
         "Lecture XIII — Crucified and buried", "Lecture XIV — And rose again from the dead",
         "Lecture XV — And shall come in glory", "Lecture XVI — One Holy Ghost",
         "Lecture XVII — The Holy Ghost, continued",
         "Lecture XVIII — One holy catholic church, the resurrection, the life everlasting",
         "Lecture XIX — On the mysteries I: before baptism", "Lecture XX — On the mysteries II: of baptism",
         "Lecture XXI — On the mysteries III: on chrism",
         "Lecture XXII — On the mysteries IV: the body and blood of Christ",
         "Lecture XXIII — On the mysteries V: the liturgy and communion"]


def anselm_head(i, a):
    return "Preface" if i == 1 else f"Book {'I' if i < 27 else 'II'}, {titled(i, a)}".replace("(b.)", "(b)")


EDWARDS = ["Introduction", "Part I: The nature of the affections, and their importance in religion",
           "Part II: What are no certain signs", "Part II, 1: They are very great, or raised very high",
           "Part II, 2: They have great effects on the body", "Part II, 3: They make people talk much of religion",
           "Part II, 4: They did not come from the person's own effort",
           "Part II, 5: They come with texts of Scripture", "Part II, 6: There is an appearance of love",
           "Part II, 7: Many kinds of affection come together",
           "Part II, 8: Comfort and joy follow conviction, in a certain order",
           "Part II, 9: They lead to much time spent in worship", "Part II, 10: They lead people to praise God aloud",
           "Part II, 11: They make people very confident", "Part II, 12: Others are moved and pleased by them",
           "Part III: The signs of truly gracious and holy affections",
           "Part III, 1: They arise from the work of the Spirit on the heart",
           "Part III, 2: They rest on the excellence of divine things themselves",
           "Part III, 3: They are founded on the beauty of holiness",
           "Part III, 4: They arise from a mind enlightened to understand divine things",
           "Part III, 5: They come with a firm conviction that divine things are real",
           "Part III, 6: They come with humility", "Part III, 7: They come with a change of nature",
           "Part III, 8: They bring the gentle spirit of Christ", "Part III, 9: They soften the heart",
           "Part III, 10: They have symmetry and proportion",
           "Part III, 11: The higher they rise, the more the soul longs for more",
           "Part III, 12: They bear fruit in Christian practice"]


def edwards_head(i, a):
    return EDWARDS[i - 1]


def cyril_head(i, a):
    return CYRIL[i - 1]


# id → configuration. `parts`: (parent div id, child level) to take every child of, or a list
# of div ids. `skip`: child ids or title words to leave out. `head`: section heading.
WORKS = {
    "leo-tome": dict(
        src="schaff_npnf212.xml", parts=["ii.iv.xxviii"],
        head=lambda i, a: "Letter XXVIII — To Flavian, called the Tome",
        edition="Tr. C. L. Feltoe (NPNF II.12, 1895), complete", source="CCEL, NPNF II.12"),
    "cyril-catechetical-lectures": dict(
        src="schaff_npnf207.xml", parts=("ii", 2), skip=["Title Page", "Preface", "Introduction"],
        head=cyril_head, edition="Tr. E. H. Gifford (NPNF II.7, 1894), the Procatechesis and all "
        "twenty-three lectures", source="CCEL, NPNF II.7"),
    "anselm-cur-deus-homo": dict(
        src="anselm_basic_works.xml", parts=["vi.i", ("vi.ii", 3), ("vi.iii", 3)], head=anselm_head,
        edition="Tr. Sidney Norton Deane (Open Court, 1903), both books",
        source="CCEL, Anselm, Basic Works"),
    # 2026-12-19: the file had 43 of NPNF's 48 sermons (I, XL, LXII, LXXI and LXXXVIII were lost).
    "leo-sermons": dict(
        src="schaff_npnf212.xml", parts=("ii.v", 3),
        head=lambda i, a: f"Sermon {a['n']} \u2014 " + re.sub(r"\s+", " ", a["title"]).strip().rstrip(".:"),
        edition="Tr. Charles Lett Feltoe (NPNF II.12, 1895), all forty-eight sermons that volume "
                "gives, of the ninety-six that survive", source="CCEL, NPNF II.12"),
    # 2026-12-19: the old file was a raw Wikisource scrape (parser reports, a list of chapter
    # links, chapters missing); the six sections keep Augustine's own plan: faith, hope, love.
    "augustine-enchiridion": dict(
        src="schaff_npnf103.xml", parts=("iv.ii", 3), skip=["Introductory Notice", "Argument"],
        head=lambda i, a: f"Chapter {i} \u2014 " + a["title"].strip().rstrip("."),
        group=[("Introduction \u2014 What Is Wisdom?", 8), ("Faith: God, Creation, Evil and the Fall", 25),
               ("Faith: The Incarnation and Redemption", 22),
               ("Faith: The Spirit, the Church, the Resurrection and the Last Things", 58),
               ("Hope: The Lord\u2019s Prayer", 3), ("Love: The End of the Commandment", 6)],
        edition="Tr. J. F. Shaw (NPNF I.3, 1887), all 122 chapters", source="CCEL, NPNF I.3"),
    # 2026-12-19: the old file carried ~1,280 fragments of Wikisource's style sheet, and had lost
    # Gregory's preface. Four sections still, Part III third: data/library/paths.json links it.
    "gregory-great-pastoral-rule": dict(
        src="schaff_npnf212.xml", parts=("iii.iv", 3), head=lambda i, a: a["title"].strip().rstrip("."),
        group=[("Part I \u2014 Who Ought and Who Ought Not to Undertake Pastoral Rule", 2),
               ("Part II \u2014 The Life of the Shepherd", 1),
               ("Part III \u2014 How the Shepherd Should Teach and Admonish", 1),
               ("Part IV \u2014 How the Shepherd Must Return to Himself", 1)],
        edition="Tr. James Barmby (NPNF II.12, 1895), complete with Gregory\u2019s preface",
        source="CCEL, NPNF II.12"),
    # 2026-12-19: the old file repeated Chapter L of Book I and Chapter XXX of Book II, gave every
    # chapter title twice, and did not say which book a chapter belonged to.
    "ambrose-on-duties": dict(
        src="schaff_npnf210.xml", parts=[("iv.i.ii", 4), ("iv.i.iii", 4), ("iv.i.iv", 4)],
        prefix_parent=True, summary=True,
        head=lambda i, a: re.match(r"Chapter [IVXLC]+", a["title"]).group(0),
        edition="Tr. H. de Romestin (NPNF II.10, 1896), all three books",
        source="CCEL, NPNF II.10"),
    # 2026-12-19: the old file had 16 of the volume's 24 orations, gave Oration XXXI the heading "I.",
    # and printed every title twice. NPNF's own numbering (the div attributes are unreliable); the
    # editors' introduction to the Theological Orations is left out, like the other prefaces.
    "gregory-nazianzus-orations": dict(
        src="schaff_npnf207.xml", parts=("iii", 2), skip=["Title Page", "Prolegomena", "Introduction"],
        head=lambda i, a: f"Oration {NAZ_ORATIONS[i - 1]} \u2014 "
        + re.sub(r"(^|\s)'", "\\1\u2018", re.sub(r"\s+", " ", a["title"]).strip().rstrip("."))
        .replace("'", "\u2019").replace("--", "\u2014"),
        edition="Tr. Charles Gordon Browne and James Edward Swallow (NPNF II.7, 1894), all the "
                "orations that volume gives", source="CCEL, NPNF II.7"),
    # (luther-small-catechism moved to import-wikisource-works.py on 2026-12-19: the CCEL text
    # was Smith's 1994 translation, under copyright, without the Preface or the Table of Duties.)
    # The Apology had lost its first chapter, and Part III of the Affections was buried in Part II.
    "tertullian-apology": dict(
        src="schaff_anf03.xml", parts=("iv.iii", 3), skip=["Elucidations"], head=titled,
        drop=["translated by the rev s thelwall late scholar of christ s college cantab", "the apology 77"],
        edition="Tr. S. Thelwall (ANF III, 1885), all fifty chapters", source="CCEL, ANF III"),
    "edwards-religious-affections": dict(
        src="edwards_affections.xml",
        parts=["ii", "iii", "iv!", ("iv", 2), "v", "vi!", ("vi", 2)], head=edwards_head,
        drop=["a treatise", "concerning", "religious affections", "in three parts", "by", "jonathan edwards"],
        edition="First published 1746, complete", source="CCEL, Edwards, Religious Affections"),
    # 2026-12-16: these six had lost whole chapters (Law VII and XV, forty-seven chapters of the
    # Cloud, fifteen of the Rule) or held only the opening (the Exercises, Holy Living).
    "william-law-serious-call": dict(
        src="law_serious_call.xml", parts=("", 1), skip=["Title Page", "Indexes", "Acknowledgements", "Appendix"],
        head=titled, edition="First published 1729, complete", source="CCEL, Law, A Serious Call"),
    "cloud-of-unknowing": dict(
        src="anonymous2_cloud.xml", parts=("", 1), skip=["Title Page", "Introduction", "Glossary", "Table of", "Indexes"],
        head=titled, drop=["here beginneth", "hereth beginneth"],
        edition="Ed. Evelyn Underhill (1922), complete", source="CCEL, The Cloud of Unknowing"),
    "benedict-rule": dict(
        src="benedict_rule.xml", parts=("", 1), skip=["The Holy Rule", "Indexes"], head=titled,
        edition="Tr. Boniface Verheyen (1902), all seventy-three chapters",
        source="CCEL, The Holy Rule of St. Benedict"),
    "murray-deeper-christian-life": dict(
        src="murray_deeper.xml", parts=("", 1), skip=["Title Page", "Indexes"], head=titled,
        edition="Revell, 1895, complete", source="CCEL, Murray, The Deeper Christian Life"),
    "ignatius-spiritual-exercises": dict(
        src="ignatius_exercises.xml", parts=("", 1),
        skip=["Title Page", "APPROBATION", "PAUL III", "PREFACE", "CONTENTS", "GENERAL NOTE", "GENERAL INDEX", "Indexes"],
        head=titled, edition="Tr. Elder Mullan (1914), complete", source="CCEL, The Spiritual Exercises"),
    "taylor-holy-living": dict(
        src="taylor_holy_living.xml", parts=("", 1), skip=["Title Page", "A Sketch", "Indexes"],
        head=titled, edition="First published 1650, all four chapters",
        source="CCEL, Taylor, The Rule and Exercises of Holy Living"),
    "augustine-city-of-god": dict(
        src="schaff_npnf102.xml", parts=("iv", 2), skip=["Translator"], head=book(),
        edition="Tr. Marcus Dods (NPNF I.2, 1887), all twenty-two books",
        source="CCEL, Schaff, Nicene and Post-Nicene Fathers I.2"),
    "augustine-on-christian-doctrine": dict(
        src="schaff_npnf102.xml", parts=("v", 2), skip=["Introductory Note", "Contents"],
        head=lambda i, a: "Preface" if a["title"].startswith("Preface") else f"Book {roman(i - 1)}",
        edition="Tr. J. F. Shaw (NPNF I.2, 1887), complete", source="CCEL, NPNF I.2"),
    "augustine-on-trinity": dict(
        src="schaff_npnf103.xml", parts=("iv.i", 3), skip=["Introductory Essay", "Translator"],
        head=book(), drop=["fifteen books of aurelius augustinus"], edition="Tr. A. W. Haddan, rev. W. G. T. Shedd (NPNF I.3, 1887), all fifteen books",
        source="CCEL, NPNF I.3"),
    "augustine-tractates-john": dict(
        src="schaff_npnf107.xml", parts=("iii", 2), skip=["Title Page"],
        head=lambda i, a: f"Tractate {roman(i)} — {john_ref(a['title'])}",
        edition="Tr. John Gibb and James Innes (NPNF I.7, 1888), all 124 tractates",
        source="CCEL, NPNF I.7"),
    "eusebius-church-history": dict(
        src="schaff_npnf201.xml",
        parts=["iii.vi", "iii.vii", "iii.viii", "iii.ix", "iii.x", "iii.xi", "iii.xii", "iii.xiii",
               "iii.xiv", "iii.xv", "iii.xvi"],
        head=titled, drop=["The Church History of Eusebius"], edition="Tr. A. C. McGiffert (NPNF II.1, 1890), Books I–X and the Martyrs of "
        "Palestine", source="CCEL, NPNF II.1"),
    "athanasius-on-incarnation": dict(
        src="schaff_npnf204.xml", parts=("vii.ii", 3), head=lambda i, a: f"§ {i} — " + titled(i, a),
        group=8, edition="Tr. Archibald Robertson (NPNF II.4, 1892), complete",
        source="CCEL, NPNF II.4"),
    "gregory-theological-orations": dict(
        src="schaff_npnf207.xml", parts=["iii.xiii", "iii.xiv", "iii.xv", "iii.xvi", "iii.xvii"],
        head=titled, edition="Tr. C. G. Browne and J. E. Swallow (NPNF II.7, 1894), Orations 27–31",
        source="CCEL, NPNF II.7"),
    "john-of-damascus-exposition": dict(
        src="schaff_npnf209.xml", parts=("iii.iv", 3), head=book(),
        edition="Tr. S. D. F. Salmond (NPNF II.9, 1899), all four books", source="CCEL, NPNF II.9"),
    "luther-bondage-of-will": dict(
        src="luther_bondage.xml", parts=("", 1),
        skip=["Title Page", "Preface by Henry Atherton", "Preface by the Translator", "Indexes"],
        head=titled, edition="Tr. Henry Cole (1823), complete, with Luther's two letters on Erasmus",
        source="CCEL, Luther, The Bondage of the Will"),
    "catherine-dialogue": dict(
        src="catherine_dialog.xml", parts=("iv", 2), skip=["INTRODUCTION"], head=titled,
        edition="Tr. Algar Thorold (1896), complete", source="CCEL, The Dialogue of St. Catherine"),
    "pseudo-dionysius-works": dict(
        src="dionysius_works.xml", parts=["i.ii", "i.iii", "i.iv", "iii.ii", "iii.iii"], head=titled,
        edition="Tr. John Parker (1897–99): Divine Names, Mystic Theology, Letters, Celestial and "
        "Ecclesiastical Hierarchy", source="CCEL, Dionysius the Areopagite, Works"),
    "john-of-cross-dark-night": dict(
        src="john_cross_dark_night.xml", parts=["vi", ("vii", 2), ("viii", 2)],
        head=lambda i, a: titled(i, a).split(". ")[0] if a["title"].startswith("Chapter") else titled(i, a),
        prefix_parent=True,
        edition="Tr. David Lewis, rev. Benedict Zimmerman (1916), complete",
        source="CCEL, John of the Cross, Dark Night of the Soul"),
    "teresa-interior-castle": dict(
        src="teresa_castle2.xml", parts=["iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii"],
        head=titled, edition="Tr. the Benedictines of Stanbrook, rev. Benedict Zimmerman (1921), "
        "complete", source="CCEL, Teresa of Avila, The Interior Castle"),
    "owen-mortification": dict(
        src="owen_mort.xml", parts=("i", 2), skip=["Title page", "Prefatory note"], head=titled,
        edition="Owen's text (1656) as in his Works, ed. W. H. Goold", source="CCEL, Owen, "
        "Of the Mortification of Sin in Believers"),
    "bonaventure-itinerarium": dict(
        src="bonaventure_mindsroad.xml", parts=["v", "vi", "vii", "viii", "ix", "x", "xi", "xii"],
        head=titled, edition="Tr. George Boas (1953; public domain per CCEL), Prologue and seven "
        "chapters", source="CCEL, Bonaventure, The Mind's Road to God"),
    "watson-body-of-divinity": dict(
        src="watson_divinity.xml", parts=["iv", "v", "vi", "vii", "viii", "ix", "x"],
        head=lambda i, a: re.sub(r"^\d+\.\s*", "", titled(i, a)).capitalize(),
        edition="Watson's text (1692), complete", source="CCEL, Watson, A Body of Divinity"),
    "pilgrims-progress": dict(
        src="bunyan_pilgrim.xml", parts=["iii", ("iv", 2), ("v", 2)], head=titled,
        prefix_parent=True, edition="Bunyan's text, Parts I (1678) and II (1684), complete",
        source="CCEL, Bunyan, The Pilgrim's Progress"),
    # The ecumenical councils from NPNF II.14: creeds, definitions, letters, canons and the
    # extracts from the Acts; Percival's introductions, excursus and canon notes are left out.
    **{wid: dict(src="schaff_npnf214.xml", parts=(div, 2), skip=skip, head=titled, council=True,
                 edition=f"{name}: the council's documents as translated in NPNF II.14 (ed. H. R. "
                 "Percival, 1900); the editor's introductions, excursus and canon notes are left out",
                 source="CCEL, Schaff, Nicene and Post-Nicene Fathers II.14")
       for wid, div, name, skip in [
           ("nicaea-i", "vii", "Nicaea I (325)", []),
           ("constantinople-i", "ix", "Constantinople I (381)", []),
           ("ephesus-431", "x", "Ephesus (431)", []),
           ("chalcedon-451", "xi", "Chalcedon (451)", []),
           ("constantinople-ii", "xii", "Constantinople II (553)", ["xii.xi"]),
           ("constantinople-iii", "xiii", "Constantinople III (680–81)", []),
           ("nicaea-ii", "xvi", "Nicaea II (787)", [])]},
    "meister-eckhart-sermons": dict(
        src="eckhart_sermons.xml", parts=("", 1), skip=["Title Page", "Preface", "Indexes"],
        head=titled, edition="Tr. Claud Field (1909), all the sermons in the collection",
        source="CCEL, Meister Eckhart's Sermons"),
}


# ── ThML helpers ─────────────────────────────────────────────────────────────────────────────
def attrs(tag):
    return {k: html.unescape(v) for k, v in re.findall(r'(\w+)="([^"]*)"', tag)}


def get_div(xml, did):
    m = re.search(r'<div(\d)\b[^>]*\bid="' + re.escape(did) + '"[^>]*>', xml)
    lvl = int(m.group(1))
    end = xml.find(f"</div{lvl}>", m.end())
    return lvl, attrs(m.group(0)), xml[m.end():end]


def children(xml, parent, level):
    body = xml if not parent else get_div(xml, parent)[2]
    return [attrs(m.group(0)) for m in re.finditer(rf"<div{level}\b[^>]*>", body)]


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", plain(s).lower()).strip()


# Parts of a council in NPNF II.14 that are the editor's (Percival's) essays, not the council's.
PART_SKIP = re.compile(r"^(Title Page|Historical|Introduction|General Introduction|Excursus|Note on|Proposed Action|"
                       r"The Captions of the Arabic|Examination of the Caroline)", re.I)
COUNCIL_SKIP = re.compile(r"^(Excursus|Historical Introduction|General Introduction|Introductory|"
                          r"Introduction|Title Page|Note on|Notes? on)", re.I)


def convert(inner, sec_level, drop_titles, extra_drop=(), council=False):
    """ThML fragment → (list of v2 blocks, list of asides). With council=True, the editor's
    commentary is cut: everything from a "Notes." paragraph to the next sub-division, and any
    sub-division titled Excursus/Introduction."""
    notes = []

    def nt(m):
        a = attrs(m.group(1))
        body = " ".join(inline_html(p) for p in re.findall(r"<p\b[^>]*>(.*?)</p>", m.group(2), re.S)) \
            or inline_html(m.group(2))
        notes.append((a.get("n") or str(len(notes) + 1), body))
        return f"\x03{len(notes) - 1}\x04"
    inner = re.sub(r"<(\w+)\b[^>]*/>", lambda m: "" if m.group(1) != "pb" else m.group(0), inner)  # <p … />
    s = re.sub(r"<note\b([^>]*)>(.*?)</note>", nt, inner, flags=re.S)
    # a quotation that holds bare text, with no <p> of its own
    s = re.sub(r"(<blockquote\b[^>]*>)(.*?)(</blockquote>)", lambda m: m.group(0) if re.search(r"<p\b", m.group(2))
               else f"{m.group(1)}<p>{m.group(2)}</p>{m.group(3)}", s, flags=re.S)
    s = re.sub(r"<pb\b[^>]*/?>|<img\b[^>]*>|<hr\b[^>]*>|<a\b[^>]*>|</a>|<br\s*/?>", " ", s)
    s = re.sub(r"<div(\d)\b([^>]*)>",
               lambda m: f"\x05{int(m.group(1)) - sec_level}\x07{attrs(m.group(2)).get('title', '')}\x06", s)
    s = re.sub(r"</div\d>", "", s)
    tok = re.compile(r"\x05(\d+)\x07(.*?)\x06|<h(\d)\b[^>]*>(.*?)</h\3>|<(p|li|l|td)\b[^>]*>(.*?)</\5>"
                     r"|<(/?)blockquote\b[^>]*>", re.S)
    blocks, used, pending, inq = [], [], set(drop_titles), False
    skip_depth = None            # council mode: inside editorial matter down to this depth

    def marks(h):
        def rep(m):
            used.append(int(m.group(1)))
            return f'<sup><span class="lib-fn__marker">{esc(notes[int(m.group(1))][0])}</span></sup>'
        return re.sub(r"\x03(\d+)\x04", rep, h)
    for m in tok.finditer(s):
        if m.group(1) is not None:                                   # a sub-division heading
            depth, title = int(m.group(1)), m.group(2).strip()
            if council:
                if skip_depth is not None and depth <= skip_depth:
                    skip_depth = None
                if skip_depth is None and COUNCIL_SKIP.match(title):
                    skip_depth = depth
                if skip_depth is not None:
                    continue
            if title:
                blocks.append(f"<h{min(3 + depth - 1, 4)}>{esc(title.rstrip('.'))}</h{min(3 + depth - 1, 4)}>")
                pending = set(drop_titles) | {norm(title)}
            continue
        if m.group(7) is not None:
            inq = m.group(7) == ""
            continue
        raw = m.group(4) if m.group(3) else m.group(6)
        txt = norm(re.sub(r"\x03\d+\x04", "", raw))
        if council:
            if skip_depth is not None:
                continue
            if txt in ("notes", "note") or txt.startswith("excursus"):
                skip_depth = 99          # to the next sub-division of any depth
                continue
        if not txt or re.fullmatch(r"[\W_]*", plain(raw)):
            continue
        # a heading or short paragraph that only repeats a title already shown
        if pending and len(txt) < 220 and any(txt == t or (len(t) > 8 and (txt in t or t in txt))
                                              for t in pending):
            continue
        # running titles at the head of a part ("The Church History of Eusebius." "Book I.")
        if pending and len(txt) < 80 and (TITLE_LINE.match(txt) or any(
                d in txt for d in extra_drop)):
            continue
        pending = set()
        h = marks(inline_html(raw))
        if m.group(3):
            blocks.append(f"<h4>{h}</h4>")
        elif m.group(5) == "l":
            blocks.append(f'<p class="lib-verse">{h}</p>')
        elif inq:
            blocks.append(f'<blockquote class="lib-quote"><p>{h}</p></blockquote>')
        else:
            blocks.append(f"<p>{h}</p>")
    asides = [f'<aside class="lib-fn"><p><sup>{esc(notes[i][0])}</sup> {notes[i][1]}</p></aside>'
              for i in used]
    return blocks, asides


def part_list(xml, cfg):
    """[(attrs, inner, level, parent_title)] in reading order."""
    out = []
    specs = cfg["parts"] if isinstance(cfg["parts"], list) else [cfg["parts"]]
    for spec in specs:
        if isinstance(spec, tuple):
            parent, level = spec
            ptitle = get_div(xml, parent)[1].get("title", "") if parent else ""
            for a in children(xml, parent, level):
                if any(a.get("id") == k or a.get("title", "").strip().startswith(k)
                       for k in cfg.get("skip", [])):
                    continue
                if cfg.get("council") and PART_SKIP.match(a.get("title", "").strip()):
                    continue
                lvl, aa, inner = get_div(xml, a["id"])
                out.append((aa, inner, lvl, ptitle))
        else:
            # "id!" takes the division's own text, up to its first child division
            lvl, aa, inner = get_div(xml, spec.rstrip("!"))
            if spec.endswith("!"):
                inner = re.split(rf"<div{lvl + 1}\b", inner)[0]
            out.append((aa, inner, lvl, ""))
    return out


def build(wid):
    cfg = WORKS[wid]
    xml = open(os.path.join(CACHE, cfg["src"]), encoding="utf-8").read()
    parts = part_list(xml, cfg)
    sections = []
    for i, (a, inner, lvl, ptitle) in enumerate(parts, 1):
        head = clean_head(cfg["head"](i, a))
        if cfg.get("prefix_parent") and ptitle:
            head = f"{clean_head(ptitle).rstrip('.')}, {head}"
        drop = {norm(head), norm(a.get("title", "")), norm(a.get("shorttitle", "")),
                norm(ptitle)} - {""}
        blocks, asides = convert(inner, lvl, drop, [norm(d) for d in cfg.get("drop", [])],
                                 council=cfg.get("council", False))
        if cfg.get("summary"):        # the chapter's argument, printed under its title
            arg = re.sub(r"^Chapter [IVXLC]+\.\s*", "", a.get("title", "").strip())
            if arg:
                blocks.insert(0, f"<p><em>{esc(arg)}</em></p>")
        sections.append([head, blocks, asides])
    if cfg.get("group"):              # many short parts: join every N into one section,
        g, joined, k = cfg["group"], [], 0   # or into named sections of the sizes given
        named = g if isinstance(g, list) else None
        while k < len(sections):
            title, n = named.pop(0) if named else (None, g)
            chunk = sections[k:k + n]
            first, last = k + 1, k + len(chunk)
            blocks = []
            for h, b, _ in chunk:
                blocks += [f"<h3>{esc(h)}</h3>"] + b
            blocks = [x for x in blocks if not (title and x == f"<h3>{esc(title.split(' \u2014 ')[0])}</h3>")]
            joined.append([title or f"§§ {first}–{last}", blocks, [x for _, _, a in chunk for x in a]])
            k += n
        sections = joined
    out = []
    for head, blocks, asides in sections:
        if not any(b.startswith("<p") or b.startswith("<blockquote") for b in blocks):
            continue
        h = esc(head)
        body = "\n".join("  " + b for b in blocks + asides)
        out.append(f'<section data-heading="{esc(head).replace(chr(34), "&quot;")}">\n'
                   f'  <h2 class="lib-section__title">{h}</h2>\n{body}\n</section>')
    text = "\n\n".join(out) + "\n"
    open(os.path.join(LIB, "html", f"{wid}.html"), "w", encoding="utf-8", newline="\n").write(text)
    words = len(plain(re.sub(r'<aside class="lib-fn">.*?</aside>', "", text, flags=re.S)).split())
    print(f"{wid}: {len(out)} sections, {words:,} words of text, "
          f"{text.count('<aside class=\"lib-fn\">')} notes")
    return len(out)


def update_index(built):
    p = os.path.join(LIB, "index.json")
    idx = json.loads(open(p, encoding="utf-8").read())
    for e in idx:
        if e["id"] in built:
            cfg = WORKS[e["id"]]
            e["html_url"] = f"{e['id']}.html"
            e["edition"], e["source"] = cfg["edition"], cfg["source"]
            e["totalSections"] = built[e["id"]]
            if e.get("textType") in ("selections", "overview"):
                del e["textType"]
            e["title"] = re.sub(r"\s*\(Selections\)$", "", e["title"])
    open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(idx, ensure_ascii=False, indent=2) + "\n")


def fetch():
    os.makedirs(CACHE, exist_ok=True)
    for f, url in SOURCES.items():
        path = os.path.join(CACHE, f)
        if os.path.exists(path) and os.path.getsize(path) > 50_000:
            continue
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=180) as r, open(path, "wb") as fh:
            fh.write(r.read())
        print("fetched", f)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "fetch":
        fetch()
    elif cmd == "build":
        ids = sys.argv[2:] or list(WORKS)
        update_index({w: build(w) for w in ids})
    else:
        for k, c in WORKS.items():
            print(f"{k}: {c['edition']} — {c['source']}")

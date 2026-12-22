"""Library works for the apologetics first edition (docs/plans/apologetics-first-edition.md).

    python -I scripts/apologetics/import-sources.py fetch
    python -I scripts/apologetics/import-sources.py build [ID ...]
    python -I scripts/apologetics/import-sources.py list

It reuses the site's own importers and adds only their configuration:
- Project Gutenberg HTML through scripts/import-gutenberg-works.py (cache: scratchpad/library-sources/gutenberg/);
- CCEL ThML through scripts/import-ccel-works.py (cache: scratchpad/library-sources/ccel/);
- catalog entries through scripts/import-library-history.py's update_index.
Every edition is before 1931 and a human translation. Licence, edition and source of each work are
recorded in docs/agents/apologetics-facts.md.

Not imported, because the Library has them already: Pliny's letter and Trajan's reply, Tacitus on
Nero, Suetonius on "Chrestus", Lucian on Peregrinus and the Muratorian fragment are all in
Ayer's Source Book (ayer-source-book).
"""
import importlib.util
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "scripts", rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


g = load("gut", "import-gutenberg-works.py")
c = load("ccel", "import-ccel-works.py")
h = load("hist", "import-library-history.py")
roman = c.roman if hasattr(c, "roman") else None


def paley_head():
    part = {"p": ""}

    def head(t):
        t = re.sub(r"\s+", " ", t).strip().rstrip(".")
        if re.match(r"(?i)part [ivx]+$", t):
            part["p"] = "Part " + t.split()[-1].upper()
            return t
        if re.match(r"(?i)(chapter|section) [ivxl]+$", t) and part["p"]:
            return f"{part['p']}, {t.split()[0].title()} {t.split()[-1].upper()}"
        return g.heading_case(t)
    return head


GUT = {
    "paley-evidences": dict(
        src="pg14780.html", n=14780, sec=1, start=["Preparatory Considerations"], head=paley_head(),
        edition="A View of the Evidences of Christianity (first published 1794); the text of the "
                "new edition printed by W. Clowes (London, 1851), complete without the dedication",
        source="Project Gutenberg #14780"),
    "greenleaf-testimony": dict(
        src="pg34989.html", n=34989, sec=1, start=["To The Members Of The Legal Profession"],
        skip=["Contents And Synopsis", "Advertisement To This Edition", "Harmony Of The Gospels"],
        stop=["Footnotes"],
        head=lambda t: "The Trial of Jesus before Caiaphas and Pilate, by M. Dupin (tr. John Pickering)"
        if g.norm(t).startswith(g.norm("Being A Refutation")) else g.heading_case(t),
        edition="Second edition, revised by the author (London: A. Maxwell, 1847): the Examination and "
                "the accounts of the trial of Jesus; the harmony of the Gospels the book prints is left out",
        source="Project Gutenberg #34989"),
    "lightfoot-supernatural-religion": dict(
        src="pg18191.html", n=18191, sec=2, start=["Preface"], skip=["Table Of Contents"],
        stop=["Index Of Subjects", "Index Of Passages"],
        head=lambda t: "I. Introduction" if g.norm(t).startswith(g.norm("Supernatural Religion"))
        else "Notes (marked in the text by page and note, as [272:1])" if g.norm(t) == "footnotes"
        else g.heading_case(re.sub(r"\s*\[\d+:\d+\]", "", t)),
        edition="Essays on the Work Entitled \u201cSupernatural Religion\u201d, reprinted from the "
                "Contemporary Review (Macmillan, 1889), complete without the indexes",
        source="Project Gutenberg #18191"),
    "flint-theism": dict(
        src="pg45850.html", n=45850, sec=3, start=["Prefatory Note"], skip=["Contents"],
        stop=["Footnotes"], head=g.heading_case,
        edition="Theism, being the Baird Lecture for 1876 (Blackwood, 1877), complete",
        source="Project Gutenberg #45850"),
}

CCEL_SOURCES = {f"schaff_{v}.xml": f"https://ccel.org/ccel/s/schaff/{v}.xml"
                for v in ("npnf204", "anf03", "anf05", "npnf105")}

chap = lambda i, a: c.clean_head(a.get("title", "").strip()).rstrip(".")
CCEL = {
    "athanasius-against-arians": dict(
        src="schaff_npnf204.xml", parts=[("xxi.ii.i", 4), ("xxi.ii.iii", 4), ("xxi.ii.iv", 4), ("xxi.ii.vi", 4)],
        prefix_parent=True, summary=True,
        head=lambda i, a: re.split(r"(?<=[a-z0-9\)])\.\s", re.sub(r"^Chapter [IVXLC]+\.--", "",
                                                                    a.get("title", "").strip()))[0].rstrip("."),
        edition="Four Discourses against the Arians, tr. J. H. Newman, rev. A. Robertson (NPNF II.4, "
                "1892), all four discourses; the editors' excursus left out", source="CCEL, NPNF II.4"),
    "athanasius-festal-letters": dict(
        src="schaff_npnf204.xml", parts=[("xxv.iii.iii", 4)],
        head=lambda i, a: a.get("title", "").strip().rstrip("."),
        edition="Festal Letters, tr. H. Burgess, rev. Jessie Payne Smith (NPNF II.4, 1892), all that "
                "volume gives, with Letter XXXIX on the books of Scripture", source="CCEL, NPNF II.4"),
    "tertullian-against-praxeas": dict(
        src="schaff_anf03.xml", parts=[("v.ix", 3)], skip=["Postscript", "Elucidations"], head=lambda i, a: f"Chapter {i}. " + chap(i, a),
        edition="Against Praxeas, tr. Peter Holmes (ANF 3, 1885), all thirty-one chapters",
        source="CCEL, ANF 3"),
    "hippolytus-against-noetus": dict(
        src="schaff_anf05.xml", parts=["iii.iv.ii.iv"],
        head=lambda i, a: "Against the Heresy of One Noetus",
        edition="Against the Heresy of One Noetus, tr. J. H. MacMahon (ANF 5, 1886), complete",
        source="CCEL, ANF 5"),
    "augustine-spirit-and-letter": dict(
        src="schaff_npnf105.xml", parts=[("xi", 2)], head=lambda i, a: f"Chapter {i}. " + chap(i, a),
        group=7,
        edition="A Treatise on the Spirit and the Letter, tr. Peter Holmes and R. E. Wallis, rev. B. B. "
                "Warfield (NPNF I.5, 1887), all sixty-six chapters", source="CCEL, NPNF I.5"),
    "augustine-nature-and-grace": dict(
        src="schaff_npnf105.xml", parts=[("xii", 2)], head=lambda i, a: f"Chapter {i}. " + chap(i, a),
        group=8,
        edition="A Treatise on Nature and Grace, tr. Peter Holmes and R. E. Wallis, rev. B. B. Warfield "
                "(NPNF I.5, 1887), all seventy chapters", source="CCEL, NPNF I.5"),
}

CATALOG = {
    "paley-evidences": dict(
        abbrev="PalEv", title="A View of the Evidences of Christianity", year=1794, type="apologetics",
        tradition="anglican", era="modern", author="William Paley",
        desc="The classic English case for the truth of Christianity from history: that the first "
             "witnesses suffered for their testimony to the miracles and the resurrection, and that "
             "the Gospels are their record. Answers Hume on miracles. Read at Cambridge for a century."),
    "greenleaf-testimony": dict(
        abbrev="GrnT", title="An Examination of the Testimony of the Four Evangelists", year=1846,
        type="apologetics", tradition="episcopalian", era="modern", author="Simon Greenleaf",
        desc="A Harvard professor of law, the leading American authority on evidence, tests the "
             "Gospels by the rules courts use for witnesses: their honesty, their ability, their "
             "number and agreement, and how their account fits the facts. With the trial of Jesus."),
    "lightfoot-supernatural-religion": dict(
        abbrev="LftSR", title="Essays on the Work Entitled \u201cSupernatural Religion\u201d", year=1889,
        type="apologetics", tradition="anglican", era="modern", author="J. B. Lightfoot",
        desc="The great scholar of the Apostolic Fathers answers an anonymous attack on the Gospels' "
             "early date: what Eusebius's silence means, Ignatius, Polycarp, Papias, the churches of "
             "Gaul and Tatian's Diatessaron. A standard reply on when the Gospels were known."),
    "flint-theism": dict(
        abbrev="FliT", title="Theism", year=1877, type="apologetics", tradition="presbyterian",
        era="modern", author="Robert Flint",
        desc="Ten Baird Lectures on the grounds for belief in God: causation, order and design, the "
             "moral law, and the testimony of consciousness, with the objections to each. A clear "
             "Victorian statement of the classical arguments."),
    "athanasius-against-arians": dict(
        abbrev="AthAr", title="Four Discourses against the Arians", year=358, type="father",
        tradition="patristic", era="patristic", author="Athanasius of Alexandria",
        desc="Athanasius's chief work against Arius: that the Son is eternal, not made, of one being "
             "with the Father, and his answer, text by text, to the verses the Arians relied on "
             "(Proverbs 8:22, John 14:28, Philippians 2:9 and others)."),
    "athanasius-festal-letters": dict(
        abbrev="AthFL", title="Festal Letters", year=367, type="father", tradition="patristic",
        era="patristic", author="Athanasius of Alexandria",
        desc="The letters Athanasius sent each year to announce Easter. Letter XXXIX (367) lists the "
             "books of Scripture: the earliest list that names exactly the twenty-seven books of "
             "the New Testament."),
    "tertullian-against-praxeas": dict(
        abbrev="TerPrx", title="Against Praxeas", year=213, type="father", tradition="patristic",
        era="patristic", author="Tertullian",
        desc="Against the teaching that the Father himself was born and suffered (modalism). Here the "
             "word \u201cTrinity\u201d is first used in Latin, and the church's faith in one God in "
             "three persons is set out from Scripture."),
    "hippolytus-against-noetus": dict(
        abbrev="HipN", title="Against the Heresy of One Noetus", year=230, type="father",
        tradition="patristic", era="patristic", author="Hippolytus of Rome",
        desc="A short reply to Noetus of Smyrna, who taught that the Father and the Son are one "
             "person. Hippolytus answers from Scripture, then states the faith in Father, Son and "
             "Holy Spirit."),
    "augustine-spirit-and-letter": dict(
        abbrev="AugSL", title="On the Spirit and the Letter", year=412, type="father",
        tradition="patristic", era="patristic", author="Augustine of Hippo",
        desc="On 2 Corinthians 3:6: the law commands, but only the Spirit gives the love that keeps "
             "it. Augustine's fullest early statement, against Pelagius's followers, that we are "
             "made righteous by God's grace, not by the law."),
    "augustine-nature-and-grace": dict(
        abbrev="AugNG", title="On Nature and Grace", year=415, type="father", tradition="patristic",
        era="patristic", author="Augustine of Hippo",
        desc="Augustine's reply to Pelagius's book On Nature: that human nature is wounded by sin, "
             "and that grace is more than our nature or the law, the help without which no one can "
             "do good or be saved."),
}

DATES_TO_CHECK = """Years in CATALOG are the work's first date; those for the Fathers are the usual
scholarly dates. Verify each at gate 1 (docs/agents/apologetics-facts.md)."""


def fetch():
    g.WORKS.clear(); g.WORKS.update(GUT); g.fetch()
    c.SOURCES.clear(); c.SOURCES.update(CCEL_SOURCES); c.fetch()


def build(ids):
    g.WORKS.clear(); g.WORKS.update(GUT)
    c.WORKS.clear(); c.WORKS.update(CCEL)
    built = {}
    for w in ids:
        built[w] = g.build(w) if w in GUT else c.build(w)
    h.WORKS.clear(); h.WORKS.update({**GUT, **CCEL})
    h.CATALOG.clear(); h.CATALOG.update(CATALOG)
    h.update_index(built)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "fetch":
        fetch()
    elif cmd == "build":
        build(sys.argv[2:] or [*GUT, *CCEL])
    else:
        for k, v in {**GUT, **CCEL}.items():
            print(f"{k}: {CATALOG[k]['title']} - {v['edition']}")

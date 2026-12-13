"""Bring data/library/index.json up to date with what is on disk.

    python -I scripts/update-library-index.py [--check]

- Restores the 41 entries dropped from the index on 2026-06-14 (commit 9a58cce; their last
  version is in 5e0e867b4) and adds the 31 works that were on disk but never listed
  (owner's decision 2026-12-12: re-add the works to the catalog).
- Records `edition` and `source` for the works rebuilt by scripts/import-library-texts.py.
- Sets every entry's `totalSections` from its actual file (31 entries were wrong).
- Corrects tradition tags (docs/plans/library-quality-and-expansion.md §2.4).

--check prints what would change and writes nothing. Standard library only.
"""
import importlib.util
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "data", "library")
INDEX = os.path.join(LIB, "index.json")
OLD_COMMIT = "5e0e867b4"   # the last index before the 2026-06-14 drop

# Works on disk that no index ever listed. `html` means the reader uses html/<id>.html.
NEW = [
    dict(id="abstract-of-principles", abbrev="AbsP", title="Abstract of Principles", year=1858,
         type="confession", tradition="baptist", era="modern", author="Basil Manly Jr.", html=True,
         desc="Twenty articles written for the founding of the Southern Baptist Theological "
              "Seminary (1858): a Reformed Baptist summary of the faith."),
    dict(id="apology-augsburg-confession", abbrev="ApAC", title="Apology of the Augsburg Confession",
         year=1531, type="confession", tradition="lutheran", era="reformation",
         author="Philip Melanchthon", html=True,
         desc="Melanchthon's defence of the Augsburg Confession against the Roman Confutation, above "
              "all on justification by faith; part of the Book of Concord (Bente and Dau, 1921)."),
    dict(id="luther-large-catechism", abbrev="LutL", title="Large Catechism", year=1529,
         type="catechism", tradition="lutheran", era="reformation", author="Martin Luther", html=True,
         desc="Luther's fuller exposition of the Commandments, Creed, Lord's Prayer and sacraments, "
              "written for pastors and heads of households (Bente and Dau, 1921)."),
    dict(id="scots-confession", abbrev="Scot", title="Scots Confession", year=1560,
         type="confession", tradition="reformed", era="reformation",
         author="John Knox and others", html=True,
         desc="Drawn up in four days by John Knox and five colleagues and ratified by the Scottish "
              "Parliament in 1560: the first confession of the Church of Scotland."),
    dict(id="gallican-confession", abbrev="Gall", title="French (Gallican) Confession", year=1559,
         type="confession", tradition="reformed", era="reformation",
         author="John Calvin and Antoine de la Roche Chandieu", html=True,
         desc="The confession of the French Reformed churches, from Calvin's draft, adopted at the "
              "first national synod in Paris, 1559 (Schaff, Creeds of Christendom III)."),
    dict(id="methodist-articles-of-religion", abbrev="MethA", title="Methodist Articles of Religion",
         year=1784, type="confession", tradition="methodist", era="post-reformation",
         author="John Wesley",
         desc="Wesley's abridgment of the Thirty-Nine Articles to twenty-five, adopted by the "
              "Methodist Episcopal Church in America at the Christmas Conference of 1784."),
    dict(id="new-hampshire-confession", abbrev="NHC", title="New Hampshire Confession of Faith",
         year=1833, type="confession", tradition="baptist", era="modern",
         author="New Hampshire Baptist Convention",
         desc="A moderately Calvinistic Baptist confession of eighteen articles, widely adopted in "
              "America and the basis of later Southern Baptist statements; with its proof texts."),
    dict(id="ignatius", abbrev="Ign", title="Ignatius of Antioch — Overview", year=108,
         type="father", tradition="patristic", era="patristic", author="Ignatius of Antioch",
         textType="overview",
         desc="Key passages from Ignatius' seven letters on Christ, the church, the Eucharist and "
              "martyrdom, each cited to the Apostolic Fathers."),
    dict(id="augustine-expositions-psalms", abbrev="AugPs", title="Expositions on the Psalms",
         year=420, type="commentary", tradition="patristic", era="patristic",
         author="Augustine of Hippo", html=True,
         desc="Augustine's sermons and expositions on all 150 Psalms, hearing in them the voice of "
              "Christ and of his Church (NPNF I.8)."),
    dict(id="augustine-homilies-1john", abbrev="Aug1J", title="Homilies on the First Epistle of John",
         year=407, type="sermon", tradition="patristic", era="patristic", author="Augustine of Hippo",
         html=True,
         desc="Ten Easter-week homilies on love — \"love, and do what you will\" (NPNF I.7)."),
    dict(id="augustine-tractates-john", abbrev="AugJn", title="Tractates on the Gospel of John (Selections)",
         year=416, type="sermon", tradition="patristic", era="patristic", author="Augustine of Hippo",
         html=True, textType="selections",
         desc="Passages from each of Augustine's 124 sermons on John's Gospel (NPNF I.7); "
              "selections, not the complete tractates."),
    dict(id="basil-hexaemeron", abbrev="BasHx", title="Hexaemeron", year=370, type="sermon",
         tradition="patristic", era="patristic", author="Basil of Caesarea", html=True,
         desc="Nine Lenten homilies on the six days of creation, joining Genesis to the natural "
              "science of the day (NPNF II.8)."),
    dict(id="bede-explanation-revelation", abbrev="BedeR", title="Explanation of the Apocalypse",
         year=710, type="commentary", tradition="patristic", era="medieval", author="Bede",
         html=True,
         desc="Bede's chapter-by-chapter reading of Revelation as the story of the Church from the "
              "apostles to the end (tr. Edward Marshall, 1878)."),
    dict(id="victorinus-commentary-revelation", abbrev="VicR", title="Commentary on the Apocalypse",
         year=300, type="commentary", tradition="patristic", era="patristic",
         author="Victorinus of Pettau", html=True,
         desc="The oldest surviving Latin commentary on Revelation, by a bishop martyred under "
              "Diocletian (ANF VII)."),
    dict(id="origen-commentary-john", abbrev="OriJn", title="Commentary on the Gospel of John",
         year=231, type="commentary", tradition="patristic", era="patristic", author="Origen",
         html=True,
         desc="The surviving books of Origen's great commentary on John, the first systematic "
              "commentary on a Gospel (ANF IX)."),
    dict(id="origen-commentary-matthew", abbrev="OriMt", title="Commentary on Matthew", year=246,
         type="commentary", tradition="patristic", era="patristic", author="Origen", html=True,
         desc="The surviving books of Origen's commentary on Matthew 13–22 (ANF IX)."),
    dict(id="cyril-commentary-luke", abbrev="CyrLk", title="Commentary on Luke", year=430,
         type="commentary", tradition="patristic", era="patristic", author="Cyril of Alexandria",
         html=True,
         desc="Cyril's sermons through Luke's Gospel, preserved in Syriac (tr. R. Payne Smith, 1859)."),
    dict(id="theodoret-commentary-romans", abbrev="ThdR", title="Commentary on Romans", year=440,
         type="commentary", tradition="patristic", era="patristic", author="Theodoret of Cyrrhus",
         html=True,
         desc="The Antiochene reading of Romans, plain and historical, by the bishop of Cyrrhus "
              "(English translation of 1839)."),
    dict(id="gregory-morals-job", abbrev="GrMJ", title="Morals on the Book of Job (Selections)",
         year=595, type="commentary", tradition="patristic", era="patristic",
         author="Gregory the Great", html=True, textType="selections",
         desc="From Gregory's vast commentary reading Job in its historical, allegorical and moral "
              "senses (Library of the Fathers, 1844–50); about a fifth of the whole."),
    dict(id="pascal-pensees", abbrev="PasP", title="Pensées", year=1670, type="apologetics",
         tradition="roman-catholic", era="post-reformation", author="Blaise Pascal", html=True,
         desc="The notes for Pascal's unfinished apology for Christianity: the wager, the misery and "
              "greatness of man, the hidden God (tr. W. F. Trotter, 1910)."),
]
CHRYSOSTOM = [
    ("matthew", "Homilies on Matthew", "ChrMt", 390, "Ninety homilies preached at Antioch"),
    ("john", "Homilies on John", "ChrJn", 391, "Eighty-eight homilies preached at Antioch"),
    ("romans", "Homilies on Romans", "ChrRo", 391, "Thirty-two homilies, reckoned among his finest"),
    ("corinthians", "Homilies on First and Second Corinthians", "ChrCo", 392,
     "Seventy-four homilies on both letters"),
    ("ephesians", "Homilies on Ephesians", "ChrEp", 397, "Twenty-four homilies"),
    ("philippians", "Homilies on Philippians", "ChrPh", 399, "Fifteen homilies"),
    ("colossians", "Homilies on Colossians", "ChrCl", 399, "Twelve homilies"),
    ("thessalonians", "Homilies on First and Second Thessalonians", "ChrTh", 400,
     "Sixteen homilies on both letters"),
    ("timothy-titus-philemon", "Homilies on Timothy, Titus and Philemon", "ChrTi", 400,
     "Homilies on the Pastoral Letters and Philemon"),
    ("hebrews", "Homilies on Hebrews", "ChrHb", 403, "Thirty-four homilies, published after his death"),
]
for slug, title, ab, yr, what in CHRYSOSTOM:
    NEW.append(dict(id=f"chrysostom-homilies-{slug}", abbrev=ab, title=title, year=yr,
                    type="sermon", tradition="patristic", era="patristic", author="John Chrysostom",
                    html=True, desc=f"{what}, verse by verse, with practical application (NPNF I)."))
NEW.append(dict(id="chrysostom-commentary-galatians", abbrev="ChrGa", title="Commentary on Galatians",
                year=395, type="commentary", tradition="patristic", era="patristic",
                author="John Chrysostom", html=True,
                desc="Chrysostom's running commentary on Galatians (NPNF I.13)."))

TRADITION_FIX = {"boethius-consolation": "patristic", "benedict-rule": "patristic",
                 "chesterton-orthodoxy": "anglican", "chesterton-heretics": "anglican",
                 "fox-book-of-martyrs": "anglican"}
# Entries that are not the complete work (shown as a label in the reader).
TEXT_TYPE = {"kuyper-calvinism": "overview", "calvin-institutes-book1": "selections",
             "watson-body-of-divinity-vol1": "selections"}
KEY_ORDER = ["id", "abbrev", "title", "year", "type", "tradition", "era", "author", "series",
             "series_title", "volume", "volume_label", "totalSections", "desc", "textType",
             "edition", "source", "html_url"]


def editions():
    spec = importlib.util.spec_from_file_location(
        "imp", os.path.join(ROOT, "scripts", "import-library-texts.py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod.EDITIONS


def sections_on_disk(e):
    if e.get("html_url"):
        p = os.path.join(LIB, "html", e["html_url"])
        return len(re.findall(r"<section\b", open(p, encoding="utf-8").read()))
    p = os.path.join(LIB, "docs", f"{e['id']}.json")
    return len(json.load(open(p, encoding="utf-8")).get("sections", []))


def main(check):
    raw = open(INDEX, encoding="utf-8").read()
    idx = json.loads(raw)
    old = json.loads(subprocess.run(["git", "show", f"{OLD_COMMIT}:data/library/index.json"],
                                    cwd=ROOT, capture_output=True, check=True).stdout)
    have = {e["id"] for e in idx}
    restored = [dict(e) for e in old if e["id"] not in have]
    have |= {e["id"] for e in restored}
    added = []
    for n in NEW:
        if n["id"] in have:
            continue
        e = {k: v for k, v in n.items() if k != "html"}
        if n.get("html"):
            e["html_url"] = f"{n['id']}.html"
        added.append(e)
    out = idx + restored + sorted(added, key=lambda e: e["year"])
    eds, changes = editions(), []
    for e in out:
        if e["id"] in TRADITION_FIX and e.get("tradition") != TRADITION_FIX[e["id"]]:
            changes.append(f"{e['id']}: tradition {e.get('tradition')} -> {TRADITION_FIX[e['id']]}")
            e["tradition"] = TRADITION_FIX[e["id"]]
        if e["id"] in TEXT_TYPE and e.get("textType") != TEXT_TYPE[e["id"]]:
            changes.append(f"{e['id']}: textType -> {TEXT_TYPE[e['id']]}")
            e["textType"] = TEXT_TYPE[e["id"]]
        if e["id"] in eds:
            e["edition"], e["source"] = eds[e["id"]]
        n = sections_on_disk(e)
        if e.get("totalSections") != n:
            changes.append(f"{e['id']}: totalSections {e.get('totalSections')} -> {n}")
            e["totalSections"] = n
    abbrevs = [e["abbrev"] for e in out]
    dup = {a for a in abbrevs if abbrevs.count(a) > 1}
    if dup:
        sys.exit(f"duplicate abbrevs: {sorted(dup)}")
    out = [{k: e[k] for k in KEY_ORDER if k in e} | {k: v for k, v in e.items() if k not in KEY_ORDER}
           for e in out]
    print(f"{len(idx)} entries -> {len(out)} ({len(restored)} restored, {len(added)} added)")
    for c in changes:
        print("  " + c)
    if not check:
        with open(INDEX, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(out, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main("--check" in sys.argv)

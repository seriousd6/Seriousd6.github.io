"""Wave 1 of the library expansion: the spine of church history, as new catalog entries.

    python -I scripts/import-library-history.py build [ID ...]
    python -I scripts/import-library-history.py list

Each work is converted from its CCEL ThML source (cached in scratchpad/library-sources/ccel/
by `fetch`) with the converter in scripts/import-ccel-works.py, written as v2 HTML to
data/library/html/<id>.html, and added to (or refreshed in) data/library/index.json with its
catalog fields. Translators' prefaces, prolegomena, bibliographies and indexes are left out;
the editors' and authors' notes are kept as <aside class="lib-fn">.

Plan: docs/plans/library-quality-and-expansion.md §5, wave 1. Every edition is pre-1931.
"""
import importlib.util
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "data", "library")

_spec = importlib.util.spec_from_file_location(
    "ccel", os.path.join(ROOT, "scripts", "import-ccel-works.py"))
ccel = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(ccel)
roman, titled = ccel.roman, ccel.titled

SOURCES = {f"schaff_hcc{n}.xml": f"https://ccel.org/ccel/s/schaff/hcc{n}.xml" for n in range(1, 9)}
SOURCES.update({
    "schaff_npnf201.xml": "https://ccel.org/ccel/s/schaff/npnf201.xml",
    "schaff_npnf202.xml": "https://ccel.org/ccel/s/schaff/npnf202.xml",
    "schaff_npnf203.xml": "https://ccel.org/ccel/s/schaff/npnf203.xml",
    "bede_history.xml": "https://ccel.org/ccel/b/bede/history.xml",
})

ROMAN_WORD = re.compile(r"\b(Ii|Iii|Iv|Vi|Vii|Viii|Ix|Xi|Xii|Xiii|Xiv|Xv|Xvi)\b")


def schaff_head(i, a, offset=0):
    """'Gregory Vii, 1073-1085' → 'IV. Gregory VII, 1073–1085'."""
    t = titled(i, a)
    if t == "General Introduction":
        return t
    t = TITLE_FIX.get(t, t)
    t = ROMAN_WORD.sub(lambda m: m.group(1).upper(), t)
    t = t.replace("L483", "1483").replace("1447-152", "1447-1521")
    t = re.sub(r"(\d{3,4})-(\d{2,4})", r"\1–\2", t)
    t = re.sub(r"\bA\.D\s", "A.D. ", t)
    t = ccel.clean_head(t).replace("A.d.", "A.D.")
    # small words mid-phrase only: after "Period. " or "VII. " a word keeps its capital
    t = re.sub(r"(?:(?<=[a-z0-9,'’] )|(?<=[IVX]\. ))(Of|And|The|In|To|From|With|Its|At|By|Between|For|Till|Before)\b",
               lambda m: m.group(1).lower(), t)
    t = t[0].upper() + t[1:]
    t = re.sub(r"(: )([a-z])", lambda m: m.group(1) + m.group(2).upper(), t)
    return f"{roman(i - offset)}. {t}"


TITLE_FIX = {"Preparation for Christianity in the History of the Jewish":
             "Preparation for Christianity in the History of the Jewish and Heathen World"}


def prepare_hcc1():
    """Vol. 1's General Introduction (§§ 1–8, on the nature and method of church history) sits
    inside the 1893 'Addenda' division. Keep the introduction, drop the addenda (a list of
    books published 1889–93) and the introduction's own bibliography."""
    src = os.path.join(ccel.CACHE, "schaff_hcc1.xml")
    xml = open(src, encoding="utf-8").read()
    m = re.search(r'<div2\b[^>]*\bid="i\.v"[^>]*>', xml)
    first = xml.find("<div3", m.end())
    head = re.sub(r'title="[^"]*"', 'title="General Introduction"', m.group(0))
    xml = xml[:m.start()] + head + xml[first:]
    lit = re.search(r'<div3\b[^>]*\bid="i\.v\.i"[^>]*>', xml)
    xml = xml[:lit.start()] + xml[xml.find("</div3>", lit.end()) + len("</div3>"):]
    open(os.path.join(ccel.CACHE, "schaff_hcc1.prepared.xml"), "w", encoding="utf-8").write(xml)


# Schaff, History of the Christian Church (8 vols., 1882–1910; vols. 5–6 by D. S. Schaff).
# (volume, parent div, child ids or title words to skip, period, year, title, description)
HCC = [
    (1, "i", ["Preface", "From the Preface", "Contents"], "Apostolic Christianity, A.D. 1–100", 1882,
     "Judaism and the Greco-Roman world, the life of Christ, Peter, Paul and John, and the "
     "worship, order, theology and Scriptures of the apostolic church."),
    (2, "v", ["Literature on"], "Ante-Nicene Christianity, A.D. 100–325", 1883,
     "The spread and persecution of the church, its worship, art and catacombs, the "
     "Christian life, Montanism and the heresies, and sketches of every ante-Nicene writer."),
    (3, "iii", ["Sources", "Later Literature"], "Nicene and Post-Nicene Christianity, A.D. 311–600", 1884,
     "The fall of paganism, church and state under the Christian emperors, monasticism, the "
     "hierarchy, worship and art, the Trinitarian and Christological controversies, and the "
     "great Fathers."),
    (4, "i", [], "Mediaeval Christianity, A.D. 590–1073", 1885,
     "The conversion of the northern peoples, Islam and the church, the papacy and the Holy "
     "Roman Empire, the separation of East and West, monasticism and the doctrinal "
     "controversies of the early Middle Ages."),
    (5, "ii", ["General Literature"], "The Middle Ages, A.D. 1049–1294", 1907,
     "From Hildebrand to Boniface VIII: the papacy at its height, the Crusades, the monastic "
     "orders, heresy and the Inquisition, the universities and the scholastics (by David S. "
     "Schaff)."),
    (6, "iii", [], "The Middle Ages, A.D. 1294–1517", 1910,
     "The Avignon papacy, the Great Schism and the reforming councils, the German mystics, "
     "Wyclif and Hus, the Renaissance popes and the eve of the Reformation (by David S. "
     "Schaff)."),
    (7, "ii", [], "Modern Christianity: The German Reformation", 1888,
     "Luther's training, the theses, Worms, the Peasants' War, the sacramentarian controversy "
     "and the Diet and Confession of Augsburg."),
    (8, "iv", [], "Modern Christianity: The Swiss Reformation", 1892,
     "Zwingli and the Reformation in Zurich and the Swiss cantons, and Calvin: Geneva, his "
     "theology, the controversies, Servetus, his influence abroad, and Beza."),
]

WORKS = {}
CATALOG = {}
for vol, parent, skip, period, year, desc in HCC:
    wid = f"schaff-history-vol{vol}"
    WORKS[wid] = dict(
        src=f"schaff_hcc{vol}.prepared.xml" if vol == 1 else f"schaff_hcc{vol}.xml",
        parts=(parent, 2), skip=skip + ["Title Page"],
        head=(lambda i, a: schaff_head(i, a, 1)) if vol == 1 else schaff_head, drop=["History of the Christian Church"],
        edition=f"Schaff, History of the Christian Church, vol. {vol} "
                f"({'rev. ' if vol <= 3 else ''}{year}{', by David S. Schaff' if vol in (5, 6) else ''}); "
                "prefaces, bibliographies and indexes left out, footnotes kept",
        source=f"CCEL, Schaff, History of the Christian Church, vol. {vol}")
    CATALOG[wid] = dict(
        abbrev=f"SchH{vol}", title=f"History of the Christian Church, Vol. {roman(vol)}: {period}",
        year=year, type="history", tradition="reformed", era="modern",
        author="David S. Schaff" if vol in (5, 6) else "Philip Schaff",
        series="schaff-history", series_title="Schaff, History of the Christian Church",
        volume=vol, volume_label=f"Vol. {roman(vol)} — {period}", desc=desc)

WORKS.update({
    "eusebius-life-of-constantine": dict(
        src="schaff_npnf201.xml", parts=[("iv.vi", 3), "iv.vii", "iv.viii"],
        head=lambda i, a: f"Life, Book {roman(i)}" if a["title"].startswith("Book") else titled(i, a),
        drop=["The Life of Constantine", "The Life of the Blessed Emperor Constantine"],
        edition="Tr. E. C. Richardson (NPNF II.1, 1890): the Life in four books, Constantine's "
                "Oration to the Assembly of the Saints and Eusebius' Oration in Praise of Constantine",
        source="CCEL, Schaff, Nicene and Post-Nicene Fathers II.1"),
    "socrates-church-history": dict(
        src="schaff_npnf202.xml", parts=("ii", 2), skip=["Title Page", "Prefatory Note", "Introduction"],
        head=titled, drop=["The Ecclesiastical History of Socrates Scholasticus", "Ecclesiastical History"],
        edition="Tr. A. C. Zenos, revising Bohn's translation (NPNF II.2, 1890), all seven books",
        source="CCEL, Schaff, Nicene and Post-Nicene Fathers II.2"),
    "sozomen-church-history": dict(
        src="schaff_npnf202.xml", parts=("iii", 2),
        skip=["Title Page", "Introduction", "Prefatory Remarks", "Memoir"],
        head=lambda i, a: "Address to the Emperor Theodosius" if a["title"].startswith("Address") else titled(i, a),
        drop=["The Ecclesiastical History of Sozomen", "Ecclesiastical History"],
        edition="Tr. C. D. Hartranft, revising Walford's translation (NPNF II.2, 1890), the address "
                "to Theodosius and all nine books", source="CCEL, Schaff, Nicene and Post-Nicene Fathers II.2"),
    "theodoret-church-history": dict(
        src="schaff_npnf203.xml", parts=("iv.viii", 3), head=titled,
        drop=["The Ecclesiastical History of Theodoret", "Ecclesiastical History"],
        edition="Tr. Blomfield Jackson (NPNF II.3, 1892), all five books",
        source="CCEL, Schaff, Nicene and Post-Nicene Fathers II.3"),
    "bede-ecclesiastical-history": dict(
        src="bede_history.xml", parts=("v", 2), head=titled,
        drop=["The Ecclesiastical History of the English Nation", "Ecclesiastical History"],
        edition="Tr. L. C. Jane, revised by A. M. Sellar (George Bell, 1907), all five books",
        source="CCEL, Bede's Ecclesiastical History of England"),
})

CATALOG.update({
    "eusebius-life-of-constantine": dict(
        abbrev="EusVC", title="Life of Constantine", year=339, type="history", tradition="patristic",
        era="patristic", author="Eusebius of Caesarea",
        desc="Eusebius' portrait of the first Christian emperor: the vision before the Milvian "
             "Bridge, the end of persecution, Nicaea, the churches built and Constantine's death, "
             "with two orations. A panegyric more than a history, and an eyewitness one."),
    "socrates-church-history": dict(
        abbrev="SocH", title="Ecclesiastical History", year=439, type="history", tradition="patristic",
        era="patristic", author="Socrates Scholasticus",
        desc="Seven books continuing Eusebius from 305 to 439: Arius and Nicaea, Athanasius, "
             "Julian, the Council of Constantinople, Chrysostom and Nestorius, by a lay lawyer of "
             "Constantinople who quotes the documents."),
    "sozomen-church-history": dict(
        abbrev="SozH", title="Ecclesiastical History", year=445, type="history", tradition="patristic",
        era="patristic", author="Sozomen",
        desc="Nine books on the church from 324 to about 425, covering the same ground as Socrates "
             "with more on monks, the West and the spread of the faith among Goths, Armenians and "
             "Persians."),
    "theodoret-church-history": dict(
        abbrev="ThdH", title="Ecclesiastical History", year=450, type="history", tradition="patristic",
        era="patristic", author="Theodoret of Cyrrhus",
        desc="Five books on the Arian controversy from its outbreak to 429, by the bishop of "
             "Cyrrhus, rich in letters and documents of the time."),
    "bede-ecclesiastical-history": dict(
        abbrev="BedH", title="Ecclesiastical History of the English People", year=731, type="history",
        tradition="patristic", era="medieval", author="Bede",
        desc="The conversion of the English from Augustine's mission of 597 to Bede's own day: "
             "Gregory the Great, Aidan and Lindisfarne, the Synod of Whitby, Cuthbert and Caedmon. "
             "The founding history of the English church."),
})

KEY_ORDER = ["id", "abbrev", "title", "year", "type", "tradition", "era", "author", "series",
             "series_title", "volume", "volume_label", "totalSections", "desc", "textType",
             "edition", "source", "html_url"]


def update_index(built):
    p = os.path.join(LIB, "index.json")
    idx = json.loads(open(p, encoding="utf-8").read())
    by_id = {e["id"]: e for e in idx}
    for wid, n in built.items():
        cfg, cat = WORKS[wid], CATALOG[wid]
        e = by_id.get(wid)
        if e is None:
            e = {"id": wid}
            idx.append(e)
            by_id[wid] = e
        e.update(cat)
        e.update(totalSections=n, edition=cfg["edition"], source=cfg["source"], html_url=f"{wid}.html")
    abbrevs = [e["abbrev"] for e in idx]
    dup = {a for a in abbrevs if abbrevs.count(a) > 1}
    if dup:
        sys.exit(f"duplicate abbrevs: {sorted(dup)}")
    idx = [{k: e[k] for k in KEY_ORDER if k in e} | {k: v for k, v in e.items() if k not in KEY_ORDER}
           for e in idx]
    open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(idx, ensure_ascii=False, indent=2) + "\n")


def fetch():
    os.makedirs(ccel.CACHE, exist_ok=True)
    for f, url in SOURCES.items():
        path = os.path.join(ccel.CACHE, f)
        if os.path.exists(path) and os.path.getsize(path) > 50_000:
            continue
        req = urllib.request.Request(url, headers={"User-Agent": ccel.UA})
        with urllib.request.urlopen(req, timeout=300) as r, open(path, "wb") as fh:
            fh.write(r.read())
        print("fetched", f)


def tidy(wid):
    """Source quirks in sub-headings: Bede's chapters carry a second 'CHAP. I.' heading under
    the chapter title; CCEL writes 'a.d.' in Schaff's § titles."""
    p = os.path.join(LIB, "html", f"{wid}.html")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\n\s*<h4>CHAP\. [IVXLC]+\.?</h4>", "", s)
    # chapters CCEL left undivided: their titles are paragraphs-as-headings, one level down
    s = re.sub(r"<h4>CHAP\. ([IVXLC]+)\.\s*(.+?)</h4>", r"<h3>\1. \2</h3>", s)
    s = re.sub(r"<(h[34])>(.*?)</\1>", lambda m: f"<{m.group(1)}>" + re.sub(
        r"\s{2,}", " ", re.sub(r"\ba\.\s?d\.", "A.D.", m.group(2))) + f"</{m.group(1)}>", s)
    open(p, "w", encoding="utf-8", newline="\n").write(s)


def build(wid):
    n = ccel.build(wid)
    tidy(wid)
    return n


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    ccel.WORKS.update(WORKS)
    if cmd == "fetch":
        fetch()
    elif cmd == "build":
        prepare_hcc1()
        ids = sys.argv[2:] or list(WORKS)
        update_index({w: build(w) for w in ids})
        print("then: python -I scripts/clean-library-texts.py (notes beside their paragraph, "
              "Greek/Hebrew marked) and scripts/update-library-reading-levels.py")
    else:
        for k, c in WORKS.items():
            print(f"{k}: {CATALOG[k]['title']} — {c['edition']}")

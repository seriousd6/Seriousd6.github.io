"""Write data/biblepedia/diagrams/*.json (patriarchs tree, kings and prophets lanes, tabernacle plan) and index.json."""
import json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "data", "biblepedia", "diagrams")
os.makedirs(OUT, exist_ok=True)
ART = os.path.join(ROOT, "data", "biblepedia", "articles")
def has(a): return bool(a) and os.path.exists(f"{ART}/{a}.json")

# ── 1. Patriarchs: Terah to the twelve sons ──────────────────────────────────────────────────
N = []
def n(k, label, x, y, ref, a=None, sub=None, note=None):
    a = a if a is not None else k
    N.append({"k": k, "label": label, "x": x, "y": y, "ref": ref, "a": a if has(a) else None,
              **({"sub": sub} if sub else {}), **({"note": note} if note else {})})
n("terah", "Terah", 6.4, 0, "Genesis 11:24-32")
n("keturah", "Keturah", 0, 1, "Genesis 25:1", sub="later wife")
n("hagar", "Hagar", 1.3, 1, "Genesis 16:1-3", sub="Sarah's maid")
n("abraham", "Abraham", 2.7, 1, "Genesis 11:26", sub="first Abram")
n("sarah", "Sarah", 4.1, 1, "Genesis 11:29", sub="first Sarai")
n("nahor", "Nahor", 6.9, 1, "Genesis 11:26")
n("haran", "Haran", 10.4, 1, "Genesis 11:26-28", sub="died in Ur")
n("midian", "Midian", 0, 2, "Genesis 25:2", sub="and 5 brothers")
n("ishmael", "Ishmael", 1.3, 2, "Genesis 16:15", sub="12 princes")
n("isaac", "Isaac", 4.1, 2, "Genesis 21:2-3")
n("milcah", "Milcah", 8.3, 2, "Genesis 11:29", a="")
n("lot", "Lot", 10.4, 2, "Genesis 11:27", sub="Moab, Ammon")
n("iscah", "Iscah", 11.7, 2, "Genesis 11:29")
n("bethuel", "Bethuel", 8.3, 3, "Genesis 22:20-23")
n("rebekah", "Rebekah", 5.6, 3.9, "Genesis 22:23")
n("laban", "Laban", 9.9, 3.9, "Genesis 24:29")
n("esau", "Esau", 4.3, 4.85, "Genesis 25:25", sub="Edom, 36:1")
n("jacob", "Jacob", 6.5, 4.85, "Genesis 25:26", sub="named Israel")
n("leah", "Leah", 3, 5.9, "Genesis 29:16")
n("zilpah", "Zilpah", 7.7, 5.9, "Genesis 29:24", sub="Leah's maid")
n("rachel", "Rachel", 9.9, 5.9, "Genesis 29:16")
n("bilhah", "Bilhah", 12.1, 5.9, "Genesis 29:29", sub="Rachel's maid")
sons = [("reuben", "Reuben", "Genesis 29:32", "1"), ("simeon", "Simeon", "Genesis 29:33", "2"), ("levi", "Levi", "Genesis 29:34", "3"),
        ("judah", "Judah", "Genesis 29:35", "4"), ("issachar", "Issachar", "Genesis 30:18", "9"), ("zebulun", "Zebulun", "Genesis 30:20", "10"),
        ("dinah", "Dinah", "Genesis 30:21", "daughter"), ("gad", "Gad", "Genesis 30:11", "7"), ("asher", "Asher", "Genesis 30:13", "8"),
        ("joseph", "Joseph", "Genesis 30:24", "11"), ("benjamin", "Benjamin", "Genesis 35:18", "12"), ("dan", "Dan", "Genesis 30:6", "5"),
        ("naphtali", "Naphtali", "Genesis 30:8", "6")]
xs = [0, 1, 2, 3, 4, 5, 6, 7.2, 8.2, 9.4, 10.4, 11.6, 12.6]
for (k, label, ref, order), x in zip(sons, xs):
    n(k, label, x, 7, ref, sub=("born " + {"1": "1st", "2": "2nd", "3": "3rd"}.get(order, order + "th")) if order != "daughter" else "daughter")
n("ephraim", "Ephraim", 9.0, 8.1, "Genesis 41:52", sub="adopted, 48:5")
n("manasseh", "Manasseh", 10.1, 8.1, "Genesis 41:51", sub="adopted, 48:5")
patriarchs = {
    "id": "patriarchs", "kind": "tree",
    "title": "The patriarchs: Terah to the twelve sons of Jacob",
    "caption": "Abraham's family from Genesis 11 to 35. Lines down run from a parent to the children; coloured lines join husband and wife. "
               "The sons of Jacob are set under their mothers, with the order of birth. Dashed lines show where a wife came from her own father's branch of the family.",
    "unit": [100, 74], "box": [92, 44],
    "nodes": N,
    "families": [
        {"from": "terah", "to": ["abraham", "nahor", "haran"]},
        {"from": "keturah", "to": ["midian"]}, {"from": "hagar", "to": ["ishmael"]}, {"from": "sarah", "to": ["isaac"]},
        {"from": "haran", "to": ["milcah", "lot", "iscah"]}, {"from": "milcah", "to": ["bethuel"]},
        {"from": "bethuel", "to": ["rebekah", "laban"]}, {"from": "rebekah", "to": ["esau", "jacob"]},
        {"from": "laban", "to": ["leah", "rachel"], "dashed": True},
        {"from": "leah", "to": ["reuben", "simeon", "levi", "judah", "issachar", "zebulun", "dinah"]},
        {"from": "zilpah", "to": ["gad", "asher"]}, {"from": "rachel", "to": ["joseph", "benjamin"]},
        {"from": "bilhah", "to": ["dan", "naphtali"]}, {"from": "joseph", "to": ["ephraim", "manasseh"]}],
    "marriages": [["abraham", "sarah"], ["abraham", "hagar"], ["abraham", "keturah"], ["nahor", "milcah"], ["isaac", "rebekah"],
                  ["jacob", "leah"], ["jacob", "zilpah"], ["jacob", "rachel"], ["jacob", "bilhah"]],
    "refs": ["Genesis 11:26-32", "Genesis 22:20-24", "Genesis 25:1-26", "Genesis 29:16-30:24", "Genesis 35:16-26"],
    "articles": ["patriarchs", "terah", "abraham", "sarah", "sarai", "hagar", "keturah", "isaac", "ishmael", "rebekah", "laban",
                 "esau", "jacob", "leah", "rachel", "zilpah", "bilhah", "twelve-tribes-of-israel", "nahor", "bethuel", "lot"],
}

# ── 2. Kings of Israel and Judah, with the prophets ─────────────────────────────────────────
# Thiele's dates (The Mysterious Numbers of the Hebrew Kings); dual years given by their first year.
# [label, article, from, sole (end of co-regency or rival years, or None), to, verdict, verse for the verdict, accession ref, note]
JUDAH = [
    ["Rehoboam", "rehoboam", 931, None, 913, "evil", "1 Kings 14:22", "1 Kings 12:1-24", ""],
    ["Abijah", "abijah", 913, None, 911, "evil", "1 Kings 15:3", "1 Kings 15:1-8", "Also called Abijam."],
    ["Asa", "asa", 911, None, 870, "right", "1 Kings 15:11", "1 Kings 15:9-24", ""],
    ["Jehoshaphat", "jehoshaphat", 872, 870, 848, "right", "1 Kings 22:43", "1 Kings 22:41-50", "Reigned with his father Asa from 872."],
    ["Jehoram", "jehoram", 853, 848, 841, "evil", "2 Kings 8:18", "2 Kings 8:16-24", "Reigned with his father Jehoshaphat from 853. Married Athaliah, Ahab's daughter."],
    ["Ahaziah", "ahaziah", 841, None, 841, "evil", "2 Kings 8:27", "2 Kings 8:25-29", "Reigned one year; killed by Jehu."],
    ["Athaliah", "athaliah", 841, None, 835, "evil", "2 Chronicles 24:7", "2 Kings 11:1-20", "Queen; seized the throne and killed the royal family but Joash."],
    ["Joash", "joash", 835, None, 796, "right", "2 Kings 12:2", "2 Kings 11:21-12:21", "Did right while Jehoiada the priest lived (2 Chronicles 24:17-22)."],
    ["Amaziah", "amaziah", 796, None, 767, "right", "2 Kings 14:3", "2 Kings 14:1-20", "Did right, \"but not as his father David had done\"."],
    ["Uzziah", "uzziah", 792, 767, 740, "right", "2 Kings 15:3", "2 Kings 15:1-7", "Also called Azariah. Reigned with his father Amaziah from 792; struck with leprosy (2 Chronicles 26:16-21)."],
    ["Jotham", "jotham", 750, 740, 732, "right", "2 Kings 15:34", "2 Kings 15:32-38", "Ruled for his father Uzziah from 750."],
    ["Ahaz", "ahaz", 735, 732, 715, "evil", "2 Kings 16:2", "2 Kings 16:1-20", "Shared rule with Jotham from 735."],
    ["Hezekiah", "hezekiah", 715, None, 686, "right", "2 Kings 18:3", "2 Kings 18:1-20:21", ""],
    ["Manasseh", "manasseh", 697, 686, 642, "evil", "2 Kings 21:2", "2 Kings 21:1-18", "Reigned with his father Hezekiah from 697; repented late in life (2 Chronicles 33:12-13)."],
    ["Amon", "amon", 642, None, 640, "evil", "2 Kings 21:20", "2 Kings 21:19-26", ""],
    ["Josiah", "josiah", 640, None, 609, "right", "2 Kings 22:2", "2 Kings 22:1-23:30", "Found the book of the law and reformed worship (2 Kings 22:8-23:25); killed at Megiddo."],
    ["Jehoahaz", "jehoahaz", 609, None, 609, "evil", "2 Kings 23:32", "2 Kings 23:31-34", "Reigned three months; taken to Egypt."],
    ["Jehoiakim", "jehoiakim", 609, None, 598, "evil", "2 Kings 23:37", "2 Kings 23:34-24:6", ""],
    ["Jehoiachin", "jehoiachin", 598, None, 597, "evil", "2 Kings 24:9", "2 Kings 24:8-17", "Reigned three months; taken to Babylon, freed in 562 (2 Kings 25:27-30)."],
    ["Zedekiah", "zedekiah", 597, None, 586, "evil", "2 Kings 24:19", "2 Kings 24:18-25:7", "The last king; Jerusalem and the temple destroyed."],
]
ISRAEL = [
    ["Jeroboam I", "jeroboam", 931, None, 910, "evil", "1 Kings 14:9", "1 Kings 12:20-14:20", "Set up the golden calves at Bethel and Dan (1 Kings 12:28-29)."],
    ["Nadab", "nadab", 910, None, 909, "evil", "1 Kings 15:26", "1 Kings 15:25-31", ""],
    ["Baasha", "baasha", 909, None, 886, "evil", "1 Kings 15:34", "1 Kings 15:33-16:7", "Killed Nadab and all Jeroboam's house."],
    ["Elah", "elah", 886, None, 885, "evil", "1 Kings 16:13", "1 Kings 16:8-14", ""],
    ["Zimri", "zimri", 885, None, 885, "evil", "1 Kings 16:19", "1 Kings 16:15-20", "Reigned seven days."],
    ["Tibni", "tibni", 885, None, 880, None, None, "1 Kings 16:21-22", "Rival king to Omri; half the people followed him."],
    ["Omri", "omri", 885, 880, 874, "evil", "1 Kings 16:25", "1 Kings 16:21-28", "Shared the land with the rival Tibni until 880; built Samaria."],
    ["Ahab", "ahab", 874, None, 853, "evil", "1 Kings 16:30", "1 Kings 16:29-22:40", "Married Jezebel and served Baal."],
    ["Ahaziah", "ahaziah", 853, None, 852, "evil", "1 Kings 22:52", "1 Kings 22:51-2 Kings 1:18", ""],
    ["Joram", "joram", 852, None, 841, "evil", "2 Kings 3:2", "2 Kings 3:1-3", "Also called Jehoram; killed by Jehu."],
    ["Jehu", "jehu", 841, None, 814, "mixed", "2 Kings 10:30-31", "2 Kings 9:1-10:36", "Destroyed Ahab's house and Baal worship, but kept Jeroboam's calves."],
    ["Jehoahaz", "jehoahaz", 814, None, 798, "evil", "2 Kings 13:2", "2 Kings 13:1-9", ""],
    ["Jehoash", "jehoash", 798, None, 782, "evil", "2 Kings 13:11", "2 Kings 13:10-25", "Also called Joash."],
    ["Jeroboam II", "jeroboam", 793, 782, 753, "evil", "2 Kings 14:24", "2 Kings 14:23-29", "Reigned with his father Jehoash from 793; restored Israel's borders."],
    ["Zechariah", "zechariah", 753, None, 753, "evil", "2 Kings 15:9", "2 Kings 15:8-12", "Reigned six months; the end of Jehu's line."],
    ["Shallum", "shallum", 752, None, 752, None, None, "2 Kings 15:13-15", "Reigned one month."],
    ["Menahem", "menahem", 752, None, 742, "evil", "2 Kings 15:18", "2 Kings 15:16-22", "Paid tribute to Assyria."],
    ["Pekahiah", "pekahiah", 742, None, 740, "evil", "2 Kings 15:24", "2 Kings 15:23-26", ""],
    ["Pekah", "pekah", 752, 740, 732, "evil", "2 Kings 15:28", "2 Kings 15:27-31", "Thiele counts his twenty years from 752, as a rival ruler east of the Jordan."],
    ["Hoshea", "hoshea", 732, None, 723, "evil", "2 Kings 17:2", "2 Kings 17:1-6", "Did evil, \"but not like the kings of Israel who preceded him\". Samaria fell in 722."],
]
UNITED = [
    ["Saul", "saul", 1050, None, 1010, None, None, "1 Samuel 10:1", "Rejected by God for disobedience (1 Samuel 15:23). Forty years (Acts 13:21)."],
    ["David", "david", 1010, 1003, 970, None, None, "2 Samuel 5:4-5", "King over Judah at Hebron 7½ years, then over all Israel 33 years."],
    ["Solomon", "solomon", 970, None, 931, None, None, "1 Kings 1:39", "Built the temple; in old age his wives turned his heart after other gods (1 Kings 11:4)."],
]
# prophets: [label, article, from, to, to whom, ref, note]
PROPHETS = [
    ["Samuel", "samuel", 1060, 1015, "all", "1 Samuel 3:19-21", "Anointed Saul and David."],
    ["Gad", None, 1015, 975, "all", "2 Samuel 24:11", "David's seer."],
    ["Nathan", "nathan", 1000, 970, "all", "2 Samuel 7:1-17", "Brought God's promise to David, then his rebuke (2 Samuel 12)."],
    ["Ahijah", "ahijah", 935, 910, "israel", "1 Kings 11:29-39", "Foretold the division to Jeroboam."],
    ["Shemaiah", "shemaiah", 931, 925, "judah", "1 Kings 12:22-24", "Kept Rehoboam from war with Israel."],
    ["Elijah", "elijah", 870, 848, "israel", "1 Kings 17:1", "Stood against Ahab and Baal on Mount Carmel (1 Kings 18)."],
    ["Micaiah", "micaiah", 853, 853, "israel", "1 Kings 22:8-28", "Foretold Ahab's death."],
    ["Elisha", "elisha", 848, 797, "israel", "2 Kings 2:9-15", "Elijah's successor; died in Jehoash's reign (2 Kings 13:14-20)."],
    ["Jonah", "jonah", 790, 770, "israel", "2 Kings 14:25", "Prophesied under Jeroboam II; sent to Nineveh."],
    ["Amos", "amos", 765, 755, "israel", "Amos 1:1", "A shepherd of Judah sent to Israel."],
    ["Hosea", "hosea", 755, 715, "israel", "Hosea 1:1", ""],
    ["Isaiah", "isaiah", 740, 686, "judah", "Isaiah 6:1-8", "Called in the year Uzziah died."],
    ["Micah", "micah", 735, 700, "judah", "Micah 1:1", ""],
    ["Nahum", "nahum", 660, 630, "nations", "Nahum 1:1", "Against Nineveh; between the fall of Thebes (663) and of Nineveh (612)."],
    ["Zephaniah", "zephaniah", 635, 625, "judah", "Zephaniah 1:1", ""],
    ["Jeremiah", "jeremiah", 626, 580, "judah", "Jeremiah 1:1-3", "Called in Josiah's thirteenth year; saw Jerusalem fall."],
    ["Huldah", "huldah", 621, 621, "judah", "2 Kings 22:14-20", "Consulted when the book of the law was found."],
    ["Habakkuk", "habakkuk", 609, 598, "judah", "Habakkuk 1:6", "As the Chaldeans rose."],
    ["Daniel", "daniel", 605, 570, "exile", "Daniel 1:1-6", "Taken to Babylon in 605; served there until about 536."],
    ["Ezekiel", "ezekiel", 593, 571, "exile", "Ezekiel 1:1-3", "A priest among the exiles in Babylon."],
]
def king(r, lane):
    label, a, f, sole, t, verdict, vref, ref, note = r
    return {"lane": lane, "label": label, "a": a if has(a) else None, "from": f, "to": t, **({"sole": sole} if sole else {}),
            "verdict": verdict, "vref": vref, "ref": ref, "note": note}
kings = {
    "id": "kings-and-prophets", "kind": "lanes",
    "title": "Kings of Israel and Judah, with the prophets",
    "caption": "Years run down the page, in BC. Dates follow Edwin Thiele's chronology, which most study Bibles use; every date is about, "
               "and other chronologies differ by a few years for some kings. Saul's and David's years are counted from Acts 13:21 and 2 Samuel 5:4-5. "
               "A lighter start to a bar marks years a king shared: with his father (a co-regency) or with a rival. "
               "The colour gives the verdict of Kings and Chronicles on each king. Joel and Obadiah are left off because their dates are disputed.",
    "from": 1060, "to": 570,
    "lanes": [{"k": "israel", "label": "Israel (north)"}, {"k": "prophets", "label": "Prophets"}, {"k": "judah", "label": "Judah (south)"}],
    "united": {"from": 1050, "to": 931, "label": "One kingdom under Saul, David and Solomon"},
    "bars": [king(r, "united") for r in UNITED] + [king(r, "judah") for r in JUDAH] + [king(r, "israel") for r in ISRAEL] +
            [{"lane": "prophets", "label": p[0], "a": p[1] if has(p[1]) else None, "from": p[2], "to": p[3], "to_whom": p[4], "ref": p[5], "note": p[6]} for p in PROPHETS],
    "marks": [
        {"y": 966, "label": "Temple begun", "ref": "1 Kings 6:1"},
        {"y": 931, "label": "The kingdom divides", "ref": "1 Kings 12:16-20"},
        {"y": 722, "label": "Samaria falls to Assyria", "ref": "2 Kings 17:5-6"},
        {"y": 701, "label": "Sennacherib besieges Jerusalem", "ref": "2 Kings 18:13"},
        {"y": 605, "label": "First exiles to Babylon", "ref": "Daniel 1:1-2"},
        {"y": 586, "label": "Jerusalem and the temple destroyed", "ref": "2 Kings 25:8-10"},
    ],
    "verdicts": {"right": "Did what was right in the eyes of the LORD", "evil": "Did evil in the sight of the LORD",
                 "mixed": "Did some right, but kept the sins of Jeroboam"},
    "links": [{"label": "The divided kingdom on the map", "href": "maps/#divided-kingdom"},
              {"label": "The monarchy on the timeline", "href": "timeline/?era=monarchy"}],
    "articles": ["kings-of-israel", "kings-of-judah", "israel-kingdom-of", "judah-kingdom-of", "prophets"],
}

# ── 3. The tabernacle and its court ──────────────────────────────────────────────────────────
# Plan in cubits, north at the top, east (the gate) on the right. Court 100 x 50 (Exodus 27:9-18); tent 30 x 10.
T = [
    {"k": "court", "shape": "court", "x": 0, "y": 0, "w": 100, "h": 50, "label": "The court", "a": "court", "ref": "Exodus 27:9-19",
     "note": "A fence of fine linen hangings, 100 cubits by 50 and 5 cubits high, on posts of bronze. Anyone of Israel could come into the court with an offering."},
    {"k": "gate", "shape": "gate", "x": 99, "y": 15, "w": 2, "h": 20, "label": "The gate", "a": "gate", "ref": "Exodus 27:16",
     "note": "One way in, on the east side: a screen 20 cubits wide, of blue, purple and scarlet yarn and fine linen."},
    {"k": "altar", "shape": "rect", "x": 75.5, "y": 22.5, "w": 5, "h": 5, "label": "Altar of burnt offering", "a": "altar", "ref": "Exodus 27:1-8",
     "note": "Acacia wood covered with bronze, 5 cubits square and 3 high, with a horn at each corner. The first thing met inside the gate: no one came near God without a sacrifice (Leviticus 1:3-9; Hebrews 9:22)."},
    {"k": "laver", "shape": "circle", "x": 62, "y": 25, "r": 2, "label": "Laver", "a": "laver", "ref": "Exodus 30:17-21",
     "note": "A bronze basin, made from the women's bronze mirrors (Exodus 38:8), between the altar and the tent. The priests washed their hands and feet before they served, \"so that they will not die\"."},
    {"k": "holy-place", "shape": "room", "x": 30, "y": 20, "w": 20, "h": 10, "label": "Holy Place", "a": "holy-place", "ref": "Exodus 26:33-35",
     "note": "The first room, 20 cubits by 10, entered only by the priests, every day, to tend the lamps, the bread and the incense (Hebrews 9:6)."},
    {"k": "holy-of-holies", "shape": "room", "x": 20, "y": 20, "w": 10, "h": 10, "label": "Most Holy Place", "a": "holy-of-holies", "ref": "Exodus 26:33-34",
     "note": "The inner room, a cube of 10 cubits, where God's presence dwelt above the ark. Only the high priest entered, once a year on the Day of Atonement, and not without blood (Leviticus 16; Hebrews 9:7)."},
    {"k": "table", "shape": "rect", "x": 39, "y": 21.2, "w": 2, "h": 1, "label": "Table of the bread", "a": "shewbread", "ref": "Exodus 25:23-30",
     "note": "On the north side: a table of acacia covered with gold, holding twelve loaves, one for each tribe, set out fresh every Sabbath (Leviticus 24:5-9)."},
    {"k": "lampstand", "shape": "lamp", "x": 40, "y": 28.2, "r": 0.9, "label": "Lampstand", "a": "lampstand", "ref": "Exodus 25:31-40",
     "note": "On the south side, opposite the table: beaten from one talent of pure gold, with seven lamps of olive oil kept burning before the LORD (Exodus 27:20-21)."},
    {"k": "incense", "shape": "rect", "x": 31.5, "y": 24.5, "w": 1, "h": 1, "label": "Altar of incense", "a": "incense", "ref": "Exodus 30:1-10",
     "note": "A small altar of gold, 1 cubit square and 2 high, right before the veil. Incense burned on it every morning and evening, a picture of prayer rising to God (Psalm 141:2; Revelation 8:3-4)."},
    {"k": "veil", "shape": "veil", "x": 30, "y": 20, "w": 0, "h": 10, "label": "The veil", "a": "veil", "ref": "Exodus 26:31-33",
     "note": "A curtain of blue, purple and scarlet with cherubim worked into it, dividing the two rooms. At Christ's death the temple's veil was torn from top to bottom (Matthew 27:51); Hebrews speaks of the new way opened \"through the curtain of His body\" (Hebrews 10:19-20)."},
    {"k": "ark", "shape": "rect", "x": 23.75, "y": 24.25, "w": 2.5, "h": 1.5, "label": "Ark and mercy seat", "a": "ark", "ref": "Exodus 25:10-22",
     "note": "A chest of acacia covered with gold, 2½ by 1½ cubits, holding the tablets of the covenant (Hebrews 9:4 adds the manna and Aaron's rod). Its lid, the mercy seat with two cherubim, is where the high priest sprinkled the blood of atonement (Leviticus 16:14-15). Paul uses the same Greek word of Christ: \"God presented Him as the atoning sacrifice\" (Romans 3:25)."},
]
LABEL_AT = {   # where each part's name is written, in cubits: [x, y, anchor]
    "gate": [97.5, 25.6, "end"], "altar": [78, 21, "middle"], "laver": [62, 22, "middle"],
    "holy-place": [40, 20.8, "middle"], "holy-of-holies": [25, 20.8, "middle"], "veil": [30, 31.1, "middle"],
    "table": [40, 23.3, "middle"], "lampstand": [40, 26.85, "middle"], "incense": [33, 25.3, "start"], "ark": [25, 23.75, "middle"],
}
for t in T:
    t["a"] = t["a"] if has(t["a"]) else None
    if t["k"] in LABEL_AT: t["label_at"] = LABEL_AT[t["k"]]
tabernacle = {
    "id": "tabernacle", "kind": "plan",
    "title": "The tabernacle and its court",
    "caption": "Seen from above, to scale in cubits (a cubit is about 18 inches, or 45 cm): the court was about 150 by 75 feet. "
               "North is at the top; the only gate faces east. Below the court, the tent is drawn larger, with its furniture to the same scale as the tent. "
               "Choose any part to read about it. Where the tent stood inside the court is the usual reconstruction; Exodus gives the sizes, not the spacing.",
    "w": 100, "h": 50, "shapes": T,
    "inset": {"x": 20, "y": 20, "w": 30, "h": 10, "scale": 22, "label": "The tent, drawn larger",
              "keys": ["holy-place", "holy-of-holies", "veil", "table", "lampstand", "incense", "ark"]},
    "main": ["court", "gate", "altar", "laver", "holy-place", "holy-of-holies"],
    "order": ["gate", "altar", "laver", "holy-place", "lampstand", "table", "incense", "veil", "holy-of-holies", "ark"],
    "refs": ["Exodus 25-27", "Exodus 30", "Exodus 36-40", "Hebrews 9:1-14"],
    "articles": ["tabernacle", "ark", "mercy-seat", "altar", "laver", "shewbread", "lampstand", "candlestick", "incense",
                 "veil", "holy-place", "holy-of-holies", "cherubim"],
}

idx = {}
for d in (patriarchs, kings, tabernacle):
    d["articles"] = [a for a in d["articles"] if has(a)]
    for a in d["articles"]: idx.setdefault(a, []).append(d["id"])
    json.dump(d, open(f"{OUT}/{d['id']}.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
members = {}
for d in (patriarchs, kings, tabernacle):
    for x in (d.get("nodes") or d.get("bars") or d.get("shapes")):
        if x.get("a") and x["a"] not in idx and d["id"] not in members.get(x["a"], []):
            members.setdefault(x["a"], []).append(d["id"])
json.dump({"_doc": "articles: article id -> diagram ids drawn open after the intro; members: articles that appear in a diagram, "
                   "shown folded with that member marked (assets/js/biblepedia-diagrams.js). Data written by hand from the Bible text; "
                   "see docs/plans/article-visualizations.md.",
           "articles": idx, "members": members}, open(f"{OUT}/index.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
missing = [(d["id"], x.get("k") or x.get("label")) for d in (patriarchs, kings, tabernacle) for x in (d.get("nodes") or d.get("bars") or d.get("shapes")) if not x.get("a")]
print("no article:", missing)
print(len(idx), "articles;", len(members), "members")

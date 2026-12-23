"""Write data/biblepedia/diagrams/*.json (patriarchs and Herods trees, kings and prophets lanes, tabernacle plan,
the genealogy of Jesus in Matthew and Luke, Passion week day by day) and index.json."""
import re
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

# ── 4. The Herods ───────────────────────────────────────────────────────────────────────────
# Family from Josephus (Antiquities 14-20; War 1-2); New Testament references where each appears.
N = []
n("antipater", "Antipater", 3.6, 0, "Josephus, Antiquities 14.1.3; 14.7.3", a="", sub=["the Idumaean", "Herod's father"])
n("doris", "Doris", 0, 1.45, "Josephus, Antiquities 14.12.1", a="", sub=["first wife"])
n("mariamne-1", "Mariamne", 1.5, 2, "Josephus, Antiquities 15.7.4-6", a="", sub=["a Hasmonean,", "executed 29 BC"])
n("herod-the-great", "Herod the Great", 3.6, 1, "Matthew 2:1-22; Luke 1:5", sub=["king of Judea,", "37–4 BC"])
n("mariamne-2", "Mariamne", 3.5, 2, "Josephus, Antiquities 15.9.3", a="", sub=["a high priest's", "daughter"])
n("malthace", "Malthace", 5.4, 2, "Josephus, Antiquities 17.1.3", a="", sub=["a Samaritan"])
n("cleopatra", "Cleopatra", 7.4, 2, "Josephus, Antiquities 17.1.3", a="", sub=["of Jerusalem"])
n("antipater-2", "Antipater", 0, 3, "Josephus, Antiquities 17.7.1", a="", sub=["executed 4 BC"])
n("alexander", "Alexander", 1.0, 3, "Josephus, Antiquities 16.11.7", a="", sub=["executed 7 BC"])
n("aristobulus", "Aristobulus", 2.05, 3, "Josephus, Antiquities 16.11.7", a="", sub=["executed 7 BC"])
n("philip-1", "Herod Philip", 3.5, 3, "Mark 6:17; Matthew 14:3", a="herod-philip-i", sub=["Herodias's first", "husband"])
n("archelaus", "Archelaus", 4.8, 3, "Matthew 2:22", sub=["ethnarch of Judea,", "4 BC–AD 6"])
n("antipas", "Herod Antipas", 6.0, 3, "Luke 3:1; 13:31-32; 23:7-12", a="herod-antipas", sub=["Galilee, Perea,", "4 BC–AD 39"])
n("philip-2", "Philip", 7.4, 3, "Luke 3:1", a="herod-philip-ii", sub=["tetrarch, north-east,", "4 BC–AD 34"])
n("agrippa-1", "Agrippa I", 1.4, 4, "Acts 12:1-23", a="agrippa-i", sub=["King Herod of Acts 12,", "AD 37–44"])
n("herodias", "Herodias", 2.8, 4, "Mark 6:17-28", sub=["married Philip,", "then Antipas"])
n("agrippa-2", "Agrippa II", 0.3, 5, "Acts 25:13-26:32", a="agrippa-ii", sub=["King Agrippa,", "AD 50–about 92"])
n("bernice", "Bernice", 1.4, 5, "Acts 25:13, 23; 26:30", sub=["with Agrippa,", "Acts 25:13"])
n("drusilla", "Drusilla", 2.5, 5, "Acts 24:24", sub=["wife of Felix,", "Acts 24:24"])
n("salome", "Salome", 3.8, 5, "Mark 6:22; Josephus, Antiquities 18.5.4", a="", sub=["the daughter who", "danced, Mark 6:22"])
herods = {
    "id": "herods", "kind": "tree",
    "title": "The Herods, and who ruled which land",
    "caption": "Herod the Great and those of his family who appear in the New Testament, from the histories of Josephus (Antiquities, books 14 to 20). "
               "Herod had ten wives; only the five whose children matter here are shown. Coloured lines join husband and wife. "
               "The New Testament calls three of these men \"Herod\": the king of Matthew 2, Antipas (\"Herod the tetrarch\", Matthew 14:1), "
               "and Agrippa I (\"King Herod\", Acts 12:1). Josephus gives the name of Herodias's daughter, Salome. Dates are about.",
    "unit": [128, 84], "box": [120, 58],
    "nodes": N,
    "families": [
        {"from": "antipater", "to": ["herod-the-great"]},
        {"from": "doris", "to": ["antipater-2"]}, {"from": "mariamne-1", "to": ["alexander", "aristobulus"]},
        {"from": "mariamne-2", "to": ["philip-1"]}, {"from": "malthace", "to": ["archelaus", "antipas"]},
        {"from": "cleopatra", "to": ["philip-2"]}, {"from": "aristobulus", "to": ["agrippa-1", "herodias"]},
        {"from": "agrippa-1", "to": ["agrippa-2", "bernice", "drusilla"]}, {"from": "herodias", "to": ["salome"]}],
    "marriages": [["herod-the-great", "doris"], ["herod-the-great", "mariamne-1"], ["herod-the-great", "mariamne-2"],
                  ["herod-the-great", "malthace"], ["herod-the-great", "cleopatra"], ["herodias", "philip-1"], ["herodias", "antipas"]],
    "table": {
        "caption": "Who ruled which land, from Herod's death in 4 BC",
        "head": ["Land", "Rulers in turn"],
        "rows": [
            {"land": "Judea, Samaria and Idumea", "a": "judea", "steps": [
                {"label": "Herod the Great", "a": "herod-the-great", "years": "37–4 BC", "ref": "Matthew 2:1"},
                {"label": "Archelaus, ethnarch", "a": "archelaus", "years": "4 BC–AD 6", "ref": "Matthew 2:22"},
                {"label": "Roman governors, among them Pontius Pilate", "a": "pontius-pilate", "years": "AD 6–41 (Pilate 26–36)", "ref": "Luke 3:1"},
                {"label": "Agrippa I, king", "a": "agrippa-i", "years": "AD 41–44", "ref": "Acts 12:1-23"},
                {"label": "Roman governors again, among them Felix and Festus", "a": "felix", "years": "from AD 44", "ref": "Acts 24:27"}]},
            {"land": "Galilee and Perea", "a": "galilee", "steps": [
                {"label": "Herod the Great", "a": "herod-the-great", "years": "37–4 BC"},
                {"label": "Herod Antipas, tetrarch", "a": "herod-antipas", "years": "4 BC–AD 39", "ref": "Luke 3:1"},
                {"label": "Agrippa I", "a": "agrippa-i", "years": "AD 39–44"},
                {"label": "Roman governors; parts given to Agrippa II", "a": "agrippa-ii", "years": "from AD 44; AD 54"}]},
            {"land": "Ituraea, Trachonitis and the lands east of the Sea of Galilee", "a": "trachonitis", "steps": [
                {"label": "Herod the Great", "a": "herod-the-great", "years": "37–4 BC"},
                {"label": "Philip, tetrarch, who built Caesarea Philippi", "a": "herod-philip-ii", "years": "4 BC–AD 34", "ref": "Luke 3:1"},
                {"label": "Agrippa I", "a": "agrippa-i", "years": "AD 37–44"},
                {"label": "Agrippa II", "a": "agrippa-ii", "years": "AD 53–about 92", "ref": "Acts 25:13"}]},
            {"land": "Abilene", "a": "abilene", "steps": [
                {"label": "Lysanias, tetrarch", "years": "in AD 28", "ref": "Luke 3:1"},
                {"label": "Agrippa I", "a": "agrippa-i", "years": "AD 37–44"},
                {"label": "Agrippa II", "a": "agrippa-ii", "years": "AD 53–about 92"}]},
        ]},
    "refs": ["Matthew 2:1-22", "Mark 6:14-29", "Luke 3:1", "Luke 23:6-12", "Acts 12:1-23", "Acts 25:13-26:32"],
    "links": [{"label": "The land in Jesus' time on the map", "href": "maps/"}],
    "articles": ["herod", "herodian-dynasty", "herod-the-great", "herodians"],
}
for row in herods["table"]["rows"]:
    row["a"] = row["a"] if has(row["a"]) else None
    for s in row["steps"]:
        if s.get("a") and not has(s["a"]): s["a"] = None

# ── 5. The genealogy of Jesus in Matthew and Luke ───────────────────────────────────────────
# Names exactly as the BSB spells them, top to bottom in time. Links only where the article is that man.
GA = {"Adam": "adam", "Seth": "seth", "Cainan": "cainan", "Mahalalel": "mahalaleel", "Jared": "jared", "Enoch": "enoch",
      "Methuselah": "methuselah", "Lamech": "lamech", "Noah": "noah", "Shem": "shem", "Arphaxad": "arphaxad", "Eber": "eber",
      "Peleg": "peleg", "Serug": "serug", "Nahor": "nahor", "Terah": "terah", "Abraham": "abraham", "Isaac": "isaac", "Jacob": "jacob",
      "Judah": "judah", "Perez": "perez", "Hezron": "hezron", "Ram": "ram", "Amminadab": "amminadab", "Nahshon": "nahshon",
      "Salmon": "salmon", "Boaz": "boaz", "Obed": "obed", "Jesse": "jesse", "David": "david", "Solomon": "solomon",
      "Rehoboam": "rehoboam", "Abijah": "abijah", "Asa": "asa", "Jehoshaphat": "jehoshaphat", "Joram": "joram", "Uzziah": "uzziah",
      "Jotham": "jotham", "Ahaz": "ahaz", "Hezekiah": "hezekiah", "Manasseh": "manasseh", "Amon": "amon", "Josiah": "josiah",
      "Jeconiah": "jehoiachin", "Shealtiel": "shealtiel", "Zerubbabel": "zerubbabel", "Rhesa": "rhesa", "Heli": "heli",
      "Jesus": "jesus-christ"}
def gn(name, ref, note=None, a=None, key=None):
    a = a if a is not None else GA.get(name, "")
    return {"n": name, "ref": ref, "a": a if has(a) else None, **({"note": note} if note else {})}
def lk(names, verse_of):   # Luke's names in time order, each with its verse
    return [gn(x, "Luke 3:" + str(verse_of[x] if isinstance(verse_of, dict) else verse_of)) for x in names]
pre = ["Adam", "Seth", "Enosh", "Cainan", "Mahalalel", "Jared", "Enoch", "Methuselah", "Lamech", "Noah", "Shem", "Arphaxad",
       "Cainan", "Shelah", "Eber", "Peleg", "Reu", "Serug", "Nahor", "Terah"]
pre_v = [38, 38, 38, 37, 37, 37, 37, 37, 36, 36, 36, 36, 36, 35, 35, 35, 35, 35, 34, 34]
shared1 = [("Abraham", "Matthew 1:2", "Luke 3:34", None), ("Isaac", "Matthew 1:2", "Luke 3:34", None), ("Jacob", "Matthew 1:2", "Luke 3:34", None),
           ("Judah", "Matthew 1:2", "Luke 3:33", None), ("Perez", "Matthew 1:3", "Luke 3:33", "by Tamar"), ("Hezron", "Matthew 1:3", "Luke 3:33", None),
           ("Ram", "Matthew 1:3", "Luke 3:33", None, "Luke: Arni, Admin"), ("Amminadab", "Matthew 1:4", "Luke 3:33", None),
           ("Nahshon", "Matthew 1:4", "Luke 3:32", None), ("Salmon", "Matthew 1:4", "Luke 3:32", None, "Luke: Sala"),
           ("Boaz", "Matthew 1:5", "Luke 3:32", "by Rahab"), ("Obed", "Matthew 1:5", "Luke 3:32", "by Ruth"), ("Jesse", "Matthew 1:5", "Luke 3:32", None),
           ("David", "Matthew 1:6", "Luke 3:31", None)]
mt_kings = [("Solomon", "1:6", "by Uriah's wife"), ("Rehoboam", "1:7"), ("Abijah", "1:7"), ("Asa", "1:7"), ("Jehoshaphat", "1:8"),
            ("Joram", "1:8"), ("gap", "Ahaziah, Joash and Amaziah left out (2 Kings 8:25-14:22)"), ("Uzziah", "1:8"), ("Jotham", "1:9"),
            ("Ahaz", "1:9"), ("Hezekiah", "1:9"), ("Manasseh", "1:10"), ("Amon", "1:10"), ("Josiah", "1:10"),
            ("gap", "Jehoiakim left out (2 Kings 23:34)"), ("Jeconiah", "1:11", "at the exile")]
def mrow(t):
    if t[0] == "gap": return {"gap": t[1]}
    return gn(t[0], "Matthew " + t[1], t[2] if len(t) > 2 else None)
lk_mid = ["Nathan", "Mattatha", "Menna", "Melea", "Eliakim", "Jonam", "Joseph", "Judah", "Simeon", "Levi", "Matthat", "Jorim",
          "Eliezer", "Joshua", "Er", "Elmadam", "Cosam", "Addi", "Melchi", "Neri"]
lk_mid_v = [31, 31, 31, 31, 30, 30, 30, 30, 30, 29, 29, 29, 29, 29, 28, 28, 28, 28, 28, 27]
mt_late = [("Abiud", "1:13"), ("Eliakim", "1:13"), ("Azor", "1:13"), ("Zadok", "1:14"), ("Achim", "1:14"), ("Eliud", "1:14"),
           ("Eleazar", "1:15"), ("Matthan", "1:15"), ("Jacob", "1:15")]
lk_late = ["Rhesa", "Joanan", "Joda", "Josech", "Semein", "Mattathias", "Maath", "Naggai", "Esli", "Nahum", "Amos", "Mattathias",
           "Joseph", "Jannai", "Melchi", "Levi", "Matthat", "Heli"]
lk_late_v = [27, 27, 26, 26, 26, 26, 26, 25, 25, 25, 25, 25, 24, 24, 24, 24, 24, 23]
def lkn(names, vs):
    out = []
    for x, v in zip(names, vs):
        g = gn(x, "Luke 3:" + str(v))
        if x not in ("Rhesa", "Heli", "Shealtiel", "Zerubbabel"): g["a"] = None   # same name, a different man
        out.append(g)
    return out
def shared(t):
    g = gn(t[0], t[1] + "; " + t[2], t[3])
    if len(t) > 4: g["alt"] = t[4]
    return g
genealogy = {
    "id": "genealogy-of-jesus", "kind": "parallel",
    "title": "The genealogy of Jesus in Matthew and Luke",
    "caption": "Both lists set out top to bottom in time. Matthew 1:1-17 runs from Abraham down; Luke 3:23-38 runs from Jesus up to Adam, and is turned "
               "round here to read the same way. Where the two give the same man, he spans both columns. They part after David, Matthew "
               "following Solomon and the kings, Luke following another son, Nathan; they meet at Shealtiel and Zerubbabel, part again, and meet "
               "at Joseph. Matthew names four women besides Mary, shown beside their sons, and counts three sets of fourteen (Matthew 1:17), "
               "leaving out some kings to do so. Names are spelled as in the Berean Standard Bible.",
    "cols": [{"label": "Matthew 1", "sub": "Abraham down to Joseph"}, {"label": "Luke 3", "sub": "Adam to Joseph, turned round"}],
    "top": {"label": "Luke alone: from Adam, \"the son of God\" (Luke 3:38), to Terah", "names": [gn(x, "Luke 3:" + str(v)) for x, v in zip(pre, pre_v)]},
    "segments": [
        {"shared": [shared(t) for t in shared1], "fourteen": "14 generations: Abraham to David"},
        {"left": [mrow(t) for t in mt_kings], "right": lkn(lk_mid, lk_mid_v), "fourteen": "14: David to the exile"},
        {"shared": [gn("Shealtiel", "Matthew 1:12; Luke 3:27"), gn("Zerubbabel", "Matthew 1:12; Luke 3:27")], "fourteen_start": "14: the exile to the Christ"},
        {"left": [dict(gn(x, "Matthew " + v), a=None) for x, v in mt_late], "right": lkn(lk_late, lk_late_v)},
        {"shared": [gn("Joseph", "Matthew 1:16; Luke 3:23", "the husband of Mary", a=""), gn("Jesus", "Matthew 1:16; Luke 3:23", "who is called Christ")], "fourteen_end": True},
    ],
    "views": [
        {"title": "Matthew gives Joseph's line, Luke gives Mary's",
         "text": "Luke tells the birth from Mary's side (Luke 1-2) and Matthew from Joseph's (Matthew 1-2). On this reading Heli was Mary's father, "
                 "and Joseph is called his son as his son-in-law, since such lists were kept in men's names; Luke guards the point by writing that Jesus "
                 "\"was regarded as the son of Joseph\" (Luke 3:23). Jesus is then David's son by blood through Nathan, and heir to David's throne in law "
                 "through Joseph, without being born of the line of Jeconiah, of whom the LORD said, \"None of his descendants will prosper to sit on the "
                 "throne of David\" (Jeremiah 22:30). Held by Luther, Bengel and many commentators since.",
         "refs": ["Luke 3:23", "Jeremiah 22:30"]},
        {"title": "Both lists are Joseph's: one by birth, one by law",
         "text": "The oldest explanation, from Julius Africanus about AD 220, in a letter Eusebius keeps (Church History 1.7). Jacob and Heli were "
                 "brothers by the same mother; Heli died without a son, and Jacob married his widow to raise up a son in his brother's name, as the law "
                 "of the brother-in-law commanded (Deuteronomy 25:5-6). So Joseph was Jacob's son by birth and Heli's son by law. "
                 "Many in the early church, and Augustine with them, took this view.",
         "refs": ["Deuteronomy 25:5-6"]},
        {"title": "What both lists teach",
         "text": "Jesus is the promised son of Abraham and son of David (Matthew 1:1). Neither list says Joseph fathered Him: Matthew breaks his own "
                 "pattern at the end, \"Joseph, the husband of Mary, of whom was born Jesus\" (Matthew 1:16), and Luke writes \"regarded as\". "
                 "Luke carries the line back past Abraham to Adam, for Christ came for all mankind.",
         "refs": ["Matthew 1:1", "Matthew 1:16"]},
    ],
    "refs": ["Matthew 1:1-17", "Luke 3:23-38", "Ruth 4:18-22", "1 Chronicles 3:1-19"],
    "articles": ["genealogy-of-jesus-christ"],
}

# ── 6. Passion week, day by day ─────────────────────────────────────────────────────────────
# A harmony of the four Gospels, Friday crucifixion. refs: [Matthew, Mark, Luke, John], "" when one does not tell it.
def ev(t, refs, a=None, where=None, note=None, time=None):
    return {"t": t, "refs": refs, "a": a if has(a) else None, **({"where": where} if where else {}),
            **({"note": note} if note else {}), **({"time": time} if time else {})}
DAYS = [
    {"day": "Saturday", "name": "Six days before the Passover", "events": [
        ev("Comes to Bethany, where Lazarus lives", ["", "", "", "John 12:1"], "bethany", "Bethany"),
        ev("Mary anoints Him at supper", ["Matthew 26:6-13", "Mark 14:3-9", "", "John 12:2-8"], "anoint", "Bethany",
           "John dates the supper; Matthew and Mark tell it later, beside Judas's bargain."),
        ev("The chief priests plan to kill Lazarus too", ["", "", "", "John 12:9-11"], "lazarus")]},
    {"day": "Sunday", "name": "The entry into Jerusalem", "events": [
        ev("Rides into Jerusalem on a colt, hailed as the King", ["Matthew 21:1-11", "Mark 11:1-10", "Luke 19:28-40", "John 12:12-19"], None,
           "Mount of Olives to Jerusalem", "Zechariah 9:9."),
        ev("Weeps over the city", ["", "", "Luke 19:41-44", ""], "jerusalem"),
        ev("Looks around the temple, and goes back to Bethany", ["", "Mark 11:11", "", ""], "temple", "Temple")]},
    {"day": "Monday", "name": "The temple cleared", "events": [
        ev("Curses the barren fig tree", ["Matthew 21:18-19", "Mark 11:12-14", "", ""], "fig-tree"),
        ev("Drives the traders out of the temple", ["Matthew 21:12-17", "Mark 11:15-19", "Luke 19:45-48", ""], "temple", "Temple",
           "Matthew tells it straight after the entry; Mark gives the day."),
        ev("Greeks ask to see Him; the Father's voice from heaven", ["", "", "", "John 12:20-36"], None, None, "John gives no day; set here by many harmonies.")]},
    {"day": "Tuesday", "name": "Questions in the temple; the Mount of Olives", "events": [
        ev("The fig tree found withered", ["Matthew 21:20-22", "Mark 11:20-25", "", ""], "fig-tree"),
        ev("His authority questioned", ["Matthew 21:23-27", "Mark 11:27-33", "Luke 20:1-8", ""], None, "Temple"),
        ev("Parables of the two sons, the tenants and the wedding feast", ["Matthew 21:28-22:14", "Mark 12:1-12", "Luke 20:9-19", ""], "parable"),
        ev("Taxes to Caesar; the resurrection; the greatest commandment; David's son", ["Matthew 22:15-46", "Mark 12:13-37", "Luke 20:20-44", ""]),
        ev("Woe to the scribes and Pharisees", ["Matthew 23:1-39", "Mark 12:38-40", "Luke 20:45-47", ""], "pharisees"),
        ev("The widow's two small coins", ["", "Mark 12:41-44", "Luke 21:1-4", ""], "mite"),
        ev("Foretells the temple's fall and His coming", ["Matthew 24:1-25:46", "Mark 13:1-37", "Luke 21:5-36", ""], "olives-mount-of", "Mount of Olives")]},
    {"day": "Wednesday", "name": "The plot", "events": [
        ev("\"The Passover is two days away\": the council plots His death", ["Matthew 26:1-5", "Mark 14:1-2", "Luke 22:1-2", ""], "caiaphas", None,
           "The day is counted from \"two days\"; the Gospels record nothing else of it."),
        ev("Judas agrees to hand Him over", ["Matthew 26:14-16", "Mark 14:10-11", "Luke 22:3-6", ""], "judas")]},
    {"day": "Thursday", "name": "The Last Supper and the arrest", "events": [
        ev("Peter and John prepare the Passover", ["Matthew 26:17-19", "Mark 14:12-16", "Luke 22:7-13", ""], "passover"),
        ev("Washes the disciples' feet", ["", "", "", "John 13:1-20"], None, "The upper room", None, "Evening"),
        ev("Names His betrayer at the meal", ["Matthew 26:20-25", "Mark 14:17-21", "Luke 22:21-23", "John 13:21-30"], "judas", "The upper room"),
        ev("Gives the bread and the cup", ["Matthew 26:26-29", "Mark 14:22-25", "Luke 22:14-20", ""], "lords-supper", "The upper room"),
        ev("Foretells Peter's denial", ["Matthew 26:31-35", "Mark 14:27-31", "Luke 22:31-34", "John 13:36-38"], "peter"),
        ev("Last teaching and His prayer for His people", ["", "", "", "John 14:1-17:26"]),
        ev("Prays in Gethsemane", ["Matthew 26:36-46", "Mark 14:32-42", "Luke 22:39-46", "John 18:1"], "gethsemane", "Gethsemane", None, "Night"),
        ev("Betrayed with a kiss and arrested", ["Matthew 26:47-56", "Mark 14:43-52", "Luke 22:47-53", "John 18:2-12"], "judas", "Gethsemane", None, "Night")]},
    {"day": "Friday", "name": "The trials, the cross and the burial", "events": [
        ev("Questioned by Annas", ["", "", "", "John 18:13-24"], "annas", None, None, "Night"),
        ev("Tried by Caiaphas and the council", ["Matthew 26:57-68", "Mark 14:53-65", "Luke 22:54, 63-65", "John 18:24"], "caiaphas", None, None, "Night"),
        ev("Peter denies Him three times", ["Matthew 26:69-75", "Mark 14:66-72", "Luke 22:55-62", "John 18:15-18, 25-27"], "peter", None, None, "Before the rooster crows"),
        ev("The council condemns Him at daybreak", ["Matthew 27:1-2", "Mark 15:1", "Luke 22:66-71", ""], "sanhedrin", None, None, "Daybreak"),
        ev("Judas hangs himself", ["Matthew 27:3-10", "", "", ""], "judas", None, "Also Acts 1:18-19."),
        ev("Before Pilate", ["Matthew 27:11-14", "Mark 15:2-5", "Luke 23:1-5", "John 18:28-38"], "pontius-pilate"),
        ev("Sent to Herod Antipas", ["", "", "Luke 23:6-12", ""], "herod-antipas"),
        ev("Barabbas freed; Jesus scourged and sentenced", ["Matthew 27:15-26", "Mark 15:6-15", "Luke 23:13-25", "John 18:39-19:16"], "barabbas"),
        ev("Mocked by the soldiers", ["Matthew 27:27-31", "Mark 15:16-20", "", "John 19:2-3"]),
        ev("Crucified between two criminals", ["Matthew 27:32-44", "Mark 15:21-32", "Luke 23:26-43", "John 19:17-27"], "crucifixion", "Golgotha", None,
           "The third hour, about 9 a.m. (Mark 15:25)"),
        ev("Darkness over the land", ["Matthew 27:45", "Mark 15:33", "Luke 23:44-45", ""], None, None, None, "The sixth to the ninth hour, noon to 3 p.m."),
        ev("He dies; the temple curtain is torn", ["Matthew 27:46-56", "Mark 15:34-41", "Luke 23:45-49", "John 19:28-37"], "veil", "Golgotha", None,
           "The ninth hour, about 3 p.m."),
        ev("Buried before the Sabbath begins", ["Matthew 27:57-61", "Mark 15:42-47", "Luke 23:50-56", "John 19:38-42"], "burial", "The tomb", None, "Evening")]},
    {"day": "Saturday", "name": "The Sabbath", "events": [
        ev("A guard is set and the tomb sealed", ["Matthew 27:62-66", "", "", ""], "tomb"),
        ev("The women rest, as the commandment says", ["", "", "Luke 23:56", ""], "sabbath")]},
    {"day": "Sunday", "name": "The resurrection", "events": [
        ev("The women find the tomb empty; angels say He is risen", ["Matthew 28:1-8", "Mark 16:1-8", "Luke 24:1-12", "John 20:1-10"], "resurrection-of-christ", "The tomb", None, "Early"),
        ev("Appears to Mary Magdalene, and to the other women", ["Matthew 28:9-10", "", "", "John 20:11-18"], "magdalene"),
        ev("The guards are paid to lie", ["Matthew 28:11-15", "", "", ""]),
        ev("Walks with two disciples to Emmaus", ["", "", "Luke 24:13-35", ""], "emmaus", "Emmaus"),
        ev("Stands among the disciples", ["", "", "Luke 24:36-43", "John 20:19-23"], None, "Jerusalem", None, "Evening")]},
]
passion = {
    "id": "passion-week", "kind": "days",
    "title": "Passion week, day by day",
    "caption": "The last week of Jesus' life from the four Gospels, set in one order. The days follow the church's historic reckoning, a Friday "
               "crucifixion. The Jewish day began at sunset, so the Supper, the arrest and the night trials all fell on the day of the cross; they are "
               "listed by the evening and night they happened in. Each event shows the passage in every Gospel that tells it. Where the Gospels give no day, "
               "the order is the one most harmonies use.",
    "gospels": ["Matthew", "Mark", "Luke", "John"],
    "days": DAYS,
    "views": [
        {"title": "Friday: the historic view",
         "text": "The body was taken down because \"it was Preparation Day (that is, the day before the Sabbath)\" (Mark 15:42); \"It was Preparation Day, "
                 "and the Sabbath was beginning\" (Luke 23:54). On Sunday the two on the road said, \"it is the third day since these things took place\" "
                 "(Luke 24:21), counting the part days as days, as Esther's \"three days, night or day\" ended \"on the third day\" (Esther 4:16; 5:1). "
                 "\"Three days and three nights\" (Matthew 12:40) is read the same way. The church has kept Good Friday since the earliest centuries.",
         "refs": ["Mark 15:42", "Luke 23:54", "Luke 24:21", "Matthew 12:40"]},
        {"title": "Thursday, and Wednesday",
         "text": "A few read \"three days and three nights\" as full nights and move the cross earlier. A Thursday cross gives three nights; a Wednesday cross, "
                 "held mainly since the nineteenth century, gives seventy-two hours, taking the \"High Sabbath\" of John 19:31 as a feast day that week "
                 "apart from the weekly Sabbath. Both are minority views; all agree that He rose on the first day of the week.",
         "refs": ["Matthew 12:40", "John 19:31"]},
    ],
    "refs": ["Matthew 21-28", "Mark 11-16", "Luke 19:28-24:49", "John 12-20"],
    "links": [{"label": "Jerusalem in Jesus' last week on the map", "href": "maps/"}],
    "articles": ["passion", "crucifixion", "trial-of-jesus", "easter"],
    "members": ["gethsemane", "annas", "caiaphas", "barabbas", "pontius-pilate", "pilate", "lords-supper", "emmaus", "golgotha",
                "resurrection-of-christ", "herod-antipas", "burial"],
}

# ── 7. The covenants as a chain ─────────────────────────────────────────────────────────────
# Each link: with whom, the promise and the sign in BSB words, and how the New Testament says it is fulfilled in Christ.
def cv(k, name, a, with_, promise, pref, sign, sref, christ, cref, note=None, implied=False):
    return {"k": k, "name": name, "a": a if has(a) else None, "with": with_, "promise": promise, "pref": pref,
            "sign": sign, "sref": sref, "christ": christ, "cref": cref, **({"note": note} if note else {}), **({"implied": True} if implied else {})}
covenants = {
    "id": "covenants", "kind": "chain",
    "title": "The covenants of God, one after another",
    "caption": "The covenants God made, in the order Scripture gives them, each with its promise and its sign in the words of the Bible, "
               "and where the New Testament says it is fulfilled in Christ. The first card is set apart because Scripture does not call God's "
               "word to Adam a covenant in Genesis; many read Hosea 6:7 as doing so.",
    "cards": [
        cv("adam", "With Adam", "works-covenant-of", "Adam, for all mankind, in Eden (Genesis 2:15-17)",
           "\"you must not eat from the tree of the knowledge of good and evil; for in the day that you eat of it, you will surely die.\"", "Genesis 2:17",
           "The tree of life", "Genesis 2:9; 3:22",
           "Where Adam fell, Christ obeyed: \"through the obedience of the one man the many will be made righteous.\"", "Romans 5:19",
           "Hosea 6:7: \"like Adam, they have transgressed the covenant\". After the fall comes the first promise of a Saviour, the seed of the woman (Genesis 3:15).", True),
        cv("noah", "With Noah", "noah", "Noah, his descendants and every living creature (Genesis 9:8-17)",
           "\"Never again will all life be cut off by the waters of a flood.\"", "Genesis 9:11",
           "The rainbow in the clouds", "Genesis 9:12-13",
           "The world is kept for the day of salvation; Peter says the water of the flood \"symbolizes the baptism that now saves you\".", "1 Peter 3:20-21"),
        cv("abraham", "With Abraham", "abraham", "Abraham and his offspring (Genesis 12:1-3; 15; 17)",
           "\"All the families of the earth will be blessed through you.\"", "Genesis 12:3",
           "Circumcision", "Genesis 17:10-11",
           "The promised seed is \"One, who is Christ\"; \"if you belong to Christ, then you are Abraham's seed and heirs according to the promise.\"", "Galatians 3:16, 29"),
        cv("sinai", "At Sinai, through Moses", "moses", "Israel, brought out of Egypt (Exodus 19-24)",
           "\"If you will indeed obey My voice and keep My covenant, you will be My treasured possession out of all the nations.\"", "Exodus 19:5",
           "The Sabbath; sealed with \"the blood of the covenant\"", "Exodus 31:13-17; 24:8",
           "Christ came not to abolish the Law but to fulfill it, and \"redeemed us from the curse of the law by becoming a curse for us\".", "Matthew 5:17; Galatians 3:13",
           "The law came 430 years after the promise and \"does not revoke the covenant previously established by God\" (Galatians 3:17)."),
        cv("david", "With David", "david", "David and his house (2 Samuel 7:8-16)",
           "\"I will establish the throne of his kingdom forever.\"", "2 Samuel 7:13",
           "No sign is named; the LORD swore it by oath", "Psalm 89:3-4, 35-37",
           "\"The Lord God will give Him the throne of His father David ... His kingdom will never end!\"", "Luke 1:32-33"),
        cv("new", "The new covenant", "new-covenant", "The house of Israel and the house of Judah (Jeremiah 31:31-34), opened to all nations in Christ",
           "\"I will put My law in their minds and inscribe it on their hearts ... I will forgive their iniquities and will remember their sins no more.\"", "Jeremiah 31:33-34",
           "The cup: \"This cup is the new covenant in My blood\"", "Luke 22:20",
           "Christ \"is the mediator of a new covenant\", sealed by \"the blood of the eternal covenant\".", "Hebrews 9:15; 13:20",
           "Baptism is set beside circumcision in Colossians 2:11-12; the church has long called baptism and the Lord's Supper its signs."),
    ],
    "fulfilment": {"text": "\"For all the promises of God are “Yes” in Christ.\"", "ref": "2 Corinthians 1:20"},
    "views": [
        {"title": "One covenant of grace (the historic Reformed reading)",
         "text": "From the first promise in Genesis 3:15 to the new covenant, God has one people and one way of salvation, by grace through faith in "
                 "the promised Christ; the covenants with Noah, Abraham, Moses and David are stages of one covenant of grace, and the new covenant is its "
                 "full form (Westminster Confession 7.5-6; Galatians 3:8, 29). Irenaeus already spoke of the covenants given to mankind as one plan of God "
                 "leading to the gospel (Against Heresies 3.11.8). Baptism, on this reading, takes the place of circumcision."},
        {"title": "Distinct dispensations (the dispensational reading)",
         "text": "Taught by J. N. Darby in the nineteenth century and spread by the Scofield Reference Bible (1909): God deals with mankind in a series "
                 "of dispensations, and keeps Israel and the church distinct. The promises of land and throne to Abraham and David are to be fulfilled "
                 "to the nation of Israel in a future thousand-year reign. It is a modern reading; both readings hold that salvation is by grace "
                 "through faith in Christ alone."},
    ],
    "refs": ["Genesis 9:8-17", "Genesis 17:1-14", "Exodus 24:1-8", "2 Samuel 7:8-16", "Jeremiah 31:31-34", "Hebrews 8:6-13"],
    "articles": ["covenant", "covenant-in-the-old-testament", "covenant-in-the-new-testament", "new-covenant", "works-covenant-of"],
    "members": ["rainbow", "circumcision"],
}

# ── 8. The feasts on the year wheel ─────────────────────────────────────────────────────────
# Months from the first (Exodus 12:2); names as the BSB gives them, later Jewish names in brackets where the Bible names none.
MONTHS = [
    ("Abib", "Nisan", "Mar–Apr", "Exodus 13:4; Nehemiah 2:1", "abib"), ("Ziv", "Iyyar", "Apr–May", "1 Kings 6:1", None),
    ("Sivan", None, "May–Jun", "Esther 8:9", "sivan"), (None, "Tammuz", "Jun–Jul", None, None), (None, "Av", "Jul–Aug", None, None),
    ("Elul", None, "Aug–Sep", "Nehemiah 6:15", "elul"), ("Ethanim", "Tishri", "Sep–Oct", "1 Kings 8:2", "ethanim"),
    ("Bul", "Marcheshvan", "Oct–Nov", "1 Kings 6:38", "bul"), ("Chislev", None, "Nov–Dec", "Nehemiah 1:1; Zechariah 7:1", None),
    ("Tebeth", None, "Dec–Jan", "Esther 2:16", "tebeth"), ("Shebat", None, "Jan–Feb", "Zechariah 1:7", None), ("Adar", None, "Feb–Mar", "Esther 3:7", "adar"),
]
SEASONS = [   # [from month (1-based, fractional), to month, label]
    (1, 2.6, "Barley harvest", "Ruth 1:22"), (2.6, 3.9, "Wheat harvest", "Ruth 2:23"), (3.9, 6.6, "Dry summer: figs and grapes", None),
    (6.6, 7.9, "Ingathering of fruit and olives", "Exodus 23:16"), (7.9, 9.7, "Autumn rains; ploughing and sowing", "Deuteronomy 11:14"),
    (9.7, 11.9, "Winter rains", None), (11.9, 13, "Spring rains", "Joel 2:23"),
]
def fz(k, label, m, d, d2, a, ref, note, kind="law", christ=None, cref=None, interp=False):
    return {"k": k, "label": label, "m": m, "d": d, **({"d2": d2} if d2 else {}), "a": a if has(a) else None, "ref": ref,
            "note": note + ((" " + ("As many read it: " if interp else "") + christ) if christ else ""), "kind": kind,
            **({"cref": cref} if cref else {}), **({"interp": True} if interp else {})}
FEASTS = [
    fz("passover", "Passover", 1, 14, None, "passover", "Exodus 12:1-14; Leviticus 23:5",
       "The fourteenth of the first month, at twilight: the lamb killed and its blood on the doorposts, \"when I see the blood, I will pass over you\" (Exodus 12:13).",
       "pilgrim", "\"Christ, our Passover lamb, has been sacrificed\" (1 Corinthians 5:7). He was crucified at Passover.", "1 Corinthians 5:7"),
    fz("unleavened", "Unleavened Bread", 1, 15, 21, "passover", "Leviticus 23:6-8; Deuteronomy 16:16",
       "Seven days without leaven, from the fifteenth; one of the three feasts when all the men appeared before the LORD.",
       "pilgrim", "\"Get rid of the old leaven, that you may be a new unleavened batch\" (1 Corinthians 5:7)."),
    fz("firstfruits", "Firstfruits", 1, 16, None, "firstfruits", "Leviticus 23:9-14",
       "The first sheaf of the barley harvest waved before the LORD \"on the day after the Sabbath\" of Passover week (Leviticus 23:11).",
       "law", "Christ rose on that first day of the week, \"the firstfruits of those who have fallen asleep\" (1 Corinthians 15:20).", "1 Corinthians 15:20"),
    fz("weeks", "Weeks (Pentecost)", 3, 6, None, "pentecost", "Leviticus 23:15-21; Deuteronomy 16:9-12",
       "Fifty days counted from Firstfruits, at the end of the wheat harvest, with an offering of new grain; the second pilgrim feast.",
       "pilgrim", "On \"the day of Pentecost\" the Holy Spirit was poured out and three thousand were added to the church (Acts 2:1-41).", "Acts 2:1"),
    fz("trumpets", "Trumpets", 7, 1, None, "trumpets-feast-of", "Leviticus 23:23-25; Numbers 29:1-6",
       "The first of the seventh month, \"a sacred assembly announced by trumpet blasts\" (Leviticus 23:24): the new moon that opened the autumn feasts.",
       "law", "it looks to \"the trumpet of God\" at Christ's return (1 Thessalonians 4:16).", None, True),
    fz("atonement", "Day of Atonement", 7, 10, None, "day-of-atonement", "Leviticus 16; 23:26-32",
       "The tenth of the seventh month, a fast: the high priest entered the Most Holy Place with blood, \"never without blood\" (Hebrews 9:7), to make atonement for the people.",
       "law", "Christ \"entered the Most Holy Place once for all by His own blood, thus securing eternal redemption\" (Hebrews 9:12).", "Hebrews 9:11-12"),
    fz("tabernacles", "Tabernacles (Booths)", 7, 15, 22, "tabernacles-feast-of", "Leviticus 23:33-43; Deuteronomy 16:13-15",
       "Seven days living in booths after the ingathering, remembering the wilderness, and a solemn eighth day; the third pilgrim feast. "
       "On \"the last and greatest day of the feast\" Jesus cried, \"If anyone is thirsty, let him come to Me and drink\" (John 7:37).",
       "pilgrim", "it looks to the day when \"the dwelling place of God is with man\" (Revelation 21:3).", None, True),
    fz("dedication", "Dedication (Hanukkah)", 9, 25, None, "dedication-feast-of-the", "John 10:22",
       "Eight days remembering the cleansing of the temple in 164 BC after Antiochus defiled it (1 Maccabees 4:52-59). Not commanded in the Law; Jesus was in the temple at this feast, \"It was winter\" (John 10:22).",
       "later"),
    fz("purim", "Purim", 12, 14, 15, "purim", "Esther 9:20-32",
       "The fourteenth and fifteenth of Adar, remembering the Jews' deliverance from Haman in the days of Esther (Esther 9:21). Not commanded in the Law.",
       "later"),
]
feasts = {
    "id": "feasts", "kind": "wheel",
    "title": "The feasts of Israel on the year",
    "caption": "The year runs clockwise from the first month, Abib, in the spring (Exodus 12:2). Months began at the new moon, so each falls across two of "
               "ours; a thirteenth month was added in some years to keep Passover in the spring. The outer ring gives the months, the middle ring the "
               "farming year, and the marks the feasts: gold for the three pilgrim feasts (Deuteronomy 16:16) and the Passover that opened the first, "
               "blue for the other feasts of the Law, outlined for the later feasts of Dedication and Purim. Choose a feast to read about it. The New Testament itself ties Passover, Firstfruits, Pentecost and the Day of "
               "Atonement to Christ; links drawn from Trumpets and Tabernacles to His return are interpretation, and are marked so.",
    "months": [{"name": m[0], "later": m[1], "ours": m[2], "ref": m[3], "a": m[4] if has(m[4]) else None} for m in MONTHS],
    "seasons": [{"from": s[0], "to": s[1], "label": s[2], **({"ref": s[3]} if s[3] else {})} for s in SEASONS],
    "shapes": FEASTS,
    "order": [f["k"] for f in FEASTS],
    "also": "Every week the Sabbath, and every month the new moon (Numbers 28:9-15); every seventh year a Sabbath year for the land, and every fiftieth the Jubilee (Leviticus 25).",
    "refs": ["Exodus 23:14-17", "Leviticus 23", "Numbers 28-29", "Deuteronomy 16:1-17"],
    "articles": ["feast", "calendar", "month", "year"],
    "members": ["passover", "firstfruits", "pentecost", "weeks-feast-of", "trumpets-feast-of", "day-of-atonement", "atonement",
                "tabernacles-feast-of", "booths", "dedication-feast-of-the", "purim", "pur-purim", "abib", "nisan", "sivan", "elul",
                "ethanim", "bul", "tebeth", "adar", "new-moon-feast-of", "harvest", "rain"],
}

# ── 9. Daniel's seventy weeks, one bar per reading ──────────────────────────────────────────
# Years BC negative. Each reading: start, the 7, 62 and 1 weeks as it counts them, marks, and a future week where it puts one.
def rd(k, label, who, start, ends, marks, note, future=None, gap_label=None):
    return {"k": k, "label": label, "who": who, "start": start, "ends": ends, "marks": marks, "note": note,
            **({"future": future} if future else {}), **({"gap": gap_label} if gap_label else {})}
weeks = {
    "id": "seventy-weeks", "kind": "weeks",
    "title": "Daniel's seventy weeks: how they have been counted",
    "caption": "Daniel 9:24-27 divides seventy weeks (seventy sevens, most take as 490 years) into seven weeks, sixty-two weeks and one week, "
               "\"until the Messiah, the Prince\" (Daniel 9:25). Each bar is one reading, with the decree it starts from and where it ends. "
               "Years are BC to the left and AD to the right; all dates are about. The first three readings see Christ in the prophecy, as the church "
               "always has; the last is a modern critical reading.",
    "from": -600, "to": 100,
    "readings": [
        rd("ezra", "From Ezra's decree to Christ's ministry and cross", "The oldest line of Protestant reckoning (e.g. Hengstenberg, Pusey)",
           -457, [-408, 27, 34],
           [{"y": -457, "label": "Artaxerxes' decree, his 7th year", "ref": "Ezra 7:7-26"}, {"y": 27, "label": "Jesus baptized and anointed", "ref": "Luke 3:21-23"},
            {"y": 31, "label": "Cut off: the cross, in the middle of the week", "ref": "Daniel 9:26-27"}, {"y": 70, "label": "City and temple destroyed", "ref": "Matthew 24:1-2"}],
           "483 years from 457 BC reach AD 27, when Jesus, \"about thirty years old\", was anointed with the Spirit at His baptism (Luke 3:21-23; Acts 10:38). "
           "In the middle of the last week He was \"cut off\" and made sacrifice and offering needless (Hebrews 10:18); the covenant He confirms with "
           "many is the new covenant. Some date the cross AD 30 or 33 and so place the week a little differently."),
        rd("nehemiah", "From Nehemiah's commission, in lunar years", "Julius Africanus, about AD 220 (kept by Eusebius and Jerome)",
           -444, [-444 + 475 * 49 / 490, -444 + 475 * 483 / 490, 31],
           [{"y": -444, "label": "Artaxerxes' 20th year", "ref": "Nehemiah 2:1-8"}, {"y": 31, "label": "Christ's passion", "ref": "Daniel 9:26"}],
           "Africanus counted from the twentieth year of Artaxerxes, when Nehemiah was sent to rebuild the city (Nehemiah 2:1-8), and reckoned the "
           "490 years as lunar years, about 475 of ours, so that all seventy weeks end at Christ's passion."),
        rd("gap", "To the entry into Jerusalem, with a gap before the last week", "Dispensational: Robert Anderson, The Coming Prince (1881); the Scofield Reference Bible (1909)",
           -445, [-445 + 49 * 360 / 365.24, 32, None],
           [{"y": -445, "label": "Nehemiah 2:1, as Anderson dated it", "ref": "Nehemiah 2:1"}, {"y": 32, "label": "The King enters Jerusalem", "ref": "Luke 19:28-40"},
            {"y": 70, "label": "City and temple destroyed", "ref": "Daniel 9:26"}],
           "Counting years of 360 days, 483 of them from Nehemiah's commission reach the entry into Jerusalem (Anderson: 445 BC to AD 32; others 444 BC to AD 33). "
           "The church age then stands between the sixty-ninth and seventieth weeks; the last week is still to come, seven years in which \"the prince who is to come\" "
           "makes a covenant and breaks it in the middle (Daniel 9:26-27), the great tribulation.",
           future={"label": "The last week, still to come: seven years of tribulation"}, gap_label="The church age"),
        rd("maccabean", "To Antiochus Epiphanes (a modern critical reading)", "Scholars who date Daniel to about 165 BC",
           -587, [-538, -171, -164],
           [{"y": -587, "label": "Jerusalem falls; the word to Jeremiah", "ref": "Jeremiah 25:11-12"}, {"y": -538, "label": "Cyrus, \"His anointed\"", "ref": "Isaiah 45:1"},
            {"y": -171, "label": "The high priest Onias murdered"}, {"y": -167, "label": "Antiochus defiles the temple"}],
           "It takes the anointed one of verse 25 as Cyrus or a high priest, the one \"cut off\" as Onias III (171 BC), and the abomination as Antiochus' altar "
           "in the temple (167 BC). The numbers do not fit: from 538 to 171 BC is 367 years, not 434. It also requires that Daniel was written after the events, "
           "against Jesus, who spoke of \"the abomination of desolation, described by the prophet Daniel\" (Matthew 24:15)."),
    ],
    "aims": "The six things the seventy weeks bring: \"to stop their transgression, to put an end to sin, to make atonement for iniquity, to bring in everlasting "
            "righteousness, to seal up vision and prophecy, and to anoint the Most Holy Place\" (Daniel 9:24).",
    "refs": ["Daniel 9:1-27", "Ezra 7:7-26", "Nehemiah 2:1-8", "Matthew 24:15"],
    "links": [{"label": "The return from exile on the timeline", "href": "timeline/"}],
    "articles": ["seventy-weeks"],
    "members": ["daniel", "daniel-book-of", "artaxerxes", "abomination-of-desolation", "messiah", "antiochus-iv-antiochus-epiphanes", "tribulation"],
}

# ── 10. The camp of Israel (Numbers 2 and 3) ────────────────────────────────────────────────
# A plan, north at the top and east on the right as the tabernacle plan; each camp's depth follows its numbers.
def tribe_a(name):
    s = name.lower()
    for c in (s + "-tribe-of", s + "-the-tribe-of", s):
        if has(c): return c
    return None
CAMPS = [   # side, camp leader, total, set out, ref of total, [(tribe, number, leader, ref)] in drawing order
    ("east", "Judah", 186400, "first", "Numbers 2:9", [("Issachar", 54400, "Nethanel son of Zuar", "Numbers 2:5-6"), ("Judah", 74600, "Nahshon son of Amminadab", "Numbers 2:3-4"), ("Zebulun", 57400, "Eliab son of Helon", "Numbers 2:7-8")]),
    ("south", "Reuben", 151450, "second", "Numbers 2:16", [("Gad", 45650, "Eliasaph son of Deuel", "Numbers 2:14-15"), ("Reuben", 46500, "Elizur son of Shedeur", "Numbers 2:10-11"), ("Simeon", 59300, "Shelumiel son of Zurishaddai", "Numbers 2:12-13")]),
    ("west", "Ephraim", 108100, "third", "Numbers 2:24", [("Manasseh", 32200, "Gamaliel son of Pedahzur", "Numbers 2:20-21"), ("Ephraim", 40500, "Elishama son of Ammihud", "Numbers 2:18-19"), ("Benjamin", 35400, "Abidan son of Gideoni", "Numbers 2:22-23")]),
    ("north", "Dan", 157600, "last", "Numbers 2:31", [("Asher", 41500, "Pagiel son of Ocran", "Numbers 2:27-28"), ("Dan", 62700, "Ahiezer son of Ammishaddai", "Numbers 2:25-26"), ("Naphtali", 53400, "Ahira son of Enan", "Numbers 2:29-30")]),
]
MAXD, CS = 22, []
for side, lead, total, when, tref, tribes in CAMPS:
    depth = round(MAXD * total / 186400, 1)
    vertical = side in ("east", "west")
    span0, span1 = (10, 90) if vertical else (30, 70)
    length, gap = span1 - span0 - 2 * 1.5, 1.5
    pos = span0
    for name, num, leader, ref in tribes:
        L = round(length * num / total, 1)
        if side == "east": x, y, w, h = 74, pos, depth, L
        elif side == "west": x, y, w, h = 26 - depth, pos, depth, L
        elif side == "north": x, y, w, h = pos, 33 - depth, L, depth
        else: x, y, w, h = pos, 67, L, depth
        cx, cy = x + w / 2, y + h / 2
        CS.append({"k": name.lower(), "shape": "rect", "x": round(x, 1), "y": round(y, 1), "w": w, "h": h, "label": name, "a": tribe_a(name),
                   "sub": f"{num:,}", "tone": side, "ref": ref, "label_at": [round(cx, 1), round(cy - 0.4, 1), "middle"],
                   "note": f"{name}: {num:,} men twenty years old or more, able to serve, under {leader} ({ref}). "
                           + (f"It led the camp of {lead}" if name == lead else f"It camped with {lead} in the camp of {lead}")
                           + f", {total:,} in all, on the {side} side, which set out {when} ({tref})."})
        pos += L + gap
LEV = [
    {"k": "tent", "shape": "room", "x": 40, "y": 44, "w": 20, "h": 12, "label": "Tabernacle", "a": "tabernacle", "ref": "Numbers 2:2, 17", "tone": "tent",
     "label_at": [50, 50.6, "middle"], "note": "The Tent of Meeting in its court, in the middle of the camp, every tribe camping around it \"at a distance from it\" (Numbers 2:2). When Israel moved, it travelled in the middle of the march (Numbers 2:17)."},
    {"k": "priests", "shape": "rect", "x": 61, "y": 38, "w": 11, "h": 24, "label": "Priests", "sub": "Moses, Aaron", "a": "aaron", "ref": "Numbers 3:38", "tone": "levi",
     "label_at": [66.5, 49.6, "middle"], "note": "Moses, Aaron and Aaron's sons camped on the east, before the entrance, \"toward the sunrise\", guarding the sanctuary; \"any outsider who approached the sanctuary was to be put to death\" (Numbers 3:38)."},
    {"k": "gershon", "shape": "rect", "x": 28, "y": 38, "w": 11, "h": 24, "label": "Gershon", "sub": "7,500", "a": "gershon", "ref": "Numbers 3:21-26", "tone": "levi",
     "label_at": [33.5, 49.6, "middle"], "note": "The Gershonites, 7,500 males a month old or more, camped on the west, behind the tabernacle, under Eliasaph son of Lael. They carried the tent, its coverings and the curtains (Numbers 3:22-26), and set out with the Merarites after the camp of Judah (Numbers 10:17)."},
    {"k": "kohath", "shape": "rect", "x": 40, "y": 57, "w": 20, "h": 7, "label": "Kohath", "sub": "8,600", "a": "kohathites", "ref": "Numbers 3:27-31", "tone": "levi",
     "label_at": [50, 60.1, "middle"], "note": "The Kohathites, 8,600, camped on the south under Elizaphan son of Uzziel. They carried the ark, the table, the lampstand and the altars (Numbers 3:28-31), and set out after the camp of Reuben, so that the tabernacle was standing before they arrived (Numbers 10:21)."},
    {"k": "merari", "shape": "rect", "x": 40, "y": 36, "w": 20, "h": 7, "label": "Merari", "sub": "6,200", "a": "merarites", "ref": "Numbers 3:33-37", "tone": "levi",
     "label_at": [50, 39.1, "middle"], "note": "The Merarites, 6,200, camped on the north under Zuriel son of Abihail. They carried the frames, crossbars, posts and bases (Numbers 3:34-37), and set out with the Gershonites (Numbers 10:17)."},
]
for x in CS + LEV:
    x["a"] = x["a"] if has(x["a"]) else None
camp = {
    "id": "camp-of-israel", "kind": "plan",
    "title": "The camp of Israel around the tabernacle",
    "caption": "Numbers 2 and 3, seen from above: north at the top and east, toward the sunrise, on the right. The tabernacle stood in the middle with the "
               "Levites around it, and the twelve tribes in four camps of three, \"each man under his standard, with the banners of his family\" (Numbers 2:2). "
               "Each tribe is drawn in proportion to its fighting men, and each camp as deep as its total, so Judah's is the largest. "
               "The numbers give the order of march (Numbers 10:11-28). Choose any part to read about it. Exodus and Numbers give the sides, not the distances, "
               "so the spacing is only a picture.",
    "w": 100, "h": 92, "shapes": LEV + CS,
    "east": "East: toward the sunrise →",
    "texts": [{"x": 84, "y": 7.5, "t": "Camp of Judah: 186,400, set out 1st"}, {"x": 50, "y": 90, "t": "Camp of Reuben: 151,450, set out 2nd"},
              {"x": 16, "y": 7.5, "t": "Camp of Ephraim: 108,100, set out 3rd"}, {"x": 50, "y": 11.8, "t": "Camp of Dan: 157,600, set out last"}],
    "main": [x["k"] for x in LEV + CS],
    "order": ["judah", "issachar", "zebulun", "gershon", "merari", "reuben", "simeon", "gad", "kohath", "ephraim", "manasseh", "benjamin", "dan", "asher", "naphtali"],
    "unnumbered": ["tent", "priests"],
    "refs": ["Numbers 2:1-34", "Numbers 3:14-39", "Numbers 10:11-28"],
    "articles": ["camp", "twelve-tribes-of-israel"],
    "members": ["levites", "gershon", "kohath", "kohathites", "merari", "merarites", "standard", "banner"],
}

# ── 11. The house of Omri and the two Jehorams ──────────────────────────────────────────────
N = []
n("ethbaal", "Ethbaal", 0, 0, "1 Kings 16:31", a="", sub=["king of the", "Sidonians"])
n("omri", "Omri", 1.6, 0, "1 Kings 16:16-28", sub=["king of Israel,", "885–874 BC"])
n("asa", "Asa", 4.6, 0, "1 Kings 15:9-24", sub=["king of Judah,", "911–870 BC"])
n("jezebel", "Jezebel", 0.4, 1, "1 Kings 16:31; 2 Kings 9:30-37", sub=["served Baal;", "killed by Jehu"])
n("ahab", "Ahab", 1.6, 1, "1 Kings 16:29-22:40", sub=["king of Israel,", "874–853 BC"])
n("jehoshaphat", "Jehoshaphat", 4.6, 1, "1 Kings 22:41-50; 2 Chronicles 18:1", sub=["king of Judah,", "872–848 BC"])
n("ahaziah-i", "Ahaziah", 0, 2, "1 Kings 22:51-2 Kings 1:18", a="ahaziah", sub=["king of Israel,", "853–852 BC"])
n("jehoram-i", "Jehoram (Joram)", 1.1, 2, "2 Kings 3:1; 9:24", a="joram", sub=["Israel, 852–841 BC;", "killed by Jehu"])
n("athaliah", "Athaliah", 2.3, 2, "2 Kings 8:18, 26; 11:1-16", sub=["seized Judah's", "throne, 841–835"])
n("jehoram-j", "Jehoram (Joram)", 3.5, 2, "2 Kings 8:16-24", a="jehoram", sub=["king of Judah,", "853–841 BC"])
n("ahaziah-j", "Ahaziah", 3.0, 3, "2 Kings 8:25-29; 9:27", a="ahaziah", sub=["Judah, 841 BC;", "killed by Jehu"])
n("jehosheba", "Jehosheba", 4.2, 3, "2 Kings 11:2; 2 Chronicles 22:11", sub=["hid the boy", "Joash"])
n("jehoiada", "Jehoiada", 5.4, 3, "2 Kings 11:4-21", sub=["the priest"])
n("joash", "Joash", 3.0, 4, "2 Kings 11:2-12:21", sub=["hidden six years;", "king 835–796 BC"])
for x in N:
    x["tone"] = {"ethbaal": "sidon", "jezebel": "sidon", "omri": "omri", "ahab": "omri", "ahaziah-i": "omri", "jehoram-i": "omri",
                 "athaliah": "omri", "jehoiada": None}.get(x["k"], "david")
omri = {
    "id": "house-of-omri", "kind": "tree",
    "title": "The house of Omri, and the two Jehorams",
    "caption": "How Ahab's house married into David's. Jehoshaphat of Judah \"allied himself with Ahab by marriage\" (2 Chronicles 18:1): his son Jehoram "
               "married Ahab's daughter Athaliah (2 Kings 8:18). So both kingdoms had a king Jehoram, also written Joram, at the same time, and each "
               "had a king Ahaziah. Red edges mark the house of Omri, blue the house of David, grey the Sidonian royal house. Jehu killed Joram of Israel, "
               "Ahaziah of Judah and Jezebel (2 Kings 9), Ahab's seventy sons (2 Kings 10:7) and forty-two of Ahaziah's relatives (2 Kings 10:14). "
               "Then Athaliah killed the royal heirs of Judah and reigned six years; only the baby Joash was saved, hidden by his aunt Jehosheba "
               "(2 Kings 11:1-3), and David's line went on through him. Dates follow Thiele, as on the chart of the kings.",
    "unit": [128, 84], "box": [120, 58],
    "nodes": N,
    "families": [{"from": "ethbaal", "to": ["jezebel"]}, {"from": "omri", "to": ["ahab"]}, {"from": "asa", "to": ["jehoshaphat"]},
                 {"from": "ahab", "to": ["ahaziah-i", "jehoram-i", "athaliah"]}, {"from": "jehoshaphat", "to": ["jehoram-j"]},
                 {"from": "jehoram-j", "to": ["ahaziah-j", "jehosheba"]}, {"from": "ahaziah-j", "to": ["joash"]}],
    "marriages": [["jezebel", "ahab"], ["athaliah", "jehoram-j"], ["jehosheba", "jehoiada"]],
    "refs": ["1 Kings 16:23-33", "2 Kings 8:16-29", "2 Kings 9-11", "2 Chronicles 21-22"],
    "links": [{"label": "The kings and prophets chart", "href": "biblepedia/?a=kings-of-israel"}],
    "articles": ["omri", "ahab", "athaliah", "jehoram", "joram"],
}

# ── 12. The judges: the cycle, and the years ────────────────────────────────────────────────
def jg(label, a, tribe, ta, enemy, ea, opp, oref, rest, rref, rkind="rest", note=None):
    return {"label": label, "a": a if has(a) else None, "tribe": tribe, "ta": ta if has(ta) else None, "enemy": enemy, "ea": ea if has(ea) else None,
            "opp": opp, "oref": oref, "rest": rest, "rref": rref, "rkind": rkind, **({"note": note} if note else {})}
judges = {
    "id": "judges", "kind": "cycle",
    "title": "The judges: the cycle, and their years",
    "caption": "Judges 2:11-19 tells the pattern the book then repeats: Israel sins, God gives them to an enemy, they cry out, He raises a judge who saves "
               "them, the land rests, and when the judge dies they turn back, \"even more corrupt than their fathers\" (Judges 2:19). The chart gives the "
               "years the book states: red for years under an enemy, green for the years of rest or of a judge's rule. Laid end to end they come to "
               "about 410 years, more than 1 Kings 6:1 leaves room for once the wilderness, Joshua, Eli, Samuel, Saul and David are counted, so some "
               "judges probably ruled at the same time in different parts of the land: Judges 10:7 puts the Ammonites in the east and the Philistines "
               "in the west in the same years.",
    "steps": [
        {"label": "Sin", "quote": "the Israelites did evil in the sight of the LORD", "ref": "Judges 2:11"},
        {"label": "Servitude", "quote": "He sold them into the hands of their enemies", "ref": "Judges 2:14"},
        {"label": "Supplication", "quote": "the Israelites cried out to the LORD", "ref": "Judges 3:9"},
        {"label": "Salvation", "quote": "the LORD raised up judges, who saved them", "ref": "Judges 2:16"},
        {"label": "Rest", "quote": "the land had rest", "ref": "Judges 3:11"},
    ],
    "worse": {"quote": "when the judge died, the Israelites became even more corrupt", "ref": "Judges 2:19"},
    "bars": [
        jg("Othniel", "othniel", "Judah", "judah-tribe-of", "Cushan-rishathaim of Aram", None, 8, "Judges 3:8", 40, "Judges 3:11"),
        jg("Ehud", "ehud", "Benjamin", "benjamin-the-tribe-of", "Eglon of Moab", "eglon", 18, "Judges 3:14", 80, "Judges 3:30"),
        jg("Shamgar", "shamgar", None, None, "the Philistines", "philistines", None, None, None, None, note="struck down six hundred Philistines with an oxgoad (Judges 3:31)"),
        jg("Deborah and Barak", "deborah", "Ephraim, Naphtali", None, "Jabin of Canaan", "jabin", 20, "Judges 4:3", 40, "Judges 5:31"),
        jg("Gideon", "gideon", "Manasseh", "manasseh", "Midian", "midian", 7, "Judges 6:1", 40, "Judges 8:28"),
        jg("Abimelech", "abimelech", "Manasseh", "manasseh", None, None, None, None, 3, "Judges 9:22", "king",
           note="Gideon's son, who killed his brothers and reigned; not a judge"),
        jg("Tola", "tola", "Issachar", "issachar", None, None, None, None, 23, "Judges 10:2", "judged"),
        jg("Jair", "jair", "Gilead", "gilead", None, None, None, None, 22, "Judges 10:3", "judged"),
        jg("Jephthah", "jephthah", "Gilead", "gilead", "the Ammonites", "ammon", 18, "Judges 10:8", 6, "Judges 12:7", "judged"),
        jg("Ibzan", "ibzan", "Bethlehem", "bethlehem", None, None, None, None, 7, "Judges 12:9", "judged"),
        jg("Elon", "elon", "Zebulun", "zebulun-tribe-of", None, None, None, None, 10, "Judges 12:11", "judged"),
        jg("Abdon", "abdon", "Ephraim", "ephraim", None, None, None, None, 8, "Judges 12:14", "judged"),
        jg("Samson", "samson", "Dan", "dan", "the Philistines", "philistines", 40, "Judges 13:1", 20, "Judges 15:20", "judged",
           note="judged \"in the days of the Philistines\", within their forty years"),
    ],
    "end": {"quote": "In those days there was no king in Israel; everyone did what was right in his own eyes.", "ref": "Judges 21:25"},
    "refs": ["Judges 2:11-19", "Judges 3:7-16:31", "1 Kings 6:1", "1 Samuel 4:18"],
    "links": [{"label": "The judges on the timeline", "href": "timeline/"}],
    "articles": ["judges", "judges-book-of"],
    "members": ["othniel", "ehud", "shamgar", "deborah", "barak", "gideon", "abimelech", "tola", "jair", "jephthah", "ibzan", "elon", "abdon", "samson"],
}

# ── 13. Levi, the priests and the high priests ──────────────────────────────────────────────
N = []
n("levi", "Levi", 3.0, 0, "Genesis 29:34; Exodus 6:16", sub=["Jacob's third son"])
n("gershon", "Gershon", 0.9, 1, "Exodus 6:17; Numbers 3:21-26", sub=["clans of Libni", "and Shimei"])
n("kohath", "Kohath", 3.0, 1, "Exodus 6:18; Numbers 3:27-31", sub=["carried the", "holy things"])
n("merari", "Merari", 5.4, 1, "Exodus 6:19; Numbers 3:33-37", sub=["clans of Mahli", "and Mushi"])
n("jochebed", "Jochebed", 1.0, 2, "Exodus 6:20; Numbers 26:59", sub=["a daughter", "of Levi"])
n("amram", "Amram", 2.1, 2, "Exodus 6:18, 20")
n("izhar", "Izhar", 3.2, 2, "Exodus 6:18, 21")
n("hebron", "Hebron", 4.3, 2, "Exodus 6:18", a="")
n("uzziel", "Uzziel", 5.4, 2, "Exodus 6:18, 22")
n("miriam", "Miriam", 0.2, 3, "Numbers 26:59; Exodus 15:20", sub=["the prophetess"])
n("elisheba", "Elisheba", 1.3, 3, "Exodus 6:23", sub=["sister of Nahshon", "of Judah"])
n("aaron", "Aaron", 2.4, 3, "Exodus 28:1; Numbers 20:28", sub=["the first", "high priest"])
n("moses", "Moses", 3.5, 3, "Exodus 2:1-10; 6:20")
n("korah", "Korah", 4.6, 3, "Exodus 6:21; Numbers 16", sub=["rebelled against", "Moses and Aaron"])
n("nadab", "Nadab", 0.6, 4, "Leviticus 10:1-2", sub=["died before", "the LORD"])
n("abihu", "Abihu", 1.6, 4, "Leviticus 10:1-2", sub=["died before", "the LORD"])
n("eleazar", "Eleazar", 2.7, 4, "Numbers 3:32; 20:28", sub=["high priest", "after Aaron"])
n("ithamar", "Ithamar", 3.8, 4, "Numbers 4:28, 33", sub=["over Gershon", "and Merari"])
n("phinehas", "Phinehas", 2.7, 5, "Numbers 25:11-13", sub=["\"a covenant of", "permanent priesthood\""])
n("eli", "Eli", 3.8, 5, "1 Samuel 1-4; 14:3", sub=["high priest", "at Shiloh"])
n("zadok", "Zadok", 2.7, 6, "1 Chronicles 6:4-8; 1 Kings 2:35", sub=["high priest", "under Solomon"])
n("abiathar", "Abiathar", 3.8, 6, "1 Samuel 22:20; 1 Kings 2:27", sub=["banished by", "Solomon"])
levi = {
    "id": "levi-and-the-priests", "kind": "tree",
    "title": "Levi, the priests and the high priests",
    "caption": "Levi's three sons gave the three clans of Levites who served at the tabernacle (Numbers 3). From Kohath came Amram, the father of Aaron, "
               "Moses and Miriam; Aaron's sons were the priests, and the high priesthood passed from Aaron to Eleazar (Numbers 20:28). Dashed lines "
               "skip generations: Zadok descends from Phinehas (1 Chronicles 6:4-8), and Abiathar from Eli, whose line came from Ithamar "
               "(1 Chronicles 24:3; 1 Samuel 14:3; 22:20). When Solomon banished Abiathar and set Zadok in his place, \"the word that the LORD had "
               "spoken at Shiloh against the house of Eli\" was fulfilled (1 Kings 2:27, 35). The table above gives the high priests named in "
               "Scripture, to Christ.",
    "unit": [118, 82], "box": [110, 58],
    "nodes": N,
    "families": [{"from": "levi", "to": ["gershon", "kohath", "merari"]}, {"from": "kohath", "to": ["amram", "izhar", "hebron", "uzziel"]},
                 {"from": "jochebed", "to": ["miriam", "aaron", "moses"]}, {"from": "izhar", "to": ["korah"]},
                 {"from": "elisheba", "to": ["nadab", "abihu", "eleazar", "ithamar"]}, {"from": "eleazar", "to": ["phinehas"]},
                 {"from": "ithamar", "to": ["eli"], "dashed": True}, {"from": "phinehas", "to": ["zadok"], "dashed": True},
                 {"from": "eli", "to": ["abiathar"], "dashed": True}],
    "marriages": [["jochebed", "amram"], ["elisheba", "aaron"]],
    "table": {
        "caption": "The high priests named in Scripture",
        "head": ["When", "In turn"],
        "rows": [
            {"land": "In the wilderness", "a": None, "steps": [
                {"label": "Aaron", "a": "aaron", "years": "", "ref": "Exodus 28:1"}, {"label": "Eleazar", "a": "eleazar", "years": "", "ref": "Numbers 20:28"},
                {"label": "Phinehas", "a": "phinehas", "years": "", "ref": "Numbers 25:11-13"}]},
            {"land": "Shiloh to David: the line of Ithamar", "a": None, "steps": [
                {"label": "Eli", "a": "eli", "years": "judged forty years", "ref": "1 Samuel 4:18"},
                {"label": "Ahimelech son of Ahitub, killed at Nob", "a": "ahimelech", "years": "", "ref": "1 Samuel 22:9-19"},
                {"label": "Abiathar, beside Zadok under David", "a": "abiathar", "years": "", "ref": "1 Samuel 22:20; 2 Samuel 8:17"}]},
            {"land": "Solomon to the exile: the line of Zadok", "a": None, "steps": [
                {"label": "Zadok", "a": "zadok", "years": "", "ref": "1 Kings 2:35"}, {"label": "Azariah", "a": None, "years": "", "ref": "1 Kings 4:2"},
                {"label": "Jehoiada, who crowned Joash", "a": "jehoiada", "years": "", "ref": "2 Kings 11:4-21"},
                {"label": "Azariah, who withstood Uzziah", "a": None, "years": "", "ref": "2 Chronicles 26:17-20"},
                {"label": "Hilkiah, who found the Book of the Law", "a": "hilkiah", "years": "", "ref": "2 Kings 22:8"},
                {"label": "Seraiah, taken by the Babylonians", "a": "seraiah", "years": "", "ref": "2 Kings 25:18-21"},
                {"label": "Jehozadak, into exile", "a": "jehozadak", "years": "", "ref": "1 Chronicles 6:15"}]},
            {"land": "After the exile", "a": None, "steps": [
                {"label": "Joshua (Jeshua) son of Jehozadak", "a": "jeshua", "years": "", "ref": "Haggai 1:1; Zechariah 3:1"},
                {"label": "Joiakim", "a": None, "years": ""}, {"label": "Eliashib", "a": "eliashib", "years": "", "ref": "Nehemiah 3:1"},
                {"label": "Joiada", "a": None, "years": ""}, {"label": "Jonathan", "a": None, "years": ""},
                {"label": "Jaddua", "a": "jaddua", "years": "", "ref": "Nehemiah 12:10-11"}]},
            {"land": "In the New Testament", "a": None, "steps": [
                {"label": "Annas", "a": "annas", "years": "", "ref": "Luke 3:2; John 18:13"},
                {"label": "Caiaphas, \"high priest that year\"", "a": "caiaphas", "years": "", "ref": "John 11:49-51"},
                {"label": "Ananias, at Paul's trial", "a": None, "years": "", "ref": "Acts 23:2"}]},
            {"land": "For ever", "a": "melchizedek", "steps": [
                {"label": "Jesus the Son of God, \"a great high priest who has passed through the heavens\", \"a priest forever in the order of Melchizedek\"",
                 "a": "high-priest", "years": "", "ref": "Hebrews 4:14; 7:17"}]},
        ]},
    "refs": ["Exodus 6:16-25", "Numbers 3", "1 Chronicles 6:1-15", "Hebrews 7:23-28"],
    "articles": ["levites", "high-priest", "priest", "aaron"],
}
for row in levi["table"]["rows"]:
    row["a"] = row["a"] if has(row["a"]) else None
    for s in row["steps"]:
        if s.get("a") and not has(s["a"]): s["a"] = None

# ── 14. Acts: Jerusalem to the ends of the earth, with Paul's letters ───────────────────────
acts = {
    "id": "acts-and-letters", "kind": "acts",
    "title": "Acts, from Jerusalem to Rome, with Paul's letters",
    "caption": "\"...you will be My witnesses in Jerusalem, and in all Judea and Samaria, and to the ends of the earth\" (Acts 1:8): the book follows that "
               "order. Below, the years of Acts and the letters Paul wrote along the way, each set where he was when he wrote it. Dates are about; "
               "three are fixed by history outside the Bible: Herod Agrippa I died in AD 44 (Acts 12:23), Gallio was proconsul of Achaia about "
               "AD 51-52 (Acts 18:12), and Festus followed Felix about AD 59 (Acts 24:27). The letters after Acts belong to the years after Paul's "
               "release from his first imprisonment, as Eusebius records (Church History 2.22).",
    "rings": [
        {"label": "Jerusalem", "chapters": "Acts 1-7", "events": ["The Spirit at Pentecost (2:1-41)", "The church grows; the apostles before the council", "Stephen stoned (7:54-60)"]},
        {"label": "Judea and Samaria", "chapters": "Acts 8-12", "events": ["The church scattered (8:1)", "Philip in Samaria (8:5)", "Saul turned on the Damascus road (9:3)",
                                                                           "Cornelius and the Gentiles (10:44)", "\"first called Christians at Antioch\" (11:26)"]},
        {"label": "To the ends of the earth", "chapters": "Acts 13-28", "events": ["Barnabas and Saul sent out (13:2-4)", "The council at Jerusalem (15)",
                                                                                   "Three journeys round the Aegean", "Paul taken to Rome (27-28)"]},
    ],
    "from": 30, "to": 68,
    "phases": [   # [from, to, label, ring 0-2, ref]
        [30, 33, "Church in Jerusalem", 0, "Acts 1-7"], [33, 37, "Scattered; Saul turned", 1, "Acts 8-9"], [37, 44, "Cornelius; Antioch", 1, "Acts 10-12"],
        [47, 48.6, "1st journey", 2, "Acts 13-14"], [49, 49.6, "Council", 2, "Acts 15"], [49.7, 52.4, "2nd journey", 2, "Acts 15:36-18:22"],
        [52.6, 57.3, "3rd journey", 2, "Acts 18:23-21:16"], [57.4, 59.4, "Prisoner at Caesarea", 2, "Acts 21:27-26:32"], [59.5, 60.2, "Voyage", 2, "Acts 27-28:15"],
        [60.2, 62.2, "Rome, two years", 2, "Acts 28:16-31"],
    ],
    "after": [[62.3, 67, "After Acts: freed; death in Rome", ""]],
    "fixed": [{"y": 44, "label": "Herod Agrippa I dies", "ref": "Acts 12:23"}, {"y": 51.5, "when": "51-52", "label": "Gallio proconsul", "ref": "Acts 18:12"},
              {"y": 59, "label": "Festus follows Felix", "ref": "Acts 24:27"}, {"y": 64, "label": "Nero's persecution", "ref": None}],
    "letters": [   # [year, label, from where, article, ref, alt]
        [48.7, "Galatians", "from Antioch, if early", "galatians-epistle-to", "Galatians 1:2", "early"],
        [54.5, "Galatians", "from Ephesus, if late", "galatians-epistle-to", "Galatians 1:2", "late"],
        [50.6, "1 Thessalonians", "from Corinth", "thessalonians-first-epistle-to-the", "1 Thessalonians 3:1-6", None],
        [51.2, "2 Thessalonians", "from Corinth", "thessalonians-epistles-to-the", "2 Thessalonians 1:1", None],
        [55.2, "1 Corinthians", "from Ephesus", "corinthians-first-epistle-to-the", "1 Corinthians 16:8", None],
        [56.2, "2 Corinthians", "from Macedonia", "corinthians-second-epistle-to-the", "2 Corinthians 7:5", None],
        [57.0, "Romans", "from Corinth", "romans-epistle-to-the", "Romans 15:25-26; 16:1", None],
        [60.8, "Ephesians, Colossians, Philemon", "from Rome, in chains", "ephesians-epistle-to-the", "Ephesians 6:20; Colossians 4:18; Philemon 1:1", None],
        [61.8, "Philippians", "from Rome", "philippians-epistle-to", "Philippians 1:13", None],
        [63.0, "1 Timothy, Titus", "after release", "pastoral-epistles", "1 Timothy 1:3; Titus 1:5", None],
        [66.0, "2 Timothy", "from Rome, the last", "timothy-second-epistle-to", "2 Timothy 4:6", None],
    ],
    "views": [
        {"title": "Galatians: early or late",
         "text": "If Paul wrote to the churches of southern Galatia he founded on the first journey (Acts 13-14), the letter may come from about AD 48, "
                 "before the council of Acts 15, which would explain why he does not cite its decision; then it is his earliest letter. If he wrote "
                 "to the Galatian people further north, it comes from the third journey, about AD 53-55. Both readings are held by faithful scholars."},
        {"title": "The prison letters",
         "text": "Ephesians, Colossians, Philemon and Philippians were written in chains (Ephesians 6:20; Philippians 1:13). The church has long placed "
                 "them in Rome (Acts 28:30); some place one or more in Caesarea (Acts 24:27) or an imprisonment at Ephesus."},
    ],
    "refs": ["Acts 1:8", "Acts 13:1-3", "Acts 15:1-35", "Acts 28:30-31"],
    "links": [{"label": "Paul's journeys on the time-lapse map", "href": "maps/timelapse/"}],
    "articles": ["acts-of-the-apostles", "paul"],
    "members": ["pentecost", "stephen", "cornelius", "antioch", "galatians-epistle-to", "romans-epistle-to-the", "corinthians-first-epistle-to-the",
                "corinthians-second-epistle-to-the", "ephesians-epistle-to-the", "philippians-epistle-to", "colossians-epistle-to-the",
                "thessalonians-first-epistle-to-the", "thessalonians-epistles-to-the", "timothy-first-epistle-to", "timothy-second-epistle-to",
                "titus-epistle-to", "philemon-epistle-to", "pastoral-epistles"],
}
for L in acts["letters"]:
    L[3] = L[3] if has(L[3]) else None

# ── 15. The twelve apostles in the four lists ───────────────────────────────────────────────
def ap(who, a, cells, note=None):
    return {"who": who, "a": a if has(a) else None, "cells": cells, **({"note": note} if note else {})}
apostles = {
    "id": "twelve-apostles", "kind": "compare",
    "title": "The twelve apostles in the four lists",
    "caption": "The New Testament lists the Twelve four times. Each list falls into three groups of four, and each group always begins with the same man: "
               "Peter, then Philip, then James son of Alphaeus. Within a group the order changes. The number is each man's place in that list, "
               "and the names are as the BSB gives them. Judas Iscariot always comes last; Acts lists eleven, and the lot then fell to Matthias (Acts 1:26).",
    "cols": [{"label": "Matthew", "ref": "Matthew 10:2-4"}, {"label": "Mark", "ref": "Mark 3:16-19"}, {"label": "Luke", "ref": "Luke 6:14-16"}, {"label": "Acts", "ref": "Acts 1:13"}],
    "groups": [
        {"label": "First four, led by Peter", "rows": [
            ap("Peter", "peter", [[1, "Simon, called Peter"], [1, "Simon (whom He named Peter)"], [1, "Simon, whom He named Peter"], [1, "Peter"]], "\"first\" (Matthew 10:2)"),
            ap("Andrew", "andrew", [[2, "Andrew"], [4, "Andrew"], [2, "Andrew"], [4, "Andrew"]], "Peter's brother"),
            ap("James son of Zebedee", "james", [[3, "James son of Zebedee"], [2, "James son of Zebedee"], [3, "James"], [3, "James"]], "the first apostle killed (Acts 12:2)"),
            ap("John", "john-the-apostle", [[4, "John"], [3, "John"], [4, "John"], [2, "John"]], "with James, \"Sons of Thunder\" (Mark 3:17)"),
        ]},
        {"label": "Second four, led by Philip", "rows": [
            ap("Philip", "philip", [[5, "Philip"], [5, "Philip"], [5, "Philip"], [5, "Philip"]]),
            ap("Bartholomew", "bartholomew", [[6, "Bartholomew"], [6, "Bartholomew"], [6, "Bartholomew"], [7, "Bartholomew"]],
               "often taken to be Nathanael, whom Philip brought (John 1:45)"),
            ap("Thomas", "thomas", [[7, "Thomas"], [8, "Thomas"], [8, "Thomas"], [6, "Thomas"]], "called Didymus, the Twin (John 21:2)"),
            ap("Matthew", "matthew", [[8, "Matthew the tax collector"], [7, "Matthew"], [7, "Matthew"], [8, "Matthew"]], "also called Levi (Mark 2:14; Luke 5:27)"),
        ]},
        {"label": "Third four, led by James son of Alphaeus", "rows": [
            ap("James son of Alphaeus", "james-the-less", [[9, "James son of Alphaeus"], [9, "James son of Alphaeus"], [9, "James son of Alphaeus"], [9, "James son of Alphaeus"]]),
            ap("Thaddaeus, or Judas son of James", "thaddaeus", [[10, "Thaddaeus"], [10, "Thaddaeus"], [11, "Judas son of James"], [11, "Judas son of James"]],
               "one man by two names; \"Judas (not Iscariot)\" (John 14:22)"),
            ap("Simon the Zealot", "simon", [[11, "Simon the Zealot"], [11, "Simon the Zealot"], [10, "Simon called the Zealot"], [10, "Simon the Zealot"]]),
            ap("Judas Iscariot", "judas", [[12, "Judas Iscariot, who betrayed Jesus"], [12, "Judas Iscariot, who betrayed Jesus"], [12, "Judas Iscariot, who became a traitor"], [None, "—"]],
               "replaced by Matthias (Acts 1:26)"),
        ]},
    ],
    "refs": ["Matthew 10:2-4", "Mark 3:16-19", "Luke 6:13-16", "Acts 1:13-26"],
    "articles": ["apostles"],
    "members": ["peter", "andrew", "john-the-apostle", "philip", "matthew", "bartholomew", "thomas", "thaddaeus", "james-the-less", "matthias", "nathanael"],
}

# ── 16. The life of Christ by phases and Passovers ──────────────────────────────────────────
def ev(t, ref, a=None):
    return {"t": t, "ref": ref, **({"a": a} if has(a) else {})}
life = {
    "id": "life-of-christ", "kind": "life",
    "title": "The life of Christ, phase by phase",
    "caption": "Jesus' life in eight parts, from His birth to His ascension. The ministry is drawn to scale in months, measured by the feasts John names; "
               "the four rows show which Gospels tell each part. John alone tells the early months in Judea; Matthew, Mark and Luke follow the "
               "ministry in Galilee and the road to Jerusalem. No years are written on the scale, because Christians date it two ways (see below).",
    "months": 31.6,
    "phases": [
        {"label": "Birth and boyhood", "short": "Birth", "when": "about 6–4 BC to AD 8; not to scale", "before": True, "g": [1, 0, 1, 0], "events": [
            ev("Born of the virgin Mary in Bethlehem", "Matthew 1:18-25; Luke 2:1-7", "virgin-birth"),
            ev("Shepherds come; presented in the temple to Simeon and Anna", "Luke 2:8-38", "anna"),
            ev("The Magi; the flight to Egypt; home to Nazareth", "Matthew 2:1-23", "magi"),
            ev("In His Father's house at twelve", "Luke 2:41-52")]},
        {"label": "Beginnings", "short": "Beginnings", "from": 0, "to": 6, "when": "the months before the first Passover", "g": [1, 1, 1, 1], "events": [
            ev("John the Baptist preaches in the wilderness", "Matthew 3:1-12; Mark 1:2-8; Luke 3:1-18", "john-the-baptist"),
            ev("Baptized in the Jordan", "Matthew 3:13-17; Mark 1:9-11; Luke 3:21-22", "baptism"),
            ev("Tempted forty days in the wilderness", "Matthew 4:1-11; Mark 1:12-13; Luke 4:1-13", "temptation-of-christ"),
            ev("The first disciples: Andrew, Peter, Philip, Nathanael", "John 1:35-51", "apostles"),
            ev("Water made wine at Cana", "John 2:1-11", "cana")]},
        {"label": "Early ministry in Judea", "short": "Judea", "from": 6, "to": 13, "when": "from the first Passover, about eight months", "g": [0, 0, 0, 1], "events": [
            ev("The temple cleansed at the first Passover", "John 2:13-22", "temple"),
            ev("Nicodemus comes by night", "John 3:1-21", "nicodemus"),
            ev("John the Baptist points to Him: \"He must increase; I must decrease.\"", "John 3:22-36", "john-the-baptist"),
            ev("The woman at the well in Samaria", "John 4:1-42", "sychar"),
            ev("John is put in prison; Jesus goes to Galilee", "Matthew 4:12; Mark 1:14")]},
        {"label": "Ministry in Galilee", "short": "Galilee", "from": 13, "to": 19, "when": "to just after the second Passover", "g": [1, 1, 1, 1], "events": [
            ev("Rejected at Nazareth; makes His home in Capernaum", "Luke 4:16-31; Matthew 4:13", "capernaum"),
            ev("Calls the fishermen, and Matthew the tax collector", "Mark 1:16-20; 2:13-17"),
            ev("Heals a man at the pool of Bethesda, at \"a feast of the Jews\" in Jerusalem", "John 5:1-15", "bethesda"),
            ev("Chooses the Twelve; the Sermon on the Mount", "Luke 6:12-16; Matthew 5-7", "sermon-on-the-mount"),
            ev("Parables by the sea; the storm stilled", "Matthew 13; Mark 4", "parables"),
            ev("Sends out the Twelve; John the Baptist beheaded", "Mark 6:7-29"),
            ev("Feeds the five thousand near the second Passover; walks on the water", "John 6:1-21; Mark 6:30-52", "miracles"),
            ev("\"I am the bread of life\"; many turn back", "John 6:22-71")]},
        {"label": "Withdrawals, and the road to the cross", "short": "Withdrawals", "from": 19, "to": 24, "when": "summer, before the Feast of Tabernacles", "g": [1, 1, 1, 0], "events": [
            ev("To Tyre and Sidon: the Canaanite woman", "Matthew 15:21-28; Mark 7:24-30", "tyre"),
            ev("Feeds the four thousand", "Matthew 15:32-39; Mark 8:1-10"),
            ev("Peter's confession at Caesarea Philippi", "Matthew 16:13-20; Mark 8:27-30; Luke 9:18-21", "caesarea-philippi"),
            ev("First tells of His death and rising", "Matthew 16:21; Mark 8:31; Luke 9:22"),
            ev("The Transfiguration", "Matthew 17:1-8; Mark 9:2-8; Luke 9:28-36", "transfiguration")]},
        {"label": "Later ministry in Judea and Perea", "short": "Judea and Perea", "from": 24, "to": 30, "when": "from Tabernacles to the last Passover", "g": [1, 1, 1, 1], "events": [
            ev("At the Feast of Tabernacles in Jerusalem", "John 7:2-52", "tabernacles-feast-of"),
            ev("Sets out resolutely for Jerusalem; sends out the seventy-two", "Luke 9:51; 10:1-24"),
            ev("The good Samaritan; Mary and Martha", "Luke 10:25-42", "bethany"),
            ev("The man born blind; the good shepherd", "John 9:1-10:21"),
            ev("At the Feast of Dedication: \"I and the Father are one.\"", "John 10:22-39", "dedication-feast-of-the"),
            ev("Across the Jordan, in Perea", "John 10:40-42; Matthew 19:1; Mark 10:1", "perea"),
            ev("Parables of the lost sheep, the lost son, the rich man and Lazarus", "Luke 15-16", "parables"),
            ev("Raises Lazarus at Bethany", "John 11:1-44", "lazarus"),
            ev("Blesses the children; the rich young ruler; Zacchaeus at Jericho", "Mark 10:13-31; Luke 19:1-10", "zacchaeus")]},
        {"label": "Passion week", "short": "Passion", "from": 30, "to": 30.25, "when": "the last Passover; drawn day by day in its own diagram", "g": [1, 1, 1, 1],
         "more": {"label": "Passion week, day by day", "a": "passion"}, "events": [
            ev("Anointed at Bethany; enters Jerusalem", "John 12:1-19"),
            ev("The Last Supper, Gethsemane and the trials", "Matthew 26:17-27:26", "gethsemane"),
            ev("Crucified on the Friday", "John 19:16-42", "crucifixion"),
            ev("Risen on the first day of the week", "Matthew 28:1-10; Mark 16:1-8; Luke 24:1-12; John 20:1-18", "resurrection")]},
        {"label": "The forty days", "short": "Forty days", "from": 30.25, "to": 31.6, "when": "\"over a span of forty days\" (Acts 1:3)", "g": [1, 0.5, 1, 1],
         "gnote": "Mark's appearances (Mark 16:9-20) are missing from some early manuscripts.", "events": [
            ev("Appears to Mary Magdalene, to two on the road to Emmaus, and to the disciples", "John 20:11-29; Luke 24:13-49", "emmaus"),
            ev("By the Sea of Galilee: Peter restored", "John 21", "galilee-sea-of"),
            ev("The Great Commission", "Matthew 28:16-20"),
            ev("Seen by more than five hundred at once", "1 Corinthians 15:6"),
            ev("Taken up into heaven from the Mount of Olives", "Luke 24:50-53; Acts 1:3-12", "ascension")]},
    ],
    "feasts": [   # month on the scale, label, ref, kind: p = a Passover, f = another feast, m = a feast that may be a Passover
        [6, "Passover", "John 2:13", "p"], [14.5, "\"a feast\"", "John 5:1", "m"], [18, "Passover", "John 6:4", "p"],
        [24, "Tabernacles", "John 7:2", "f"], [27, "Dedication", "John 10:22", "f"], [30, "Passover", "John 11:55", "p"]],
    "views": [
        {"title": "How long was the ministry?",
         "text": "John names three Passovers (John 2:13; 6:4; 11:55), so the ministry lasted at least two years and some months, as drawn here. If the "
                 "unnamed \"feast of the Jews\" of John 5:1 was also a Passover, it lasted about three and a half years, the view of most older harmonies; "
                 "Eusebius counted almost four years (Church History 1.10). The order of events is the same either way: only the ministry in Galilee "
                 "grows by a year."},
        {"title": "Which years?",
         "text": "Jesus was born before Herod the Great died in 4 BC (Matthew 2:1, 19), so about 6–4 BC. John began to preach in the fifteenth year of "
                 "Tiberius (Luke 3:1), AD 28–29, or AD 26–27 if counted from when Tiberius began to share the rule, and Jesus was \"about thirty years "
                 "old\" (Luke 3:23). At the first Passover the temple \"took forty-six years to build\" (John 2:20); Herod began it about 20–19 BC, which "
                 "points to AD 27–28. A Friday crucifixion at Passover fits AD 30 (7 April) or AD 33 (3 April). Both are held."},
    ],
    "refs": ["Luke 1:1-4", "John 20:30-31", "Acts 1:1-3", "Acts 10:37-41"],
    "links": [{"label": "The Gospels on the timeline", "href": "timeline/?era=gospels"}],
    "articles": ["jesus-christ", "gospels"],
}
life["members"] = sorted({e["a"] for p in life["phases"] for e in p["events"] if e.get("a")} | {"passion"})
for p in life["phases"]:
    if p.get("more") and not has(p["more"]["a"]): p.pop("more")

# ── 17. The house of David ──────────────────────────────────────────────────────────────────
N = []
n("boaz", "Boaz", 3.6, 0, "Ruth 4:13-22; Matthew 1:5", sub=["of Bethlehem;", "line of Perez"])
n("ruth", "Ruth", 4.75, 0, "Ruth 1:4; 4:13", sub=["the Moabite woman"])
n("obed", "Obed", 4.2, 1, "Ruth 4:17, 21")
n("jesse", "Jesse", 4.2, 2, "1 Samuel 16:1; 17:12", sub=["of Bethlehem,", "eight sons"])
n("eliab", "Eliab", 0, 3, "1 Samuel 16:6; 17:13", sub=["firstborn"])
n("abinadab", "Abinadab", 1.0, 3, "1 Samuel 16:8; 1 Chronicles 2:13", sub=["second"])
n("shammah", "Shammah", 2.0, 3, "1 Samuel 16:9; 1 Chronicles 2:13", sub=["third; Shimea", "in Chronicles"])
n("three-more", "Three more", 3.0, 3, "1 Chronicles 2:14-15", a="", sub=["Nethanel, Raddai,", "Ozem"])
n("david", "David", 4.2, 3, "1 Samuel 16:11-13; 2 Samuel 5:4-5", sub=["youngest son;", "king 40 years"])
n("zeruiah", "Zeruiah", 5.25, 3, "1 Chronicles 2:16", sub=["mother of Joab,", "Abishai, Asahel"])
n("abigail-sister", "Abigail", 6.3, 3, "1 Chronicles 2:16-17", a="abigail", sub=["David's sister,", "mother of Amasa"])
n("saul", "Saul", 9.2, 3, "1 Samuel 9:1-2; 14:49", sub=["the first king"])
n("ahinoam", "Ahinoam", 1.4, 4, "2 Samuel 3:2", sub=["of Jezreel"])
n("abigail", "Abigail", 2.45, 4, "1 Samuel 25:39-42; 2 Samuel 3:3", sub=["widow of Nabal", "of Carmel"])
n("maacah", "Maacah", 4.0, 4, "2 Samuel 3:3", sub=["daughter of Talmai,", "king of Geshur"])
n("haggith", "Haggith", 5.5, 4, "2 Samuel 3:4")
n("bathsheba", "Bathsheba", 7.05, 4, "2 Samuel 11:3; 12:24; 1 Chronicles 3:5", a="bath-sheba", sub=["Uriah's wife"])
n("michal", "Michal", 8.65, 4, "1 Samuel 18:27; 2 Samuel 6:23", sub=["Saul's daughter;", "no children"])
n("jonathan", "Jonathan", 9.75, 4, "1 Samuel 14:49; 18:1-4; 20", sub=["David's friend"])
n("amnon", "Amnon", 1.4, 5, "2 Samuel 3:2; 13", sub=["firstborn"])
n("chileab", "Chileab", 2.45, 5, "2 Samuel 3:3; 1 Chronicles 3:1", sub=["Daniel in", "Chronicles"])
n("absalom", "Absalom", 3.5, 5, "2 Samuel 3:3; 15-18", sub=["rebelled"])
n("tamar", "Tamar", 4.5, 5, "2 Samuel 13:1; 1 Chronicles 3:9", sub=["their sister"])
n("adonijah", "Adonijah", 5.5, 5, "2 Samuel 3:4; 1 Kings 1", sub=["sought the", "throne"])
n("nathan-son", "Nathan", 6.55, 5, "1 Chronicles 3:5; Luke 3:31", a="", sub=["Luke's line", "to Jesus"])
n("solomon", "Solomon", 7.6, 5, "1 Chronicles 3:5; 1 Kings 1:39; Matthew 1:6", sub=["king; Matthew's", "line to Jesus"])
n("mephibosheth", "Mephibosheth", 9.75, 5, "2 Samuel 4:4; 9", sub=["lame; ate at", "David's table"])
n("rehoboam", "Rehoboam", 7.6, 6, "1 Kings 11:43; 1 Chronicles 3:10-14", sub=["and the kings", "of Judah"])
n("jeconiah", "Jeconiah", 7.6, 7, "1 Chronicles 3:16-17; 2 Kings 24:12-15", a="jehoiachin", sub=["taken captive", "to Babylon"])
n("zerubbabel", "Zerubbabel", 7.6, 8, "Ezra 3:2; Haggai 1:1; Matthew 1:12", sub=["led the return", "from exile"])
for x in N:
    if x["k"] in ("david", "solomon", "rehoboam", "jeconiah", "zerubbabel"): x["tone"] = "david"
    if x["k"] in ("saul", "michal", "jonathan", "mephibosheth"): x["tone"] = "saul"
david = {
    "id": "house-of-david", "kind": "tree",
    "title": "The house of David",
    "caption": "David's family from Boaz and Ruth to Zerubbabel, who led the return from exile. Jesse had eight sons (1 Samuel 17:12); Chronicles names seven, "
               "with David the seventh, and two sisters (1 Chronicles 2:13-16). Coloured lines join husband and wife; blue borders mark the royal line, gold Saul's house. Six sons were born to David in "
               "Hebron, by six wives; the two not drawn are Shephatiah, son of Abital, and Ithream, son of Eglah (2 Samuel 3:4-5). Four sons were born "
               "to him by Bathsheba in Jerusalem, Solomon and Nathan among them, and nine more by other wives (1 Chronicles 3:5-9). Dashed lines skip "
               "generations: Solomon's line ran through the kings of Judah to Jeconiah (1 Chronicles 3:10-17), and Matthew names Shealtiel as "
               "Zerubbabel's father (Matthew 1:12), where Chronicles names Shealtiel's brother Pedaiah (1 Chronicles 3:19). Saul's house is joined to "
               "David's through Michal, and through Jonathan's son, to whom David showed kindness \"for the sake of Jonathan\" (2 Samuel 9:1).",
    "unit": [104, 84], "box": [98, 58],
    "nodes": N,
    "families": [{"from": "boaz", "to": ["obed"]}, {"from": "obed", "to": ["jesse"]},
                 {"from": "jesse", "to": ["eliab", "abinadab", "shammah", "three-more", "david", "zeruiah", "abigail-sister"]},
                 {"from": "saul", "to": ["michal", "jonathan"]}, {"from": "jonathan", "to": ["mephibosheth"]},
                 {"from": "ahinoam", "to": ["amnon"]}, {"from": "abigail", "to": ["chileab"]}, {"from": "maacah", "to": ["absalom", "tamar"]},
                 {"from": "haggith", "to": ["adonijah"]}, {"from": "bathsheba", "to": ["nathan-son", "solomon"]},
                 {"from": "solomon", "to": ["rehoboam"]}, {"from": "rehoboam", "to": ["jeconiah"], "dashed": True},
                 {"from": "jeconiah", "to": ["zerubbabel"], "dashed": True}],
    "marriages": [["boaz", "ruth"], ["david", "ahinoam"], ["david", "abigail"], ["david", "maacah"], ["david", "haggith"], ["david", "bathsheba"], ["david", "michal"]],
    "refs": ["Ruth 4:13-22", "1 Chronicles 2:10-17", "1 Chronicles 3:1-19", "2 Samuel 7:12-16"],
    "links": [{"label": "The genealogy of Jesus in Matthew and Luke", "href": "biblepedia/?a=genealogy-of-jesus-christ"}],
    "articles": ["david", "jesse"],
}

# ── 18. Solomon's temple ────────────────────────────────────────────────────────────────────
# Plan in cubits, north at the top, east (the entrance) on the right. House 60 x 20, portico 10 deep (1 Kings 6:2-3).
def sp(k, shape, label, ref, note, a=None, at=None, **geo):
    d = {"k": k, "shape": shape, "label": label, "ref": ref, "note": note, "a": a if has(a) else None, **geo}
    if at: d["label_at"] = at
    return d
S = [
    sp("court", "court", "Inner court", "1 Kings 6:36; 2 Chronicles 4:9",
       "Solomon built the inner courtyard \"with three rows of dressed stone and one row of trimmed cedar beams\" (1 Kings 6:36); Chronicles names "
       "the courtyard of the priests and the large court (2 Chronicles 4:9). Scripture gives no measurements for them: the court drawn here is only a frame.",
       a="court", x=0, y=0, w=118, h=62),
    sp("altar", "rect", "Bronze altar", "2 Chronicles 4:1; 1 Kings 8:64",
       "A bronze altar twenty cubits long, twenty wide and ten high (2 Chronicles 4:1), four times the tabernacle's altar in length and in breadth. At "
       "the dedication even this was too small for all the offerings, and Solomon consecrated the middle of the courtyard as well (1 Kings 8:64).",
       a="altar", at=[104, 31.8, "middle"], x=94, y=21, w=20, h=20),
    sp("sea", "circle", "The Sea", "1 Kings 7:23-26, 39",
       "A great round basin of cast bronze, ten cubits across and five high, standing on twelve bronze oxen, three facing each way (1 Kings 7:23-25). "
       "It held two thousand baths (1 Kings 7:26; Chronicles gives three thousand, 2 Chronicles 4:5), and the priests used it for washing "
       "(2 Chronicles 4:6). It stood on the south side, at the southeast corner of the house (1 Kings 7:39).",
       a="sea-the-molten", at=[82, 60.4, "middle"], x=82, y=52, r=5),
    sp("stands", "many", "Ten stands and basins", "1 Kings 7:27-39; 2 Chronicles 4:6",
       "Ten bronze stands on wheels, each four cubits square and three high, worked with lions, oxen and cherubim, each carrying a basin of forty "
       "baths; five stood on the south side of the house and five on the north (1 Kings 7:27-39). In them the parts of the burnt offerings were "
       "rinsed (2 Chronicles 4:6). Where along the sides they stood is not told.",
       at=[42, 56.8, "middle"], size=4, pts=[[x, y] for y in (9, 49) for x in (22, 32, 42, 52, 62)]),
    sp("jachin", "circle", "Jachin", "1 Kings 7:15-22",
       "The pillar on the south, of cast bronze, eighteen cubits high and twelve around, with a capital five cubits high worked with lilies, network "
       "and pomegranates (1 Kings 7:15-21). Chronicles gives the two together as thirty-five cubits (2 Chronicles 3:15). Jachin probably means "
       "\"he establishes\". The Babylonians broke both pillars up and carried the bronze away (2 Kings 25:13).",
       a="jachin-and-boaz", at=[87, 42.4, "middle"], x=87, y=37, r=1.9),
    sp("boaz", "circle", "Boaz", "1 Kings 7:21; 2 Chronicles 3:17",
       "The pillar on the north, the twin of Jachin (1 Kings 7:21). Boaz probably means \"in him is strength\". Both were cast by Huram, a craftsman "
       "in bronze from Tyre, whose mother was of the tribe of Naphtali (1 Kings 7:13-15).",
       a="jachin-and-boaz", at=[87, 21.6, "middle"], x=87, y=25, r=1.9),
    sp("portico", "room", "Portico", "1 Kings 6:3; 2 Chronicles 3:4",
       "The porch at the front, twenty cubits across the width of the house and ten deep (1 Kings 6:3). Chronicles gives its height as twenty "
       "cubits, and says it was overlaid inside with pure gold (2 Chronicles 3:4).",
       at=[79, 31.5, "middle"], x=74, y=21, w=10, h=20),
    sp("hall", "room", "Main hall", "1 Kings 6:2, 15-18",
       "The main hall, the Holy Place: forty cubits long, twenty wide and thirty high (1 Kings 6:2, 17). Its walls were lined with cedar carved with "
       "gourds and open flowers and overlaid with gold: \"Everything was cedar; not a stone could be seen\" (1 Kings 6:18, 21-22). Narrow windows "
       "were set high in the walls (6:4), and its doors were of cypress, each with two folding panels (6:34).",
       a="holy-place", at=[58, 31.6, "middle"], x=34, y=21, w=40, h=20),
    sp("lamps", "many", "Ten lampstands", "1 Kings 7:49; 2 Chronicles 4:7",
       "Ten lampstands of pure gold, \"five on the right side and five on the left\", in front of the inner sanctuary (1 Kings 7:49; 2 Chronicles 4:7). "
       "The tabernacle had one. Where they stood along the walls is not told; they are drawn evenly.",
       a="lampstand", at=[54, 27.4, "middle"], dot=0.8, pts=[[x, y] for y in (24, 38) for x in (40, 47, 54, 61, 68)]),
    sp("tables", "many", "Ten tables", "2 Chronicles 4:8; 1 Kings 7:48",
       "Ten tables, five on the south side and five on the north (2 Chronicles 4:8), and \"the golden table on which was placed the Bread of the "
       "Presence\" (1 Kings 7:48).",
       a="shewbread", at=[54, 36.4, "middle"], size=1.4, pts=[[x, y] for y in (23.3, 37.3) for x in (43.5, 50.5, 57.5, 64.5, 71)]),
    sp("incense", "rect", "Golden altar", "1 Kings 6:20-22; 7:48",
       "The golden altar (1 Kings 7:48), of cedar overlaid with gold, the \"altar that belonged to the inner sanctuary\" (1 Kings 6:20-22), where "
       "incense was burned before the LORD. Its size is not given.",
       a="incense", at=[38.6, 31.6, "start"], x=35.6, y=30, w=2, h=2),
    sp("doors", "veil", "Doors and veil", "1 Kings 6:21, 31-32; 2 Chronicles 3:14",
       "Double doors of olive wood carved with cherubim, palm trees and open flowers and overlaid with gold (1 Kings 6:31-32), with gold chains across "
       "the front of the inner sanctuary (6:21). Chronicles adds the veil \"of blue, purple, and crimson yarn and fine linen, with cherubim woven into "
       "it\" (2 Chronicles 3:14). At Jesus' death the veil of the temple of His day \"was torn in two from top to bottom\" (Matthew 27:51).",
       a="veil", at=[34, 19.2, "middle"], x=34, y=21, w=0, h=20),
    sp("inner", "room", "Most Holy Place", "1 Kings 6:16-20; 2 Chronicles 3:8",
       "The inner sanctuary, the Most Holy Place: a cube of twenty cubits (1 Kings 6:20), overlaid with pure gold, made to hold the ark of the "
       "covenant (6:19). The house was thirty cubits high, so ten cubits lay above it; Scripture does not say what filled them.",
       a="holy-of-holies", at=[20.5, 23.6, "middle"], x=14, y=21, w=20, h=20),
    sp("cherubim", "wings", "Cherubim", "1 Kings 6:23-28; 2 Chronicles 3:10-13",
       "Two cherubim of olive wood overlaid with gold, each ten cubits high, with wings of five cubits: the outer wings touched the walls and the "
       "inner wings touched in the middle of the room (1 Kings 6:23-28). They stood facing the main room (2 Chronicles 3:13).",
       a="cherubim", at=[21.5, 39.6, "middle"], x=27.8, y=21, h=20, rx=1.2),
    sp("ark", "rect", "The ark", "1 Kings 8:6-11",
       "The ark of the covenant was brought into the inner sanctuary \"beneath the wings of the cherubim\" (1 Kings 8:6-7). Nothing was in it but the "
       "two stone tablets Moses had placed there at Horeb (8:9). When the priests came out, the cloud filled the house, \"for the glory of the LORD "
       "filled the house of the LORD\" (8:10-11).",
       a="ark", at=[24.2, 31.6, "end"], x=24.6, y=30.25, w=2.5, h=1.5),
    sp("side", "band", "Side rooms", "1 Kings 6:5-10",
       "Rooms built against the walls on three sides, in three floors each five cubits high; the bottom floor was five cubits wide, the middle six "
       "and the top seven, resting on ledges so that nothing was set into the temple's walls (1 Kings 6:5-6, 10). The entrance was on the south "
       "side, with a stairway up to the floors above (6:8).",
       a="chamber", at=[54, 44.6, "middle"], x=9, y=16, w=65, h=30, t=5),
]
temple = {
    "id": "solomons-temple", "kind": "plan",
    "title": "Solomon's temple",
    "caption": "Solomon's temple seen from above, with north at the top, and below it from the south, both to scale in cubits. The cubit was probably "
               "the longer \"old standard\" (2 Chronicles 3:3), about 20 inches or 52 cm, which makes the house about 100 feet long. Its rooms "
               "doubled the tabernacle's: the main hall was 40 cubits by 20 against the tent's 20 by 10, and the Most Holy Place a cube of 20 "
               "against 10. Scripture gives the sizes of the house and its furnishings, not the size of the court or where everything stood; "
               "the spacing follows the usual reconstruction. Choose any part to read about it.",
    "w": 118, "h": 62, "shapes": S, "east": "East: the entrance →",
    "inset": {"x": 9, "y": 16, "w": 75, "h": 30, "scale": 10, "label": "The house, drawn larger",
              "keys": ["side", "portico", "hall", "inner", "lamps", "tables", "incense", "doors", "cherubim", "ark"]},
    "main": ["court", "side", "portico", "hall", "inner", "altar", "sea", "stands", "jachin", "boaz"],
    "order": ["altar", "sea", "stands", "jachin", "boaz", "portico", "hall", "lamps", "tables", "incense", "doors", "inner", "cherubim", "ark"],
    "unnumbered": ["court", "side"],
    "elevation": {
        "label": "From the south, to the same scale",
        "h": 32,
        "parts": [   # x, width, bottom, height in cubits; cls; label and where to write it
            {"x": 14, "w": 60, "y": 0, "h": 30, "cls": "house", "label": "House, 30 cubits high", "lx": 44, "ly": 26.5},
            {"x": 14, "w": 20, "y": 0, "h": 20, "cls": "inner", "label": "Most Holy Place, 20", "lx": 24, "ly": 17.5},
            {"x": 74, "w": 10, "y": 0, "h": 20, "cls": "porch", "label": "Portico, 20", "lx": 79, "ly": 11},
            {"x": 9, "w": 65, "y": 0, "h": 5, "cls": "side", "label": "", "lx": 0, "ly": 0},
            {"x": 9, "w": 65, "y": 5, "h": 5, "cls": "side", "label": "Side rooms: three floors of 5", "lx": 44, "ly": 6.6},
            {"x": 9, "w": 65, "y": 10, "h": 5, "cls": "side", "label": "", "lx": 0, "ly": 0},
            {"x": 86.1, "w": 1.8, "y": 0, "h": 18, "cls": "pillar", "label": "", "lx": 0, "ly": 0},
            {"x": 85.6, "w": 2.8, "y": 18, "h": 5, "cls": "capital", "label": "Pillar 18 + capital 5", "lx": 87, "ly": 24.5},
            {"x": 94, "w": 20, "y": 0, "h": 10, "cls": "altar", "label": "Altar, 10", "lx": 104, "ly": 4.2},
        ],
        "windows": [[x, 22] for x in range(18, 74, 6)],
        "person": 91,
        "ref": "1 Kings 6:2-10; 7:15-16; 2 Chronicles 3:4; 4:1",
    },
    "refs": ["1 Kings 6-8", "2 Chronicles 3-5", "1 Kings 8:27-30", "John 2:19-21"],
    "articles": ["temple-solomons", "temple", "jachin-and-boaz", "sea-the-molten"],
}

# ── 19. Noah's ark, to scale ────────────────────────────────────────────────────────────────
# Sizes at the common cubit of 18 inches; ship and field lengths are the usual published figures.
noahs_ark = {
    "id": "noahs-ark", "kind": "ark",
    "title": "Noah's ark, to scale",
    "caption": "\"The ark is to be 300 cubits long, 50 cubits wide, and 30 cubits high\" (Genesis 6:15). At the common cubit of about 18 inches that is "
               "about 450 feet long, 75 wide and 45 high (137 by 23 by 14 metres). Its length is six times its breadth, within the range of modern "
               "ocean-going cargo ships. Genesis gives only the measurements, not the shape; the ark is drawn as a box, as its Hebrew name, the word "
               "used also for Moses' basket, suggests.",
    "compare": [   # label, length in metres, how it is drawn, note, article
        ["Santa María, Columbus's ship (1492)", 18, "sail", "about 58 ft", None],
        ["Mayflower (1620)", 30, "sail", "about 100 ft", None],
        ["The tabernacle's court", 46, "court", "100 cubits, about 150 ft", "tabernacle"],
        ["Boeing 747 airliner", 71, "plane", "232 ft", None],
        ["American football field, with end zones", 110, "field", "360 ft", None],
        ["Noah's ark", 137, "ark", "300 cubits, about 450 ft", None],
        ["Titanic (1912)", 269, "ship", "883 ft", None],
        ["Largest container ships (2020s)", 400, "ship", "about 1,312 ft", None],
    ],
    "facts": [
        {"big": "300 × 50 × 30", "small": "cubits: about 450 × 75 × 45 feet", "ref": "Genesis 6:15"},
        {"big": "3 decks", "small": "about 101,000 square feet of floor, some 1¾ American football fields", "ref": "Genesis 6:16"},
        {"big": "1.5 million", "small": "cubic feet inside (43,000 m³), the volume of about 17 Olympic swimming pools", "ref": "Genesis 6:15"},
        {"big": "8 people", "small": "Noah, his wife, his three sons and their wives", "ref": "Genesis 7:13; 1 Peter 3:20"},
        {"big": "1 year, 10 days", "small": "aboard, by the dates Genesis gives", "ref": "Genesis 7:11; 8:14"},
    ],
    "year": [   # day of the flood year (30-day months), label, date in Noah's life, ref, label row
        [0, "Noah enters; the deep bursts open", "600th year, month 2, day 17", "Genesis 7:11-13", 0],
        [40, "The rain ends", "after 40 days", "Genesis 7:12", 1],
        [150, "The ark rests on the mountains of Ararat", "month 7, day 17", "Genesis 8:3-4", 2],
        [224, "The mountaintops are seen", "month 10, day 1", "Genesis 8:5", 0],
        [264, "The raven, then the dove", "40 days later", "Genesis 8:6-12", 1],
        [313, "The covering is removed", "601st year, month 1, day 1", "Genesis 8:13", 2],
        [370, "The earth is dry: \"Come out of the ark\"", "month 2, day 27", "Genesis 8:14-16", 3],
    ],
    "views": [
        {"title": "Which cubit?",
         "text": "Genesis does not say. The common cubit, from elbow to fingertip, was about 18 inches (45 cm), and the figures here use it. A longer "
                 "cubit of about 20.4 inches (52 cm) was also in use (compare 2 Chronicles 3:3); on it the ark was about 510 feet long."},
        {"title": "Room for the animals",
         "text": "God told Noah to bring two of every kind of bird, animal and crawling creature (Genesis 6:20), and seven pairs of every kind of clean "
                 "animal and of the birds (7:2-3), with food for them all (6:21). A kind is a wider group than a modern species. Taking it at about "
                 "the level of the genus, John Woodmorappe (Noah's Ark: A Feasibility Study, 1996) reckoned about 16,000 animals, most of them small, "
                 "and found the space and their care workable."},
    ],
    "refs": ["Genesis 6:13-22", "Genesis 7-8", "Hebrews 11:7", "1 Peter 3:20-21"],
    "articles": ["ark", "noah", "flood", "deluge"],
    "first_on": ["ark"],   # the ark article begins with Noah's ark, before the ark of the covenant
    "members": ["cubit", "gopher", "ararat", "raven", "dove", "pitch", "sons-of-noah", "shem", "ham", "japheth"],
}
noahs_ark["members"] = [a for a in noahs_ark["members"] if has(a)]
for c in noahs_ark["compare"]:
    c[4] = c[4] if has(c[4]) else None

# ── 20. The twelve tribes in six lists ──────────────────────────────────────────────────────
def tb(who, a, cells, note=None):
    return {"who": who, "a": a if has(a) else None, "cells": cells, **({"note": note} if note else {})}
X = [None, "—"]
tribes = {
    "id": "twelve-tribes", "kind": "compare", "rowhead": "Son of Jacob",
    "title": "The twelve tribes in six lists",
    "caption": "Scripture lists the tribes of Israel many times, and never quite the same way. The number is each tribe's place in that list; a dash "
               "means the tribe is not named there. Jacob had twelve sons, but Joseph's two sons became tribes of their own (Genesis 48:5), so the "
               "lists always have one more name than they need: some leave out Levi, which had no land, and count Ephraim and Manasseh; others keep "
               "Levi and Joseph. The sons are grouped by their mothers, Jacob's wives Leah and Rachel and their servants Bilhah and Zilpah.",
    "cols": [{"label": "Born", "ref": "Genesis 29:31-30:24"}, {"label": "Jacob's blessing", "ref": "Genesis 49:3-27"},
             {"label": "The census", "ref": "Numbers 1:5-15"}, {"label": "Moses' blessing", "ref": "Deuteronomy 33:6-25"},
             {"label": "Ezekiel's land", "ref": "Ezekiel 48:1-29"}, {"label": "The sealed", "ref": "Revelation 7:5-8"}],
    "colnote": ["the order of birth", "Jacob's last words", "leaders for the census", "Moses' last words", "north to south", "12,000 from each"],
    "groups": [
        {"label": "Leah's sons", "rows": [
            tb("Reuben", "reuben", [[1, "the firstborn"], [1, ""], [1, ""], [1, ""], [6, ""], [2, ""]],
               "lost the birthright for his sin (Genesis 49:4; 1 Chronicles 5:1)"),
            tb("Simeon", "simeon", [[2, ""], [2, "with Levi"], [2, ""], X, [9, ""], [7, ""]],
               "absent from Moses' blessing; his lot lay inside Judah's (Joshua 19:1)"),
            tb("Levi", "levi", [[3, ""], [3, "with Simeon"], [None, "not counted (1:47)"], [3, ""], [None, "in the holy portion (48:13)"], [8, ""]],
               "the priestly tribe, with no land of its own"),
            tb("Judah", "judah", [[4, ""], [4, ""], [3, ""], [2, ""], [7, ""], [1, "first"]], "the royal tribe, from which Christ came"),
            tb("Issachar", "issachar", [[9, ""], [6, ""], [4, ""], [7, ""], [10, ""], [9, ""]]),
            tb("Zebulun", "zebulun", [[10, ""], [5, ""], [5, ""], [6, "with Issachar"], [11, ""], [10, ""]]),
        ]},
        {"label": "Sons of Bilhah, Rachel's servant", "rows": [
            tb("Dan", "dan", [[5, ""], [7, ""], [9, ""], [9, ""], [1, ""], X], "missing from Revelation 7"),
            tb("Naphtali", "naphtali", [[6, ""], [10, ""], [12, ""], [10, ""], [3, ""], [5, ""]]),
        ]},
        {"label": "Sons of Zilpah, Leah's servant", "rows": [
            tb("Gad", "gad", [[7, ""], [8, ""], [11, ""], [8, ""], [12, ""], [3, ""]]),
            tb("Asher", "asher", [[8, ""], [9, ""], [10, ""], [11, ""], [2, ""], [4, ""]]),
        ]},
        {"label": "Rachel's sons, and Joseph's two", "rows": [
            tb("Joseph", "joseph", [[11, ""], [11, ""], [None, "as his two sons"], [5, "names both (33:17)"], [None, "as his two sons"], [11, ""]],
               "received the double portion of the firstborn"),
            tb("Manasseh", "manasseh", [[None, "Joseph's firstborn (41:51)"], X, [7, ""], [None, "in Joseph's blessing"], [4, ""], [6, ""]]),
            tb("Ephraim", "ephraim", [[None, "Joseph's second (41:52)"], X, [6, ""], [None, "in Joseph's blessing"], [5, ""], X],
               "blessed above his older brother (Genesis 48:14)"),
            tb("Benjamin", "benjamin", [[12, "the youngest"], [12, ""], [8, ""], [4, ""], [8, ""], [12, "last"]], "Rachel died at his birth (Genesis 35:18)"),
        ]},
    ],
    "views": [
        {"title": "Why Joseph counts twice",
         "text": "Jacob adopted Joseph's sons as his own: \"Ephraim and Manasseh shall be mine, just as Reuben and Simeon are mine\" (Genesis 48:5). "
                 "That gave Joseph the firstborn's double share, for Reuben \"defiled his father's bed\" and \"his birthright was given to the sons of "
                 "Joseph\" (1 Chronicles 5:1). So the land was divided among thirteen names, and Joshua says plainly that \"the descendants of Joseph "
                 "became two tribes, Manasseh and Ephraim\" (Joshua 14:4)."},
        {"title": "Why Levi has no land",
         "text": "Jacob said of Simeon and Levi, \"I will disperse them in Jacob and scatter them in Israel\" (Genesis 49:7). For Levi the scattering "
                 "became an honour: the tribe served at the tabernacle and lived in towns spread through all the other tribes. \"Although they have no "
                 "inheritance among their brothers, the LORD is their inheritance\" (Deuteronomy 18:2; Joshua 13:33). So the census and Ezekiel's land "
                 "leave Levi out, and count Joseph as two."},
        {"title": "Why Dan is missing from Revelation",
         "text": "Revelation 7 names Levi and Joseph and leaves out Dan, and Scripture does not say why. Dan was the first tribe to set up idols "
                 "(Judges 18:30), and Jeroboam put one of his golden calves there (1 Kings 12:29-30). From this, Irenaeus (about 180) and many after "
                 "him held that the Antichrist would come from Dan (Against Heresies 5.30.2). Others see only the idolatry, which shut Dan out of the "
                 "list as idolaters are shut out of the city (Revelation 21:8). Either way, Ezekiel still gives Dan the first portion of the land "
                 "(Ezekiel 48:1), and his city has a gate of Dan (48:32)."},
    ],
    "refs": ["Genesis 29:31-30:24", "Genesis 35:16-18", "Genesis 48-49", "Numbers 1-2", "Deuteronomy 33", "Ezekiel 48", "Revelation 7:4-8"],
    "articles": ["israel", "jacob"],
    "members": ["reuben", "simeon", "levi", "judah", "issachar", "zebulun", "dan", "naphtali", "gad", "asher", "joseph", "manasseh", "ephraim", "benjamin",
                "leah", "rachel", "bilhah", "zilpah"],
}

# ── 21. The exile and the returns ───────────────────────────────────────────────────────────
# Years BC as negative numbers. Dates follow the usual chronology (Thiele and others): see each note.
def br(f, t, label, ref, a=None, tone=None, sub=None):
    return {"from": f, "to": t, "label": label, "ref": ref, **({"a": a} if has(a) else {}), **({"tone": tone} if tone else {}), **({"sub": sub} if sub else {})}
def mk(y, label, sub, ref, a=None, tone=None):
    return {"y": y, "label": label, "sub": sub, "ref": ref, **({"a": a} if has(a) else {}), **({"tone": tone} if tone else {})}
exile = {
    "id": "exile", "kind": "timeline",
    "title": "The exile and the returns",
    "caption": "Judah went into exile in Babylon in three waves, not one, and came home in three waves too, over almost a century. The bars are drawn "
               "to scale. Dates are BC, and most can be fixed to the year because Babylon's and Persia's kings are dated by their own records; "
               "the Bible dates events by those kings' years. Choose any name to read its article.",
    "from": -611, "to": -428, "tick": 10,
    "rows": [
        {"label": "Rulers", "bars": [
            br(-605, -562, "Nebuchadnezzar", "2 Kings 24:1", "nebuchadnezzar", "babylon", "Babylon"),
            br(-562, -539, "his successors", "2 Kings 25:27; Daniel 5:30", None, "babylon"),
            br(-539, -530, "Cyrus", "Ezra 1:1", "cyrus", "persia", "Persia"),
            br(-530, -522, "Cambyses", "Ezra 4:6", None, "persia"),
            br(-522, -486, "Darius I", "Ezra 6:15", "darius", "persia"),
            br(-486, -465, "Xerxes", "Esther 1:1", "ahasuerus", "persia"),
            br(-465, -428, "Artaxerxes I (to 424)", "Ezra 7:7; Nehemiah 2:1", "artaxerxes", "persia"),
        ]},
        {"label": "Kings of Judah", "bars": [
            br(-609, -598, "Jehoiakim", "2 Kings 23:36", "jehoiakim", "judah"),
            br(-598, -597, "Jehoiachin", "2 Kings 24:8", "jehoiachin", "judah"),
            br(-597, -586, "Zedekiah", "2 Kings 24:18", "zedekiah", "judah"),
            br(-586, -585, "Gedaliah, governor", "2 Kings 25:22-25", "gedaliah", "judah"),
        ]},
        {"label": "Prophets", "bars": [
            br(-612, -583, "Jeremiah (from 627)", "Jeremiah 1:2-3; 43:7", "jeremiah", "prophet"),
            br(-605, -536, "Daniel", "Daniel 1:1-6; 10:1", "daniel", "prophet"),
            br(-593, -571, "Ezekiel", "Ezekiel 1:2; 29:17", "ezekiel", "prophet"),
            br(-520, -518, "Haggai, Zechariah", "Ezra 5:1; Haggai 1:1; Zechariah 1:1", "haggai", "prophet"),
            br(-440, -430, "Malachi (about)", "Malachi 1:1", "malachi", "prophet"),
        ]},
        {"label": "Taken away", "marks": [
            mk(-605, "Daniel and his friends", "605 · Daniel 1:1-6", "Daniel 1:1-6", None, "out"),
            mk(-597, "Jehoiachin and 10,000", "597 · 2 Kings 24:14", "2 Kings 24:10-16", "jehoiachin", "out"),
            mk(-586, "Jerusalem burned", "586 · 2 Kings 25:8-11", "2 Kings 25:8-11", None, "out"),
            mk(-582, "745 more", "582 · Jeremiah 52:30", "Jeremiah 52:30", None, "out"),
            mk(-561, "Jehoiachin freed", "561 · 2 Kings 25:27", "2 Kings 25:27", "evil-merodach"),
            mk(-539, "Babylon falls", "539 · Daniel 5:30", "Daniel 5:30-31", "belshazzar"),
        ]},
        {"label": "Coming home", "marks": [
            mk(-538, "Cyrus's decree; 42,360 return", "538 · Ezra 1:1; 2:64", "Ezra 1:1-4; 2:64", "zerubbabel", "home"),
            mk(-536, "Foundation laid", "536 · Ezra 3:8-10", "Ezra 3:8-13", None, "home"),
            mk(-520, "Work begins again", "520 · Ezra 4:24-5:2", "Ezra 4:24-5:2", None, "home"),
            mk(-516, "Temple finished", "516 · Ezra 6:15", "Ezra 6:15-16", None, "home"),
            mk(-483, "Esther's story begins", "483 · Esther 1:3", "Esther 1:3", "esther"),
            mk(-458, "Ezra comes", "458 · Ezra 7:7-9", "Ezra 7:7-9", "ezra", "home"),
            mk(-445, "Nehemiah builds the wall", "445 · Nehemiah 2:1; 6:15", "Nehemiah 2:1; 6:15", "nehemiah", "home"),
        ]},
        {"label": "Seventy years", "bars": [
            br(-605, -536, "Serving Babylon: 605 to 536", "Jeremiah 29:10; Daniel 9:2", None, "seventy"),
            br(-586, -516, "The temple in ruins: 586 to 516", "Zechariah 1:12; 7:5", None, "seventy"),
        ]},
    ],
    "views": [
        {"title": "Three waves out",
         "text": "Nebuchadnezzar first took young nobles, Daniel among them, \"in the third year of the reign of Jehoiakim\" (Daniel 1:1-6). In 597 he took "
                 "King Jehoiachin with \"ten thousand captives in all\" (2 Kings 24:14), Ezekiel among them (Ezekiel 1:2). In 586 the city and the "
                 "temple were burned (2 Kings 25:8-11). Jeremiah gives smaller counts, 3,023, 832 and 745, \"in all, 4,600 people\" (Jeremiah 52:28-30): "
                 "probably the men of certain groups only, or the count from a different list."},
        {"title": "Three waves home",
         "text": "In the first year of Cyrus over Babylon, \"to fulfill the word of the LORD spoken through Jeremiah\", the king let the Jews go home "
                 "(Ezra 1:1). The first return under Zerubbabel and Jeshua numbered 42,360 (Ezra 2:64) and rebuilt the temple. Ezra came with a second "
                 "group in 458 to teach the Law (Ezra 7), and Nehemiah in 445 to rebuild the walls, \"completed in fifty-two days\" (Nehemiah 6:15). "
                 "Esther's story falls between, among the Jews who stayed in Persia."},
        {"title": "Two ways to count the seventy years",
         "text": "Jeremiah foretold that the nations \"will serve the king of Babylon for seventy years\" (Jeremiah 25:11; 29:10), and Daniel read it as "
                 "\"the desolation of Jerusalem\" (Daniel 9:2). Counted from the first captives in 605 to the return and the new foundation in 536, it "
                 "is seventy years. Zechariah, speaking in 519, also says God had been angry \"these seventy years\" (Zechariah 1:12): from the temple's "
                 "burning in 586 to its rebuilding in 516 is seventy years again. Chronicles adds that the land \"enjoyed its Sabbath rest\" all those "
                 "years (2 Chronicles 36:21). Both counts are exact, and many have seen the overlap as part of the fulfilment."},
    ],
    "refs": ["2 Kings 24-25", "Jeremiah 52:28-30", "2 Chronicles 36:17-23", "Ezra 1-7", "Nehemiah 1-6", "Daniel 9:1-2"],
    "articles": ["exile", "captivity", "babylonian-captivity", "captivities-of-the-jews"],
}

# ── 22. Herod's temple ──────────────────────────────────────────────────────────────────────
# Plan in cubits from the Mishnah, tractate Middot: the inner court (Azarah) 187 x 135, the Court of the Women 135 square.
# The outer court is a frame only: Herod's platform was far larger and not square.
H = [
    sp("outer", "court", "Court of the Gentiles", "Mark 11:15-17",
       "The great outer court, open to everyone, Gentiles included. Here the money changers and dove sellers set up their tables, and Jesus drove "
       "them out: \"My house will be called a house of prayer for all the nations\" (Mark 11:17). Herod doubled the old temple mount, building out "
       "on huge retaining walls; the court was much larger than drawn here, and not square. The Mishnah gives the older mount as 500 cubits a side "
       "(Middot 2:1). It says the largest open space was to the south, then the east, then the north, and the smallest to the west.",
       x=30, y=40, w=450, h=330),
    sp("stoa", "rect", "Royal Portico", "Acts 3:11; John 10:23",
       "Josephus describes a great basilica along the south side with four rows of 162 columns, so tall that looking down from its roof into the "
       "valley made one dizzy (Antiquities 15.11.5). Colonnades ran round the other sides as well.",
       at=[255, 364.5, "middle"], x=30, y=352, w=450, h=18),
    sp("solomon", "rect", "Solomon's Colonnade", "John 10:23; Acts 3:11; 5:12",
       "The colonnade on the east side, which people said went back to Solomon. Jesus walked there at the Feast of Dedication (John 10:23), and "
       "after Pentecost \"the believers gathered together in Solomon's Colonnade\" (Acts 5:12).",
       a="solomons-porch", at=[457, 300, "end"], x=462, y=40, w=18, h=312),
    sp("pinnacle", "circle", "Pinnacle", "Matthew 4:5; Luke 4:9",
       "\"The devil took Him to the holy city and set Him on the pinnacle of the temple\" (Matthew 4:5). Scripture does not say which point is "
       "meant; the southeast corner, high above the Kidron Valley, is the usual guess.",
       a="pinnacle", at=[480, 384, "end"], x=477, y=367, r=4),
    sp("antonia", "rect", "Fortress of Antonia", "Acts 21:30-40",
       "Herod's fortress at the northwest corner, named for Mark Antony, where a Roman cohort watched the courts. When the crowd seized Paul, the "
       "commander ran down, and \"ordered that Paul be brought into the barracks\" (Acts 21:34); from its steps Paul spoke to the crowd "
       "(21:40). Josephus says stairs led down from it into the porticoes (War 5.5.8).",
       a="antonia", at=[52, 25.5, "middle"], x=4, y=4, w=96, h=36),
    sp("soreg", "rect", "Dividing barrier", "Acts 21:28-29; Ephesians 2:14",
       "A low stone railing round the inner courts. Notices on it in Greek and Latin warned Gentiles not to go further on pain of death "
       "(Josephus, War 5.5.2); one was found in 1871. Paul was nearly killed when the crowd \"assumed that Paul had brought\" a Gentile inside "
       "(Acts 21:29). Many have seen it behind Paul's words that Christ \"has made the two one and has torn down the dividing wall of hostility\" "
       "(Ephesians 2:14).",
       at=[221, 87.5, "middle"], tone="soreg", x=50, y=90, w=342, h=155),
    sp("women", "room", "Court of the Women", "Mark 12:41-44; Luke 2:36-38",
       "A court 135 cubits square (Middot 2:5), the furthest a Jewish woman could go, and so the court where most people gathered. It had chambers "
       "in its four corners. Anna, who \"never left the temple\", probably met the child Jesus here or near it (Luke 2:36-38).",
       at=[314.5, 166, "middle"], z=0.5, x=247, y=100, w=135, h=135),
    sp("treasury", "many", "Treasury", "Mark 12:41-44; John 8:20",
       "Thirteen chests shaped like trumpets, for the temple tax and gifts (Mishnah, Shekalim 6:5). Here Jesus watched the poor widow put in two "
       "small coins, \"more than all the others\" (Mark 12:41-44), and taught \"near the treasury\" (John 8:20). Where they stood is not told "
       "exactly; they are drawn along the walls.",
       a="treasury", at=[314.5, 224, "middle"], dot=1.2, pts=[[x, 229] for x in range(262, 371, 18)] + [[x, 106] for x in range(271, 362, 18)]),
    sp("beautiful", "rect", "Beautiful Gate", "Acts 3:1-10",
       "The man lame from birth was \"carried to the temple gate called Beautiful\" (Acts 3:2) and healed by Peter and John. It was most likely the "
       "east gate into the Court of the Women, covered with Corinthian bronze, which Josephus says was worth more than gates plated with silver "
       "and gold (War 5.5.3). Some put it at the Nicanor Gate instead.",
       a="beautiful-gate", at=[389, 159, "start"], x=380, y=161, w=4, h=13),
    sp("nicanor", "rect", "Nicanor Gate", "Luke 2:22-24",
       "The great bronze gate at the top of fifteen curved steps, from the Court of the Women up into the inner court, where the Levites sang the "
       "fifteen Songs of Ascents, Psalms 120 to 134 (Middot 2:5). Its doors were named for Nicanor, a man of Alexandria who gave them. Those "
       "bringing offerings, such as Mary and Joseph with \"a pair of turtledoves or two young pigeons\" (Luke 2:24), came this far.",
       at=[251, 151, "start"], x=245, y=161, w=4, h=13),
    sp("azarah", "room", "Inner court", "Luke 1:8-10; Matthew 23:35",
       "The inner court, 187 cubits by 135 (Middot 5:1), for Jewish men and the priests. Its east end held the Court of Israel and the Court of "
       "the Priests, then the altar, the sanctuary, and a narrow space behind it. Zechariah was murdered \"between the temple and the altar\" "
       "(Matthew 23:35).",
       a="court", at=[63, 104.5, "start"], z=0.5, x=60, y=100, w=187, h=135),
    sp("israel", "room", "Court of Israel", "Luke 18:10-13",
       "A strip only 11 cubits deep across the court (Middot 5:1), where men of Israel stood to watch the sacrifices. The Pharisee and the tax "
       "collector of Jesus' story went up to the temple to pray (Luke 18:10).",
       at=[247, 240, "end"], x=236, y=100, w=11, h=135),
    sp("priests", "room", "Court of the Priests", "Luke 1:8-10",
       "Another strip of 11 cubits, a step higher, kept for the priests on duty, who came and went from here to the altar and the sanctuary.",
       at=[234, 97.5, "end"], x=225, y=100, w=11, h=135),
    sp("altar", "rect", "Altar", "Matthew 5:23-24; 23:18-20",
       "A great altar of unhewn stones, 32 cubits square at the base and narrowing upward (Middot 3:1). \"If you are offering your gift at the "
       "altar and there remember that your brother has something against you, leave your gift there before the altar\" (Matthew 5:23-24).",
       a="altar", at=[209, 168.5, "middle"], x=193, y=151.5, w=32, h=32),
    sp("ramp", "rect", "Ramp", "Exodus 20:26",
       "The priests went up the altar by a ramp on its south side, 32 cubits long and 16 wide (Middot 3:3), not by steps, as the Law required "
       "(Exodus 20:26).",
       at=[209, 202, "middle"], x=201, y=183.5, w=16, h=32),
    sp("laver", "circle", "Laver", "Exodus 30:18-21",
       "The basin where the priests washed their hands and feet before serving (Exodus 30:18-21). It stood between the porch and the altar, a "
       "little to the south (Middot 3:6).",
       a="laver", at=[183, 200, "middle"], x=183, y=192, r=2.5),
    sp("slaughter", "many", "Place of slaughter", "Leviticus 1:11",
       "North of the altar, where the Law said the burnt offering was killed: \"He shall slaughter it on the north side of the altar before the "
       "LORD\" (Leviticus 1:11). The Mishnah counts 24 rings in the floor to hold the animals, with hooks and marble tables beside them "
       "(Middot 3:5).",
       at=[208.5, 132, "middle"], dot=0.7, pts=[[x, y] for y in (108, 114, 120, 126) for x in (196, 201, 206, 211, 216, 221)]),
    sp("porch", "room", "Porch", "Mark 13:1-2",
       "The front of the sanctuary, 100 cubits wide and 100 high, broader than the house behind it (Middot 4:6-7). Its gateway had no doors, and "
       "over it hung a golden vine. Of all these buildings Jesus said, \"Not one stone here will be left on another\" (Mark 13:2); the Romans "
       "burned the temple in AD 70.",
       at=[163, 125, "middle"], x=155, y=117.5, w=16, h=100),
    sp("side", "band", "Side rooms", "John 2:20",
       "Rooms in three storeys round three sides of the house, as in Solomon's temple (Middot 4:3). The walls and rooms are simplified here. Herod "
       "began rebuilding in about 20 BC; \"This temple took forty-six years to build,\" people said to Jesus (John 2:20), and work went on until "
       "just before the Romans destroyed it.",
       a="chamber", at=[130, 151, "middle"], x=71, y=140.5, w=84, h=54, t=17),
    sp("holy", "room", "Holy Place", "Luke 1:8-11",
       "The main room, 40 cubits long, 20 wide and 40 high (Middot 4:7). Here Zechariah was chosen by lot \"to enter the temple of the Lord and burn "
       "incense\", and the angel stood \"at the right side of the altar of incense\" (Luke 1:9-11).",
       a="holy-place", at=[126, 168.5, "middle"], x=109, y=157.5, w=40, h=20),
    sp("lamp", "lamp", "Lampstand", "Exodus 25:31-40",
       "The golden lampstand of seven branches, on the south side. After AD 70 it was carried to Rome; the Arch of Titus still shows it in the "
       "victory procession.",
       a="lampstand", x=125, y=173.6, r=1.6),
    sp("table", "rect", "Table", "Exodus 25:23-30",
       "The table of the Bread of the Presence, on the north side, opposite the lampstand.",
       a="shewbread", x=123, y=160.5, w=4, h=2),
    sp("incense", "rect", "Altar of incense", "Luke 1:9-11",
       "The golden altar in front of the veil, where incense was burned morning and evening while the people prayed outside (Luke 1:10).",
       a="incense", x=145, y=166.5, w=2, h=2),
    sp("veil", "veil", "Veil", "Matthew 27:51; Hebrews 10:19-20",
       "Two great curtains a cubit apart closed off the Most Holy Place (Mishnah, Yoma 5:1). When Jesus died, \"the veil of the temple was torn in "
       "two from top to bottom\" (Matthew 27:51), and Hebrews speaks of \"the new and living way opened for us through the curtain of His body\" "
       "(Hebrews 10:20).",
       a="veil", at=[108.5, 155.5, "middle"], x=108.5, y=157.5, w=0, h=20),
    sp("hoh", "room", "Most Holy Place", "Hebrews 9:7-8",
       "A room 20 cubits square, and empty: the ark had been lost with the first temple, and Josephus says \"nothing at all\" stood in it (War "
       "5.5.5). Only the high priest went in, once a year on the Day of Atonement (Hebrews 9:7).",
       a="holy-of-holies", at=[98, 188, "middle"], x=88, y=157.5, w=20, h=20),
]
herods_temple = {
    "id": "herods-temple", "kind": "plan", "scale": 1.5,
    "title": "Herod's temple",
    "caption": "The temple of Jesus' day, from above, with north at the top. Each court was holier than the one outside it, and fewer could enter: "
               "Gentiles only the outer court, Jewish women as far as their court, Jewish men the Court of Israel, priests the inner court and the "
               "Holy Place, and the high priest alone the Most Holy Place. The inner courts follow the measurements in the Mishnah (Middot, about AD "
               "200) and Josephus (Jewish War 5.5); the outer court is only a frame. Choose any part to read about it.",
    "w": 490, "h": 390, "shapes": H, "east": "East: toward the Mount of Olives →",
    "inset": {"x": 60, "y": 100, "w": 187, "h": 135, "scale": 4, "label": "The inner court, drawn larger",
              "keys": ["azarah", "israel", "priests", "slaughter", "altar", "ramp", "laver", "porch", "side", "holy", "lamp", "table", "incense", "veil", "hoh"]},
    "main": ["outer", "stoa", "solomon", "pinnacle", "antonia", "soreg", "women", "treasury", "beautiful", "nicanor", "azarah", "side", "porch", "altar"],
    "order": ["antonia", "solomon", "stoa", "pinnacle", "soreg", "beautiful", "women", "treasury", "nicanor", "israel", "priests", "altar", "ramp",
              "laver", "slaughter", "porch", "holy", "lamp", "table", "incense", "veil", "hoh"],
    "unnumbered": ["outer", "azarah", "side"],
    "refs": ["Mark 11:15-17", "Mark 13:1-2", "John 2:19-21", "Acts 21:26-36", "Ephesians 2:14", "Hebrews 9:1-12"],
    "articles": ["temple-herods"],
    "first_on": ["temple-herods"],
}

# ── 23. The Shield of the Trinity ───────────────────────────────────────────────────────────
shield = {
    "id": "shield-of-the-trinity", "kind": "shield",
    "title": "The Shield of the Trinity",
    "caption": "An old teaching diagram, found in manuscripts from the early 1200s on. Read along any spoke and it says \"is\": the Father is God, "
               "the Son is God, the Holy Spirit is God. Read along any edge and it says \"is not\": the Father is not the Son, and so on. Yet there "
               "is one God, not three. It puts in one picture what the Athanasian Creed says: we worship one God in Trinity and Trinity in unity, "
               "neither mixing the Persons together nor dividing the one being (a paraphrase).",
    "persons": [
        {"k": "f", "label": "The Father", "a": "father"},
        {"k": "s", "label": "The Son", "a": "son-of-god"},
        {"k": "h", "label": "The Holy Spirit", "a": "holy-spirit"},
        {"k": "g", "label": "God", "a": "god"},
    ],
    "is": [
        {"who": "The Father is God", "ref": "1 Corinthians 8:6", "q": "for us there is but one God, the Father, from whom all things came"},
        {"who": "The Son is God", "ref": "John 1:1; 20:28", "q": "the Word was with God, and the Word was God · \"My Lord and my God!\""},
        {"who": "The Holy Spirit is God", "ref": "Acts 5:3-4", "q": "to lie to the Holy Spirit … You have not lied to men, but to God!"},
    ],
    "isnot": [
        {"who": "The Father is not the Son", "ref": "John 8:18", "q": "I am One who testifies about Myself, and the Father, who sent Me, also testifies about Me."},
        {"who": "The Son is not the Spirit", "ref": "John 14:16", "q": "I will ask the Father, and He will give you another Advocate"},
        {"who": "The Spirit is not the Father", "ref": "John 15:26", "q": "the Spirit of truth who proceeds from the Father"},
    ],
    "one": [
        {"ref": "Deuteronomy 6:4", "q": "Hear, O Israel: The LORD our God, the LORD is One."},
        {"ref": "Matthew 28:19", "q": "baptizing them in the name of the Father, and of the Son, and of the Holy Spirit"},
        {"ref": "Matthew 3:16-17", "q": "He saw the Spirit of God descending like a dove … And a voice from heaven said, \"This is My beloved Son\""},
    ],
    "views": [
        {"title": "Water, ice and steam",
         "text": "One thing in three forms, or one man who is a father, a son and a husband. This makes the Persons three roles that one Person plays "
                 "in turn, the old error of modalism, taught by Sabellius and rejected by the early church. At Jesus' baptism all three are present "
                 "at once: the Son in the water, the Spirit descending, and the Father's voice from heaven (Matthew 3:16-17)."},
        {"title": "An egg, or a three-leaf clover",
         "text": "Shell, white and yolk; three leaves on one stem. This makes each Person a part, a third of God. But each Person is wholly God: \"in "
                 "Christ all the fullness of the Deity dwells in bodily form\" (Colossians 2:9). The shield never divides the centre."},
        {"title": "The sun, its light and its heat",
         "text": "The light and heat come from the sun, but they are not the sun; they are things it gives off. Pressed, this makes the Son and the "
                 "Spirit lesser than the Father, made by Him, close to the error of Arius, rejected at Nicaea in 325. But the Son is not made: "
                 "\"Through Him all things were made\" (John 1:3), and He shared the Father's glory \"before the world existed\" (John 17:5)."},
    ],
    "refs": ["Deuteronomy 6:4", "Matthew 3:16-17", "Matthew 28:19", "John 1:1-3", "John 14:16-26", "2 Corinthians 13:14"],
    "articles": ["trinity", "athanasian;-creed"],
    "first_on": ["trinity", "athanasian;-creed"],
    "members": ["father", "son-of-god", "holy-spirit", "god"],
}

# ── 24. The canon shelves ───────────────────────────────────────────────────────────────────
Y = lambda t="": [None, "✓ " + t if t else "✓ in the Bible"]
A = [None, "Apocrypha: read, not Scripture"]
canon = {
    "id": "canon-shelves", "kind": "compare", "rowhead": "Book",
    "title": "Which books are in the Bible: Protestant, Catholic and Orthodox",
    "caption": "All three agree on the 27 books of the New Testament and on the 39 books of the Hebrew Bible. They differ over a group of Jewish "
               "writings from the centuries before Christ that came down in the Greek Old Testament (the Septuagint) but not in the Hebrew. "
               "Catholics call them deuterocanonical, \"of the second canon\"; Protestants call them the Apocrypha; the Orthodox call them "
               "the books that are \"read\" (anagignoskomena). Each column shows the books as that church receives them.",
    "cols": [{"label": "Protestant"}, {"label": "Catholic"}, {"label": "Eastern Orthodox"}],
    "colnote": ["66 books", "73 books", "76 or more"],
    "groups": [
        {"label": "Received by all", "rows": [
            ap("The Old Testament, 39 books", "canon-of-the-old-testament", [Y(), Y(), Y()], "the Hebrew Bible, which the Jews kept (Romans 3:2)"),
            ap("The New Testament, 27 books", "canon-of-the-new-testament", [Y(), Y(), Y()], "listed exactly by Athanasius in 367"),
        ]},
        {"label": "In Catholic and Orthodox Bibles", "rows": [
            ap("Tobit", "tobit-book-of", [A, Y(), Y()]),
            ap("Judith", "judith-the-book-of", [A, Y(), Y()]),
            ap("Additions to Esther", "esther-book-of", [A, Y("within Esther"), Y("within Esther")], "six passages from the Greek Esther"),
            ap("Wisdom of Solomon", "solomon-wisdom-of", [A, Y(), Y()]),
            ap("Sirach (Ecclesiasticus)", "ecclesiasticus", [A, Y(), Y()]),
            ap("Baruch", "baruch-book-of", [A, Y("with the Letter of Jeremiah as chapter 6"), Y("the Letter of Jeremiah apart")]),
            ap("Additions to Daniel", "susanna", [A, Y("within Daniel"), Y("within Daniel")], "the Prayer of Azariah and Song of the Three, Susanna, Bel and the Dragon"),
            ap("1 and 2 Maccabees", "maccabees-books-of", [A, Y(), Y()]),
        ]},
        {"label": "In Orthodox Bibles only", "rows": [
            ap("1 Esdras", None, [A, [None, "appendix to the Vulgate (3 Esdras)"], Y("as Esdras A")]),
            ap("Prayer of Manasseh", None, [A, [None, "appendix to the Vulgate"], Y("among the Odes after Psalms")], "the prayer of 2 Chronicles 33:12-13"),
            ap("Psalm 151", None, [X, X, Y()], "David and Goliath, from the Greek Psalter"),
            ap("3 Maccabees", None, [X, X, Y()]),
            ap("4 Maccabees", None, [X, X, [None, "appendix in Greek Bibles"]]),
            ap("2 Esdras", None, [A, [None, "appendix to the Vulgate (4 Esdras)"], [None, "Slavonic Bibles only"]]),
        ]},
    ],
    "views": [
        {"title": "Protestant: useful, but not Scripture",
         "text": "The Reformers followed the Hebrew Bible that Jesus and the apostles received, and Jerome, who called these books good for the church "
                 "to read but not for proving doctrine. Luther printed them between the Testaments in 1534 as \"books not held equal to Holy "
                 "Scripture, yet useful and good to read.\" The Church of England reads them \"for example of life and instruction of manners\" but "
                 "not \"to establish any doctrine\" (Article VI, 1563); the Westminster Confession gives them no authority (1.3). The King James "
                 "Bible of 1611 printed them between the Testaments, with 1 and 2 Esdras and the Prayer of Manasseh."},
        {"title": "Catholic: settled at Trent",
         "text": "Councils at Hippo (393) and Carthage (397) listed these books with the rest, and Augustine received them. Against the Reformers, "
                 "the Council of Trent (1546) defined the canon of 73 books as Scripture equal to the others. 1 and 2 Esdras and the Prayer of "
                 "Manasseh were printed after the New Testament in the Vulgate, but not as Scripture."},
        {"title": "Orthodox: received, with less precision",
         "text": "The Orthodox churches read the Old Testament from the Septuagint, and the Synod of Jerusalem (1672) named Wisdom, Judith, Tobit, "
                 "the Maccabees, Sirach and the additions to Daniel as Scripture. No council has fixed the list as tightly as Trent did, so Greek, "
                 "Russian and other Orthodox Bibles differ a little at the edges, and some Orthodox teachers rank these books below the Hebrew ones."},
    ],
    "refs": ["Luke 24:44", "Romans 3:1-2", "2 Timothy 3:16", "2 Peter 1:20-21"],
    "articles": ["canon", "canon-of-scripture-the", "apocrypha", "deutero-canonical-books", "canon-of-the-old-testament"],
    "first_on": ["apocrypha", "deutero-canonical-books"],
    "members": ["tobit-book-of", "judith-the-book-of", "solomon-wisdom-of", "ecclesiasticus", "baruch-book-of", "maccabees-books-of", "susanna", "bel",
                "septuagint", "jerome", "vulgate-the", "canon-of-the-new-testament", "martin-luther"],
}

# ── 25. Money in days' wages ────────────────────────────────────────────────────────────────
def mo(label, days, t, val, ref, a=None):
    return {"label": label, "days": days, "t": t, "val": val, "ref": ref, **({"a": a} if a and has(a) else {})}
money = {
    "id": "money-in-wages", "kind": "money",
    "title": "Money in the New Testament, in days' wages",
    "caption": "A denarius was a labourer's pay for a day (Matthew 20:2), so the New Testament's money can be read in days of work. The scale "
               "grows tenfold at each step, or the widow's coins and the servant's debt could not share one chart. The values are about: "
               "coins were worth different amounts in different places, and the Greek drachma was close to the denarius, not the same.",
    "rows": [
        mo("Lepton (the widow's mite)", 1/128, "coin", "1/128 of a day", "Mark 12:42", "mite"),
        mo("Quadrans, two lepta", 1/64, "coin", "1/64", "Mark 12:42", "farthing"),
        mo("Assarion: two sparrows", 1/16, "coin", "1/16", "Matthew 10:29", "farthing"),
        mo("Five sparrows for two assaria", 1/8, "sum", "1/8", "Luke 12:6"),
        mo("Denarius, a day's pay", 1, "coin", "1 day", "Matthew 20:2", "denarius"),
        mo("Drachma, the lost coin", 1, "coin", "about 1 day", "Luke 15:8", "drachma"),
        mo("The Samaritan pays the innkeeper", 2, "sum", "2 days", "Luke 10:35"),
        mo("The temple tax, two drachmas", 2, "sum", "2 days", "Matthew 17:24"),
        mo("Stater, in the fish's mouth", 4, "coin", "4 days, tax for two", "Matthew 17:27", "stater"),
        mo("The smaller debt forgiven", 50, "sum", "50 days", "Luke 7:41"),
        mo("The fellow servant's debt", 100, "sum", "100 days", "Matthew 18:28"),
        mo("Mina (\"pound\")", 100, "coin", "100 days", "Luke 19:13", "pound"),
        mo("Thirty pieces of silver", 120, "sum", "about 120 days, if shekels", "Matthew 26:15"),
        mo("Bread for the five thousand", 200, "sum", "200 days, \"not enough\"", "John 6:7"),
        mo("Mary's perfume", 300, "sum", "over 300 days, a year's pay", "Mark 14:5"),
        mo("The larger debt forgiven", 500, "sum", "500 days", "Luke 7:41"),
        mo("Talent", 6000, "coin", "6,000 days, about 20 years", "Matthew 25:15", "talent"),
        mo("Books of magic burned at Ephesus", 50000, "sum", "50,000 days", "Acts 19:19"),
        mo("The servant's debt to the king", 60000000, "sum", "60 million days: 10,000 talents", "Matthew 18:24"),
    ],
    "ladder_title": "Old Testament weights: silver weighed, not counted",
    "ladder": [
        {"unit": "Gerah", "size": "one twentieth of a shekel", "ref": "Exodus 30:13", "a": "gerah"},
        {"unit": "Beka", "size": "half a shekel, each man's ransom at the census", "ref": "Exodus 38:26", "a": "bekah"},
        {"unit": "Shekel", "size": "about 11.5 grams, or 0.4 ounce", "ref": "Genesis 23:16", "a": "shekel"},
        {"unit": "Mina", "size": "50 or 60 shekels, by the standard", "ref": "Ezekiel 45:12", "a": "maneh"},
        {"unit": "Talent", "size": "3,000 shekels, about 34 kilograms or 75 pounds", "ref": "Exodus 38:25-26", "a": "talent"},
    ],
    "views": [
        {"title": "Why the Old Testament sums are not in days",
         "text": "Before coins, silver was weighed (Genesis 23:16), and wages were far lower than in Roman times. Micah paid his Levite \"ten shekels of "
                 "silver per year\" with clothing and food (Judges 17:10). So Joseph sold for twenty shekels (Genesis 37:28), and thirty shekels, "
                 "the price of a slave (Exodus 21:32), were years of a working man's pay, not weeks. Zechariah was weighed out that same price, a "
                 "\"lordly price\" thrown to the potter (Zechariah 11:12-13), and Matthew sees it fulfilled in Judas's thirty pieces (Matthew 27:9-10)."},
        {"title": "What the numbers teach",
         "text": "The widow's two lepta were a sixty-fourth of a day's pay, yet Jesus said she gave more than all the rich, for she gave \"all she had "
                 "to live on\" (Mark 12:43-44). In the parable of the unforgiving servant, one debt is a hundred days and the other sixty million: "
                 "the distance between what others owe us and what we owe God (Matthew 18:23-35)."},
    ],
    "refs": ["Matthew 20:1-16", "Matthew 18:23-35", "Mark 12:41-44", "Exodus 30:11-16", "Leviticus 19:35-36"],
    "articles": ["money", "weights-and-measures", "wages", "weights", "denarius", "talent", "shekel", "mite"],
    "first_on": ["money", "weights-and-measures", "wages"],
    "members": ["farthing", "penny", "drachma", "stater", "pound", "gerah", "bekah", "maneh", "tribute-money"],
}

# ── 26-28. Grids of views where faithful Christians differ (item 19) ────────────────────────
# Draft for N - theology's read. Uses ap() and X from the build script.
supper = {
    "id": "lords-supper-views", "kind": "compare", "rowhead": "Question",
    "title": "The Lord's Supper: what Christians hold",
    "caption": "All agree that Jesus commanded it on the night He was betrayed (1 Corinthians 11:23-26), that it proclaims His death until He "
               "comes, and that it must not be taken in an unworthy way (11:27-29). They differ on how Christ is present in the bread and the cup. "
               "Each column gives a tradition's own teaching.",
    "cols": [{"label": "Catholic"}, {"label": "Orthodox"}, {"label": "Lutheran"}, {"label": "Reformed"}, {"label": "Memorial"}],
    "colnote": ["transubstantiation", "a holy mystery", "sacramental union", "spiritual presence", "Zwingli; most Baptists"],
    "groups": [
        {"label": "Christ's presence", "rows": [
            ap("\"This is My body\" (Matthew 26:26)", None, [[None, "the bread and wine become His body and blood; only their appearances remain"],
                [None, "truly His body and blood, without defining how"], [None, "His body truly \"in, with and under\" the bread"],
                [None, "a sign joined to what it signifies; Christ is received by faith"], [None, "\"This represents\"; a figure, as \"I am the door\""]]),
            ap("Where Christ's body is", None, [[None, "on the altar, under the form of bread"], [None, "in the gifts, by the Spirit's work"],
                [None, "wherever the Supper is held"], [None, "in heaven; the Spirit lifts us to Him"], [None, "in heaven, until He returns"]],
               "Acts 3:21"),
        ]},
        {"label": "What it does", "rows": [
            ap("What the believer receives", None, [[None, "Christ Himself, and grace"], [None, "communion with Christ, for forgiveness and life"],
                [None, "forgiveness of sins, through the word joined to it"], [None, "Christ and His benefits, feeding the soul"],
                [None, "a remembrance that stirs faith and thanks"]], "1 Corinthians 10:16"),
            ap("A sacrifice?", None, [[None, "the one sacrifice of Calvary made present"], [None, "the \"bloodless sacrifice\" offered in the liturgy"],
                [None, "no; a gift received"], [None, "no; a meal of thanks for the finished sacrifice"], [None, "no; a remembrance of the finished sacrifice"]], "Hebrews 10:10-14"),
            ap("Who may take it", None, [[None, "baptized Catholics in a state of grace"], [None, "baptized Orthodox, prepared by fasting and confession"],
                [None, "the baptized; many Lutheran churches ask agreement in the faith of the real presence"], [None, "baptized believers who examine themselves"],
                [None, "baptized believers"]], "1 Corinthians 11:28"),
        ]},
    ],
    "views": [
        {"title": "What all hold together",
         "text": "The Supper is Christ's own command, not a church invention: \"Do this in remembrance of Me\" (Luke 22:19). It looks back to His "
                 "death, looks up to Him now (\"Is not the cup of blessing that we bless a participation in the blood of Christ?\" 1 Corinthians "
                 "10:16), and looks ahead to His coming (11:26). It unites believers: \"we who are many are one body, for we all partake of the "
                 "one loaf\" (10:17)."},
        {"title": "Why the words are read differently",
         "text": "Those who hold a bodily presence take \"This is My body\" and John 6:53-56 at their plainest. Those who hold a spiritual or memorial "
                 "view point to Jesus' other figures of speech, to \"the Spirit gives life; the flesh profits nothing\" (John 6:63), and to His "
                 "bodily ascension (Acts 1:11). At Marburg in 1529 Luther and Zwingli agreed on fourteen articles and parted over this one."},
    ],
    "refs": ["Matthew 26:26-29", "Luke 22:14-20", "John 6:48-63", "1 Corinthians 10:16-17", "1 Corinthians 11:23-29"],
    "articles": ["lords-supper", "eucharist", "communion", "supper"],
    "first_on": ["lords-supper", "eucharist"],
    "members": ["sacraments", "ordinance", "martin-luther", "john-calvin"],
}

baptism_v = {
    "id": "baptism-views", "kind": "compare", "rowhead": "Question",
    "title": "Baptism: what Christians hold",
    "caption": "All agree that Christ commanded baptism in the name of the Father, the Son and the Holy Spirit (Matthew 28:19), with water, once. "
               "They differ on whom to baptize, how, and what baptism does. Anglicans and Methodists also baptize infants.",
    "cols": [{"label": "Catholic and Orthodox"}, {"label": "Lutheran"}, {"label": "Reformed and Presbyterian"}, {"label": "Baptist"}],
    "colnote": ["a sacrament", "a means of grace", "a sign and seal", "an ordinance"],
    "groups": [
        {"label": "Who, how and why", "rows": [
            ap("Who is baptized", None, [[None, "believers and their infants"], [None, "believers and their infants"],
                [None, "believers and their infants, as in the covenant"], [None, "believers only, on their profession of faith"]],
               "Acts 2:38-39; 16:31-33"),
            ap("How", None, [[None, "pouring or immersion (Catholic); threefold immersion (Orthodox)"], [None, "pouring or sprinkling usually"],
                [None, "pouring or sprinkling usually; any mode valid"], [None, "immersion, the picture of burial and rising"]], "Romans 6:3-4"),
            ap("What it does", None, [[None, "washes away sin and gives new birth"], [None, "gives forgiveness and new birth, received by faith"],
                [None, "signs and seals God's promise; not tied to the moment"], [None, "shows a new birth that has already happened"]],
               "Titus 3:5; 1 Peter 3:21"),
            ap("Can it be lost or repeated?", None, [[None, "never repeated"], [None, "never repeated"], [None, "never repeated"],
                [None, "infant baptism is not counted; believers are baptized"]], "Ephesians 4:5"),
            ap("Like circumcision?", None, [[None, "its fulfilment"], [None, "its fulfilment"], [None, "yes: the covenant sign for believers' children"],
                [None, "the new covenant is made with those who know the Lord"]], "Colossians 2:11-12; Jeremiah 31:34"),
        ]},
    ],
    "views": [
        {"title": "The case for baptizing infants",
         "text": "The promise is \"for you and your children\" (Acts 2:39). Whole households were baptized (Acts 16:15, 33; 1 Corinthians 1:16), "
                 "as infants received circumcision, the covenant sign that baptism now fills (Colossians 2:11-12). Origen and Cyprian already speak "
                 "of it as the church's practice in the third century."},
        {"title": "The case for baptizing believers",
         "text": "In every baptism the New Testament describes, people heard, repented and believed first (Acts 2:41; 8:12, 36-38; 18:8). Baptism "
                 "is \"the pledge of a clear conscience toward God\" (1 Peter 3:21) and pictures burial with Christ (Romans 6:4), which belongs to "
                 "those who have faith. The households are not said to include infants."},
    ],
    "refs": ["Matthew 28:19", "Acts 2:38-41", "Romans 6:3-4", "Colossians 2:11-12", "1 Peter 3:21"],
    "articles": ["baptism", "baptism-christian", "baptism-infant", "baptismal-regeneration"],
    "first_on": ["baptism-christian", "baptism-infant"],
    "members": ["sacraments", "ordinance"],
}

millennium_v = {
    "id": "millennium-views", "kind": "compare", "rowhead": "Question",
    "title": "The thousand years: four views",
    "caption": "All agree that Christ will return bodily and visibly, raise the dead, judge the world and make all things new. They differ over "
               "the thousand years of Revelation 20:1-6 and how it fits the time before and after His coming.",
    "cols": [{"label": "Amillennial"}, {"label": "Postmillennial"}, {"label": "Historic premillennial"}, {"label": "Dispensational premillennial"}],
    "colnote": ["Augustine; Catholic, Orthodox, Lutheran and much Reformed teaching", "Edwards; Hodge; Warfield", "Irenaeus; Justin; Ladd", "Darby; Scofield"],
    "groups": [
        {"label": "The views compared", "rows": [
            ap("The thousand years", None, [[None, "now: Christ reigns from heaven and the saints with Him"],
                [None, "a golden age of the gospel before Christ returns"], [None, "after Christ returns, an earthly reign"],
                [None, "after Christ returns, an earthly reign from Jerusalem"]], "Revelation 20:4"),
            ap("When Christ returns", None, [[None, "after the thousand years, which is now"], [None, "after the thousand years"],
                [None, "before the thousand years"], [None, "before the thousand years, with a rapture first"]], "Revelation 19:11-16"),
            ap("Satan bound", None, [[None, "now, so the nations hear the gospel"], [None, "now, more and more"],
                [None, "at Christ's return"], [None, "at Christ's return"]], "Matthew 12:29; Revelation 20:2-3"),
            ap("The tribulation", None, [[None, "the whole church age, worst at the end"], [None, "mostly past (AD 70) or the church age"],
                [None, "the church goes through it"], [None, "seven years; the church taken out before it"]], "Matthew 24:21"),
            ap("Israel and the church", None, [[None, "one people of God in Christ"], [None, "one people; a great turning of the Jews to Christ"],
                [None, "one people; Israel's promises met in Christ, a turning of the Jews"], [None, "two peoples; Israel's land promises kept in the reign"]],
               "Romans 11:25-26"),
        ]},
    ],
    "views": [
        {"title": "Why the views exist",
         "text": "Revelation is full of symbols, and Revelation 20 is the only passage that speaks of a thousand years. Those who read it as following "
                 "chapter 19 in time place it after Christ's return; those who read it as a new vision of the whole church age place it now. "
                 "The creeds confess only that \"He will come again in glory to judge the living and the dead\", and leave the rest open."},
    ],
    "refs": ["Revelation 20:1-10", "Matthew 24-25", "1 Thessalonians 4:13-5:11", "2 Thessalonians 2:1-12", "Romans 11:25-27"],
    "articles": ["millennium", "millennium-premillennial-view", "millennium-postmillennial-view"],
    "first_on": ["millennium"],
    "members": ["tribulation", "dispensation"],
}
# ── 30. The house of Saul ───────────────────────────────────────────────────────────────────
N = []
n("abiel", "Abiel", 5.2, 0, "1 Samuel 9:1; 14:51")
n("kish", "Kish", 3.2, 1, "1 Samuel 9:1-3", sub=["a Benjamite of", "Gibeah"])
n("ner", "Ner", 8.4, 1, "1 Samuel 14:50-51")
n("ahinoam", "Ahinoam", 2.0, 2, "1 Samuel 14:50", a="", sub=["daughter of", "Ahimaaz"])
n("saul", "Saul", 3.2, 2, "1 Samuel 9-31", sub=["first king of", "Israel"])
n("rizpah", "Rizpah", 7.2, 2, "2 Samuel 3:7; 21:8-11", sub=["concubine; kept", "watch (21:10)"])
n("abner", "Abner", 8.4, 2, "1 Samuel 14:50; 2 Samuel 3:27", sub=["Saul's cousin,", "army commander"])
n("jonathan", "Jonathan", 0.4, 3, "1 Samuel 14:49; 18:1-4", sub=["David's friend;", "fell at Gilboa"])
n("abinadab", "Abinadab", 1.5, 3, "1 Chronicles 8:33; 1 Samuel 31:2", sub=["fell at", "Gilboa"])
n("malchi-shua", "Malchishua", 2.6, 3, "1 Samuel 14:49; 31:2", sub=["fell at", "Gilboa"])
n("ish-bosheth", "Ish-bosheth", 3.7, 3, "2 Samuel 2:8-10; 4:5-7", sub=["Esh-baal; reigned", "two years"])
n("merab", "Merab", 4.8, 3, "1 Samuel 18:17-19", sub=["given to", "Adriel"])
n("michal", "Michal", 5.9, 3, "1 Samuel 18:20-27; 2 Samuel 6:20-23", sub=["David's wife;", "no child"])
n("armoni", "Armoni", 7.0, 3, "2 Samuel 21:8-9", sub=["handed to the", "Gibeonites"])
n("mephibosheth-r", "Mephibosheth", 8.1, 3, "2 Samuel 21:8-9", a="", sub=["Rizpah's son;", "handed over"])
n("mephibosheth", "Mephibosheth", 0.4, 4, "2 Samuel 4:4; 9:1-13", sub=["Merib-baal; lame;", "ate at David's table"])
n("mica", "Mica", 0.4, 5, "2 Samuel 9:12; 1 Chronicles 8:34-35", a="", sub=["the line goes on", "(1 Chr 8:35-40)"])
for x in N: x["tone"] = "saul" if x["k"] in ("kish", "saul", "jonathan", "abinadab", "malchi-shua", "ish-bosheth", "mephibosheth", "mica") else None
saul_house = {
    "id": "house-of-saul", "kind": "tree",
    "title": "The house of Saul",
    "caption": "Saul's family, from 1 Samuel 14:49-51, 1 Chronicles 8:33-34 and 2 Samuel. Saul, Jonathan, Abinadab and Malchishua fell together on "
               "Mount Gilboa (1 Samuel 31:2-6). Abner made Ish-bosheth king over Israel for two years (2 Samuel 2:8-10) until he was murdered (4:5-7). "
               "David spared Jonathan's lame son Mephibosheth \"for the sake of Jonathan\" (9:1) and had him eat at his table, but handed Rizpah's two "
               "sons and Merab's five sons to the Gibeonites (21:8-9). 1 Samuel 14:49 names a son Ishvi, usually taken to be Ish-bosheth, called "
               "Esh-baal in Chronicles. Chronicles also calls Ner the father of Kish (8:33), where Samuel makes them brothers (14:51): the names "
               "may skip a generation, or there may be two men called Ner. The line of Saul then runs on through Mica (1 Chronicles 8:35-40).",
    "unit": [118, 84], "box": [110, 58],
    "nodes": N,
    "families": [{"from": "abiel", "to": ["kish", "ner"]}, {"from": "kish", "to": ["saul"]}, {"from": "ner", "to": ["abner"]},
                 {"from": "saul", "to": ["jonathan", "abinadab", "malchi-shua", "ish-bosheth", "merab", "michal"]},
                 {"from": "rizpah", "to": ["armoni", "mephibosheth-r"]}, {"from": "jonathan", "to": ["mephibosheth"]}, {"from": "mephibosheth", "to": ["mica"]}],
    "marriages": [["ahinoam", "saul"], ["saul", "rizpah"]],
    "refs": ["1 Samuel 14:49-51", "1 Samuel 31", "2 Samuel 2-4", "2 Samuel 9", "2 Samuel 21:1-14", "1 Chronicles 8:33-40"],
    "links": [{"label": "The house of David", "href": "biblepedia/?cat=diagrams#diagram-house-of-david"}],
    "articles": ["saul", "jonathan", "ish-bosheth", "mephibosheth", "rizpah", "abner"],
    "first_on": ["saul"],
}

# ── 31. The offerings of Leviticus 1-7 ──────────────────────────────────────────────────────
def of(who, a, cells, note=None): return {"who": who, "a": a if has(a) else None, "cells": cells, **({"note": note} if note else {})}
offerings = {
    "id": "five-offerings", "kind": "compare", "rowhead": "Offering",
    "title": "The five offerings of Leviticus",
    "caption": "Leviticus 1-7 sets out five kinds of offering. Read across a row to see what was brought, how much went up in smoke on the altar, "
               "and who ate the rest. Read down a column and the pattern shows: the burnt offering went wholly to God, the peace offering was shared "
               "in a meal with the worshipper, and the sin and guilt offerings dealt with sin and its debt.",
    "cols": [{"label": "Given", "ref": "Leviticus 1-7"}, {"label": "Brought", "ref": "Leviticus 1-5"}, {"label": "On the altar", "ref": "Leviticus 3:16"},
             {"label": "Eaten by", "ref": "Leviticus 6-7"}, {"label": "For", "ref": "Leviticus 17:11"}],
    "colnote": ["by choice or required", "the gift", "burned to the LORD", "who shared the rest", "what it dealt with"],
    "groups": [
        {"label": "Pleasing aroma: offerings of devotion", "rows": [
            of("Burnt offering", "burnt-offering", [[None, "by choice"], [None, "a male without blemish: bull, ram or goat, or doves for the poor"],
               [None, "all of it, except the skin (1:9; 7:8)"], [None, "no one; the priest kept the skin"], [None, "atonement, and the whole self given to God (1:4)"]],
               "Leviticus 1; 6:8-13"),
            of("Grain offering", "meat-offering", [[None, "by choice"], [None, "fine flour with oil and frankincense, or baked cakes; no yeast or honey"],
               [None, "a handful, the \"memorial portion\" (2:2)"], [None, "the priests (6:16)"], [None, "thanks and dedication; it went with the burnt offering"]],
               "Leviticus 2; 6:14-23 (the KJV's \"meat offering\")"),
            of("Peace offering", None, [[None, "by choice: thanks, a vow, or freely"], [None, "a male or female without blemish from the herd or flock"],
               [None, "the fat and the kidneys: \"All the fat is the LORD's\" (3:16)"], [None, "the priest (breast and thigh) and the worshipper's household"],
               [None, "fellowship with God, eaten as a meal before Him"]], "Leviticus 3; 7:11-34"),
        ]},
        {"label": "Atonement: offerings for sin", "rows": [
            of("Sin offering", "sin-offering", [[None, "required"], [None, "by rank: a bull for the high priest or nation, a goat for a leader, a female goat or lamb, doves or flour"],
               [None, "the fat; the blood put on the altar's horns"], [None, "the priests, unless its blood entered the holy place: then burned outside the camp (4:12; 6:30)"],
               [None, "cleansing from unintentional sin"]], "Leviticus 4:1-5:13; 6:24-30"),
            of("Guilt offering", "trespass-offering", [[None, "required"], [None, "a ram without blemish, \"of proper value\" (5:15)"],
               [None, "the fat"], [None, "the priests (7:6)"], [None, "a wrong against the holy things or a neighbour: repay it, plus a fifth"]],
               "Leviticus 5:14-6:7; 7:1-7 (KJV \"trespass offering\")"),
        ]},
    ],
    "views": [
        {"title": "Fulfilled in Christ",
         "text": "Hebrews reads the whole system as \"a shadow of the good things to come\" (Hebrews 10:1): \"it is impossible for the blood of bulls "
                 "and goats to take away sins\" (10:4). Christ \"offered for all time one sacrifice for sins\" (10:12). He gave Himself wholly, as the "
                 "burnt offering (Ephesians 5:2); He was made sin for us, as the sin offering (2 Corinthians 5:21); He made peace through His blood "
                 "(Colossians 1:20); and His life was given as a guilt offering (Isaiah 53:10)."},
    ],
    "refs": ["Leviticus 1-7", "Leviticus 17:11", "Hebrews 10:1-18"],
    "articles": ["offering", "sacrifices", "burnt-offering", "sin-offering", "trespass-offering", "meat-offering"],
    "first_on": ["offering", "sacrifices"],
    "members": ["drink-offering", "heave-offering", "altar"],
}

# ── 32. The Jewish parties of Jesus' day ────────────────────────────────────────────────────
def pa(who, a, cells, note=None): return {"who": who, "a": a if has(a) else None, "cells": cells, **({"note": note} if note else {})}
parties = {
    "id": "jewish-parties", "kind": "compare", "rowhead": "Party",
    "title": "Pharisees, Sadducees and the other parties",
    "caption": "The main Jewish groups of the New Testament age, side by side. The New Testament tells us most about the Pharisees and Sadducees; "
               "Josephus, the Jewish historian of the first century, describes the Essenes and the movement behind the Zealots "
               "(Antiquities 18.1.2-6; Jewish War 2.8.2-14).",
    "cols": [{"label": "Resurrection", "ref": "Acts 23:8"}, {"label": "Angels and spirits", "ref": "Acts 23:8"}, {"label": "Tradition", "ref": "Mark 7:3"},
             {"label": "Rome", "ref": "Matthew 22:17"}, {"label": "In the New Testament", "ref": "Matthew 22:15-34"}],
    "colnote": ["of the body", "", "the elders' oral law", "toward its rule", "where they appear"],
    "groups": [
        {"label": "The parties", "rows": [
            pa("Pharisees", "pharisees", [[None, "yes"], [None, "yes"], [None, "kept it as binding, with the written law"], [None, "endured it"],
                [None, "Jesus' chief critics; Nicodemus, Gamaliel and Paul were Pharisees (Philippians 3:5)"]], "the popular teachers of the synagogues"),
            pa("Sadducees", "sadducees", [[None, "no (Mark 12:18)"], [None, "no"], [None, "rejected it; held to the written law"], [None, "worked with it"],
                [None, "the high priests' party; questioned Jesus on the resurrection; arrested the apostles (Acts 5:17)"]], "the priestly aristocracy of the temple"),
            pa("Essenes", "essenes", [[None, "the soul lives on (Josephus)"], [None, "yes"], [None, "their own strict rules"], [None, "withdrew from public life"],
                [None, "not named; many link them with the Dead Sea Scrolls"]], "communities apart, strict in purity"),
            pa("Zealots", "zealots", [[None, "yes, as the Pharisees"], [None, "yes"], [None, "as the Pharisees"], [None, "resisted it, by force"],
                [None, "Simon the Zealot, an apostle (Luke 6:15); compare Judas the Galilean (Acts 5:37)"]], "rebels for God's rule alone"),
            pa("Herodians", "herodians", [[None, "—"], [None, "—"], [None, "—"], [None, "backed Herod's house under Rome"],
                [None, "plotted with the Pharisees against Jesus (Mark 3:6; 12:13)"]], "a political party more than a school"),
        ]},
    ],
    "views": [
        {"title": "What Jesus said to them",
         "text": "To the Sadducees: \"You are mistaken because you do not know the Scriptures or the power of God\" (Matthew 22:29). To the Pharisees, "
                 "He rebuked them for setting aside the command of God \"to maintain your own tradition\" (Mark 7:9), yet told the crowds to do what they taught from "
                 "Moses' seat but not what they did (Matthew 23:2-3). Paul used the divide over the resurrection in front of the Sanhedrin (Acts 23:6-9)."},
    ],
    "refs": ["Matthew 22:15-46", "Mark 7:1-13", "Acts 23:6-9"],
    "articles": ["pharisees", "sadducees", "essenes", "zealots", "herodians"],
    "first_on": ["pharisees", "sadducees", "essenes", "zealots", "herodians"],
    "members": ["sanhedrin", "scribes", "josephus", "tradition", "resurrection"],
}

# ── 33. The Ten Commandments, and how they are numbered ─────────────────────────────────────
def tc(who, cells, note=None): return {"who": who, "a": None, "cells": cells, **({"note": note} if note else {})}
commandments = {
    "id": "ten-commandments-numbered", "kind": "compare", "rowhead": "The words (Exodus 20)",
    "title": "The Ten Commandments, numbered three ways",
    "caption": "Scripture calls them \"the Ten Commandments\", literally \"the ten words\" (Exodus 34:28; Deuteronomy 4:13), but does not number "
               "them. Three ways of counting came down from early times. The words are the same in all three; only the dividing lines move. "
               "Each column gives that tradition's number, and the last column shows where it divides the two tablets.",
    "cols": [{"label": "Jewish", "ref": "Talmud; Exodus 20:2"}, {"label": "Orthodox, Reformed and most Protestants", "ref": "Philo; Josephus"},
             {"label": "Catholic and Lutheran", "ref": "Augustine"}],
    "colnote": ["the first word is God's self-introduction", "two commands about God are kept apart", "the two coveting commands are kept apart"],
    "groups": [
        {"label": "Toward God", "rows": [
            tc("\"I am the LORD your God, who brought you out of the land of Egypt\" (20:2)", [[1, ""], [None, "the preface"], [None, "the preface"]]),
            tc("\"You shall have no other gods before Me\" (20:3)", [[2, "with the next"], [1, ""], [1, "with the next"]]),
            tc("\"You shall not make for yourself an idol\" (20:4-6)", [[2, ""], [2, ""], [1, ""]]),
            tc("\"You shall not take the name of the LORD your God in vain\" (20:7)", [[3, ""], [3, ""], [2, ""]]),
            tc("\"Remember the Sabbath day by keeping it holy\" (20:8-11)", [[4, ""], [4, "end of the first tablet"], [3, "end of the first tablet"]]),
        ]},
        {"label": "Toward one's neighbour", "rows": [
            tc("\"Honor your father and mother\" (20:12)", [[5, ""], [5, ""], [4, ""]], "the first command with a promise (Ephesians 6:2)"),
            tc("\"You shall not murder\" (20:13)", [[6, ""], [6, ""], [5, ""]]),
            tc("\"You shall not commit adultery\" (20:14)", [[7, ""], [7, ""], [6, ""]]),
            tc("\"You shall not steal\" (20:15)", [[8, ""], [8, ""], [7, ""]]),
            tc("\"You shall not bear false witness against your neighbor\" (20:16)", [[9, ""], [9, ""], [8, ""]]),
            tc("\"You shall not covet your neighbor's house\" (20:17a)", [[10, "with the next"], [10, "with the next"], [10, "9 in Deuteronomy's order"]]),
            tc("\"You shall not covet your neighbor's wife … or anything that belongs to your neighbor\" (20:17b)", [[10, ""], [10, ""], [9, "in Deuteronomy's order (5:21)"]]),
        ]},
    ],
    "views": [
        {"title": "Why the counting differs",
         "text": "The Jewish count makes God's opening words the first \"word\", because the law begins with grace: He saved them before He commanded "
                 "them. Philo and Josephus in the first century kept \"no other gods\" and \"no idol\" apart, as the Orthodox and Reformed do. Augustine "
                 "joined them, as the worship of God alone, and split the coveting command, following Deuteronomy 5:21, which names the wife first and "
                 "uses a different verb for her. Lutherans kept Augustine's count. No count adds or removes a word."},
        {"title": "The two tablets",
         "text": "The law was written on \"the two tablets of the Testimony, tablets of stone\" (Exodus 31:18). Jesus summed it up in two commands: love God with all your heart, and "
                 "love your neighbour as yourself (Matthew 22:37-40). Most traditions divide the tablets the same way: duties toward God, then toward "
                 "one's neighbour, beginning with honouring parents."},
    ],
    "refs": ["Exodus 20:1-17", "Deuteronomy 5:6-21", "Matthew 22:37-40", "Romans 13:9"],
    "articles": ["ten-commandments", "decalogue"],
    "first_on": ["ten-commandments", "decalogue"],
    "members": ["law", "sabbath", "idolatry", "covetousness", "commandment"],
}

# ── 34. The ten plagues: three cycles of three, and the last ────────────────────────────────
def pl(who, a, cells, note=None): return {"who": who, "a": a if has(a) else None, "cells": cells, **({"note": note} if note else {})}
plagues = {
    "id": "ten-plagues", "kind": "compare", "rowhead": "Plague",
    "title": "The ten plagues: three cycles of three, and the last",
    "caption": "Exodus tells the first nine plagues in three rounds of three, each built the same way. The first of each round is announced to "
               "Pharaoh in the morning by the water; the second is announced at his palace; the third comes with no warning at all. As the rounds go "
               "on, Egypt's magicians fail, and God spares Goshen, where Israel lived. The tenth stands alone.",
    "cols": [{"label": "Warning", "ref": "Exodus 7:15; 8:1; 8:16"}, {"label": "The magicians", "ref": "Exodus 8:18-19"},
             {"label": "Israel spared", "ref": "Exodus 8:22-23"}, {"label": "Pharaoh", "ref": "Exodus 8:15"}],
    "colnote": ["how it was announced", "copied it, or could not", "Goshen set apart", "what he did"],
    "groups": [
        {"label": "First round", "rows": [
            pl("1. Water to blood", None, [[None, "in the morning, at the Nile (7:15)"], [None, "copied it (7:22)"], [None, "—"], [None, "his heart was hardened"]], "Exodus 7:14-25"),
            pl("2. Frogs", None, [[None, "at the palace: \"Go to Pharaoh\" (8:1)"], [None, "copied it (8:7)"], [None, "—"], [None, "asked for prayer, then hardened his heart (8:15)"]], "Exodus 8:1-15"),
            pl("3. Gnats", None, [[None, "none (8:16)"], [None, "could not: \"This is the finger of God\" (8:19)"], [None, "—"], [None, "his heart was hardened"]], "Exodus 8:16-19"),
        ]},
        {"label": "Second round", "rows": [
            pl("4. Flies", None, [[None, "in the morning, at the water (8:20)"], [None, "—"], [None, "yes: \"I will make a distinction\" (8:22-23)"], [None, "offered terms, then hardened his heart (8:32)"]], "Exodus 8:20-32"),
            pl("5. Livestock die", None, [[None, "at the palace (9:1)"], [None, "—"], [None, "yes: not one of Israel's died (9:6)"], [None, "his heart was hard"]], "Exodus 9:1-7"),
            pl("6. Boils", None, [[None, "none (9:8)"], [None, "struck down: could not stand before Moses (9:11)"], [None, "—"], [None, "the LORD hardened his heart (9:12)"]], "Exodus 9:8-12"),
        ]},
        {"label": "Third round", "rows": [
            pl("7. Hail", None, [[None, "in the morning (9:13)"], [None, "—"], [None, "yes: no hail in Goshen (9:26)"], [None, "\"I have sinned\" (9:27), then hardened his heart"]], "Exodus 9:13-35"),
            pl("8. Locusts", None, [[None, "at the palace (10:1-3)"], [None, "—"], [None, "—"], [None, "his officials begged him; he relented, then refused"]], "Exodus 10:1-20"),
            pl("9. Darkness", None, [[None, "none (10:21)"], [None, "—"], [None, "yes: \"all the Israelites had light\" (10:23)"], [None, "threatened Moses with death (10:28)"]], "Exodus 10:21-29"),
        ]},
        {"label": "The last", "rows": [
            pl("10. The firstborn die", "passover", [[None, "announced to Pharaoh's face (11:4-8)"], [None, "—"], [None, "yes: the Passover lamb's blood on the doorposts (12:13)"], [None, "let Israel go (12:31)"]], "Exodus 11-12"),
        ]},
    ],
    "views": [
        {"title": "Against the gods of Egypt",
         "text": "God said, \"I will execute judgment against all the gods of Egypt. I am the LORD\" (Exodus 12:12; Numbers 33:4). Many link single plagues "
                 "with single Egyptian gods: the Nile with Hapi, the frogs with Heqet, the darkness with the sun-god Ra. Those pairings are a proposal "
                 "by modern readers, not something Exodus spells out; the text says only that the judgment fell on them all."},
        {"title": "Who hardened Pharaoh's heart",
         "text": "Exodus says both: Pharaoh hardened his own heart (8:15, 32) and the LORD hardened it (9:12; 10:20), as He had said He would (4:21). "
                 "Paul cites it to show God's freedom in mercy and judgment (Romans 9:17-18)."},
    ],
    "refs": ["Exodus 7-12", "Psalm 105:26-38", "Romans 9:17-18"],
    "articles": ["plagues-of-egypt", "plagues-the-ten"],
    "first_on": ["plagues-of-egypt", "plagues-the-ten"],
    "members": ["pharaoh", "goshen", "magicians", "moses", "aaron"],
}

# ── 35. Lifespans from Adam to Abraham (Genesis 5 and 11) ───────────────────────────────────
# Years counted from Adam's creation, from the Hebrew (Masoretic) numbers, worked out here from each father's age at his son's birth.
_LINE = [("Adam", "adam", 0, 130, 930, "Genesis 5:3-5"), ("Seth", "seth", 1, 105, 912, "Genesis 5:6-8"), ("Enosh", "enos", 2, 90, 905, "Genesis 5:9-11"),
         ("Kenan", "cainan", 3, 70, 910, "Genesis 5:12-14"), ("Mahalalel", "mahalaleel", 4, 65, 895, "Genesis 5:15-17"),
         ("Jared", "jared", 5, 162, 962, "Genesis 5:18-20"), ("Enoch", "enoch", 6, 65, 365, "Genesis 5:21-24"),
         ("Methuselah", "methuselah", 7, 187, 969, "Genesis 5:25-27"), ("Lamech", "lamech", 8, 182, 777, "Genesis 5:28-31"),
         ("Noah", "noah", 9, 502, 950, "Genesis 5:32; 9:29")]
_POST = [("Shem", "shem", 100, 600, "Genesis 11:10-11"), ("Arphaxad", "arphaxad", 35, 438, "Genesis 11:12-13"), ("Shelah", "shelah", 30, 433, "Genesis 11:14-15"),
         ("Eber", "eber", 34, 464, "Genesis 11:16-17"), ("Peleg", "peleg", 30, 239, "Genesis 11:18-19"), ("Reu", "reu", 32, 239, "Genesis 11:20-21"),
         ("Serug", "serug", 30, 230, "Genesis 11:22-23"), ("Nahor", "nahor", 29, 148, "Genesis 11:24-25"), ("Terah", "terah", 70, 205, "Genesis 11:26, 32"),
         ("Abraham", "abraham", 100, 175, "Genesis 11:26; 25:7"), ("Isaac", "isaac", 60, 180, "Genesis 21:5; 35:28")]
_born, _pre, _post = 0, [], []
for name, a, _i, son_at, span, ref in _LINE:
    _pre.append(br(_born, _born + span, f"{name} {span}", ref, a)); noah_born = _born; _born += son_at
# Shem was born when Noah was 502: "two years after the flood, when Shem was 100" (11:10), and the flood came in Noah's 600th year (7:6).
FLOOD = 1656
_born = noah_born + 502
for name, a, son_at, span, ref in _POST:
    _post.append(br(_born, _born + span, f"{name} {span}", ref, a)); _born += son_at
assert _pre[7]["to"] == FLOOD, "Methuselah dies in the flood year"
lifespans = {
    "id": "lifespans-adam-to-abraham", "kind": "timeline",
    "title": "Lifespans from Adam to Abraham",
    "caption": "Every man of Genesis 5 and 11 as a bar from birth to death, counted from Adam's creation with the Hebrew text's numbers. Read down a "
               "year and you see who was alive together: Adam lived into Lamech's life, Methuselah died in the year of the flood, Noah lived until "
               "Abraham was about 58, and Shem outlived Abraham. The number after each name is his age at death.",
    "from": 0, "to": 2230, "tick": 100, "k": 0.48, "lab": 96, "years": "Year",
    "rows": [
        {"label": "Genesis 5", "bars": _pre},
        {"label": "Genesis 11", "bars": _post},
        {"label": "Events", "marks": [mk(930, "Adam dies", "Lamech is 56", "Genesis 5:5"), mk(987, "Enoch taken", "\"God had taken him away\"", "Genesis 5:24", "enoch"),
                                      mk(FLOOD, "The flood", "Noah is 600", "Genesis 7:6", "flood"),
                                      mk(2023, "Abram leaves Haran", "aged 75", "Genesis 12:4", "abraham")]},
    ],
    "views": [
        {"title": "Three sets of numbers",
         "text": "The Greek Septuagint and the Samaritan Pentateuch give some of these fathers different ages at their sons' births. The Septuagint adds "
                 "well over a thousand years before Abraham and puts an extra Cainan in Genesis 11, whom Luke also names (Luke 3:36). This chart follows the "
                 "Hebrew text, as most English Bibles do."},
        {"title": "Can the years be added up?",
         "text": "Ussher added them to reach creation in 4004 BC. Many others, from the Reformers' time to now, hold that the lists may skip generations, "
                 "as Matthew 1 does, so that \"father of\" can mean \"ancestor of\". Ussher also took Abram to be born when Terah was 130, reading "
                 "Genesis 11:26 with 11:32 and Acts 7:4; this chart puts his birth at Terah's 70, as 11:26 reads at first sight."},
    ],
    "refs": ["Genesis 5", "Genesis 11:10-32", "Luke 3:34-38"],
    "articles": ["antediluvians", "genealogy", "methuselah"],
    "first_on": ["antediluvians"],
}

# ── 36. Between the Testaments ──────────────────────────────────────────────────────────────
# Years BC negative. Dates are the usual ones (about), from Josephus, 1 Maccabees and the Greek historians.
between = {
    "id": "between-the-testaments", "kind": "timeline",
    "title": "Between the Testaments",
    "caption": "The four hundred years between Malachi and the birth of Christ, to scale. The Bible names no prophet in these years, but Daniel "
               "had foretold them (Daniel 8 and 11), and the world the Gospels open on was made in them: the Greek language, the Septuagint, "
               "the synagogue, the Pharisees and Sadducees, Herod, and Rome. Dates are BC and about.",
    "from": -540, "to": 10, "tick": 50, "k": 1.95, "lab": 104,
    "rows": [
        {"label": "Rulers", "bars": [br(-539, -332, "Persia", "Ezra 1:1-3", "persia", "persia"),
                                     br(-332, -301, "Alexander and his generals", "Daniel 8:5-8, 21-22", "alexander-the-great", "greek"),
                                     br(-301, -198, "The Ptolemies of Egypt", "Daniel 11:5-6", "ptolemaeus-or-ptolemy", "greek"),
                                     br(-198, -142, "The Seleucids of Syria", "Daniel 11:7-35", "seleucid-empire", "greek"),
                                     br(-142, -63, "The Hasmoneans, free", "1 Maccabees 13:41-42", "maccabees", "hasmonean"),
                                     br(-63, 10, "Rome", "Luke 2:1", None, "rome"),
                                     br(-37, -4, "Herod the Great", "Matthew 2:1", "herod", "herod")]},
        {"label": "Events", "marks": [mk(-516, "Temple rebuilt", "", "Ezra 6:15", None, "persia"),
                                      mk(-445, "Nehemiah's wall", "", "Nehemiah 6:15"),
                                      mk(-430, "Malachi", "the last prophet (about)", "Malachi 4:5-6", "malachi"),
                                      mk(-332, "Alexander takes Judea", "", "Daniel 8:21", "alexander-the-great", "greek"),
                                      mk(-250, "The Septuagint begun", "the Law in Greek, at Alexandria", "Acts 15:21", "septuagint", "greek"),
                                      mk(-167, "Antiochus defiles the temple", "", "Daniel 11:31", "antiochus", "greek"),
                                      mk(-164, "The temple rededicated", "the Feast of Dedication (John 10:22)", "John 10:22", None, "hasmonean"),
                                      mk(-63, "Pompey takes Jerusalem", "", "Luke 2:1", None, "rome"),
                                      mk(-20, "Herod rebuilds the temple", "\"forty-six years\" (John 2:20)", "John 2:20", "temple-herods", "herod"),
                                      mk(-5, "Jesus born", "before Herod died", "Matthew 2:1", "jesus-christ", "herod")]},
    ],
    "views": [
        {"title": "Daniel's foresight",
         "text": "Daniel 8 and 11 describe these centuries in detail: a goat from the west that breaks the ram of Persia, its great horn broken and "
                 "replaced by four (8:5-8, 21-22), the kings of the south and north (11:5-35), and one who would \"desecrate the temple fortress\" "
                 "and set up \"the abomination of desolation\" (11:31). The church fathers read these as Alexander, the Ptolemies and Seleucids, and "
                 "Antiochus Epiphanes, whom Jesus took as a pattern of what was still to come (Matthew 24:15)."},
        {"title": "\"When the fullness of time had come\"",
         "text": "Paul says God sent His Son at the right moment (Galatians 4:4). These years prepared it: one language across the empire, the "
                 "Scriptures in that language, synagogues in every city (Acts 15:21), Roman roads and peace, and a people waiting for the Messiah "
                 "(Luke 2:25, 38)."},
    ],
    "refs": ["Daniel 8", "Daniel 11:1-35", "John 10:22", "Galatians 4:4"],
    "links": [{"label": "The timeline: between the Testaments", "href": "timeline/?era=intertestamental"}],
    "articles": ["between-the-testaments", "seleucid-empire", "intertestamental-period"],
    "first_on": ["between-the-testaments"],
}

# ── 37. The Hasmoneans ──────────────────────────────────────────────────────────────────────
N = []
n("mattathias", "Mattathias", 4.0, 0, "1 Maccabees 2:1-70", sub=["priest of Modein;", "began the revolt"])
n("john-gaddi", "John", 0, 1, "1 Maccabees 2:2; 9:36", a="", sub=["called Gaddi"])
n("simon-thassi", "Simon", 1.2, 1, "1 Maccabees 13-16", a="", sub=["ruler and high", "priest, 142-135"])
n("judas-maccabaeus", "Judas", 2.6, 1, "1 Maccabees 3:1-9:22", sub=["\"the Maccabee\";", "retook the temple"])
n("eleazar-avaran", "Eleazar", 4.0, 1, "1 Maccabees 6:43-46", a="", sub=["crushed under", "an elephant"])
n("jonathan-apphus", "Jonathan", 5.2, 1, "1 Maccabees 9:23-12:53", a="", sub=["high priest,", "152-143"])
n("john-hyrcanus", "John Hyrcanus", 1.2, 2, "1 Maccabees 16:23-24; Josephus", a="", sub=["ruler and high", "priest, 135-104"])
n("aristobulus-i", "Aristobulus I", 0.4, 3, "Josephus, Antiquities 13.11", a="", sub=["first to call", "himself king"])
n("alexander-jannaeus", "Alexander Jannaeus", 1.8, 3, "Josephus, Antiquities 13.12-15", a="", sub=["king,", "103-76"])
n("salome-alexandra", "Salome Alexandra", 3.1, 3, "Josephus, Antiquities 13.16", a="", sub=["his widow; queen,", "76-67"])
n("hyrcanus-ii", "Hyrcanus II", 1.0, 4, "Josephus, Antiquities 14", a="", sub=["high priest;", "Rome's man"])
n("aristobulus-ii", "Aristobulus II", 2.6, 4, "Josephus, Antiquities 14", a="", sub=["fought his brother;", "taken by Pompey"])
n("alexandra-h", "Alexandra", 1.0, 5, "Josephus, Antiquities 15.2", a="", sub=["Hyrcanus's", "daughter"])
n("alexander-h", "Alexander", 2.2, 5, "Josephus, Antiquities 14.4", a="", sub=["son of", "Aristobulus"])
n("antigonus", "Antigonus", 3.5, 5, "Josephus, Antiquities 14.13-16", a="", sub=["last Hasmonean", "king, 40-37"])
n("mariamne", "Mariamne", 1.6, 6, "Josephus, Antiquities 15.7", a="", sub=["married Herod;", "put to death"])
n("herod-the-great", "Herod the Great", 3.0, 6, "Matthew 2:1", a="herod", sub=["king of Judea", "37-4 BC"])
for x in N: x["tone"] = None if x["k"] == "herod-the-great" else "levi"
hasmoneans = {
    "id": "hasmoneans", "kind": "tree",
    "title": "The Hasmoneans: from the Maccabees to Herod",
    "caption": "The priestly family that led the revolt against Antiochus Epiphanes and then ruled Judea for about eighty years. Mattathias's five "
               "sons are named in 1 Maccabees 2:2-5; Judas, called the Maccabee (\"the hammer\"), gave the family its popular name. Simon won "
               "independence in 142 BC (1 Maccabees 13:41-42), and his descendants took the title of king. Their kingdom fell into civil war between "
               "two brothers, and Pompey took Jerusalem for Rome in 63 BC. Herod the Great then married Mariamne, the last princess of the line, "
               "to give his throne legitimacy, and later had her killed. Dates are BC and about. Beyond 1 Maccabees the source is Josephus. "
               "1 and 2 Maccabees are Scripture for Catholics and the Orthodox, and history for Protestants.",
    "unit": [118, 84], "box": [112, 58],
    "nodes": N,
    "families": [{"from": "mattathias", "to": ["john-gaddi", "simon-thassi", "judas-maccabaeus", "eleazar-avaran", "jonathan-apphus"]},
                 {"from": "simon-thassi", "to": ["john-hyrcanus"]}, {"from": "john-hyrcanus", "to": ["aristobulus-i", "alexander-jannaeus"]},
                 {"from": "alexander-jannaeus", "to": ["hyrcanus-ii", "aristobulus-ii"]}, {"from": "hyrcanus-ii", "to": ["alexandra-h"]},
                 {"from": "aristobulus-ii", "to": ["alexander-h", "antigonus"]}, {"from": "alexandra-h", "to": ["mariamne"]}],
    "marriages": [["alexander-jannaeus", "salome-alexandra"], ["alexandra-h", "alexander-h"], ["mariamne", "herod-the-great"]],
    "refs": ["1 Maccabees 2:1-5", "1 Maccabees 13:41-42", "Daniel 11:32-35", "John 10:22"],
    "links": [{"label": "The Herods", "href": "biblepedia/?cat=diagrams#diagram-herods"}],
    "articles": ["maccabees", "mattathias", "judas-maccabaeus", "maccabees-books-of", "aristobulus"],
    "first_on": ["maccabees", "mattathias", "judas-maccabaeus"],
}

# ── 38. Judea under Rome: emperors, Herods and governors ────────────────────────────────────
rome = {
    "id": "judea-under-rome", "kind": "timeline",
    "title": "Judea under Rome: emperors, Herods and governors",
    "caption": "Who ruled the land of the New Testament, from Herod the Great to the fall of the temple, to scale. After Herod his kingdom was split "
               "among three sons (Luke 3:1). Judea itself came under Roman governors in AD 6, except for three years under Herod Agrippa I. "
               "Dates are about, from Josephus and the Roman historians; Pilate's and Felix's terms are uncertain by a year or two.",
    "from": -40, "to": 72, "tick": 10, "k": 9.2, "lab": 104,
    "rows": [
        {"label": "Emperors", "bars": [br(-27, 14, "Augustus", "Luke 2:1", "augustus", "rome"), br(14, 37, "Tiberius", "Luke 3:1", "tiberius", "rome"),
                                       br(37, 41, "Caligula", "", None, "rome"), br(41, 54, "Claudius", "Acts 11:28; 18:2", "claudius", "rome"),
                                       br(54, 68, "Nero", "Acts 25:11", "nero", "rome"), br(69, 72, "Vespasian", "", None, "rome")]},
        {"label": "Herods", "bars": [br(-37, -4, "Herod the Great", "Matthew 2:1-19", "herod", "herod"),
                                     br(-4, 6, "Archelaus (Judea)", "Matthew 2:22", "archelaus", "herod"),
                                     br(-4, 39, "Antipas (Galilee)", "Luke 3:1; 23:7", "herod-antipas", "herod"),
                                     br(-4, 34, "Philip (the north-east)", "Luke 3:1", "philip", "herod"),
                                     br(41, 44, "Agrippa I (all the land)", "Acts 12:1-23", "herod-agrippa-i", "herod"),
                                     br(48, 72, "Agrippa II (the north)", "Acts 25:13-26:32", "herod-arippa-ii", "herod")]},
        {"label": "Governors of Judea", "bars": [br(6, 15, "Coponius and others", "", None, "governor"), br(15, 26, "Gratus", "", None, "governor"),
                                                 br(26, 36, "Pontius Pilate", "Luke 3:1; Matthew 27:2", "pontius-pilate", "governor"),
                                                 br(36, 41, "Marcellus, Marullus", "", None, "governor"),
                                                 br(44, 52, "Fadus, Alexander, Cumanus", "", None, "governor"),
                                                 br(52, 59, "Felix", "Acts 23:24-24:27", "felix", "governor"),
                                                 br(59, 62, "Festus", "Acts 25:1-26:32", "porcius-festus", "governor"),
                                                 br(62, 66, "Albinus, Florus", "", None, "governor")]},
        {"label": "Events", "marks": [mk(-5, "Jesus born", "", "Matthew 2:1", "jesus-christ"), mk(29, "John the Baptist", "Tiberius's 15th year", "Luke 3:1-3", "john-the-baptist"),
                                      mk(33, "The cross", "AD 30 or 33", "Luke 23:1-25", "crucifixion", "governor"),
                                      mk(49, "Jews expelled from Rome", "", "Acts 18:2", "claudius"), mk(60, "Paul appeals to Caesar", "", "Acts 25:11", "paul", "governor"),
                                      mk(70, "The temple destroyed", "", "Luke 21:5-6", "temple-herods", "rome")]},
    ],
    "refs": ["Luke 2:1-2", "Luke 3:1-2", "Acts 12:1-23", "Acts 24-26"],
    "links": [{"label": "The Herods' family tree", "href": "biblepedia/?cat=diagrams#diagram-herods"}],
    "articles": ["procurator", "governor", "herodian-dynasty", "pontius-pilate"],
    "first_on": ["procurator", "governor"],
}

# ── 61. Who was alive in Jesus' day ─────────────────────────────────────────────────────────
def lb(f, t, label, ref, a=None, tone=None, pre=None, post=None):
    """A lifespan bar: solid from..to where a source shows the person alive; pre/post draw a faint range or early tradition."""
    return {**br(f, t, label, ref, a, tone), **({"pre": pre} if pre is not None else {}), **({"post": post} if post is not None else {})}
alive_in_jesus_day = {
    "id": "alive-in-jesus-day", "kind": "timeline",
    "title": "Who was alive in Jesus' day",
    "caption": "The people of the Gospels and Acts beside the rulers and writers of their time, to scale. A solid bar runs through the years the "
               "Bible or a record of the time shows the person alive; a faint end is a range of dates or what early tradition says. Few births "
               "are known, so most bars begin where the sources first meet the person, and Pilate and Caiaphas are known only in office. Read "
               "down any year to see who lived together: Annas, high priest when Jesus was a boy and a youth, still held power at His trial (John 18:13); "
               "Josephus, born a few years after the cross, recorded the death of James, the Lord's brother; and Seneca, Nero's tutor, was the "
               "brother of Gallio, who threw out the case against Paul at Corinth (Acts 18:12-17).",
    "from": -75, "to": 102, "tick": 10, "k": 5.6, "lab": 120,
    "rows": [
        {"label": "Rulers", "bars": [lb(-63, 14, "Augustus", "Luke 2:1", "augustus", "rome"), lb(-42, 37, "Tiberius", "Luke 3:1", "tiberius", "rome"),
                                     lb(-73, -4, "Herod the Great", "Matthew 2:1-19", "herod", "herod"),
                                     lb(-4, 39, "Herod Antipas", "Luke 3:1; 23:7", "herod-antipas", "herod", pre=-20),
                                     lb(-10, 44, "Herod Agrippa I", "Acts 12:1-23", "herod-agrippa-i", "herod"),
                                     lb(26, 36, "Pontius Pilate", "Luke 3:1; Matthew 27:2", "pontius-pilate", "governor"),
                                     lb(51, 65, "Gallio", "Acts 18:12-17", "gallio", "governor"),
                                     lb(37, 68, "Nero", "Acts 25:11", "nero", "rome")]},
        {"label": "Priests and teachers", "bars": [lb(6, 33, "Annas", "Luke 3:2; John 18:13; Acts 4:6", "annas", "jewish"),
                                                   lb(18, 36, "Caiaphas", "Matthew 26:57; John 11:49", "caiaphas", "jewish"),
                                                   lb(30, 34, "Gamaliel", "Acts 5:34; 22:3", "gamaliel", "jewish", pre=15, post=50)]},
        {"label": "Jesus and His family", "bars": [lb(-6, 8, "Joseph", "Matthew 1:18-25; Luke 2:41-51", "joseph", "jesus"),
                                                   lb(-6, 33, "Mary", "Luke 1:26-38; Acts 1:14", "mary", "jesus"),
                                                   lb(-5, 29, "John the Baptist", "Luke 1:36, 57; Matthew 14:1-12", "john-the-baptist", "jesus", post=31),
                                                   lb(-5, 33, "Jesus", "Luke 2:1-7; 3:23", "jesus-christ", "jesus"),
                                                   lb(29, 62, "James, the Lord's brother", "Mark 6:3; Galatians 1:19; Acts 15:13", "james", "jesus")]},
        {"label": "Apostles", "bars": [lb(29, 54, "Peter", "John 1:40-42; 1 Corinthians 9:5", "peter", "apostle", post=67),
                                       lb(29, 44, "James, son of Zebedee", "Mark 1:19-20; Acts 12:2", "james", "apostle"),
                                       lb(29, 49, "John", "Mark 1:19-20; Galatians 2:9", "john-the-apostle", "apostle", post=98),
                                       lb(34, 62, "Paul", "Acts 7:58; 28:30-31", "paul", "apostle", pre=5, post=67)]},
        {"label": "Writers of the time", "bars": [lb(39, 40, "Philo of Alexandria", "", "philo-judaeus", "outside", pre=-20, post=50),
                                                  lb(1, 65, "Seneca, Gallio's brother", "", None, "outside", pre=-4),
                                                  lb(37, 94, "Josephus", "", "josephus", "outside", post=100)]},
        {"label": "Events", "marks": [mk(-5, "Jesus born", "about 6-4 BC", "Matthew 2:1", "jesus-christ", "jesus"),
                                      mk(33, "The cross", "AD 30 or 33", "Luke 23:1-25", "crucifixion", "jesus"),
                                      mk(64, "Nero's persecution", "", "", "nero", "rome"),
                                      mk(70, "The temple destroyed", "", "Luke 21:5-6", "temple-herods", "rome")]},
    ],
    "views": [
        {"title": "Where the dates come from",
         "text": "Herod the Great died in 4 BC, after Jesus was born (Matthew 2:19), and Herod Agrippa I in AD 44 (Acts 12:23), both in Josephus. "
                 "Annas and Caiaphas held office in the years Josephus gives. An inscription found at Delphi dates Gallio's year in Corinth to "
                 "about AD 51-52. Josephus records the stoning of James, the Lord's brother, in AD 62 (Antiquities 20.200), and Tacitus records "
                 "Seneca's forced death in AD 65 and Gallio pleading for his own life after it (Annals 15.60-64, 73); later writers put "
                 "Gallio's death soon after. James son of Zebedee was killed by Agrippa I (Acts 12:2), so before AD 44."},
        {"title": "Early tradition",
         "text": "Clement of Rome, writing about AD 96, says Peter and Paul bore witness to the end (1 Clement 5); Eusebius puts both deaths in "
                 "Nero's reign at Rome (Church History 2.25). Irenaeus says the apostle John lived on at Ephesus into the reign of Trajan, "
                 "which began in AD 98 (Against Heresies 2.22.5; 3.3.4). Joseph is last seen when Jesus was twelve (Luke 2:41-51); that Jesus "
                 "gave His mother into John's care at the cross (John 19:26-27) is usually taken to mean Joseph had died by then. Jewish "
                 "tradition puts Gamaliel's death about AD 50. The cross is drawn at AD 33; many date it to AD 30 (see the life of Christ)."},
    ],
    "refs": ["Luke 2:1-2", "Luke 3:1-2", "Acts 12:1-23", "Acts 18:12-17"],
    "links": [{"label": "Judea under Rome: emperors, Herods and governors", "href": "biblepedia/?cat=diagrams#diagram-judea-under-rome"},
              {"label": "The life of Christ", "href": "biblepedia/?cat=diagrams#diagram-life-of-christ"}],
    "articles": ["apostolic-age", "chronology"],
    "first_on": ["apostolic-age"],
    "members": ["augustus", "tiberius", "herod", "herod-antipas", "herod-agrippa-i", "pontius-pilate", "gallio", "nero", "annas", "caiaphas",
                "gamaliel", "joseph", "mary", "john-the-baptist", "james", "peter", "john-the-apostle", "paul", "philo-judaeus", "josephus"],
}

# ── 39. The 24 priestly courses ─────────────────────────────────────────────────────────────
_COURSES = ["Jehoiarib", "Jedaiah", "Harim", "Seorim", "Malchijah", "Mijamin", "Hakkoz", "Abijah", "Jeshua", "Shecaniah", "Eliashib", "Jakim",
            "Huppah", "Jeshebeab", "Bilgah", "Immer", "Hezir", "Happizzez", "Pethahiah", "Jehezkel", "Jachin", "Gamul", "Delaiah", "Maaziah"]
courses_ring = {
    "id": "priestly-courses", "kind": "ring",
    "title": "The twenty-four priestly courses",
    "caption": "David divided Aaron's descendants into twenty-four courses by lot, sixteen families from Eleazar and eight from Ithamar "
               "(1 Chronicles 24:4-5), each to serve at the house of the LORD in turn. The names go round the ring in the order the lots fell "
               "(24:7-18). By the first century each course served a week at a time, from Sabbath to Sabbath, about twice a year, and all served "
               "together at the great feasts (Josephus, Antiquities 7.14.7). Zechariah, the father of John the Baptist, belonged to the eighth, "
               "Abijah's: he was on duty when the angel met him in the temple (Luke 1:5, 8-11).",
    "ring": [{"n": i + 1, "label": nm, **({"mark": True, "a": "abijah"} if nm == "Abijah" else {})} for i, nm in enumerate(_COURSES)],
    "center": ["24 courses", "by lot, 1 Chronicles 24", "a week each, in turn"],
    "mark_note": "Abijah's course: Zechariah's (Luke 1:5)",
    "views": [
        {"title": "After the exile",
         "text": "Only four of the priestly families came back from Babylon by name: Jedaiah, Immer, Pashhur and Harim (Ezra 2:36-39). Jewish tradition "
                 "says the twenty-four courses were formed again from them and given the old names, so that the order of David still held in "
                 "Zechariah's day. People have tried to date John's conception, and so Christmas, from the week of Abijah's course, but the "
                 "starting point of the rotation is not known, and the result is a guess."},
    ],
    "refs": ["1 Chronicles 24:1-19", "2 Chronicles 8:14", "Ezra 6:18", "Luke 1:5-23"],
    "articles": ["courses", "abijah", "zacharias"],
    "first_on": ["courses"],
    "members": ["priest", "eleazar", "ithamar", "zadok"],
}

# ── 40. The five books of Psalms ────────────────────────────────────────────────────────────
def ps(who, a, cells, note=None): return {"who": who, "a": a if has(a) else None, "cells": cells, **({"note": note} if note else {})}
psalm_books = {
    "id": "five-books-of-psalms", "kind": "compare", "rowhead": "Book",
    "title": "The five books of Psalms",
    "caption": "The Psalter is five books, not one, and each ends with a short blessing of God, a doxology. The church fathers already compared them "
               "with the five books of Moses. Psalms 1 and 2 open the whole, and Psalm 150 closes it in praise. The \"God named\" column shows how "
               "often God is called the LORD (YHWH) or God (Elohim): Books Two and Three prefer \"God\".",
    "cols": [{"label": "Psalms", "ref": "Psalm 1-150"}, {"label": "Mostly by", "ref": "the titles"}, {"label": "God named", "ref": "Psalm 42-83"},
             {"label": "Ends with", "ref": "the doxologies"}],
    "colnote": ["how many", "as the titles name them", "the LORD or God", "the book's doxology"],
    "groups": [
        {"label": "", "rows": []},
    ],
    "refs": ["Psalm 1-2", "Psalm 41:13", "Psalm 72:18-20", "Psalm 89:52", "Psalm 106:48", "Psalm 150"],
    "articles": ["psalms", "doxology"],
    "first_on": ["psalms"],
    "members": ["asaph", "korahites", "hallel", "hallelujah", "heman", "ethan"],
}
psalm_books["groups"] = [{"label": "The five books", "rows": [
    ps("Book One", None, [[None, "1-41 (41)"], [None, "David: nearly all"], [None, "mostly \"the LORD\""],
        [None, "\"Blessed be the LORD, the God of Israel, from everlasting to everlasting. Amen and Amen.\" (41:13)"]]),
    ps("Book Two", None, [[None, "42-72 (31)"], [None, "the sons of Korah, then David"], [None, "mostly \"God\""],
        [None, "\"... may all the earth be filled with His glory. Amen and amen.\" (72:19); then \"Thus conclude the prayers of David son of Jesse\" (72:20)"]]),
    ps("Book Three", None, [[None, "73-89 (17)"], [None, "Asaph, then the sons of Korah"], [None, "mostly \"God\""],
        [None, "\"Blessed be the LORD forever! Amen and amen.\" (89:52)"]], "ends with the lament for David's fallen throne (89:38-51)"),
    ps("Book Four", None, [[None, "90-106 (17)"], [None, "mostly unnamed; Moses (90), David"], [None, "\"the LORD\""],
        [None, "\"... Let all the people say, 'Amen!' Hallelujah!\" (106:48)"]], "\"The LORD reigns\" (93-99)"),
    ps("Book Five", None, [[None, "107-150 (44)"], [None, "David, and many unnamed"], [None, "\"the LORD\""],
        [None, "Psalm 150 entire: \"Let everything that has breath praise the LORD! Hallelujah!\" (150:6)"]], "the Hallel (113-118), the Songs of Ascents (120-134)"),
]}]
psalm_books["views"] = [
    {"title": "A story in five books?",
     "text": "Many readers today see an order in the books, as many in the early church saw one too. Books One and Two are mostly David's prayers; "
             "Book Three ends with Psalm 89 asking why God's covenant with David seems broken; Book Four answers with Moses' prayer and \"The LORD "
             "reigns\"; and Book Five gathers the people's praise. This is an interpretation, not something the Psalter states, but the doxologies "
             "and Psalm 72:20 show that the books were deliberately arranged."},
]

# ── 41. The seven councils ──────────────────────────────────────────────────────────────────
def cn(who, a, cells, note=None): return {"who": who, "a": a if has(a) else None, "cells": cells, **({"note": note} if note else {})}
councils = {
    "id": "seven-councils", "kind": "compare", "rowhead": "Council",
    "title": "The seven ecumenical councils",
    "caption": "Often called the councils of the undivided church. When teachers denied who Christ is, the church's bishops met to confess the faith of Scripture against the error. The first four "
               "settled the doctrine of the Trinity and of Christ; the next three applied it. Which councils a church receives is shown in the last "
               "column. The Catholic Church counts later councils as well.",
    "cols": [{"label": "When", "ref": "AD"}, {"label": "Against", "ref": "the error"}, {"label": "Confessed", "ref": "the teaching"},
             {"label": "Received by", "ref": "the churches"}],
    "colnote": ["year", "the teaching it answered", "what it said", "which churches hold it"],
    "groups": [
        {"label": "The four that settled the faith", "rows": [
            cn("Nicaea I", None, [[None, "325"], [None, "Arius: the Son is a creature, made by the Father"], [None, "the Son is \"of one substance\" with the Father; the Nicene Creed"],
               [None, "Catholic, Orthodox, Oriental Orthodox, Church of the East, Protestant"]], "John 1:1-3"),
            cn("Constantinople I", None, [[None, "381"], [None, "those who denied the Spirit's deity; Apollinaris: Christ had no human mind"],
               [None, "the Holy Spirit is \"the Lord, the giver of life\"; the creed completed"], [None, "Catholic, Orthodox, Oriental Orthodox, Church of the East, Protestant"]], "Acts 5:3-4"),
            cn("Ephesus", "council-of-ephesus", [[None, "431"], [None, "Nestorius, taken to divide Christ into two persons"],
               [None, "Christ is one person; Mary is Theotokos, mother of God the Son"], [None, "Catholic, Orthodox, Oriental Orthodox, Protestant; not the Church of the East"]], "John 1:14"),
            cn("Chalcedon", None, [[None, "451"], [None, "Eutyches: the human nature swallowed up in the divine"],
               [None, "one person in two natures, \"without confusion, change, division or separation\""], [None, "Catholic, Orthodox, Protestant; not the Oriental Orthodox"]], "Philippians 2:6-8"),
        ]},
        {"label": "The three that applied it", "rows": [
            cn("Constantinople II", None, [[None, "553"], [None, "writings read as Nestorian (the \"Three Chapters\")"], [None, "Chalcedon read as one person, the Word made flesh"],
               [None, "Catholic, Orthodox; many Protestants accept its teaching"]]),
            cn("Constantinople III", None, [[None, "680-681"], [None, "Monothelitism: Christ has only one will"], [None, "two wills in Christ, the human freely obeying the divine"],
               [None, "Catholic, Orthodox; many Protestants accept its teaching"]], "Luke 22:42"),
            cn("Nicaea II", None, [[None, "787"], [None, "Iconoclasm: all images of Christ and the saints forbidden"], [None, "icons may be honoured, while worship is due to God alone"],
               [None, "Catholic, Orthodox; Protestants reject its teaching on venerating images"]]),
        ]},
    ],
    "views": [
        {"title": "Why Protestants receive the councils",
         "text": "The Reformers held that councils can err and that Scripture alone binds the conscience, but they received the first four councils "
                 "gladly, because they found their teaching in Scripture (so Calvin, Institutes 4.9.8, and the Lutheran and Anglican confessions). Many "
                 "Protestants hold the Christology of the fifth and sixth as well. On the seventh they part company: they read the second commandment "
                 "as forbidding religious images, or at least their veneration (Exodus 20:4-5)."},
        {"title": "The churches that did not receive Ephesus or Chalcedon",
         "text": "The Coptic, Ethiopian, Armenian and Syriac Orthodox churches did not accept Chalcedon's wording, and confess Christ as one nature from "
                 "two; they reject Eutyches too, and in recent decades have said with Catholic and Orthodox leaders that the faith is the same. The "
                 "Church of the East did not accept Ephesus's title for Mary; it calls her mother of Christ, and in 1994 confessed a common faith in Christ with the Catholic Church. These are churches that worship Jesus as God and man."},
    ],
    "refs": ["John 1:1-14", "Philippians 2:5-11", "Colossians 2:9", "Hebrews 1:1-3"],
    "links": [{"label": "Church history: the councils", "href": "church-history/"}],
    "articles": ["christology", "council-of-ephesus", "nicene-creed", "chalcedonian-definition"],
    "first_on": ["christology"],
    "members": ["arius", "nestorius", "eutyches", "trinity", "incarnation"],
}


# ── 42. The high priest's garments ──────────────────────────────────────────────────────────
# A front view in made-up units (no compass); the breastpiece drawn larger below. Exodus 28 gives
# materials, not the cut, so the shapes are the usual reconstruction. Stone names are the BSB's.
O = 2   # shifts the figure right, for room for the names on the left
_STONES = [  # (BSB name, Hebrew, KJV, fill, note on the name)
    [("Ruby", "odem", "sardius", "#b3263a", "The Hebrew word is linked with \"red\"."),
     ("Topaz", "pitdah", "topaz", "#e2b53c", ""),
     ("Emerald", "bareqet", "carbuncle", "#2e8b57", "The Hebrew word is linked with a flash of light.")],
    [("Turquoise", "nophek", "emerald", "#3fb5b0", ""),
     ("Sapphire", "sappir", "sapphire", "#2f4fa8", "Many think the blue stone the ancients called sapphire was lapis lazuli."),
     ("Diamond", "yahalom", "diamond", "#dfe7ec", "Many doubt a diamond is meant, as it could hardly be engraved with the tools of the time.")],
    [("Jacinth", "leshem", "ligure", "#d9772b", ""),
     ("Agate", "shebo", "agate", "#a0785a", ""),
     ("Amethyst", "achlamah", "amethyst", "#8a5cb5", "")],
    [("Beryl", "tarshish", "beryl", "#7fc8b8", ""),
     ("Onyx", "shoham", "onyx", "#2b2b2b", "The same word as the two shoulder stones (Exodus 28:9)."),
     ("Jasper", "yashpheh", "jasper", "#b5543a", "")],
]
_BIRTH = ["Reuben", "Simeon", "Levi", "Judah", "Dan", "Naphtali", "Gad", "Asher", "Issachar", "Zebulun", "Joseph", "Benjamin"]
G = [
    {"k": "robe", "shape": "poly", "pts": [[25 + O, 10], [39 + O, 10], [43 + O, 54], [21 + O, 54]], "fill": "#4a6fb5",
     "label": "Robe of the ephod", "a": None, "ref": "Exodus 28:31-35", "label_at": [19, 44, "end"],
     "note": "Worn under the ephod and reaching below it, \"entirely of blue cloth\" (Exodus 28:31), with an opening for the head bound so that it would not tear (28:32)."},
    {"k": "tunic", "shape": "rect", "x": 22.5 + O, "y": 54, "w": 19, "h": 6, "fill": "#f1ece0",
     "label": "Linen tunic", "a": "coat", "ref": "Exodus 28:39", "label_at": [45 + O, 58, "start"],
     "note": "A long shirt woven of fine linen, worn next to the body under the robe and tied with an embroidered sash (Exodus 28:39). Aaron's sons wore tunics, sashes and headbands too (28:40). The KJV calls it a coat."},
    {"k": "ephod", "shape": "rect", "x": 25 + O, "y": 10, "w": 14, "h": 24, "fill": "#c9a64a",
     "label": "Ephod", "a": "ephod", "ref": "Exodus 28:6-8", "label_at": [44 + O, 27, "start"],
     "note": "Made \"of finely spun linen embroidered with gold, and with blue, purple, and scarlet yarn\" (Exodus 28:6), with two shoulder pieces (28:7). Exodus does not describe its cut; it is usually pictured as a vest or apron over the robe."},
    {"k": "waistband", "shape": "rect", "x": 25 + O, "y": 30.5, "w": 14, "h": 2.2, "fill": "#8a4f9e",
     "label": "Woven waistband", "a": "girdle", "ref": "Exodus 28:8",
     "label_at": [19, 32.2, "end"],
     "note": "\"The skillfully woven waistband of the ephod must be of one piece, of the same workmanship\" (Exodus 28:8). It held the ephod to the body."},
    {"k": "shoulders", "shape": "many", "dot": 0.9, "pts": [[27.5 + O, 11.8], [36.5 + O, 11.8]], "fill": "#2b2b2b",
     "label": "Onyx shoulder stones", "a": "onyx", "ref": "Exodus 28:9-12", "label_at": [19, 12.5, "end"],
     "note": "Two onyx stones set in gold on the shoulder pieces, each engraved with six names of the sons of Israel \"in the order of their birth\" (Exodus 28:10). \"Aaron is to bear their names on his two shoulders as a memorial before the LORD\" (28:12)."},
    {"k": "breastpiece", "shape": "rect", "x": 29 + O, "y": 15, "w": 6, "h": 6, "fill": "#d8b23c",
     "label": "Breastpiece of judgment", "a": "breastplate", "ref": "Exodus 28:15-30", "label_at": [44 + O, 18.5, "start"],
     "note": "Of the same work as the ephod, square, \"a span long and a span wide\" (about 9 inches) when folded double (Exodus 28:16), and tied to the ephod with blue cord above the waistband (28:28). Twelve stones were set in it in four rows, and the Urim and Thummim were placed in it (28:30). \"Whenever Aaron enters the Holy Place, he shall bear the names of the sons of Israel over his heart\" (28:29)."},
    {"k": "turban", "shape": "rect", "x": 28 + O, "y": 1.5, "w": 8, "h": 6, "rx": 2, "fill": "#f1ece0",
     "label": "Turban", "a": "mitre", "ref": "Exodus 28:37-39", "label_at": [40 + O, 4, "start"],
     "note": "Of fine linen (Exodus 28:39), with the gold plate fastened to its front by a blue cord (28:37). The KJV calls it a mitre."},
    {"k": "plate", "shape": "rect", "x": 30 + O, "y": 4.6, "w": 4, "h": 1.3, "fill": "#e0b830",
     "label": "Gold plate", "a": None, "ref": "Exodus 28:36-38", "label_at": [24, 5.9, "end"],
     "note": "\"You are to make a plate of pure gold and engrave on it as on a seal: HOLY TO THE LORD\" (Exodus 28:36). Worn on Aaron's forehead, \"so that they may be acceptable before the LORD\" (28:38). Exodus 29:6 calls it the holy diadem."},
    {"k": "bells", "shape": "many", "dot": 0.45, "pts": [[x + O + 0.0, 53.2] for x in range(22, 43, 2)], "fill": "#e0b830",
     "label": "Gold bells", "a": "bell", "ref": "Exodus 28:33-35", "label_at": [19, 53.6, "end"],
     "note": "Gold bells round the hem, between the pomegranates (Exodus 28:33-34). \"Its sound will be heard when he enters or exits the sanctuary before the LORD, so that he will not die\" (28:35)."},
    {"k": "pomegranates", "shape": "many", "dot": 0.45, "pts": [[x + O + 0.0, 53.2] for x in range(23, 42, 2)], "fill": "#b3263a",
     "label": "Pomegranates", "a": "pomegranate", "ref": "Exodus 28:33-34",
     "note": "Pomegranates \"of blue, purple, and scarlet yarn all the way around the lower hem\", alternating with the gold bells (Exodus 28:33-34)."},
]
_gem_keys = []
for r, row in enumerate(_STONES):
    for c, (nm, heb, kjv, fill, extra) in enumerate(row):
        i = r * 3 + c
        k = "stone-" + nm.lower()
        _gem_keys.append(k)
        cx, top = 30 + O + 2 * c, 15 + 1.5 * r
        G.append({"k": k, "shape": "rect", "x": cx - 0.7, "y": top + 0.15, "w": 1.4, "h": 0.75, "rx": 0.12, "fill": fill,
                  "label": nm, "a": nm.lower() if has(nm.lower()) else None, "ref": f"Exodus 28:{17 + r}",
                  "label_at": [cx, top + 1.32, "middle"],
                  "note": f"Row {r + 1}, stone {c + 1}. Hebrew {heb}; the KJV has {kjv}. " + (extra + " " if extra else "") +
                          "Which modern stone the Hebrew name means is not certain. Exodus says each stone bore the name of one tribe (28:21) "
                          f"but not which; if the names ran in birth order, as Josephus says (Antiquities 3.7.5), this one bore {_BIRTH[i]}'s."})
G.append(dict(next(g for g in G if g["k"] == "breastpiece"), k="breastpiece-big", label_at=None))
G[-1].pop("label_at")
garments = {
    "id": "high-priest-garments", "kind": "plan", "compass": False, "scale": 6,
    "title": "The high priest's garments and the breastpiece",
    "caption": "The garments God commanded for Aaron, \"to give him glory and splendor\" (Exodus 28:2), drawn from the front. Exodus gives the materials, "
               "the order of the stones and how the parts were fastened, but not the cut, so the shapes follow the usual reconstruction. Not seen here: "
               "the embroidered sash round the tunic and the linen undergarments (28:39, 42). On the Day of Atonement the high priest laid these aside and "
               "went in wearing plain linen (Leviticus 16:4). Which modern stones the Hebrew names mean is not certain, and Exodus does not say which "
               "tribe's name went on which stone. Choose any part to read about it.",
    "w": 68, "h": 62, "shapes": G,
    "inset": {"x": 29 + O, "y": 15, "w": 6, "h": 6, "scale": 52, "label": "The breastpiece, drawn larger: a span square, about 9 inches",
              "keys": ["breastpiece-big"] + _gem_keys},
    "main": ["robe", "tunic", "ephod", "waistband", "shoulders", "breastpiece", "turban", "plate", "bells", "pomegranates"] + _gem_keys,
    "order": ["turban", "plate", "shoulders", "ephod", "breastpiece", "waistband", "robe", "bells", "pomegranates", "tunic"],
    "unnumbered": _gem_keys,
    "refs": ["Exodus 28", "Exodus 39:1-31", "Leviticus 8:7-9", "Hebrews 4:14-16"],
    "articles": ["vestments", "ephod", "breastplate", "urim-and-thummim", "high-priest", "stones-precious", "mitre"],
    "first_on": ["vestments", "breastplate"],
}

# ── 43. The Day of Atonement on the tabernacle plan ─────────────────────────────────────────
# The tabernacle's shapes again, unlinked, with numbered stops for Leviticus 16 in order.
import copy
AT = []
for t in copy.deepcopy(T):
    t["a"] = None
    AT.append(t)
def st(k, x, y, label, ref, note, a=None):
    AT.append({"k": k, "shape": "step", "x": x, "y": y, "label": label, "ref": ref, "note": note, "a": a if has(a) else None})
st("s1", 62, 17.5, "He bathes and puts on the linen garments", "Leviticus 16:4",
   "\"He is to wear the sacred linen tunic, with linen undergarments. He must tie a linen sash around him and put on the linen turban. These are holy garments, "
   "and he must bathe himself with water before he wears them.\" Not the garments of glory but plain linen. Leviticus does not say where he bathed; the marker is at the laver.")
st("s2", 93, 20, "He brings the bull, the ram and the two goats", "Leviticus 16:3-6",
   "A young bull for his own sin offering and a ram for his burnt offering, and from the people two male goats for a sin offering and a ram for a burnt offering (16:3, 5). "
   "He presents the bull \"to make atonement for himself and his household\" (16:6).")
st("s3", 53.5, 25, "He casts lots for the two goats", "Leviticus 16:7-10",
   "At the entrance to the Tent of Meeting he casts lots, \"one for the LORD and the other for the scapegoat\" (16:8). The first is to be sacrificed; the second is kept alive "
   "\"to make atonement by sending it into the wilderness\" (16:10).", a="azazel")
st("s4", 78, 17.5, "He slaughters the bull for himself", "Leviticus 16:11",
   "First his own sin: \"he is to slaughter the bull for his own sin offering.\" Leviticus does not give the spot; burnt offerings were killed on the north side of the altar (Leviticus 1:11).")
st("s5", 22, 21.8, "He brings incense behind the veil", "Leviticus 16:12-13",
   "He takes \"a censer full of burning coals from the altar before the LORD, and two handfuls of finely ground fragrant incense\" inside the veil, and \"the cloud of incense will cover "
   "the mercy seat above the Testimony, so that he will not die\" (16:12-13).")
st("s6", 28.2, 25, "He sprinkles the bull's blood on the mercy seat", "Leviticus 16:14",
   "\"He is to take some of the bull's blood and sprinkle it with his finger on the east side of the mercy seat; then he shall sprinkle some of it with his finger seven times "
   "before the mercy seat.\"", a="mercy-seat")
st("s7", 78, 31.5, "He slaughters the goat for the people", "Leviticus 16:15",
   "Then the goat chosen for the LORD, \"the goat for the sin offering for the people\" (16:15). As with the bull, the marker is only where it is usually placed.")
st("s8", 25, 28.2, "He sprinkles the goat's blood on the mercy seat", "Leviticus 16:15-16",
   "\"With its blood he must do as he did with the bull's blood\" (16:15). \"So he shall make atonement for the Most Holy Place because of the impurities and rebellious acts of the "
   "Israelites in regard to all their sins\" (16:16). No one else may be in the tent until he comes out (16:17).")
st("s9", 46, 25, "He makes atonement for the Tent of Meeting", "Leviticus 16:16",
   "\"He is to do the same for the Tent of Meeting which abides among them, because it is surrounded by their impurities.\" Exodus 30:10 adds that once a year the horns of the altar of incense "
   "were cleansed with the same blood.")
st("s10", 73.2, 25, "He puts the blood on the altar's horns", "Leviticus 16:18-19",
   "\"He is to take some of the bull's blood and some of the goat's blood and put it on all the horns of the altar\" (16:18), and sprinkle it seven times \"to cleanse it and consecrate it from "
   "the uncleanness of the Israelites\" (16:19). Which altar is meant is disputed: Jewish tradition takes it as the golden altar of incense "
   "(compare Exodus 30:10); many Christian commentators take it as the bronze altar in the court, where the marker is.")
st("s11", 106, 25, "He confesses Israel's sins over the live goat, and it is sent away", "Leviticus 16:20-22",
   "\"Then he is to lay both hands on the head of the live goat and confess over it all the iniquities and rebellious acts of the Israelites\" (16:21). A man appointed for the task "
   "leads it away: \"The goat will carry on itself all their iniquities into a solitary place\" (16:22).", a="scapegoat")
st("s12", 47, 21.6, "He takes off the linen and bathes again", "Leviticus 16:23-24",
   "He enters the Tent of Meeting, takes off the linen garments and leaves them there, then bathes \"in a holy place and put on his own clothes\" (16:23-24).")
st("s13", 83, 25, "He offers the two burnt offerings", "Leviticus 16:24-25",
   "In his own garments again he offers \"his burnt offering and the people's burnt offering to make atonement for himself and for the people\" (16:24), and burns the fat of the sin offering on the altar (16:25).")
st("s14", 106, 38, "The bull and the goat are burned outside the camp", "Leviticus 16:27",
   "\"The bull for the sin offering and the goat for the sin offering, whose blood was brought into the Most Holy Place to make atonement, must be taken outside the camp; and their hides, "
   "flesh, and dung must be burned up.\" Hebrews 13:11-12 sees Jesus here: \"so Jesus also suffered outside the city gate, to sanctify the people by His own blood.\"")
_steps = ["s%d" % i for i in range(1, 15)]
_tent = ["holy-place", "holy-of-holies", "veil", "table", "lampstand", "incense", "ark"]
atonement = {
    "id": "day-of-atonement-route", "kind": "plan", "east": "East →",
    "title": "The Day of Atonement, step by step",
    "caption": "The high priest's work on the tenth day of the seventh month (Leviticus 16:29; 23:27), traced on the tabernacle. Follow the numbers; the steps "
               "inside the tent are drawn in the enlargement below. Leviticus 16:6-10 first gives the outline and then, from verse 11, the detail; the steps follow "
               "that order, and so does Jewish tradition (Mishnah Yoma 4). Where Leviticus does not name the spot (the bathing, the slaughter), the marker is where it is usually placed. Only on this day, "
               "and only the high priest, went behind the veil, \"and never without blood\" (Hebrews 9:7). Choose a number to read the verse.",
    "w": 112, "h": 50, "shapes": AT,
    "texts": [{"x": 106, "y": 31.2, "t": "Outside"}],
    "inset": {"x": 20, "y": 20, "w": 30, "h": 10, "scale": 22, "label": "Inside the tent, drawn larger", "keys": _tent + ["s5", "s6", "s8", "s9", "s12"]},
    "main": ["court", "gate", "altar", "laver", "holy-place", "holy-of-holies", "s1", "s2", "s3", "s4", "s7", "s10", "s11", "s13", "s14"],
    "order": _steps, "unnumbered": [],
    "views": [
        {"title": "The scapegoat, or \"for Azazel\"",
         "text": "Where the BSB has \"the scapegoat\" the Hebrew has la'aza'zel, \"for Azazel\" (16:8, 10, 26), a word found nowhere else. It has been read in three main ways: "
                 "as \"the goat that goes away\", which gave the Latin and the KJV \"scapegoat\"; as the name of the place, a rugged or solitary place; or as the name of a "
                 "wilderness spirit, to whom the goat is sent not as an offering but to carry the sins back out of the camp. On what the goat shows Christians agree: sin "
                 "carried away, out of sight. \"As far as the east is from the west, so far has He removed our transgressions from us\" (Psalm 103:12)."},
        {"title": "Christ our high priest",
         "text": "Hebrews reads the day as a picture of Christ's work. The high priest went in every year \"with blood that is not his own\" (Hebrews 9:25); "
                 "Christ \"entered the Most Holy Place once for all by His own blood, thus securing eternal redemption\" (9:12), \"heaven itself, now to appear on our "
                 "behalf in the presence of God\" (9:24). Many of the Fathers saw Christ in both goats: the one slain for sin, and the one that carried sins away. "
                 "Jews keep the day as Yom Kippur, with fasting and prayer; since the temple fell in AD 70 there have been no sacrifices."},
    ],
    "refs": ["Leviticus 16", "Leviticus 23:26-32", "Hebrews 9:1-14", "Hebrews 9:23-28", "Hebrews 13:11-12"],
    "articles": ["day-of-atonement", "azazel", "scapegoat", "atonement", "high-priest", "mercy-seat"],
    "first_on": ["day-of-atonement", "azazel", "scapegoat"],
}

# ── 63. The tabernacle as a walk to God: the teaching picture, with what the New Testament itself says ──────
# Teaching drawings survey item 16. The same shapes; eight stops from the gate to the ark. Each stop says whether the
# New Testament itself draws the link, or whether it is a link teachers draw that the New Testament does not spell out.
WK = []
for t in copy.deepcopy(T):
    t["a"] = None
    WK.append(t)
_NT = "The New Testament draws this. "
_TT = "A link many teachers draw; the New Testament does not spell it out. "
def wk(k, x, y, label, ref, note):
    WK.append({"k": k, "shape": "step", "x": x, "y": y, "label": label, "ref": ref, "note": note, "a": None})
wk("w1", 100, 11.5, "The gate: one way in", "Exodus 27:16",
   "One gate, twenty cubits wide, on the east side, hung with a curtain of blue, purple and scarlet (Exodus 27:16). " + _TT +
   "Teachers set beside it \"I am the gate. If anyone enters through Me, he will be saved\" (John 10:9), which Jesus spoke of a sheepfold.")
wk("w2", 78, 30.6, "The bronze altar: a death in the place of the sinner", "Exodus 27:1",
   "The first thing inside the gate, where the burnt offerings were made (Exodus 27:1). " + _NT +
   "\"Without the shedding of blood there is no forgiveness\" (Hebrews 9:22); Christ \"offered for all time one sacrifice for sins\" (Hebrews 10:12), and \"We have an altar\" (Hebrews 13:10).")
wk("w3", 62, 29.4, "The bronze basin: washing", "Exodus 30:19-20",
   "The priests washed their hands and feet before they went in or served at the altar, \"so that they will not die\" (Exodus 30:20). " + _NT +
   "Hebrews calls believers to \"draw near... our bodies washed with pure water\" (Hebrews 10:22).")
wk("w4", 42.6, 28.2, "The lampstand: light in the holy place", "Exodus 25:37",
   "Seven lamps \"so that they illuminate the area in front of it\" (Exodus 25:37), the only light in the tent. " + _TT +
   "Teachers set beside it \"I am the light of the world\" (John 8:12). Revelation uses lampstands for the churches: \"the seven lampstands are the seven churches\" (Revelation 1:20).")
wk("w5", 42, 21.6, "The table: the Bread of the Presence", "Exodus 25:30",
   "Twelve loaves set \"before Me at all times\" (Exodus 25:30), renewed each Sabbath. " + _TT +
   "Teachers set beside it \"I am the bread of life\" (John 6:35).")
wk("w6", 32, 22.9, "The altar of incense: prayer", "Exodus 30:7",
   "Incense burned every morning and evening before the veil (Exodus 30:7-8). " + _NT +
   "Revelation shows incense offered \"along with the prayers of all the saints, on the golden altar before the throne\" (Revelation 8:3), as the psalmist prayed, "
   "\"May my prayer be set before You like incense\" (Psalm 141:2). Teachers add Christ who \"always lives to intercede\" (Hebrews 7:25).")
wk("w7", 30, 28.6, "The veil: the way in, opened", "Exodus 26:33",
   "\"So the veil will separate the Holy Place from the Most Holy Place\" (Exodus 26:33). " + _NT +
   "At Jesus' death \"the veil of the temple was torn in two from top to bottom\" (Matthew 27:51), and Hebrews speaks of \"the new and living way opened for us "
   "through the curtain of His body\" (Hebrews 10:20).")
wk("w8", 25, 22.4, "The ark and the mercy seat: God meets His people", "Exodus 25:22",
   "\"I will meet with you there above the mercy seat, between the two cherubim\" (Exodus 25:22), where the blood was sprinkled on the Day of Atonement. " + _NT +
   "Paul calls Christ \"the atoning sacrifice\" (Romans 3:25), using the Greek word that the Greek Old Testament uses for the mercy seat, as Hebrews 9:5 does.")
tabernacle_walk = {
    "id": "tabernacle-walk", "kind": "plan", "east": "East →",
    "title": "The tabernacle as a walk to God",
    "caption": "A teaching picture used for centuries: walk in at the gate and on to the ark, and each thing you pass shows something of the way to God. "
               "Hebrews itself teaches the tabernacle this way, calling it \"a copy and shadow of what is in heaven\" (Hebrews 8:5) and \"an illustration for the "
               "present time\" (Hebrews 9:9). Each stop says whether the New Testament draws its link or whether it is a link teachers add. Ordinary "
               "Israelites came only to the altar; only priests went into the tent, and only the high priest behind the veil (Hebrews 9:6-7). "
               "Choose a number to read the stop.",
    "w": 104, "h": 50, "shapes": WK,
    "inset": {"x": 20, "y": 20, "w": 30, "h": 10, "scale": 22, "label": "Inside the tent, drawn larger", "keys": _tent + ["w4", "w5", "w6", "w7", "w8"]},
    "main": ["court", "gate", "altar", "laver", "holy-place", "holy-of-holies", "w1", "w2", "w3"],
    "order": ["w%d" % i for i in range(1, 9)], "unnumbered": [],
    "views": [
        {"title": "How far should the picture go?",
         "text": "Hebrews says of the furnishings, \"we cannot discuss these things in detail now\" (Hebrews 9:5). Christians have always read the "
                 "tabernacle as pointing to Christ, but readers differ on how far to take the details: the colours of the curtains, the woods and "
                 "metals, the number of posts. A careful rule is to lean hardest on what the New Testament itself says, as the stops marked so do, "
                 "and to hold the rest more lightly."},
    ],
    "refs": ["Exodus 25-27", "Exodus 30:1-21", "Hebrews 8:1-6", "Hebrews 9:1-14", "Hebrews 10:19-22"],
    "links": [{"label": "The tabernacle plan", "href": "biblepedia/?cat=diagrams#diagram-tabernacle"},
              {"label": "The Day of Atonement, step by step", "href": "biblepedia/?cat=diagrams#diagram-day-of-atonement-route"}],
    "articles": ["tabernacle", "type", "mercy-seat"],
    "first_on": [],
}

# ── 64. Weights and measures ladders ───────────────────────────────────────────────────────
def ms(unit, size, ref, parts=None, of=None, src="text", a=None, note=None):
    r = {"unit": unit, "size": size, "ref": ref, "src": src}
    if parts: r.update(parts=parts, of=of)
    if a and has(a): r["a"] = a
    if note: r["note"] = note
    return r
measures = {
    "id": "weights-and-measures", "kind": "measures",
    "title": "Measures of the Bible, step by step",
    "caption": "Each bar is one unit, cut into the next smaller unit. Where the Bible itself gives the step, the bar is solid; where the step "
               "comes from later Jewish writings and is not stated in Scripture, the bar is outlined. Modern sizes are about: the cubit was "
               "not the same everywhere, and estimates of the ephah and the bath run from about 22 litres to nearly twice that. Weights of "
               "silver are on the chart of money in days' wages.",
    "ladders": [
        {"title": "Length", "sub": "From the measuring rod down to the finger.", "rows": [
            ms("Measuring rod (reed)", "about 3.1 m, or 10 feet", "Ezekiel 40:5", 6, "long cubits", a="reed"),
            ms("Long cubit", "about 52 cm, or 20 inches", "Ezekiel 43:13", 7, "handbreadths", a="cubit",
               note="\"a cubit and a handbreadth\" (Ezekiel 40:5)"),
            ms("Cubit", "about 45 cm, or 18 inches: elbow to fingertip", "Deuteronomy 3:11", 2, "spans", "later", a="cubit"),
            ms("Span", "about 22 cm, or 9 inches: the spread hand", "1 Samuel 17:4", 3, "handbreadths", "later"),
            ms("Handbreadth", "about 7.5 cm, or 3 inches", "1 Kings 7:26", 4, "fingers", "later", a="handbreadth"),
            ms("Finger", "about 1.9 cm, or 3/4 inch", "Jeremiah 52:21"),
        ]},
        {"title": "Dry measure: grain and flour", "sub": "The homer was the standard (Ezekiel 45:11).", "rows": [
            ms("Homer (cor)", "about 220 litres, or 6 bushels", "Ezekiel 45:11", 10, "ephahs", a="homer",
               note="Hosea pays \"a homer and a lethech of barley\"; a lethech is half a homer in later writings (Hosea 3:2)"),
            ms("Ephah", "about 22 litres, or 3/5 bushel: what Ruth gleaned in a day", "Ruth 2:17", 3, "seahs", "later", a="ephah"),
            ms("Ephah", "the same ephah, measured in omers", "Exodus 16:36", 10, "omers", a="ephah"),
            ms("Seah", "about 7.3 litres", "Genesis 18:6", 6, "cabs", "later", a="seah"),
            ms("Omer", "about 2.2 litres: each person's manna for a day", "Exodus 16:16", a="omer"),
            ms("Cab", "about 1.2 litres", "2 Kings 6:25", a="cab"),
        ]},
        {"title": "Liquid measure: oil and wine", "sub": "The bath held the same as the ephah (Ezekiel 45:11).", "rows": [
            ms("Cor", "about 220 litres", "Ezekiel 45:14", 10, "baths", a="cor"),
            ms("Bath", "about 22 litres, or 6 gallons", "Ezekiel 45:11", 6, "hins", "later", a="bath"),
            ms("Hin", "about 3.7 litres, or 1 gallon", "Exodus 29:40", 12, "logs", "later", a="hin"),
            ms("Log", "about 0.3 litre, or 2/3 pint", "Leviticus 14:10", a="log"),
        ]},
        {"title": "Distance in the New Testament", "sub": "Greek and Roman measures; English Bibles often turn them into miles.", "rows": [
            ms("Fathom", "about 1.8 m, or 6 feet: the outstretched arms", "Acts 27:28", a="fathom"),
            ms("Stadion (furlong)", "about 185 m, or 600 feet; Emmaus was 60 stadia from Jerusalem", "Luke 24:13", a="furlong"),
            ms("Sabbath day's journey", "about 1 km; 2,000 cubits in later Jewish teaching", "Acts 1:12", src="later", a="sabbath-days-journey",
               note="the 2,000 cubits recall Joshua 3:4 and Numbers 35:5"),
            ms("Roman mile", "1,000 paces, about 1.5 km", "Matthew 5:41", a="mile"),
        ]},
    ],
    "refs": ["Ezekiel 40:5", "Ezekiel 45:10-14", "Exodus 16:16-36", "Leviticus 19:35-36", "Proverbs 11:1"],
    "articles": ["weights-and-measures", "measure", "cubit", "ephah", "homer", "bath", "hin", "omer", "seah", "cab", "log", "cor", "reed",
                 "handbreadth", "fathom", "furlong", "mile", "sabbath-days-journey"],
    "first_on": ["weights-and-measures", "measure"],
    "members": ["weights", "money-in-wages"],
}

# ── 65. The Reformation era, to scale ───────────────────────────────────────────────────────
reformation_era = {
    "id": "reformation-era", "kind": "timeline",
    "title": "The Reformation era, 1320-1672: teachers, Bibles and councils",
    "caption": "Three centuries around the Reformation, to scale: teachers whose names belong to the period on every side, the Bibles printed in "
               "it, and the councils and confessions in which the churches set out their faith. Only dates and plain facts are drawn; Catholic "
               "and Protestant historians judge these events differently, and the notes below give each telling. Birth years of the earlier "
               "teachers are about.",
    "from": 1320, "to": 1672, "tick": 20, "k": 3.0, "lab": 118,
    "tone_labels": {"rome": "Catholic", "paul": "Protestant", "outside": "Condemned at Constance, 1414-1418", "gospel": "Bibles", "church": "Protestant synods and confessions"},
    "rows": [
        {"label": "Teachers", "bars": [
            lb(1328, 1384, "John Wycliffe", "", None, "outside", pre=1320),
            lb(1372, 1415, "Jan Hus", "", None, "outside", pre=1369),
            lb(1469, 1536, "Erasmus", "", None, "rome", pre=1466),
            lb(1483, 1546, "Martin Luther", "", "martin-luther", "paul"),
            lb(1484, 1531, "Ulrich Zwingli", "", None, "paul"),
            lb(1491, 1556, "Ignatius of Loyola", "", None, "rome"),
            lb(1494, 1536, "William Tyndale", "", None, "paul"),
            lb(1496, 1561, "Menno Simons", "", None, "paul"),
            lb(1497, 1560, "Philip Melanchthon", "", None, "paul"),
            lb(1509, 1564, "John Calvin", "", "john-calvin", "paul"),
            lb(1515, 1582, "Teresa of Avila", "", None, "rome"),
            lb(1542, 1621, "Robert Bellarmine", "", None, "rome"),
        ]},
        {"label": "Councils and synods", "bars": [
            br(1414, 1418, "Constance", "", None, "rome"),
            br(1512, 1517, "Lateran V", "", None, "rome"),
            br(1545, 1563, "Trent", "", None, "rome"),
            br(1643, 1653, "Westminster Assembly", "", None, "church"),
        ]},
        {"label": "Bibles", "marks": [
            mk(1382, "Wycliffe Bible", "English, from the Latin, about 1382", "", None, "gospel"),
            mk(1455, "Gutenberg Bible", "the Latin Vulgate, about 1455", "", None, "gospel"),
            mk(1516, "Erasmus' Greek New Testament", "", "", None, "gospel"),
            mk(1522, "Luther's New Testament", "German", "", None, "gospel"),
            mk(1526, "Tyndale's New Testament", "English, from the Greek", "", None, "gospel"),
            mk(1534, "Luther's whole Bible", "", "", None, "gospel"),
            mk(1560, "Geneva Bible", "", "", None, "gospel"),
            mk(1582, "Rheims New Testament", "Catholic English", "", None, "gospel"),
            mk(1611, "King James Bible", "", "", "versions-authorized", "gospel"),
        ]},
        {"label": "Events and confessions", "marks": [
            mk(1415, "Hus burned at Constance", "", ""),
            mk(1517, "Luther's 95 Theses", "", ""),
            mk(1521, "Diet of Worms", "", ""),
            mk(1527, "Schleitheim Confession", "Anabaptist", "", None, "church"),
            mk(1530, "Augsburg Confession", "Lutheran", "", None, "church"),
            mk(1534, "Act of Supremacy", "England", ""),
            mk(1536, "Calvin's Institutes", "first edition", ""),
            mk(1540, "Jesuits approved", "", "", None, "rome"),
            mk(1555, "Peace of Augsburg", "", ""),
            mk(1563, "Heidelberg Catechism", "Reformed", "", None, "church"),
            mk(1566, "Roman Catechism", "Catholic", "", None, "rome"),
            mk(1571, "Thirty-Nine Articles", "Anglican, final form", "", None, "church"),
            mk(1618, "Synod of Dort", "Reformed, 1618-1619", "", None, "church"),
            mk(1648, "Peace of Westphalia", "", ""),
        ]},
    ],
    "views": [
        {"title": "How Protestants tell it",
         "text": "Protestant histories begin with Wycliffe and Hus, who appealed to Scripture against teachers of their day, and see in 1517 the recovery "
                 "of the gospel of justification by faith, carried by printed Bibles in the common tongue. They count the confessions of 1530-1648 as "
                 "the churches' answer to the question \"What does Scripture teach?\""},
        {"title": "How Catholics tell it",
         "text": "Catholic histories set the period within the church's long work of reform: the Fifth Lateran Council (1512-1517) before Luther, and "
                 "after him the Council of Trent, new orders such as the Jesuits, and reformers of prayer such as Teresa of Avila. Older Catholic histories called the "
                 "break the Protestant revolt; most now speak of the Protestant Reformation and the Catholic Reformation, and of Trent's decrees as the church's answer."},
        {"title": "Others",
         "text": "Orthodox churches were drawn in from outside: Patriarch Jeremias II answered the Lutheran theologians of Tubingen (1576-1581), and in 1672 the Synod "
                 "of Jerusalem answered the Calvinist confession published under Cyril Lucaris's name (1629) with the Confession of Dositheus. "
                 "The Anabaptists, who baptised only believers, are the forebears of the Mennonites and the Amish."},
    ],
    "refs": ["Romans 1:16-17", "2 Timothy 3:16-17", "Ephesians 4:4-6"],
    "links": [{"label": "Church history", "href": "church-history/"}],
    "articles": ["martin-luther", "john-calvin"],
    "first_on": [],
    "members": ["versions-authorized"],
}

# ── 66. Chiasms: passages whose parts mirror each other ─────────────────────────────────────
def cl(k, t, ref=None): return {"k": k, "t": t, **({"ref": ref} if ref else {})}
chiasms = {
    "id": "chiasms", "kind": "chiasm",
    "title": "Chiasms: passages that mirror themselves",
    "caption": "A chiasm (from the Greek letter chi, X) sets parts in a mirror: A B C, then C B A, often with the weight at the turn. The "
               "first two are plain in any translation. The longer three are scholars' proposals, each named with who made it; they are argued, "
               "not settled, and other readers outline the same passages differently.",
    "figures": [
        {"title": "Life for life", "ref": "Genesis 9:6", "by": "Plain in the verse; in Hebrew the six words mirror exactly.", "lines": [
            cl("A", "Whoever sheds"), cl("B", "the blood"), cl("C", "of man,"), cl("C'", "by man"), cl("B'", "his blood"), cl("A'", "will be shed"),
        ], "note": "The reason follows: \"for in His own image God has made mankind\" (Genesis 9:6)."},
        {"title": "Hearts, ears, eyes", "ref": "Isaiah 6:10", "by": "Plain in the verse; Jesus quotes it in Matthew 13:15.", "lines": [
            cl("A", "Make the hearts of this people calloused;"), cl("B", "deafen their ears"), cl("C", "and close their eyes."),
            cl("C'", "Otherwise they might see with their eyes,"), cl("B'", "hear with their ears,"), cl("A'", "understand with their hearts, and turn and be healed."),
        ]},
        {"title": "The flood", "ref": "Genesis 6:10-9:19", "by": "Proposed by Gordon Wenham (1978); shortened here.", "lines": [
            cl("A", "Noah and his three sons", "Genesis 6:10"),
            cl("B", "God will establish His covenant; the ark", "Genesis 6:18"),
            cl("C", "Food gathered for the ark", "Genesis 6:21"),
            cl("D", "Seven days, then forty days of rain", "Genesis 7:4"),
            cl("E", "The waters cover the mountaintops", "Genesis 7:20"),
            cl("F", "The waters prevail 150 days", "Genesis 7:24"),
            cl("X", "\"But God remembered Noah\"", "Genesis 8:1"),
            cl("F'", "After 150 days the waters go down", "Genesis 8:3"),
            cl("E'", "The tops of the mountains are seen", "Genesis 8:5"),
            cl("D'", "Forty days, then waiting seven days", "Genesis 8:6-12"),
            cl("C'", "All things given as food", "Genesis 9:3"),
            cl("B'", "God establishes His covenant", "Genesis 9:9"),
            cl("A'", "Noah's three sons come out of the ark", "Genesis 9:18-19"),
        ], "note": "The days are told twice: as a mirror here, and as a calendar of months and days through the year of the flood."},
        {"title": "Seek Me and live", "ref": "Amos 5:1-17", "by": "Proposed by Jan de Waard (1977).", "lines": [
            cl("A", "A lament over Israel", "Amos 5:1-3"),
            cl("B", "\"Seek Me and live!\"", "Amos 5:4-6"),
            cl("C", "They turn justice into wormwood", "Amos 5:7"),
            cl("X", "The Maker of the stars and the sea: \"the LORD is His name\"", "Amos 5:8-9"),
            cl("C'", "They hate the one who speaks with integrity", "Amos 5:10-13"),
            cl("B'", "\"Seek good, not evil, so that you may live.\"", "Amos 5:14-15"),
            cl("A'", "Wailing in all the squares", "Amos 5:16-17"),
        ]},
        {"title": "Daniel's Aramaic chapters", "ref": "Daniel 2-7", "by": "Proposed by Adrien Lenglet (1972); the Aramaic runs from Daniel 2:4 to the end of chapter 7.", "lines": [
            cl("A", "Four kingdoms, then God's kingdom that \"will never be destroyed\"", "Daniel 2:44"),
            cl("B", "Three men kept alive in the fiery furnace", "Daniel 3"),
            cl("C", "A proud king humbled: Nebuchadnezzar", "Daniel 4"),
            cl("C'", "A proud king judged: Belshazzar", "Daniel 5"),
            cl("B'", "Daniel kept alive in the lions' den", "Daniel 6"),
            cl("A'", "Four beasts, then the kingdom \"that will never be destroyed\"", "Daniel 7:14"),
        ]},
    ],
    "views": [{"title": "Seen or made?",
               "text": "Some mirrors are beyond doubt, like Genesis 9:6. Longer proposals are harder to judge, because with enough freedom a pattern can be "
                       "found almost anywhere. Scholars test them by asking whether the matching parts use the same words, whether the centre is "
                       "the passage's point, and whether the outline leaves nothing out. Readers who doubt a proposal still find that it points to "
                       "real echoes in the text."}],
    "refs": ["Genesis 9:6", "Isaiah 6:9-10", "Genesis 6-9", "Amos 5:1-17", "Daniel 2-7"],
    "articles": ["poetry-hebrew", "poetry"],
    "first_on": [],
    "members": ["flood", "noah", "amos", "daniel"],
}

# ── 67. The family tree of the churches ─────────────────────────────────────────────────────
N = []
n("apostles", "The apostles' church", 3.4, 0, "Acts 2:41-47", a="church", sub=["Jerusalem, AD 30 or 33"],
  note="The church begins in Jerusalem at Pentecost and spreads through the Roman world and beyond (Acts 1:8; 2:41-47).")
n("councils", "The church of the councils", 3.4, 1, "", a="council", sub=["Nicaea 325 to Chalcedon 451"],
  note="The bishops of East and West met in council to confess the faith of Scripture against error; see the drawing of the seven councils.")
n("east", "Church of the East", 0, 2, "", a="council-of-ephesus", sub=["did not receive Ephesus", "431; Persia to China"],
  note="The church beyond Rome's eastern border did not receive the Council of Ephesus (431). It took the gospel across Asia to India and China; "
       "in 1994 it confessed a common faith in Christ with the Catholic Church.")
n("oriental", "Oriental Orthodox", 1.15, 2, "", a="", sub=["did not receive Chalcedon", "451; Coptic, Syriac, others"],
  note="These churches did not receive the wording of Chalcedon (451) and confess Christ as one nature from two. Since the 1960s and 1970s (with Rome from 1973) they have said "
       "with Catholic and Orthodox leaders that the faith in Christ is the same, in different words.")
n("chalcedon", "East and West together", 3.4, 2, "", a="", sub=["one communion", "until 1054"],
  note="The Greek East and the Latin West stayed in one communion for centuries, while differences grew: language, the pope's authority, and the "
       "words \"and the Son\" added to the Creed in the West.")
n("orthodox", "Eastern Orthodox", 2.3, 3, "", a="", sub=["Greek, Russian and others", "from 1054"],
  note="The churches of the East in communion with Constantinople. 1054, when legates of Rome and the patriarch excommunicated each other, is the "
       "usual date of the split, though it grew over centuries; the two churches lifted the excommunications in 1965. The Orthodox Church holds "
       "that it is the one church continuing from the apostles.")
n("catholic", "Catholic", 4.5, 3, "", a="", sub=["with the bishop of Rome", "from 1054"],
  note="The churches of the West in communion with the bishop of Rome, with the Eastern Catholic churches, most of which entered communion with Rome later (the Maronites hold that they never left it). The Catholic Church "
       "holds that it is the one church continuing from the apostles.")
n("lutheran", "Lutheran", 3.0, 4, "", a="martin-luther", sub=["Wittenberg, 1517", "Augsburg, 1530"],
  note="From Martin Luther's teaching in Wittenberg; the Augsburg Confession (1530) and the Book of Concord (1580) state its faith.")
n("reformed", "Reformed and Presbyterian", 4.15, 4, "", a="john-calvin", sub=["Zurich and Geneva", "1520s-1540s"],
  note="From Zwingli's reform at Zurich and Calvin's at Geneva; its confessions include the Heidelberg Catechism (1563), the Canons of Dort "
       "(1619) and the Westminster Confession (1646). Presbyterian and many Congregational churches belong to this family.")
n("anglican", "Anglican", 5.3, 4, "", a="", sub=["England, 1534"],
  note="The Church of England separated from Rome under Henry VIII (Act of Supremacy, 1534); its Prayer Book and Articles took shape under "
       "Edward VI and Elizabeth I. Anglicans hold that the English church continued, reformed, rather than began anew.")
n("anabaptist", "Anabaptist", 3.6, 5, "", a="", sub=["Zurich, 1525", "believers' baptism"],
  note="Conrad Grebel, Felix Manz and others, who had followed Zwingli's reform at Zurich, broke with him over infant baptism and in January 1525 began to baptise only those who professed faith. Mennonites, the Amish and the Hutterites come from them.")
n("baptist", "Baptist", 4.75, 5, "", a="", sub=["Amsterdam, 1609"],
  note="Baptists began among English Separatists who had left the Church of England: John Smyth's congregation of exiles in Amsterdam began believers' baptism in 1609; English Particular Baptists followed in the "
       "1630s-1640s. Historians differ on how far Anabaptists shaped them.")
n("methodist", "Methodist", 5.9, 5, "", a="", sub=["the Wesleys, from 1739"],
  note="A revival led by John and Charles Wesley within the Church of England; American Methodists organised as a church in 1784, and British "
       "Methodists separated after John Wesley's death (1791).")
n("pentecostal", "Pentecostal", 5.9, 6, "", a="pentecost", sub=["Azusa Street, 1906"],
  note="A movement that began in the Holiness churches, which came from Methodism, with the revival at Azusa Street in Los Angeles (1906), "
       "after Charles Parham's teaching at Topeka (1901), teaching a baptism in the Spirit with speaking in tongues (Acts 2:4). The charismatic renewal later carried this into many other churches.")
church_tree = {
    "id": "church-family-tree", "kind": "tree",
    "title": "The family tree of the churches",
    "caption": "Where the main Christian traditions came from, and when each parted from the others, by the dates the churches themselves give. "
               "The lines show descent and nothing more: each tradition tells its own history, and the Catholic and the Orthodox Church each hold that "
               "it is the one church continuing from the apostles; Lutheran and Anglican churches hold that they are the church of the West reformed, not new churches (Augsburg Confession, conclusion of part 1). Not every church is drawn, and each branch has divided further. Only churches "
               "that hold the faith of the historic creeds are drawn.",
    "unit": [166, 96], "box": [160, 72],
    "nodes": N,
    "families": [{"from": "apostles", "to": ["councils"]}, {"from": "councils", "to": ["east", "oriental", "chalcedon"]},
                 {"from": "chalcedon", "to": ["orthodox", "catholic"]},
                 {"from": "catholic", "to": ["lutheran", "reformed", "anglican"]}, {"from": "reformed", "to": ["anabaptist"]},
                 {"from": "anglican", "to": ["baptist", "methodist"]}, {"from": "methodist", "to": ["pentecostal"]}],
    "marriages": [],
    "refs": ["Acts 2:41-47", "John 17:20-23", "Ephesians 4:3-6"],
    "links": [{"label": "The seven councils", "href": "biblepedia/?cat=diagrams#diagram-seven-councils"},
              {"label": "The Reformation era", "href": "biblepedia/?cat=diagrams#diagram-reformation-era"},
              {"label": "Church history", "href": "church-history/"}],
    "articles": ["schism"],
    "first_on": [],
    "further": ["church", "council", "council-of-ephesus", "martin-luther", "john-calvin"],
}

# ── 44. Nehemiah's gates ────────────────────────────────────────────────────────────────────
# Nehemiah 3 in order round the wall, from the Sheep Gate west, south, and up the east side.
def wg(n, label, a, builders, mark=False):
    return {"n": n, "label": label, "a": a if has(a) else None, "b": builders, **({"mark": True} if mark else {})}
def bl(label, ref): return {"label": label, "years": "", "ref": "Nehemiah " + ref}
_GATES = [
    wg(1, "Sheep Gate", "sheep-gate", [bl("Eliashib the high priest and the priests, as far as the Tower of the Hundred and the Tower of Hananel", "3:1"),
                                      bl("The men of Jericho", "3:2"), bl("Zaccur son of Imri", "3:2")], mark=True),
    wg(2, "Fish Gate", "", [bl("The sons of Hassenaah", "3:3"), bl("Meremoth son of Uriah", "3:4"), bl("Meshullam son of Berechiah", "3:4"),
                           bl("Zadok son of Baana", "3:4"), bl("The Tekoites, though their nobles would not work", "3:5")]),
    wg(3, "Jeshanah Gate", "jeshanah", [bl("Joiada son of Paseah and Meshullam son of Besodeiah", "3:6"),
                                        bl("Melatiah, Jadon and the men of Gibeon and Mizpah", "3:7"),
                                        bl("Uzziel the goldsmith and Hananiah son of the perfumer, as far as the Broad Wall", "3:8"),
                                        bl("Rephaiah son of Hur", "3:9"), bl("Jedaiah son of Harumaph, across from his house", "3:10"), bl("Hattush", "3:10"),
                                        bl("Malchijah and Hasshub, with the Tower of the Ovens", "3:11"), bl("Shallum, with the help of his daughters", "3:12")]),
    wg(4, "Valley Gate", "", [bl("Hanun and the people of Zanoah, with a thousand cubits of wall", "3:13")]),
    wg(5, "Dung Gate", "dung-gate", [bl("Malchijah son of Rechab", "3:14")]),
    wg(6, "Fountain Gate", "", [bl("Shallun son of Col-hozeh, with the wall of the Pool of Shelah", "3:15"),
                               bl("Nehemiah son of Azbuk (not the governor), to the tombs of David", "3:16"),
                               bl("The Levites under Rehum, and Hashabiah", "3:17"), bl("Their countrymen under Binnui", "3:18"),
                               bl("Ezer son of Jeshua, at the angle", "3:19"), bl("Baruch son of Zabbai, who worked \"diligently\"", "3:20"),
                               bl("Meremoth, a second section", "3:21"), bl("The priests of the surrounding area", "3:22"),
                               bl("Benjamin and Hasshub, and Azariah, beside their houses", "3:23"), bl("Binnui son of Henadad", "3:24"),
                               bl("Palal son of Uzai, by the tower of the palace", "3:25")]),
    wg(7, "Water Gate", "", [bl("Pedaiah son of Parosh and the temple servants on Ophel", "3:25-26"), bl("The Tekoites, a second section", "3:27")]),
    wg(8, "Horse Gate", "horse-gate", [bl("The priests, each in front of his own house", "3:28")]),
    wg(9, "East Gate", "east-gate", [bl("Zadok son of Immer", "3:29"), bl("Shemaiah, the guard of the East Gate", "3:29"),
                                     bl("Hananiah and Hanun", "3:30"), bl("Meshullam son of Berechiah, by his own quarters", "3:30")]),
    wg(10, "Inspection Gate", "", [bl("Malchijah the goldsmith", "3:31"), bl("The goldsmiths and merchants, back to the Sheep Gate", "3:32")]),
]
nehemiah_gates = {
    "id": "nehemiahs-gates", "kind": "ring", "start": 20, "ccw": True, "compass": "N ↑",
    "title": "Nehemiah's wall: the gates and who built them",
    "caption": "Nehemiah 3 goes round the rebuilt wall of Jerusalem in order: from the Sheep Gate north of the temple, west along the north wall, south down "
               "the west side, round the City of David and back up the east side. The ring keeps that order but not the shape or the distances, and "
               "where several gates stood is approximate: later building has covered them. Below, the builders are listed from each gate to the next, "
               "as the chapter names them. The work was done in fifty-two days (Nehemiah 6:15).",
    "ring": [{k: v for k, v in g.items() if k != "b"} for g in _GATES],
    "center": ["Jerusalem's wall", "rebuilt in 52 days", "Nehemiah 6:15"],
    "mark_note": "Where the work began and ended (Nehemiah 3:1, 32)",
    "table": {"caption": "Who built, from each gate to the next (Nehemiah 3)", "head": ["Gate", "Builders, in the chapter's order"],
              "rows": [{"land": g["label"], "a": g["a"], "steps": g["b"]} for g in _GATES]},
    "views": [
        {"title": "The dedication",
         "text": "When the wall was finished Nehemiah set two thanksgiving choirs on top of it, and they walked round in opposite directions. One went right, "
                 "toward the Dung Gate, up the steps of the City of David by the Fountain Gate, to the Water Gate on the east (Nehemiah 12:31, 37). The other went "
                 "left past the Tower of the Ovens and the Broad Wall, over the Gate of Ephraim, the Jeshanah Gate and the Fish Gate, past the towers to the Sheep "
                 "Gate, and stopped at the Gate of the Guard (12:38-39). The two met in the house of God (12:40). The Gate of Ephraim and the Gate of the Guard "
                 "are not named in chapter 3."},
    ],
    "refs": ["Nehemiah 2:11-20", "Nehemiah 3", "Nehemiah 6:15-16", "Nehemiah 12:27-43"],
    "articles": ["gate", "nehemiah", "sheep-gate", "dung-gate", "horse-gate", "east-gate", "old-gate", "jeshanah", "wall", "eliashib"],
    "first_on": ["gate"],
}

# ── 45. The table of nations ────────────────────────────────────────────────────────────────
# Genesis 10 left to right. Each childless name takes a row; a parent sits beside the middle of
# its children. Names as the BSB spells them; "side" is what the name is usually linked with,
# hedged as the table in the table-of-nations article hedges it.
def tn(label, v, side=None, a=None, kids=()):
    return {"label": label, "v": v, "side": side, "a": a if a is not None else label.lower(), "kids": list(kids)}
_TN = tn("Noah", "10:1", kids=[
    tn("Japheth", "10:2", kids=[
        tn("Gomer", "10:2", "often the Cimmerians", kids=[
            tn("Ashkenaz", "10:3", "often the Scythians"), tn("Riphath", "10:3", "uncertain"), tn("Togarmah", "10:3", "probably eastern Anatolia")]),
        tn("Magog", "10:2", "uncertain; named with Gog (Ezekiel 38:2)"),
        tn("Madai", "10:2", "the Medes"),
        tn("Javan", "10:2", "the Greeks", kids=[
            tn("Elishah", "10:4", "probably Cyprus"), tn("Tarshish", "10:4", "a far western port, perhaps in Spain"),
            tn("Kittites", "10:4", "Kition, on Cyprus", a="kittim"), tn("Rodanites", "10:4", "probably Rhodes; Dodanim in some copies", a="dodanim")]),
        tn("Tubal", "10:2", "a people of Anatolia"), tn("Meshech", "10:2", "a people of Anatolia"), tn("Tiras", "10:2", "uncertain")]),
    tn("Ham", "10:6", kids=[
        tn("Cush", "10:6", "south of Egypt", kids=[
            tn("Seba", "10:7", "uncertain; Arabia or Africa"), tn("Havilah", "10:7", "Arabia"), tn("Sabtah", "10:7", "probably Arabia"),
            tn("Raamah", "10:7", "south Arabia", kids=[tn("Sheba", "10:7", "the Sabaeans of south Arabia"), tn("Dedan", "10:7", "north-west Arabia")]),
            tn("Sabteca", "10:7", "uncertain", a="sabtecha"),
            tn("Nimrod", "10:8-12", "a kingdom in Babylon; Nineveh built by him or by Asshur (10:11)")]),
        tn("Mizraim", "10:6", "Egypt", kids=[
            tn("Ludites", "10:13", "uncertain", a="ludim"), tn("Anamites", "10:13", "uncertain", a="anamim"), tn("Lehabites", "10:13", "probably Libyans", a=""),
            tn("Naphtuhites", "10:13", "probably the Nile delta", a="naphtuhim"), tn("Pathrusites", "10:14", "Upper Egypt (Pathros)", a=""),
            tn("Casluhites", "10:14", "from whom the Philistines came", a="casluhim"), tn("Caphtorites", "10:14", "Caphtor, usually Crete", a="caphtor")]),
        tn("Put", "10:6", "probably Libya", a="phut"),
        tn("Canaan", "10:6", "the land of Canaan", kids=[
            tn("Sidon", "10:15", "the Phoenician city"), tn("Hittites", "10:15", "the sons of Heth in Canaan", a="heth"),
            tn("Jebusites", "10:16", "Jebus, that is, Jerusalem"), tn("Amorites", "10:16", "hill peoples of Canaan and Syria"),
            tn("Girgashites", "10:16", "Canaan", a=""), tn("Hivites", "10:17", "Gibeon and Shechem"), tn("Arkites", "10:17", "Arqa, on the Lebanese coast", a="arkite"),
            tn("Sinites", "10:17", "near Arqa", a="sinite"), tn("Arvadites", "10:18", "the island city of Arvad", a=""),
            tn("Zemarites", "10:18", "Sumur, on the Syrian coast", a="zemarite"), tn("Hamathites", "10:18", "Hamath, on the Orontes", a="hamath")])]),
    tn("Shem", "10:21", kids=[
        tn("Elam", "10:22", "the land of Elam, east of Babylon"), tn("Asshur", "10:22", "Assyria"),
        tn("Arphaxad", "10:22", "the line of Abraham", kids=[
            tn("Shelah", "10:24", kids=[tn("Eber", "10:24", "name of the Hebrews", kids=[
                tn("Peleg", "10:25", "\"in his days the earth was divided\"; Abraham's line"),
                tn("Joktan", "10:25", "Arabian peoples", kids=[
                    tn("Almodad", "10:26"), tn("Sheleph", "10:26", a=""), tn("Hazarmaveth", "10:26", "Hadramaut, in south Arabia", a=""),
                    tn("Jerah", "10:26", a=""), tn("Hadoram", "10:27"), tn("Uzal", "10:27", "by tradition, Sanaa"), tn("Diklah", "10:27", a=""),
                    tn("Obal", "10:28"), tn("Abimael", "10:28"), tn("Sheba", "10:28", "south Arabia"), tn("Ophir", "10:29", "the land of gold (1 Kings 9:28)"),
                    tn("Havilah", "10:29", "Arabia"), tn("Jobab", "10:29")])])])]),
        tn("Lud", "10:22", "uncertain; often Lydia"),
        tn("Aram", "10:22", "the Arameans, Syria", kids=[
            tn("Uz", "10:23", "the land of Job (Job 1:1)"), tn("Hul", "10:23"), tn("Gether", "10:23", a=""), tn("Mash", "10:23")])])])
N, _fam, _row = [], [], [0.0]
# lay out the leaves first so each parent can sit by its children: walk, then sort rows
def _walk(t, gen, line, key):
    ids = []
    if gen == 1 and _row[0] > 0: _row[0] += 0.6
    for c in t["kids"]:
        ids.append(_walk(c, gen + 1, line or (t["label"].lower() if gen == 1 else None), key + "-" + c["label"].lower()))
    if ids:
        y = (N[ids[0]]["y"] + N[ids[-1]]["y"]) / 2
        _fam.append({"from": key, "to": [N[i]["k"] for i in ids]})
    else:
        y = _row[0]; _row[0] += 1
    a = t["a"]
    tone = line or (t["label"].lower() if gen == 1 else None)
    node = {"k": key, "label": t["label"], "x": gen, "y": round(y, 2), "ref": "Genesis " + t["v"], "a": a if has(a) else None, **({"tone": tone} if tone else {})}
    if t["side"]: node["side" if not ids else "over"] = t["side"]
    N.append(node)
    return len(N) - 1
_walk(_TN, 0, None, "noah")
_fam.reverse()
assert sum(1 for x in N if x["x"] >= 2) == 70, sum(1 for x in N if x["x"] >= 2)   # the seventy of Genesis 10, Nimrod among them
nations = {
    "id": "table-of-nations", "kind": "tree", "across": True,
    "title": "The table of nations",
    "caption": "Genesis 10 traces the peoples Israel knew to the three sons of Noah, in the order Japheth, Ham, Shem. Read across: each name's sons are to its right. "
               "Many names are also the names of peoples or lands; the note in italics is what each is usually linked with, and many are uncertain. "
               "Jewish tradition counts seventy nations here; the Greek Old Testament, which adds Elishah among Japheth's sons and Cainan son of Arphaxad (compare Luke 3:36), counts seventy-two. "
               "The same two numbers appear in the manuscripts of Luke 10:1, where Jesus sends out seventy or seventy-two. "
               "The chapter does not tell how every people of the earth is related to these names.",
    "unit": [150, 27], "box": [112, 22], "sidew": 250,
    "nodes": N, "families": _fam,
    "views": [
        {"title": "One human family",
         "text": "The chapter's point is that all peoples have one origin: \"From one man He made every nation of men\" (Acts 17:26). It is not a chart of races. "
                 "The curse spoken after the flood fell on Canaan, not on Ham (Genesis 9:25), and its later use to defend the enslavement of Africans has no ground in the text. "
                 "The scattering of the nations is told at Babel (Genesis 11:1-9); the answer to it begins with Abraham, through whom \"all the families of the earth will be blessed\" (Genesis 12:3)."},
    ],
    "refs": ["Genesis 10", "1 Chronicles 1:4-27", "Genesis 11:1-26", "Acts 17:26"],
    "articles": ["table-of-nations", "noah", "shem", "ham", "japheth"],
    "first_on": ["table-of-nations"],
}

# ── 46. Daniel 11: the kings of the South and the North ─────────────────────────────────────
# The lanes again: Ptolemies (the South) left, Seleucids (the North) right, and the verses between,
# each bar the years the verse is usually taken to describe. Dates BC are about.
def dk(lane, label, a, f, t, ref, note, sole=None, verdict=None):
    return {"lane": lane, "label": label, "a": a if has(a) else None, "from": f, "to": t, **({"sole": sole} if sole else {}),
            "verdict": verdict, "vref": None, "ref": ref, "note": note}
_PTOL, _SEL, _ANT4 = "ptolemaeus-or-ptolemy", "seleucus", "antiochus-iv-antiochus-epiphanes"
_D11 = [
    dk("israel", "Ptolemy I", _PTOL, 305, 282, "Daniel 11:5", "Governor of Egypt from 323, king from 305."),
    dk("israel", "Ptolemy II", _PTOL, 285, 246, "Daniel 11:6", "Reigned with his father from 285. Father of Berenice.", sole=282),
    dk("israel", "Ptolemy III", _PTOL, 246, 222, "Daniel 11:7-9", "Berenice's brother."),
    dk("israel", "Ptolemy IV", _PTOL, 222, 204, "Daniel 11:11-12", "Won at Raphia, 217."),
    dk("israel", "Ptolemy V", _PTOL, 204, 180, "Daniel 11:14-17", "Came to the throne as a boy; married Cleopatra I, daughter of Antiochus III."),
    dk("israel", "Ptolemy VI", _PTOL, 180, 145, "Daniel 11:25-27", "Defeated by Antiochus IV in 170-169."),
    dk("judah", "Seleucus I", _SEL, 305, 281, "Daniel 11:5", "Once a commander under Ptolemy; ruled from Syria to Persia."),
    dk("judah", "Antiochus I", "antiochus", 292, 261, "Daniel 11:5-6", "Reigned with his father from 292; the chapter passes over him.", sole=281),
    dk("judah", "Antiochus II", "antiochus", 261, 246, "Daniel 11:6", "Married Berenice, putting away his wife Laodice."),
    dk("judah", "Seleucus II", _SEL, 246, 225, "Daniel 11:7-9", "Invaded by Ptolemy III."),
    dk("judah", "Seleucus III", _SEL, 225, 223, "Daniel 11:10", "One of the \"sons\" of 11:10."),
    dk("judah", "Antiochus III", "antiochus", 223, 187, "Daniel 11:10-19", "\"The Great\"; took Judea from Egypt in 200-198."),
    dk("judah", "Seleucus IV", _SEL, 187, 175, "Daniel 11:20", "Sent Heliodorus for the temple treasure (2 Maccabees 3)."),
    dk("judah", "Antiochus IV", _ANT4, 175, 164, "Daniel 11:21-35", "Called himself Epiphanes, \"God made manifest\"; his enemies called him Epimanes, \"the madman\".", verdict="evil"),
    dk("prophets", "11:3-4 Alexander", "alexander-the-great", 336, 301, "Daniel 11:3-4",
       "\"A mighty king\": Alexander the Great (336-323). After his death his generals divided the empire; by the battle of Ipsus (301) four kingdoms stood, \"toward the four winds of heaven\"."),
    dk("prophets", "11:5 South and North", None, 305, 281, "Daniel 11:5",
       "Ptolemy I grew strong in Egypt, but Seleucus, once one of his commanders, came to rule the greater kingdom."),
    dk("prophets", "11:6 a daughter given", None, 252, 246, "Daniel 11:6",
       "Berenice, daughter of Ptolemy II, married Antiochus II about 252 to seal a peace. After his death she and her son were killed (246)."),
    dk("prophets", "11:7-9 her brother", None, 246, 241, "Daniel 11:7-9",
       "Ptolemy III, \"one from her family line\", invaded the North and carried off its images and treasure to Egypt (the Third Syrian War)."),
    dk("prophets", "11:10-12 Raphia", None, 223, 217, "Daniel 11:10-12",
       "The sons of Seleucus II made war; Ptolemy IV beat Antiochus III at Raphia in 217 \"but he will not triumph\": he did not follow up the victory."),
    dk("prophets", "11:13-16 the North returns", None, 202, 198, "Daniel 11:13-16",
       "Antiochus III came back with a larger army, beat Egypt at Panium (200), took Sidon after a siege (198) and held Judea, \"the Beautiful Land\"."),
    dk("prophets", "11:17 a daughter to the South", None, 194, 193, "Daniel 11:17",
       "He gave his daughter Cleopatra I to Ptolemy V, hoping to rule Egypt through her, \"but his plan will not succeed\": she took her husband's side."),
    dk("prophets", "11:18-19 a commander", None, 192, 187, "Daniel 11:18-19",
       "He turned to the coasts of Asia Minor and Greece; the Roman commander Lucius Scipio beat him at Magnesia (190). He died in 187 while plundering a temple in Elymais."),
    dk("prophets", "11:20 the tax collector", None, 187, 175, "Daniel 11:20",
       "Seleucus IV, weighed down by tribute owed to Rome, sent Heliodorus to seize the temple treasure. He was murdered, \"not in anger or in battle\"."),
    dk("prophets", "11:21-24 a despicable person", None, 175, 170, "Daniel 11:21-24",
       "Antiochus IV took the throne from the rightful heir. The high priest Onias III, \"a prince of the covenant\", was put out of office and later murdered (171)."),
    dk("prophets", "11:25-28 against the South", None, 170, 169, "Daniel 11:25-28",
       "He beat Ptolemy VI; the two kings \"will speak lies at the same table\". On his way home he plundered the temple (1 Maccabees 1:20-24)."),
    dk("prophets", "11:29-30 ships of Kittim", "kittim", 168, 168, "Daniel 11:29-30",
       "On his second march into Egypt a Roman envoy, come by sea, drew a circle round him in the sand and ordered him out. He turned his rage on Jerusalem."),
    dk("prophets", "11:31 the abomination", "abomination-of-desolation", 167, 167, "Daniel 11:31",
       "His forces stopped the daily sacrifice and set up a pagan altar on the altar of burnt offering in December 167 (1 Maccabees 1:54, 59). Jesus took up the words for a desolation still to come (Matthew 24:15)."),
    dk("prophets", "11:32-35 the faithful", "maccabees", 167, 164, "Daniel 11:32-35",
       "\"The people who know their God will firmly resist him.\" The Maccabees rose; many died. The temple was cleansed in 164 (1 Maccabees 4:52-59), remembered at the Feast of Dedication (John 10:22)."),
    dk("prophets", "11:36-45 three readings", "antichrist", 164, 164, "Daniel 11:36-45",
       "\"Then the king will do as he pleases and will exalt and magnify himself above every god.\" Who this king is, and when, is read three ways: see below the chart."),
]
daniel11 = {
    "id": "daniel-11", "kind": "lanes", "k": 4.5, "tick": 25, "pw": 300,
    "title": "Daniel 11: the kings of the South and the North",
    "caption": "Daniel 11 foretells the wars between the \"king of the South\" and the \"king of the North\": the Ptolemies of Egypt and the Seleucids of Syria, "
               "the two kingdoms that took Judea between them after Alexander. Years run down the page, in BC; every date is about. In the middle, each bar marks "
               "the years a verse is usually taken to describe; choose a name to read more. Verse 2's four Persian kings come before the chart. "
               "Verses 3 to 35 fit these events closely; who the king of verses 36 to 45 is, Christians read in different ways.",
    "from": 336, "to": 145,
    "lanes": [{"k": "israel", "label": "King of the South: Egypt"}, {"k": "prophets", "label": "Daniel 11"}, {"k": "judah", "label": "King of the North: Syria"}],
    "who": {"israel": "king of the South", "judah": "king of the North", "prophets": "Daniel"},
    "legend": [["is-none", "A king of the South or North"], ["is-evil", "Antiochus IV, the \"despicable person\" (11:21)"],
               ["is-shared", "Years shared with his father"], ["is-prophet", "The years a verse describes"]],
    "bars": _D11,
    "marks": [
        {"y": 323, "label": "Alexander dies", "ref": "Daniel 11:4"},
        {"y": 217, "label": "Battle of Raphia", "ref": "Daniel 11:11"},
        {"y": 198, "label": "Judea passes to Syria", "ref": "Daniel 11:16"},
        {"y": 167, "label": "The temple defiled", "ref": "Daniel 11:31"},
        {"y": 164, "label": "The temple cleansed", "ref": "Daniel 11:35"},
    ],
    "views": [
        {"title": "Still Antiochus",
         "text": "The king of verse 36 is the same man as in verses 21 to 35, Antiochus IV. Most modern scholars read it so, as Porphyry did in the third century. "
                 "Verses 40 to 45 are the hard part for this reading: Antiochus died in Persia in 164, not \"between the sea and the beautiful holy mountain\" (11:45)."},
        {"title": "The Antichrist at the end",
         "text": "The chapter turns at verse 36 from Antiochus to the last enemy of God's people. \"The time of the end\" (11:35, 40), the great distress and the "
                 "resurrection that follow at once (12:1-2) look past the second century BC to the end of history (compare 2 Thessalonians 2:3-4). Jerome read it so, "
                 "and so do most futurist interpreters."},
        {"title": "Antiochus as a picture of what is to come",
         "text": "The prophecy speaks of Antiochus, but through him of a greater enemy he foreshadows, as Jesus applied the abomination of 11:31 to a desolation "
                 "still to come (Matthew 24:15). Many older commentators read it so. Calvin read it differently again: he took verses 36 to 45 as the Roman Empire."},
        {"title": "Written before the events",
         "text": "Because the chapter is so exact, Porphyry and many modern scholars hold it was written after the events, about 165 BC. Through the centuries the church "
                 "received it as prophecy given to Daniel in the sixth century BC, and many hold so today: Jesus speaks of \"the prophet Daniel\" (Matthew 24:15), and the God who says \"I declare the end "
                 "from the beginning\" (Isaiah 46:10) can foretell in detail."},
    ],
    "refs": ["Daniel 11", "Daniel 12:1-4", "1 Maccabees 1-4", "Matthew 24:15"],
    "articles": ["daniel", "daniel-book-of", "antiochus", "antiochus-iv-antiochus-epiphanes", "seleucid-empire", "seleucus", "ptolemaeus-or-ptolemy",
                 "abomination-of-desolation", "maccabees", "kittim"],
    "first_on": ["antiochus-iv-antiochus-epiphanes", "seleucid-empire", "ptolemaeus-or-ptolemy"],
}

# ── 47. Daniel 2's statue beside Daniel 7's beasts ──────────────────────────────────────────
# One row for each kingdom, the visions side by side, then the two main ways of naming them.
daniel_kingdoms = {
    "id": "daniel-four-kingdoms", "kind": "compare", "rowhead": "Kingdom",
    "title": "Daniel's four kingdoms: the statue, the beasts, the ram and the goat",
    "caption": "Nebuchadnezzar's dream of a statue (Daniel 2) and Daniel's vision of four beasts (Daniel 7) tell the same story twice: four kingdoms in turn, "
               "then a kingdom from God that ends them and stands forever. Daniel 8 goes over the second and third again as a ram and a goat, and names them. "
               "Only Babylon (2:38), Media and Persia (8:20) and Greece (8:21) are named in the text; the last two columns show the two main ways "
               "the rest are filled in.",
    "cols": [{"label": "Daniel 2: the statue", "ref": "Daniel 2:31-45"}, {"label": "Daniel 7: the beasts", "ref": "Daniel 7:1-27"},
             {"label": "Daniel 8: the ram and the goat", "ref": "Daniel 8:1-26"},
             {"label": "The usual reading", "ref": ""}, {"label": "Another reading", "ref": ""}],
    "colnote": ["a dream, explained to the king", "a vision, explained to Daniel", "two of the kingdoms, named", "the early church and most Christians since",
                "the Syriac church of old and many modern scholars"],
    "groups": [
        {"label": "The four kingdoms", "rows": [
            ap("The first", "babylon", [["Head of gold", "\"You are that head of gold\" (2:38)"],
                                        ["A lion with eagle's wings", "the wings torn off; given the mind of a man (7:4)"], X,
                                        ["Babylon", "named in 2:38"], ["Babylon", ""]]),
            ap("The second", None, [["Chest and arms of silver", "\"inferior to yours\" (2:39)"],
                                    ["A bear raised up on one side", "three ribs in its mouth (7:5)"],
                                    ["A ram with two horns", "\"the kings of Media and Persia\" (8:20); the longer horn grew up later (8:3)"],
                                    ["Media and Persia", "one empire, as in 8:20"], ["Media", "a Median kingdom of its own, for Darius the Mede (5:31)"]]),
            ap("The third", None, [["Belly and thighs of bronze", "it \"will rule the whole earth\" (2:39)"],
                                   ["A leopard with four wings and four heads", "\"given authority to rule\" (7:6)"],
                                   ["A goat with one great horn, then four", "\"the king of Greece\" (8:21-22); a little horn grows from one of the four (8:9)"],
                                   ["Greece", "Alexander, and the four kingdoms after him"], ["Persia", ""]]),
            ap("The fourth", None, [["Legs of iron, feet of iron and clay", "\"a divided kingdom\", \"partly strong and partly brittle\" (2:40-43)"],
                                    ["A terrifying beast with iron teeth and ten horns", "a little horn \"spoke words of arrogance\" (7:7-8, 23-25)"], X,
                                    ["Rome", "the empire in which Christ came"], ["Greece", "Alexander's successors; the little horn is Antiochus IV, as in 8:9"]]),
        ]},
        {"label": "The kingdom that ends them", "rows": [
            ap("God's kingdom", "kingdom-of-god", [["A stone cut out, not by human hands", "it strikes the feet and becomes a mountain that fills the earth (2:34-35, 44)"],
                                                   ["One like the Son of Man", "given a kingdom \"that will never be destroyed\", which the saints receive (7:13-14, 18, 27)"], X,
                                                   ["The kingdom of God in Christ", "Jesus took the title Son of Man from 7:13 (Mark 14:62)"],
                                                   ["The kingdom of God", "after the fall of the Greek kings"]]),
        ]},
    ],
    "views": [
        {"title": "Rome as the fourth kingdom",
         "text": "Hippolytus and Jerome read the four as Babylon, Medo-Persia, Greece and Rome, and so have most Christians since. On this reading the stone strikes "
                 "\"in the days of those kings\" (2:44), in the Roman world into which Christ was born, and Jesus at His trial claims Daniel's vision: \"you will see "
                 "the Son of Man sitting at the right hand of Power and coming with the clouds of heaven\" (Mark 14:62). Daniel itself treats Media and Persia as one "
                 "kingdom: one ram (8:20) and \"the law of the Medes and Persians\" (6:8)."},
        {"title": "Greece as the fourth kingdom",
         "text": "Ephrem the Syrian and others in the Syriac church, and many modern scholars, count Media and Persia as two kingdoms, so that the fourth is Greece and both little horns, "
                 "in Daniel 7 and 8, are Antiochus IV. They point to Darius the Mede, who receives the kingdom before Cyrus the Persian (5:31; 6:28). "
                 "Among modern scholars this reading usually goes with a date for Daniel in the second century BC."},
        {"title": "The ten horns and the little horn",
         "text": "Those who take the fourth kingdom as Rome differ over its horns. Many futurists see the ten horns as a last form of the Roman world, and the "
                 "little horn as the Antichrist (compare Revelation 13:1-8 and 17:12). Many Protestant writers from the seventeenth to the nineteenth centuries read the little horn as the papacy; "
                 "Luther took it as Islam and Calvin as the Caesars. The Catholic Church holds that the pope is the successor of Peter and a servant of Christ, not his enemy. "
                 "Others see the beast's horns fulfilled in the Roman world as it broke apart."},
    ],
    "refs": ["Daniel 2", "Daniel 7", "Daniel 8", "Mark 14:61-62", "Revelation 13:1-8"],
    "articles": ["daniel-book-of", "nebuchadnezzar", "son-of-man", "ancient-of-days", "kingdom-of-god", "horn", "beast", "image"],
    "first_on": ["daniel-book-of", "ancient-of-days"],
}

# ── 48. Revelation's seals, trumpets and bowls ──────────────────────────────────────────────
# The three sevens side by side, so the parallels show; the two main ways of ordering them below.
revelation_sevens = {
    "id": "revelation-seals-trumpets-bowls", "kind": "compare", "rowhead": "Number",
    "title": "Revelation's seals, trumpets and bowls",
    "caption": "Three sets of seven judgments fill the middle of Revelation: the Lamb opens the seven seals of the scroll, seven angels sound trumpets, and seven "
               "angels pour out bowls of God's wrath. Set side by side, the trumpets and the bowls strike the same things in the same order, the harm grows "
               "from a fourth (6:8) to a third (8:7-12) to everything (16:3), and each seventh brings the end, with lightning, thunder and an earthquake "
               "(8:5; 11:19; 16:18). Whether the three follow one another or tell the same story three times, Christians read in different ways.",
    "cols": [{"label": "The seals", "ref": "Revelation 6:1-8:5"}, {"label": "The trumpets", "ref": "Revelation 8:6-11:19"},
             {"label": "The bowls", "ref": "Revelation 15:1-16:21"}],
    "colnote": ["the Lamb opens the scroll (5:1-7)", "a third struck: warnings", "\"the seven final plagues\" (15:1)"],
    "groups": [
        {"label": "The first four", "rows": [
            ap("1", None, [["A white horse", "its rider \"rode out to overcome and conquer\" (6:2)"], ["The earth", "hail and fire; a third of the earth burned (8:7)"],
                           ["The earth", "sores on those who had the mark of the beast (16:2)"]]),
            ap("2", None, [["A red horse", "peace taken from the earth (6:3-4)"], ["The sea", "a third of the sea turned to blood (8:8-9)"],
                           ["The sea", "turned to blood; every living thing in it died (16:3)"]]),
            ap("3", None, [["A black horse", "scales and famine prices (6:5-6)"], ["The rivers and springs", "Wormwood: a third of the waters made bitter (8:10-11)"],
                           ["The rivers and springs", "turned to blood (16:4-7)"]]),
            ap("4", None, [["A pale green horse", "Death and Hades over a fourth of the earth (6:7-8)"], ["The sun, moon and stars", "a third darkened (8:12)"],
                           ["The sun", "given power to scorch people with fire (16:8-9)"]]),
        ]},
        {"label": "The last three", "rows": [
            ap("5", None, [["The souls under the altar", "\"How long, O Lord, holy and true?\" (6:9-11)"],
                           ["The Abyss opened", "the first woe: locusts harm only those without God's seal (9:1-12)"],
                           ["The throne of the beast", "its kingdom plunged into darkness (16:10-11)"]]),
            ap("6", None, [["A great earthquake", "sun black, moon blood red: \"the great day of Their wrath has come\" (6:12-17)"],
                           ["The river Euphrates", "the second woe: four angels released to kill a third of mankind (9:13-21)"],
                           ["The river Euphrates", "dried up for the kings of the East; Armageddon (16:12-16)"]]),
            ap("Between six and seven", None, [["The 144,000 sealed; a great multitude", "(7:1-17)"], ["The little scroll; the two witnesses", "(10:1-11:14)"],
                                               ["\"Behold, I am coming like a thief\"", "(16:15)"]]),
            ap("7", None, [["Silence in heaven", "then the trumpets are given; thunder and an earthquake (8:1-5)"],
                           ["The kingdom is Christ's", "\"He will reign forever and ever\"; lightning, thunder, earthquake, hail (11:15-19)"],
                           ["\"It is done!\"", "lightning, thunder, the greatest earthquake, great hail (16:17-21)"]]),
        ]},
    ],
    "views": [
        {"title": "One after another",
         "text": "The seventh seal opens into the seven trumpets (8:1-2), and after the seventh trumpet come the bowls, \"the seven final plagues, with which "
                 "the wrath of God is completed\" (15:1). The judgments grow worse as they go, from a fourth to a third to all, and the three sets follow each "
                 "other in time. Many futurist interpreters read Revelation so, and so did the historicist Protestant commentators, "
                 "who saw in the seals, trumpets and bowls the ages of church history in turn."},
        {"title": "The same story told again",
         "text": "Each set runs to the very end: the great day of wrath (6:17), the kingdom of the world become Christ's (11:15), \"It is done!\" (16:17). So the "
                 "sets are three views of the same time between Christ's first and second comings, each sharper than the last. Victorinus of Pettau, who wrote "
                 "the oldest Latin commentary on Revelation that survives, already taught that the bowls go over the same ground as the trumpets; "
                 "Tyconius and Augustine took the idea further, and many amillennial and idealist interpreters follow."},
        {"title": "Some of both",
         "text": "Many read the sets as overlapping rather than simply repeated or simply in order: each reaches the end, yet the story moves forward and the "
                 "judgments grow heavier. All agree on the point of the pattern: God rules history, His judgments warn before they finish, and the Lamb who was "
                 "slain holds the scroll (5:5-9)."},
    ],
    "refs": ["Revelation 5-16", "Revelation 6:1-8:5", "Revelation 8:6-11:19", "Revelation 15-16"],
    "articles": ["revelation", "seal", "trumpet", "bowl", "armageddon", "wormwood", "abyss"],
    "first_on": ["seal", "trumpet", "bowl"],
}

# ── 49. The kingdom: already and not yet ────────────────────────────────────────────────────
# Two ages, the second breaking in before the first ends; then what is ours now and what is to come.
def pr(topic, a, now, then): return {"topic": topic, "a": a if has(a) else None, "now": now, "then": then}
already = {
    "id": "already-not-yet", "kind": "ages",
    "title": "The kingdom: already and not yet",
    "caption": "Scripture speaks of two ages, \"this age\" and \"the one to come\" (Matthew 12:32). The prophets looked ahead to the age to come as one great day of the Lord; "
               "they spoke of the Messiah's sufferings and the glories to follow (1 Peter 1:10-11), but not of the long span between. The New Testament shows it arriving in two stages: it broke in when Christ came, died, rose and poured out the Spirit, "
               "but this present age goes on until He returns. Christians now live where the two overlap, with the powers of the coming age already at work "
               "and its fullness still ahead. Drawn as a picture, not to scale.",
    "ages": [
        {"label": "This present evil age", "ref": "Galatians 1:4", "from": 0, "to": 80, "cls": "old"},
        {"label": "The age to come", "ref": "Hebrews 6:5", "from": 50, "to": 96, "promised": 6, "promised_label": "promised by the prophets (Isaiah 65:17; Joel 2:28)", "arrow": True, "cls": "new", "lx": 51},
    ],
    "marks": [{"at": 0, "label": "Creation and the fall", "ref": "Genesis 3"},
              {"at": 50, "label": "Christ's first coming: cross, resurrection, Pentecost", "ref": "Acts 2:16-17"},
              {"at": 80, "label": "Christ's return", "ref": "1 Corinthians 15:23"}],
    "overlap": {"from": 50, "to": 80, "label": "Now: \"the fulfillment of the ages has come\" (1 Corinthians 10:11)"},
    "pairs": [
        pr("The kingdom", "kingdom-of-god", ["\"The kingdom of God has come upon you\"", "Matthew 12:28"], ["\"Your kingdom come\"", "Matthew 6:10"]),
        pr("Salvation", "salvation", ["\"By grace you have been saved\"", "Ephesians 2:8"], ["\"Our salvation is nearer now than when we first believed\"", "Romans 13:11"]),
        pr("Sons of God", "adoption", ["\"We are now children of God\"", "1 John 3:2"], ["\"We wait eagerly for our adoption as sons, the redemption of our bodies\"", "Romans 8:23"]),
        pr("Resurrection", "resurrection", ["\"You have been raised with Christ\"", "Colossians 3:1"], ["\"Then at His coming, those who belong to Him\"", "1 Corinthians 15:23"]),
        pr("Death", "death", ["Christ \"has abolished death\"", "2 Timothy 1:10"], ["\"The last enemy to be destroyed is death\"", "1 Corinthians 15:26"]),
        pr("The Spirit", "holy-spirit", ["\"Sealed with the promised Holy Spirit\"", "Ephesians 1:13"], ["\"The pledge of our inheritance until the redemption\"", "Ephesians 1:14"]),
        pr("Satan", "satan", ["\"I saw Satan fall like lightning from heaven\"", "Luke 10:18"], ["\"Thrown into the lake of fire and sulfur\"", "Revelation 20:10"]),
        pr("The new creation", "new-creation", ["\"If anyone is in Christ, he is a new creation\"", "2 Corinthians 5:17"], ["\"Behold, I make all things new\"", "Revelation 21:5"]),
    ],
    "views": [
        {"title": "Why it matters",
         "text": "The pattern explains much of the Christian life: forgiven and yet still fighting sin, sons of God and yet groaning with creation (Romans 8:22-23), "
                 "living in a kingdom that has come and praying for it to come. It guards against two errors: expecting everything now, as if the age to come "
                 "were already complete, and expecting nothing now, as if it had not yet begun."},
        {"title": "Where the phrase comes from",
         "text": "The words \"already and not yet\" are a modern summary, made common by Geerhardus Vos, Oscar Cullmann and George Eldon Ladd in the twentieth "
                 "century. The pattern they describe is the New Testament's own, and it is held across the traditions: the Second Vatican Council calls the church \"the kingdom of Christ now "
                 "present in mystery\" (Lumen Gentium 3). Classic dispensationalists held the kingdom itself postponed until Christ's return; most today, of every view of "
                 "the millennium, accept the pattern."},
    ],
    "refs": ["Matthew 12:28-32", "Romans 8:18-25", "1 Corinthians 15:20-28", "Hebrews 6:4-5"],
    "articles": ["kingdom-of-god", "eschatology", "age", "kingdom-of-heaven"],
    "first_on": ["kingdom-of-god"],
    "members": ["salvation", "adoption", "resurrection", "new-creation"],
}

# ── 50. The order of salvation ──────────────────────────────────────────────────────────────
# Each tradition's classic order, step by step; the number is the step's place in that order.
def os_(n, cells, a=None, note=None): return ap(str(n), None, cells, note)   # a step number is not one article: the steps differ by column
ordo = {
    "id": "order-of-salvation", "kind": "compare", "rowhead": "Step",
    "title": "The order of salvation in four traditions",
    "caption": "Theologians call it the ordo salutis: the order in which God's saving work is applied to a person. Romans 8:30 gives its backbone: \"those He predestined, "
               "He also called; those He called, He also justified; those He justified, He also glorified.\" Each tradition fills in the steps between in its own way. "
               "Read each column down. Most of these steps are not separated in time: they happen together, and the order shows which depends on which. "
               "The columns give each tradition's classic statement; many within each tradition word it differently.",
    "cols": [{"label": "Reformed", "ref": "Westminster Confession 3, 10-18"}, {"label": "Lutheran", "ref": "Hollaz, 1707"},
             {"label": "Wesleyan and Arminian", "ref": "Wesley's sermons"}, {"label": "Catholic", "ref": "Council of Trent, Session 6"}],
    "colnote": ["regeneration before faith", "grace through Word and sacrament; regeneration is the gift of faith", "grace that goes before, which can be resisted",
                "justification begun at baptism and grown in"],
    "groups": [
        {"label": "In order", "rows": [
            os_(1, [["Election", "God chose His people in Christ before the world began (Ephesians 1:4)"], ["Calling", "through the Word and the sacraments"],
                    ["Prevenient grace", "grace given to all, restoring the power to respond"], ["Prevenient grace", "God's call moves the sinner before any merit (Trent 6.5)"]], a="election"),
            os_(2, [["Effectual calling", "the call that brings a person to Christ (Romans 8:30)"], ["Illumination", "the Spirit opens the mind to the gospel"],
                    ["Calling and awakening", "conviction of sin"], ["Preparation", "faith, hope, love begun, and sorrow for sin (Trent 6.6)"]], a="calling"),
            os_(3, [["Regeneration", "the new birth, God's work alone, so that the sinner believes (John 3:3-8)"], ["Regeneration", "the gift of faith, through baptism and the Word"],
                    ["Repentance", ""], ["Baptism", "justification, which is forgiveness and inner renewal together (Trent 6.7)"]], a="regeneration"),
            os_(4, [["Conversion", "repentance and faith, the person's response"], ["Conversion", "repentance and faith, the Spirit's work"],
                    ["Faith", ""], ["Growth", "justice increased by keeping the commandments, faith working with good works (Trent 6.10)"]], a="conversion"),
            os_(5, [["Justification", "declared righteous for Christ's sake, through faith alone (Romans 5:1)"], ["Justification", "by faith alone"],
                    ["Justification", "forgiveness, received by faith"], ["Penance, if grace is lost", "restores justification lost by mortal sin (Trent 6.14)"]], a="justification"),
            os_(6, [["Adoption", "received as God's sons (Galatians 4:4-7)"], ["Mystical union", "the indwelling of God in the believer"],
                    ["Regeneration", "the new birth, at the same moment as justification"], ["Final perseverance", "a gift of God, hoped for (Trent 6.13)"]], a="adoption"),
            os_(7, [["Sanctification", "made holy, growing through life (1 Thessalonians 4:3)"], ["Renewal", "sanctification"],
                    ["Adoption and assurance", "the Spirit's witness (Romans 8:16)"], ["Glory", "eternal life, a reward and a grace (Trent 6.16)"]], a="sanctification"),
            os_(8, [["Perseverance", "the elect kept to the end (Philippians 1:6)"], ["Preservation", "kept in faith, which can be lost"],
                    ["Sanctification", "growing toward entire sanctification, perfect love"], X], a="perseverance-of-the-saints"),
            os_(9, [["Glorification", "the body raised and made like Christ's (Romans 8:30)"], ["Glorification", ""], ["Glorification", ""], X], a=None),
        ]},
    ],
    "views": [
        {"title": "Where they differ most",
         "text": "Regeneration and faith: the Reformed put the new birth first, so that faith is its fruit; Wesleyans put faith first, with the new birth given at "
                 "the moment of justification; Lutherans hold that regeneration is the gift of faith itself, given through baptism and the Word. Justification: Protestants hold it is a declaration, received "
                 "by faith alone; the Catholic Church holds it is forgiveness and inner renewal together, begun at baptism, which can grow and can be lost. "
                 "In the Joint Declaration on the Doctrine of Justification (1999) the Catholic Church and the Lutheran World Federation, later joined by Methodist "
                 "and Reformed bodies, confessed together that by grace alone, in faith in Christ's saving work and not because of any merit, we are accepted by God "
                 "and receive the Holy Spirit. "
                 "Perseverance: the Reformed hold that the elect cannot finally fall away; Lutherans, Wesleyans, Catholics and the Orthodox hold that faith or grace can be lost."},
        {"title": "Union with Christ",
         "text": "Many, following Calvin, stress that every step is a gift received in union with Christ: chosen in Him (Ephesians 1:4), justified, adopted and "
                 "made holy in Him. On this view the order is not a ladder climbed in stages but one Christ given, with all His benefits."},
        {"title": "The Orthodox churches",
         "text": "The Eastern Orthodox do not set out an order of this kind. They speak of salvation as theosis, becoming \"partakers of the divine nature\" "
                 "(2 Peter 1:4), in which God's grace and human freedom work together (synergy), begun in baptism and chrismation and lived out in the church's life of worship and prayer."},
    ],
    "refs": ["Romans 8:28-30", "Ephesians 1:3-14", "Ephesians 2:1-10", "Titus 3:4-7"],
    "articles": ["salvation", "justification", "regeneration", "sanctification", "election", "calling", "adoption", "conversion", "perseverance-of-the-saints"],
    "first_on": ["salvation"],
}

# ── 51. The synoptic Gospels: what they share ───────────────────────────────────────────────
def vi(label, ref, a=None): return {"label": label, "ref": ref, "a": a if has(a) else None}
synoptics = {
    "id": "synoptic-gospels-shared", "kind": "venn",
    "title": "The synoptic Gospels: what they share",
    "caption": "Matthew, Mark and Luke are called the synoptic Gospels, from the Greek for \"seen together\", because they tell many of the same events, often in "
               "the same order and the same words. Nearly all of Mark is also in Matthew, and more than half of it in Luke (B. H. Streeter's count, 1924). "
               "Matthew and Luke also share much teaching that Mark does not have, and each has material of its own. The circles show where a passage is "
               "found, not how long it is; John stands apart and is not shown.",
    "sets": [{"k": "mk", "label": "Mark"}, {"k": "mt", "label": "Matthew"}, {"k": "lk", "label": "Luke"}],
    "regions": [
        {"in": ["mt", "mk", "lk"], "label": "In all three", "sub": "the \"triple tradition\"", "items": [
            vi("The baptism of Jesus", "Matthew 3:13-17; Mark 1:9-11; Luke 3:21-22"), vi("The parable of the sower", "Matthew 13:1-9; Mark 4:1-9; Luke 8:4-8"),
            vi("Feeding the five thousand", "Matthew 14:13-21; Mark 6:32-44; Luke 9:10-17"), vi("The transfiguration", "Matthew 17:1-8; Mark 9:2-8; Luke 9:28-36", "transfiguration")]},
        {"in": ["mt", "mk"], "label": "Matthew and Mark", "sub": "", "items": [
            vi("Walking on the water", "Matthew 14:22-33; Mark 6:45-52"), vi("The Canaanite woman's daughter", "Matthew 15:21-28; Mark 7:24-30"),
            vi("Feeding the four thousand", "Matthew 15:32-39; Mark 8:1-10")]},
        {"in": ["mk", "lk"], "label": "Mark and Luke", "sub": "", "items": [
            vi("The man with an unclean spirit at Capernaum", "Mark 1:23-28; Luke 4:33-37"), vi("The exorcist who was not one of the Twelve", "Mark 9:38-40; Luke 9:49-50"),
            vi("The widow's offering", "Mark 12:41-44; Luke 21:1-4")]},
        {"in": ["mt", "lk"], "label": "Matthew and Luke", "sub": "mostly teaching", "items": [
            vi("The Beatitudes", "Matthew 5:3-12; Luke 6:20-23", "beatitudes"), vi("The Lord's Prayer", "Matthew 6:9-13; Luke 11:2-4", "lords-prayer"),
            vi("The centurion's servant", "Matthew 8:5-13; Luke 7:1-10"), vi("The lost sheep", "Matthew 18:12-14; Luke 15:3-7")]},
        {"in": ["mt"], "label": "Matthew only", "sub": "", "items": [
            vi("The wise men from the east", "Matthew 2:1-12", "magi"), vi("The wheat and the weeds", "Matthew 13:24-30, 36-43"),
            vi("The sheep and the goats", "Matthew 25:31-46")]},
        {"in": ["mk"], "label": "Mark only", "sub": "only a few passages", "items": [
            vi("The seed that grows by itself", "Mark 4:26-29"), vi("The blind man at Bethsaida", "Mark 8:22-26"),
            vi("The young man who fled naked", "Mark 14:51-52")]},
        {"in": ["lk"], "label": "Luke only", "sub": "", "items": [
            vi("The Good Samaritan", "Luke 10:25-37"), vi("The prodigal son", "Luke 15:11-32"), vi("Zacchaeus", "Luke 19:1-10", "zacchaeus"),
            vi("The road to Emmaus", "Luke 24:13-35", "emmaus")]},
    ],
    "views": [
        {"title": "Mark first, and a second source",
         "text": "Most scholars today hold that Mark was written first and that Matthew and Luke each used it, along with a collection of Jesus' sayings "
                 "that scholars call Q (from the German Quelle, \"source\"); no copy of Q is known, and it is worked out from what Matthew and Luke share. "
                 "Luke says that many had already written accounts of what was \"handed down to us by the initial eyewitnesses and servants of the word\", "
                 "and that he had \"carefully investigated everything from the beginning\" (Luke 1:1-3)."},
        {"title": "Other answers",
         "text": "Some hold that Mark came first but that there was no Q: Matthew used Mark, and Luke used both (the Farrer view). The early church put "
                 "Matthew first, and many still do. Augustine held that the Gospels were written in the order they stand, with Mark following Matthew as "
                 "\"his attendant and epitomizer\" (Harmony of the Gospels 1.2.4); the Griesbach view also puts Matthew first, but has Luke use Matthew and "
                 "Mark draw on both. Others hold that the three wrote largely independently, each drawing on the apostles' preaching. Papias, writing early "
                 "in the second century, says that Mark, Peter's interpreter, wrote down what Peter taught (Eusebius, Church History 3.39.15)."},
        {"title": "Why it matters",
         "text": "However the three are related, the church has received each as Scripture in its own right. No church makes any one answer a matter of faith. Their agreement shows a shared witness to the same "
                 "events; their differences show three writers, each with his own purpose, choosing and ordering what they tell."},
    ],
    "refs": ["Luke 1:1-4", "Matthew 1-28", "Mark 1-16", "Luke 1-24"],
    "articles": ["synoptic-gospels", "gospels", "matthew", "mark", "luke", "luke-gospel-of"],
    "first_on": ["synoptic-gospels"],
}

# ── 52. The canon as a bookshelf, coloured by kind ──────────────────────────────────────────
def _verses(f):
    d = json.load(open(os.path.join(ROOT, "data", "bible", "BSB", f + ".json"), encoding="utf8"))
    return sum(len(c) for c in d["chapters"].values())
def bk(short, name, f, a, k):
    assert has(a), a
    return {"n": name, "s": short, "a": a, "k": k, "v": _verses(f)}
SHELF_OT = [
    bk("Gen", "Genesis", "genesis", "genesis", "law"), bk("Exod", "Exodus", "exodus", "exodus-book-of", "law"),
    bk("Lev", "Leviticus", "leviticus", "leviticus", "law"), bk("Num", "Numbers", "numbers", "numbers-book-of", "law"),
    bk("Deut", "Deuteronomy", "deuteronomy", "deuteronomy", "law"),
    bk("Josh", "Joshua", "joshua", "joshua-the-book-of", "history"), bk("Judg", "Judges", "judges", "judges-book-of", "history"),
    bk("Ruth", "Ruth", "ruth", "ruth-book-of", "history"), bk("1 Sam", "1 Samuel", "1samuel", "samuel-books-of", "history"),
    bk("2 Sam", "2 Samuel", "2samuel", "samuel-books-of", "history"), bk("1 Kgs", "1 Kings", "1kings", "kings-the-books-of", "history"),
    bk("2 Kgs", "2 Kings", "2kings", "kings-the-books-of", "history"), bk("1 Chr", "1 Chronicles", "1chronicles", "chronicles-books-of", "history"),
    bk("2 Chr", "2 Chronicles", "2chronicles", "chronicles-books-of", "history"), bk("Ezra", "Ezra", "ezra", "ezra-book-of", "history"),
    bk("Neh", "Nehemiah", "nehemiah", "nehemiah-book-of", "history"), bk("Esth", "Esther", "esther", "esther-book-of", "history"),
    bk("Job", "Job", "job", "job-book-of", "wisdom"), bk("Ps", "Psalms", "psalms", "psalms", "wisdom"),
    bk("Prov", "Proverbs", "proverbs", "proverbs", "wisdom"), bk("Eccl", "Ecclesiastes", "ecclesiastes", "ecclesiastes", "wisdom"),
    bk("Song", "Song of Songs", "songofsolomon", "solomon-song-of", "wisdom"),
    bk("Isa", "Isaiah", "isaiah", "isaiah-book-of", "major"), bk("Jer", "Jeremiah", "jeremiah", "jeremiah-book-of", "major"),
    bk("Lam", "Lamentations", "lamentations", "lamentations-book-of", "major"), bk("Ezek", "Ezekiel", "ezekiel", "ezekiel-book-of", "major"),
    bk("Dan", "Daniel", "daniel", "daniel-book-of", "major"),
    bk("Hos", "Hosea", "hosea", "hosea", "minor"), bk("Joel", "Joel", "joel", "joel-book-of", "minor"), bk("Amos", "Amos", "amos", "amos", "minor"),
    bk("Obad", "Obadiah", "obadiah", "obadiah-book-of", "minor"), bk("Jonah", "Jonah", "jonah", "jonah-book-of", "minor"),
    bk("Mic", "Micah", "micah", "micah-book-of", "minor"), bk("Nah", "Nahum", "nahum", "nahum-book-of", "minor"),
    bk("Hab", "Habakkuk", "habakkuk", "habakkuk", "minor"), bk("Zeph", "Zephaniah", "zephaniah", "zephaniah", "minor"),
    bk("Hag", "Haggai", "haggai", "haggai-book-of", "minor"), bk("Zech", "Zechariah", "zechariah", "zechariah-the-book-of", "minor"),
    bk("Mal", "Malachi", "malachi", "malachi", "minor"),
]
SHELF_NT = [
    bk("Matt", "Matthew", "matthew", "matthew-gospel-according-to", "gospel"), bk("Mark", "Mark", "mark", "mark-gospel-according-to", "gospel"),
    bk("Luke", "Luke", "luke", "luke-gospel-of", "gospel"), bk("John", "John", "john", "john-gospel-of", "gospel"),
    bk("Acts", "Acts", "acts", "acts-of-the-apostles", "history"),
    bk("Rom", "Romans", "romans", "romans-epistle-to-the", "paul"), bk("1 Cor", "1 Corinthians", "1corinthians", "corinthians-first-epistle-to-the", "paul"),
    bk("2 Cor", "2 Corinthians", "2corinthians", "corinthians-second-epistle-to-the", "paul"), bk("Gal", "Galatians", "galatians", "galatians-epistle-to", "paul"),
    bk("Eph", "Ephesians", "ephesians", "ephesians-epistle-to-the", "paul"), bk("Phil", "Philippians", "philippians", "philippians-epistle-to", "paul"),
    bk("Col", "Colossians", "colossians", "colossians-epistle-to-the", "paul"),
    bk("1 Thess", "1 Thessalonians", "1thessalonians", "thessalonians-first-epistle-to-the", "paul"),
    bk("2 Thess", "2 Thessalonians", "2thessalonians", "thessalonians-epistles-to-the", "paul"),
    bk("1 Tim", "1 Timothy", "1timothy", "timothy-first-epistle-to", "paul"), bk("2 Tim", "2 Timothy", "2timothy", "timothy-second-epistle-to", "paul"),
    bk("Titus", "Titus", "titus", "titus-epistle-to", "paul"), bk("Phlm", "Philemon", "philemon", "philemon-epistle-to", "paul"),
    bk("Heb", "Hebrews", "hebrews", "hebrews-epistle-to", "general"), bk("Jas", "James", "james", "james-epistle-of", "general"),
    bk("1 Pet", "1 Peter", "1peter", "peter-first-epistle-of", "general"), bk("2 Pet", "2 Peter", "2peter", "peter-second-epistle-of", "general"),
    bk("1 John", "1 John", "1john", "john-first-epistle-of", "general"), bk("2 John", "2 John", "2john", "john-second-epistle-of", "general"),
    bk("3 John", "3 John", "3john", "john-third-epistle-of", "general"), bk("Jude", "Jude", "jude", "jude-epistle-of", "general"),
    bk("Rev", "Revelation", "revelation", "revelation", "prophecy"),
]
assert len(SHELF_OT) == 39 and len(SHELF_NT) == 27
shelf = {
    "id": "canon-bookshelf", "kind": "shelf",
    "title": "The books of the Bible on a shelf, by kind",
    "caption": "The 66 books of the Protestant Bible in the order of most English Bibles, coloured by the kind of writing each is. A taller spine is a longer "
               "book, counted in verses (the height grows with the square root of the count, so the short letters stay readable). Each spine opens the "
               "book's article. Hebrews, whose writer is not named, is shown with the general letters, as it often is; the \"major\" and \"minor\" "
               "prophets are named for their length, not their importance.",
    "kinds": [{"k": "law", "label": "Law"}, {"k": "history", "label": "History"}, {"k": "wisdom", "label": "Poetry and wisdom"},
              {"k": "major", "label": "Major prophets"}, {"k": "minor", "label": "Minor prophets"}, {"k": "gospel", "label": "Gospels"},
              {"k": "paul", "label": "Paul's letters"}, {"k": "general", "label": "General letters"}, {"k": "prophecy", "label": "Prophecy"}],
    "kind_a": {"law": "pentateuch", "wisdom": "wisdom-literature", "major": "major-prophets", "minor": "minor-prophets", "gospel": "gospels",
               "general": "catholic-epistles"},
    "shelves": [{"label": "Old Testament, 39 books", "a": "old-testament", "books": SHELF_OT},
                {"label": "New Testament, 27 books", "a": "new-testament", "books": SHELF_NT}],
    "views": [
        {"title": "The Hebrew order",
         "text": "The Hebrew Bible holds the same books as the Protestant Old Testament, counted as 24 and set in three parts: the Law (Torah), the "
                 "Prophets (Nevi'im, which include Joshua to Kings) and the Writings (Ketuvim, which in most printed Hebrew Bibles begin with Psalms and end with Chronicles). Jesus "
                 "speaks of \"the Law of Moses, the Prophets, and the Psalms\" (Luke 24:44). The order on this shelf comes through the Greek and Latin "
                 "Bibles, which grouped the books by kind."},
        {"title": "Other shelves",
         "text": "Catholic and Orthodox Bibles hold more Old Testament books, among them Tobit, Judith and 1 and 2 Maccabees, set among the history "
                 "and wisdom books. The diagram \"Which books are in the Bible\" compares the three."},
    ],
    "refs": ["Luke 24:44", "Romans 3:2"],
    "articles": ["old-testament", "new-testament", "pentateuch", "canon-of-the-old-testament", "canon-of-the-new-testament", "bible"],
    "first_on": ["old-testament", "new-testament"],
}

# ── 53. Jerusalem growing over time (a schematic, not to scale) ────────────────────────────
# Outlines are reconstructions: north up, the Kidron on the east, the Hinnom on the west and south.
def jp(k, label, sub, pts, z, tone, la, ref, note, a=None, shape="poly"):
    return {"k": k, "shape": shape, "pts": pts, "z": z, "tone": tone, "label": label, "sub": sub, "label_at": la,
            "ref": ref, "note": note, "a": a if has(a) else None}
def jf(k, label, shape, geo, z, tone, la, ref, note, a=None):
    return {"k": k, "shape": shape, **geo, "z": z, "tone": tone, "label": label, "label_at": la, "ref": ref, "note": note, "a": a if has(a) else None}
_RIDGE = [[57, 22], [70, 21], [71, 40], [68, 51], [68, 60], [66, 70], [62, 77], [58, 72], [57, 62], [58, 50], [57, 40]]
_HEZ = [[57, 22], [70, 21], [71, 40], [68, 51], [68, 60], [66, 70], [62, 78], [52, 80], [40, 76], [28, 68], [24, 56], [26, 44], [34, 38], [48, 37], [56, 36]]
_HEROD = [[57, 15], [72, 15], [72, 40], [68, 51], [68, 60], [66, 70], [62, 78], [52, 80], [40, 76], [28, 68], [24, 56], [26, 40], [36, 38], [40, 28], [48, 22], [56, 20]]
JS = [
    jp("p1", "City of David", "about 1000 BC", [[58, 50], [68, 51], [68, 60], [66, 70], [62, 77], [58, 72], [57, 62]], 4, "ph1", [70, 66, "start"],
       "2 Samuel 5:6-9",
       "The old Jebusite town on the narrow eastern ridge, above the Gihon spring. \"David captured the fortress of Zion (that is, the City of David)\" (5:7), "
       "and \"He built it up all the way around, from the supporting terraces inward\" (5:9). It was small, a few hundred yards long; the spring made it "
       "a place to live, and the valleys on three sides made it hard to take.", a="jebus"),
    jp("p2", "Solomon's temple and palace", "about 950 BC", _RIDGE, 3, "ph2", [74, 44, "start"],
       "1 Kings 3:1; 9:15",
       "Solomon took the city north up the ridge, over the Ophel to the hill where he built the temple (2 Chronicles 3:1 names it Mount Moriah), with his "
       "palace between. He was busy \"building his palace and the house of the LORD, as well as the wall around Jerusalem\" (1 Kings 3:1). The city was "
       "now a long, narrow strip on the eastern ridge.", a="solomon"),
    jp("p3", "Hezekiah's western hill", "about 700 BC", _HEZ, 2, "ph3", [38, 60, "middle"],
       "2 Chronicles 32:5; Isaiah 22:10",
       "By Hezekiah's time the city had spread west across the central valley onto the larger western hill, perhaps with people fleeing the fall of "
       "Samaria; 2 Kings 22:14 names a \"Second District\". Facing Assyria, Hezekiah \"built an outer wall\" (2 Chronicles 32:5), and Isaiah says \"You counted the "
       "houses of Jerusalem and tore them down to strengthen the wall\" (Isaiah 22:10). A wall about 7 m (23 ft) thick found on the western hill, the "
       "\"Broad Wall\", is usually dated to him. He also cut the tunnel that brings the Gihon's water through the hill to the Pool of Siloam (2 Kings 20:20; "
       "2 Chronicles 32:30). The Babylonians broke the walls down in 586 BC (2 Kings 25:10).", a="hezekiah"),
    jp("p4", "Nehemiah's wall", "445 BC", [[58, 24], [69, 23], [70, 40], [67, 51], [67, 60], [65, 70], [62, 75], [59, 71], [58, 62], [59, 50], [58, 40]], 5, "ph4",
       [66, 82, "start"], "Nehemiah 3; 7:4",
       "The returned exiles rebuilt the wall in fifty-two days (Nehemiah 6:15), gate by gate (chapter 3). The city was \"large and spacious, but there were few "
       "people in it\" (7:4). Where the wall ran is disputed. Many archaeologists hold that it enclosed only the eastern ridge, as drawn here; others hold "
       "that it followed the older line round the western hill, since Nehemiah 3:8 mentions \"the Broad Wall\".", a="nehemiah"),
    jp("p5", "Herod's city", "37 BC to AD 70", _HEROD, 1, "ph5", [47, 30, "middle"],
       "John 19:20; Hebrews 13:12",
       "By Jesus' day the city again filled both hills, inside what Josephus calls the First Wall, with a Second Wall closing in a quarter to the north "
       "(Jewish War 5.4.2). Herod the Great doubled the temple court on a vast platform, with the Antonia fortress at its north-west corner. Jesus was "
       "crucified \"near the city\" (John 19:20), \"outside the city gate\" (Hebrews 13:12). The Romans destroyed the city and the temple in AD 70.",
       a="herod-the-great"),
    jp("p6", "Agrippa's Third Wall", "begun AD 41-44", [[26, 40], [20, 26], [26, 10], [44, 5], [62, 6], [73, 10], [72, 15], [57, 15], [56, 20], [48, 22], [40, 28], [36, 38]],
       0, "ph6", [38, 10.5, "middle"], "Jewish War 5.4.2",
       "Herod Agrippa I (Acts 12) began a third wall round the new northern suburbs, but stopped for fear of Rome; it was finished in haste before the "
       "siege of AD 70 (Josephus, Jewish War 5.4.2). Its line is disputed; it is drawn here round the suburbs north of the Second Wall.", a="herod-agrippa-i"),
    jf("platform", "Herod's Temple Mount", "rect", {"x": 56, "y": 15, "w": 16, "h": 25}, 6, "platform", [64, 39, "middle"], "Mark 13:1-2",
       "Herod rebuilt the temple and enlarged its court on a platform about 480 by 300 m (1,575 by 985 ft) at its widest. \"Teacher, look at the magnificent "
       "stones and buildings!\" (Mark 13:1). Jesus answered that not one stone would be left on another (13:2).", a="temple-herods"),
    jf("temple", "The temple", "rect", {"x": 62, "y": 23, "w": 4, "h": 7}, 7, "temple", [64, 21.5, "middle"], "1 Kings 6; 2 Chronicles 3:1",
       "Solomon's temple stood here, then the temple rebuilt after the exile, then Herod's. The marker shows where, not how big.", a="temple"),
    jf("antonia", "Antonia fortress", "rect", {"x": 55, "y": 13, "w": 5, "h": 4}, 8, "antonia", [54, 17, "end"], "Acts 21:34",
       "Herod's fortress at the corner of the temple court, named for Mark Antony; the Roman garrison watched the courts from it. It is very likely the "
       "\"barracks\" to which Paul was taken (Acts 21:34).", a="antonia"),
    jf("gihon", "Gihon spring", "circle", {"x": 69.5, "y": 56, "r": 1}, 8, "water", [71.5, 57, "start"], "1 Kings 1:33; 2 Chronicles 32:30",
       "The city's spring, in the Kidron Valley below the City of David. Solomon was anointed king there (1 Kings 1:38-39). Hezekiah \"blocked the upper outlet of "
       "the Spring of Gihon and channeled it down to the west side of the City of David\" (2 Chronicles 32:30).", a="gihon"),
    jf("siloam", "Pool of Siloam", "circle", {"x": 59, "y": 78, "r": 1}, 8, "water", [57, 80, "end"], "John 9:7",
       "At the south end of the City of David, where Hezekiah's tunnel brings the spring water. Jesus told the man born blind, \"Go, wash in the Pool of "
       "Siloam\" (John 9:7). A pool of the first century was uncovered here in 2004.", a="siloam-pool-of"),
    jf("golgotha", "Golgotha", "circle", {"x": 33, "y": 30, "r": 0.9}, 8, "golgotha", [31, 31, "end"], "John 19:17-20, 41",
       "\"The Place of the Skull, which in Hebrew is called Golgotha\" (John 19:17), near the city, with a garden and a new tomb (19:41). The marker is at the "
       "traditional site, the Church of the Holy Sepulchre, honored as the place since at least the fourth century; excavations suggest it lay just outside "
       "the Second Wall. Some hold to the Garden Tomb, north of the Damascus Gate, though most archaeologists date that tomb to the time of the kings of Judah.",
       a="golgotha"),
]
jerusalem_growth = {
    "id": "jerusalem-growing", "kind": "plan", "east": "East →", "scale": 7,
    "title": "Jerusalem growing, from David to AD 70",
    "caption": "A schematic, not to scale: the outlines are reconstructions, and where the walls ran is often debated. The city began on the narrow eastern "
               "ridge above the Gihon spring, grew north to the temple under Solomon, spread onto the western hill by Hezekiah's day, shrank after the "
               "exile, and in the first century reached north beyond the Second Wall. Choose an outline or a name to read about it.",
    "w": 104, "h": 88, "shapes": JS,
    "texts": [{"x": 80, "y": 28, "t": "Kidron Valley"}, {"x": 30, "y": 84, "t": "Hinnom Valley"}, {"x": 14, "y": 50, "t": "Hinnom"}],
    "order": ["p1", "p2", "p3", "p4", "p5", "p6"], "unnumbered": ["platform", "temple", "antonia", "gihon", "siloam", "golgotha"],
    "views": [
        {"title": "Why the walls are debated",
         "text": "Much of ancient Jerusalem lies under the living city, and each builder reused or tore down older walls. The Bible names gates and towers more "
                 "than it traces lines (Nehemiah 3), and Josephus describes the three walls of his day (Jewish War 5.4.1-2). Excavations have fixed some points, such as "
                 "the Broad Wall and the Pool of Siloam, while others, like Nehemiah's line and the Third Wall, are still argued over."},
    ],
    "links": [{"label": "See the first-century walls on the map", "href": "maps/#jerusalem"}],
    "refs": ["2 Samuel 5:6-9", "1 Kings 9:15", "2 Chronicles 32:2-5, 30", "Nehemiah 2-3", "John 19:17-20"],
    "articles": ["jerusalem", "zion", "jebus", "ophel", "millo", "gihon", "siloam-pool-of", "antonia", "kidron", "hinnom"],
    "first_on": ["jerusalem"],
}

# ── 54. Reasons for faith (apologetics first edition) ──────────────────────────────────────
# Specs by the apologist lane: docs/agents/apologetics-visual-specs.md. Every fact is from the live answers page each names; these
# diagrams open on answers pages (d["answers"]); "further" lists Biblepedia articles to read next, not pages they open on.
def ast(k, name, slug, line, ref):
    return {"k": k, "name": name, "a": None, "slug": slug, "line": line, "ref": ref}
apol_case = {
    "id": "apol-case-at-a-glance", "kind": "chain", "variant": "steps",
    "title": "The case at a glance",
    "caption": "The questions of Reasons for faith in the order the hub asks them. Each card opens the answer to read first; the others on the "
               "hub's list are on the page itself. The picture does not prove the case: each step is argued on its own page, and sets out where "
               "others weigh the same evidence differently.",
    "cards": [
        ast("god", "Is there a God?", "does-god-exist",
            "Christians say there are good reasons to believe, and that several lines of reasoning, taken together, point the same way.", "Romans 1:19-21"),
        ast("jesus", "Is Jesus who he said he was?", "jesus-is-god",
            "Jesus is the eternal Son, fully God, and he is also fully man.", "John 1:1-3"),
        ast("rose", "Did he rise from the dead?", "jesus-resurrection",
            "Christians say yes: Jesus was crucified and buried, and on the third day God raised him in his body, and he was seen alive by many.", "1 Corinthians 15:3-8"),
        ast("bible", "Can I trust the Bible?", "can-the-bible-be-trusted",
            "It is God's own word, written through men whom his Spirit moved, and it is true in all that it teaches.", "2 Timothy 3:16-17"),
        ast("evil", "Why does God allow evil and suffering?", "why-suffering",
            "The Bible gives real answers, though not every answer to every sorrow.", "Romans 8:18-25"),
        ast("religions", "What about other religions?", "other-religions",
            "They are not the same, and they do not claim to be. Jesus said that he is the only way to the Father.", "John 14:6"),
        ast("harm", "Is the church's teaching harmful?", "church-teaching-on-sex",
            "The churches have always taught that sex belongs in the marriage of one man and one woman, that God made us male and female, and that "
            "all of us, married or not, straight or not, are called to repent and be chaste. A teaching that costs this much needs a church that "
            "loves this much.", "Matthew 19:4-6"),
        ast("doubt", "I am not sure I believe any more", "doubt",
            "Bring your doubts to Christ, as Thomas did, and do not leave his word or his people while you work through them.", "John 20:24-29"),
        ast("gospel", "What is the good news, and how do I respond?", "gospel",
            "The gospel is the good news that Jesus Christ, the Son of God, died for our sins, was buried, and rose on the third day, and that everyone "
            "who turns from sin and trusts him is forgiven and made new.", "1 Corinthians 15:1-8"),
        ast("share", "How do I talk about this with others?", "sharing-faith",
            "Tell people what Christ has done, in your own words and with your own life, kindly and honestly.", "Matthew 28:18-20"),
    ],
    "refs": ["Romans 1:19-21", "John 1:1-3", "1 Corinthians 15:3-8", "2 Timothy 3:16-17", "Romans 8:18-25", "John 14:6",
             "Matthew 19:4-6", "John 20:24-29", "Matthew 28:18-20"],
    "links": [{"label": "Reasons for faith", "href": "answers/reasons-for-faith/"}],
    "answers": ["reasons-for-faith"],
    "articles": [],
}
apol_witnesses = {
    "id": "apol-witnesses-timeline", "kind": "timeline",
    "title": "How soon the witnesses wrote",
    "caption": "To scale, in AD. Where a page gives \"about\", a range or a decade, so does the picture: Mark about AD 70, Matthew and Luke in the "
               "80s, John about 90-95, are the dates most scholars give, and the page names a minority who argue for earlier ones; the dates are debated "
               "(between about AD 65-70 and the 90s, as the other page puts it). The picture shows how soon these witnesses wrote. It does not show that "
               "what they wrote is true. Tacitus and Lucian are given by century only on the pages, so they stand in the note under the scale, not on it.",
    "from": 20, "to": 182, "tick": 10, "k": 6.5, "lab": 150, "words": True, "marks_below": True,
    "rows": [
        {"label": "The setting", "bars": [
            br(26, 36, "Pilate governs Judea", "Did Jesus exist?", "pontius-pilate", "governor", "he governed Judea from 26 to 36"),
        ], "marks": [
            mk(70, "The temple falls", "AD 70", "Are the Gospels eyewitness history?", "temple-herods"),
        ]},
        {"label": "Paul", "bars": [
            br(50, 59, "Paul's letters (the AD 50s)", "Are the Gospels eyewitness history?", "paul", "paul"),
            br(54, 55, "1 Corinthians, about AD 54-55", "1 Corinthians 15:3-6", "corinthians-first-epistle-to-the", "paul"),
        ], "marks": [
            mk(50, "1 Thessalonians", "about AD 50", "1 Thessalonians", "thessalonians-first-epistle-to-the", "paul"),
        ]},
        {"label": "The Gospels", "bars": [
            br(80, 89, "Matthew (the 80s)", "Matthew 28:13", "matthew-gospel-according-to", "gospel"),
            br(80, 89, "Luke (the 80s)", "Luke 1:1-4", "luke-gospel-of", "gospel"),
            br(90, 95, "John (about 90-95)", "John 19:35", "john-gospel-of", "gospel"),
        ], "marks": [
            mk(70, "Mark", "about AD 70", "Mark", "mark-gospel-according-to", "gospel"),
        ]},
        {"label": "Writers outside the church", "bars": [
            br(111, 113, "Pliny to Trajan (between 111 and 113)", "Pliny to Trajan", None, "outside"),
        ], "marks": [
            mk(93, "Josephus, Antiquities", "finished about AD 93", "Antiquities 20.9", "josephus", "outside"),
        ]},
        {"label": "The churches", "marks": [
            mk(130, "Papias", "about AD 130 (the Library's edition's date)", "Eusebius, Church History 3.39", None, "church"),
            mk(177, "Irenaeus, bishop of Lyons", "soon after 177", "Against Heresies 3.1", None, "church"),
        ]},
    ],
    "notes": [
        "Tacitus: the early second century (Annals 15.44).",
        "Lucian: the second century (on Peregrinus).",
        "The Muratorian list: the late second century, and some scholars date it to the fourth.",
    ],
    "refs": ["1 Corinthians 15:3-6", "Luke 1:1-4", "John 19:35", "Matthew 28:13"],
    "links": [{"label": "The timeline of Judea under Rome", "href": "biblepedia/?cat=diagrams&d=judea-under-rome"}],
    "answers": ["did-jesus-exist", "gospels-eyewitness"],
    "articles": [],
    "further": ["paul", "josephus", "pontius-pilate", "manuscripts-of-the-new-testament"],
}
_NOACC = "The page gives no account of this for this view"
apol_resurrection = {
    "id": "apol-resurrection-matrix", "kind": "compare", "rowhead": "Explanation", "fold": True,
    "title": "The resurrection: the facts and the explanations",
    "caption": "The honest summary on the page is that none of the six is shown to be impossible, and none alone covers everything without strain; most "
               "sceptical historians combine them. Cells say how each view accounts for the fact, in the words of its defenders; the line under each "
               "name is the reply the page gives. The grid does not decide between them, and the page says history can narrow the choice but cannot make "
               "it for you. The Christian takes the appearances, the tomb and the change in his followers to be best explained by the "
               "fact itself, and says that one event covers all of it.",
    "cols": [{"label": "His death", "ref": "Mark 15:44"},
             {"label": "The burial and the tomb", "ref": "Mark 15:42-47"},
             {"label": "Appearances to his followers", "ref": "1 Corinthians 15:5-6"},
             {"label": "To James and to Paul", "ref": "1 Corinthians 15:7-8"},
             {"label": "The rise of the belief", "ref": "1 Corinthians 15:3-4"}],
    "colnote": ["that he died on the cross", "that he was buried, and the tomb reported empty",
                "that followers said they saw him", "a sceptic and a persecutor joined them", "how the first Christians came to say it"],
    "groups": [
        {"label": "Six other explanations", "rows": [
            cn("1. He did not die", None, [
                [None, "Denied. Taken down alive and revived in the tomb; crucified men did survive (Josephus saw three taken down, and one recovered)"],
                [None, "He revived inside the tomb"],
                [None, "The page says swoon explains a missing body, not the appearances"],
                [None, "The page says swoon explains a missing body, not the appearances"],
                [None, "Strauss, who rejected the resurrection: a half-dead man could not have convinced the disciples that he had conquered death"]],
               "Reply: Pilate had the centurion confirm his death (Mark 15:44), and a soldier pierced his side (John 19:34)."),
            cn("2. The body was stolen or moved", None, [
                [None, "He died; the question is what became of the body"],
                [None, "Empty because the disciples took the body (Matthew 28:13), or because someone else, such as Joseph of Arimathea, moved it"],
                [None, "Reimarus: the apostles invented the resurrection. The moved-body form: the disciples found the tomb empty and honestly thought God had raised him"],
                [None, "The page says the moved-body form must still explain how a moved body gave rise to the appearances"],
                [None, "Theft: the apostles invented it. A moved body: the first Christians were sincere"]],
               "Reply: the tomb was sealed and guarded (Chrysostom); a sceptic answers that only Matthew has the guard."),
            cn("3. The women went to the wrong tomb", None, [
                [None, _NOACC],
                [None, "Lake, 1907: the women went to the wrong tomb, where a young man told them Jesus was not there; the empty tomb is a mistake later made into a story"],
                [None, "The page says the view does not touch the appearances"],
                [None, "The page says the view does not touch the appearances"],
                [None, "The mistake was made into a story; Mark ends with the women fleeing and saying nothing to anyone (Mark 16:8)"]],
               "Reply: the women had watched the burial (Mark 15:47); the authorities needed only to show the right tomb. The page says few critical scholars hold it."),
            cn("4. His followers saw visions", None, [
                [None, _NOACC],
                [None, "Holders deny that the empty-tomb tradition is early or true; the page notes that a vision does not empty a tomb"],
                [None, "Lüdemann: Peter, wracked by guilt for denying him, had a vision, and others followed. Many bereaved people report sensing the one they have lost"],
                [None, "Paul says \"appeared\" of every one, including his own, which Acts describes as a light and a voice (Acts 9:3-4). The page says the view must still explain James and Paul, who did not expect him"],
                [None, "Ehrman: only a few, such as Peter and Paul, had visions, and the stories grew"]],
               "Reply: Paul's list names groups, and grief visions are usually private and brief. The page calls this the strongest rival."),
            cn("5. The story grew into a legend", None, [
                [None, _NOACC],
                [None, "Bultmann: the empty-tomb story is an \"apologetic legend\"; Crossan: the followers did not know what became of the body; Ehrman doubts a proper burial. Brown judges the burial very probable"],
                [None, "Stories grow, and no one has to lie; the Gospels' differences show the telling was not fixed. In combined views, visions for Peter and Paul and legend for the rest"],
                [None, "In combined views, visions for Peter and Paul"],
                [None, "Believers retold their faith as history, over time"]],
               "Reply: Paul's list was received before he wrote and has the burial and the third day (1 Corinthians 15:3-4). The page grants that detail written decades later may not all be early."),
            cn("6. \"Resurrection\" was never a bodily event", None, [
                [None, _NOACC],
                [None, _NOACC],
                [None, "Easter happened in the disciples' faith: they saw that his cause was not dead, and said \"he is risen\" (Marxsen; Bultmann in a different way)"],
                [None, _NOACC],
                [None, "Easter happened in the disciples' faith"]],
               "Reply: Paul writes as if a body were meant (1 Corinthians 15:44); Ignatius wrote that he did eat and drink with them. The page says this departs from what the churches have confessed."),
        ]},
        {"label": "The Christian explanation", "rows": [
            cn("7. God raised Jesus", None, [
                [None, "Christ died for our sins and was buried (1 Corinthians 15:3-4); he was crucified under Pilate"],
                [None, "The tomb found empty (John 20:3-8). The page says many historians doubt this, so the Christian case rests on the tomb and the appearances together, not on either alone"],
                [None, "Appearances to Peter and the Twelve, and a report of appearances to more than five hundred at once (1 Corinthians 15:5-6)"],
                [None, "To a sceptic like James and to an enemy like Paul (1 Corinthians 15:7-8)"],
                [None, "A body of people who changed. Acts reports Peter saying within weeks, \"God raised Him from the dead\" (Acts 2:24); the page notes some critics hold Luke composed such speeches"]],
               "The page says the Christian holds that one event covers all of it; a critic replies that a chain of ordinary, unknown events is more likely than a miracle. "
               "The choice depends on the question that comes before the history: whether there is a God who acts."),
        ]},
    ],
    "refs": ["Mark 15:42-47", "1 Corinthians 15:3-8", "Matthew 28:11-15", "John 20:3-8", "Acts 2:22-24"],
    "links": [{"label": "Do the Easter accounts agree?", "href": "answers/easter-accounts/"}],
    "answers": ["jesus-resurrection", "resurrection-other-explanations"],
    "articles": [],
    "further": ["resurrection-of-christ", "resurrection", "tomb", "crucifixion"],
}
N = []
n("orig", "What the writers wrote", 2, 0, "", a="", sub=["the sheets Paul wrote on are lost;", "we hold copies"])
n("trunk", "Copies before the lines divide", 2, 1, "", a="", note="A slip made here shows in every line below, and comparing the lines cannot catch it.")
n("l1", "One line of copying", 0, 2, "", a="", sub="in one place, by its own hands", note="Copied in one place, by its own hands.")
n("l2", "Another line", 2, 2, "", a="", sub="in another place, by other hands", note="Copied in another place, by other hands.")
n("l3", "Another line", 4, 2, "", a="", sub="and so on, in many places", note="And so on: the page says the Bible was copied in many places at once.")
n("slip", "A scribe's slip", 0, 3, "", a="", sub="copied by later copies of this copy", note="Copied by later copies of this copy, but not by copies of other lines.")
n("later", "Later copies in this line", 0, 4, "", a="", sub="carry the slip")
for _x in N:
    if _x["k"] in ("slip", "later"): _x["tone"] = "slip"
n("c2", "Copies in this line", 2, 3, "", a="", sub="do not have the slip")
n("c3", "Copies in this line", 4, 3, "", a="", sub="do not have the slip")
apol_telephone = {
    "id": "apol-telephone-game", "kind": "tree",
    "title": "\"Not the telephone game\": how copies can be checked against each other",
    "caption": "A schematic, not a count: the page says the Bible was copied \"in many places at once, by many hands\", and gives no number of lines, so "
               "three are drawn. In the game of telephone, one whisper passes along a single line and no one can check it. Here a scribe's slip is "
               "copied by later copies of that copy, but not by copies of other lines, so comparing the lines can show where a slip entered. The one "
               "case it cannot catch is a slip made before the lines divided: that shows in all of them. The picture shows how the text can be "
               "checked. It does not show that what the text says is true.",
    "unit": [100, 88], "box": [190, 58],
    "nodes": N,
    "families": [{"from": "orig", "to": ["trunk"]}, {"from": "trunk", "to": ["l1", "l2", "l3"]},
                 {"from": "l1", "to": ["slip"]}, {"from": "slip", "to": ["later"]}, {"from": "l2", "to": ["c2"]}, {"from": "l3", "to": ["c3"]}],
    "marriages": [],
    "facts": [
        "The game of telephone: one whisper along a single line; no one can check it.",
        "The Bible was copied in many places at once, by many hands, and the copies can be set beside one another.",
        "A scribe's slip is copied by later copies of that copy, but not by copies of other lines; by comparing the lines we can often find where a slip entered.",
        "A slip made before the lines divided shows in all of them, and that is the one case we cannot catch this way.",
        "The New Testament: about 5,800 Greek manuscripts and pieces or more, depending on the date of the count (Institute for New Testament Textual "
        "Research, Münster); most are from the Middle Ages, and only a small number are from the first three centuries.",
        "Modern Bibles are translated straight from the Hebrew, Aramaic and Greek.",
    ],
    "refs": ["Luke 1:1-4", "2 Timothy 3:16-17"],
    "links": [{"label": "Are the Gospels eyewitness history?", "href": "answers/gospels-eyewitness/"}],
    "answers": ["can-the-bible-be-trusted", "gospels-eyewitness"],
    "articles": [],
    "further": ["manuscripts-of-the-new-testament", "manuscripts-of-the-old-testament", "scribes", "canon-of-the-new-testament"],
}

N = []
n("root", "Eight teachings", 3.5, 0, "", a="heresy", sub="the early church answered")
# five groups: what each touches, with the key verse of the page under it
n("g-god", "God", 0.5, 1, "Deuteronomy 6:4", a="", sub=["who God is,", "and which God"])
n("g-christ", "Christ", 2, 1, "John 1:3", a="", sub="who the Son is")
n("g-scripture", "Scripture", 3, 1, "Jude 1:3", a="", sub=["what the Bible is, and", "what may be added"])
n("g-salvation", "Salvation", 5, 1, "Ephesians 2:8-9", a="", sub="how a person is saved")
n("g-end", "The end", 7, 1, "Matthew 25:46", a="", sub=["what happens", "at the last"])
n("modalism", "Modalism", 0, 2, "Matthew 28:19", a="", sub=["one person in", "three roles", "Rome, about 190 to 220"],
  note="Father, Son and Spirit are not three persons but one God who shows himself in three ways. Praxeas was in Rome between 177 and 202, by "
       "Schaff's reckoning. Also touches Christ: its opponents said that this made the Father himself be born, suffer and die. The church answered "
       "from Scripture that the Son prays to the Father, and the Father sends the Son and the Spirit.")
n("marcionism", "Marcion", 1, 2, "Luke 10:21", a="", sub=["the Old Testament God", "against Jesus", "Rome, about 140"],
  note="The God of the Old Testament, who made the world and gave the law, was a lesser, just and harsh god, and Jesus revealed a different God "
       "of pure kindness. Also touches Scripture: his opponents say that he cut the Gospel of Luke and the letters of Paul to fit. The church "
       "answered that the Father of Jesus is the Creator, and that the two Testaments tell one story.")
n("arianism", "Arianism", 2, 2, "John 1:3", a="", sub=["the Son is a creature", "Nicaea, 325"],
  note="Arius, an elder in Alexandria, taught that the Son was made by the Father before all time, and so had a beginning. The church answered at "
       "Nicaea in 325 that the Son is \"begotten, not made, being of one substance\" with the Father.")
n("montanism", "Montanism", 3, 2, "1 John 4:1", a="", sub=["new prophets,", "new scripture", "Phrygia, second century"],
  note="Montanus, Prisca and Maximilla said that the Holy Spirit spoke through them in ecstasy, with new rules and a new age. The church did not "
       "deny that God can give prophecy. It rejected the claim that these prophets stood above the church and could add to what the apostles had taught.")
n("gnosticism", "Gnosticism", 4, 2, "John 1:14", a="gnosticism", sub=["salvation by", "secret knowledge", "second century on"],
  note="Not one church but a family of teachings, and scholars dispute the name. Also touches God: its teachers said that the world was made by a "
       "lesser, flawed being. Also touches Christ: the Acts of John, which some link with the same outlook, makes Christ only seem to suffer. The "
       "church answered that one good God made all things, that the Word became flesh, and that the gospel is open to all.")
n("pelagianism", "Pelagianism", 5, 2, "Ephesians 2:8-9", a="", sub=["we can obey God by", "the nature he gave us", "condemned 418 and 431"],
  note="Pelagius, a British teacher who lived in Rome until about 410, taught that human nature was not damaged by Adam's sin. He denied some of "
       "what was charged to him. Carthage in 418 and Ephesus in 431 condemned the teaching. Scripture says that all share in the fall, that we can "
       "do nothing apart from Christ, and that salvation is a gift, not earned.")
n("judaizers", "The Judaizers", 6, 2, "Acts 15:10-11", a="", sub=["the law of Moses", "for salvation", "the first church"],
  note="The apostles answered at Jerusalem, and Paul in Galatians, that we are saved by the grace of the Lord Jesus, not by works of the law. "
       "This is not an attack on Jewish believers who keep Jewish customs as their heritage. The error is to make the customs a condition for salvation.")
n("universalism", "Universalism", 7, 2, "Matthew 25:46", a="", sub=["all will be saved", "in the end", "third century on"],
  note="It starts from a true thing, that God wants everyone to be saved. But Jesus spoke of \"eternal punishment\" alongside \"eternal life\", "
       "and the historic churches, Catholic, Orthodox and Protestant, have all taught that the punishment of the lost does not end. We may hope "
       "and pray for all, and still not teach that all will be saved.")
apol_error_tree = {
    "id": "apol-family-tree-of-error", "kind": "tree",
    "title": "The family tree of error: eight old teachings, by what they touch",
    "caption": "Eight teachings from the first centuries, each put under the matter it touches most. It describes teachings and not the groups that "
               "hold them today; the pages name no living group in this picture. A teaching can touch more than one matter, as the note on it says. "
               "Each page sets out the teaching first, where it parts from what the church has always confessed, and the answer from Scripture.",
    "unit": [150, 96], "box": [142, 72],
    "nodes": N,
    "families": [{"from": "root", "to": ["g-god", "g-christ", "g-scripture", "g-salvation", "g-end"]},
                 {"from": "g-god", "to": ["modalism", "marcionism"]}, {"from": "g-christ", "to": ["arianism"]},
                 {"from": "g-scripture", "to": ["montanism"]},
                 {"from": "g-salvation", "to": ["gnosticism", "pelagianism", "judaizers"]}, {"from": "g-end", "to": ["universalism"]}],
    "marriages": [],
    "refs": ["Deuteronomy 6:4", "John 1:3", "Jude 1:3", "Ephesians 2:8-9", "Matthew 25:46", "Matthew 28:19", "Luke 10:21",
             "1 John 4:1", "John 1:14", "Acts 15:10-11"],
    "links": [{"label": "Teachings and movements", "href": "answers/teachings/"}],
    "answers": ["teachings", "arianism", "modalism", "gnosticism", "marcionism", "pelagianism", "judaizers", "montanism", "universalism"],
    "articles": [],
    "further": ["heresy", "trinity", "canon", "justification", "circumcision", "hell", "eternal-punishment"],
}

# ── 55. Ezekiel's temple (Ezekiel 40-43) ─────────────────────────────────────────────────────
# Plan in long cubits (Ezekiel 40:5), north at the top, east on the right. The whole is 500 square (42:15-20). East to west:
# outer gate 50, outer court 100, inner gate 50, inner court 100, the temple 100, the building on the west 100 (the usual
# reconstruction; Ezekiel gives the parts, not every position). The house is drawn larger below.
_EZ = 500
_ring = lambda o, i: [[o, o], [_EZ - o, o], [_EZ - o, _EZ - o], [o, _EZ - o], [o, o], [i, i], [i, _EZ - i], [_EZ - i, _EZ - i], [_EZ - i, i], [i, i]]
EZ = [
    sp("wall", "rect", "Outer wall, 500 cubits square", "Ezekiel 40:5; 42:15-20",
       "A wall round the whole temple area, one rod thick and one rod high, the rod being six long cubits (Ezekiel 40:5). The man measured it on all "
       "four sides, five hundred cubits each, \"to separate the holy from the common\" (42:15-20). A long cubit is \"a cubit and a handbreadth\", "
       "about 20.5 inches or 52 cm, so the square is about 850 feet (260 m) on a side.",
       at=[8, -2, "start"], x=0, y=0, w=_EZ, h=_EZ),
    sp("pavement", "poly", "Lower pavement", "Ezekiel 40:17-18",
       "\"There were chambers and a pavement laid out all around the court. Thirty chambers faced the pavement, which flanked the gateways and "
       "corresponded to the length of the gates; this was the lower pavement\" (Ezekiel 40:17-18). So the pavement ran fifty cubits deep, the length "
       "of a gate, along the wall. Ezekiel does not say where the thirty chambers stood along it, so they are not drawn.",
       a="pavement", at=[60, 474, "start"], pts=_ring(6, 56)),
    sp("kitchen-nw", "rect", "Kitchens for the people's offerings", "Ezekiel 46:21-24",
       "In each of the four corners of the outer court was a small court, forty cubits long and thirty wide, with ovens built round its walls. \"These "
       "are the kitchens where those who minister at the temple will cook the sacrifices offered by the people\" (Ezekiel 46:21-24).",
       at=[8, 46, "start"], x=6, y=6, w=40, h=30),
    sp("kitchen-ne", "rect", "Kitchen", "Ezekiel 46:21-24", "One of the four corner kitchens (Ezekiel 46:21-24).", x=454, y=6, w=40, h=30),
    sp("kitchen-sw", "rect", "Kitchen", "Ezekiel 46:21-24", "One of the four corner kitchens (Ezekiel 46:21-24).", x=6, y=464, w=40, h=30),
    sp("kitchen-se", "rect", "Kitchen", "Ezekiel 46:21-24", "One of the four corner kitchens (Ezekiel 46:21-24).", x=454, y=464, w=40, h=30),
    sp("east-gate", "rect", "East gate, kept shut", "Ezekiel 40:6-16; 43:1-5; 44:1-3",
       "The gate facing east, where the measuring began: seven steps up, three chambers on each side, fifty cubits long and twenty-five wide "
       "(Ezekiel 40:6-16). Through it Ezekiel saw \"the glory of the God of Israel coming from the east\"; \"the glory of the LORD entered the "
       "temple through the gate facing east\" and filled it (43:2-5). Afterwards the gate was shut: \"It shall not be opened, and no man shall "
       "enter through it, because the LORD, the God of Israel, has entered through it\" (44:2). Only the prince might sit inside it to eat before the "
       "LORD (44:3). The outer court had no gate on the west. From the fourth century, Ambrose and Jerome read the shut gate as a figure of "
       "the Virgin Mary, and the Orthodox read Ezekiel 43:27-44:4 at the feasts of the Mother of God; Protestants generally read it of the "
       "Lord's glory alone.",
       a="gate", at=[498, 232, "end"], x=450, y=237.5, w=50, h=25),
    sp("north-gate", "rect", "North gate", "Ezekiel 40:20-23",
       "The gate facing north, with the same measurements as the east gate, fifty cubits by twenty-five, seven steps up (Ezekiel 40:20-22). A "
       "hundred cubits on, the inner court had a gate facing it (40:23).",
       a="gate", at=[268, 30, "start"], x=237.5, y=0, w=25, h=50),
    sp("south-gate", "rect", "South gate", "Ezekiel 40:24-27",
       "The gate facing south, the same as the others: fifty cubits by twenty-five, seven steps up, palm trees on its side pillars (Ezekiel 40:24-26). "
       "A hundred cubits on was the inner court's south gate (40:27).",
       a="gate", at=[268, 478, "start"], x=237.5, y=450, w=25, h=50),
    sp("inner-court", "rect", "Inner court", "Ezekiel 40:47; 40:28-37",
       "\"He measured the court. It was square, a hundred cubits long and a hundred cubits wide. And the altar was in front of the temple\" "
       "(Ezekiel 40:47). It stood higher than the outer court: its three gates had eight steps where the outer gates had seven (40:22, 31).",
       a="court", at=[250, 214, "middle"], x=200, y=200, w=100, h=100),
    sp("in-east", "rect", "Inner east gate", "Ezekiel 40:32-34",
       "The inner court's east gate, fifty cubits by twenty-five, with eight steps; its portico faced the outer court (Ezekiel 40:32-34). The three "
       "inner gates face the three outer gates, a hundred cubits apart (40:19, 23, 27).",
       a="gate", at=[325, 232, "middle"], x=300, y=237.5, w=50, h=25),
    sp("in-north", "rect", "Inner north gate", "Ezekiel 40:35-43",
       "The inner north gate, like the others, where the offerings were prepared (Ezekiel 40:35-37). By its portico was a room where the burnt offering was washed, and eight tables "
       "stood at this gate, four inside and four outside, \"on which the sacrifices were to be slaughtered\", with four more tables of dressed stone "
       "for the utensils (40:38-43). Where at the gate the tables stood is not told; they are drawn by its outer end.",
       a="gate", at=[268, 166, "start"], x=237.5, y=150, w=25, h=50),
    sp("in-south", "rect", "Inner south gate", "Ezekiel 40:28-31",
       "The inner south gate, by which Ezekiel was first brought into the inner court: fifty cubits by twenty-five, eight steps, its portico facing "
       "the outer court (Ezekiel 40:28-31).",
       a="gate", at=[268, 340, "start"], x=237.5, y=300, w=25, h=50),
    sp("tables", "many", "Eight tables", "Ezekiel 40:39-41",
       "Eight tables for slaughtering the burnt offerings, sin offerings and guilt offerings, four inside the gateway and four outside (Ezekiel 40:39-41).",
       size=3, pts=[[242, 146], [247, 146], [253, 146], [258, 146], [242, 156], [247, 156], [253, 156], [258, 156]]),
    sp("zadok-rooms", "many", "Rooms for the priests", "Ezekiel 40:44-46",
       "Two chambers in the inner court, \"one beside the north gate and facing south, and another beside the south gate and facing north\" "
       "(Ezekiel 40:44). The one facing south was for the priests who kept charge of the temple, the one facing north for those who kept charge of "
       "the altar: \"the sons of Zadok, the only Levites who may approach the LORD to minister before Him\" (40:45-46). Their size is not given.",
       a="zadok", size=9, pts=[[288, 210], [288, 290]]),
    sp("altar", "rect", "The altar", "Ezekiel 40:47; 43:13-27",
       "The altar stood in the inner court, in front of the temple (Ezekiel 40:47). It rose in stages: a base with a gutter, a ledge sixteen cubits "
       "square, a second ledge fourteen square, and a hearth twelve cubits square and four high, with four horns; its steps faced east (43:13-17). "
       "It was to be cleansed for seven days, and \"from the eighth day on, the priests are to present your burnt offerings and peace offerings on "
       "the altar. Then I will accept you, declares the Lord GOD\" (43:18-27). All the churches hold that Christ \"offered for all time one "
       "sacrifice for sins\", and that where sins \"have been forgiven, an offering for sin is no longer needed\" (Hebrews 10:12, 18). Those who "
       "expect this temple to be built read its offerings as memorials, or for the purity of the place, not as a second atonement.",
       a="altar", at=[250, 236, "middle"], x=241, y=241, w=18, h=18),
    sp("north-rooms", "rect", "Priests' chambers, north", "Ezekiel 42:1-14; 46:19-20",
       "A building of three storeys, a hundred cubits long and fifty wide, with a walkway ten cubits wide in front (Ezekiel 42:1-6). \"The north and "
       "south chambers facing the temple courtyard are the holy chambers where the priests who approach the LORD will eat the most holy "
       "offerings\"; there the priests left the garments they ministered in before going out to the people (42:13-14). At its western end was the "
       "place where the priests boiled the guilt and sin offerings and baked the grain offering (46:19-20).",
       a="chamber", at=[150, 178, "middle"], x=100, y=150, w=100, h=50),
    sp("south-rooms", "rect", "Priests' chambers, south", "Ezekiel 42:10-12",
       "The same building again on the south side: \"They had the same length and width, with similar exits and dimensions\" (Ezekiel 42:10-12).",
       a="chamber", at=[150, 328, "middle"], x=100, y=300, w=100, h=50),
    sp("house", "room", "The temple", "Ezekiel 40:48-41:26",
       "The house itself, a hundred cubits long (Ezekiel 41:13), drawn larger below.",
       a="temple", at=[152, 221, "middle"], x=105, y=225, w=95, h=50),
    sp("west-bldg", "rect", "The building on the west", "Ezekiel 41:12-15",
       "\"The building that faced the temple courtyard on the west was seventy cubits wide, and the wall of the building was five cubits thick all "
       "around, with a length of ninety cubits\" (Ezekiel 41:12). Ezekiel does not say what it was for.",
       at=[50, 254, "middle"], x=10, y=200, w=80, h=100),
    sp("river", "line", "The river from the threshold", "Ezekiel 47:1-12",
       "\"I saw water flowing from under the threshold of the temple toward the east ... coming down from under the south side of the temple, south "
       "of the altar\"; outside, it trickled out on the south side of the east gate (Ezekiel 47:1-2). It deepened until it was a river no one could "
       "cross, and where it flowed everything lived; on its banks grew trees whose \"fruit will be used for food and their leaves for healing\" "
       "(47:5-12). John saw a river and trees like these in the new Jerusalem (Revelation 22:1-2).",
       a="river", at=[380, 284, "middle"], pts=[[200, 266], [300, 266], [350, 270], [500, 270]]),
    # the house, drawn larger
    sp("side", "band", "Side rooms, three storeys", "Ezekiel 41:5-11",
       "Side rooms four cubits wide round the house, \"one above another in three levels of thirty rooms each\", resting on ledges so that nothing was "
       "fastened into the temple wall, and widening as the wall narrowed upward; their outer wall was five cubits thick, with an open area round "
       "them (Ezekiel 41:5-11). The temple wall itself was six cubits thick (41:5).",
       a="chamber", at=[146, 230.6, "middle"], x=105, y=225, w=83, h=50, t=9),
    sp("portico", "room", "Portico, ten steps up", "Ezekiel 40:48-49",
       "The porch at the front, twenty cubits wide and twelve deep, with ten steps leading up to it and a column by the side pillars on each side "
       "(Ezekiel 40:48-49).",
       at=[194, 252, "middle"], x=188, y=240, w=12, h=20),
    sp("columns", "many", "Two columns", "Ezekiel 40:49",
       "\"There were columns by the side pillars, one on each side\" (Ezekiel 40:49), as Jachin and Boaz stood before Solomon's temple (1 Kings 7:21).",
       dot=1.2, pts=[[202, 238], [202, 262]]),
    sp("nave", "room", "Outer sanctuary", "Ezekiel 41:1-2, 15-21",
       "The outer sanctuary, forty cubits long and twenty wide (Ezekiel 41:2), the size of the main hall of Solomon's temple. It was panelled with "
       "wood and carved all round with cherubim and palm trees, each cherub with two faces, a man's toward one palm and a young lion's toward the "
       "other (41:16-20).",
       a="holy-place", at=[162, 248, "middle"], x=142, y=240, w=40, h=20),
    sp("table", "rect", "Table of wood", "Ezekiel 41:22",
       "\"There was an altar of wood three cubits high and two cubits square ... And the man told me, 'This is the table that is before the LORD'\" "
       "(Ezekiel 41:22). Ezekiel names no lampstand and no ark.",
       at=[146, 256, "start"], x=143, y=249, w=2, h=2),
    sp("doors", "veil", "Double doors", "Ezekiel 41:23-25",
       "\"Both the outer sanctuary and the inner sanctuary had double doors, and each door had two swinging panels\", carved with cherubim and palm "
       "trees (Ezekiel 41:23-25). No veil is mentioned.",
       at=[141, 238, "middle"], x=141, y=240, w=0, h=20),
    sp("inner", "room", "Most Holy Place", "Ezekiel 41:3-4",
       "The inner room, twenty cubits square, which the man alone entered: \"This is the Most Holy Place\" (Ezekiel 41:3-4). Ezekiel did not go in.",
       a="holy-of-holies", at=[130, 252, "middle"], x=120, y=240, w=20, h=20),
]
ezekiel_temple = {
    "id": "ezekiels-temple", "kind": "plan", "scale": 1.3,
    "title": "Ezekiel's temple",
    "caption": "The temple Ezekiel saw in a vision in the twenty-fifth year of the exile, about 573 BC (Ezekiel 40:1-4), as a man measured it with a "
               "rod of six long cubits. North is at the top, and the house is drawn larger below. Ezekiel gives the sizes of the gates, courts, rooms "
               "and the whole square of five hundred cubits; where he does not say exactly where a part stood, the spacing follows the usual "
               "reconstruction. Christians read the vision in more than one way: as a plan for the temple the exiles would rebuild, given on condition "
               "that they turned from their sins (Ezekiel 43:10-11) and never carried out in full; as a temple still to be built when Christ reigns on earth; as a "
               "picture, in the forms Israel knew, of God dwelling with his people, fulfilled in Christ, who called his body the temple (John 2:19-21), "
               "and in his church; or as a promise to the exiles whose full meaning is the new creation, where John saw no temple, \"because the Lord "
               "God Almighty and the Lamb are its temple\" (Revelation 21:22). The plan shows what Ezekiel measured; it does not decide between them. "
               "Choose any part to read about it.",
    "w": _EZ, "h": _EZ, "shapes": EZ, "east": "East: the gate the glory entered →",
    "texts": [{"x": 380, "y": 120, "t": "Outer court"}],
    "inset": {"x": 98, "y": 222, "w": 108, "h": 56, "scale": 5.6, "label": "The house, drawn larger",
              "keys": ["side", "portico", "columns", "nave", "table", "doors", "inner"]},
    "main": ["wall", "pavement", "kitchen-nw", "kitchen-ne", "kitchen-sw", "kitchen-se", "west-bldg", "north-rooms", "south-rooms", "house",
             "inner-court", "east-gate", "north-gate", "south-gate", "in-east", "in-north", "in-south", "tables", "zadok-rooms", "altar", "river"],
    "order": ["east-gate", "north-gate", "south-gate", "in-east", "in-north", "tables", "in-south", "zadok-rooms", "altar", "north-rooms",
              "south-rooms", "kitchen-nw", "west-bldg", "river", "portico", "columns", "nave", "table", "doors", "inner"],
    "unnumbered": ["wall", "pavement", "inner-court", "side"],
    "refs": ["Ezekiel 40-43", "Ezekiel 44:1-3", "Ezekiel 46:19-24", "Ezekiel 47:1-12", "John 2:19-21", "Revelation 21:22-22:2"],
    "articles": ["ezekiel-book-of", "temple"],
    "further": ["ezekiel", "glory-of-god", "zadok", "millennium", "tree-of-life"],
}
for _x in EZ:
    if _x["k"] in ("east-gate", "north-gate", "south-gate", "in-east", "in-north", "in-south"): _x["tone"] = "ezgate"
    if _x["k"] == "wall": _x["tone"] = "ezwall"
    if _x["k"] == "pavement": _x["tone"] = "ezpave"
    if _x["k"] == "inner-court": _x["tone"] = "ezcourt"
    if _x["k"].startswith("kitchen") or _x["k"] in ("north-rooms", "south-rooms", "west-bldg"): _x["tone"] = "ezbldg"
    if _x["k"] == "river": _x["tone"] = "water"

# ── 56. Where a word falls: one mark for each verse that holds a Hebrew or Greek word ────────────
# Read from data/strongs/refs/<code>.json (distinct verses, from the BSB's word tags). The axis is the
# 66 books laid end to end, each as wide as its verse count, so a mark's place is its verse's place.
def _bsb_file(name): return {"Song of Songs": "songofsolomon"}.get(name, name.lower().replace(" ", ""))
_BC_START, _bc_at = {}, 0
for _b in SHELF_OT + SHELF_NT:
    _ch = json.load(open(os.path.join(ROOT, "data", "bible", "BSB", _bsb_file(_b["n"]) + ".json"), encoding="utf8"))["chapters"]
    for _c in sorted(_ch, key=int):
        _BC_START[(_b["n"], int(_c))] = _bc_at; _bc_at += len(_ch[_c])
_BC_TOTAL = _bc_at
_BC_ORDER = [b["n"] for b in SHELF_OT + SHELF_NT]
_STUDIES = json.load(open(os.path.join(ROOT, "data", "strongs", "studies.json"), encoding="utf8"))
def _bc_row(code):
    d = json.load(open(os.path.join(ROOT, "data", "strongs", "refs", code.lower() + ".json"), encoding="utf8"))
    hits, per = [], {}
    for r in d["refs"]:
        book, cv = r.rsplit(" ", 1); book = {"Psalm": "Psalms", "Song of Solomon": "Song of Songs"}.get(book, book); c, v = cv.split(":")
        hits.append(_BC_START[(book, int(c))] + int(v.split("-")[0]) - 1); per[book] = per.get(book, 0) + 1
    hits.sort()
    assert len(hits) == len(set(hits)), code
    row = {"code": code, "lemma": d["lemma"], "translit": d["translit"], "gloss": d["gloss"], "lang": "hebrew" if code[0] == "H" else "greek",
           "verses": len(hits), "count": d["count"], "hits": hits,
           "top": sorted(per.items(), key=lambda x: (-x[1], _BC_ORDER.index(x[0])))[:3], "renders": d["renders"][:3]}
    if _STUDIES.get(code, {}).get("mean"): row["mean"] = _STUDIES[code]["mean"]
    return row
_BC_AXIS = [{k: b[k] for k in ("n", "s", "a", "k", "v")} for b in SHELF_OT + SHELF_NT]
_BC_NOTE = ("Each thin mark is one verse where the word stands in the Hebrew or Greek, as the Berean Standard Bible's word tags give it. "
            "The 66 books are laid end to end, each as wide as its number of verses, so where marks bunch the word comes often. "
            "Every sense of a word is counted, and a verse that holds the word twice is one mark.")
def barcode(id, title, lead, codes, members, note=""):
    for a in members: assert has(a), a
    return {"id": id, "kind": "barcode", "title": title, "caption": lead + " " + _BC_NOTE + (" " + note if note else ""),
            "total": _BC_TOTAL, "axis": _BC_AXIS, "rows": [_bc_row(c) for c in codes], "members": members, "articles": list(members)}
word_love = barcode("word-love", "Where \"love\" falls across the Bible",
    "Four words that English Bibles render \"love\": two Hebrew, two Greek.", ["H2617", "H157", "G26", "G25"], ["love", "mercy"],
    "The BSB renders chesed \"loving devotion\"; other versions say steadfast love, lovingkindness or mercy.")
word_grace = barcode("word-grace-and-faith", "Where \"grace\" and \"faith\" fall across the Bible",
    "Grace (Hebrew chen, Greek charis) and faith (the Hebrew verb aman and noun emunah, the Greek noun pistis and verb pisteuo).",
    ["H2580", "G5485", "H539", "H530", "G4102", "G4100"], ["grace", "faith"],
    "Hebrew chen is most often \"favor\" in the BSB.")
word_spirit = barcode("word-spirit", "Where \"spirit\" falls across the Bible",
    "Hebrew ruach and Greek pneuma, the words for spirit, the Holy Spirit included.", ["H7307", "G4151"], ["spirit", "holy-spirit"],
    "Ruach is also wind and breath (about a third of its uses in the BSB), so not every mark is about the spirit.")
word_holy = barcode("word-holy", "Where \"holy\" falls across the Bible",
    "Hebrew qodesh (holiness, a holy thing or place) and qadosh (holy), and Greek hagios (holy; as a noun, the saints).",
    ["H6944", "H6918", "G40"], ["holiness"])
word_kingdom = barcode("word-kingdom", "Where \"kingdom\" falls across the Bible",
    "Two Hebrew words and one Aramaic word (malku, in Ezra and Daniel) for kingdom or reign, and the Greek basileia.",
    ["H4467", "H4438", "H4437", "G932"], ["kingdom-of-god"])
word_covenant = barcode("word-covenant", "Where \"covenant\" falls across the Bible",
    "Hebrew berith and Greek diatheke.", ["H1285", "G1242"], ["covenant"])
word_right = barcode("word-righteousness", "Where \"righteousness\" falls across the Bible",
    "Hebrew tsedaqah and tsedeq, and Greek dikaiosune.", ["H6666", "H6664", "G1343"], ["righteousness"])
word_glory = barcode("word-glory", "Where \"glory\" falls across the Bible",
    "Hebrew kavod and Greek doxa.", ["H3519", "G1391"], ["glory"])
word_redeem = barcode("word-redeem", "Where \"redeem\" falls across the Bible",
    "Hebrew ga'al (to redeem as next of kin) and padah (to ransom), and Greek lutroo and apolutrosis (to ransom, redemption) and exagorazo (to buy out).",
    ["H1350", "H6299", "G3084", "G629", "G1805"], ["redemption", "redeemer", "goel", "ransom"],
    "Ga'al also names the avenger of blood, the next of kin who answered for a death (Numbers 35:19), so not every mark is about buying back.")
word_peace = barcode("word-peace", "Where \"peace\" falls across the Bible",
    "Hebrew shalom and Greek eirene.", ["H7965", "G1515"], ["peace"],
    "Shalom is wider than the absence of war: the BSB also renders it safely, prosperity and well-being.")
word_mercy = barcode("word-mercy", "Where \"mercy\" falls across the Bible",
    "Hebrew racham, the noun and the verb (compassion, a word close to the word for womb), and chanan (to be gracious), and Greek eleos and eleeo (mercy, to show mercy).",
    ["H7356", "H7355", "H2603", "G1656", "G1653"], ["mercy", "compassion"],
    "Chesed, which older Bibles often render mercy, is on the chart for love.")
word_light = barcode("word-light", "Where \"light\" falls across the Bible",
    "Hebrew or and Greek phos.", ["H216", "G5457"], ["light"])
assert _BC_TOTAL > 31000

# ── 68. Cross-references as arcs: the strongest links between chapters ─────────────────────
# From data/crossrefs (OpenBible.info's cross-references, with readers' votes). Each pair of chapters is weighed by the votes of
# all the links between them; the strongest 5,000 pairs are drawn, each as an arc from the middle of one chapter to the middle
# of the other, on the barcodes' axis (books end to end, each as wide as its verses).
import collections
_XR_ALIAS = {"Psalm": "Psalms", "Song of Solomon": "Song of Songs"}
_xr_keys = sorted(_BC_START, key=_BC_START.get)
_XR_MID = {k: _BC_START[k] + ((_BC_START[_xr_keys[i + 1]] if i + 1 < len(_xr_keys) else _BC_TOTAL) - _BC_START[k]) // 2 for i, k in enumerate(_xr_keys)}
_xr_pairs = collections.Counter(); _xr_vbest = {}
for _b in SHELF_OT + SHELF_NT:
    for _c, _vs in json.load(open(os.path.join(ROOT, "data", "crossrefs", _bsb_file(_b["n"]) + ".json"), encoding="utf8")).items():
        _ka = (_b["n"], int(_c))
        for _v, _refs in _vs.items():
            for _r in _refs:
                _m = re.match(r"(.+?) (\d+):", _r[0])
                _kb = (_XR_ALIAS.get(_m.group(1), _m.group(1)), int(_m.group(2)))
                assert _kb in _XR_MID, _r[0]
                if _kb == _ka: continue
                _pk = tuple(sorted((_ka, _kb), key=_BC_START.get)); _xr_pairs[_pk] += max(_r[1], 1)
                _va = _BC_START[_ka] + int(_v) - 1; _vb = _BC_START[_kb] + int(_r[0].split(":")[1].split("-")[0]) - 1
                if _pk[0] != _ka: _va, _vb = _vb, _va
                if _r[1] > _xr_vbest.get(_pk, (-1e9,))[0]: _xr_vbest[_pk] = (_r[1], _va, _vb)    # the pair's best-voted verse link
_xr_top = _xr_pairs.most_common(5000)
_xr_cut = [_xr_top[int(len(_xr_top) * q) - 1][1] for q in (0.05, 0.2, 0.5)]        # weight classes: top 5%, next 15%, next 30%, the rest
# A small book (Ruth, Jude) has few or no pairs in the top 5,000, so picking it would show nothing: add each book's own 25
# strongest links to other books, whatever their rank.
_xr_drawn = {p for p, _ in _xr_top}; _xr_own = collections.defaultdict(list)
for _p, _w in _xr_pairs.items():
    if _p[0][0] != _p[1][0]:
        _xr_own[_p[0][0]].append((_w, _p)); _xr_own[_p[1][0]].append((_w, _p))
for _l in _xr_own.values():
    for _w, _p in sorted(_l, reverse=True)[:25]:
        if _p not in _xr_drawn: _xr_drawn.add(_p); _xr_top.append((_p, _w))
_xr_top.sort(key=lambda t: -t[1])
_xr_arcs, _xr_vp = [], []
for (_ka, _kb), _w in reversed(_xr_top):                                            # faint first, strong drawn last
    _xr_arcs += [_XR_MID[_ka], _XR_MID[_kb], 3 if _w >= _xr_cut[0] else 2 if _w >= _xr_cut[1] else 1 if _w >= _xr_cut[2] else 0]
    _xr_vp += list(_xr_vbest[(_ka, _kb)][1:])
# Verses per chapter, book by book, so the page can turn a verse's place on the axis back into its reference.
_XR_LEN = {k: (_BC_START[_xr_keys[i + 1]] if i + 1 < len(_xr_keys) else _BC_TOTAL) - _BC_START[k] for i, k in enumerate(_xr_keys)}
_XR_CH = [[_XR_LEN[k] for k in _xr_keys if k[0] == _b["n"]] for _b in SHELF_OT + SHELF_NT]
_xr_book = collections.defaultdict(collections.Counter); _xr_best = collections.defaultdict(list)
for (_ka, _kb), _w in _xr_pairs.items():
    if _ka[0] == _kb[0]: continue
    _xr_book[_ka[0]][_kb[0]] += _w; _xr_book[_kb[0]][_ka[0]] += _w
    _xr_best[_ka[0]].append((_w, f"{_ka[0]} {_ka[1]}", f"{_kb[0]} {_kb[1]}")); _xr_best[_kb[0]].append((_w, f"{_kb[0]} {_kb[1]}", f"{_ka[0]} {_ka[1]}"))
cross_arcs = {
    "id": "cross-reference-arcs", "kind": "arcs",
    "title": "Cross-references: how the Bible's chapters point to each other",
    "caption": "The books lie end to end along the bottom, each as wide as its number of verses. Each arc joins two chapters that cross-reference "
               "each other; the more and the better-attested the links between them, the darker the arc. Only the strongest 5,000 of about 140,000 "
               "linked pairs of chapters are drawn, with each book's own 25 strongest links to other books. Choose a book, or tap it on the strip, to see its own links. The links are OpenBible.info's "
               "cross-references, weighed by readers' votes; they show where readers have found one passage echo, quote or explain another, and a "
               "link is a reading aid, not a claim that one writer meant the other.",
    "axis": _BC_AXIS, "total": _BC_TOTAL, "arcs": _xr_arcs, "vp": _xr_vp, "ch": _XR_CH,
    "top": [{"n": _b["n"], "books": [x for x, _ in _xr_book[_b["n"]].most_common(3)],
             "pairs": [f"{a} and {b}" for _, a, b in sorted(_xr_best[_b["n"]], reverse=True)[:2]]} for _b in SHELF_OT + SHELF_NT],
    "refs": ["Luke 24:27", "Luke 24:44", "Acts 17:11"],
    "articles": [],
    "first_on": [],
    "members": [b["a"] for b in SHELF_OT + SHELF_NT if b["a"] and has(b["a"])],
}

# ── 69. Who appears with whom: people sharing verses in Nave's Topical Bible ─────────────────
# Each person article's Nave headings give its verses (ranges and whole chapters expanded); two people are linked by the verses both
# headings hold. Verses that more than 40 people share (genealogies, lists) are left out, and so are headings for whole peoples.
import ast
_PN_GROUPS = {"israel", "philistines", "apostles", "levites", "pharisees", "sadducees", "gentiles", "jews", "edomites", "egyptians",
              "assyrians", "babylonians", "amalekites", "ammonites", "moabites", "canaanites", "hittites", "samaritans", "disciples", "priests",
              "prophets", "prophetesses", "scribes", "saints", "kings", "angels", "elders", "judges"}
_pn_nave = {x["slug"]: x["verses"] for x in json.load(open(os.path.join(ROOT, "data", "topical", "nave.json"), encoding="utf8"))}
_pn_len = {k: (_BC_START[_xr_keys[i + 1]] if i + 1 < len(_xr_keys) else _BC_TOTAL) - _BC_START[k] for i, k in enumerate(_xr_keys)}
def _pn_expand(ref):
    m = re.match(r"^(.+?) (\d+)(?::(\d+))?(?:-(\d+)(?::(\d+))?)?$", ref.strip())
    if not m: return []
    b, c1, v1, x, v2 = m.groups(); b = _XR_ALIAS.get(b, b); c1 = int(c1)
    if (b, c1) not in _pn_len: return []
    if v1 is None:
        return [(b, c, v) for c in range(c1, (int(x) if x else c1) + 1) if (b, c) in _pn_len for v in range(1, _pn_len[(b, c)] + 1)]
    v1 = int(v1)
    if x is None: return [(b, c1, v1)]
    if v2 is None: return [(b, c1, v) for v in range(v1, int(x) + 1)]
    return [(b, c, v) for c in range(c1, int(x) + 1) if (b, c) in _pn_len
            for v in range(v1 if c == c1 else 1, (int(v2) if c == int(x) else _pn_len[(b, c)]) + 1)]
_pn_people, _pn_inv = {}, collections.defaultdict(set)
_pn_term, _pn_inv_all = {}, collections.defaultdict(set)
# People who share a name (Joseph, John, Mary, ...) come split person by person from data/biblepedia/people-split.json
# (docs/agents/people-split-guide.md): a person with an article joins that article; one without becomes a person of their
# own, keyed by its split key, labelled by its label, and linking to the name's article (_pn_link).
_PN_SPLIT_PATH = os.path.join(ROOT, "data", "biblepedia", "people-split.json")
_PN_SPLIT = json.load(open(_PN_SPLIT_PATH, encoding="utf8"))["names"] if os.path.exists(_PN_SPLIT_PATH) else {}
_pn_link = {}
_pn_vs = collections.defaultdict(set)
_pn_arts = {}
for _f in sorted(os.listdir(os.path.join(ROOT, "data", "biblepedia", "articles"))):
    _d = json.load(open(os.path.join(ROOT, "data", "biblepedia", "articles", _f), encoding="utf8"))
    if _d.get("category") != "people" or _d["id"] in _PN_GROUPS or _d["id"].endswith(("ites", "ite")): continue
    _pn_arts[_d["id"]] = _d["term"]
    if _d["id"] in _PN_SPLIT: continue
    _ns = _d.get("nave_slugs") or []
    if isinstance(_ns, str): _ns = ast.literal_eval(_ns)
    _pn_vs[_d["id"]] |= {v for s in _ns for r in _pn_nave.get(s, []) for v in _pn_expand(r)}
    if _ns: _pn_term.setdefault(_d["id"], _d["term"])                 # "judas" has no verses: the split names it Judas Iscariot
for _name, _sp in _PN_SPLIT.items():
    _sv = [(_p, _p.get("node") or (_p.get("article") if _p.get("article") in _pn_arts else _p["key"]),
            {v for r in _p["verses"] for v in _pn_expand(r)}) for _p in _sp["people"]]
    _big = sum(len(_vs) >= 12 for _p, _id, _vs in _sv)                 # how many of the name reach the web and posters
    for _p, _id, _vs in _sv:
        # one of the name: the label's head ("Jacob", "Judas Iscariot"); several: the whole label ("Joseph, husband of Mary")
        if not (_id != _name and _id in _PN_SPLIT):                  # Hoshea's Joshua is named under "joshua", not here
            _pn_term.setdefault(_id, re.sub(r"\s*\([^)]*\)", "", _p["label"].split(",")[0]).strip() if _big <= 1 else _p["label"])
        if _id not in _pn_arts: _pn_link.setdefault(_id, _name)        # the first heading it comes under
        _pn_vs[_id] |= _vs
for _id, _vs in sorted(_pn_vs.items()):
    for _v in _vs: _pn_inv_all[_v].add(_id)                            # every person, for the book posters (section 70)
    if len(_vs) < 12: continue
    _pn_people[_id] = (_pn_term[_id], len(_vs))
    for _v in _vs: _pn_inv[_v].add(_id)
_pn_pair = collections.Counter()
for _ps in _pn_inv.values():
    if len(_ps) > 40: continue
    _ps = sorted(_ps)
    for _i in range(len(_ps)):
        for _j in range(_i + 1, len(_ps)): _pn_pair[(_ps[_i], _ps[_j])] += 1
_pn_links = collections.defaultdict(list)
for (_a, _b), _w in _pn_pair.items():
    if _w >= 3: _pn_links[_a].append((_w, _b)); _pn_links[_b].append((_w, _a))
_pn_ids = sorted((p for p in _pn_people if len(_pn_links[p]) >= 2), key=lambda p: -_pn_people[p][1])
_pn_at = {p: i for i, p in enumerate(_pn_ids)}
import os as _o
people_network = {
    "id": "people-network", "kind": "network",
    "title": "Who appears with whom",
    "caption": "A person in the middle, and around them the people who share the most verses with them, the thicker the line the more verses. "
               "The verses are those Nave's Topical Bible lists under each person, so a link means the two are named or spoken of in the same "
               "passages, not that they met. Lists that name many people at once, like genealogies, are left out. Choose a person, or open "
               "the drawing on a person's page to see that person.",
    "people": [[p, _pn_people[p][0], _pn_people[p][1]] + ([_pn_link[p]] if p in _pn_link else []) for p in _pn_ids],
    "ties": [[[_pn_at[b], w] for w, b in sorted(_pn_links[p], reverse=True) if b in _pn_at][:12] for p in _pn_ids],
    "start": _pn_at.get("paul", 0),
    "refs": ["Hebrews 12:1", "Romans 16:1-16"],
    "articles": [],
    "first_on": [],
    "members": [p for p in _pn_ids if has(p)] + sorted({_pn_link[p] for p in _pn_ids if p in _pn_link and has(_pn_link[p])} - set(_pn_ids)),
}

# ── 70. Book posters: each book in the whole Bible (its inside is on its zoom) ─────────────────────
# Hand-chosen parts (two words, the place in the story, drawings to open next) are in scripts/diagrams/posters.py; the rest is
# counted here: the book's 60 strongest links to other books with their best-voted verse pairs, the person Nave's lists most
# in the book (or the one posters.py names) with those who share most verses with them, and each word's fact.
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "diagrams"))
import bisect, cardlib as _cl, posters as _posters
_cl.use([(b["n"], _bsb_file(b["n"]), b["a"], b["k"]) for b in SHELF_OT + SHELF_NT])
_PS_STARTS = [_BC_START[k] for k in _xr_keys]
def _ps_ref(v):
    k = _xr_keys[bisect.bisect_right(_PS_STARTS, v) - 1]
    return f"{k[0]} {k[1]}:{v - _BC_START[k] + 1}"
def _ps_curly(t): return re.sub(r'"([^"]*)"', "\u201c\\1\u201d", t).replace("'", "\u2019")
def _ps_people(book, want, drop):
    """The person Nave's lists most in this book (or want), and those who share most of its verses with them."""
    vs = [ps for (b, c, v), ps in _pn_inv_all.items() if b == book and len(ps) <= 40]
    cnt = collections.Counter(x for ps in vs for x in ps)
    if book not in [b["n"] for b in SHELF_NT]: drop = drop | {"jesus-christ"}   # in the Old Testament Nave's lists the prophecies of Christ under him
    assert want in cnt, f"poster {book}: {want} has no verses here"
    who = want
    tie = collections.Counter(x for ps in vs if who in ps for x in ps if x != who and x not in drop)
    nb = sorted(((w, x) for x, w in tie.items() if w >= 2), key=lambda t: (-t[0], t[1]))[:8]   # ties by name: the same every build
    assert len(nb) >= 2, f"poster {book}: too few people with {who}"
    _l = lambda x: [_pn_link[x]] if x in _pn_link else []                  # a split person without an article links to the name's
    return {"people": [[who, _pn_term[who], cnt[who]] + _l(who)] + [[x, _pn_term[x], cnt[x]] + _l(x) for _, x in nb],
            "ties": [[[k + 1, w] for k, (w, _) in enumerate(nb)]], "start": 0}
_PS_GOSPELS = {"Matthew", "Mark", "Luke", "John"}
POSTERS = []
for _i, _b in enumerate(SHELF_OT + SHELF_NT):
    _n, _e = _b["n"], _posters.P[_b["n"]]
    _own, _per = [], collections.Counter()                           # the 60 strongest, at most 12 to any one book, so a Gospel's
    for _w, _pk in sorted(((w, pk) for pk, w in _xr_pairs.items() if (pk[0][0] == _n) != (pk[1][0] == _n)), reverse=True):
        _ob = _pk[1][0] if _pk[0][0] == _n else _pk[0][0]               # parallels do not crowd out its quotations
        if _per[_ob] < (4 if {_n, _ob} <= _PS_GOSPELS else 12): _own.append((_w, _pk)); _per[_ob] += 1   # Gospel parallels: 4 a Gospel
        if len(_own) == 60: break
    _arcs, _vp = [], []
    for _r, (_w, _pk) in enumerate(reversed(_own)):                    # faint first, strongest drawn last
        _arcs += [_XR_MID[_pk[0]], _XR_MID[_pk[1]], 3 if _r >= len(_own) - 10 else 2 if _r >= len(_own) - 30 else 1]
        _vp += list(_xr_vbest[_pk][1:])
    _pairs = []
    for _w, _pk in _own:                                                 # the strongest link to each of three books
        _va, _vb = _xr_vbest[_pk][1:]
        _ra, _rb = _ps_ref(_va), _ps_ref(_vb)
        _pr = [_ra, _rb] if _ra.startswith(_n + " ") else [_rb, _ra]
        _bk = lambda r: r.rsplit(" ", 1)[0]
        if _n in _PS_GOSPELS and _bk(_pr[1]) in _PS_GOSPELS and any(_bk(q[1]) in _PS_GOSPELS for q in _pairs): continue
        if all(_bk(_pr[1]) != _bk(q[1]) for q in _pairs): _pairs.append(_pr)
        if len(_pairs) == 3: break
    _net = _ps_people(_n, _e["person"], set(_e["drop"])) if _e["person"] else None
    _start = _BC_START[(_n, 1)]
    _words = []
    for _code, _head, _sub in _e["words"]:
        _row = _bc_row(_code)
        _k = sum(1 for h in _row["hits"] if _start <= h < _start + _b["v"])
        assert _k, f"poster {_n}: {_code} is not in the book"
        _ratio = (_k / _row["verses"]) / (_b["v"] / _BC_TOTAL)
        _fact = (f"{_k} of the {_row['verses']:,} verses where this word stands are in {_n}"
                 + (f": {'over 40' if _ratio >= 40 else 'about ' + str(round(_ratio))} times what its length would give." if _ratio >= 2 else "."))
        _cl.check_quotes(_sub, f"poster {_n}")
        _words.append({"head": _head, "sub": _ps_curly(_sub), "row": _row, "fact": _fact})
    _cl.check_quotes(_e["place"], f"poster {_n}")
    for _st in _e["story"]:
        if re.search(r"\d+:\d+", _st): assert _cl.verses(_st), f"poster {_n}: {_st}"
    _ch = _XR_CH[_i]
    _wc = sum(len(t.split()) for c in json.load(open(os.path.join(ROOT, "data", "bible", "BSB", _bsb_file(_n) + ".json"), encoding="utf8"))["chapters"].values() for t in c.values())
    _min = max(1, round(_wc / 160))
    POSTERS.append({
        "id": "poster-" + _bsb_file(_n), "kind": "poster", "book": _n, "slug": _b["a"],
        "title": f"{_n} in the whole Bible",
        "caption": f"{_n} set in the whole Bible: where it points, who it is most about, two words that mark it, and its place in the story. "
                   "Its inside is drawn on the book's zoom. The arcs are OpenBible.info's cross-references, weighed by readers' votes: a reading "
                   "aid, not a claim that one writer meant the other. The people are from Nave's Topical Bible; the words follow the Berean "
                   "Standard Bible's word tags, and every sense of a word is counted.",
        "stats": [len(_ch), _b["v"], f"{_min} min" if _min < 60 else f"{_min // 60} h {_min % 60} min"],
        "arcs": {"axis": _BC_AXIS, "total": _BC_TOTAL, "arcs": _arcs, "vp": _vp, "ch": _XR_CH, "pick": _i},
        "most": [x for x, _ in sorted(_xr_book[_n].items(), key=lambda t: (-t[1], t[0]))[:3]], "pairs": _pairs, **({"gospel": True} if _n in _PS_GOSPELS else {}),
        "net": _net, "words": _words, "place": _ps_curly(_e["place"]), "story": [_ps_curly(x) for x in _e["story"]], "next": _e["next"],
        "refs": [], "articles": [], "first_on": [], "members": [_b["a"]] if _b["a"] and has(_b["a"]) else [],
    })
assert len(POSTERS) == 66 and set(_posters.P) == {b["n"] for b in SHELF_OT + SHELF_NT}

# ── 57. Contemporaries: the prophets beside the kings of the nations, 800-560 BC ──────────────
# Israel's and Judah's kings and the prophets come from kings-and-prophets (Thiele), so the two drawings agree;
# the nations' kings from their own king lists. The exile diagram carries the story on from 605.
_EM_FROM, _EM_TO = -800, -560
def _em_bars(lane, tone):
    out = []
    for b in kings["bars"]:
        if b["lane"] != lane or b["to"] > -_EM_FROM or b["from"] < -_EM_TO: continue
        out.append({"from": max(-b["from"], _EM_FROM), "to": min(-b["to"], _EM_TO), "label": b["label"], "ref": b["ref"], "a": b["a"], "tone": tone})
    return out
def _em(rows, tone):
    return [{"from": f, "to": t, "label": l, "ref": r, "a": a if has(a) else None, "tone": tone} for l, a, f, t, r in rows]
prophets_empires = {
    "id": "prophets-and-empires", "kind": "timeline", "words": True,
    "title": "The prophets and the kings of the nations, 800 to 560 BC",
    "caption": "Who ruled the great powers while the prophets spoke, to scale. The years of Israel's and Judah's kings and of the prophets "
               "are those of \"Kings of Israel and Judah, with the prophets\" (Edwin Thiele's chronology). The Assyrian, Babylonian and Egyptian "
               "years come from those kingdoms' own king lists and records; an eclipse in 763 BC, noted in the Assyrian list, ties it to our calendar. "
               "Every date is about. Tirhakah led Egypt's army against Sennacherib in 701 (2 Kings 19:9), years before he became king. "
               "Joel and Obadiah are left off, as their dates are disputed. The story goes on in \"The exile and the returns\".",
    "from": _EM_FROM, "to": _EM_TO + 6, "tick": 20, "k": 4, "lab": 92,
    "rows": [
        {"label": "Prophets", "bars": _em_bars("prophets", "prophet")},
        {"label": "Israel", "bars": _em_bars("israel", "israel")},
        {"label": "Judah", "bars": _em_bars("judah", "judah")},
        {"label": "Assyria", "bars": _em([
            ("Weaker kings", None, -800, -745, "Jonah 3:6, where the king of Nineveh is not named"),
            ("Tiglath-pileser III (Pul)", "tiglath-pileser-iii", -745, -727, "2 Kings 15:19, 29"),
            ("Shalmaneser V", "shalmaneser", -727, -722, "2 Kings 17:3"),
            ("Sargon II", "sargon", -722, -705, "Isaiah 20:1"),
            ("Sennacherib", "sennacherib", -705, -681, "2 Kings 18:13"),
            ("Esarhaddon", "esarhaddon", -681, -669, "2 Kings 19:37"),
            ("Ashurbanipal", "asnapper", -669, -631, "Ezra 4:10, where most take \"Asnapper\" to be him"),
            ("The last kings", "nineveh", -631, -609, "Nahum 3:7"),
        ], "assyria")},
        {"label": "Babylon", "bars": _em([
            ("Merodach-baladan", "merodach-baladan", -722, -710, "Isaiah 39:1"),
            ("Nabopolassar", None, -626, -605, "not named in Scripture; father of Nebuchadnezzar"),
            ("Nebuchadnezzar II", "nebuchadnezzar", -605, -562, "2 Kings 24:1"),
            ("Evil-merodach", "evil-merodach", -562, -560, "2 Kings 25:27"),
        ], "babylon")},
        {"label": "Egypt", "bars": _em([
            ("Tirhakah", "tirhakah", -690, -664, "2 Kings 19:9"),
            ("Psamtik I", None, -664, -610, "not named in Scripture"),
            ("Neco II", "necho-ii", -610, -595, "2 Kings 23:29"),
            ("Psamtik II", None, -595, -589, "not named in Scripture"),
            ("Hophra", "hophra", -589, -570, "Jeremiah 44:30"),
        ], "egypt")},
        {"label": "Events", "marks": [
            {"y": -722, "label": "Samaria falls", "sub": "to Assyria", "ref": "2 Kings 17:5-6", "a": "samaria"},
            {"y": -701, "label": "Sennacherib at Jerusalem", "sub": "Hezekiah's 14th year", "ref": "2 Kings 18:13", "a": "sennacherib"},
            {"y": -612, "label": "Nineveh falls", "sub": "", "ref": "Nahum 3:7", "a": "nineveh"},
            {"y": -609, "label": "Josiah killed by Neco", "sub": "", "ref": "2 Kings 23:29", "a": "josiah"},
            {"y": -605, "label": "Babylon beats Egypt", "sub": "", "ref": "Jeremiah 46:2", "a": "carchemish"},
            {"y": -586, "label": "Jerusalem falls", "sub": "the temple burned", "ref": "2 Kings 25:8-10", "a": "jerusalem"},
        ]},
    ],
    "refs": ["2 Kings 15:19", "2 Kings 17:3-6", "Isaiah 20:1", "2 Kings 18:13", "Isaiah 39:1", "2 Kings 23:29", "Jeremiah 46:2"],
    "articles": ["assyria", "babylon", "egypt", "prophets", "nineveh"],
}
for _r in prophets_empires["rows"]:
    for _m in _r.get("marks", []): _m["a"] = _m["a"] if has(_m["a"]) else None

# ── 59. Book zooms: the shape a writer gave his book, drawn from its own words ──────────────────
# One file a book in scripts/diagrams/zooms/ (BLURB and ZOOM = zoom(...)); the checks and the layout rules are in
# scripts/diagrams/zoomlib.py, and scripts/diagrams/zoom-check.py checks a book alone. Loaded here in Bible order.
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "diagrams"))
import zoomlib
zoomlib.use([(b["n"], _bsb_file(b["n"]), b["a"], b["k"]) for b in SHELF_OT + SHELF_NT])
ZOOMS, ZOOM_BLURB = [], {}
for _f in zoomlib.files():
    _d, ZOOM_BLURB["zoom-" + _f] = zoomlib.load(_f)
    ZOOMS.append(_d)

# ── 62. Teaching drawings: one file each in scripts/diagrams/teaching/ (cards and other kinds) ──────────
# David 2026-12-22: "all of th eteachign drawings, and do more please" (docs/plans/article-visualizations/teaching-drawings.md).
# The quote checks and the loader are in scripts/diagrams/cardlib.py.
import cardlib
cardlib.use([(b["n"], _bsb_file(b["n"]), b["a"], b["k"]) for b in SHELF_OT + SHELF_NT])
TEACH, TEACH_BLURB, TEACH_PERIOD = [], {}, {}
for _f in cardlib.files():
    _d, TEACH_BLURB[_f], _per, _ord = cardlib.load(_f)
    TEACH.append((_per, _ord, _d))
TEACH.sort(key=lambda x: x[1])
# Diagrams written in this file with quotes in their notes get the same check against the BSB.
for _dg in (tabernacle_walk, alive_in_jesus_day):
    cardlib.check_quotes(_dg["caption"], _dg["id"])
    for _v in _dg.get("views", []): cardlib.check_quotes(_v["text"], _dg["id"])
    for _x in _dg.get("shapes", []): cardlib.check_quotes(_x.get("note"), _dg["id"] + " " + _x["k"])
for _f in chiasms["figures"]:                     # a line with no ref of its own is the verse's own words; quoted words in a line are checked at its ref
    cardlib.check_quotes(_f.get("note"), "chiasms")
    for _l in _f["lines"]:
        if "ref" not in _l: cardlib.check_quote(_l["t"], _f["ref"], "chiasms " + _f["title"])
        for _q in re.findall(r'"([^"]+)"', _l["t"]): cardlib.check_quote(_q, _l["ref"], "chiasms " + _f["title"])
for _v in chiasms["views"]: cardlib.check_quotes(_v["text"], "chiasms")

# ── 60. Every book by its shape: the zooms' rows as one line a book, books built alike side by side ───
# David chose this 2026-12-22 (option C of the book-line mockups) in place of the outline bands. Each line is built
# from the book's zoom (scripts/diagrams/zooms/), so nothing is typed twice: its parts are the zoom's rows, its dots the
# zoom's accents. The groups below are this site's sorting of the books by the kind of shape their zooms show.
SHAPE_GROUPS = [
    ("A heading or marker the book repeats", "Each section opens or closes with words the book repeats: a heading, a formula, a feast.",
     ["genesis", "leviticus", "deuteronomy", "psalms", "proverbs", "matthew", "john"]),
    ("Journeys, stage by stage", "The parts are stages of a road: out, through, in, onward.",
     ["exodus", "numbers", "joshua", "ezra", "mark", "luke", "acts"]),
    ("Judge after judge, king after king", "The story moves leader by leader, each told in much the same frame.",
     ["judges", "1kings", "2kings", "1chronicles", "2chronicles"]),
    ("A story in scenes", "One account, told scene by scene.",
     ["ruth", "1samuel", "2samuel", "nehemiah", "esther", "jonah"]),
    ("Poems built on a pattern", "Rounds of speeches, refrains, alphabets.",
     ["job", "ecclesiastes", "songofsolomon", "lamentations"]),
    ("Oracles, woes and calls to hear", "Burdens, woes and calls to hear mark the turns.",
     ["isaiah", "hosea", "joel", "amos", "obadiah", "micah", "nahum", "habakkuk", "zephaniah", "malachi"]),
    ("Dated words and visions", "Dates, or visions counted off, set the order.",
     ["jeremiah", "ezekiel", "daniel", "haggai", "zechariah", "revelation"]),
    ("Letters", "Most open with a greeting and close with a farewell, with each letter's own turns between.",
     ["romans", "1corinthians", "2corinthians", "galatians", "ephesians", "philippians", "colossians", "1thessalonians",
      "2thessalonians", "1timothy", "2timothy", "titus", "philemon", "hebrews", "james", "1peter", "2peter", "1john",
      "2john", "3john", "jude"]),
]
_ZBY = {d["id"][5:]: d for d in ZOOMS}
assert sorted(f for _, _, fs in SHAPE_GROUPS for f in fs) == sorted(_ZBY), "every book with a zoom in exactly one shape group"
def _span(r):   # a row's range, from its first block's start to its last block's end
    first, last = r["blocks"][0]["r"], r["blocks"][-1]["r"]
    end = last.split("\u2013")[-1]
    if ":" not in end: end = last.split(":")[0] + ":" + end
    return first.split("\u2013")[0] + "\u2013" + end
def _shape_line(f):
    d = _ZBY[f]
    return {"n": "Psalms" if d["book"] == "Psalm" else d["book"], "a": d["a"], "k": d["k"], "v": d["v"], "ch": d["ch"], "z": d["id"],
            "parts": [{"label": r["label"], "short": r["short"], "r": _span(r), "f": r["blocks"][0]["f"], "t": r["blocks"][-1]["t"]} for r in d["rows"]],
            "dots": [{"label": bl["label"], "ref": bl["ref"], "i": (bl["f"] + bl["t"]) / 2}
                     for r in d["rows"] for bl in r["blocks"] if bl.get("tone") == "accent"]}
book_shapes = {"id": "book-shapes", "kind": "shapes", "title": "Every book by its shape",
               "caption": "All 66 books, one line each, set beside the books built the same way. Each line is the book's own shape from "
                          "its zoom: the parts are the zoom's rows, named in the zoom's words where the name fits, and a dot marks a turning "
                          "point the zoom marks (tap it to read the verse). Every line is the same width, so the lines compare shapes, not "
                          "lengths. Tap a book's name for its article and \"zoom\" for its zoom. The groups are this site's sorting of the "
                          "books by the shape their zooms show; some books could sit in two.",
               "caption_one": "The books whose zooms show the same kind of shape as this one, one line a book. The parts are each zoom's rows; "
                              "a dot marks a turning point (tap it to read the verse); \"zoom\" opens the book's zoom.",
               "groups": [{"title": t, "sub": sub, "rows": [_shape_line(f) for f in fs]} for t, sub, fs in SHAPE_GROUPS],
               "articles": ["old-testament", "new-testament"] + sorted({d["a"] for d in ZOOMS}), "first_on": []}
ALL = (patriarchs, kings, tabernacle, herods, genealogy, passion, covenants, feasts, weeks, camp, omri, judges, levi, acts, apostles, life, david, temple, noahs_ark, tribes, exile, herods_temple, shield, canon, money, supper, baptism_v, millennium_v, saul_house, offerings, parties, commandments, plagues, lifespans, between, hasmoneans, rome, courses_ring, psalm_books, councils, garments, atonement, nehemiah_gates, nations, daniel11, daniel_kingdoms, revelation_sevens, already, ordo, synoptics, shelf, jerusalem_growth, apol_case, apol_witnesses, apol_resurrection, apol_telephone, apol_error_tree, ezekiel_temple, word_love, word_grace, word_spirit, word_holy, word_kingdom, word_covenant, word_right, word_glory, prophets_empires, book_shapes, alive_in_jesus_day) + tuple(ZOOMS) + (tabernacle_walk, measures, reformation_era, word_redeem, word_peace, word_mercy, word_light, chiasms, church_tree, cross_arcs, people_network) + tuple(t[2] for t in TEACH) + tuple(POSTERS)
# Built but waiting for a doctrine read (N - theology) before it goes live: empty this set once approved.
HELD = set()
ALL = tuple(d for d in ALL if d["id"] not in HELD)
_ttl = {d["id"]: d["title"] for d in ALL}
for _d in POSTERS:
    for _x in _d["next"]: assert _x in _ttl, f"{_d['id']}: no diagram {_x}"
    _d["next"] = [{"id": x, "title": _ttl[x]} for x in _d["next"]]
def _items(d):   # every linked person, event or part in a diagram
    if d["kind"] == "shapes":
        return [r for g in d["groups"] for r in g["rows"]]
    if d["kind"] == "zoom":
        return [{"a": d["a"]}]
    if d["kind"] == "shelf":
        return [b for sh in d["shelves"] for b in sh["books"]]
    if d["kind"] == "parallel":
        out = list(d["top"]["names"])
        for s in d["segments"]:
            for k in ("shared", "left", "right"): out += [x for x in s.get(k, []) if "n" in x]
        return out
    if d["kind"] in ("days", "chain", "wheel", "weeks", "cycle", "acts", "compare", "life", "ark", "shield", "money", "ring", "ages", "venn", "barcode"):
        return [{"a": a} for a in d.get("members", []) if has(a)]
    if d["kind"] in ("chiasm", "arcs", "network", "poster"):
        return [{"a": a} for a in d.get("members", []) if has(a)]
    if d["kind"] == "measures":
        return [r for L in d["ladders"] for r in L["rows"] if r.get("a")] + [{"a": a} for a in d.get("members", []) if has(a)]
    if d["kind"] == "cards":
        return [c for g in d["groups"] for c in g["cards"] if c.get("a")] + [{"a": a} for a in d.get("members", []) if has(a)]
    if d["kind"] == "timeline":
        return [x for r in d["rows"] for x in r.get("bars", []) + r.get("marks", [])]
    return d.get("nodes") or d.get("bars") or d.get("shapes")

# Answers pages (/answers/<slug>/) a diagram opens on: d["answers"]. Each must be a live answer, or the hub or Teachings page.
_ANSWERS = json.load(open(os.path.join(ROOT, "data", "answers", "written.json"), encoding="utf8"))["answers"]
ANSWER_TITLE = {x["slug"]: x.get("question") or x["title"] for x in _ANSWERS}
ANSWER_TITLE.update({"reasons-for-faith": "Reasons for faith", "teachings": "Teachings and movements"})
ans_idx = {}
for d in ALL:
    _bad = [a for a in d.get("answers", []) if a not in ANSWER_TITLE]
    assert not _bad, f"{d['id']}: answers pages not live: {_bad}"
    for a in d.get("answers", []):
        ans_idx.setdefault(a, []).append(d["id"])
    _bad = [c["slug"] for c in d.get("cards", []) if c.get("slug") and c["slug"] not in ANSWER_TITLE]
    assert not _bad, f"{d['id']}: cards open answers pages that are not live: {_bad}"
    _bad = [a for a in d.get("further", []) if not has(a)]
    assert not _bad, f"{d['id']}: further-reading articles missing: {_bad}"
    d["further"] = [[a, json.load(open(f"{ART}/{a}.json", encoding="utf8"))["term"]] for a in d.get("further", [])]
    if not d["further"]: del d["further"]
idx = {}
for d in ALL:
    d["articles"] = [a for a in d["articles"] if has(a)]
    for a in d["articles"]:
        ids = idx.setdefault(a, [])
        ids.insert(0, d["id"]) if a in d.get("first_on", []) else ids.append(d["id"])
    json.dump(d, open(f"{OUT}/{d['id']}.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
members = {}
for d in ALL:
    if d.get("answers"): continue          # an answers-page diagram is not folded into the Biblepedia articles it names
    for x in _items(d):
        if x.get("a") and d["id"] not in idx.get(x["a"], []) and d["id"] not in members.get(x["a"], []):
            members.setdefault(x["a"], []).append(d["id"])
# The browse page (Biblepedia > Diagrams): every diagram in story order, in three sections.
KIND_LABEL = {"tree": "Family tree", "lanes": "Reigns in lanes", "plan": "Plan", "parallel": "Two lists side by side",
              "days": "Day by day", "chain": "Chain of cards", "wheel": "Year wheel", "weeks": "Readings compared",
              "cycle": "Cycle and chart", "acts": "Rings and timeline", "compare": "Four lists compared", "life": "Phases to scale", "ark": "To scale, with the flood year",
              "timeline": "Timeline to scale", "shield": "Diagram with Scripture", "money": "Chart in days' wages", "ring": "Ring", "ages": "Two ages, overlapping", "venn": "Circles that overlap", "shelf": "Bookshelf", "barcode": "Where a word falls", "shapes": "One line a book, by shape", "zoom": "A book's own shape", "cards": "Teaching picture", "measures": "Units, step by step", "chiasm": "Mirror pattern", "arcs": "Links as arcs", "network": "People linked", "poster": "Book poster"}
KIND_BY_ID = {"twelve-tribes": "Six lists compared", "canon-shelves": "Three churches compared", "baptism-views": "Views side by side", "lords-supper-views": "Views side by side", "millennium-views": "Views side by side", "five-offerings": "Five offerings compared", "jewish-parties": "Five parties compared", "ten-commandments-numbered": "Three numberings compared", "ten-plagues": "Pattern in a table", "five-books-of-psalms": "Five books compared", "seven-councils": "Seven councils compared", "high-priest-garments": "Drawing", "day-of-atonement-route": "Route on a plan", "tabernacle-walk": "Route on a plan", "nehemiahs-gates": "Gates in a ring", "table-of-nations": "Family tree, read across", "daniel-11": "Two dynasties in lanes", "daniel-four-kingdoms": "Three visions compared", "revelation-seals-trumpets-bowls": "Three sevens compared", "order-of-salvation": "Four traditions compared", "jerusalem-growing": "Plan, not to scale", "ezekiels-temple": "Plan, after the usual reconstruction", "apol-case-at-a-glance": "Ten steps, in order", "apol-resurrection-matrix": "Seven explanations compared", "apol-telephone-game": "Lines of copying, a schematic", "apol-family-tree-of-error": "Eight teachings, grouped"}
# Browse order (Biblepedia > Diagrams, "By subject"): section, then period, then story order. Every diagram sits in
# exactly one period. "Book by book" holds each book's zoom and poster: the "By book" door opens /biblepedia/books/<book>/
# for those, so the subject list leaves them out (search, the book filter and old ?d= links still find them).
PERIODS = [
    ("The Bible story", "Beginnings", ["lifespans-adam-to-abraham", "noahs-ark", "table-of-nations"]),
    ("The Bible story", "Patriarchs and the Exodus", ["patriarchs", "twelve-tribes", "ten-plagues", "ten-commandments-numbered", "camp-of-israel"]),
    ("The Bible story", "Tabernacle and worship", ["tabernacle", "tabernacle-walk", "high-priest-garments", "day-of-atonement-route", "five-offerings", "levi-and-the-priests",
                                                   "priestly-courses", "feasts"]),
    ("The Bible story", "Judges and kings", ["judges", "house-of-saul", "house-of-david", "jerusalem-growing", "five-books-of-psalms", "solomons-temple", "kings-and-prophets",
                                             "prophets-and-empires", "house-of-omri"]),
    ("The Bible story", "Exile and return", ["exile", "ezekiels-temple", "daniel-four-kingdoms", "daniel-11", "nehemiahs-gates"]),
    ("The Bible story", "Between the Testaments", ["between-the-testaments", "hasmoneans"]),
    ("The Bible story", "Jesus' life", ["synoptic-gospels-shared", "genealogy-of-jesus", "life-of-christ", "passion-week"]),
    ("The Bible story", "The world of the New Testament", ["herods", "judea-under-rome", "alive-in-jesus-day", "herods-temple", "jewish-parties", "money-in-wages", "weights-and-measures"]),
    ("The Bible story", "The apostles and the church", ["twelve-apostles", "acts-and-letters", "seven-councils", "church-family-tree", "reformation-era"]),
    ("Teaching", "The gospel", []),
    ("Teaching", "Doctrine and the church", ["shield-of-the-trinity", "baptism-views", "lords-supper-views", "order-of-salvation"]),
    ("Teaching", "The Christian life", []),
    ("Teaching", "Reasons for faith", ["apol-case-at-a-glance", "apol-witnesses-timeline", "apol-resurrection-matrix", "apol-telephone-game", "apol-family-tree-of-error"]),
    ("Teaching", "Prophecy and last things", ["seventy-weeks", "already-not-yet", "revelation-seals-trumpets-bowls", "millennium-views"]),
    ("Words and passages", "Key words", ["word-love", "word-grace-and-faith", "word-spirit", "word-holy", "word-kingdom",
                                         "word-covenant", "word-righteousness", "word-glory", "word-redeem", "word-peace", "word-mercy", "word-light"]),
    ("Words and passages", "Chiasms and passages drawn", ["chiasms"]),
    ("Words and passages", "The Bible as a whole", ["covenants", "canon-bookshelf", "canon-shelves", "book-shapes", "cross-reference-arcs", "people-network"]),
    ("Book by book", "Each book's shape", [d["id"] for d in ZOOMS]),
    ("Book by book", "Each book in the whole Bible", [d["id"] for d in POSTERS]),
]
BOOK_SECTION = "Book by book"
for _per, _ord, _d in TEACH:
    _hit = [p for p in PERIODS if p[1] == _per]
    assert _hit, f"{_d['id']}: no browse period {_per!r}"
    _hit[0][2].append(_d["id"])
PERIODS = [(_s, _p, [i for i in _ids if i not in HELD]) for _s, _p, _ids in PERIODS]
SECTIONS = []
for _sec, _per, _ids in PERIODS:
    if not SECTIONS or SECTIONS[-1][0] != _sec: SECTIONS.append((_sec, []))
    SECTIONS[-1][1].extend(_ids)
PERIOD_OF = {i: per for _, per, ids in PERIODS for i in ids}
# The browse page's type filter: each renderer kind falls in one of six families (FAMILY_BY_ID for the ones that differ).
FAMILY = {"tree": "tree", "network": "tree",
          "timeline": "time", "lanes": "time", "life": "time", "days": "time", "acts": "time", "weeks": "time", "ages": "time", "wheel": "time", "cycle": "time",
          "plan": "place", "ark": "place",
          "compare": "compare", "parallel": "compare", "venn": "compare", "chain": "compare", "barcode": "compare", "ring": "compare",
          "money": "compare", "measures": "compare", "chiasm": "compare", "arcs": "compare",
          "cards": "teach", "shield": "teach",
          "zoom": "book", "poster": "book", "shapes": "book", "shelf": "book"}
FAMILY_BY_ID = {"nehemiahs-gates": "place", "apol-telephone-game": "teach", "apol-family-tree-of-error": "teach"}
# Bible books a diagram reads, from its refs, in canonical order (the bookshelf's names).
BOOK_NAMES = [b["n"] for b in SHELF_OT + SHELF_NT]
_BOOK_ALIAS = {"Psalm": "Psalms", "Song of Solomon": "Song of Songs"}
def _books(d):
    found = set()
    for r in d.get("refs", []):
        for part in r.split(";"):
            part = part.strip()
            for name in sorted(BOOK_NAMES + list(_BOOK_ALIAS), key=len, reverse=True):
                if part == name or part.startswith(name + " "):
                    found.add(_BOOK_ALIAS.get(name, name)); break
    found.update(BOOKS_EXTRA.get(d["id"], []))
    return [b for b in BOOK_NAMES if b in found]
BOOKS_EXTRA = {"kings-and-prophets": ["1 Kings", "2 Kings", "2 Chronicles"]}   # diagrams with no refs of their own
_byid = {d["id"]: d for d in ALL}
assert sorted(i for _, ids in SECTIONS for i in ids) == sorted(_byid), "every diagram belongs in exactly one browse section"
BLURB = {
    "book-shapes": "All 66 books, one line each, grouped with the books built the same way: each line is the book's zoom in small.",
    "prophets-and-empires": "The prophets and the kings of Israel and Judah beside the kings of Assyria, Babylon and Egypt, 800 to 560 BC, to scale.",
    "word-love": "Every verse that holds chesed, ahab, agape or agapao, marked along the 66 books laid end to end.",
    "word-grace-and-faith": "Every verse that holds the Hebrew and Greek words for grace and faith, marked along the whole Bible.",
    "word-spirit": "Every verse with ruach or pneuma, marked along the whole Bible, from Genesis 1:2 to Revelation 22:17.",
    "word-holy": "Every verse with qodesh, qadosh or hagios, marked along the whole Bible.",
    "word-kingdom": "Every verse with the Hebrew, Aramaic and Greek words for kingdom, marked along the whole Bible.",
    "word-covenant": "Every verse with berith or diatheke, marked along the whole Bible.",
    "word-righteousness": "Every verse with tsedaqah, tsedeq or dikaiosune, marked along the whole Bible.",
    "word-glory": "Every verse with kavod or doxa, marked along the whole Bible.",
    "patriarchs": "Abraham's family from Terah to Jacob's twelve sons, with their wives and the nations that came from them.",
    "camp-of-israel": "How the twelve tribes camped around the tabernacle, each drawn to its numbers, with the Levite clans and the order of march.",
    "tabernacle": "The court, the holy place and the Most Holy Place to scale, with every piece of furniture and what it was for.",
    "levi-and-the-priests": "Levi's family through Aaron to Zadok and Abiathar, and every high priest Scripture names, to Christ.",
    "judges": "The cycle of sin, oppression, crying out and rescue that the book repeats, and a chart of every judge's years.",
    "kings-and-prophets": "Every king of Israel and Judah in two lanes, year by year, with the prophets who spoke to them.",
    "house-of-omri": "Omri's house and how it married into David's, with the two Jehorams and the two Ahaziahs.",
    "feasts": "The months of Israel's year on a wheel, with the farming seasons and the feasts the Law appointed.",
    "genealogy-of-jesus": "Matthew's and Luke's genealogies of Jesus side by side, and the classic explanations of why they differ.",
    "herods": "The Herods who appear in the New Testament, their family, and who ruled which land after Herod the Great.",
    "passion-week": "The last week of Jesus' life, from the entry into Jerusalem to the resurrection, from all four Gospels in one order.",
    "twelve-apostles": "The four lists of the Twelve side by side, in their three groups of four, with each apostle's other names.",
    "acts-and-letters": "Acts from Jerusalem to Rome on a timeline, with each of Paul's letters set where he wrote it.",
    "covenants": "God's covenants from Adam to the new covenant, each with its promise, its sign and its fulfilment in Christ.",
    "noahs-ark": "Noah's ark beside ships and a football field to scale, its three decks, the space inside, and the flood year by Genesis's dates.",
    "house-of-david": "David's family from Boaz and Ruth: Jesse's sons, David's wives and sons, Saul's house joined to it, and the line to Zerubbabel.",
    "solomons-temple": "Solomon's temple from above and from the side, to scale, with the pillars, the Sea, the altar and everything inside.",
    "life-of-christ": "Jesus' life in eight parts, measured by the feasts John names, with which Gospels tell each part.",
    "twelve-tribes": "Jacob's sons and the tribes in six lists from Genesis to Revelation, grouped by their mothers, and why the lists differ.",
    "exile": "The three deportations to Babylon and the three returns, to scale, with the kings, the prophets and two counts of the seventy years.",
    "herods-temple": "The temple of Jesus' day from above: the courts as rings of access, the altar, the sanctuary, and where the Gospel scenes happened.",
    "shield-of-the-trinity": "The old Shield of the Trinity, with a verse for each line, and why the usual analogies fall short.",
    "apol-case-at-a-glance": "The ten questions of the Reasons for faith hub in order, each with the one answer to open first.",
    "apol-witnesses-timeline": "Paul's letters, the four Gospels, Josephus, Pliny, Papias and Irenaeus on one scale, AD 20 to 180, with the dates as the pages give them.",
    "apol-family-tree-of-error": "Eight teachings the early church answered, grouped by what each touches: God, Christ, Scripture, salvation, the end.",
    "apol-resurrection-matrix": "Six other explanations of Easter and the Christian one, set against what each has to explain, in the words of the pages.",
    "apol-telephone-game": "A whisper passes down one line and cannot be checked; the Bible was copied in many places at once, and the lines can be set side by side.",
    "ezekiels-temple": "The temple Ezekiel saw in exile, measured gate by gate: the 500-cubit square, its courts and gates, the house, and the river from the threshold.",
    "jerusalem-growing": "How the city grew: David's town on the eastern ridge, Solomon's temple, Hezekiah's western hill, Nehemiah's wall and the walls of Jesus' day.",
    "canon-bookshelf": "All 66 books on a shelf, coloured by kind (law, history, wisdom, prophets, gospels, letters), each spine as tall as the book is long.",
    "canon-shelves": "The books each church receives as Scripture, the Protestant, Catholic and Orthodox Old Testaments side by side, and why they differ.",
    "word-redeem": "Every verse with the Bible's words for redeem and ransom, Hebrew ga'al and padah and Greek lutroo and its kin, book by book.",
    "word-peace": "Every verse with shalom or eirene, the Bible's words for peace, book by book.",
    "word-mercy": "Every verse with the Bible's words for mercy and compassion, racham, chanan, eleos, book by book; chesed is on the chart for love.",
    "word-light": "Every verse with or or phos, the Bible's words for light, from Genesis 1 to Revelation 22.",
    "church-family-tree": "Where the main Christian traditions came from and when each parted from the others, from the apostles to Pentecostals; descent, not judgement.",
    "cross-reference-arcs": "The strongest 5,000 links between chapters as arcs over the books laid end to end; pick a book to see where its cross-references run.",
    "people-network": "Pick a person and see who shares the most verses with them, from Nave's Topical Bible; tap a name to move them to the middle.",
    "chiasms": "Passages that mirror themselves, A B C then C B A: two plain in the text, three scholars' proposals with who made them.",
    "weights-and-measures": "The Bible's measures of length, grain, oil and distance as ladders, each unit cut into the next, marking which steps Scripture itself gives.",
    "reformation-era": "Three centuries around the Reformation to scale: Wycliffe to Westminster, the Bibles printed, and the councils and confessions, dates only.",
    "money-in-wages": "Every coin and sum in the New Testament measured in days' wages, from the widow's mite to ten thousand talents, and the Old Testament weights.",
    "baptism-views": "Who is baptized, how, and what baptism does, as Catholic, Orthodox, Lutheran, Reformed and Baptist churches teach.",
    "lords-supper-views": "How Christ is present in the Lord's Supper, from transubstantiation to the memorial view, and what all hold together.",
    "millennium-views": "The four historic readings of the thousand years in Revelation 20, side by side, with what all agree on.",
    "house-of-saul": "Saul's family from Abiel to Mica: the sons who fell at Gilboa, Ish-bosheth's short reign, Michal and Merab, Rizpah's sons and Mephibosheth.",
    "five-offerings": "The burnt, grain, peace, sin and guilt offerings side by side: what was brought, what was burned, who ate the rest, and what each was for.",
    "jewish-parties": "Pharisees, Sadducees, Essenes, Zealots and Herodians compared: the resurrection, angels, tradition, Rome, and where they meet Jesus.",
    "ten-commandments-numbered": "The Ten Commandments in the Jewish, Orthodox and Reformed, and Catholic and Lutheran numberings, and why they differ.",
    "ten-plagues": "The ten plagues in their three rounds of three: the warnings, the magicians, Goshen spared, and Pharaoh's answers.",
    "lifespans-adam-to-abraham": "Every man of Genesis 5 and 11 to scale, from Adam to Isaac: who lived alongside whom, and the flood year.",
    "between-the-testaments": "Malachi to Christ to scale: Persia, the Greek kings, the Hasmoneans and Rome, with the Septuagint, Antiochus and Herod's temple.",
    "hasmoneans": "The Maccabees' family from Mattathias to Mariamne, the last princess of the line, who married Herod the Great.",
    "alive-in-jesus-day": "Rulers, priests, Jesus' family, the apostles and the writers of the time as lifespans to scale: who lived alongside whom.",
    "tabernacle-walk": "Eight stops from the gate to the ark, each with what the New Testament itself says of it, and which links are teachers' additions.",
    "judea-under-rome": "The emperors, the Herods and the Roman governors of Judea in lanes, from Herod the Great to the fall of the temple in AD 70.",
    "priestly-courses": "David's twenty-four courses of priests in the order the lots fell, with Abijah's, the course Zechariah served in.",
    "five-books-of-psalms": "The Psalter's five books side by side: their psalms, authors, the names of God they prefer, and the doxology that ends each.",
    "synoptic-gospels-shared": "Matthew, Mark and Luke in three circles: what all three tell, what two share, and what is each one's own, with examples.",
    "order-of-salvation": "The ordo salutis step by step in the Reformed, Lutheran, Wesleyan and Catholic traditions, and where they differ most.",
    "already-not-yet": "The two ages overlapping between Christ's first and second comings, and eight things that are ours now with what is still to come.",
    "revelation-seals-trumpets-bowls": "The seven seals, trumpets and bowls side by side, with the parallels between them and the two main ways of ordering them.",
    "daniel-four-kingdoms": "Nebuchadnezzar's statue, Daniel's four beasts, the ram and the goat side by side, with the two main ways the four kingdoms are named.",
    "daniel-11": "The kings of the South and the North in Daniel 11, the Ptolemies and the Seleucids, with the years each verse describes and three readings of verses 36 to 45.",
    "table-of-nations": "The seventy names of Genesis 10 from Noah's three sons, read across, with the peoples and lands each is usually linked with.",
    "high-priest-garments": "Aaron's garments from the front, each part with its verse, and the twelve stones of the breastpiece drawn larger.",
    "day-of-atonement-route": "Leviticus 16 in fourteen numbered steps, traced on the tabernacle from the laver to the Most Holy Place and out to the wilderness.",
    "nehemiahs-gates": "The ten gates of Nehemiah 3 in order round Jerusalem's wall, and who built each stretch.",
    "seven-councils": "The seven ecumenical councils from Nicaea to Nicaea II: the error each answered, what it confessed, and which churches receive it.",
    "seventy-weeks": "Daniel's seventy weeks (Daniel 9:24-27), with four historic readings side by side.",
}
BLURB.update(ZOOM_BLURB)
BLURB.update(TEACH_BLURB)
BLURB.update({d["id"]: f"{d['book']}: where it points across the Bible, its people, two words that mark it, and its place in the story." for d in POSTERS})
assert sorted(k for k in BLURB if k not in HELD) == sorted(_byid), "every diagram needs a browse blurb"
# The browse page shows a thumbnail when both pictures exist (node scripts/diagrams/thumbs.mjs makes them).
def _thumb(i): return all(os.path.exists(f"{OUT}/thumbs/{i}{s}.webp") for s in ("", "-dark"))
catalog = [{"section": sec, "period": PERIOD_OF[i], "id": i, "title": _byid[i]["title"], "kind": KIND_BY_ID.get(i) or KIND_LABEL[_byid[i]["kind"]],
            "family": FAMILY_BY_ID.get(i) or FAMILY[_byid[i]["kind"]], "books": _books(_byid[i]),
            **({"answers": [[a, ANSWER_TITLE[a]] for a in _byid[i]["answers"]]} if _byid[i].get("answers") else {}),
            **({"thumb": True} if _thumb(i) else {}),
            "blurb": BLURB[i], "articles": _byid[i]["articles"]} for sec, ids in SECTIONS for i in ids]
# The "By book" door: each book's page id (/biblepedia/books/<id>/), its name as the catalog writes it, its testament,
# and how many other drawings read it (the book page lists those under "More drawings").
_bk_json = json.load(open("data/bible/books.json", encoding="utf8"))
assert len(_bk_json) == len(BOOK_NAMES) == 66
book_doors = []
for _bj, _bn in zip(_bk_json, BOOK_NAMES):
    assert f"zoom-{_bj['id']}" in _byid and f"poster-{_bj['id']}" in _byid, _bj["id"]
    book_doors.append({"id": _bj["id"], "name": _bn, "t": _bj["testament"], "zoom": f"zoom-{_bj['id']}",
                       "n": sum(_bn in c["books"] for c in catalog if c["section"] != BOOK_SECTION)})
json.dump({"_doc": "articles: article id -> diagram ids drawn open after the intro; members: articles that appear in a diagram, "
                   "shown folded with that member marked (assets/js/biblepedia-diagrams.js). Data written by hand from the Bible text; "
                   "see docs/plans/article-visualizations.md.",
           "articles": idx, "members": members, "answers": ans_idx, "catalog": catalog,
           "bookSection": BOOK_SECTION, "books": book_doors}, open(f"{OUT}/index.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
missing = [(d["id"], x.get("k") or x.get("label") or x.get("n")) for d in ALL if not d.get("answers") and d["kind"] not in ("days", "chain", "wheel", "weeks", "cycle", "acts", "compare", "life", "ark", "shield", "money", "timeline", "ages", "venn", "barcode", "cards", "measures", "chiasm", "arcs", "network", "poster") for x in _items(d) if not x.get("a")]
print("no article:", missing)
print(len(idx), "articles;", len(members), "members")

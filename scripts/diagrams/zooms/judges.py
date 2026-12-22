# Judges: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py judges
BLURB = "Judges' own shape: an opening told twice, twelve judges (rest after five, none after Gideon), the main rounds begun with \"did evil in the sight of the LORD\", and an ending framed by \"no king in Israel\"."
ZOOM = zoom("judges", "Judges", "judges-book-of", "history", "Judges: the shape of the book",
    "The shape the writer gave Judges, drawn from its own repeated words. An opening told twice; twelve judges, the main rounds each begun with "
    "\"did evil in the sight of the LORD\", in two rows: five after whom \"the land had rest\", then, after Abimelech, seven of whom "
    "the book says only that they \"judged Israel\"; and an ending framed by \"no king in Israel\". Boxes are to scale in verses within their row "
    "(a box too short for its name is widened), and the strip at the foot is the whole book, to scale. Paler boxes are the short notices "
    "of the minor judges; the dashed box is Abimelech, who made himself king and was never called a judge. Tap a box to read it. "
    "The phrases are the Berean Standard Bible's.",
    [{"label": "An opening told twice", "short": "Opening", "quote": "\"After the death of Joshua\" (1:1); his death told again (2:8)", "end": "3:6",
      "blocks": [("The tribes go up", "1:1", "After the death of Joshua"), ("At Bochim", "2:1", "Bochim"),
                 ("Joshua dies", "2:6", "dismissed the people"), ("The pattern", "2:11", "did evil in the sight of the LORD"),
                 ("Nations left to test", "3:1", "These are the nations")],
      "brackets": [("Tribe after tribe does not \"drive out\" the Canaanites", 0, 0, "1:19 1:21 1:27 1:29 1:30 1:31 1:33", "drive out")]},
     {"label": "Five judges, and rest", "short": "Rest", "quote": "\"did evil in the sight of the LORD\" (3:7, 3:12, 4:1, 6:1)", "end": "8:35",
      "blocks": [("Othniel", "3:7", "did evil in the sight of the LORD"), ("Ehud", "3:12", "did evil in the sight of the LORD"),
                 ("Shamgar", "3:31", "Shamgar", "near"), ("Deborah", "4:1", "did evil in the sight of the LORD"),
                 ("Gideon", "6:1", "did evil in the sight of the LORD")],
      "brackets": [("\"The land had rest\"", 0, 4, "3:11 3:30 5:31 8:28", "the land had rest")]},
     {"label": "Seven judges, no rest", "short": "No rest", "quote": "\"did evil in the sight of the LORD\" (10:6, 13:1)", "end": "16:31",
      "blocks": [("Abimelech", "9:1", "Abimelech", "story"),
                 ("Tola", "10:1", "Tola", "near"), ("Jair", "10:3", "Jair", "near"),
                 ("Jephthah", "10:6", "did evil in the sight of the LORD"), ("Ibzan", "12:8", "Ibzan", "near"),
                 ("Elon", "12:11", "Elon", "near"), ("Abdon", "12:13", "Abdon", "near"),
                 ("Samson", "13:1", "did evil in the sight of the LORD", "accent")],
      "brackets": [("No more \"the land had rest\": now only \"judged Israel\"", 1, 7, "10:2 10:3 12:7 12:9 12:11 12:14 15:20 16:31", "judged Israel")]},
     {"label": "No king in Israel", "short": "No king", "quote": "\"Everyone did what was right in his own eyes\" (17:6, 21:25)", "end": "21:25",
      "blocks": [("Micah's idol", "17:1", "Micah"), ("The Danites", "18:1", "no king in Israel"),
                 ("The Levite's concubine", "19:1", "no king in Israel", "accent"), ("War on Benjamin", "20:1", "Mizpah"),
                 ("Wives for Benjamin", "21:1", "Benjamite")],
      "brackets": [("\"In those days there was no king in Israel\"", 0, 4, "17:6 18:1 19:1 21:25", "no king in Israel")]}],
    articles=["judges-book-of", "judges"], refs=["Judges 2:11", "Judges 3:7", "Judges 17:6", "Judges 21:25"])

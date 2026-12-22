# Proverbs: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py proverbs
BLURB = "Proverbs' own shape: the father's addresses and Wisdom's call, then collections under their own headings, ending with Agur, Lemuel and the wife of noble character."
ZOOM = zoom("proverbs", "Proverbs", "proverbs", "wisdom", "Proverbs: the shape of the book",
    "The shape of Proverbs, drawn from its own headings. Chapters 1 to 9 are a father's teaching: the father says \"my son\" or \"my sons\" in "
    "19 verses there (first in 1:8), and Wisdom calls aloud (1:20; 8:1). Then come collections, each under its own "
    "heading: \"The proverbs of Solomon\" (10:1), \"the words of the wise\" (22:17), \"These also are sayings of the wise\" (24:23), "
    "\"additional proverbs of Solomon, which were copied by the men of Hezekiah\" (25:1), \"the words of Agur\" (30:1) and "
    "\"the words of King Lemuel\" (31:1). \"The fear of the LORD is the beginning\" stands at the start of the book (1:7) and again "
    "at the end of the teaching in chapters 1 to 9 (9:10). The last poem, the wife of noble character (31:10-31), is an "
    "acrostic in the Hebrew. Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip "
    "at the foot is the whole book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "A father's teaching", "short": "Teaching", "quote": "\"Listen, my son, to your father's instruction\" (1:8)", "end": "9:18",
      "blocks": [("Heading", "1:1", "proverbs of Solomon", "accent"), ("My son", "1:8", "my son"), ("Wisdom calls", "1:20", "Wisdom calls"),
                 ("My son", "2:1", "My son"), ("My sons", "4:1", "my sons"), ("My son", "5:1", "My son"), ("My son", "7:1", "My son"),
                 ("Wisdom speaks", "8:1", "Wisdom"), ("Two houses", "9:1", "built her house")],
      "brackets": [("\"The fear of the LORD is the beginning\"", 0, 8, "1:7 9:10", "fear of the LORD")]},
     {"label": "The proverbs of Solomon", "short": "Solomon", "quote": "\"The proverbs of Solomon\" (10:1)", "end": "22:16",
      "blocks": [("Proverbs of Solomon", "10:1", "The proverbs of Solomon")],
      "brackets": [("\"the fear of the LORD\"", 0, 0, "10:27 14:27 15:33 19:23", "fear of the LORD")]},
     {"label": "Words of the wise", "short": "The wise", "quote": "\"Incline your ear and hear the words of the wise\" (22:17)", "end": "24:34",
      "blocks": [("Words of the wise", "22:17", "words of the wise"), ("More sayings", "24:23", "These also are sayings of the wise"),
                 ("A slacker's field", "24:30", "field of a slacker", "story")]},
     {"label": "Copied by Hezekiah's men", "short": "Hezekiah", "quote": "\"additional proverbs of Solomon, which were copied by the men of Hezekiah\" (25:1)", "end": "29:27",
      "blocks": [("More of Solomon", "25:1", "men of Hezekiah")]},
     {"label": "Agur, Lemuel, the wife", "short": "Agur", "quote": "\"These are the words of Agur son of Jakeh\" (30:1)", "end": "31:31",
      "blocks": [("Agur", "30:1", "words of Agur"), ("King Lemuel", "31:1", "words of King Lemuel"),
                 ("Noble wife", "31:10", "wife of noble character", "hope")],
      "brackets": [("\"three things ... four\"", 0, 0, "30:15 30:18 30:29", "four"),
                   ("an alphabet poem in the Hebrew: a line for each letter", 2, 2, None, None)]}],
    articles=["proverbs"], refs=["Proverbs 1:7", "Proverbs 1:20", "Proverbs 25:1", "Proverbs 31:10"])

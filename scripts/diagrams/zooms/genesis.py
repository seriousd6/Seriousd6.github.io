# Genesis: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py genesis
BLURB = "Genesis's own shape: the seven days, then eleven headings, \"This is the account of\", each following one father's family."
ZOOM = zoom("genesis", "Genesis", "genesis", "law", "Genesis: the shape of the book",
    "The shape Genesis gives itself. First the seven days, each of the six closed by \"And there was evening, and there was morning\". "
    "Then eleven headings carry the book: ten times \"This is the account of\" and once \"This is the book of the generations of Adam\" "
    "(5:1), each a new section named for the father whose family it follows; so Abraham's story comes under Terah, Jacob's under Isaac, "
    "and Joseph's under Jacob. The paler boxes are the side lines (Noah's sons, Ishmael and Esau), each told briefly before the "
    "chosen line goes on. Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the "
    "foot is the whole book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's. Christians read the days in different ways; the drawing "
    "shows only how the text is laid out.",
    [{"label": "The seven days", "short": "Days", "quote": "\"And there was evening, and there was morning\" (1:5, 1:8, 1:13, 1:19, 1:23, 1:31)", "end": "2:3",
      "blocks": [("In the beginning", "1:1", "In the beginning"), ("Day 1", "1:3", "Let there be light"), ("Day 2", "1:6", "expanse"), ("Day 3", "1:9", "dry land"), ("Day 4", "1:14", "lights"),
                 ("Day 5", "1:20", "living creatures"), ("Day 6", "1:24", "living creatures"), ("Day 7", "2:1", "completed", "hope")],
      "brackets": [("\"And God saw that it was good\"", 3, 6, "1:10 1:12 1:18 1:21 1:25", "it was good")]},
     {"label": "Before Abraham", "short": "Before Abraham", "quote": "\"This is the account of\" (2:4, 6:9, 10:1, 11:10); \"This is the book of the generations of Adam\" (5:1)", "end": "11:26",
      "blocks": [("The heavens and the earth", "2:4", "account of the heavens and the earth"), ("Adam", "5:1", "generations of Adam"),
                 ("Noah", "6:9", "account of Noah"), ("Noah's sons", "10:1", "account of Noah", "near"), ("Shem", "11:10", "account of Shem")]},
     {"label": "The fathers", "short": "The fathers", "quote": "\"This is the account of\" (11:27, 25:12, 25:19, 36:1, 36:9, 37:2)", "end": "50:26",
      "blocks": [("Terah: Abraham", "11:27", "account of Terah"), ("Ishmael", "25:12", "account of Abraham's son Ishmael", "near"),
                 ("Isaac: Jacob", "25:19", "account of Abraham's son Isaac"), ("Esau", "36:1", "account of Esau", "near"),
                 ("Esau", "36:9", "account of Esau", "near"), ("Jacob: Joseph", "37:2", "account of Jacob", "accent")],
      "brackets": [("\"God intended for good\"", 5, 5, "50:20", "God intended for good")]}],
    articles=["genesis"], refs=["Genesis 1:1", "Genesis 2:4", "Genesis 11:27", "Genesis 37:2"])

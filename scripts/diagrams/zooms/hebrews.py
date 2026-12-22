# Hebrews: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py hebrews
BLURB = "Hebrews' own shape: the Son above angels and Moses, a great high priest and \"better\", \"let us\", and \"By faith\"."
ZOOM = zoom("hebrews", "Hebrews", "hebrews-epistle-to", "general", "Hebrews: the shape of the book",
    "The shape of Hebrews, drawn from its own repeated words. The letter names no writer. It opens with God speaking \"by His Son\" (1:2) and sets the Son beside the angels, "
    "then Moses, then the priests. The word \"better\" stands in 11 verses (from 6:9 to 12:24), among them \"a better covenant\" (7:22). "
    "\"Today, if you hear His voice\" is said three times (3:7; 3:15; 4:7). \"let us\" stands in 14 verses, from 4:1 to 13:15, and "
    "\"Therefore, since we have a great high priest\" (4:14) is answered by \"since we have a great priest over the house of God\" (10:21). "
    "\"By faith\" begins 18 verses of chapter 11 (first 11:3, last 11:31), and chapter 12 turns to the race and to Mount Zion. "
    "Christians read the warning passages of Hebrews in different ways; the drawing shows only how the letter is laid out. "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. "
    "Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "The Son above angels", "short": "The Son", "quote": "\"He has spoken to us by His Son\" (1:2)", "end": "2:18",
      "blocks": [("God spoke", "1:1", "God spoke to our fathers"), ("Above angels", "1:5", "to which of the angels"), ("Do not drift", "2:1", "do not drift away"),
                 ("Made like us", "2:5", "not to angels"), ("Faithful priest", "2:17", "faithful high priest", "accent")]},
     {"label": "Moses and the rest", "short": "Moses", "quote": "\"Today, if you hear His voice\" (3:7, 3:15, 4:7)", "end": "4:13",
      "blocks": [("Jesus and Moses", "3:1", "set your focus on Jesus"), ("Today", "3:7", "Today, if you hear His voice"), ("Unbelief", "3:12", "heart of unbelief"),
                 ("His rest", "4:1", "promise of entering His rest")],
      "brackets": [("\"Today, if you hear His voice\"", 1, 3, "3:7 3:15 4:7", "if you hear His voice")]},
     {"label": "A great high priest", "short": "High priest", "quote": "\"a better covenant\" (7:22); \"once for all\" (7:27, 9:12, 10:10)", "end": "10:18",
      "blocks": [("High priest", "4:14", "great high priest who has passed", "accent"), ("Dull, then hope", "5:11", "dull of hearing"),
                 ("Melchizedek", "7:1", "Melchizedek was king of Salem"), ("Covenants", "8:1", "We do have such a high priest"),
                 ("Christ", "9:11", "Christ came as high priest"), ("A shadow", "10:1", "only a shadow")],
      "brackets": [("\"better\"", 2, 4, "7:19 7:22 8:6 9:23", "better")]},
     {"label": "Let us draw near", "short": "Let us", "quote": "\"let us draw near\" (10:22); \"Do not throw away your confidence\" (10:35)", "end": "10:39",
      "blocks": [("Draw near", "10:19", "enter the Most Holy Place"), ("Hold fast", "10:23", "Let us hold resolutely"), ("If we go on sinning", "10:26", "go on sinning"),
                 ("Remember", "10:32", "Remember the early days"), ("Confidence", "10:35", "throw away your confidence")]},
     {"label": "By faith", "short": "By faith", "quote": "\"By faith\" (11:3, 11:30)", "end": "11:40",
      "blocks": [("Faith", "11:1", "Now faith is"), ("Abel", "11:4", "By faith Abel"), ("Noah", "11:7", "By faith Noah"), ("Abraham", "11:8", "By faith Abraham"),
                 ("Isaac to Joseph", "11:20", "By faith Isaac"), ("Moses", "11:23", "By faith Moses"), ("Jericho", "11:30", "walls of Jericho"), ("Not yet received", "11:39", "did not receive what was promised")],
      "brackets": [("\"By faith\"", 0, 6, "11:3 11:4 11:7 11:8 11:20 11:23 11:30", "By faith")]},
     {"label": "Run, and do not refuse", "short": "Run", "quote": "\"let us run with endurance the race set out for us\" (12:1)", "end": "13:25",
      "blocks": [("The race", "12:1", "let us run with endurance", "accent"), ("Discipline", "12:5", "discipline of the Lord"), ("Peace", "12:14", "Pursue peace"),
                 ("Zion", "12:18", "mountain that can be touched"), ("Do not refuse", "12:25", "do not refuse Him"), ("Kingdom", "12:28", "unshakable kingdom"),
                 ("Love", "13:1", "brotherly love"), ("Blessing", "13:20", "God of peace", "hope")],
      "brackets": [("\"let us\"", 0, 6, "12:1 12:2 12:28 13:13 13:15", "et us")]}],
    articles=["hebrews-epistle-to"], refs=["Hebrews 1:2", "Hebrews 4:14", "Hebrews 11:1", "Hebrews 12:1"])

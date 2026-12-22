# Jude: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py jude
BLURB = "Jude's own shape: contend for the faith, three examples, \"These men\" three times, and \"But you, beloved\" twice, ending in a doxology."
ZOOM = zoom("jude", "Jude", "jude-epistle-of", "general", "Jude: the shape of the book",
    "The shape Jude gave his letter, drawn from its own repeated words. He names himself in 1:1 and calls his readers \"Beloved\" in "
    "1:3. Three times the letter says \"These men\" of those who crept in (1:10; 1:12; 1:16). Between the warnings come the examples he reminds them of: the "
    "people brought out of Egypt, the angels and Sodom and Gomorrah (1:5; 1:6; 1:7), and later Cain, Balaam and Korah (1:11) and "
    "Enoch's prophecy (1:14). Twice he turns with \"But you, beloved\" (1:17; 1:20), and the letter ends in a doxology (1:24). Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. Tap a box to read it; the phrases are the Berean "
    "Standard Bible's.",
    [{"label": "Contend for the faith", "short": "Faith", "quote": "\"contend earnestly for the faith\" (1:3)", "end": "1:4",
      "blocks": [("Greeting", "1:1", "a servant of Jesus Christ"), ("Beloved", "1:3", "Beloved, although"),
                 ("Men crept in", "1:4", "certain men have crept in", "accent")]},
     {"label": "Three examples", "short": "Examples", "quote": "\"I want to remind you\" (1:5)", "end": "1:9",
      "blocks": [("Egypt", "1:5", "I want to remind you"), ("Angels", "1:6", "the angels who did not stay"), ("Sodom", "1:7", "Sodom and Gomorrah"),
                 ("Dreamers", "1:8", "these dreamers"), ("Michael", "1:9", "archangel Michael")]},
     {"label": "\"These men\" and Enoch", "short": "These men", "quote": "\"These men\" (1:10, 1:12, 1:16)", "end": "1:16",
      "blocks": [("These men", "1:10", "These men, however"), ("Woe", "1:11", "Woe to them"), ("These men", "1:12", "These men are hidden reefs"),
                 ("Waves", "1:13", "wild waves"), ("Enoch", "1:14", "Enoch, the seventh from Adam"), ("These men", "1:16", "These men are discontented grumblers")],
      "brackets": [("\"These men\"", 0, 5, "1:10 1:12 1:16", "These men")]},
     {"see": [("2 Peter gives the same warning", "2peter", "2 Peter", "3:3", "scoffers will come")],
     "label": "But you, beloved", "short": "Beloved", "quote": "\"But you, beloved\" (1:17, 1:20)", "end": "1:25",
      "blocks": [("Remember", "1:17", "But you, beloved, remember"), ("Scoffers", "1:18", "scoffers"), ("Build yourselves up", "1:20", "But you, beloved, by building", "accent"),
                 ("Have mercy", "1:22", "have mercy on those who doubt"), ("Doxology", "1:24", "able to keep you from stumbling", "hope")],
      "brackets": [("\"But you, beloved\"", 0, 2, "1:17 1:20", "But you, beloved")]}],
    articles=["jude-epistle-of"], refs=["Jude 1:3", "Jude 1:5", "Jude 1:17", "Jude 1:24"])

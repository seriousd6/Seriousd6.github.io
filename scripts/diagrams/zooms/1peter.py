# 1 Peter: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 1peter
BLURB = "1 Peter's own shape: chosen exiles, two turns at \"Beloved\", and suffering named in 17 verses from the first chapter to the last."
ZOOM = zoom("1peter", "1 Peter", "peter-first-epistle-of", "general", "1 Peter: the shape of the book",
    "The shape Peter gave his letter, drawn from its own repeated words. He names himself in 1:1 and writes to \"the elect who are exiles\". "
    "Twice he turns with the one word \"Beloved\" (2:11; 4:12), and the letter's four rows run between those turns. Words of suffering "
    "(\"suffer\", \"suffered\", \"sufferings\") stand in 17 verses, from 1:6 to 5:10. The household passages begin with "
    "\"Submit yourselves\" (2:13), and the elders are called to \"Be shepherds\" (5:2). Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, to "
    "scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"see": [("Peter quotes Psalm 118:22", "psalms", "Psalm", "118:22", "The stone the builders rejected")],
     "label": "Chosen exiles", "short": "Exiles", "quote": "\"the elect who are exiles\" (1:1)", "end": "2:10",
      "blocks": [("Greeting", "1:1", "the elect who are exiles"), ("A living hope", "1:3", "new birth into a living hope"),
                 ("Be holy", "1:13", "Therefore prepare your minds"), ("Love one another", "1:22", "genuine love"),
                 ("Living stones", "2:4", "living stone"), ("A chosen people", "2:9", "chosen people", "hope")]},
     {"label": "Beloved; submit", "short": "Submit", "quote": "\"Beloved, I urge you, as foreigners and exiles\" (2:11)", "end": "3:7",
      "blocks": [("Beloved", "2:11", "Beloved, I urge you", "accent"), ("Submit to rulers", "2:13", "Submit yourselves"),
                 ("Servants", "2:18", "Servants, submit"), ("Wives", "3:1", "Wives, in the same way"),
                 ("Husbands", "3:7", "Husbands, in the same way")],
      "brackets": [("\"in the same way\"", 3, 4, "3:1 3:7", "in the same way")]},
     {"label": "Suffering for good", "short": "Suffering", "quote": "\"even if you should suffer for what is right\" (3:14)", "end": "4:11",
      "blocks": [("Finally", "3:8", "Finally, all of you"), ("Suffer for right", "3:14", "suffer for what is right"),
                 ("Christ suffered", "3:18", "Christ also suffered for sins"), ("Arm yourselves", "4:1", "since Christ suffered"),
                 ("The end is near", "4:7", "end of all things")],
      "brackets": [("\"suffer\" (17 verses in the letter)", 1, 3, "3:14 3:17 3:18 4:1", "suffer")]},
     {"label": "Beloved; shepherds", "short": "Shepherds", "quote": "\"Beloved, do not be surprised at the fiery trial\" (4:12)", "end": "5:14",
      "blocks": [("Fiery trial", "4:12", "Beloved, do not be surprised", "accent"), ("As a Christian", "4:16", "suffer as a Christian"),
                 ("Shepherds", "5:1", "fellow elder"), ("Humble yourselves", "5:5", "Young men"),
                 ("Resist the devil", "5:8", "adversary the devil"), ("Greetings", "5:12", "Silvanus")]}],
    articles=["peter-first-epistle-of"], refs=["1 Peter 1:1", "1 Peter 2:11", "1 Peter 4:12", "1 Peter 5:2"])

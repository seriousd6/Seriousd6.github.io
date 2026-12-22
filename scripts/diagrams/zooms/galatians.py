# Galatians: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py galatians
BLURB = "Galatians' own shape: \"I am amazed\", Paul's own story, the argument from Abraham, freedom and the Spirit, and the large letters."
ZOOM = zoom("galatians", "Galatians", "galatians-epistle-to", "paul", "Galatians: the shape of the book",
    "The shape Paul gave his letter, drawn from its own turns. After the greeting there is no word of thanks: the letter turns at \"I am amazed\" (1:6). "
    "Paul then tells his own story (1:11 to 2:21), argues from Abraham (the name stands in nine verses of chapters 3 and 4), "
    "and turns at \"It is for freedom that Christ has set us free\" (5:1) to life by the Spirit, with \"flesh\" and \"Spirit\" set against each other "
    "(5:16-25). He closes in his own hand: \"See what large letters I am using\" (6:11). "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, "
    "to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "No thanks, but amazement", "short": "Amazed", "quote": "\"I am amazed\" (1:6)", "end": "1:10",
      "blocks": [("Paul an apostle", "1:1", "Paul, an apostle"), ("\"I am amazed\"", "1:6", "I am amazed", "accent")],
      "brackets": [("\"under a curse\"", 1, 1, "1:8 1:9", "under a curse")]},
     {"label": "Paul's own story", "short": "His story", "quote": "\"the gospel I preached was not devised by man\" (1:11)", "end": "2:21",
      "blocks": [("Not from man", "1:11", "not devised by man"), ("Persecutor", "1:13", "persecuted the church"), ("Called", "1:15", "set me apart"),
                 ("Jerusalem", "2:1", "went up again to Jerusalem"), ("Antioch", "2:11", "came to Antioch", "accent"), ("Crucified with Christ", "2:15", "Jews by birth")]},
     {"see": [("Paul reads Genesis 15:6, as James does", "genesis", "Genesis", "15:6", "Abram believed the LORD")],
     "label": "The argument", "short": "Argument", "quote": "\"O foolish Galatians!\" (3:1); \"Abraham believed God\" (3:6)", "end": "4:31",
      "blocks": [("Foolish Galatians", "3:1", "O foolish Galatians"), ("Abraham", "3:6", "Abraham believed God", "accent"), ("The covenant", "3:15", "human covenant"),
                 ("Under the law", "3:23", "held in custody under the law"), ("The heir", "4:1", "heir is a child"), ("Slaves", "4:8", "slaves to those"),
                 ("Two women", "4:21", "under the law")],
      "brackets": [("Abraham", 1, 6, "3:6 3:7 3:8 3:9 3:14 3:16 3:18 3:29 4:22", "Abraham")]},
     {"label": "Freedom and the Spirit", "short": "Freedom", "quote": "\"It is for freedom that Christ has set us free\" (5:1)", "end": "6:10",
      "blocks": [("Freedom", "5:1", "It is for freedom", "accent"), ("Serve in love", "5:13", "serve one another in love"), ("Walk", "5:16", "walk by the Spirit"),
                 ("Flesh", "5:19", "acts of the flesh"), ("Fruit", "5:22", "fruit of the Spirit", "hope"), ("Restore him", "6:1", "restore him")],
      "brackets": [("\"freedom\"", 0, 1, "5:1 5:13", "freedom")]},
     {"label": "In his own hand", "short": "Closing", "quote": "\"See what large letters I am using\" (6:11)", "end": "6:18",
      "blocks": [("Large letters", "6:11", "large letters"), ("The cross", "6:14", "never boast, except in the cross"), ("Grace", "6:18", "The grace of our Lord")]}],
    articles=["galatians-epistle-to"], refs=["Galatians 1:6", "Galatians 3:6", "Galatians 5:1", "Galatians 6:11"])

# 2 Corinthians: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 2corinthians
BLURB = "2 Corinthians' own shape: the God of all comfort, Paul's ministry, the collection, and his boasting in weakness."
ZOOM = zoom("2corinthians", "2 Corinthians", "corinthians-second-epistle-to-the", "paul", "2 Corinthians: the shape of the book",
    "The shape Paul gave his letter, drawn from its own repeated words. It opens with comfort: \"comfort\" is in five verses of 1:3-7 and again at 2:7, 7:6 and 7:7 "
    "(eight verses in all). The word \"ministry\" runs through nine verses (3:3 to 9:13), the collection fills chapters 8 and 9, "
    "and in chapters 10 to 12 Paul answers his critics, with \"boast\" in sixteen of those verses (22 in the whole letter). He ends with \"Finally, brothers, rejoice!\" (13:11). "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, "
    "to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Comfort", "short": "Comfort", "quote": "\"the God of all comfort\" (1:3)", "end": "2:13",
      "blocks": [("Greeting", "1:1", "Paul, an apostle of Christ Jesus"), ("God of all comfort", "1:3", "God of all comfort", "accent"), ("Asia", "1:8", "province of Asia"),
                 ("His boast", "1:12", "this is our boast"), ("A painful visit", "2:1", "painful visit"), ("Troas", "2:12", "went to Troas")],
      "brackets": [("\"comfort\"", 1, 1, "1:3 1:4 1:5 1:6 1:7", "comfort")]},
     {"label": "The ministry", "short": "Ministry", "quote": "\"this ministry\" (4:1); \"the ministry of reconciliation\" (5:18)", "end": "5:21",
      "blocks": [("Triumph", "2:14", "leads us triumphantly"), ("Letters", "3:1", "letters of recommendation"), ("Not lose heart", "4:1", "this ministry"),
                 ("The tent", "5:1", "earthly tent"), ("Reconciled", "5:18", "ministry of reconciliation", "accent")],
      "brackets": [("\"ministry\"", 1, 4, "3:3 3:7 3:8 3:9 4:1 5:18", "ministry")]},
     {"label": "Appeal and Titus", "short": "Appeal", "quote": "\"we urge you not to receive God's grace in vain\" (6:1)", "end": "7:16",
      "blocks": [("Not in vain", "6:1", "fellow workers"), ("Make room", "7:2", "Make room for us"), ("Titus comes", "7:5", "arrived in Macedonia")],
      "brackets": [("\"ministry\"", 0, 0, "6:3", "ministry"), ("\"comfort\"", 2, 2, "7:6 7:7", "comfort")]},
     {"label": "The collection", "short": "Collection", "quote": "\"the grace that God has given the churches of Macedonia\" (8:1)", "end": "9:15",
      "blocks": [("Macedonia", "8:1", "churches of Macedonia"), ("Titus", "8:16", "heart of Titus"), ("The service", "9:1", "Now about the service"),
                 ("Sowing", "9:6", "Whoever sows sparingly", "hope")]},
     {"label": "Paul answers", "short": "Boasting", "quote": "\"I, Paul\" (10:1); \"boast\" (10:17, 11:16, 12:1)", "end": "12:13",
      "blocks": [("\"I, Paul\"", "10:1", "I, Paul", "accent"), ("Appearances", "10:7", "outward appearances"), ("Foolishness", "11:1", "my foolishness"),
                 ("Are they Hebrews?", "11:22", "Are they Hebrews"), ("Visions", "12:1", "visions and revelations"), ("The thorn", "12:7", "thorn in my flesh", "accent"),
                 ("A fool", "12:11", "I have become a fool")],
      "brackets": [("\"boast\"", 0, 5, "10:8 10:13 10:15 10:16 10:17 11:10 11:12 11:16 11:17 11:18 11:21 11:30 12:1 12:5 12:6 12:9", "boast")]},
     {"label": "A third visit", "short": "Closing", "quote": "\"the third time I am coming to you\" (13:1)", "end": "13:14",
      "blocks": [("Ready to come", "12:14", "a third time"), ("Two or three", "13:1", "third time I am coming"), ("Examine yourselves", "13:5", "Examine yourselves"),
                 ("\"Finally ... rejoice\"", "13:11", "Finally, brothers, rejoice", "hope")]}],
    articles=["corinthians-second-epistle-to-the"], refs=["2 Corinthians 1:3", "2 Corinthians 5:18", "2 Corinthians 12:9", "2 Corinthians 13:11"])

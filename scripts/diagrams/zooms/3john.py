# 3 John: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 3john
BLURB = "3 John's own shape: Gaius called \"Beloved\" three times, the brothers he welcomes, Diotrephes and Demetrius, and a letter kept short for a visit."
ZOOM = zoom("3john", "3 John", "john-third-epistle-of", "general", "3 John: the shape of the book",
    "The shape of 3 John, drawn from its own repeated words. The letter names no writer, only \"The elder\" (1:1), and is written \"To the "
    "beloved Gaius\" (1:1). He is addressed as \"Beloved\" in 1:2, 1:5 and 1:11, and \"truth\" stands in five verses (1:1; 1:3; 1:4; 1:8; "
    "1:12). Two other men are named: Diotrephes (1:9) and Demetrius (1:12). The letter ends with a visit in view (1:14). "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole "
    "book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Gaius and the brothers", "short": "Gaius", "quote": "\"Beloved\" (1:2, 1:5)", "end": "1:8",
      "blocks": [("The elder", "1:1", "The elder"), ("Beloved", "1:2", "Beloved, I pray"), ("Joy", "1:3", "overjoyed"),
                 ("Beloved", "1:5", "Beloved, you are faithful"), ("For the Name", "1:7", "on behalf of the Name"), ("Fellow workers", "1:8", "fellow workers")]},
     {"label": "Diotrephes, Demetrius", "short": "Two men", "quote": "\"Beloved, do not imitate what is evil\" (1:11)", "end": "1:12",
      "blocks": [("Diotrephes", "1:9", "Diotrephes"), ("His slander", "1:10", "malicious slander"), ("Beloved", "1:11", "Beloved, do not imitate"),
                 ("Demetrius", "1:12", "Demetrius")]},
     {"label": "A visit, not ink", "short": "Visit", "quote": "\"face to face\" (1:14)", "end": "1:14",
      "blocks": [("Pen and ink", "1:13", "pen and ink"), ("Greetings", "1:14", "send you greetings", "hope")]}],
    articles=["john-third-epistle-of"], refs=["3 John 1:2", "3 John 1:9", "3 John 1:11", "3 John 1:14"])

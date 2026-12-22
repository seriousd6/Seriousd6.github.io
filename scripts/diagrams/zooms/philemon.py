# Philemon: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py philemon
BLURB = "Philemon's own shape: greeting and thanks, Paul's appeal for Onesimus from his chains, and his closing greetings."
ZOOM = zoom("philemon", "Philemon", "philemon-epistle-to", "paul", "Philemon: the shape of the book",
    "The shape Paul gave his letter, drawn from its own words. It is one short letter in three parts: a greeting and thanks, the appeal "
    "for Onesimus, and closing plans and greetings. Paul writes as \"a prisoner of Christ Jesus\" (1:1, 1:9) and says \"I appeal\" twice (1:9, 1:10). "
    "The turn of the appeal is \"Formerly he was useless to you, but now he has become useful both to you and to me\" (1:11). "
    "The word \"refresh\" runs through the appeal: Philemon has \"refreshed the hearts of the saints\" (1:7), and Paul asks "
    "\"Refresh my heart in Christ\" (1:20). Boxes are to scale in verses within their row (a box too short for its name is widened), and the "
    "strip at the foot is the whole book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Greeting and thanks", "short": "Thanks", "quote": "\"I always thank my God\" (1:4)", "end": "1:7",
      "blocks": [("Greeting", "1:1", "a prisoner of Christ Jesus"), ("Thanks", "1:4", "I always thank my God"), ("Joy", "1:7", "great joy and encouragement")],
      "brackets": [("\"refreshed the hearts\"", 2, 2, "1:7", "refreshed")]},
     {"label": "The appeal for Onesimus", "short": "Appeal", "quote": "\"I appeal to you for my child Onesimus\" (1:10)", "end": "1:21",
      "blocks": [("Not an order", "1:8", "bold enough to order you"), ("Onesimus", "1:10", "I appeal to you for my child Onesimus", "accent"),
                 ("Sent back", "1:12", "I am sending back to you"), ("A brother", "1:15", "have him back for good"), ("Charge it to me", "1:17", "receive him as you would receive me"),
                 ("Refresh my heart", "1:20", "Refresh my heart in Christ", "hope")],
      "brackets": [("\"useless\" ... \"useful\"", 1, 1, "1:11", "useful")]},
     {"label": "Plans and greetings", "short": "Closing", "quote": "\"prepare a guest room for me\" (1:22)", "end": "1:25",
      "blocks": [("A guest room", "1:22", "prepare a guest room"), ("Greetings", "1:23", "Epaphras, my fellow prisoner"), ("Grace", "1:25", "The grace of the Lord Jesus Christ")]}],
    articles=["philemon-epistle-to"], refs=["Philemon 1:10", "Philemon 1:11", "Philemon 1:16", "Philemon 1:20"])

# Malachi: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py malachi
BLURB = "Malachi's own shape: a burden told as a dialogue, the LORD speaking and the people answering \"How?\", then the day that is coming."
ZOOM = zoom("malachi", "Malachi", "malachi", "minor", "Malachi: the shape of the book",
    "The shape of Malachi, drawn from its own repeated words. The book is \"the burden of the word of the LORD\" (1:1) told as a dialogue: the "
    "LORD charges the people, and they answer \"But you ask\" or \"Yet you ask\", eight times in all (1:2, 1:6, 1:7, 2:14, 2:17, 3:7, 3:8, 3:13). "
    "After the fifth the LORD promises to send His messenger (3:1), and the book ends with the day that is coming (4:1), "
    "the law of Moses (4:4) and Elijah before the Day of the LORD (4:5). Boxes are to scale in verses within their row (a box too short "
    "for its name is widened), and the strip at the foot is the whole book, to scale. Tap a box to read it; the phrases are the "
    "Berean Standard Bible's.",
    [{"label": "The burden", "short": "Burden", "quote": "\"the burden of the word of the LORD\" (1:1)", "end": "1:1",
      "blocks": [("The burden", "1:1", "This is the burden of the word of the LORD")]},
     {"label": "Love, priests, faith", "short": "Disputes", "quote": "\"But you ask\" (1:2, 1:6, 1:7); \"Yet you ask\" (2:14)", "end": "2:16",
      "blocks": [("Love", "1:2", "But you ask"), ("Priests", "1:6", "But you ask"), ("Faith broken", "2:10", "break faith")],
      "brackets": [("\"How have You loved us?\"", 0, 0, "1:2", "How have You loved us"), ("\"Yet you ask, Why?\"", 2, 2, "2:14", "Yet you ask")]},
     {"label": "Justice, tithes, words", "short": "Messenger", "quote": "\"yet you ask\" (2:17); \"But you ask\" (3:7, 3:8); \"Yet you ask\" (3:13)", "end": "3:18",
      "blocks": [("Wearied", "2:17", "yet you ask"), ("Messenger", "3:1", "I will send My messenger", "accent"),
                 ("Tithes", "3:7", "But you ask"), ("Harsh", "3:13", "Yet you ask")],
      "brackets": [("\"But you ask\"", 2, 2, "3:7 3:8", "But you ask")],
      "see": [("Mark 1:2 and Matthew 11:10 quote 3:1 of John the Baptist", "mark", "Mark", "1:2", "I will send My messenger")]},
     {"label": "The day is coming", "short": "The day", "quote": "\"the day is coming\" (4:1)", "end": "4:6",
      "blocks": [("Burning furnace", "4:1", "the day is coming"), ("The sun of righteousness", "4:2", "sun of righteousness", "hope"),
                 ("Remember Moses", "4:4", "Remember the law of My servant Moses"), ("Elijah", "4:5", "I will send you Elijah", "accent")],
      "see": [("Jesus says Elijah has come in John the Baptist", "matthew", "Matthew", "11:14", "Elijah who was to come")]}],
    articles=["malachi"], refs=["Malachi 1:2", "Malachi 3:1", "Malachi 4:2", "Malachi 4:5"])

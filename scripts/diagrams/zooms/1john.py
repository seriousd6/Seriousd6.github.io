# 1 John: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 1john
BLURB = "1 John's own shape: \"God is light\", \"By this\" and \"Beloved\" through the letter, \"God is love\" twice, and the purpose written in 5:13."
ZOOM = zoom("1john", "1 John", "john-first-epistle-of", "general", "1 John: the shape of the book",
    "The shape of 1 John, drawn from its own repeated words. The letter names no writer. It opens with \"God is light\" (1:5) and three "
    "\"If we say\" lines (1:6; 1:8; 1:10). \"By this\" gives a test in nine verses (2:3; 2:5; 3:10; 3:16; 3:19; 3:24; 4:2; 4:13; 5:2), and "
    "\"Beloved\" turns the letter in six (2:7; 3:2; 3:21; 4:1; 4:7; 4:11). \"God is love\" stands twice (4:8; 4:16). The letter states "
    "why it was written in 5:13. Boxes are to scale in verses within their row (a box too short for its name is widened), and the "
    "strip at the foot is the whole book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "God is light", "short": "Light", "quote": "\"God is light\" (1:5)", "end": "2:2",
      "blocks": [("What we heard", "1:1", "from the beginning"), ("Fellowship", "1:3", "fellowship"), ("God is light", "1:5", "God is light", "accent"),
                 ("If we say", "1:6", "If we say"), ("If we say", "1:8", "If we say"), ("If we say", "1:10", "If we say"), ("Advocate", "2:1", "an advocate")],
      "brackets": [("\"If we say\"", 3, 5, "1:6 1:8 1:10", "If we say")]},
     {"label": "Keep His commandments", "short": "Commands", "quote": "\"By this we can be sure\" (2:3)", "end": "2:29",
      "blocks": [("By this", "2:3", "By this we can be sure"), ("Walk as He walked", "2:6", "walk as Jesus walked"), ("Beloved", "2:7", "Beloved, I am not writing"),
                 ("I am writing", "2:12", "I am writing to you, little children"), ("The world", "2:15", "Do not love the world"),
                 ("Antichrists", "2:18", "the last hour"), ("Remain in Him", "2:28", "remain in Christ")]},
     {"label": "Children of God", "short": "Children", "quote": "\"Beloved, we are now children of God\" (3:2)", "end": "3:24",
      "blocks": [("Behold", "3:1", "Behold what manner of love"), ("Beloved", "3:2", "Beloved, we are now children of God"),
                 ("Practicing sin", "3:4", "practices sin"), ("Love one another", "3:11", "love one another"),
                 ("His life", "3:16", "By this we know what love is"), ("Beloved", "3:21", "Beloved, if our hearts"),
                 ("Command", "3:23", "this is His commandment")]},
     {"label": "God is love", "short": "Love", "quote": "\"God is love\" (4:8, 4:16)", "end": "4:21",
      "blocks": [("Test the spirits", "4:1", "Beloved, do not believe every spirit"), ("Love", "4:7", "Beloved, let us love one another"),
                 ("God is love", "4:8", "God is love", "accent"), ("God is love", "4:16", "God is love"),
                 ("We love", "4:19", "We love because")],
      "brackets": [("\"God is love\"", 2, 3, "4:8 4:16", "God is love")]},
     {"label": "Life in the Son", "short": "Life", "quote": "\"I have written these things to you\" (5:13)", "end": "5:21",
      "blocks": [("Born of God", "5:1", "born of God"), ("Victory", "5:4", "overcomes the world"), ("The testimony", "5:6", "water and blood"),
                 ("Written to know", "5:13", "I have written these things to you", "accent"), ("Confidence", "5:14", "this is the confidence"),
                 ("We know", "5:18", "We know that anyone born of God"), ("Idols", "5:21", "keep yourselves from idols")]}],
    articles=["john-first-epistle-of"], refs=["1 John 1:5", "1 John 4:8", "1 John 4:16", "1 John 5:13"])

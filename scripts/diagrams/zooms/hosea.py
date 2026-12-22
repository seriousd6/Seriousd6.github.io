# Hosea: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py hosea
BLURB = "Hosea's own shape: a marriage and three names, the LORD's case against Israel, His love that will not give up, and the call to return."
ZOOM = zoom("hosea", "Hosea", "hosea", "minor", "Hosea: the shape of the book",
    "The shape of Hosea, drawn from its own repeated words. The book opens with a marriage and three children whose names are "
    "messages (1:4, 1:6, 1:9), and the names are reversed at the end of the second chapter (2:23). Then the LORD has "
    "\"a case against the people of the land\" (4:1), and the word \"return\" runs through the book (6:1, 12:6, 14:1) until its last "
    "chapter, where the call to return is answered with a promise to heal (14:4). Boxes are to scale in verses within their row "
    "(a box too short for its name is widened), and the strip at the foot is the whole book, to scale. Tap a box to read it; "
    "the phrases are the Berean Standard Bible's.",
    [{"label": "The heading", "short": "Heading", "quote": "\"This is the word of the LORD that came to Hosea\" (1:1)", "end": "1:1",
      "blocks": [("Hosea and his times", "1:1", "This is the word of the LORD that came to Hosea")]},
     {"see": [("Paul quotes 2:23 and 1:10 of the Gentiles called", "romans", "Romans", "9:25", "who are not My people")],
     "label": "The marriage, three names", "short": "Children", "quote": "\"Name him\" (1:4, 1:9); \"Name her\" (1:6)", "end": "2:1",
      "blocks": [("Marriage", "1:2", "take a prostitute as your wife"), ("Jezreel", "1:4", "Name him Jezreel"),
                 ("Lo-ruhamah", "1:6", "Name her Lo-ruhamah"), ("Lo-ammi", "1:9", "Name him Lo-ammi"),
                 ("Yet the number", "1:10", "Yet the number of the Israelites", "hope")],
      "brackets": [("Three names", 1, 3, "1:4 1:6 1:9", "Name ")]},
     {"label": "Rebuked, then won back", "short": "Won back", "quote": "\"I will allure her\" (2:14); \"Go show love to your wife again\" (3:1)", "end": "3:5",
      "blocks": [("Rebuke her", "2:2", "Rebuke your mother"), ("I will allure her", "2:14", "I will allure her", "hope"),
                 ("Love her again", "3:1", "Go show love to your wife again")],
      "brackets": [("\"You are My people\"", 1, 1, "2:23", "You are My people")]},
     {"label": "The LORD's case", "short": "Case", "quote": "\"Hear the word of the LORD\" (4:1); \"Hear this\" (5:1)", "end": "6:11",
      "blocks": [("Hear the word", "4:1", "Hear the word of the LORD", "accent"), ("Hear this", "5:1", "Hear this, O priests"),
                 ("Let us return", "6:1", "Come, let us return"), ("What shall I do?", "6:4", "What shall I do with you")],
      "see": [("Jesus quotes 6:6 to the Pharisees", "matthew", "Matthew", "9:13", "I desire mercy, not sacrifice")]},
     {"label": "Ephraim's ways", "short": "Ephraim", "quote": "\"Ephraim\" (7:1, 9:13)", "end": "10:15",
      "blocks": [("Samaria's crimes", "7:1", "When I heal Israel"), ("The ram's horn", "8:1", "ram\u2019s horn"),
                 ("Do not rejoice", "9:1", "Do not rejoice"), ("A luxuriant vine", "10:1", "luxuriant vine")]},
     {"label": "The LORD's love", "short": "Love", "quote": "\"I loved him\" (11:1); \"ever since the land of Egypt\" (12:9, 13:4)", "end": "13:16",
      "blocks": [("I loved him", "11:1", "I loved him", "hope"), ("Give you up?", "11:8", "How could I give you up", "hope"),
                 ("A charge", "12:2", "brings a charge against Judah"), ("Ephraim died", "13:1", "When Ephraim spoke"),
                 ("Ransom", "13:14", "I will ransom them", "hope")],
      "brackets": [("\"ever since the land of Egypt\"", 2, 3, "12:9 13:4", "ever since the land of Egypt")],
      "see": [("Matthew applies 11:1 to the child Jesus", "matthew", "Matthew", "2:15", "Out of Egypt I called My Son")]},
     {"label": "Return", "short": "Return", "quote": "\"Return, O Israel, to the LORD your God\" (14:1)", "end": "14:9",
      "blocks": [("Return", "14:1", "Return, O Israel", "accent"), ("I will heal", "14:4", "I will heal their apostasy", "hope"),
                 ("Whoever is wise", "14:9", "Whoever is wise")]}],
    articles=["hosea"], refs=["Hosea 1:2", "Hosea 4:1", "Hosea 11:1", "Hosea 14:1"])

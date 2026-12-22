# Ezra: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py ezra
BLURB = "Ezra's own shape: the return under Cyrus (1-2), the altar, the stopped work and the finished temple (3-6), then Ezra himself, with \"the hand of our God was upon us\" (7-8), and the foreign wives (9-10)."
ZOOM = zoom("ezra", "Ezra", "ezra-book-of", "history", "Ezra: the shape of the book",
    "The shape of Ezra, drawn from its own repeated words. Two returns from Babylon: the first under Cyrus (chapters 1-2), with the altar, the "
    "stopped work and the finished temple that follow (3-6); then Ezra's own (7-8), where the book says five times that the hand of God \"was upon\" "
    "him or them (7:6, 7:9, 7:28, 8:18, 8:31), and the matter of the foreign wives (9-10). Cyrus's decree is cited again in the letters "
    "(5:13, 6:3), and Ezra's prayer uses the word \"remnant\" in four verses (9:8, 9:13, 9:14, 9:15). Boxes are to scale in verses within their row "
    "(a box too short for its name is widened), and the strip at the foot is the whole book, to scale. Tap a box to read it. "
    "The phrases are the Berean Standard Bible's.",
    [{"label": "The first return", "short": "First return", "quote": "\"the LORD stirred the spirit of Cyrus\" (1:1); \"whose spirit God had stirred\" (1:5)", "end": "2:70",
      "blocks": [("Cyrus's proclamation", "1:1", "stirred the spirit of Cyrus"), ("Who goes up", "1:5", "whose spirit God had stirred"),
                 ("The articles", "1:7", "articles belonging to the house of the LORD"), ("The people listed", "2:1", "these are the people of the province"),
                 ("The count", "2:64", "The whole assembly numbered 42,360"), ("Gifts", "2:68", "freewill offerings")],
      "brackets": [("\"stirred\"", 0, 1, "1:1 1:5", "stirred")]},
     {"label": "Altar, and work stopped", "short": "Altar", "quote": "\"began to build the altar\" (3:2); \"laid the foundation\" (3:10)", "end": "4:24",
      "blocks": [("The altar", "3:1", "seventh month"), ("The foundation", "3:8", "second month of the second year"),
                 ("Praise and weeping", "3:10", "laid the foundation"), ("The enemies", "4:1", "enemies of Judah and Benjamin"),
                 ("Accusation", "4:6", "accusation was lodged"), ("The letter", "4:7", "wrote a letter to Artaxerxes"),
                 ("Work stops", "4:23", "forcibly stopped them", "accent")]},
     {"label": "The temple finished", "short": "Temple", "quote": "\"the prophets Haggai and Zechariah\" (5:1); \"this temple was completed\" (6:15)", "end": "6:22",
      "blocks": [("The prophets", "5:1", "Haggai and Zechariah"), ("Tattenai asks", "5:3", "Who authorized you"),
                 ("Darius searches", "6:1", "ordered a search"), ("Darius decrees", "6:6", "Darius decreed"),
                 ("Completed", "6:15", "this temple was completed", "accent"), ("Dedication", "6:16", "celebrated the dedication")],
      "brackets": [("Cyrus's decree, found again", 1, 2, "5:13 6:3", "issued a decree")]},
     {"label": "Ezra goes up", "short": "Ezra", "quote": "\"God was upon\" (7:6, 7:9, 7:28, 8:18, 8:31)", "end": "8:36",
      "blocks": [("Ezra", "7:1", "Ezra son of Seraiah"), ("Letter", "7:11", "the text of the letter"),
                 ("Courage", "7:28", "the hand of the LORD my God was upon me"), ("Heads", "8:1", "returned with me"),
                 ("Canal", "8:15", "Ahava"), ("Fast", "8:21", "proclaimed a fast"), ("Road", "8:31", "set out from the Ahava Canal")],
      "brackets": [("\"God was upon\"", 0, 6, "7:6 7:9 7:28 8:18 8:31", "God was upon")]},
     {"label": "The foreign wives", "short": "Wives", "quote": "\"foreign women\" (10:2, 10:10, 10:17, 10:18, 10:44); \"remnant\" (9:8, 9:13, 9:14, 9:15)", "end": "10:44",
      "blocks": [("The report", "9:1", "the leaders approached me", "accent"), ("Ezra's prayer", "9:5", "fell on my knees"),
                 ("The assembly", "10:1", "very large assembly"), ("The oath", "10:2", "unfaithful to our God"),
                 ("All gather", "10:9", "assembled in Jerusalem"), ("The men named", "10:16", "family heads")],
      "brackets": [("\"remnant\"", 1, 1, "9:8 9:13 9:14 9:15", "remnant")]}],
    articles=["ezra-book-of"], refs=["Ezra 1:1", "Ezra 6:15", "Ezra 7:10", "Ezra 9:8"])

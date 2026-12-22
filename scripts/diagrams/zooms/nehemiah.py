# Nehemiah: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py nehemiah
BLURB = "Nehemiah's own shape: his prayer and the king, ten gates rebuilt, enemies who \"heard that\", the Book of the Law read, the pledge, and \"Remember me\"."
ZOOM = zoom("nehemiah", "Nehemiah", "nehemiah-book-of", "history", "Nehemiah: the shape of the book",
    "The shape of Nehemiah, drawn from its own repeated words. He prays to the \"God of heaven\" (1:4, 1:5, 2:4) and names Him to his mockers (2:20); then the wall: ten "
    "gates named in chapter 3, each worked \"next to\" the last (twenty verses), while Sanballat and Tobiah oppose it and the wall is finished in "
    "fifty-two days (6:15). After the register (7:66 gives the same total as Ezra 2:64), the people hear \"the Book of the Law\" read "
    "(8:1, 8:3, 8:8, 8:18, 9:3), confess, and pledge. The wall is dedicated, and the book ends with Nehemiah's prayer \"Remember me\", "
    "in four verses (5:19, 13:14, 13:22, 13:31). Boxes are to scale in verses within their row (a box too short for its name is widened), and "
    "the strip at the foot is the whole book, to scale. Tap a box to read it. The phrases are the Berean Standard Bible's.",
    [{"label": "Prayer, and the king", "short": "Prayer", "quote": "\"God of heaven\" (1:4, 1:5, 2:4, 2:20)", "end": "2:20",
      "blocks": [("The report", "1:1", "These are the words of Nehemiah"), ("His prayer", "1:5", "great and awesome God"),
                 ("The king", "2:1", "month of Nisan"), ("By night", "2:11", "been there three days"), ("Mocked", "2:19", "mocked us and ridiculed us")],
      "brackets": [("\"God of heaven\"", 0, 4, "1:4 1:5 2:4 2:20", "God of heaven")]},
     {"label": "Ten gates", "short": "Gates", "quote": "\"Sheep Gate\" (3:1); \"Fish Gate\" (3:3); \"Valley Gate\" (3:13); \"Horse Gate\" (3:28)", "end": "3:32",
      "blocks": [("Sheep", "3:1", "Sheep Gate"), ("Fish", "3:3", "Fish Gate"), ("Jeshanah", "3:6", "Jeshanah Gate"), ("Valley", "3:13", "Valley Gate"),
                 ("Dung", "3:14", "Dung Gate"), ("Fountain", "3:15", "Fountain Gate"), ("Water", "3:26", "Water Gate"), ("Horse", "3:28", "Horse Gate"),
                 ("East", "3:29", "East Gate"), ("Inspection", "3:31", "Inspection Gate")]},
     {"label": "Enemies, wall finished", "short": "Opposition", "quote": "\"heard that\" (4:1, 4:7, 4:15, 6:1); \"the wall was completed in fifty-two days\" (6:15)", "end": "6:19",
      "blocks": [("Ridicule", "4:1", "heard that we were rebuilding"), ("Plot", "4:7", "heard that the repair"),
                 ("Half armed", "4:16", "half of my servants"), ("The outcry", "5:1", "great outcry"),
                 ("Remember me", "5:19", "Remember me favorably", "near"), ("Plots", "6:1", "heard that I had rebuilt the wall"),
                 ("Finished", "6:15", "fifty-two days", "accent")]},
     {"label": "Guards, and the register", "short": "Register", "quote": "\"The whole assembly numbered 42,360\" (7:66)", "end": "7:73",
      "blocks": [("Guards", "7:1", "gatekeepers, singers, and Levites were appointed"), ("The register", "7:5", "genealogical register"),
                 ("Gifts", "7:70", "contributed to the project")]},
     {"label": "The Law, and the pledge", "short": "The Law", "quote": "\"the Book of the Law\" (8:1, 8:3, 8:8, 8:18, 9:3)", "end": "10:39",
      "blocks": [("The reading", "8:1", "Book of the Law of Moses", "accent"), ("Joy", "8:9", "This day is holy"), ("Booths", "8:13", "second day of the month"),
                 ("Confession", "9:1", "twenty-fourth day"), ("The prayer", "9:5", "Stand up and bless"), ("The pledge", "9:38", "binding agreement"),
                 ("Sealed", "10:1", "sealed the document"), ("The terms", "10:28", "The rest of the people")],
      "brackets": [("\"the Book of the Law\"", 0, 3, "8:1 8:3 8:8 8:18 9:3", "Book of the Law")]},
     {"label": "The city and the wall", "short": "Dedication", "quote": "\"cast lots\" (11:1); \"the dedication of the wall of Jerusalem\" (12:27)", "end": "12:47",
      "blocks": [("One in ten", "11:1", "cast lots"), ("The heads", "11:3", "heads of the provinces"), ("Priests, Levites", "12:1", "priests and Levites who went up"),
                 ("Dedication", "12:27", "dedication of the wall"), ("Two choirs", "12:31", "two great thanksgiving choirs"), ("Portions", "12:44", "appointed over the rooms")]},
     {"label": "Nehemiah returns", "short": "Return", "quote": "\"Remember me\" (13:14, 13:22, 13:31)", "end": "13:31",
      "blocks": [("The Law again", "13:1", "Book of Moses was read aloud"), ("Tobiah's room", "13:4", "Eliashib the priest"),
                 ("The Levites", "13:10", "portions for the Levites"), ("The Sabbath", "13:15", "treading winepresses"),
                 ("Marriages", "13:23", "married women from Ashdod"), ("Purified", "13:30", "purified the priests")],
      "brackets": [("\"Remember ... O my God\"", 2, 5, "13:14 13:22 13:29 13:31", "Remember")]}],
    articles=["nehemiah-book-of"], refs=["Nehemiah 2:18", "Nehemiah 6:15", "Nehemiah 8:8", "Nehemiah 13:31"])

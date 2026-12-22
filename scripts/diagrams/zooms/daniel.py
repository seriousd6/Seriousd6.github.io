# Daniel: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py daniel
BLURB = "Daniel's own shape: stories in the courts of Babylon and Persia, then four dated visions, with the Aramaic section running across the turn."
ZOOM = zoom("daniel", "Daniel", "daniel-book-of", "major", "Daniel: the shape of the book",
    "The shape of Daniel, drawn from its own repeated words. Chapters 1 to 6 are stories of Daniel and his friends under "
    "Nebuchadnezzar, Belshazzar and Darius. Chapters 7 to 12 are visions, each dated by a king's year: \"In the first year of the reign "
    "of Belshazzar\" (7:1), \"In the third year\" (8:1), \"In the first year of Darius\" (9:1) and \"In the third year of Cyrus\" (10:1). The "
    "book changes language: from \"in Aramaic\" (2:4) to the end of chapter 7 it is in Aramaic, so that language runs across the turn "
    "from stories to visions, and the rest is in Hebrew. Boxes are to scale in verses within their row (a box too short for its name is "
    "widened), and the strip at the foot is the whole book, to scale. A dashed box is a story. Tap a box to read it; the phrases are the "
    "Berean Standard Bible's. Christians read Daniel's visions in different ways in their details; the drawing shows only how the "
    "book is laid out.",
    [{"label": "Stories: the first kings", "short": "Stories", "quote": "\"In the third year of the reign of Jehoiakim\" (1:1)", "end": "3:30",
      "blocks": [("The siege", "1:1", "third year of the reign of Jehoiakim", "story"), ("The food", "1:8", "would not defile himself", "story"),
                 ("The dream", "2:1", "In the second year of his reign", "story"), ("The dream told", "2:4", "in Aramaic", "story"),
                 ("The statue", "3:1", "golden statue", "story"), ("The furnace", "3:19", "heat the furnace", "story")],
      "brackets": [("the Aramaic begins", 3, 3, "2:4", "in Aramaic")]},
     {"label": "Stories: three more", "short": "Stories", "quote": "\"King Nebuchadnezzar\" (4:1); \"King Belshazzar\" (5:1)", "end": "6:28",
      "blocks": [("The letter", "4:1", "King Nebuchadnezzar", "story"), ("The sentence", "4:28", "All this happened to King Nebuchadnezzar", "story"),
                 ("The feast", "5:1", "King Belshazzar held a great feast", "story"), ("Darius", "6:1", "it pleased Darius", "story"),
                 ("The lions", "6:16", "den of lions", "story")],
      "brackets": [("in Aramaic", 0, 4, None, None)]},
     {"see": [("Jesus takes up 7:13 before the council", "mark", "Mark", "14:62", "coming with the clouds of heaven")],
     "label": "Visions under Belshazzar", "short": "Visions", "quote": "\"In the first year of the reign of Belshazzar\" (7:1); \"In the third year\" (8:1)", "end": "8:27",
      "blocks": [("Four beasts", "7:1", "first year of the reign of Belshazzar", "accent"), ("Thrones", "7:9", "thrones were set in place"),
                 ("Meaning", "7:15", "I, Daniel, was grieved"), ("Ram, goat", "8:1", "third year of the reign of King Belshazzar"),
                 ("Gabriel", "8:16", "Gabriel, explain the vision")],
      "brackets": [("Aramaic to 7:28", 0, 2, None, None)]},
     {"label": "Visions: Darius, Cyrus", "short": "Darius", "quote": "\"In the first year of Darius\" (9:1); \"In the third year of Cyrus\" (10:1)", "end": "10:21",
      "blocks": [("Darius", "9:1", "first year of Darius"), ("The prayer", "9:3", "turned my attention to the Lord God"),
                 ("Gabriel", "9:20", "While I was speaking, praying"), ("Seventy weeks", "9:24", "Seventy weeks are decreed"),
                 ("Cyrus", "10:1", "third year of Cyrus"), ("The river", "10:4", "twenty-fourth day of the first month")]},
     {"label": "The last vision", "short": "Last", "quote": "\"At the time of the end\" (11:40)", "end": "12:13",
      "blocks": [("The kings", "11:1", "first year of Darius the Mede"), ("South, North", "11:5", "king of the South"),
                 ("The despicable", "11:21", "despicable person"), ("The end", "11:40", "At the time of the end", "accent"),
                 ("Michael", "12:1", "Michael, the great prince"), ("Sealed", "12:4", "shut up these words and seal the book"),
                 ("Two others", "12:5", "I, Daniel, looked and saw two others"), ("Rest", "12:13", "until the end", "hope")],
      "brackets": [("\"time of the end\"", 3, 5, "11:40 12:4 12:9", "time of the end")]}],
    articles=["daniel-book-of"], refs=["Daniel 2:4", "Daniel 7:1", "Daniel 9:1", "Daniel 12:4"])

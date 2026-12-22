# Jeremiah: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py jeremiah
BLURB = "Jeremiah's own shape: the call, the words that came to him, the dated words to kings, the book to write, the fall of Jerusalem, the nations, and the appendix."
ZOOM = zoom("jeremiah", "Jeremiah", "jeremiah-book-of", "major", "Jeremiah: the shape of the book",
    "The shape of Jeremiah, drawn from its own repeated words. After the call (1:4-10), \"This is the word that came to Jeremiah\" "
    "opens a message in 11 verses (7:1; 40:1). In the middle of the book the LORD says, \"Write in a book all the words that I have "
    "spoken to you\" (30:2), and the next chapters promise a \"new covenant\" (31:31). Chapters 37 to 45 tell the fall of Jerusalem and "
    "what followed, 46 to 51 are about the nations, and 52 is the appendix. The chapters are not in time order: chapter 32 is dated \"the tenth year of Zedekiah\" (32:1), yet chapter 36 comes after it and is dated \"the fourth year of Jehoiakim\" (36:1). Boxes are "
    "to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. "
    "Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "The call", "short": "Call", "quote": "\"The word of the LORD came to me\" (1:4)", "end": "6:30",
      "blocks": [("Words", "1:1", "These are the words of Jeremiah"), ("The call", "1:4", "The word of the LORD came to me", "accent"),
                 ("Faithless Israel", "2:1", "Now the word of the LORD came to me"), ("Josiah's days", "3:6", "in the days of King Josiah"),
                 ("Blow the horn", "4:5", "Blow the ram")],
      "brackets": [("\"I have put My words in your mouth\"", 1, 1, "1:9", "I have put My words")]},
     {"label": "Words and signs", "short": "Words", "quote": "\"This is the word that came to Jeremiah from the LORD\" (7:1, 11:1, 18:1)", "end": "20:18",
      "blocks": [("The temple", "7:1", "This is the word that came to Jeremiah"), ("The covenant", "11:1", "This is the word that came to Jeremiah"),
                 ("Loincloth", "13:1", "linen loincloth"), ("Drought", "14:1", "concerning the drought"),
                 ("No wife", "16:1", "word of the LORD came to me"), ("The potter", "18:1", "This is the word that came to Jeremiah"),
                 ("The jar", "19:1", "buy a clay jar"), ("Pashhur", "20:1", "Pashhur the priest")],
      "brackets": [("\"Do not pray for this people\"", 0, 3, "7:16 11:14 14:11", "Do not pray")]},
     {"label": "Kings and prophets", "short": "Kings", "quote": "\"this word came\" in a king's reign (26:1, 27:1)", "end": "29:32",
      "blocks": [("Zedekiah asks", "21:1", "when King Zedekiah sent to him"), ("Two baskets", "24:1", "two baskets of figs"),
                 ("Fourth year", "25:1", "fourth year of Jehoiakim", "accent"), ("Jehoiakim", "26:1", "reign of Jehoiakim"),
                 ("Zedekiah", "27:1", "reign of Zedekiah"), ("Hananiah", "28:1", "Hananiah son of Azzur"),
                 ("The letter", "29:1", "text of the letter")]},
     {"label": "The book to write", "short": "Book", "quote": "\"Write in a book all the words\" (30:2)", "end": "33:26",
      "blocks": [("The book", "30:1", "This is the word that came to Jeremiah", "hope"), ("The families", "31:1", "all the families of Israel", "hope"),
                 ("New covenant", "31:31", "new covenant", "accent"), ("The field", "32:1", "tenth year of Zedekiah", "hope"),
                 ("Second time", "33:1", "a second time", "hope")],
      "brackets": [("\"I will put My law in their minds\"", 2, 2, "31:33", "put My law in their minds")]},
     {"label": "The fall and after", "short": "Fall", "quote": "\"In the ninth year of Zedekiah\" (39:1)", "end": "45:5",
      "blocks": [("Siege; Rechabites", "34:1", "fighting against Jerusalem"), ("Scroll", "36:1", "fourth year of Jehoiakim"),
                 ("Cistern", "37:1", "Nebuchadnezzar king of Babylon made Zedekiah"), ("Falls", "39:1", "ninth year of Zedekiah", "accent"),
                 ("Gedaliah", "40:1", "after Nebuzaradan"), ("Egypt", "42:1", "Johanan son of Kareah"), ("Baruch", "45:1", "spoke to Baruch")]},
     {"label": "The nations", "short": "Nations", "quote": "\"the word that came to Jeremiah the prophet\" (46:1)", "end": "51:64",
      "blocks": [("Egypt", "46:1", "word that came to Jeremiah the prophet"), ("Philistines", "47:1", "about the Philistines"),
                 ("Moab", "48:1", "Concerning Moab"), ("Ammon", "49:1", "Concerning the Ammonites"),
                 ("Elam", "49:34", "concerning Elam"), ("Babylon", "50:1", "concerning Babylon", "accent"),
                 ("To Seraiah", "51:59", "message that Jeremiah the prophet gave")]},
     {"label": "The appendix", "short": "Appendix", "quote": "\"Zedekiah was twenty-one years old\" (52:1)", "end": "52:34",
      "blocks": [("Zedekiah", "52:1", "Zedekiah was twenty-one"), ("The city falls", "52:4", "ninth year of Zedekiah"),
                 ("The exiles", "52:28", "carried away"), ("Jehoiachin", "52:31", "pardoned Jehoiachin", "hope")]}],
    articles=["jeremiah-book-of"], refs=["Jeremiah 1:4", "Jeremiah 30:2", "Jeremiah 31:31", "Jeremiah 39:1"])

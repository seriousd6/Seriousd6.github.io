# 2 Chronicles: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 2chronicles
BLURB = "2 Chronicles' own shape: Solomon builds the house of the LORD, then only Judah's kings, each seeking the LORD or forsaking Him, to the exile and Cyrus's decree."
ZOOM = zoom("2chronicles", "2 Chronicles", "chronicles-books-of", "history", "2 Chronicles: the shape of the book",
    "The shape of 2 Chronicles, drawn from its own repeated words. The first nine chapters are Solomon building the house of the LORD, until fire "
    "comes down and \"the glory of the LORD filled the temple\" (7:1; also 5:14). After the kingdom divides (10:1-19) the book follows Judah's "
    "kings only, one after another, and keeps asking whether they \"seek the LORD\" (11:16, 20:3; eight verses in all) or "
    "forsake Him: Rehoboam \"forsook the Law of the LORD\" (12:1), and Hezekiah, Manasseh and others \"humbled\" themselves (12:6, 32:26, 33:12). "
    "In 12 verses \"the rest of the acts\" of a king is sent to a book, and in 7 verses a king \"did what was right\" (20:32, 34:2). "
    "The book ends with Jerusalem burned (36:19) and the decree of Cyrus king of Persia (36:22-23). Boxes are to scale in verses "
    "within their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. Tap a box to read it; "
    "the phrases are the Berean Standard Bible's.",
    [{"label": "Solomon builds the house", "short": "Solomon", "quote": "\"the glory of the LORD filled\" (5:14, 7:1)", "end": "9:31",
      "blocks": [("Wisdom", "1:1", "established himself securely"), ("Plans", "2:1", "purposed to build a house"),
                 ("Built", "3:1", "began to build the house of the LORD"), ("The ark", "5:1", "all the work that Solomon had performed"),
                 ("The prayer", "6:1", "Then Solomon declared"), ("Fire", "7:1", "fire came down from heaven", "accent"),
                 ("Works", "8:1", "end of the twenty years"), ("Sheba", "9:1", "queen of Sheba"),
                 ("He dies", "9:29", "rest of the acts of Solomon")],
      "brackets": [("\"the glory of the LORD filled\"", 3, 5, "5:14 7:1", "glory of the LORD filled")]},
     {"label": "Rehoboam to Asa", "short": "Division", "quote": "\"seek the LORD\" (11:16, 12:14, 14:4, 15:12, 15:13, 16:12)", "end": "16:14",
      "blocks": [("Shechem", "10:1", "Rehoboam went to Shechem", "accent"), ("Rehoboam", "11:1", "Rehoboam arrived in Jerusalem"),
                 ("Forsook", "12:1", "forsook the Law of the LORD"), ("Abijah", "13:1", "Abijah became king of Judah"),
                 ("Asa", "14:2", "Asa did what was good and right"), ("Azariah", "15:1", "Spirit of God came upon Azariah"),
                 ("Baasha", "16:1", "Baasha king of Israel went up against Judah")],
      "brackets": [("\"seek the LORD\"", 1, 6, "11:16 12:14 14:4 15:12 15:13 16:12", "seek the LORD")]},
     {"label": "Jehoshaphat", "short": "Jehoshaphat", "quote": "\"set his face to seek the LORD\" (20:3)", "end": "20:37",
      "blocks": [("Strong", "17:1", "strengthened himself against Israel"), ("Ahab", "18:1", "allied himself with Ahab"),
                 ("Judges", "19:1", "returned safely to his home"), ("The army", "20:1", "Moabites and Ammonites"),
                 ("His reign", "20:31", "Jehoshaphat reigned over Judah", "near"), ("Ahaziah", "20:35", "alliance with Ahaziah king of Israel", "near")],
      "brackets": [("\"seek the LORD\"", 3, 3, "20:3 20:4", "seek the LORD")]},
     {"label": "Jehoram to Ahaz", "short": "Kings", "quote": "\"did what was right in the eyes of the LORD\" (24:2, 25:2, 26:4, 27:2)", "end": "28:27",
      "blocks": [("Jehoram", "21:1", "Jehoram reigned in his place"), ("Ahaziah", "22:1", "made Ahaziah"),
                 ("Athaliah", "22:10", "Athaliah the mother of Ahaziah"), ("Jehoiada", "23:1", "Jehoiada strengthened himself"),
                 ("Joash", "24:1", "Joash was seven years old"), ("Amaziah", "25:1", "Amaziah was twenty-five years old"),
                 ("Uzziah", "26:1", "took Uzziah"), ("Jotham", "27:1", "Jotham was twenty-five years old"),
                 ("Ahaz", "28:1", "Ahaz was twenty years old")],
      "brackets": [("\"did what was right\"", 4, 7, "24:2 25:2 26:4 27:2", "did what was right")]},
     {"label": "Hezekiah", "short": "Hezekiah", "quote": "\"Hezekiah was twenty-five years old when he became king\" (29:1)", "end": "32:33",
      "blocks": [("The house", "29:1", "Hezekiah was twenty-five years old"), ("Passover", "30:1", "keep the Passover"),
                 ("Reform", "31:1", "broke up the sacred pillars"), ("Sennacherib", "32:1", "Sennacherib king of Assyria came"),
                 ("Pride", "32:25", "his heart was proud")],
      "brackets": [("\"humbled\"", 4, 4, "32:26", "humbled")]},
     {"label": "Manasseh to the exile", "short": "Exile", "quote": "\"the LORD, the God of their fathers, sent word\" (36:15)", "end": "36:23",
      "blocks": [("Manasseh", "33:1", "Manasseh was twelve years old"), ("Amon", "33:21", "Amon was twenty-two years old"),
                 ("Josiah", "34:1", "Josiah was eight years old"), ("The Book", "34:14", "found the Book of the Law"),
                 ("Passover", "35:1", "Josiah celebrated the Passover"), ("Last kings", "36:1", "Jehoahaz son of Josiah"),
                 ("Warnings", "36:15", "Again and again", "accent"), ("Cyrus", "36:22", "first year of Cyrus king of Persia", "hope")],
      "brackets": [("\"humbled himself\"", 0, 0, "33:12 33:19", "humbled himself"),
                   ("\"evil in the sight\"", 5, 5, "36:5 36:9 36:12", "evil in the sight of the LORD")]}],
    articles=["chronicles-books-of"], refs=["2 Chronicles 7:1", "2 Chronicles 12:1", "2 Chronicles 36:15", "2 Chronicles 36:23"])

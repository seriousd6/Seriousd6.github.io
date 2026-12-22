# Isaiah: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py isaiah
BLURB = "Isaiah's own shape: the vision and the call, the burdens against the nations, the woes, Hezekiah's story, the comfort and the Servant, and the new heavens and new earth."
ZOOM = zoom("isaiah", "Isaiah", "isaiah-book-of", "major", "Isaiah: the shape of the book",
    "The shape of Isaiah, drawn from its own repeated words. The book opens with a vision \"concerning Judah and Jerusalem\" (1:1) and "
    "a second heading (2:1). The prophet sees the Lord \"in the year that King Uzziah died\" (6:1). Nine oracles in chapters 13 to 23 "
    "begin \"This is the burden against\" (13:1; 23:1), and five woes open chapters 28 to 33 (28:1; 33:1). Chapters 36 to 39 are told as "
    "a story about Hezekiah, and the book then turns with \"Comfort, comfort My people\" (40:1). Near its end come \"new heavens and a new "
    "earth\" (65:17), again at 66:22. \"The Holy One of Israel\" appears in 25 verses, from 1:4 to 60:14. Boxes are to scale in verses within "
    "their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. A dashed box is a "
    "story among the oracles. Tap a box to read it; the phrases are the Berean Standard Bible's. The New Testament reads the "
    "Servant of 52:13 to 53:12 as Jesus (Acts 8:32-35), as all the historic churches do; Christians read other Servant passages and "
    "the last chapters in different ways in their details; the drawing shows only how the book is laid out.",
    [{"see": [("Matthew reads 7:14 of the virgin's Son", "matthew", "Matthew", "1:23", "the virgin will be with child")],
      "label": "Vision and call", "short": "Vision", "quote": "\"This is the vision concerning Judah and Jerusalem\" (1:1)", "end": "12:6",
      "blocks": [("The vision", "1:1", "This is the vision concerning Judah and Jerusalem"), ("The message", "2:1", "This is the message that was revealed"),
                 ("The vineyard", "5:1", "song of his vineyard"), ("The call", "6:1", "In the year that King Uzziah died", "accent"),
                 ("King Ahaz", "7:1", "in the days that Ahaz"), ("The Branch", "11:1", "a Branch from his roots", "hope"),
                 ("The song", "12:1", "In that day you will say", "hope")],
      "brackets": [("two headings, both \"concerning Judah and Jerusalem\"", 0, 1, "1:1 2:1", "Judah and Jerusalem")]},
     {"label": "Burdens against nations", "short": "Burdens", "quote": "\"This is the burden against Babylon\" (13:1)", "end": "23:18",
      "blocks": [("Babylon", "13:1", "This is the burden against Babylon"), ("Year Ahaz died", "14:28", "In the year that King Ahaz died"),
                 ("Moab", "15:1", "burden against Moab"), ("Damascus", "17:1", "burden against Damascus"),
                 ("Egypt", "19:1", "burden against Egypt"), ("Desert", "21:1", "burden against the Desert by the Sea"),
                 ("Dumah", "21:11", "burden against Dumah"), ("Arabia", "21:13", "burden against Arabia"),
                 ("Tyre", "23:1", "burden against Tyre")],
      "brackets": [("\"This is the burden against\"", 0, 8, "13:1 15:1 17:1 19:1 21:1 21:11 21:13 22:1 23:1", "burden against")]},
     {"label": "Earth, woes, two ends", "short": "Woes", "quote": "\"Woe to\" (28:1, 29:1, 30:1, 31:1, 33:1)", "end": "35:10",
      "blocks": [("The earth", "24:1", "the LORD lays waste the earth"), ("Woe", "28:1", "Woe to the majestic crown"), ("Woe", "29:1", "Woe to you, O Ariel"),
                 ("Woe", "30:1", "Woe to the rebellious children"), ("Woe", "31:1", "Woe to those who go down to Egypt"),
                 ("Woe", "33:1", "Woe to you, O destroyer"), ("Nations judged", "34:1", "Come near, O nations"),
                 ("Joy", "35:1", "wilderness and the land will be glad", "hope")],
      "brackets": [("five woes", 1, 5, "28:1 29:1 30:1 31:1 33:1", "Woe to")]},
     {"label": "Hezekiah", "short": "Siege", "quote": "\"In the fourteenth year of Hezekiah's reign\" (36:1)", "end": "39:8",
      "blocks": [("Sennacherib", "36:1", "fourteenth year of Hezekiah", "story"), ("Sackcloth", "37:1", "tore his clothes", "story"),
                 ("Illness", "38:1", "became mortally ill", "story"), ("Babylon's gift", "39:1", "Merodach-baladan", "story")]},
     {"see": [("Philip tells of Jesus from Isaiah 53 (53:7-8)", "acts", "Acts", "8:35", "told him the good news about Jesus")],
      "label": "Comfort and the Servant", "short": "Comfort", "quote": "\"Comfort, comfort My people\" (40:1)", "end": "55:13",
      "blocks": [("Comfort", "40:1", "Comfort, comfort My people", "accent"), ("My Servant", "42:1", "Here is My Servant"),
                 ("Cyrus", "45:1", "to Cyrus His anointed"), ("Servant speaks", "49:1", "Listen to Me, O islands"),
                 ("Disciple", "50:4", "tongue of discipleship"), ("Servant raised", "52:13", "My Servant will prosper"),
                 ("Come", "55:1", "Come, all you who are thirsty", "hope")],
      "brackets": [("\"My Servant\"", 1, 5, "42:1 49:3 52:13", "My Servant")]},
     {"see": [("Jesus reads 61:1 at Nazareth", "luke", "Luke", "4:21", "Today this Scripture is fulfilled")],
      "label": "Salvation and the new", "short": "New", "quote": "\"I will create new heavens and a new earth\" (65:17)", "end": "66:24",
      "blocks": [("Justice", "56:1", "Maintain justice"), ("Cry aloud", "58:1", "Cry aloud, do not hold back"),
                 ("Shine", "60:1", "Arise, shine", "hope"), ("Good news", "61:1", "preach good news to the poor", "hope"),
                 ("Edom, prayer", "63:1", "coming from Edom"),
                 ("New heavens", "65:17", "new heavens and a new earth", "accent"), ("Heaven", "66:1", "Heaven is My throne")],
      "brackets": [("\"new heavens and a new earth\"", 5, 6, "65:17 66:22", "new heavens")]}],
    articles=["isaiah-book-of"], refs=["Isaiah 6:1", "Isaiah 40:1", "Isaiah 52:13", "Isaiah 65:17"])

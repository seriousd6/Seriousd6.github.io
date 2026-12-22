# Zechariah: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py zechariah
BLURB = "Zechariah's own shape: dated words, a night of visions, the crowning of Joshua, the question of fasting, then two burdens."
ZOOM = zoom("zechariah", "Zechariah", "zechariah-the-book-of", "minor", "Zechariah: the shape of the book",
    "The shape of Zechariah, drawn from its own repeated words. Three dated openings start the first half of the book (1:1, 1:7, 7:1). "
    "The night of visions (1:8 to 6:8) is told in the first person, and the angel who was speaking with the prophet is named in ten of its "
    "verses. The crowning of Joshua (6:9-15) follows it, and chapters 7 and 8 answer the question whether to keep fasting. The last six "
    "chapters are two burdens (9:1, 12:1); \"On that day\" falls in 16 of the 44 verses of the second (12:1 to 14:21). Jesus quotes 13:7 on the night He was betrayed (Matthew 26:31). Christians read the "
    "visions and the last chapters in different ways; the drawing shows only how the book is laid out. Boxes are to scale in verses "
    "within their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. Tap a box to "
    "read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Return to Me", "short": "Return", "quote": "\"In the eighth month of the second year of Darius\" (1:1)", "end": "1:6",
      "blocks": [("Date: eighth month", "1:1", "eighth month of the second year of Darius"), ("Return to Me", "1:3", "Return to Me", "hope")]},
     {"label": "Visions one to three", "short": "Visions", "quote": "\"On the twenty-fourth day of the eleventh month\" (1:7)", "end": "2:13",
      "blocks": [("Date, horses", "1:7", "twenty-fourth day of the eleventh month"), ("Horns", "1:18", "four horns"),
                 ("Measuring line", "2:1", "measuring line")],
      "brackets": [("\"the angel who was speaking with me\"", 0, 2, "1:9 1:13 1:14 1:19 2:3", "angel who was speaking with me")]},
     {"label": "Visions four and five", "short": "Visions", "quote": "\"showed me\" (3:1); \"woke me\" (4:1)", "end": "4:14",
      "blocks": [("Joshua", "3:1", "Joshua the high priest"), ("Lampstand", "4:1", "woke me")],
      "brackets": [("\"the angel who was speaking with me\"", 1, 1, "4:1 4:4", "angel who was speaking with me")]},
     {"label": "Visions six to eight", "short": "Crown", "quote": "\"lifted up my eyes and saw\" (5:1, 5:9, 6:1)", "end": "6:15",
      "blocks": [("Scroll", "5:1", "flying scroll"), ("Basket", "5:5", "lift up your eyes"), ("Chariots", "6:1", "four chariots"),
                 ("Joshua crowned", "6:9", "The word of the LORD also came to me", "accent")],
      "brackets": [("\"the angel who was speaking with me\"", 1, 2, "5:5 5:10 6:4", "angel who was speaking with me")]},
     {"label": "Fasting", "short": "Fasting", "quote": "\"In the fourth year of King Darius\" (7:1)", "end": "8:23",
      "blocks": [("Date", "7:1", "fourth year of King Darius"), ("Should we fast?", "7:3", "Should I weep and fast"),
                 ("Justice", "7:8", "Then the word of the LORD came to Zechariah"), ("Zion", "8:1", "Again the word of the LORD of Hosts came"),
                 ("Feasts", "8:18", "Then the word of the LORD of Hosts came", "hope")]},
     {"label": "First burden", "short": "Burden 1", "quote": "\"the burden of the word of the LORD\" (9:1)", "end": "11:17",
      "blocks": [("Burden", "9:1", "This is the burden of the word of the LORD"), ("Your King comes", "9:9", "your King comes to you", "accent"),
                 ("Shepherds", "10:3", "against the shepherds"), ("Cedars", "11:1", "Open your doors, O Lebanon"),
                 ("Two staffs", "11:7", "two staffs")],
      "see": [("Matthew 21:5 and John 12:15 quote 9:9 at the entry into Jerusalem", "matthew", "Matthew", "21:5", "your King comes to you")]},
     {"label": "Second burden", "short": "Burden 2", "quote": "\"the burden of the word of the LORD\" (12:1)", "end": "14:21",
      "blocks": [("Burden, siege", "12:1", "This is the burden of the word of the LORD"),
                 ("Pierced", "12:10", "the One they have pierced", "accent"), ("Fountain", "13:1", "a fountain will be opened", "hope"),
                 ("Shepherd", "13:7", "Awake, O sword"), ("A day", "14:1", "a day of the LORD is coming"),
                 ("King", "14:9", "King over all the earth", "hope")],
      "brackets": [("\"On that day\"", 0, 5, "12:3 13:1 14:4 14:9", "On that day")],
      "see": [("John 19:37 quotes 12:10 at the cross", "john", "John", "19:37", "the One they have pierced")]}],
    articles=["zechariah-the-book-of"], refs=["Zechariah 1:3", "Zechariah 9:9", "Zechariah 12:10", "Zechariah 14:9"])

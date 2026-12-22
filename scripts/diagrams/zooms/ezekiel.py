# Ezekiel: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py ezekiel
BLURB = "Ezekiel's own shape: the glory of the LORD leaving and returning, the watchman twice, judgment on Jerusalem and the nations, then hope after the city falls."
ZOOM = zoom("ezekiel", "Ezekiel", "ezekiel-book-of", "major", "Ezekiel: the shape of the book",
    "The shape of Ezekiel, drawn from its own repeated words. The glory of the LORD that Ezekiel sees by the river (1:28) leaves the "
    "temple and the city (10:18; 11:23) before Jerusalem falls, and returns to the new temple at the end (43:4-5). Twice God makes him "
    "a watchman (3:17; 33:7): at his call, and again just before the news that the city has been taken (33:21), where the book turns "
    "from judgment to hope. In 61 verses God says that people will \"know that I am the LORD\" or \"the Lord GOD\". Boxes are to scale in "
    "verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. Tap a "
    "box to read it; the phrases are the Berean Standard Bible's. Christians read Gog and the new temple in different ways; the "
    "drawing shows only how the book is laid out.",
    [{"label": "The call", "short": "Call", "quote": "\"the heavens opened and I saw visions of God\" (1:1)", "end": "3:27",
      "blocks": [("The glory", "1:1", "the heavens opened", "accent"), ("The scroll", "2:1", "stand up on your feet"),
                 ("Watchman", "3:16", "At the end of seven days")],
      "brackets": [("\"I have made you a watchman\"", 2, 2, "3:17", "watchman")]},
     {"label": "Against Jerusalem", "short": "Jerusalem", "quote": "\"you will know that I am the LORD\" (6:7)", "end": "24:27",
      "blocks": [("Signs", "4:1", "take a brick"), ("Doom", "6:1", "word of the LORD came to me"),
                 ("The glory leaves", "8:1", "In the sixth year", "accent"), ("Exile, prophets", "12:1", "word of the LORD came to me"),
                 ("Parables", "15:1", "word of the LORD came to me"), ("Rebellion", "20:1", "In the seventh year"),
                 ("The pot", "24:1", "In the ninth year")],
      "brackets": [("\"the glory of the LORD\" goes", 2, 2, "10:18 11:23", "glory of the LORD")]},
     {"label": "Against the nations", "short": "Nations", "quote": "\"they will know that I am the LORD\" (25:11)", "end": "32:32",
      "blocks": [("Four neighbors", "25:1", "word of the LORD came to me"), ("Tyre", "26:1", "twelfth year"),
                 ("Sidon", "28:20", "word of the LORD came to me"), ("Egypt", "29:1", "In the tenth year")]},
     {"label": "After the fall", "short": "Hope", "quote": "\"The city has been taken!\" (33:21)", "end": "39:29",
      "blocks": [("Watchman", "33:1", "word of the LORD came to me"), ("The news", "33:21", "fugitive from Jerusalem", "accent"),
                 ("Shepherds", "34:1", "word of the LORD came to me"), ("Edom", "35:1", "word of the LORD came to me"),
                 ("New heart", "36:1", "mountains of Israel", "hope"), ("Dry bones", "37:1", "valley", "hope"),
                 ("Gog", "38:1", "word of the LORD came to me")],
      "brackets": [("\"watchman\" again", 0, 0, "33:2 33:6 33:7", "watchman"),
                   ("\"I will give you a new heart\"", 4, 4, "36:26", "new heart")]},
     {"label": "The new temple", "short": "Temple", "quote": "\"In the twenty-fifth year of our exile\" (40:1)", "end": "48:35",
      "blocks": [("Measured", "40:1", "twenty-fifth year"), ("The glory returns", "43:1", "gate that faces east", "hope"),
                 ("Laws", "44:1", "shut"), ("River", "47:1", "water flowing", "hope"), ("Land", "47:13", "boundaries"),
                 ("The city", "48:30", "exits of the city", "hope")],
      "brackets": [("\"the glory of the LORD\" returns", 1, 1, "43:4 43:5", "glory of the LORD"),
                   ("\"THE LORD IS THERE\"", 5, 5, "48:35", "the LORD is there")]}],
    articles=["ezekiel-book-of"], refs=["Ezekiel 1:28", "Ezekiel 10:18", "Ezekiel 33:21", "Ezekiel 43:4"])

# Exodus: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py exodus
BLURB = "Exodus's own shape: \"Let My people go\", the road to Sinai by its dated stops, the tabernacle told twice, and \"as the LORD had commanded Moses\"."
ZOOM = zoom("exodus", "Exodus", "exodus-book-of", "law", "Exodus: the shape of the book",
    "The shape of Exodus, drawn from its own repeated words. The LORD's word to Pharaoh, \"Let My people go\", comes in nine verses (5:1 to 10:4), and God "
    "says in nine verses that people will \"know that I am the LORD\" (6:7 to 31:13). The journey is dated: the second "
    "month (16:1), the third month (19:1) when Israel comes to Sinai, and the first day of the first month of the second year (40:17), "
    "when the tabernacle is set up. The tabernacle is told twice, as God's instructions (25 to 31) and then as the work, with the golden "
    "calf (32) between them; the builders do everything \"just as the LORD had commanded Moses\", and that refrain, \"as the LORD had "
    "commanded Moses\", comes ten times from 39:1 to 40:32. Boxes are to scale in verses within their row (a box too short for its name "
    "is widened), and the strip at the foot is the whole book, to scale. Tap a box to read it; the phrases are the Berean Standard "
    "Bible's.",
    [{"label": "Moses is called", "short": "Called", "quote": "\"I AM WHO I AM\" (3:14)", "end": "4:31",
      "blocks": [("Slavery", "1:1", "names of the sons of Israel"), ("Moses", "2:1", "house of Levi"), ("The bush", "3:1", "shepherding"),
                 ("I AM", "3:14", "I AM WHO I AM", "accent"), ("Signs", "4:1", "What if they do not believe me")]},
     {"label": "Let My people go", "short": "Plagues", "quote": "\"Let My people go\" (5:1, 7:16, 8:1, 8:20, 9:1, 9:13)", "end": "9:35",
      "blocks": [("Pharaoh refuses", "5:1", "Let My people go"), ("Blood", "7:14", "unyielding"), ("Frogs", "8:1", "Let My people go"),
                 ("Gnats", "8:16", "gnats"), ("Flies", "8:20", "Let My people go"), ("Livestock", "9:1", "Let My people go"),
                 ("Boils", "9:8", "soot"), ("Hail", "9:13", "Let My people go")],
      "brackets": [("\"Let My people go\"", 0, 7, "5:1 7:16 8:1 8:20 8:21 9:1 9:13", "Let My people go")]},
     {"see": [("Paul calls Christ \"our Passover lamb\" (12:21)", "1corinthians", "1 Corinthians", "5:7", "our Passover lamb")],
      "label": "Out of Egypt", "short": "Out", "quote": "\"know that I am the LORD\" (14:4, 14:18)", "end": "15:21",
      "blocks": [("Locusts", "10:1", "Go to Pharaoh"), ("Darkness", "10:21", "darkness"), ("Firstborn", "11:1", "one more plague"),
                 ("Passover", "12:1", "in the land of Egypt"), ("They leave", "12:31", "Get up, leave my people"),
                 ("Firstborn set apart", "13:1", "Then the LORD said to Moses"), ("The sea", "14:1", "Then the LORD said to Moses"),
                 ("The song", "15:1", "sang this song")],
      "brackets": [("\"let My people go\" last", 0, 0, "10:3 10:4", "Let My people go"),
                   ("\"know that I am the LORD\"", 0, 6, "10:2 14:4 14:18", "know that I am the LORD")]},
     {"label": "To Sinai", "short": "Journey", "quote": "\"On the fifteenth day of the second month\" (16:1)", "end": "18:27",
      "blocks": [("Marah", "15:22", "three days"), ("Manna", "16:1", "second month"), ("Rephidim", "17:1", "Rephidim"),
                 ("Jethro", "18:1", "Jethro")]},
     {"label": "At Sinai", "short": "Sinai", "quote": "\"In the third month\" (19:1)", "end": "24:18",
      "blocks": [("Arrival", "19:1", "In the third month", "accent"), ("The ten words", "20:1", "God spoke all these words"),
                 ("Ordinances", "21:1", "ordinances"), ("The covenant", "24:1", "worship at a distance"),
                 ("On the mountain", "24:12", "Come up to Me on the mountain")]},
     {"label": "The tabernacle told", "short": "Plans", "quote": "\"The LORD said to Moses\" (25:1, 30:11, 30:17, 30:22, 31:1, 31:12)", "end": "31:18",
      "blocks": [("Ark", "25:1", "Then the LORD said to Moses"), ("Tabernacle", "26:1", "construct the tabernacle"),
                 ("Altar", "27:1", "altar of acacia wood"), ("Priests", "28:1", "your brother Aaron"),
                 ("Consecration", "29:1", "consecrate Aaron"), ("Incense", "30:1", "incense"), ("Census, basin", "30:11", "The LORD said to Moses"),
                 ("Bezalel", "31:1", "Then the LORD said to Moses"), ("Sabbath", "31:12", "The LORD said to Moses")],
      "brackets": [("\"The LORD said to Moses\"", 0, 8, "25:1 30:11 30:17 30:22 31:1 31:12", "The LORD said to Moses")]},
     {"label": "The calf, then the work", "short": "Built", "quote": "\"as the LORD had commanded Moses\" (39:1, 40:32)", "end": "40:38",
      "blocks": [("The calf", "32:1", "make us gods", "accent"), ("Pleads", "33:1", "Leave this place"),
                 ("Tablets", "34:1", "Chisel out two stone tablets"), ("Gifts", "35:1", "whole congregation of Israel"),
                 ("Workers", "36:1", "Bezalel"), ("The furnishings", "37:1", "Bezalel went on to construct"),
                 ("Garments", "39:1", "garments for ministry"), ("Set up", "40:1", "Then the LORD said to Moses"),
                 ("Glory", "40:34", "glory of the LORD filled the tabernacle", "hope")],
      "brackets": [("\"as the LORD had commanded Moses\"", 6, 7, "39:1 39:5 39:7 39:21 39:26 39:29 39:31 39:32 39:42 40:32", "as the LORD had commanded Moses")]}],
    articles=["exodus-book-of"], refs=["Exodus 3:14", "Exodus 19:1", "Exodus 25:1", "Exodus 40:34"])

# Leviticus: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py leviticus
BLURB = "Leviticus's own shape: the offerings and \"This is the law\", the clean and the unclean, the one day of atonement, and \"I am the LORD\" through the holiness laws."
ZOOM = zoom("leviticus", "Leviticus", "leviticus", "law", "Leviticus: the shape of the book",
    "The shape of Leviticus, drawn from its own repeated words. The whole book is God speaking: \"The LORD said to Moses\" opens a "
    "new section in 32 verses (with \"Then\", \"And\" or \"Again\"; the first speech is 1:1, \"the LORD called to Moses\"). \"This is the "
    "law\" runs through the rules for the offerings (6:9 to 7:37) and the clean and the unclean (11:46 to 15:32), in 14 verses "
    "in all. \"I am the LORD\" (or \"I am the LORD your God\") stands behind the commands in 49 verses, 36 of them in chapters 18 to 22, and \"be "
    "holy, because I am holy\" (11:44-45) is taken up in \"Be holy because I, the LORD your God, am holy\" (19:2). The Day of Atonement "
    "(16) is one chapter, with \"make atonement\" in ten of its verses; the book names it again in 23:27, among the appointed "
    "feasts. Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the "
    "whole book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "The offerings", "short": "Offerings", "quote": "\"This is the law\" (6:9, 6:14, 6:25, 7:1, 7:11, 7:37)", "end": "7:38",
      "blocks": [("Burnt", "1:1", "called to Moses"), ("Grain", "2:1", "grain offering"), ("Peace", "3:1", "peace offering"),
                 ("Sin", "4:1", "Then the LORD said to Moses"), ("Guilt", "5:14", "Then the LORD said to Moses"),
                 ("The law of them", "6:8", "Then the LORD said to Moses")],
      "brackets": [("\"This is the law\"", 5, 5, "6:9 6:14 6:25 7:1 7:11 7:37", "This is the law")]},
     {"label": "The priests begin", "short": "Priests", "quote": "\"as the LORD had commanded Moses\" (8:21, 9:10)", "end": "10:20",
      "blocks": [("Ordination", "8:1", "Then the LORD said to Moses"), ("Eighth day", "9:1", "On the eighth day"),
                 ("Unauthorized fire", "10:1", "unauthorized fire", "accent")],
      "brackets": [("\"as the LORD had commanded Moses\"", 0, 1, "8:21 9:10", "as the LORD had commanded Moses")]},
     {"label": "Clean and unclean", "short": "Clean", "quote": "\"This is the law\" (11:46, 12:7, 13:59, 14:2, 14:32, 14:54, 14:57, 15:32)", "end": "15:33",
      "blocks": [("Animals", "11:1", "The LORD spoke again"), ("Birth", "12:1", "Then the LORD said to Moses"),
                 ("Skin, fabric", "13:1", "Moses and Aaron"), ("Cleansing", "14:1", "Then the LORD said to Moses"),
                 ("Houses", "14:33", "Moses and Aaron"), ("Discharges", "15:1", "Moses and Aaron")],
      "brackets": [("\"This is the law\"", 0, 5, "11:46 12:7 13:59 14:2 14:32 14:54 14:57 15:32", "This is the law")]},
     {"label": "The Day of Atonement", "short": "Atonement", "quote": "\"make atonement\" (16:6, 16:34)", "end": "16:34",
      "blocks": [("After the two sons", "16:1", "after the death of two"), ("Aaron enters", "16:3", "This is how Aaron is to enter"),
                 ("Two goats", "16:8", "casts lots"), ("The live goat", "16:20", "live goat", "accent"),
                 ("Once a year", "16:29", "permanent statute")],
      "brackets": [("\"make atonement\"", 1, 4, "16:6 16:10 16:16 16:17 16:18 16:24 16:27 16:32 16:33 16:34", "make atonement")],
      "see": [("Hebrews names the high priest's entry \"once a year\" (9:7)", "hebrews", "Hebrews", "9:7", "once a year")]},
     {"label": "I am the LORD", "short": "Holiness", "quote": "\"I am the LORD your God\" (18:2, 18:4, 18:30, 19:3, 19:4, 19:10, 19:25)", "end": "22:33",
      "blocks": [("Blood", "17:1", "Then the LORD said to Moses"), ("Not as Egypt", "18:1", "Then the LORD said to Moses"),
                 ("Be holy", "19:1", "Then the LORD said to Moses", "accent"), ("Penalties", "20:1", "Then the LORD said to Moses"),
                 ("Priests", "21:1", "Then the LORD said to Moses"), ("Offerings", "22:1", "Then the LORD said to Moses")],
      "brackets": [("\"I am the LORD\"", 1, 5, "18:2 18:4 18:5 18:6 18:21 18:30 19:3 19:4 19:10 19:12 19:14 19:16 19:18 19:25 19:28 19:30 19:31 19:32 19:34 19:36 19:37 20:7 20:8 20:24 21:12 21:15 21:23 22:2 22:3 22:8 22:9 22:16 22:30 22:31 22:32 22:33", "I am the LORD")],
      "see": [("Peter quotes \"Be holy, because I am holy\" (11:44-45; 19:2)", "1peter", "1 Peter", "1:16", "Be holy, because I am holy")]},
     {"label": "The appointed feasts", "short": "Feasts", "quote": "\"These are the LORD's appointed feasts\" (23:4, 23:37)", "end": "24:23",
      "blocks": [("Passover", "23:1", "Then the LORD said to Moses"), ("Harvest", "23:9", "And the LORD said to Moses"),
                 ("Trumpets", "23:23", "also said to Moses"), ("Atonement", "23:26", "Again the LORD said to Moses"),
                 ("Booths", "23:33", "And the LORD said to Moses"), ("Lamps", "24:1", "Then the LORD said to Moses"),
                 ("The blasphemer", "24:10", "Israelite mother", "story")],
      "brackets": [("\"appointed feasts\"", 0, 4, "23:2 23:4 23:37 23:44", "appointed feasts")]},
     {"label": "On Mount Sinai", "short": "Sinai", "quote": "\"on Mount Sinai\" (25:1, 26:46, 27:34)", "end": "27:34",
      "blocks": [("Sabbath year", "25:1", "Mount Sinai"), ("Jubilee", "25:8", "forty-nine years"), ("Redeeming land", "25:23", "sold permanently"),
                 ("If you obey", "26:3", "If you follow My statutes", "hope"), ("If you do not", "26:14", "fail to obey Me"),
                 ("If they confess", "26:40", "confess their iniquity", "hope"), ("Vows", "27:1", "Then the LORD said to Moses")],
      "brackets": [("\"on Mount Sinai\"", 0, 6, "25:1 26:46 27:34", "Mount Sinai")]}],
    articles=["leviticus"], refs=["Leviticus 11:44", "Leviticus 16:34", "Leviticus 19:2", "Leviticus 25:10"])

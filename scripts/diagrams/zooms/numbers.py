# Numbers: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py numbers
BLURB = "Numbers' own shape: two numberings, the stages of the march, and the people's complaints between them."
ZOOM = zoom("numbers", "Numbers", "numbers-book-of", "law", "Numbers: the shape of the book",
    "The shape of Numbers, drawn from its own repeated words. Israel is numbered twice: at Sinai, \"all those counted totaled 603,550\" "
    "(1:46), and on the plains of Moab, \"601,730 in all\" (26:51); the second count says that not one of those counted at Sinai was "
    "left except Caleb and Joshua (26:64-65). Between the two counts is the march, and the book dates its start: the second month "
    "of the second year (1:1; 10:11). The people \"grumble\" (\"grumbled\", \"grumbling\") against Moses, Aaron or the LORD in eight verses (14:2 "
    "to 17:10), and the forty years are set at 14:33-34. The stages are listed in chapter 33, with \"set out\" in 42 of its verses. "
    "\"As the LORD "
    "had commanded Moses\" closes an act in 12 verses (1:19 to 36:10). Balaam \"lifted up an oracle\" seven times (23:7 to 24:23). The book "
    "ends on \"the plains of Moab\", named in nine verses (22:1 to 36:13). Boxes are to scale in verses within their row (a box too "
    "short for its name is widened), and the strip at the foot is the whole book, to scale. Tap a box to read it; the phrases are "
    "the Berean Standard Bible's.",
    [{"label": "Numbered at Sinai", "short": "Sinai", "quote": "\"603,550\" (1:46, 2:32)", "end": "10:10",
      "blocks": [("The first count", "1:1", "second month of the second year"), ("The camp", "2:1", "Then the LORD said to Moses and Aaron"),
                 ("Levites", "3:1", "account of Aaron and Moses"), ("Purity, vows", "5:1", "Then the LORD said to Moses"),
                 ("Gifts", "7:1", "finished setting up the tabernacle"), ("Lamps", "8:1", "Then the LORD said to Moses"),
                 ("Passover", "9:1", "first month of the second year")],
      "brackets": [("\"as the LORD had commanded Moses\"", 0, 6, "1:19 1:54 2:33 4:49 8:3 8:22 9:5", "as the LORD had commanded Moses")]},
     {"label": "Sinai to Kadesh", "short": "Rebellions", "quote": "\"grumbled against Moses and Aaron\" (14:2, 16:41)", "end": "19:22",
      "blocks": [("Set out", "10:11", "twentieth day of the second month"), ("Complaint", "11:1", "complain"), ("Miriam", "12:1", "criticized Moses"),
                 ("Spies", "13:1", "And the LORD said to Moses"), ("Weeping", "14:1", "wept", "accent"), ("Laws", "15:1", "Then the LORD said to Moses"),
                 ("Korah", "16:1", "Korah"), ("The staff", "17:1", "And the LORD said to Moses"), ("Priests", "18:1", "the LORD said to Aaron")],
      "brackets": [("\"grumble\"", 4, 7, "14:2 14:27 14:29 14:36 16:11 16:41 17:5 17:10", "grumbl")]},
     {"label": "Kadesh to Moab", "short": "Journey", "quote": "\"set out\" (20:22, 21:4, 21:10)", "end": "21:35",
      "blocks": [("Kadesh", "20:1", "Kadesh"), ("Mount Hor", "20:22", "set out from Kadesh"), ("Arad", "21:1", "king of Arad"),
                 ("The snake", "21:4", "set out from Mount Hor"), ("Oboth", "21:10", "set out and camped"), ("Sihon", "21:21", "Sihon"),
                 ("Og", "21:33", "Og king of Bashan")],
      "see": [("Jesus speaks of the snake Moses lifted up (21:9)", "john", "John", "3:14", "lifted up the snake")]},
     {"label": "Balak and Balaam", "short": "Balaam", "quote": "\"lifted up an oracle\" (23:7, 23:18, 24:3, 24:15, 24:20, 24:21, 24:23)", "end": "24:25",
      "blocks": [("Balak", "22:1", "camped in the plains of Moab"), ("The donkey", "22:21", "saddled his donkey"), ("Altars", "23:1", "seven altars"),
                 ("First", "23:7", "lifted up an oracle"), ("Second", "23:18", "lifted up an oracle"), ("Third", "24:3", "lifted up an oracle"),
                 ("Fourth", "24:15", "lifted up an oracle"), ("Three more", "24:20", "lifted up an oracle")],
      "brackets": [("\"lifted up an oracle\"", 3, 7, "23:7 23:18 24:3 24:15 24:20 24:21 24:23", "lifted up an oracle")]},
     {"label": "Numbered again", "short": "Second count", "quote": "\"601,730 in all\" (26:51)", "end": "27:23",
      "blocks": [("Peor", "25:1", "Shittim"), ("The second count", "26:1", "After the plague had ended", "accent"),
                 ("Land by lot", "26:52", "The LORD said to Moses"), ("Zelophehad's daughters", "27:1", "daughters of Zelophehad", "story"),
                 ("Joshua", "27:12", "Then the LORD said to Moses")],
      "brackets": [("\"Take a census\"", 1, 1, "26:2", "census")]},
     {"label": "The plains of Moab", "short": "Moab", "quote": "\"the plains of Moab by the Jordan\" (33:50, 35:1, 36:13)", "end": "36:13",
      "blocks": [("Offerings", "28:1", "Then the LORD said to Moses"), ("Feasts", "29:1", "seventh month"), ("Vows", "30:1", "This is what the LORD has commanded"),
                 ("Midian", "31:1", "And the LORD said to Moses"), ("East bank", "32:1", "Reubenites and Gadites"),
                 ("The stages", "33:1", "These are the journeys"), ("Borders", "34:1", "Then the LORD said to Moses"),
                 ("Cities", "35:1", "Again the LORD spoke"), ("Inheritance", "36:1", "family heads of the clan of Gilead")],
      "brackets": [("\"as the LORD had commanded Moses\"", 3, 8, "31:7 31:31 31:41 36:10", "as the LORD had commanded Moses")]}],
    articles=["numbers-book-of"], refs=["Numbers 1:46", "Numbers 14:33", "Numbers 26:51", "Numbers 33:1"])

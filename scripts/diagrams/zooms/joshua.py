# Joshua: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py joshua
BLURB = "Joshua's own shape: the crossing, the conquest ending in a list of thirty-one kings, the land shared out (seven lots at Shiloh), and two farewells."
ZOOM = zoom("joshua", "Joshua", "joshua-the-book-of", "history", "Joshua: the shape of the book",
    "The shape of the book of Joshua, drawn from its own repeated words. It opens with the charge \"Be strong and courageous\" (1:6, 1:9, 1:18, "
    "10:25); crosses the Jordan; wins the land in battles whose key word is \"devoted to destruction\" (fourteen verses, 2:10 to 10:40) and closes "
    "that part with a list of \"thirty-one kings in all\" (12:24); then shares the land out, first the eastern tribes \"This is what Moses had given\" "
    "(13:15, 13:24, 13:29), then seven lots at Shiloh, each \"came out\" or \"came up\" for a tribe (18:11, 19:1, 19:10, 19:17, 19:24, 19:32, 19:40). "
    "\"Joshua was old\" begins both the share-out (13:1) and the first farewell (23:1), and rest from enemies is told twice, \"the LORD gave them rest\" (21:44) and \"given Israel rest\" (23:1). Three verses say a people was left because Israel did not or could not \"drive out\" them (13:13, 15:63, 16:10). Boxes are to scale in verses "
    "within their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. Tap a box to read it; "
    "the phrases are the Berean Standard Bible's.",
    [{"see": [("Rahab hid the spies and was spared (6:25); \"By faith ... Rahab ... did not perish\"", "hebrews", "Hebrews", "11:31", "did not perish")],
      "label": "Charge and crossing", "short": "Crossing", "quote": "\"Be strong and courageous\" (1:6, 1:9, 1:18)", "end": "5:15",
      "blocks": [("The charge", "1:1", "death of His servant Moses"), ("Two spies", "2:1", "two spies"),
                 ("Across the Jordan", "3:1", "Joshua got up", "accent"), ("Twelve stones", "4:1", "finished crossing"),
                 ("Gilgal", "5:2", "circumcise"), ("The Commander", "5:13", "saw a man standing")],
      "brackets": [("\"Be strong and courageous\"", 0, 0, "1:6 1:9 1:18", "Be strong and courageous")]},
     {"label": "Conquest", "short": "Conquest", "quote": "\"devoted to destruction\" (6:18, 6:21, 7:1, 8:26, 10:28, 10:35)", "end": "12:24",
      "blocks": [("Jericho", "6:1", "Jericho was tightly shut up"), ("Achan", "7:1", "acted unfaithfully", "accent"),
                 ("Ai", "8:1", "Do not be afraid or discouraged"), ("Mount Ebal", "8:30", "built an altar on Mount Ebal"),
                 ("Gibeon", "9:1", "all the kings west of the Jordan"), ("Five kings", "10:1", "Adoni-zedek"),
                 ("Northern kings", "11:1", "Jabin king of Hazor"), ("Kings listed", "12:1", "these are the kings of the land")],
      "brackets": [("\"Devoted to destruction\"", 0, 5, "6:18 6:21 7:1 7:11 7:12 7:13 7:15 8:26 10:28 10:35 10:37 10:39 10:40", "devoted to destruction")]},
     {"label": "The land shared out", "short": "Shared", "quote": "\"This is what Moses had given\" (13:15, 13:24, 13:29)", "end": "17:18",
      "blocks": [("Land that remains", "13:1", "Joshua was old"), ("Reuben", "13:15", "This is what Moses had given"),
                 ("Gad", "13:24", "This is what Moses had given"), ("Half of Manasseh", "13:29", "This is what Moses had given"),
                 ("Caleb", "14:6", "Caleb son of Jephunneh"), ("Judah", "15:1", "allotment for the clans of the tribe of Judah"),
                 ("Joseph", "16:1", "descendants of Joseph")],
      "brackets": [("\"Did not drive out\"", 0, 6, "13:13 15:63 16:10", "not drive out")]},
     {"label": "Seven lots at Shiloh", "short": "Lots", "quote": "\"The first lot came up\" (18:11); \"The second lot came out\" (19:1)", "end": "19:51",
      "blocks": [("Shiloh", "18:1", "assembled at Shiloh"), ("Benjamin", "18:11", "lot came up"), ("Simeon", "19:1", "second lot"),
                 ("Zebulun", "19:10", "third lot"), ("Issachar", "19:17", "fourth lot"), ("Asher", "19:24", "fifth lot"),
                 ("Naphtali", "19:32", "sixth lot"), ("Dan", "19:40", "seventh lot"), ("Joshua's town", "19:49", "finished distributing")],
      "brackets": [("Seven lots, each \"came out\" or \"came up\"", 1, 7, "18:11 19:1 19:10 19:17 19:24 19:32 19:40", "lot came")]},
     {"label": "Refuge, Levites, rest", "short": "Rest", "quote": "\"cities of refuge\" (20:2); \"the LORD gave them rest\" (21:44)", "end": "21:45",
      "blocks": [("Cities of refuge", "20:1", "the LORD said to Joshua"), ("Cities for the Levites", "21:1", "family heads of the Levites"),
                 ("Every promise fulfilled", "21:43", "all the land He had sworn", "hope")],
      "brackets": [("\"Not one of all the LORD's good promises ... had failed\"", 2, 2, "21:45", "Not one of all the LORD")]},
     {"label": "The altar by the Jordan", "short": "Altar", "quote": "\"a witness\" (22:27, 22:28, 22:34)", "end": "22:34",
      "blocks": [("Sent home", "22:1", "Joshua summoned the Reubenites"), ("The altar", "22:10", "imposing altar"),
                 ("Phinehas sent", "22:13", "Phinehas son of Eleazar"), ("Their answer", "22:21", "answered the leaders"),
                 ("Witness", "22:34", "named the altar Witness")],
      "brackets": [("\"A witness\" between the tribes", 3, 4, "22:27 22:28 22:34", "a witness")]},
     {"label": "Two farewells", "short": "Farewells", "quote": "\"Joshua was old\" (23:1); \"Joshua assembled all the tribes\" (24:1)", "end": "24:33",
      "blocks": [("First farewell", "23:1", "Joshua was old"), ("Shechem", "24:1", "Joshua assembled all the tribes"),
                 ("Choose", "24:14", "fear the LORD and serve Him", "accent"), ("The stone", "24:25", "made a covenant"),
                 ("Joshua dies", "24:29", "Joshua son of Nun, the servant of the LORD, died")],
      "brackets": [("\"We will serve the LORD\"", 2, 2, "24:15 24:21 24:24", "We will serve the LORD")]}],
    articles=["joshua-the-book-of", "joshua"], refs=["Joshua 1:9", "Joshua 6:20", "Joshua 21:45", "Joshua 24:15"])

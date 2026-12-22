# Ruth: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py ruth
BLURB = "Ruth's own shape: four chapters, four places (the road from Moab, the barley field, the threshing floor, the city gate), and a line of ten names that ends at David."
ZOOM = zoom("ruth", "Ruth", "ruth-book-of", "history", "Ruth: the shape of the book",
    "The shape Ruth gave her story, drawn from its own places and repeated words. Each of the four chapters is one scene in one place, and "
    "a closing list of names follows the last. The road from Moab ends at Bethlehem \"at the beginning of the barley harvest\" (1:22); the "
    "second scene is the field, where Ruth went to \"glean\" (2:2; the word comes in nine verses of the chapter) until the barley and "
    "wheat harvests were finished; the third is the threshing floor (3:2, 3:3, 3:6, 3:14); the fourth is the gate (4:1, 4:10, 4:11). "
    "From 2:20 on, the next of kin is named a \"kinsman-redeemer\" (eight verses, 2:20 to 4:14). "
    "The book ends with \"the generations of Perez\": ten names, from Perez to David (4:18\u201322). "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, "
    "to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Moab and the road home", "short": "Road", "quote": "\"Naomi heard in Moab\" (1:6); \"they arrived in Bethlehem\" (1:22)", "end": "1:22",
      "blocks": [("Famine", "1:1", "there was a famine"), ("Three deaths", "1:3", "Elimelech died"),
                 ("Naomi turns for home", "1:6", "heard in Moab"), ("Ruth clings", "1:14", "Ruth clung"),
                 ("Bethlehem", "1:19", "entered Bethlehem")],
      "brackets": [("\"Empty\": \"the LORD has brought me back empty\"", 4, 4, "1:21", "brought me back empty")]},
     {"label": "The barley field", "short": "Field", "quote": "\"glean\" (2:2, 2:3, 2:7, 2:8, 2:15, 2:17, 2:18, 2:19, 2:23)", "end": "2:23",
      "blocks": [("A relative", "2:1", "Boaz"), ("Boaz arrives", "2:4", "Boaz arrived"),
                 ("\"My daughter\"", "2:8", "Listen, my daughter"), ("Mealtime", "2:14", "At mealtime"),
                 ("Evening", "2:17", "until evening"), ("Harvests end", "2:23", "harvests were finished")],
      "brackets": [("Ruth \"gleaned\", from asking to the end of both harvests", 0, 5, "2:2 2:3 2:7 2:8 2:15 2:17 2:18 2:19 2:23", "glean")]},
     {"label": "The threshing floor", "short": "Floor", "quote": "\"threshing floor\" (3:2, 3:3, 3:6, 3:14)", "end": "3:18",
      "blocks": [("Naomi's plan", "3:1", "seek a resting place for you"), ("Ruth goes down", "3:6", "went down to the threshing floor"),
                 ("At midnight", "3:8", "At midnight"), ("A nearer redeemer", "3:12", "a redeemer nearer than I", "accent"),
                 ("Six measures", "3:15", "six measures of barley")],
      "brackets": [("\"Kinsman-redeemer\" named in the night", 2, 3, "3:9 3:12", "kinsman-redeemer")]},
     {"label": "The gate", "short": "Gate", "quote": "\"Boaz went to the gate\" (4:1)", "end": "4:17",
      "blocks": [("Boaz at the gate", "4:1", "went to the gate"), ("Ten elders", "4:2", "ten of the elders"),
                 ("The sandal", "4:7", "remove his sandal"), ("\"You are witnesses\"", "4:9", "You are witnesses"),
                 ("Obed is born", "4:13", "gave birth to a son", "hope")],
      "brackets": [("\"Kinsman-redeemer\" at the gate", 0, 4, "4:1 4:3 4:6 4:8 4:14", "kinsman-redeemer")]},
     {"label": "The line to David", "short": "Line", "quote": "\"these are the generations of Perez\" (4:18)", "end": "4:22",
      "blocks": [("Generations of Perez", "4:18", "generations of Perez"), ("Jesse the father of David", "4:22", "Jesse was the father of David", "hope")],
      "see": [("Matthew names Boaz, Ruth and Obed in Jesus' genealogy", "matthew", "Matthew", "1:5", "Boaz the father of Obed by Ruth")]}],
    articles=["ruth-book-of", "ruth"], refs=["Ruth 1:16", "Ruth 3:12", "Ruth 4:14", "Ruth 4:22"])

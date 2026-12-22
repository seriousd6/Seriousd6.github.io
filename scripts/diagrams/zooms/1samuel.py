# 1 Samuel: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 1samuel
BLURB = "1 Samuel's own shape: Eli's house and the ark, the people's demand for a king, Saul rejected, and David chosen, hunted until Saul dies on Mount Gilboa."
ZOOM = zoom("1samuel", "1 Samuel", "samuel-books-of", "history", "1 Samuel: the shape of the book",
    "The shape 1 Samuel gives itself, drawn from its own repeated words. Three turns are the book's own: the people ask for \"a king\" (8:5) and "
    "the LORD says they have \"rejected Me as their king\" (8:7); Samuel tells Saul that \"He has rejected you as king\" (15:23, 15:26), the LORD "
    "regrets that He made Saul king (15:11, 15:35), while Samuel says the Glory of Israel \"does not lie or change His mind\" (15:29); the LORD says \"I have rejected him as king over Israel\" (16:1); and Samuel anoints David, "
    "\"and the Spirit of the LORD rushed upon David from that day forward\" (16:13). Twice David has Saul in his hand and spares \"the LORD's "
    "anointed\" (six verses: 24:6, 24:10, 26:9, 26:11, 26:16, 26:23). The women's song \"Saul has slain his thousands\" is sung or quoted three times "
    "(18:7, 21:11, 29:5), and \"the Philistines gathered\" their forces twice, once before the fight with Goliath (17:1) and once before the last battle of Saul (28:1). "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, "
    "to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Eli, Samuel, the ark", "short": "Ark", "quote": "\"the ark of God\" (4:11, 4:17, 5:1, 5:10)", "end": "7:17",
      "blocks": [("Hannah", "1:1", "Elkanah"), ("Eli's sons", "2:12", "sons of Eli were wicked"),
                 ("Samuel called", "3:1", "the boy Samuel"), ("The ark taken", "4:1", "camped at Ebenezer"),
                 ("Ark returns", "5:1", "captured the ark of God")],
      "brackets": [("\"The ark of God\" taken", 3, 4, "4:11 4:13 4:17 4:18 4:21 4:22 5:1 5:10", "ark of God")]},
     {"label": "The people ask for a king", "short": "Asking", "quote": "\"appoint a king to judge us\" (8:5)", "end": "12:25",
      "blocks": [("The demand", "8:1", "Samuel grew old"), ("Saul seeks", "9:1", "Kish"),
                 ("Anointed", "10:1", "flask of oil"), ("Mizpah", "10:17", "summoned the people"),
                 ("Jabesh", "11:1", "Nahash"), ("Farewell", "12:1", "set over you a king")],
      "brackets": [("\"Rejected\"", 0, 3, "8:7 10:19", "rejected")]},
     {"label": "Saul rejected", "short": "Saul", "quote": "\"He has rejected you as king\" (15:23, 15:26)", "end": "15:35",
      "blocks": [("Saul reigns", "13:1", "became king"), ("Jonathan's raid", "14:1", "cross over to the Philistine outpost"),
                 ("Amalek", "15:1", "sent me to anoint you king"), ("Rejected", "15:10", "the word of the LORD came to Samuel", "accent")],
      "brackets": [("\"He has rejected you as king\"", 3, 3, "15:23 15:26", "rejected you as king")]},
     {"label": "David chosen, Saul afraid", "short": "David", "quote": "\"the Spirit of the LORD rushed upon David\" (16:13)", "end": "20:42",
      "blocks": [("Anointed", "16:1", "rejected him as king", "accent"), ("In Saul's court", "16:14", "departed from Saul"),
                 ("Goliath", "17:1", "Philistines gathered"), ("The song", "18:1", "knit together"),
                 ("Saul afraid", "18:12", "afraid of David"), ("Saul seeks his life", "19:1", "kill David")],
      "brackets": [("\"The Spirit of the LORD rushed upon David\"", 0, 0, "16:13", "Spirit of the LORD rushed upon David"),
                   ("\"The LORD was with David\"", 4, 4, "18:12 18:14 18:28", "the LORD was with")]},
     {"label": "David hunted, Saul spared", "short": "Hunted", "quote": "\"the LORD's anointed\" (24:6, 24:10, 26:9, 26:11, 26:16, 26:23)", "end": "26:25",
      "blocks": [("Nob", "21:1", "Nob"), ("Adullam", "22:1", "cave of Adullam"), ("Keilah", "23:1", "Keilah"),
                 ("En-gedi", "24:1", "En-gedi"), ("Samuel dies; Nabal", "25:1", "Samuel died"), ("The Ziphites", "26:1", "Ziphites")],
      "brackets": [("\"David inquired of the LORD\"", 1, 2, "22:10 23:2 23:4", "inquired of the LORD"),
                   ("\"The LORD's anointed\"", 3, 5, "24:6 24:10 26:9 26:11 26:16 26:23", "the LORD's anointed")]},
     {"label": "Philistines, Gilboa", "short": "Gilboa", "quote": "\"the Philistines gathered\" (28:1); \"Saul ... died\" (31:6)", "end": "31:13",
      "blocks": [("David with Achish", "27:1", "land of the Philistines"), ("Philistines gather", "28:1", "Philistines gathered"),
                 ("The medium at Endor", "28:3", "mediums"), ("Sent back", "29:1", "Aphek"), ("Ziklag", "30:1", "Ziklag"),
                 ("Mount Gilboa", "31:1", "Mount Gilboa", "accent")],
      "brackets": [("\"Inquired of the LORD\"", 2, 4, "28:6 30:8", "inquired of the LORD")]}],
    articles=["samuel-books-of"], refs=["1 Samuel 8:7", "1 Samuel 15:23", "1 Samuel 16:13", "1 Samuel 24:6"])

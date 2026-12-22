# Colossians: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py colossians
BLURB = "Colossians' own shape: thanks and prayer, the Son over all, \"continue to walk in Him\", raised with Christ, the household and Paul's own hand."
ZOOM = zoom("colossians", "Colossians", "colossians-epistle-to-the", "paul", "Colossians: the shape of the book",
    "The shape Paul gave his letter, drawn from its own words. It opens with thanks and prayer, then tells who the Son is and what He has done (1:15 to 2:5). "
    "At 2:6 Paul turns: \"just as you have received Christ Jesus as Lord, continue to walk in Him\". \"Therefore\" marks five turns (2:6, 2:16, 3:1, 3:5, 3:12), "
    "and \"walk\" is in three verses (1:10, 2:6, 3:7). The household rules (3:18 to 4:1) are drawn as their own row. The letter closes with news and greetings, "
    "and Paul's own hand: \"This greeting is in my own hand\" (4:18). "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, "
    "to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Thanks and prayer", "short": "Thanks", "quote": "\"We always thank God\" (1:3)", "end": "1:14",
      "blocks": [("Greeting", "1:1", "Paul, an apostle"), ("Thanks", "1:3", "We always thank God"), ("Prayer", "1:9", "not stopped praying for you"),
                 ("Rescued", "1:12", "giving thanks to the Father")]},
     {"label": "The Son over all", "short": "The Son", "quote": "\"The Son is the image of the invisible God\" (1:15)", "end": "2:5",
      "blocks": [("Image of the invisible God", "1:15", "image of the invisible God", "accent"), ("Reconciled", "1:21", "Once you were alienated"), ("Paul's sufferings", "1:24", "I rejoice in my sufferings"),
                 ("His struggle", "2:1", "I want you to know")]},
     {"label": "Walk in Him", "short": "Walk in Him", "quote": "\"continue to walk in Him\" (2:6)", "end": "2:23",
      "blocks": [("\"Walk in Him\"", "2:6", "continue to walk in Him", "accent"), ("Captive", "2:8", "takes you captive"), ("Made alive", "2:13", "made you alive with Christ"),
                 ("No judging", "2:16", "let no one judge you"), ("Died with Christ", "2:20", "died with Christ")],
      "brackets": [("\"Therefore\"", 0, 0, "2:6", "Therefore"), ("\"Therefore\"", 3, 3, "2:16", "Therefore")]},
     {"label": "Raised with Christ", "short": "Raised", "quote": "\"since you have been raised with Christ\" (3:1)", "end": "3:17",
      "blocks": [("Raised", "3:1", "raised with Christ", "accent"), ("Put to death", "3:5", "Put to death, therefore"), ("The old self", "3:9", "taken off the old self"),
                 ("Clothe yourselves", "3:12", "clothe yourselves"), ("Give thanks", "3:15", "be thankful")],
      "brackets": [("\"Therefore\"", 0, 0, "3:1", "Therefore"), ("\"therefore\"", 1, 1, "3:5", "therefore"), ("\"Therefore\"", 3, 3, "3:12", "Therefore")]},
     {"label": "The household", "short": "Household", "quote": "\"Wives, submit to your husbands\" (3:18)", "end": "4:1",
      "blocks": [("Wives", "3:18", "Wives, submit"), ("Husbands", "3:19", "Husbands, love your wives"), ("Children", "3:20", "Children, obey"),
                 ("Fathers", "3:21", "Fathers, do not provoke"), ("Slaves", "3:22", "Slaves, obey"), ("Masters", "4:1", "Masters, supply")]},
     {"label": "Prayer and greetings", "short": "Closing", "quote": "\"This greeting is in my own hand\" (4:18)", "end": "4:18",
      "blocks": [("Devote to prayer", "4:2", "Devote yourselves to prayer"), ("Tychicus", "4:7", "Tychicus"), ("Epaphras", "4:12", "Epaphras, who is one of you"),
                 ("Laodicea", "4:16", "read in the church of the Laodiceans"), ("His own hand", "4:18", "in my own hand", "accent")]}],
    articles=["colossians-epistle-to-the"], refs=["Colossians 1:15", "Colossians 2:6", "Colossians 3:1", "Colossians 4:18"])

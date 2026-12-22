# Ephesians: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py ephesians
BLURB = "Ephesians' own shape: what God has done in Christ, one new people, then five times \"walk\", the household and the armor."
ZOOM = zoom("ephesians", "Ephesians", "ephesians-epistle-to-the", "paul", "Ephesians: the shape of the book",
    "The shape Paul gave his letter, drawn from its own words. Chapters 1 to 3 tell what God has done, \"in Christ\" or \"in Him\" "
    "(\"in Christ\" is in fourteen verses of the letter, \"in Him\" in nine), and close with a doxology (3:20-21). Then at 4:1 Paul turns: "
    "\"I urge you to walk in a manner worthy of the calling you have received\". The word \"walk\" is in six verses; five of them, 4:1, 4:17, 5:2, 5:8 and 5:15, "
    "run through the walking section (the sixth, 2:2, is the old way, \"in which you used to walk\"). The household rules (5:21 to 6:9) are drawn as their own row, and the letter closes with the armor and "
    "\"Finally, be strong in the Lord\" (6:10). Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, "
    "to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "What God has done", "short": "Blessing", "quote": "\"Blessed be the God and Father of our Lord Jesus Christ\" (1:3)", "end": "2:10",
      "blocks": [("Greeting", "1:1", "Paul, an apostle"), ("Blessed be God", "1:3", "Blessed be the God", "accent"), ("Prayer", "1:15", "ever since I heard"),
                 ("Dead in sin", "2:1", "dead in your trespasses"), ("But God", "2:4", "rich in mercy", "hope")],
      "brackets": [("\"in Christ\"", 0, 3, "1:1 1:3 1:9 1:10 1:12 1:20 2:6 2:7 2:10", "in Christ")]},
     {"label": "One new people", "short": "One people", "quote": "\"Therefore remember\" (2:11); \"Therefore you are no longer strangers\" (2:19)", "end": "3:21",
      "blocks": [("Remember", "2:11", "Therefore remember"), ("Strangers no longer", "2:19", "no longer strangers"), ("\"I, Paul\"", "3:1", "I, Paul"),
                 ("On bended knee", "3:14", "I bow my knees"), ("Doxology", "3:20", "able to do immeasurably more", "accent")],
      "brackets": [("\"mystery\"", 2, 2, "3:3 3:4 3:6 3:9", "mystery")]},
     {"label": "The walk", "short": "Walk", "quote": "\"I urge you to walk in a manner worthy\" (4:1); \"walk in love\" (5:2)", "end": "5:20",
      "blocks": [("\"Walk worthy\"", "4:1", "I urge you to walk", "accent"), ("Not as Gentiles", "4:17", "no longer walk"), ("Put off falsehood", "4:25", "put off falsehood"),
                 ("Imitators", "5:1", "Be imitators of God"), ("Light", "5:8", "Walk as children of light"), ("Wise", "5:15", "how you walk")],
      "brackets": [("\"walk\"", 0, 5, "4:1 4:17 5:2 5:8 5:15", "walk")]},
     {"label": "The household", "short": "Household", "quote": "\"Submit to one another out of reverence for Christ\" (5:21)", "end": "6:9",
      "blocks": [("Submit", "5:21", "Submit to one another"), ("Wives", "5:22", "Wives, submit"), ("Husbands", "5:25", "Husbands, love your wives"), ("Children", "6:1", "Children, obey"),
                 ("Fathers", "6:4", "Fathers, do not provoke"), ("Slaves", "6:5", "Slaves, obey"), ("Masters", "6:9", "masters, do the same")]},
     {"label": "Stand firm", "short": "Armor", "quote": "\"Finally, be strong in the Lord\" (6:10)", "end": "6:24",
      "blocks": [("\"Finally\"", "6:10", "Finally, be strong", "accent"), ("The armor", "6:11", "full armor of God"), ("Pray", "6:18", "Pray in the Spirit"),
                 ("Tychicus", "6:21", "Tychicus"), ("Peace", "6:23", "Peace to the brothers")]}],
    articles=["ephesians-epistle-to-the"], refs=["Ephesians 1:3", "Ephesians 3:20", "Ephesians 4:1", "Ephesians 6:10"])

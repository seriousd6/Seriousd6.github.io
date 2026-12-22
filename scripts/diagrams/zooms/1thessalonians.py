# 1 Thessalonians: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 1thessalonians
BLURB = "1 Thessalonians' own shape: thanks and a report, Paul's visit, \"Finally, brothers\" and \"Now about\", and the Lord's coming in every chapter."
ZOOM = zoom("1thessalonians", "1 Thessalonians", "thessalonians-first-epistle-to-the", "paul", "1 Thessalonians: the shape of the book",
    "The shape Paul gave his letter, drawn from its own repeated words. It opens with thanks and a report, looks back on his visit, then turns "
    "at \"Finally, brothers\" (4:1) to \"Now about\" (4:9, 5:1). The Lord's return is named in every chapter: \"await His Son from heaven\" (1:10), "
    "\"at His coming\" (2:19), \"at the coming of our Lord Jesus\" (3:13), \"the coming of the Lord\" (4:15) and "
    "\"at the coming of our Lord Jesus Christ\" (5:23). Boxes are to scale in verses within their row (a box too short for its name is widened), "
    "and the strip at the foot is the whole book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Greeting, thanks, report", "short": "Thanks", "quote": "\"We always thank God for all of you\" (1:2)", "end": "1:10",
      "blocks": [("Greeting", "1:1", "Paul, Silvanus, and Timothy"), ("Thanks", "1:2", "We always thank God"), ("Gospel in power", "1:5", "not only in word"),
                 ("Imitators", "1:6", "imitators of us"), ("Turned to God", "1:9", "turned to God from idols", "hope")],
      "brackets": [("The Lord's coming (1)", 4, 4, "1:10", "await His Son from heaven")]},
     {"label": "Paul's visit, and Timothy", "short": "Visit", "quote": "\"You yourselves know, brothers\" (2:1)", "end": "3:13",
      "blocks": [("Our visit", "2:1", "You yourselves know"), ("Gentle, father-like", "2:7", "nursing mother"), ("The word of God", "2:13", "the word of God that you heard"),
                 ("Torn away", "2:17", "torn away from you"), ("Timothy sent", "3:1", "bear it no longer"),
                 ("Good news", "3:6", "Timothy has returned"), ("Prayer", "3:11", "direct our way to you")],
      "brackets": [("\"at His coming\"", 3, 3, "2:19", "at His coming"), ("\"at the coming\"", 6, 6, "3:13", "at the coming")]},
     {"label": "Finally, brothers", "short": "Finally", "quote": "\"Finally, brothers, we ask and encourage you\" (4:1)", "end": "4:18",
      "blocks": [("Holiness", "4:1", "Finally, brothers"), ("Love", "4:9", "Now about brotherly love"), ("Those who sleep", "4:13", "uninformed about those who sleep", "accent")],
      "brackets": [("\"the coming of the Lord\"", 2, 2, "4:15", "coming of the Lord")]},
     {"label": "Now about the times", "short": "The Day", "quote": "\"Now about the times and seasons, brothers\" (5:1)", "end": "5:22",
      "blocks": [("The Day of the Lord", "5:1", "Now about the times and seasons"), ("Sons of the day", "5:4", "not in the darkness"), ("Together", "5:12", "we ask you, brothers"),
                 ("Rejoice, pray", "5:16", "Rejoice at all times")]},
     {"label": "Prayer, closing", "short": "Close", "quote": "\"at the coming of our Lord Jesus Christ\" (5:23)", "end": "5:28",
      "blocks": [("Prayer for holiness", "5:23", "God of peace Himself", "hope"), ("Greetings", "5:25", "pray for us as well"), ("Grace", "5:28", "The grace of our Lord")],
      "brackets": [("The Lord's coming (5)", 0, 0, "5:23", "coming of our Lord Jesus Christ")]}],
    articles=["thessalonians-first-epistle-to-the"], refs=["1 Thessalonians 1:10", "1 Thessalonians 4:16", "1 Thessalonians 5:2", "1 Thessalonians 5:23"])

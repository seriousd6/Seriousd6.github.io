# 2 Timothy: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 2timothy
BLURB = "2 Timothy's own shape: thanks, a call to suffer like a soldier, \"I charge you\", and Paul's last requests, from prison."
ZOOM = zoom("2timothy", "2 Timothy", "timothy-second-epistle-to", "paul", "2 Timothy: the shape of the book",
    "The shape Paul gave his letter, drawn from its own repeated words. Paul writes in chains (1:8, 2:9) and turns to Timothy again and again: "
    "\"You therefore, my child\" (2:1), \"You, however\" (3:10), \"But as for you\" (3:14), \"But you\" (4:5). "
    "The words \"ashamed\" and \"unashamed\" fall in four verses (1:8, 1:12, 1:16, 2:15), \"This is a trustworthy saying\" once (2:11), "
    "\"I charge you\" once (4:1), and \"Make every effort\" three times (2:15, 4:9, 4:21). "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. "
    "Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Thanks, not ashamed", "short": "Thanks", "quote": "\"I thank God\" (1:3)", "end": "1:18",
      "blocks": [("Greeting", "1:1", "an apostle of Christ Jesus"), ("Thanks", "1:3", "I thank God"), ("Fan into flame", "1:6", "fan into flame"),
                 ("Not ashamed", "1:8", "do not be ashamed"), ("Guard the treasure", "1:13", "pattern of sound teaching"), ("Onesiphorus", "1:15", "deserted me")],
      "brackets": [("\"ashamed\"", 3, 5, "1:8 1:12 1:16", "ashamed")]},
     {"label": "Be strong, soldier", "short": "Strong", "quote": "\"You therefore, my child, be strong\" (2:1)", "end": "2:26",
      "blocks": [("Be strong", "2:1", "You therefore, my child"), ("Remember Jesus", "2:8", "Remember Jesus Christ"), ("The workman", "2:14", "Remind the believers"),
                 ("A servant", "2:20", "A large house")],
      "brackets": [("\"This is a trustworthy saying\"", 1, 1, "2:11", "This is a trustworthy saying")]},
     {"label": "The last days", "short": "Last days", "quote": "\"In the last days terrible times will come\" (3:1)", "end": "3:17",
      "blocks": [("Terrible times", "3:1", "In the last days"), ("Jannes and Jambres", "3:8", "Jannes and Jambres"), ("You, however", "3:10", "You, however, have observed"),
                 ("Continue", "3:14", "But as for you, continue"), ("All Scripture", "3:16", "God-breathed")]},
     {"label": "I charge you", "short": "Charge", "quote": "\"I charge you in the presence of God\" (4:1)", "end": "4:8",
      "blocks": [("I charge you", "4:1", "I charge you in the presence of God", "accent"), ("Itching ears", "4:3", "itching ears"), ("But you", "4:5", "But you, be sober"),
                 ("Poured out", "4:6", "poured out like a drink offering"), ("The crown", "4:8", "crown of righteousness", "hope")],
      "brackets": [("\"I have fought the good fight\"", 3, 3, "4:7", "fought the good fight")]},
     {"label": "Requests and greetings", "short": "Last words", "quote": "\"Make every effort to come to me\" (4:9, 4:21)", "end": "4:22",
      "blocks": [("Come quickly", "4:9", "Make every effort to come to me quickly"), ("First defense", "4:16", "At my first defense"), ("Rescued", "4:18", "will rescue me", "hope"),
                 ("Greetings", "4:19", "Greet Prisca")]}],
    articles=["timothy-second-epistle-to"], refs=["2 Timothy 1:8", "2 Timothy 3:16", "2 Timothy 4:1", "2 Timothy 4:7"])

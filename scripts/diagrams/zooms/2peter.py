# 2 Peter: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 2peter
BLURB = "2 Peter's own shape: a promise to remind, a chapter on false teachers, and a last chapter that turns four times at \"Beloved\" to the Day of the Lord."
ZOOM = zoom("2peter", "2 Peter", "peter-second-epistle-of", "general", "2 Peter: the shape of the book",
    "The shape Peter gave his letter, drawn from its own repeated words. He names himself \"Simon Peter\" in 1:1. Twice he speaks of reminding: "
    "\"I will always remind you\" (1:12) and \"reminders\" (3:1). The middle chapter is about false teachers (2:1; 2:3), and after the "
    "examples of the angels and the flood (2:4; 2:5) he twice says \"These men\" of them (2:12; 2:17). The last chapter turns four times at "
    "\"Beloved\" (3:1; 3:8; 3:14; 3:17) and names \"the Day of the Lord\" (3:10). Boxes are to scale in verses within their row (a box too short "
    "for its name is widened), and the strip at the foot is the whole book, to scale. Tap a box to read it; the phrases are the Berean "
    "Standard Bible's.",
    [{"label": "Add to your faith", "short": "Faith", "quote": "\"make every effort to add to your faith\" (1:5)", "end": "1:11",
      "blocks": [("Greeting", "1:1", "Simon Peter"), ("Divine power", "1:3", "divine power"), ("Add to faith", "1:5", "add to your faith"),
                 ("Make it sure", "1:10", "make your calling and election sure")]},
     {"see": [("Peter recalls the voice on the mountain", "matthew", "Matthew", "17:5", "This is My beloved Son")],
     "label": "I will remind you", "short": "Remind", "quote": "\"I will always remind you of these things\" (1:12)", "end": "1:21",
      "blocks": [("Remind", "1:12", "always remind you", "accent"), ("My departure", "1:14", "laid aside"), ("Eyewitnesses", "1:16", "cleverly devised fables"),
                 ("The prophets' word", "1:19", "word of the prophets")]},
     {"label": "False teachers", "short": "False", "quote": "\"there will be false teachers among you\" (2:1)", "end": "2:22",
      "blocks": [("Teachers", "2:1", "false teachers"), ("Angels", "2:4", "did not spare the angels"), ("Flood", "2:5", "did not spare the ancient world"),
                 ("Sodom; Lot", "2:6", "Sodom and Gomorrah"), ("These men", "2:12", "These men are like irrational animals"),
                 ("Balaam", "2:15", "Balaam"), ("These men", "2:17", "These men are springs without water"), ("Turned back", "2:20", "escaped the corruption")],
      "brackets": [("\"did not spare\"", 1, 2, "2:4 2:5", "did not spare"), ("\"These men\"", 4, 6, "2:12 2:17", "These men")]},
     {"label": "Beloved; the Day", "short": "The Day", "quote": "\"Beloved, ...\" (3:1, 3:8, 3:14, 3:17)", "end": "3:18",
      "blocks": [("Beloved", "3:1", "Beloved, this is now my second letter"), ("Scoffers", "3:3", "scoffers will come"),
                 ("Beloved", "3:8", "Beloved, do not let this one thing"), ("The Day of the Lord", "3:10", "Day of the Lord will come like a thief", "accent"),
                 ("Beloved", "3:14", "Therefore, beloved"), ("Beloved", "3:17", "Therefore, beloved, since you already know"),
                 ("Grow", "3:18", "grow in the grace and knowledge", "hope")],
      "brackets": [("\"Beloved\"", 0, 5, "3:1 3:8 3:14 3:17", "eloved")]}],
    articles=["peter-second-epistle-of"], refs=["2 Peter 1:12", "2 Peter 2:1", "2 Peter 3:10", "2 Peter 3:18"])

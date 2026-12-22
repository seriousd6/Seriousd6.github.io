# Titus: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py titus
BLURB = "Titus's own shape: elders for Crete, what to teach each group, and \"Savior\" twice in every chapter."
ZOOM = zoom("titus", "Titus", "titus-epistle-to", "paul", "Titus: the shape of the book",
    "The shape Paul gave his letter, drawn from its own repeated words. Three parts, one a chapter: elders and those who contradict "
    "(chapter 1), what Titus is to speak to each group (chapter 2), and a call to good works and to avoid quarrels (chapter 3). "
    "\"Savior\" stands twice in every chapter, six times in all (1:3, 1:4, 2:10, 2:13, 3:4, 3:6). Two statements of what God has done are "
    "marked by one word, \"appeared\" (2:11, 3:4), and \"This saying is trustworthy\" (3:8) follows the second. "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. "
    "Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Greeting, elders in Crete", "short": "Elders", "quote": "\"appoint elders in every town\" (1:5)", "end": "1:16",
      "blocks": [("Greeting", "1:1", "Paul, a servant of God"), ("Appoint elders", "1:5", "appoint elders in every town"), ("Those who contradict", "1:10", "many are rebellious"),
                 ("Cretans", "1:12", "Cretans are always liars")],
      "brackets": [("\"Savior\"", 0, 0, "1:3 1:4", "Savior")]},
     {"label": "What Titus is to speak", "short": "Speak", "quote": "\"speak the things that are consistent with sound doctrine\" (2:1)", "end": "2:15",
      "blocks": [("Sound doctrine", "2:1", "speak the things that are consistent with sound doctrine"), ("Each age", "2:2", "Older men are to be temperate"), ("Slaves", "2:9", "Slaves are to submit"),
                 ("Grace appeared", "2:11", "the grace of God has appeared", "accent"), ("Speak these", "2:15", "Speak these things")],
      "brackets": [("\"Savior\"", 2, 3, "2:10 2:13", "Savior")]},
     {"label": "Good works, no quarrels", "short": "Works", "quote": "\"This saying is trustworthy\" (3:8)", "end": "3:15",
      "blocks": [("Remind them", "3:1", "Remind the believers"), ("Once foolish", "3:3", "at one time we too were foolish"), ("Kindness appeared", "3:4", "kindness of God our Savior", "accent"),
                 ("Trustworthy", "3:8", "This saying is trustworthy"), ("Avoid quarrels", "3:9", "avoid foolish controversies"), ("Plans, greetings", "3:12", "Artemas or Tychicus")],
      "brackets": [("\"Savior\"", 2, 2, "3:4 3:6", "Savior")]}],
    articles=["titus-epistle-to"], refs=["Titus 1:5", "Titus 2:11", "Titus 3:4", "Titus 3:8"])

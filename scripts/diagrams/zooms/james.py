# James: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py james
BLURB = "James's own shape: a letter that turns at \"my brothers\", from trials and doing the word to faith and works, the tongue, \"Come now\" and patience."
ZOOM = zoom("james", "James", "james-epistle-of", "general", "James: the shape of the book",
    "The shape James gave his letter, drawn from its own repeated words. He names himself in 1:1 and calls his readers \"brothers\" in 15 "
    "verses (1:2; 2:1; 3:1; 5:7 and others); three of the letter's turns open with it. Twice \"Come now\" calls out those who plan and "
    "those who are rich (4:13; 5:1). "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole "
    "book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Trials and the word", "short": "Trials", "quote": "\"Consider it pure joy, my brothers\" (1:2)", "end": "1:27",
      "blocks": [("Greeting", "1:1", "a servant of God"), ("Trials", "1:2", "Consider it pure joy"), ("Wisdom", "1:5", "lacks wisdom"),
                 ("Temptation", "1:13", "When tempted"), ("Quick to listen", "1:19", "quick to listen"),
                 ("Doers of the word", "1:22", "Be doers of the word")]},
     {"see": [("James reads Genesis 15:6, as Paul does", "genesis", "Genesis", "15:6", "Abram believed the LORD")],
     "label": "Favoritism, faith, works", "short": "Faith", "quote": "\"My brothers, ... do not show favoritism\" (2:1)", "end": "2:26",
      "blocks": [("No favoritism", "2:1", "do not show favoritism"), ("The royal law", "2:8", "royal law"),
                 ("Faith and deeds", "2:14", "someone claims to have faith", "accent"), ("Abraham", "2:21", "Abraham justified"),
                 ("Rahab", "2:25", "Rahab")],
      "brackets": [("\"faith without deeds\"", 2, 4, "2:20 2:26", "faith without deeds")]},
     {"label": "The tongue and wisdom", "short": "Tongue", "quote": "\"Not many of you should become teachers, my brothers\" (3:1)", "end": "3:18",
      "blocks": [("Teachers", "3:1", "become teachers"), ("The tongue", "3:5", "the tongue is a small part"),
                 ("Wisdom", "3:13", "Who is wise")]},
     {"label": "Quarrels, \"Come now\"", "short": "Come now", "quote": "\"Come now\" (4:13, 5:1)", "end": "5:6",
      "blocks": [("Quarrels", "4:1", "causes conflicts"), ("Submit to God", "4:7", "Submit yourselves"), ("Do not slander", "4:11", "do not slander"),
                 ("Come now", "4:13", "Come now", "accent"), ("Come now", "5:1", "Come now", "accent")]},
     {"label": "Patience and prayer", "short": "Patience", "quote": "\"Be patient, then, brothers\" (5:7)", "end": "5:20",
      "blocks": [("Be patient", "5:7", "Be patient, then, brothers"), ("Do not swear", "5:12", "do not swear"),
                 ("Prayer", "5:13", "Is any one of you suffering"), ("Elijah", "5:17", "Elijah was a man"),
                 ("Bring back", "5:19", "wander from the truth", "hope")],
      "brackets": [("\"patient\" ... \"patience\"", 0, 0, "5:7 5:8 5:10", "patien")]}],
    articles=["james-epistle-of"], refs=["James 1:2", "James 2:14", "James 3:5", "James 4:13"])

# Romans: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py romans
BLURB = "Romans' own shape: the theme of 1:16-17, nine \"What then\" questions through chapters 1-11, \"Therefore I urge you\" at 12:1, and the greetings."
ZOOM = zoom("romans", "Romans", "romans-epistle-to-the", "paul", "Romans: the shape of the book",
    "The shape Paul gave his letter, drawn from its own repeated words. He names himself in the first verse (1:1) and states his theme in two: "
    "\"I am not ashamed of the gospel\" (1:16) and \"The righteous will live by faith\" (1:17). The argument of chapters 1-11 turns on the question "
    "\"What then\", which opens nine questions (first 3:9, last 11:7). Chapters 9-11 are about Israel. \"Therefore I urge you\" (12:1) turns the letter to how "
    "to live, and \"Now I urge you\" comes twice more (15:30; 16:17). The letter ends in greetings (16:3-16) and a closing line of praise (16:27). "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. "
    "Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"see": [("Paul quotes Habakkuk 2:4 at 1:17", "habakkuk", "Habakkuk", "2:4", "the righteous will live by faith")],
      "label": "Greeting and theme", "short": "Theme", "quote": "\"Paul, a servant of Christ Jesus\" (1:1)", "end": "1:17",
      "blocks": [("Greeting", "1:1", "Paul, a servant"), ("Thanks", "1:8", "I thank my God"), ("The theme", "1:16", "not ashamed of the gospel", "accent")],
      "brackets": [("\"The righteous will live by faith\"", 2, 2, "1:17", "righteous will live by faith")]},
     {"label": "All have sinned; by faith", "short": "Sin, faith", "quote": "\"for all have sinned and fall short of the glory of God\" (3:23)", "end": "5:21",
      "blocks": [("Wrath", "1:18", "wrath of God"), ("No excuse", "2:1", "no excuse"), ("The Jew", "2:17", "call yourself a Jew"), ("All under sin", "3:9", "What then? Are we any better"),
                 ("But now", "3:21", "But now, apart from the law", "accent"), ("Abraham", "4:1", "Abraham, our forefather"), ("Peace", "5:1", "justified through faith"), ("Adam", "5:12", "sin entered the world")],
      "brackets": [("\"What then\"", 3, 5, "3:9 4:1", "What then")]},
     {"label": "Life in Christ", "short": "In Christ", "quote": "\"What then shall we say?\" (6:1; 7:7)", "end": "8:39",
      "blocks": [("Dead to sin", "6:1", "continue in sin"), ("Slaves", "6:15", "Shall we sin"), ("The law", "7:1", "the law has authority"), ("Is the law sin?", "7:7", "Is the law sin"),
                 ("The Spirit", "8:1", "no condemnation"), ("If God is for us", "8:31", "If God is for us", "hope")],
      "brackets": [("\"What then\"", 0, 5, "6:1 6:15 7:7 8:31", "What then")]},
     {"label": "Israel", "short": "Israel", "quote": "\"the people of Israel\" (9:4); \"all Israel will be saved\" (11:26)", "end": "11:36",
      "blocks": [("Sorrow", "9:1", "speak the truth in Christ"), ("Is God unjust?", "9:14", "Is God unjust"), ("By faith", "9:30", "What then will we say"), ("Their salvation", "10:1", "for their salvation"),
                 ("Certainly not!", "11:1", "Certainly not!"), ("The mystery", "11:25", "this mystery"), ("The depth", "11:33", "depth of the riches", "hope")],
      "brackets": [("\"What then\"", 1, 4, "9:14 9:30 11:7", "What then")]},
     {"label": "Therefore I urge you", "short": "Live", "quote": "\"Therefore I urge you, brothers\" (12:1)", "end": "15:13",
      "blocks": [("Living sacrifice", "12:1", "Therefore I urge you", "accent"), ("Love", "12:9", "Love must be sincere"), ("Authorities", "13:1", "governing authorities"),
                 ("Debt of love", "13:8", "indebted to no one"), ("The weak", "14:1", "faith is weak"), ("The strong", "15:1", "We who are strong"), ("Accept", "15:7", "Accept one another")]},
     {"label": "Plans and greetings", "short": "Greetings", "quote": "\"Greet Prisca and Aquila\" (16:3)", "end": "16:27",
      "blocks": [("Convinced", "15:14", "I myself am convinced"), ("Rome, Spain", "15:22", "hindered from coming"), ("Phoebe", "16:1", "Phoebe"), ("Greetings", "16:3", "Greet Prisca"),
                 ("Divisions", "16:17", "create divisions"), ("Praise", "16:25", "Now to Him who is able", "hope")],
      "brackets": [("\"I urge you, brothers\"", 1, 4, "15:30 16:17", "I urge you")]}],
    articles=["romans-epistle-to-the"], refs=["Romans 1:16", "Romans 3:23", "Romans 5:1", "Romans 12:1"])

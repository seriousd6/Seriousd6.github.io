# Habakkuk: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py habakkuk
BLURB = "Habakkuk's own shape: two complaints and two answers, five woes, and a prayer that ends in joy."
ZOOM = zoom("habakkuk", "Habakkuk", "habakkuk", "minor", "Habakkuk: the shape of the book",
    "The shape of Habakkuk, drawn from its own repeated words. The prophet brings two complaints (1:2; 1:13) and waits at his "
    "guard post for the LORD's answer (2:1). The answer includes \"the righteous will live by faith\" (2:4), and then five "
    "taunts that each begin \"Woe\" (2:6, 2:9, 2:12, 2:15, 2:19). The book ends with a prayer (3:1) that closes \"yet I will exult "
    "in the LORD\" (3:18). Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip "
    "at the foot is the whole book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "The burden", "short": "Burden", "quote": "\"This is the burden that Habakkuk the prophet received\" (1:1)", "end": "1:1",
      "blocks": [("Habakkuk", "1:1", "This is the burden that Habakkuk")]},
     {"label": "First complaint, answer", "short": "First", "quote": "\"How long, O LORD\" (1:2); \"I am raising up the Chaldeans\" (1:6)", "end": "1:11",
      "blocks": [("How long?", "1:2", "How long, O LORD", "accent"), ("Why?", "1:3", "Why do You make me see iniquity"),
                 ("Look at the nations", "1:5", "Look at the nations"), ("The Chaldeans", "1:6", "I am raising up the Chaldeans")]},
     {"label": "Second complaint", "short": "Second", "quote": "\"Why do You tolerate the faithless\" (1:13)", "end": "1:17",
      "blocks": [("From everlasting", "1:12", "Are You not from everlasting"), ("Too pure", "1:13", "Your eyes are too pure"),
                 ("The net", "1:15", "The foe pulls all of them up")]},
     {"label": "The answer, five woes", "short": "Woes", "quote": "\"Woe\" (2:6, 2:9, 2:12, 2:15, 2:19)", "end": "2:20",
      "blocks": [("The watch", "2:1", "I will stand at my guard post"), ("By faith", "2:4", "the righteous will live by faith", "accent"),
                 ("Woe", "2:6", "Woe to him who amasses"), ("Woe", "2:9", "Woe to him who builds his house"),
                 ("Woe", "2:12", "Woe to him who builds a city"), ("Woe", "2:15", "Woe to him who gives drink"),
                 ("Woe", "2:19", "Woe to him who says to wood"), ("In His temple", "2:20", "the LORD is in His holy temple", "hope")],
      "brackets": [("Five woes", 2, 6, "2:6 2:9 2:12 2:15 2:19", "Woe")],
      "see": [("Paul quotes 2:4 in Romans", "romans", "Romans", "1:17", "The righteous will live by faith")]},
     {"label": "The prayer", "short": "Prayer", "quote": "\"This is a prayer of Habakkuk\" (3:1); \"Selah\" (3:3, 3:9, 3:13)", "end": "3:19",
      "blocks": [("A prayer", "3:1", "This is a prayer of Habakkuk"), ("Revive Your deeds", "3:2", "I have heard the report of You"),
                 ("God came", "3:3", "God came from Teman"), ("I trembled", "3:16", "I heard and trembled"),
                 ("Though no fruit", "3:17", "Though the fig tree does not bud"), ("Yet I will exult", "3:18", "yet I will exult", "hope")]}],
    articles=["habakkuk"], refs=["Habakkuk 1:2", "Habakkuk 2:4", "Habakkuk 2:14", "Habakkuk 3:18"])

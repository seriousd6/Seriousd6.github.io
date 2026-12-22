# Joel: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py joel
BLURB = "Joel's own shape: the locusts, the Day of the LORD coming, the turn when the LORD answers, and the nations judged."
ZOOM = zoom("joel", "Joel", "joel-book-of", "minor", "Joel: the shape of the book",
    "The shape of Joel, drawn from its own repeated words. The book begins with a plague of locusts (1:4) and the cry that "
    "\"the Day of the LORD is near\" (1:15). The words \"Day of the LORD\" are in five verses (1:15, 2:1, 2:11, 2:31, 3:14). The ram's horn "
    "is blown twice in Zion, first as an alarm (2:1) and then to call a fast (2:15). The book turns at 2:18, \"Then the LORD became "
    "jealous for His land\", and what follows is promise. Boxes are to scale in verses within their row (a box too short for its "
    "name is widened), and the strip at the foot is the whole book, to scale. Tap a box to read it; the phrases are the Berean "
    "Standard Bible's. Christians read the signs of 2:30-31 and the judgment of chapter 3 in different ways; the drawing shows only how the book is laid out.",
    [{"label": "The heading", "short": "Heading", "quote": "\"This is the word of the LORD that came to Joel\" (1:1)", "end": "1:1",
      "blocks": [("Joel", "1:1", "This is the word of the LORD that came to Joel")]},
     {"label": "The locusts", "short": "Locusts", "quote": "\"Hear this\" (1:2); \"Alas for the day!\" (1:15)", "end": "1:20",
      "blocks": [("Hear this", "1:2", "Hear this, O elders"), ("Wake up", "1:5", "Wake up, you drunkards"),
                 ("Lament", "1:13", "Put on sackcloth and lament"), ("The day is near", "1:15", "Alas for the day", "accent"),
                 ("Fire and drought", "1:19", "To You, O LORD, I call")]},
     {"label": "The Day is coming", "short": "The Day", "quote": "\"Blow the ram\u2019s horn in Zion\" (2:1, 2:15)", "end": "2:17",
      "blocks": [("The alarm", "2:1", "Blow the ram\u2019s horn in Zion"), ("The army", "2:2", "a great and strong army"),
                 ("Return", "2:12", "return to Me with all your heart"), ("A fast", "2:15", "Blow the ram\u2019s horn in Zion"),
                 ("Spare Your people", "2:17", "Spare Your people")],
      "brackets": [("Blown twice", 0, 3, "2:1 2:15", "Blow the ram\u2019s horn in Zion")]},
     {"label": "The LORD answers", "short": "Answer", "quote": "\"Then the LORD became jealous for His land\" (2:18)", "end": "2:32",
      "blocks": [("Jealous", "2:18", "Then the LORD became jealous", "accent"), ("Provision", "2:19", "I will send you grain"),
                 ("Not afraid", "2:21", "Do not be afraid, O land", "hope"), ("Repaid", "2:25", "I will repay you for the years", "hope"),
                 ("My Spirit", "2:28", "I will pour out My Spirit on all people", "hope")],
      "see": [("Peter quotes 2:28\u201332 at Pentecost", "acts", "Acts", "2:17", "I will pour out My Spirit on all people")]},
     {"label": "The nations judged", "short": "Nations", "quote": "\"Valley of Jehoshaphat\" (3:2, 3:12); \"valley of decision\" (3:14)", "end": "3:21",
      "blocks": [("Judgment", "3:1", "when I restore Judah"), ("War", "3:9", "Prepare for war"),
                 ("Decision", "3:14", "valley of decision"), ("Zion", "3:16", "roar from Zion", "hope")]}],
    articles=["joel-book-of"], refs=["Joel 1:15", "Joel 2:12", "Joel 2:18", "Joel 2:28"])

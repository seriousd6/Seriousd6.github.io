# Micah: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py micah
BLURB = "Micah's own shape: three calls to hear, each turning from judgment to hope, from Bethlehem to \"Who is a God like You\"."
ZOOM = zoom("micah", "Micah", "micah-book-of", "minor", "Micah: the shape of the book",
    "The shape of Micah, drawn from its own repeated words. Three calls open its three movements: \"Hear, O peoples\" (1:2), "
    "\"Hear now, O leaders of Jacob\" (3:1) and \"Hear now what the LORD says\" (6:1). Each moves from the charge to hope: "
    "gathering the remnant (2:12), the mountain of the LORD in the last days (4:1) with the ruler from Bethlehem (5:2), and "
    "waiting on the LORD (7:7) until \"Who is a God like You\" (7:18). Boxes are to scale in verses within their row (a box too "
    "short for its name is widened), and the strip at the foot is the whole book, to scale. Tap a box to read it; the phrases are "
    "the Berean Standard Bible's.",
    [{"label": "The heading", "short": "Heading", "quote": "\"This is the word of the LORD that came to Micah\" (1:1)", "end": "1:1",
      "blocks": [("Micah and his times", "1:1", "This is the word of the LORD that came to Micah")]},
     {"label": "First call", "short": "First", "quote": "\"Hear, O peoples, all of you\" (1:2)", "end": "2:13",
      "blocks": [("Hear, O peoples", "1:2", "Hear, O peoples", "accent"), ("Woe to schemers", "2:1", "Woe to those who devise iniquity"),
                 ("Do not preach", "2:6", "Do not preach"), ("I will gather", "2:12", "I will surely gather all of you", "hope")]},
     {"label": "Second call", "short": "Second", "quote": "\"Hear now, O leaders of Jacob\" (3:1); \"Now hear this\" (3:9)", "end": "5:15",
      "blocks": [("Hear now", "3:1", "Hear now, O leaders of Jacob", "accent"), ("Now hear this", "3:9", "Now hear this"),
                 ("Zion plowed", "3:12", "Zion will be plowed like a field"), ("Last days", "4:1", "In the last days", "hope"),
                 ("Bethlehem", "5:2", "Bethlehem Ephrathah", "hope"), ("In that day", "5:10", "In that day")],
      "see": [("The chief priests and scribes quote 5:2 to Herod", "matthew", "Matthew", "2:6", "Bethlehem, in the land of Judah")]},
     {"label": "Third call", "short": "Third", "quote": "\"Hear now what the LORD says\" (6:1)", "end": "7:20",
      "blocks": [("Hear now", "6:1", "Hear now what the LORD says", "accent"), ("What He requires", "6:8", "what does the LORD require"),
                 ("Woe is me", "7:1", "Woe is me"), ("I will wait", "7:7", "I will look to the LORD", "hope"),
                 ("Who is a God like You", "7:18", "Who is a God like You", "hope")]}],
    articles=["micah-book-of"], refs=["Micah 1:2", "Micah 5:2", "Micah 6:8", "Micah 7:18"])

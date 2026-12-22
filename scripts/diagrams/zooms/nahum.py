# Nahum: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py nahum
BLURB = "Nahum's own shape: the burden against Nineveh, the LORD who avenges and is good, the city's fall, and \"I am against you\" twice."
ZOOM = zoom("nahum", "Nahum", "nahum-book-of", "minor", "Nahum: the shape of the book",
    "The shape of Nahum, drawn from its own repeated words. The book is a \"burden against Nineveh\" (1:1). It opens with who the "
    "LORD is: \"jealous and avenging\" (1:2) and also \"good, a stronghold in the day of distress\" (1:7). The LORD says "
    "\"I am against you\" to Nineveh twice, at the end of the second chapter (2:13) and in the middle of the third (3:5). The last "
    "verses end with the king of Assyria and a wound with no healing (3:18-19). Boxes are to scale in verses within their row "
    "(a box too short for its name is widened), and the strip at the foot is the whole book, to scale. Tap a box to read it; "
    "the phrases are the Berean Standard Bible's.",
    [{"label": "The burden", "short": "Burden", "quote": "\"This is the burden against Nineveh\" (1:1)", "end": "1:1",
      "blocks": [("Against Nineveh", "1:1", "This is the burden against Nineveh")]},
     {"label": "Who the LORD is", "short": "The LORD", "quote": "\"The LORD is good\" (1:7); \"Nineveh\" (1:8, 1:11, 1:14)", "end": "1:15",
      "blocks": [("Jealous, avenging", "1:2", "jealous and avenging God"), ("Slow to anger", "1:3", "slow to anger"),
                 ("The LORD is good", "1:7", "The LORD is good", "hope"), ("End of Nineveh", "1:8", "make an end of Nineveh"),
                 ("A plotter", "1:11", "O Nineveh, comes forth a plotter"), ("Good news", "1:15", "brings good news", "hope")],
      "brackets": [("\"O Nineveh\"", 4, 4, "1:11 1:14", "O Nineveh")]},
     {"label": "The fall of the city", "short": "Fall", "quote": "\"I am against you\" (2:13)", "end": "2:13",
      "blocks": [("Attack", "2:1", "One who scatters advances"), ("Restored", "2:2", "restore the splendor of Jacob", "hope"),
                 ("A pool", "2:8", "like a pool of water"), ("Lions", "2:11", "lions\u2019 lair"),
                 ("Against", "2:13", "I am against you", "accent")]},
     {"label": "Woe to the city of blood", "short": "Woe", "quote": "\"Woe\" (3:1); \"I am against you\" (3:5)", "end": "3:19",
      "blocks": [("Woe", "3:1", "Woe to the city of blood"), ("I am against you", "3:5", "I am against you", "accent"),
                 ("Better than Thebes?", "3:8", "Are you better than Thebes"), ("Drunk", "3:11", "You too will become drunk"),
                 ("Locusts", "3:15", "young locust"), ("No healing", "3:18", "king of Assyria")]}],
    articles=["nahum-book-of"], refs=["Nahum 1:2", "Nahum 1:7", "Nahum 2:13", "Nahum 3:5"])

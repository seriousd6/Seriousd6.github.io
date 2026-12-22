# Haggai: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py haggai
BLURB = "Haggai's own shape: four dated words from the LORD in one year, and the people who obey the first."
ZOOM = zoom("haggai", "Haggai", "haggai-book-of", "minor", "Haggai: the shape of the book",
    "The shape of Haggai, drawn from its own repeated words. The book is four dated messages in the second year of Darius: on the "
    "first day of the sixth month (1:1), the twenty-first of the seventh (2:1), and the twenty-fourth of the ninth, twice (2:10, 2:20). "
    "Each opens with \"the word of the LORD came\". \"Consider carefully\" is said four times, twice in the first word (1:5, 1:7) and twice in the "
    "third (2:15, 2:18). After the first word the people obey (1:12), "
    "and the LORD stirs their spirit to begin (1:14). Boxes are to scale in verses within their row (a box too short for its name is "
    "widened), and the strip at the foot is the whole book, to scale. Tap a box to read it; the phrases are the Berean Standard "
    "Bible's.",
    [{"label": "First word: build", "short": "Build", "quote": "\"the word of the LORD came\" (1:1, 1:3)", "end": "1:15",
      "blocks": [("Sixth month, day 1", "1:1", "first day of the sixth month"), ("The house in ruins", "1:3", "the word of the LORD came"),
                 ("Consider your ways", "1:5", "Consider carefully your ways"), ("They obey", "1:12", "obeyed", "hope"),
                 ("Work begins", "1:14", "stirred the spirit")],
      "brackets": [("\"Consider carefully your ways\"", 2, 2, "1:5 1:7", "Consider carefully your ways")]},
     {"see": [("Hebrews quotes 2:6", "hebrews", "Hebrews", "12:26", "Once more I will shake not only the earth, but heaven as well")],
     "label": "Second word: be strong", "short": "Strong", "quote": "\"the word of the LORD came\" (2:1)", "end": "2:9",
      "blocks": [("Seventh month, day 21", "2:1", "twenty-first day of the seventh month"), ("Be strong", "2:4", "be strong, O Zerubbabel", "accent"),
                 ("I will shake", "2:6", "shake the heavens"), ("Latter glory", "2:9", "latter glory", "hope")],
      "brackets": [("\"I am with you\"", 1, 1, "2:4", "I am with you")]},
     {"label": "Third word: unclean", "short": "Clean", "quote": "\"the word of the LORD came\" (2:10)", "end": "2:19",
      "blocks": [("Ninth month, day 24", "2:10", "twenty-fourth day of the ninth month"), ("Ask the priests", "2:11", "Ask the priests for a ruling"),
                 ("Consider", "2:15", "Consider carefully"), ("From this day", "2:18", "foundation of the LORD", "near"),
                 ("I will bless", "2:19", "I will bless you", "hope")],
      "brackets": [("\"Consider carefully\"", 2, 3, "2:15 2:18", "Consider carefully")]},
     {"label": "Fourth word: Zerubbabel", "short": "Servant", "quote": "\"the word of the LORD came to Haggai\" (2:20)", "end": "2:23",
      "blocks": [("The same day", "2:20", "the word of the LORD came to Haggai"), ("Shake heaven and earth", "2:21", "shake the heavens and the earth"),
                 ("My servant", "2:23", "My servant, Zerubbabel", "hope")]}],
    articles=["haggai-book-of"], refs=["Haggai 1:5", "Haggai 1:12", "Haggai 2:6", "Haggai 2:23"])

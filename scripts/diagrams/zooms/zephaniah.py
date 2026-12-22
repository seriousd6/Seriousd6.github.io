# Zephaniah: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py zephaniah
BLURB = "Zephaniah's own shape: the Day of the LORD near, the nations, Jerusalem's woe, then a remnant and a song of joy."
ZOOM = zoom("zephaniah", "Zephaniah", "zephaniah", "minor", "Zephaniah: the shape of the book",
    "The shape of Zephaniah, drawn from its own repeated words. \"The Day of the LORD\" is named in six verses, all in the first "
    "movement (1:7 to 2:3), and \"that day\" in five (1:9, 1:10, 1:15, 3:11, 3:16): the first three are a day of wrath, the last two a day "
    "of gladness. The book turns at 3:9, where the LORD promises pure lips and a humble remnant, and ends in a song (3:14). "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole "
    "book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "The Day of the LORD", "short": "The Day", "quote": "\"the Day of the LORD is near\" (1:7)", "end": "2:3",
      "blocks": [("Heading", "1:1", "This is the word of the LORD"), ("Sweep away", "1:2", "completely sweep away"),
                 ("Judah, Jerusalem", "1:4", "stretch out My hand against Judah"), ("The Day is near", "1:7", "Day of the LORD is near", "accent"),
                 ("A day of wrath", "1:14", "great Day of the LORD"), ("Seek the LORD", "2:1", "Gather yourselves", "hope")],
      "brackets": [("\"the Day of the LORD\"", 3, 4, "1:7 1:14 1:18 2:2", "Day of the LORD")]},
     {"label": "The nations", "short": "Nations", "quote": "\"Woe to the dwellers of the seacoast\" (2:5)", "end": "2:15",
      "blocks": [("Philistia", "2:4", "Gaza will be abandoned"), ("Moab, Ammon", "2:8", "reproach of Moab"),
                 ("Cush", "2:12", "O Cushites"), ("Nineveh", "2:13", "destroy Assyria")]},
     {"label": "Jerusalem's woe", "short": "Woe", "quote": "\"Woe to the city of oppressors\" (3:1)", "end": "3:8",
      "blocks": [("Woe to the city", "3:1", "Woe to the city of oppressors"), ("The LORD within her", "3:5", "The LORD within her is righteous"),
                 ("Wait for Me", "3:8", "wait for Me")]},
     {"label": "Remnant and song", "short": "Song", "quote": "\"On that day\" (3:11, 3:16)", "end": "3:20",
      "blocks": [("Pure lips", "3:9", "restore pure lips", "accent"), ("A humble remnant", "3:11", "On that day you will not be put to shame", "hope"),
                 ("Sing for joy", "3:14", "Sing for joy", "hope"), ("I will gather you", "3:18", "I will gather", "hope")],
      "brackets": [("\"at that time\"", 3, 3, "3:19 3:20", "at that time")]}],
    articles=["zephaniah"], refs=["Zephaniah 1:7", "Zephaniah 1:14", "Zephaniah 3:9", "Zephaniah 3:17"])

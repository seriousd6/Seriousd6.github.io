# Psalm: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py psalms
BLURB = "The Psalter's own shape: five books, each closed by a blessing of God, and within them the runs of psalms their titles give to David, Korah, Asaph and others."
ZOOM = zoom("psalms", "Psalm", "psalms", "wisdom", "Psalms: the shape of the book",
    "The Psalter's own shape: five books, each closed by a blessing of God (quoted under each book's name). Within a book a box is a run "
    "whose titles name the same singer or collection; untitled psalms are counted with their neighbors. Where the titles name no one, "
    "the box is dashed and named by what its psalms say. Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the "
    "foot is the whole Psalter, to scale. The titles are quoted from the Majority Standard Bible, the Berean text with the psalm titles "
    "kept. Tap a box to read it.",
    [{"label": "Book One", "short": "Book One", "quote": "\"from everlasting to everlasting. Amen and Amen\" (41:13)", "end": "41:13",
      "blocks": [("Doorway", "1:1", "Blessed is the man", "story"), ("David", "3:1", "of David")]},
     {"label": "Book Two", "short": "Book Two", "quote": "\"may all the earth be filled with His glory. Amen and amen\" (72:19)", "end": "72:20",
      "blocks": [("Sons of Korah", "42:1", "sons of Korah"), ("Asaph", "50:1", "of Asaph"), ("David", "51:1", "of David"),
                 ("Solomon", "72:1", "Of Solomon")],
      "brackets": [("\"Thus conclude the prayers of David son of Jesse\"", 3, 3, "72:20", "Thus conclude the prayers of David")]},
     {"label": "Book Three", "short": "Book Three", "quote": "\"Blessed be the LORD forever! Amen and amen\" (89:52)", "end": "89:52",
      "blocks": [("Asaph", "73:1", "of Asaph"), ("Korah", "84:1", "sons of Korah"), ("David", "86:1", "of David"),
                 ("Korah", "87:1", "sons of Korah"), ("Ethan", "89:1", "Ethan the Ezrahite", "accent")],
      "brackets": [("\"Where ... is Your loving devotion ... You faithfully swore to David?\"", 4, 4, "89:49", "You faithfully swore to David")]},
     {"label": "Book Four", "short": "Book Four", "quote": "\"Let all the people say, 'Amen!' Hallelujah!\" (106:48)", "end": "106:48",
      "blocks": [("Moses", "90:1", "prayer of Moses"), ("Shelter; Sabbath", "91:1", "He who dwells in the shelter", "story"),
                 ("The LORD reigns", "93:1", "The LORD reigns", "story"), ("David", "101:1", "of David"),
                 ("The afflicted", "102:1", "one who is afflicted", "story"), ("David", "103:1", "Of David"),
                 ("Hallelujah", "104:1", "Bless the LORD", "story")],
      "brackets": [("\"The LORD reigns\"", 2, 2, "93:1 96:10 97:1 99:1", "The LORD reigns"),
                   ("Each ends \"Hallelujah!\"", 6, 6, "104:35 105:45 106:48", "Hallelujah")]},
     {"label": "Book Five", "short": "Book Five", "quote": "\"Let everything that has breath praise the LORD!\" (150:6)", "end": "150:6",
      "blocks": [("Thanks", "107:1", "Give thanks to the LORD", "story"), ("David", "108:1", "of David"),
                 ("Hallelujah", "111:1", "Hallelujah", "story"), ("The Law", "119:1", "the Law of the LORD", "story"),
                 ("Ascents", "120:1", "song of ascents"), ("Praise, lament", "135:1", "Hallelujah", "story"),
                 ("David", "138:1", "Of David"), ("Hallelujah", "146:1", "Hallelujah", "story")],
      "brackets": [("\"A song of ascents\" (15)", 4, 4,
                    "120:1 121:1 122:1 123:1 124:1 125:1 126:1 127:1 128:1 129:1 130:1 131:1 132:1 133:1 134:1", "song of ascents"),
                   ("Opens and ends \"Hallelujah!\"", 7, 7, "146:1 146:10 147:1 147:20 148:1 148:14 149:1 149:9 150:1 150:6", "Hallelujah")]}],
    check="MSB", whole=True,
    articles=["psalms"], refs=["Psalm 41:13", "Psalm 72:18-20", "Psalm 89:52", "Psalm 106:48", "Psalm 150"])

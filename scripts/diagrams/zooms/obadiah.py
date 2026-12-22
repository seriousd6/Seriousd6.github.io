# Obadiah: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py obadiah
BLURB = "Obadiah's own shape: Edom's pride and fall, the day Edom stood aloof, and Mount Zion where the kingdom will belong to the LORD."
ZOOM = zoom("obadiah", "Obadiah", "obadiah-book-of", "minor", "Obadiah: the shape of the book",
    "The shape of Obadiah, drawn from its own repeated words. The vision is about Edom (1:1). Edom is brought down from its "
    "heights (1:3-4), and then the book counts out \"the day\" Edom stood aloof from its brother Jacob: the words \"the day\" "
    "are in each verse from 1:11 to 1:15, ending with \"the Day of the LORD is near for all the nations\" (1:15). The last "
    "verses turn to Mount Zion (1:17, 1:21) and end \"the kingdom will belong to the LORD\" (1:21). Boxes are to scale in verses "
    "within their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. Tap a box "
    "to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "The vision", "short": "Vision", "quote": "\"This is the vision of Obadiah\" (1:1)", "end": "1:1",
      "blocks": [("Edom", "1:1", "This is the vision of Obadiah")]},
     {"label": "Edom brought down", "short": "Edom falls", "quote": "\"I will make you small\" (1:2); \"I will bring you down\" (1:4)", "end": "1:9",
      "blocks": [("Made small", "1:2", "I will make you small"), ("Pride", "1:3", "The pride of your heart"),
                 ("Brought down", "1:4", "I will bring you down"), ("Thieves", "1:5", "If thieves came"),
                 ("Allies deceive", "1:7", "All the men allied with you"), ("In that day", "1:8", "In that day, declares the LORD"),
                 ("Teman", "1:9", "O Teman")]},
     {"label": "The day", "short": "The day", "quote": "\"the day\" (1:11-15)", "end": "1:15",
      "blocks": [("Violence to Jacob", "1:10", "violence against your brother Jacob"), ("Stood aloof", "1:11", "On the day you stood aloof"),
                 ("Do not gloat", "1:12", "should not gloat"), ("Do not enter", "1:13", "should not enter the gate"),
                 ("Crossroads", "1:14", "stand at the crossroads"), ("The Day is near", "1:15", "Day of the LORD is near", "accent")],
      "brackets": [("\"the day\" in each verse", 1, 5, "1:11 1:12 1:13 1:14 1:15", "the day")]},
     {"label": "Zion and the kingdom", "short": "Zion", "quote": "\"Mount Zion\" (1:17, 1:21)", "end": "1:21",
      "blocks": [("All nations drink", "1:16", "so all the nations will drink"), ("Mount Zion", "1:17", "on Mount Zion there will be deliverance", "hope"),
                 ("Jacob a fire", "1:18", "blazing fire"), ("The Negev", "1:19", "Those from the Negev"),
                 ("The kingdom", "1:21", "the kingdom will belong to the LORD", "hope")]}],
    articles=["obadiah-book-of"], refs=["Obadiah 1:3", "Obadiah 1:11", "Obadiah 1:15", "Obadiah 1:21"])

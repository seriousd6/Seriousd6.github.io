# Jonah: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py jonah
BLURB = "Jonah's own shape: two calls (\"the word of the LORD came to Jonah\"), the sea and the fish, Nineveh, and four things God \"appointed\"."
ZOOM = zoom("jonah", "Jonah", "jonah-book-of", "minor", "Jonah: the shape of the book",
    "The shape of Jonah, drawn from its own repeated words. The word of the LORD comes to Jonah twice (1:1, 3:1), each time sending him to "
    "\"the great city\" of Nineveh (1:2, 3:2), and four times the book says that God \"appointed\" something: a fish (1:17), a vine, a worm and "
    "an east wind (4:6-8). The book ends on God's question about that great city (4:11). Boxes are to scale in verses within their row (a box too short for its name is widened), "
    "and the strip at the foot is the whole book, to scale. Tap a box to read it. The phrases are the Berean Standard Bible's.",
    [{"label": "The first call: the sea", "short": "First call", "quote": "\"the word of the LORD came to Jonah\" (1:1)", "end": "1:16",
      "blocks": [("The word comes", "1:1", "the word of the LORD came", "accent"), ("Flees to Tarshish", "1:3", "got up to flee"),
                 ("The storm", "1:4", "hurled a great wind"), ("The lot", "1:7", "cast lots"), ("Into the sea", "1:15", "picked up Jonah")],
      "brackets": [("\"afraid\"", 2, 3, "1:5 1:10", "afraid")]},
     {"see": [("Jesus names the sign of Jonah", "matthew", "Matthew", "12:40", "three days and three nights in the belly of the great fish")],
     "label": "The fish and the prayer", "short": "Fish", "quote": "\"the LORD had appointed a great fish\" (1:17)", "end": "2:10",
      "blocks": [("A great fish", "1:17", "appointed a great fish"), ("The prayer", "2:1", "prayed to the LORD"),
                 ("Onto dry land", "2:10", "vomited Jonah")]},
     {"label": "The second call: Nineveh", "short": "Nineveh", "quote": "\"the word of the LORD came to Jonah a second time\" (3:1)", "end": "3:10",
      "blocks": [("The word comes again", "3:1", "the word of the LORD came", "accent"), ("Jonah goes", "3:3", "got up and went"),
                 ("Forty days", "3:4", "Forty more days"), ("Nineveh believes", "3:5", "believed God"),
                 ("The king", "3:6", "king of Nineveh", "near"), ("God relents", "3:10", "relented", "hope")]},
     {"label": "Jonah angry", "short": "Angry", "quote": "\"Have you any right to be angry\" (4:4)", "end": "4:5",
      "blocks": [("Angry", "4:1", "greatly displeased"), ("His prayer", "4:2", "gracious and compassionate"),
                 ("God asks", "4:4", "Have you any right to be angry")]},
     {"label": "The plant", "short": "Plant", "quote": "\"appointed\" (4:6, 4:7, 4:8); \"Have you any right to be angry\" (4:9)", "end": "4:11",
      "blocks": [("A vine", "4:6", "appointed a vine"), ("A worm", "4:7", "appointed a worm"), ("A wind", "4:8", "appointed a scorching east wind"),
                 ("God asks", "4:9", "Have you any right to be angry"), ("Nineveh", "4:11", "should I not care", "accent")],
      "brackets": [("God \"appointed\"", 0, 2, "4:6 4:7 4:8", "appointed")]}],
    articles=["jonah-book-of"], refs=["Jonah 1:1", "Jonah 3:1", "Jonah 4:2", "Jonah 4:11"])

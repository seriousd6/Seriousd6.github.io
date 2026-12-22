# Amos: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py amos
BLURB = "Amos's own shape: eight oracles, three messages and two woes, five visions and the promise, each starting where his own words start it."
ZOOM = zoom("amos", "Amos", "amos", "minor", "Amos: the shape of the book",
    "The shape Amos gave his book, drawn from its own repeated words. Each row is one of its patterns; each box starts where the text's words "
    "start it and runs to the next. Boxes are to scale in verses within their row (a box too short for its name is widened), and the "
    "strip at the foot is the whole book, to scale. A dashed box is a story among the visions. Tap a box to "
    "read it. The phrases are the Berean Standard Bible's.",
    [{"label": "The heading", "short": "Heading", "quote": "\"These are the words of Amos\"", "end": "1:2",
      "blocks": [("Amos and his times", "1:1", "These are the words of Amos"), ("The LORD roars from Zion", "1:2", "The LORD roars from Zion")]},
     {"label": "Eight oracles", "short": "Eight oracles", "quote": "\"For three transgressions of ..., even four\"", "end": "2:16",
      "blocks": [("Damascus", "1:3", "of Damascus"), ("Gaza", "1:6", "of Gaza"), ("Tyre", "1:9", "of Tyre"), ("Edom", "1:11", "of Edom"),
                 ("Ammon", "1:13", "of the Ammonites"), ("Moab", "2:1", "of Moab"), ("Judah", "2:4", "of Judah", "near"),
                 ("Israel", "2:6", "of Israel", "accent")],
      "brackets": [("Israel comes last, and its oracle is the longest", 7, 7, "2:6", "of Israel")]},
     {"label": "Three messages, two woes", "short": "Messages", "quote": "\"Hear this word\" (3:1, 4:1, 5:1); \"Woe\" (5:18, 6:1)", "end": "6:14",
      "blocks": [("Hear this word", "3:1", "Hear this word"), ("Hear this word", "4:1", "Hear this word"), ("Hear this word", "5:1", "Hear this word"),
                 ("Woe", "5:18", "Woe", "accent"), ("Woe", "6:1", "Woe", "accent")]},
     {"label": "Five visions", "short": "Visions", "quote": "\"This is what the Lord GOD showed me\" (7:1, 7:4, 8:1)", "end": "9:10",
      "blocks": [("Locusts", "7:1", "showed me"), ("Fire", "7:4", "showed me"), ("Plumb line", "7:7", "showed me"),
                 ("Amaziah", "7:10", "Amaziah", "story"), ("Summer fruit", "8:1", "showed me"), ("At the altar", "9:1", "I saw the Lord")],
      "brackets": [("\"So the LORD relented\"", 0, 1, "7:3 7:6", "relented"), ("\"I will no longer spare them\"", 2, 4, "7:8 8:2", "no longer spare")]},
     {"label": "Restoration", "short": "Restoration", "quote": "\"In that day\" (9:11)", "end": "9:15",
      "blocks": [("\"I will restore the fallen tent of David\"", "9:11", "restore the fallen tent of David", "hope")],
      "see": [("James quotes 9:11\u201312 at the council in Jerusalem", "acts", "Acts", "15:16-17", "fallen tent of David")]}],
    articles=["amos", "amos-book-of"] if has("amos-book-of") else ["amos"], refs=["Amos 1:3", "Amos 3:1", "Amos 7:1", "Amos 9:11"])

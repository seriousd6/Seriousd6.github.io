# Deuteronomy: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py deuteronomy
BLURB = "Deuteronomy's own shape: Moses' words, the law, the statutes and ordinances, the covenant and the blessing, each under its own heading."
ZOOM = zoom("deuteronomy", "Deuteronomy", "deuteronomy", "law", "Deuteronomy: the shape of the book",
    "Deuteronomy is Moses' words to Israel on the plains of Moab, and its own headings divide it (each quoted under its row's name): "
    "\"These are the words\" (1:1), \"This is the law\" (4:44), the statutes and ordinances (12:1 to 26:16), \"These are the words of "
    "the covenant\" (29:1) and \"This is the blessing\" (33:1), then his death. \"Hear, O Israel\" calls the people to listen again and "
    "again. Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the "
    "whole book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "These are the words", "short": "The words", "quote": "\"These are the words that Moses spoke to all Israel\" (1:1)", "end": "4:43",
      "blocks": [("Heading", "1:1", "These are the words"), ("Horeb", "1:6", "Horeb"), ("Wilderness", "2:1", "wilderness"),
                 ("Sihon and Og", "2:24", "Sihon"), ("Moses pleads", "3:23", "pleaded"), ("Hear now", "4:1", "Hear now, O Israel", "accent"),
                 ("Refuge", "4:41", "three cities")]},
     {"label": "This is the law", "short": "The law", "quote": "\"This is the law that Moses set before the Israelites\" (4:44)", "end": "11:32",
      "blocks": [("Heading", "4:44", "This is the law"), ("Ten Commandments", "5:1", "Hear, O Israel", "accent"),
                 ("The Shema", "6:1", "commandments and statutes and ordinances"), ("Nations", "7:1", "drives out"),
                 ("Remember", "8:1", "carefully follow"), ("Stiff-necked", "9:1", "Hear, O Israel"),
                 ("What He asks", "10:12", "what does the LORD your God ask")],
      "brackets": [("\"Hear, O Israel\"", 1, 5, "5:1 6:4 9:1", "Hear, O Israel")]},
     {"label": "Statutes and ordinances", "short": "Statutes", "quote": "\"These are the statutes and ordinances\" (12:1)", "end": "28:68",
      "blocks": [("Worship", "12:1", "These are the statutes and ordinances"), ("Leaders", "16:18", "judges and officials"),
                 ("Life together", "19:1", "cut off the nations"), ("Firstfruits", "26:1", "When you enter the land"),
                 ("Mount Ebal", "27:1", "Keep all the commandments"), ("Blessings, curses", "28:1", "faithfully obey", "accent")],
      "brackets": [("\"statutes and ordinances\": the code begins and ends", 0, 3, "12:1 26:16", "statutes and ordinances")]},
     {"label": "Words of the covenant", "short": "Covenant", "quote": "\"These are the words of the covenant\" (29:1)", "end": "32:52",
      "blocks": [("Covenant in Moab", "29:1", "words of the covenant"), ("Return", "30:1", "When all these things"),
                 ("Choose life", "30:11", "not too difficult", "hope"), ("Joshua", "31:1", "finished speaking"),
                 ("The Song", "31:30", "words of this song"), ("Nebo", "32:48", "On that same day")],
      "brackets": [("\"Therefore choose life\"", 2, 2, "30:19", "choose life")]},
     {"label": "The blessing", "short": "Blessing", "quote": "\"This is the blessing that Moses the man of God pronounced\" (33:1)", "end": "34:12",
      "blocks": [("The blessing of the tribes", "33:1", "This is the blessing"), ("Moses dies", "34:1", "Mount Nebo", "accent")],
      "brackets": [("\"no prophet has risen in Israel like Moses\"", 1, 1, "34:10", "no prophet has risen in Israel like Moses")],
      "see": [("God promised through Moses \"a prophet like me\" (18:15, 18); Peter names Jesus as that prophet", "acts", "Acts", "3:22", "prophet like me")]}],
    articles=["deuteronomy"], refs=["Deuteronomy 1:1", "Deuteronomy 4:44", "Deuteronomy 29:1", "Deuteronomy 33:1"])

# Esther: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py esther
BLURB = "Esther's own shape: feasts and a new queen, Haman's decree, two banquets, the same signet ring and the same words turned the other way, and Purim."
ZOOM = zoom("esther", "Esther", "esther-book-of", "history", "Esther: the shape of the book",
    "The shape of Esther, drawn from its own repeated words. The book is built on banquets and on turns. Feasts open it and a banquet follows Esther's crowning "
    "(1:3, 1:9, 2:18); she gives two more for the king and Haman (5:4-5, 7:1), and three times the king says \"Even up to half the kingdom\" to her (5:3, 5:6, 7:2). "
    "Haman's edict sends word to \"destroy, kill, and annihilate\" the Jews (3:13), and Mordecai's letter lets the Jews meet their enemies with the same words (8:11); the "
    "signet ring passes from Haman (3:10) to Mordecai (8:2). The days of Purim are named and set in chapter 9 (9:26). The words \"God\", \"LORD\" and \"pray\" do not "
    "appear in the Berean Standard Bible's text of Esther; the Greek Esther, which Catholic and Orthodox Bibles include, "
    "adds prayers of Mordecai and Esther that name God. Boxes are to scale in verses within their row (a box too short for its name is widened), and "
    "the strip at the foot is the whole book, to scale. Tap a box to read it. The phrases are the Berean Standard Bible's.",
    [{"label": "Feasts, and a new queen", "short": "Queen", "quote": "\"held a feast\" (1:3); \"gave a banquet\" (1:9); \"Esther's banquet\" (2:18)", "end": "2:23",
      "blocks": [("Xerxes", "1:1", "days of Xerxes"), ("Feast", "1:3", "held a feast"), ("Vashti", "1:9", "gave a banquet"), ("The search", "2:1", "remembered Vashti"),
                 ("Mordecai", "2:5", "Mordecai son of Jair"), ("Crowned", "2:17", "royal crown upon her head"),
                 ("Banquet", "2:18", "Esther's banquet"), ("The plot", "2:21", "conspired to assassinate")]},
     {"label": "Haman's decree", "short": "Decree", "quote": "\"destroy, kill, and annihilate\" (3:13); \"for such a time as this\" (4:14)", "end": "4:17",
      "blocks": [("Haman", "3:1", "honored Haman"), ("No bow", "3:2", "would not bow down"), ("The lot", "3:7", "the Pur"),
                 ("The edict", "3:12", "royal scribes were summoned"), ("Mourning", "4:1", "tore his clothes"),
                 ("Esther", "4:10", "Esther spoke to Hathach"), ("Mordecai", "4:13", "Do not imagine", "accent"), ("The fast", "4:15", "sent this reply")],
      "brackets": [("\"destroy, kill, and annihilate\"", 3, 3, "3:13", "destroy, kill, and annihilate")]},
     {"label": "Two banquets", "short": "Banquets", "quote": "\"Even up to half the kingdom\" (5:3, 5:6, 7:2)", "end": "7:10",
      "blocks": [("Request", "5:1", "royal attire"), ("Banquet", "5:4", "banquet I have prepared"), ("Invited again", "5:8", "tomorrow to the banquet"),
                 ("Sleepless", "6:1", "sleep escaped", "accent"), ("Honor", "6:6", "delighted to honor"),
                 ("Banquet 2", "7:1", "went to dine with Esther")],
      "brackets": [("\"half the kingdom\"", 0, 1, "5:3 5:6", "Even up to half the kingdom"), ("again", 5, 5, "7:2", "Even up to half the kingdom")]},
     {"label": "The turn", "short": "Turn", "quote": "\"signet ring\" (8:2, 8:8, 8:10); \"destroy, kill, and annihilate\" (8:11)", "end": "8:17",
      "blocks": [("Haman's estate", "8:1", "estate of Haman"), ("The ring", "8:2", "signet ring"), ("Esther pleads", "8:3", "once again"),
                 ("The new decree", "8:9", "twenty-third day of the third month"), ("Mordecai honored", "8:15", "royal garments"),
                 ("Gladness", "8:16", "time of light and gladness", "hope")],
      "brackets": [("\"destroy, kill, and annihilate\"", 3, 3, "8:11", "destroy, kill, and annihilate")]},
     {"label": "The day, and Purim", "short": "Purim", "quote": "\"called Purim\" (9:26); \"feasting and joy\" (9:17, 9:18, 9:22)", "end": "10:3",
      "blocks": [("The day", "9:1", "thirteenth day of the twelfth month", "accent"), ("Susa", "9:6", "five hundred men"),
                 ("Second day", "9:13", "may the Jews in Susa also have tomorrow"), ("Feasting", "9:17", "feasting and joy", "hope"),
                 ("Mordecai writes", "9:20", "Mordecai recorded these events"), ("The lot", "9:24", "cast the Pur"),
                 ("Purim", "9:26", "called Purim"), ("Mordecai", "10:1", "imposed tribute")],
      "brackets": [("\"did not lay a hand on the plunder\"", 1, 2, "9:10 9:15 9:16", "did not lay a hand on the plunder")]}],
    articles=["esther-book-of"], refs=["Esther 4:14", "Esther 6:1", "Esther 8:11", "Esther 9:26"])

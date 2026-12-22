# 2 Samuel: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 2samuel
BLURB = "2 Samuel's own shape: David anointed at Hebron and then over Israel, the promise of a house \"forever\", Bathsheba and Nathan, Absalom, and last chapters of famine, a song and a census."
ZOOM = zoom("2samuel", "2 Samuel", "samuel-books-of", "history", "2 Samuel: the shape of the book",
    "The shape 2 Samuel gives itself, drawn from its own repeated words. David is anointed twice, over Judah at Hebron (2:4) and then over all Israel "
    "(5:3), and three times \"inquired of the LORD\" (2:1, 5:19, 5:23). The LORD's promise to him through Nathan is a house, a "
    "kingdom and a throne \"forever\" (7:13, 7:16), a word David's prayer takes up four times (7:24\u201329). "
    "After the sin with Bathsheba, Nathan says \"the sword will never depart from your house\" (12:10); \"the sword\" stands in 11:25, 12:9 and 12:10, "
    "and David confesses \"I have sinned\" to Nathan (12:13) and after the census (24:10). David's cry \"O my son Absalom\" comes twice (18:33, 19:4). The last chapters "
    "(21\u201324) set side by side a famine, a song (22:1), \"the last words of David\" (23:1), a list of his mighty men (23:8) and a census (24:1). "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, "
    "to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "David anointed, twice", "short": "Anointed", "quote": "\"anointed David king\" (2:4); \"anointed him king\" (5:3)", "end": "5:25",
      "blocks": [("The lament", "1:1", "After the death of Saul"), ("Hebron", "2:1", "inquired of the LORD"),
                 ("War of the houses", "3:1", "house of Saul and the house of David"), ("Ish-bosheth", "4:1", "Ish-bosheth son of Saul heard"),
                 ("All Israel", "5:1", "all the tribes of Israel came to David", "hope")],
      "brackets": [("\"They anointed\" him king", 1, 4, "2:4 5:3", "anointed")]},
     {"see": [("Hebrews quotes \"I will be His Father, and He will be My Son\" (7:14)", "hebrews", "Hebrews", "1:5", "I will be His Father")],
      "label": "Ark, covenant, wars", "short": "Covenant", "quote": "\"I will establish the throne of his kingdom forever\" (7:13)", "end": "10:19",
      "blocks": [("The ark", "6:1", "chosen men of Israel"), ("Nathan's promise", "7:1", "rest from all his enemies", "accent"),
                 ("David's prayer", "7:18", "Who am I, O Lord GOD"), ("Wars", "8:1", "Some time later"),
                 ("Kindness", "9:1", "show kindness"), ("Ammon", "10:1", "Some time later")],
      "brackets": [("\"Forever\"", 1, 2, "7:13 7:16 7:24 7:25 7:26 7:29", "forever")]},
     {"label": "Bathsheba and Nathan", "short": "Bathsheba", "quote": "\"Bathsheba, the daughter of Eliam\" (11:3); \"You are that man!\" (12:7)", "end": "12:31",
      "blocks": [("Rabbah", "11:1", "besieged Rabbah"), ("Bathsheba", "11:2", "a woman bathing"), ("Uriah", "11:14", "wrote a letter to Joab"),
                 ("Nathan", "12:1", "the LORD sent Nathan", "accent"), ("The child", "12:15", "struck the child"), ("Rabbah taken", "12:26", "captured the royal fortress")],
      "brackets": [("\"The sword\"", 2, 3, "11:25 12:9 12:10", "the sword")]},
     {"label": "Amnon and Absalom", "short": "Absalom", "quote": "\"O my son Absalom\" (18:33, 19:4)", "end": "19:43",
      "blocks": [("Amnon, Tamar", "13:1", "Amnon fell in love with Tamar"), ("Exile", "13:37", "Absalom fled"), ("Plot", "15:1", "Absalom provided for himself a chariot"),
                 ("David flees", "15:13", "messenger came to David"), ("Ahithophel", "17:1", "Ahithophel said to Absalom"),
                 ("Battle", "18:1", "reviewed his troops"), ("Return", "19:1", "The king is weeping")],
      "brackets": [("\"O my son Absalom\"", 5, 6, "18:33 19:4", "my son Absalom")]},
     {"label": "Sheba; the last chapters", "short": "Last", "quote": "\"During the reign of David\" (21:1); \"the last words of David\" (23:1)", "end": "24:25",
      "blocks": [("Sheba", "20:1", "Sheba son of Bichri"), ("Famine", "21:1", "famine for three successive years"), ("The song", "22:1", "David sang this song"),
                 ("Last words", "23:1", "last words of David"), ("Mighty men", "23:8", "names of David"), ("The census", "24:1", "take a census")],
      "brackets": [("\"Have sinned\"", 5, 5, "24:10 24:17", "have sinned")]}],
    articles=["samuel-books-of"], refs=["2 Samuel 5:3", "2 Samuel 7:16", "2 Samuel 12:7", "2 Samuel 18:33"])

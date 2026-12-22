# 2 Thessalonians: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 2thessalonians
BLURB = "2 Thessalonians' own shape: thanks and prayer, the Day of the Lord and \"the man of lawlessness\", and the command to keep away from the undisciplined."
ZOOM = zoom("2thessalonians", "2 Thessalonians", "thessalonians-epistles-to-the", "paul", "2 Thessalonians: the shape of the book",
    "The shape Paul gave his letter, drawn from its own repeated words. Twice he gives thanks for them (1:3, 2:13) and says he prays for them (1:11). "
    "The middle of the letter is the Day of the Lord, where the words \"lawless\" and \"lawlessness\" stand in four verses (2:3, 2:7, 2:8, 2:9). "
    "The last chapter turns at \"Finally, brothers\" (3:1) to the command, \"keep away from any brother who leads an undisciplined life\" (3:6), "
    "and \"undisciplined\" is in three verses (3:6, 3:7, 3:11). It closes in Paul's own hand (3:17). Christians read 2 Thessalonians 2 in different "
    "ways in its details; the drawing shows only how the letter is laid out. Boxes are to scale in verses within their row (a box too short for "
    "its name is widened), and the strip at the foot is the whole book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Greeting, thanks, prayer", "short": "Thanks", "quote": "\"We are obligated to thank God for you all the time\" (1:3)", "end": "1:12",
      "blocks": [("Greeting", "1:1", "Paul, Silvanus, and Timothy"), ("Thanks", "1:3", "thank God for you"), ("Judgment", "1:5", "righteous judgment"),
                 ("Jesus revealed", "1:7", "revealed from heaven", "accent"), ("Prayer", "1:11", "we always pray for you")]},
     {"label": "The Day of the Lord", "short": "The Day", "quote": "\"Now concerning the coming of our Lord Jesus Christ\" (2:1)", "end": "2:12",
      "blocks": [("Do not be alarmed", "2:1", "Now concerning the coming"), ("Man of lawlessness", "2:3", "man of lawlessness", "accent"), ("What restrains", "2:5", "I told you these things"),
                 ("Lawless one revealed", "2:8", "lawless one will be revealed"), ("Deception", "2:10", "wicked deception")],
      "brackets": [("\"lawless\", \"lawlessness\"", 1, 3, "2:3 2:7 2:8 2:9", "lawless")]},
     {"label": "Thanks, stand firm", "short": "Firm", "quote": "\"we should always thank God for you\" (2:13)", "end": "2:17",
      "blocks": [("Chosen", "2:13", "thank God for you", "hope"), ("Stand firm", "2:15", "stand firm"), ("Prayer", "2:16", "may our Lord Jesus Christ Himself")]},
     {"label": "Finally, brothers", "short": "Finally", "quote": "\"keep away from any brother who leads an undisciplined life\" (3:6)", "end": "3:15",
      "blocks": [("Pray for us", "3:1", "Finally, brothers"), ("Keep away", "3:6", "keep away from any brother", "accent"), ("Our example", "3:7", "undisciplined among you"),
                 ("Busybodies", "3:11", "busybodies"), ("Do not grow weary", "3:13", "do not grow weary")],
      "brackets": [("\"undisciplined\"", 1, 3, "3:6 3:7 3:11", "undisciplined")]},
     {"label": "Peace, his own hand", "short": "Closing", "quote": "\"This greeting is in my own hand\" (3:17)", "end": "3:18",
      "blocks": [("Peace", "3:16", "Lord of peace", "hope"), ("In my own hand", "3:17", "in my own hand"), ("Grace", "3:18", "The grace of our Lord")]}],
    articles=["thessalonians-epistles-to-the"], refs=["2 Thessalonians 2:3", "2 Thessalonians 2:15", "2 Thessalonians 3:6", "2 Thessalonians 3:17"])

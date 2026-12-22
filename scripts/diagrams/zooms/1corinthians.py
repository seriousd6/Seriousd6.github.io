# 1 Corinthians: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 1corinthians
BLURB = "1 Corinthians' own shape: news of quarrels first, then six answers to the Corinthians' letter, the gospel and the resurrection, and Paul's closing."
ZOOM = zoom("1corinthians", "1 Corinthians", "corinthians-first-epistle-to-the", "paul", "1 Corinthians: the shape of the book",
    "The shape Paul gave his letter, drawn from its own repeated words. He begins with what he has heard (\"I appeal to you\", 1:10), then "
    "turns to what the church wrote: \"Now for the matters you wrote about\" (7:1) and five times \"Now about\" (7:25, 8:1, 12:1, 16:1, 16:12) "
    "open his answers. In 11:23 and 15:3 he says \"I received\" and \"passed on\" what he gives: the Lord's Supper and the gospel. "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, "
    "to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "The greeting", "short": "Greeting", "quote": "\"Paul, called to be an apostle\" (1:1)", "end": "1:9",
      "blocks": [("Paul and Sosthenes", "1:1", "Paul, called to be an apostle"), ("Thanks", "1:4", "I always thank my God")]},
     {"label": "What Paul has heard", "short": "Reports", "quote": "\"I appeal to you, brothers\" (1:10)", "end": "6:20",
      "blocks": [("\"I appeal to you\"", "1:10", "I appeal to you", "accent"), ("The cross", "1:18", "message of the cross"),
                 ("Infants", "3:1", "infants in Christ"), ("Stewards", "4:1", "stewards of the mysteries"),
                 ("Immorality", "5:1", "sexual immorality"), ("Lawsuits", "6:1", "grievance against another")],
      "brackets": [("\"Do you not know\"", 5, 5, "6:2 6:3 6:9 6:15 6:19", "Do you not know")]},
     {"label": "What the church wrote", "short": "Answers", "quote": "\"Now for the matters you wrote about\" (7:1); \"Now about\" (7:25, 8:1)", "end": "11:1",
      "blocks": [("Marriage", "7:1", "matters you wrote about", "accent"), ("Virgins", "7:25", "Now about virgins"), ("Idol food", "8:1", "Now about food sacrificed"),
                 ("Paul's rights", "9:1", "Am I not free"), ("The forefathers", "10:1", "forefathers were all under the cloud")],
      "brackets": [("\"Now about\"", 1, 2, "7:25 8:1", "Now about")]},
     {"see": [("Paul hands on the words of the Last Supper", "luke", "Luke", "22:19", "do this in remembrance of Me")],
     "label": "Worship and gifts", "short": "Gifts", "quote": "\"Now about spiritual gifts\" (12:1)", "end": "14:40",
      "blocks": [("Traditions", "11:2", "maintaining the traditions"), ("The Supper", "11:17", "no praise to offer"),
                 ("Spiritual gifts", "12:1", "Now about spiritual gifts"), ("Love", "13:1", "ringing gong"), ("Prophecy", "14:1", "gift of prophecy")],
      "brackets": [("\"I received ... passed on\"", 1, 1, "11:23", "passed on"), ("\"Now about\"", 2, 2, "12:1", "Now about")]},
     {"label": "Gospel, resurrection", "short": "Gospel", "quote": "\"I want to remind you of the gospel\" (15:1)", "end": "15:58",
      "blocks": [("The gospel", "15:1", "remind you of the gospel", "accent"), ("Raised", "15:12", "no resurrection of the dead"),
                 ("Firstfruits", "15:20", "firstfruits"), ("What body?", "15:35", "How are the dead raised"), ("A mystery", "15:51", "I tell you a mystery", "hope")],
      "brackets": [("\"I received ... passed on\"", 0, 0, "15:3", "passed on")]},
     {"label": "The closing", "short": "Closing", "quote": "\"Now about the collection\" (16:1); \"This greeting is in my own hand\" (16:21)", "end": "16:24",
      "blocks": [("The collection", "16:1", "Now about the collection"), ("Travel plans", "16:5", "through Macedonia"), ("Apollos", "16:12", "Now about our brother Apollos"),
                 ("Greetings", "16:19", "send you greetings"), ("His own hand", "16:21", "in my own hand")]}],
    articles=["corinthians-first-epistle-to-the"], refs=["1 Corinthians 1:10", "1 Corinthians 7:1", "1 Corinthians 15:3", "1 Corinthians 16:21"])

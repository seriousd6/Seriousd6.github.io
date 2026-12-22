# Revelation: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py revelation
BLURB = "Revelation's own shape: four visions, each opened \"in the Spirit\", with the seven letters, seals, trumpets and bowls as the book counts them."
ZOOM = zoom("revelation", "Revelation", "revelation", "prophecy", "Revelation: the shape of the book",
    "Revelation's own shape. Four times John says he was \"in the Spirit\" (1:10; 4:2; 17:3; 21:10), and each time a new vision opens: "
    "on Patmos, in heaven, in a wilderness, on a high mountain. The seven letters, the seals and the trumpets follow the book's own "
    "counting; the dashed boxes are the pauses between the sixth and seventh seal and the sixth and seventh trumpet. The third and "
    "fourth visions open with the same words, each spoken by one of the seven angels who had the bowls, one showing the prostitute and one the bride. Boxes are to scale in "
    "verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. "
    "Tap a box to read it; the phrases are the Berean Standard Bible's. Christians read the order of these visions in different ways; "
    "the drawing shows only how the book itself is laid out.",
    [{"label": "In the Spirit: Patmos", "short": "Patmos", "quote": "\"On the Lord's day I was in the Spirit\" (1:10)", "end": "1:20",
      "blocks": [("Prologue", "1:1", "revelation of Jesus Christ"), ("To the seven churches", "1:4", "To the seven churches"),
                 ("One like the Son of Man", "1:9", "I, John", "accent")]},
     {"label": "Seven letters", "short": "Letters", "quote": "\"To the angel of the church in ... write\" (2:1)", "end": "3:22",
      "blocks": [("Ephesus", "2:1", "Ephesus"), ("Smyrna", "2:8", "Smyrna"), ("Pergamum", "2:12", "Pergamum"),
                 ("Thyatira", "2:18", "Thyatira"), ("Sardis", "3:1", "Sardis"), ("Philadelphia", "3:7", "Philadelphia"),
                 ("Laodicea", "3:14", "Laodicea")],
      "brackets": [("\"He who has an ear, let him hear what the Spirit says to the churches\"", 0, 6,
                    "2:7 2:11 2:17 2:29 3:6 3:13 3:22", "He who has an ear")]},
     {"label": "In the Spirit: heaven", "short": "Heaven", "quote": "\"At once I was in the Spirit\" (4:2)", "end": "11:19",
      "blocks": [("The throne", "4:1", "door standing open in heaven"), ("Scroll, Lamb", "5:1", "scroll"),
                 ("Six seals", "6:1", "seven seals"), ("Pause", "7:1", "four angels", "story"),
                 ("7th seal", "8:1", "seventh seal"), ("Six trumpets", "8:6", "seven trumpets"),
                 ("Pause", "10:1", "another mighty angel", "story"), ("7th trumpet", "11:15", "seventh angel sounded")],
      "brackets": [("Each seventh ends in thunder and an earthquake", 4, 7, "8:5 11:19", "earthquake")]},
     {"label": "Signs in heaven", "short": "Signs", "quote": "\"A great sign appeared in heaven\" (12:1); \"another great and marvelous sign\" (15:1)", "end": "16:21",
      "blocks": [("Woman and dragon", "12:1", "great sign appeared in heaven"), ("Two beasts", "13:1", "beast"),
                 ("The Lamb on Zion", "14:1", "Lamb standing on Mount Zion"), ("Six bowls", "15:1", "seven final plagues"),
                 ("7th bowl", "16:17", "seventh angel poured")],
      "brackets": [("\"It is done!\" Thunder and a great earthquake again", 4, 4, "16:18", "earthquake")]},
     {"label": "In the Spirit: wilderness", "short": "Babylon", "quote": "\"the angel carried me away in the Spirit into a wilderness\" (17:3)", "end": "21:8",
      "blocks": [("The prostitute", "17:1", "I will show you the punishment of the great prostitute"),
                 ("Babylon", "18:1", "another angel descending"), ("Hallelujah", "19:1", "Hallelujah"),
                 ("The Rider", "19:11", "white horse", "accent"), ("1,000 years", "20:1", "key to the Abyss"),
                 ("White throne", "20:11", "great white throne"), ("All things new", "21:1", "new heaven and a new earth", "hope")],
      "brackets": [("\"Come, I will show you\" the prostitute", 0, 0, "17:1", "Come, I will show you")]},
     {"label": "In the Spirit: mountain", "short": "The bride", "quote": "\"he carried me away in the Spirit to a mountain great and high\" (21:10)", "end": "22:21",
      "blocks": [("The bride, the city", "21:9", "I will show you the bride", "hope"), ("River of life", "22:1", "river of the water of life", "hope"),
                 ("Epilogue", "22:6", "These words are faithful and true")],
      "brackets": [("\"Come, I will show you\" the bride", 0, 0, "21:9", "Come, I will show you"),
                   ("\"I am coming soon\"", 2, 2, "22:7 22:12 22:20", "coming soon")]}],
    articles=["revelation"], refs=["Revelation 1:10", "Revelation 4:2", "Revelation 17:3", "Revelation 21:10"])

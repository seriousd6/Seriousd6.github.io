# Luke: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py luke
BLURB = "Luke's own shape: a preface to Theophilus, Galilee, \"resolutely set out for Jerusalem\" and the long road marked again and again, then the last days and the ascension."
ZOOM = zoom("luke", "Luke", "luke-gospel-of", "gospel", "Luke: the shape of the book",
    "The shape of Luke's Gospel, drawn from its own repeated words. It opens with a preface to \"most excellent Theophilus\" (1:3), a "
    "written, orderly account. Then Galilee, until \"Jesus resolutely set out for Jerusalem\" (9:51); that journey is named again at 13:22, "
    "17:11 and 18:31, and ends when \"He went on ahead, going up to Jerusalem\" (19:28). The last days are in Jerusalem, and the book ends "
    "with the risen Jesus and His being \"carried up into heaven\" (24:51). Acts opens by addressing Theophilus again (Acts 1:1). The two darker boxes are the "
    "turn toward Jerusalem and the ascension. Boxes are to scale in verses within their row (a box too short for its name is widened), and "
    "the strip at the foot is the whole book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "To Theophilus", "short": "Preface", "quote": "\"most excellent Theophilus\" (1:3)", "end": "2:52",
      "blocks": [("Preface", "1:1", "compose an account"), ("Zechariah", "1:5", "priest named Zechariah"), ("Mary", "1:26", "angel Gabriel"),
                 ("Visit", "1:39", "hill country of Judah"), ("John", "1:57", "gave birth to a son"), ("Birth", "2:1", "decree went out"),
                 ("Temple", "2:22", "purification"), ("Boy", "2:41", "Feast of the Passover")],
      "brackets": [("\"Theophilus\"", 0, 0, "1:3", "Theophilus")],
      "see": [("Acts opens by addressing Theophilus again", "acts", "Acts", "1:1", "Theophilus")]},
     {"label": "Galilee", "short": "Galilee", "quote": "\"returned to Galilee in the power of the Spirit\" (4:14)", "end": "9:50",
      "blocks": [("John", "3:1", "fifteenth year"), ("Baptized", "3:21", "Jesus was baptized too"), ("Tempted", "4:1", "led by the Spirit into the wilderness"),
                 ("Galilee", "4:14", "returned to Galilee"), ("Fishers", "5:1", "Lake of Gennesaret"), ("Twelve", "6:12", "spent the night in prayer"),
                 ("Kingdom", "8:1", "good news of the kingdom of God"), ("Sent", "9:1", "called the Twelve together"), ("Who am I?", "9:18", "Who do the crowds say I am")]},
     {"label": "The road to Jerusalem", "short": "The road", "quote": "\"resolutely set out for Jerusalem\" (9:51)", "end": "19:27",
      "blocks": [("Set out", "9:51", "resolutely set out for Jerusalem", "accent"), ("Seventy-two", "10:1", "seventy-two"), ("Prayer", "11:1", "teach us to pray"),
                 ("Beware", "12:1", "Beware of the leaven"), ("Toward", "13:22", "made His way toward Jerusalem"), ("Lost", "15:1", "tax collectors and sinners"),
                 ("Passing", "17:11", "on His way to Jerusalem"), ("Going up", "18:31", "going up to Jerusalem"), ("Jericho", "19:1", "entered Jericho")],
      "brackets": [("\"Jerusalem\" on the way", 0, 7, "9:51 13:22 17:11 18:31", "Jerusalem")]},
     {"label": "The last days", "short": "Jerusalem", "quote": "\"going up to Jerusalem\" (19:28)", "end": "23:56",
      "blocks": [("Entry", "19:28", "going up to Jerusalem"), ("Temple", "19:45", "drive out those who were selling"), ("Questions", "20:1", "chief priests and scribes"),
                 ("The end", "21:5", "temple was adorned"), ("Passover", "22:1", "Feast of Unleavened Bread"), ("Olives", "22:39", "Mount of Olives"),
                 ("Council", "22:66", "Sanhedrin"), ("Pilate", "23:1", "led Jesus away to Pilate"), ("Cross", "23:26", "Simon of Cyrene"),
                 ]},
     {"label": "The risen Jesus", "short": "Risen", "quote": "\"carried up into heaven\" (24:51)", "end": "24:53",
      "blocks": [("The tomb", "24:1", "very early in the morning", "hope"), ("Emmaus", "24:13", "Emmaus"), ("Among them", "24:36", "Peace be with you"),
                 ("Bethany", "24:50", "led them out as far as Bethany", "accent")]}],
    articles=["luke-gospel-of"], refs=["Luke 1:3", "Luke 9:51", "Luke 19:28", "Luke 24:51"])

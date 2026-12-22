# John: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py john
BLURB = "John's own shape: a prologue, two numbered signs, the feasts that mark time, \"His hour had come\", and a Gospel that tells why it was written."
ZOOM = zoom("john", "John", "john-gospel-of", "gospel", "John: the shape of the book",
    "The shape of the Gospel of John, drawn from its own repeated words. It opens with the Word (1:1) and ends its main story by saying why it "
    "was written: \"these are written so that you may believe\" (20:31). The text numbers two signs: \"the first of His signs\" (2:11) and "
    "\"the second sign\" (4:54). Then the feasts mark the time: the Passover is near at 2:13, 6:4 and 11:55, with Tabernacles (7:2) and Dedication (10:22) between. "
    "\"I am\" sayings run through the middle: the bread of life (6:35), the light of the world (8:12), the gate (10:7), the good shepherd "
    "(10:11), the resurrection and the life (11:25), the way, the truth and the life (14:6) and the true vine (15:1). The turn comes at "
    "\"His hour had come\" (13:1); the farewell closes with \"the hour has come\" (17:1). The three darker boxes are the Word made flesh, that "
    "turn, and the purpose. Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is "
    "the whole book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "The Word", "short": "Prologue", "quote": "\"In the beginning was the Word\" (1:1)", "end": "1:18",
      "blocks": [("The Word", "1:1", "In the beginning was the Word"), ("John", "1:6", "His name was John"),
                 ("Flesh", "1:14", "The Word became flesh", "accent")]},
     {"label": "The first two signs", "short": "Signs", "quote": "\"the first of His signs\" (2:11); \"the second sign\" (4:54)", "end": "4:54",
      "blocks": [("Witness", "1:19", "Who are you"), ("Followers", "1:35", "two of his disciples"), ("Cana", "2:1", "wedding took place at Cana"),
                 ("Temple", "2:13", "Jewish Passover was near"), ("Nicodemus", "3:1", "Nicodemus"), ("Samaria", "4:1", "baptizing more disciples"),
                 ("Cana again", "4:46", "once again He came to Cana")],
      "brackets": [("the first sign, the second", 2, 6, "2:11 4:54", "sign")]},
     {"label": "The feasts", "short": "Feasts", "quote": "\"the Jewish Feast of Tabernacles was near\" (7:2)", "end": "12:50",
      "blocks": [("Feast", "5:1", "feast of the Jews"), ("Bread", "6:1", "Sea of Galilee"), ("Tabernacles", "7:2", "Feast of Tabernacles"),
                 ("Dedication", "10:22", "Feast of Dedication"), ("Lazarus", "11:1", "named Lazarus"), ("Passover", "12:1", "Six days before the Passover")],
      "brackets": [("\"I am the ...\"", 1, 4, "6:35 8:12 10:7 10:11 11:25", "I am the")]},
     {"label": "His hour, the farewell", "short": "Farewell", "quote": "\"Jesus knew that His hour had come\" (13:1)", "end": "17:26",
      "blocks": [("Feet washed", "13:1", "His hour had come", "accent"), ("Way", "14:1", "hearts be troubled"), ("Vine", "15:1", "the true vine"),
                 ("Spirit", "16:1", "fall away"), ("Prayer", "17:1", "the hour has come")],
      "brackets": [("\"I am the ...\"", 1, 2, "14:6 15:1", "I am the")]},
     {"label": "The cross, the empty tomb", "short": "Passion", "quote": "\"Carrying His own cross\" (19:17)", "end": "20:31",
      "blocks": [("Garden", "18:1", "Kidron Valley"), ("Pilate", "18:28", "Praetorium"), ("Cross", "19:17", "Carrying His own cross"),
                 ("Buried", "19:38", "Joseph of Arimathea"), ("Tomb", "20:1", "first day of the week", "hope"), ("Doors locked", "20:19", "doors locked"),
                 ("Why written", "20:30", "many other signs", "accent")]},
     {"label": "The epilogue", "short": "Epilogue", "quote": "\"Jesus again revealed Himself to the disciples\" (21:1)", "end": "21:25",
      "blocks": [("The sea", "21:1", "again revealed Himself"), ("Feed My lambs", "21:15", "Feed My lambs"), ("Testimony", "21:24", "testifies to these things")]}],
    articles=["john-gospel-of"], refs=["John 1:14", "John 13:1", "John 14:6", "John 20:31"])

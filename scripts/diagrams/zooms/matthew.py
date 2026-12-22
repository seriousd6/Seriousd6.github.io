# Matthew: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py matthew
BLURB = "Matthew's own shape: five blocks of Jesus' teaching, each closed with \"Jesus had finished\", and two turns at \"From that time on Jesus began\"."
ZOOM = zoom("matthew", "Matthew", "matthew-gospel-according-to", "gospel", "Matthew: the shape of the book",
    "The shape Matthew gave his Gospel, drawn from his own repeated words. Five times a long block of Jesus' teaching closes with \"Jesus had "
    "finished\" (7:28; 11:1; 13:53; 19:1; 26:1; quoted under each row's name), and each row here runs up to one of those lines: "
    "deeds, then words. Twice \"From that time on Jesus began\" turns the story, first to preaching (4:17) and then to the cross (16:21). "
    "The same words, \"teaching in their synagogues, preaching the gospel of the kingdom, and healing every disease\", stand at 4:23 and "
    "9:35, around the Sermon on the Mount and the mighty works. The darker boxes are the five teachings; the fifth is drawn as two, the woes and the end of the age. Boxes are to scale in verses "
    "within their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. Tap a box to "
    "read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Beginnings", "short": "Start", "quote": "\"This is the record of the genealogy of Jesus Christ\" (1:1)", "end": "4:16",
      "blocks": [("Genealogy", "1:1", "record of the genealogy"), ("Birth", "1:18", "birth of Jesus Christ"), ("Magi", "2:1", "Magi"),
                 ("Egypt", "2:13", "flee to Egypt"), ("John", "3:1", "John the Baptist"), ("Baptism", "3:13", "to be baptized"),
                 ("Tempted", "4:1", "to be tempted"), ("Galilee", "4:12", "withdrew to Galilee")]},
     {"label": "The kingdom preached", "short": "Kingdom", "quote": "\"When Jesus had finished saying these things\" (7:28)", "end": "7:29",
      "blocks": [("\"Repent\"", "4:17", "From that time on Jesus began to preach"), ("The Sermon on the Mount", "5:1", "went up on the mountain", "accent")],
      "brackets": [("\"From that time on\" (1)", 0, 0, "4:17", "From that time on Jesus began"),
                   ("\"You have heard that it was said ... But I tell you\"", 1, 1, "5:21 5:27 5:33 5:38 5:43", "it was said")]},
     {"label": "Mighty works, the Twelve", "short": "Works", "quote": "\"After Jesus had finished instructing His twelve disciples\" (11:1)", "end": "11:1",
      "blocks": [("Mighty works", "8:1", "came down from the mountain"), ("Laborers few", "9:35", "teaching in their synagogues"),
                 ("The Twelve sent", "10:1", "twelve disciples", "accent")]},
     {"label": "Questions, parables", "short": "Parables", "quote": "\"When Jesus had finished these parables\" (13:53)", "end": "13:53",
      "blocks": [("John's question", "11:2", "John heard in prison"), ("Lord of the Sabbath", "12:1", "Sabbath"),
                 ("Parables of the kingdom", "13:1", "sat by the sea", "accent")],
      "brackets": [("\"The kingdom of heaven is like\"", 2, 2, "13:24 13:31 13:33 13:44 13:45 13:47", "kingdom of heaven is like")]},
     {"label": "Toward the cross", "short": "Toward", "quote": "\"When Jesus had finished saying these things\" (19:1)", "end": "19:2",
      "blocks": [("Hometown", "13:54", "hometown"), ("Herod; loaves", "14:1", "Herod the tetrarch"), ("Who am I?", "16:13", "Who do people say"),
                 ("He must suffer", "16:21", "From that time on Jesus began"), ("Transfigured", "17:1", "high mountain"),
                 ("The church", "18:1", "Who then is the greatest", "accent")],
      "brackets": [("\"From that time on\" (2)", 3, 3, "16:21", "From that time on Jesus began")]},
     {"label": "Jerusalem", "short": "Jerusalem", "quote": "\"When Jesus had finished saying all these things\" (26:1)", "end": "26:1",
      "blocks": [("On the road", "19:3", "Pharisees came and tested Him"), ("The King comes", "21:1", "approached Jerusalem"),
                 ("Woes", "23:1", "spoke to the crowds", "accent"), ("The end of the age", "24:1", "left the temple", "accent")],
      "brackets": [("\"Woe to you, scribes and Pharisees\"", 2, 2, "23:13 23:15 23:23 23:25 23:27 23:29", "Woe to you, scribes and Pharisees")]},
     {"label": "The cross, the empty tomb", "short": "Passion", "quote": "\"the Son of Man will be handed over to be crucified\" (26:2)", "end": "28:20",
      "blocks": [("Plot", "26:2", "Passover is two days away"), ("Supper", "26:17", "Unleavened Bread"), ("Gethsemane", "26:36", "Gethsemane"),
                 ("Caiaphas", "26:57", "Caiaphas"), ("Pilate", "27:1", "conspired against Jesus"), ("The cross", "27:32", "carry the cross", "accent"),
                 ("Buried", "27:57", "Arimathea"), ("Risen", "28:1", "first day of the week", "hope"), ("Sent", "28:16", "eleven disciples", "hope")],
      "brackets": [("\"I am with you always\"", 8, 8, "28:20", "I am with you always")]}],
    articles=["matthew-gospel-according-to"], refs=["Matthew 4:17", "Matthew 7:28", "Matthew 16:21", "Matthew 26:1"])

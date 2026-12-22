# Mark: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py mark
BLURB = "Mark's own shape: \"Immediately\" through Galilee, the turn at Caesarea Philippi, three times \"after three days\" on the way, and a last week that takes over a third of the book."
ZOOM = zoom("mark", "Mark", "mark-gospel-according-to", "gospel", "Mark: the shape of the book",
    "The shape of Mark's Gospel, drawn from its own repeated words. \"Immediately\" or \"At once\" stands in 18 verses, 17 of them before "
    "the last week: the story moves fast through Galilee. At Caesarea Philippi Jesus asks \"Who do you say I am?\" (8:29), and from there the "
    "book is \"on the way\" to Jerusalem (8:27; 9:33, 9:34). Three times Jesus says what will happen to Him, each time ending \"after three "
    "days\" (8:31, 9:31, 10:34). The last week, from the approach to Jerusalem to the end, takes 251 of the book's 673 verses. "
    "\"the Son of God\" stands at the start (1:1, in most manuscripts) and at the cross, in the centurion's words (15:39). The two oldest complete manuscripts end the book at 16:8; most others go on to 16:20, and the churches have long read those verses as Scripture. Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at "
    "the foot is the whole book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "The beginning", "short": "Beginning", "quote": "\"the beginning of the gospel of Jesus Christ\" (1:1)", "end": "1:13",
      "blocks": [("Good news", "1:1", "beginning of the gospel"), ("John", "1:4", "John the Baptist appeared"), ("Baptized", "1:9", "baptized by John"),
                 ("Wilderness", "1:12", "wilderness")]},
     {"label": "Galilee", "short": "Galilee", "quote": "\"Immediately\" (1:20, 1:42)", "end": "8:26",
      "blocks": [("Galilee", "1:14", "went into Galilee"), ("Twelve", "3:13", "up on the mountain"), ("Parables", "4:1", "teach beside the sea"),
                 ("Storm", "4:35", "cross to the other side"), ("Hometown", "6:1", "hometown"), ("5,000 fed", "6:30", "apostles gathered"),
                 ("4,000 fed", "8:1", "nothing to eat")],
      "brackets": [("\"Immediately\"", 0, 5, "1:20 1:42 2:12 5:29 5:42 6:25 6:45 7:35", "mmediately")]},
     {"label": "On the way to Jerusalem", "short": "On the way", "quote": "\"on the way\" (8:27, 9:34)", "end": "10:52",
      "blocks": [("Who am I?", "8:27", "Caesarea Philippi", "accent"), ("First", "8:31", "must suffer"), ("Transfigured", "9:2", "high mountain"),
                 ("Second", "9:30", "passed through Galilee"), ("Greatest", "9:33", "on the way"),
                 ("Third", "10:32", "road to Jerusalem"), ("Bartimaeus", "10:46", "Bartimaeus")],
      "brackets": [("\"after three days\"", 1, 5, "8:31 9:31 10:34", "after three days")]},
     {"label": "Jerusalem", "short": "Jerusalem", "quote": "\"As they approached Jerusalem\" (11:1)", "end": "13:37",
      "blocks": [("The entry", "11:1", "approached Jerusalem"), ("The temple", "11:12", "was hungry"), ("By what authority?", "11:27", "temple courts"),
                 ("The vineyard", "12:1", "planted a vineyard"), ("Questions", "12:13", "Pharisees and Herodians"), ("The widow", "12:41", "treasury"),
                 ("On the Mount", "13:1", "leaving the temple")]},
     {"label": "The cross, the empty tomb", "short": "Passion", "quote": "\"the Passover and the Feast of Unleavened Bread were two days away\" (14:1)", "end": "16:20",
      "blocks": [("Plot", "14:1", "two days away"), ("Supper", "14:12", "Passover lamb"), ("Gethsemane", "14:32", "Gethsemane"),
                 ("Council", "14:53", "high priest"), ("Pilate", "15:1", "Pilate"), ("Cross", "15:21", "carry the cross", "accent"),
                 ("Buried", "15:42", "Preparation Day"), ("Tomb", "16:1", "Sabbath was over", "hope"), ("Appeared", "16:9", "appeared first")],
      "brackets": [("\"the Son of God\"", 5, 5, "15:39", "Son of God")]}],
    articles=["mark-gospel-according-to"], refs=["Mark 1:1", "Mark 8:29", "Mark 10:33", "Mark 15:39"])

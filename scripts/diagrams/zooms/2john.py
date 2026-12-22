# 2 John: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 2john
BLURB = "2 John's own shape: truth and love, the commandment from the beginning, a warning about deceivers, and a letter kept short for a visit."
ZOOM = zoom("2john", "2 John", "john-second-epistle-of", "general", "2 John: the shape of the book",
    "The shape of 2 John, drawn from its own repeated words. The letter names no writer, only \"The elder\" (1:1). \"Truth\" stands in the "
    "first four verses (1:1; 1:2; 1:3; 1:4), and \"from the beginning\" in two (1:5; 1:6), for the commandment \"that we love one another\" "
    "(1:5) and \"that you must walk in love\" (1:6). The warning about deceivers follows (1:7), and the letter ends with a visit in view (1:12). "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole "
    "book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Truth and love", "short": "Love", "quote": "\"in the truth\" (1:1)", "end": "1:6",
      "blocks": [("The elder", "1:1", "The elder"), ("Grace, mercy, peace", "1:3", "Grace, mercy, and peace"), ("Joy", "1:4", "overjoyed"),
                 ("Love one another", "1:5", "love one another", "accent"), ("Walk in love", "1:6", "walk in love")],
      "brackets": [("\"from the beginning\"", 3, 4, "1:5 1:6", "from the beginning")]},
     {"label": "Deceivers", "short": "Warning", "quote": "\"many deceivers have gone out into the world\" (1:7)", "end": "1:11",
      "blocks": [("Deceivers", "1:7", "many deceivers"), ("Watch yourselves", "1:8", "Watch yourselves"),
                 ("The teaching of Christ", "1:9", "teaching of Christ"), ("Do not receive", "1:10", "do not receive him")]},
     {"label": "A visit, not paper", "short": "Visit", "quote": "\"face to face\" (1:12)", "end": "1:13",
      "blocks": [("Paper and ink", "1:12", "paper and ink"), ("Greetings", "1:13", "send you greetings", "hope")]}],
    articles=["john-second-epistle-of"], refs=["2 John 1:5", "2 John 1:6", "2 John 1:7", "2 John 1:12"])

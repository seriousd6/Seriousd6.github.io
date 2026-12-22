# Philippians: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py philippians
BLURB = "Philippians' own shape: thanks and chains, the mind of Christ, \"Finally ... rejoice\" twice, and joy to the end."
ZOOM = zoom("philippians", "Philippians", "philippians-epistle-to", "paul", "Philippians: the shape of the book",
    "The shape Paul gave his letter, drawn from its own repeated words. The letter is full of joy: \"joy\" is in five verses and \"rejoice\" in seven, "
    "twelve verses in all. The word \"rejoice\" falls in 3:1 and 4:4, at the two turns. Paul speaks from chains (1:7, 1:13, 1:14, 1:17), "
    "points to the mind of Christ (2:5-11), and says \"Finally\" twice: \"Finally, my brothers, rejoice in the Lord\" (3:1) and \"Finally, brothers, whatever is true\" (4:8). "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, "
    "to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "From chains, with thanks", "short": "Chains", "quote": "\"I thank my God every time I remember you\" (1:3)", "end": "1:30",
      "blocks": [("Greeting", "1:1", "Paul and Timothy"), ("Thanks", "1:3", "I thank my God"), ("My circumstances", "1:12", "I want you to know"),
                 ("Worthy of the gospel", "1:27", "worthy of the gospel")],
      "brackets": [("\"chains\"", 2, 2, "1:13 1:14 1:17", "chains")]},
     {"see": [("Paul takes up Isaiah 45:23", "isaiah", "Isaiah", "45:23", "knee will bow")],
     "label": "The mind of Christ", "short": "Christ's mind", "quote": "\"Let this mind be in you which was also in Christ Jesus\" (2:5)", "end": "2:30",
      "blocks": [("Therefore", "2:1", "Therefore if you have any encouragement"), ("The mind of Christ", "2:5", "Let this mind be in you", "accent"),
                 ("Work out", "2:12", "work out your salvation"), ("Timothy", "2:19", "send Timothy"), ("Epaphroditus", "2:25", "Epaphroditus")],
      "brackets": [("\"rejoice\"", 2, 4, "2:17 2:18 2:28", "rejoice")]},
     {"label": "\"Finally ... rejoice\"", "short": "Finally", "quote": "\"Finally, my brothers, rejoice in the Lord\" (3:1)", "end": "3:21",
      "blocks": [("\"Rejoice\"", "3:1", "Finally, my brothers, rejoice", "accent"), ("Watch out", "3:2", "Watch out for those dogs"), ("Confidence", "3:4", "grounds for confidence"),
                 ("Loss for Christ", "3:7", "count as loss"), ("Press on", "3:12", "press on"), ("Follow me", "3:17", "following my example")]},
     {"label": "Rejoice always", "short": "Rejoice", "quote": "\"Rejoice in the Lord always\" (4:4); \"Finally, brothers, whatever is true\" (4:8)", "end": "4:23",
      "blocks": [("Stand firm", "4:1", "my joy and crown"), ("\"Rejoice\"", "4:4", "Rejoice in the Lord always"), ("No anxiety", "4:6", "Be anxious for nothing"),
                 ("\"Finally\"", "4:8", "Finally, brothers", "accent"), ("Your gift", "4:10", "I rejoice greatly"), ("Partners", "4:15", "no church but you"), ("Greetings", "4:21", "Greet all the saints")],
      "brackets": [("\"rejoice\"", 1, 1, "4:4", "Rejoice"), ("\"rejoice\"", 4, 4, "4:10", "rejoice")]}],
    articles=["philippians-epistle-to"], refs=["Philippians 2:5", "Philippians 3:1", "Philippians 4:4", "Philippians 4:8"])

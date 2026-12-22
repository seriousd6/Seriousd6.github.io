# 1 Timothy: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 1timothy
BLURB = "1 Timothy's own shape: three \"trustworthy sayings\", two doxologies, and the charges to Timothy, in a letter on how to conduct oneself in God's household."
ZOOM = zoom("1timothy", "1 Timothy", "timothy-first-epistle-to", "paul", "1 Timothy: the shape of the book",
    "The shape Paul gave his letter, drawn from its own repeated words. Three times he says \"This is a trustworthy saying\" (1:15, 3:1, 4:9), "
    "twice he breaks into praise, \"Amen\" (1:17, 6:16), and twice he charges Timothy before God (5:21, 6:13). He writes so that Timothy "
    "will know \"how each one must conduct himself in God’s household\" (3:15). Christians read some passages of the letter, such as 2:8-15, in different "
    "ways; the drawing shows only how the letter is laid out. Boxes are to scale in verses within their row (a box too short for its name "
    "is widened), and the strip at the foot is the whole book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Greeting and first charge", "short": "Charge", "quote": "\"I entrust you with this command\" (1:18)", "end": "1:20",
      "blocks": [("Greeting", "1:1", "an apostle of Christ Jesus"), ("Stay at Ephesus", "1:3", "stay on at Ephesus"), ("The law", "1:8", "the law is good"),
                 ("Paul's mercy", "1:12", "I thank Christ Jesus"), ("Trustworthy (1)", "1:15", "trustworthy saying"), ("Praise", "1:17", "the King eternal"),
                 ("The command", "1:18", "I entrust you with this command")],
      "brackets": [("\"trustworthy\"", 4, 4, "1:15", "This is a trustworthy saying"), ("\"honor\"", 5, 5, "1:17", "honor and glory")]},
     {"label": "Prayer and worship", "short": "Worship", "quote": "\"First of all, then, I urge\" (2:1)", "end": "2:15",
      "blocks": [("Prayer for all", "2:1", "First of all, then, I urge"), ("One mediator", "2:5", "one mediator"), ("In worship", "2:8", "I want the men everywhere to pray")]},
     {"label": "Overseers and deacons", "short": "Overseers", "quote": "\"This is a trustworthy saying\" (3:1)", "end": "3:16",
      "blocks": [("Overseers", "3:1", "trustworthy saying"), ("Deacons", "3:8", "Deacons likewise"), ("God's household", "3:14", "I am writing you these things"),
                 ("Mystery", "3:16", "mystery of godliness")],
      "brackets": [("\"This is a trustworthy saying\"", 0, 0, "3:1", "This is a trustworthy saying")]},
     {"label": "A good servant of Christ", "short": "Servant", "quote": "\"This is a trustworthy saying, worthy of full acceptance\" (4:9)", "end": "4:16",
      "blocks": [("Later times", "4:1", "in later times"), ("Good servant", "4:6", "a good servant of Christ Jesus"), ("Trustworthy (3)", "4:9", "trustworthy saying"),
                 ("Command and teach", "4:11", "Command and teach these things"), ("Public reading", "4:13", "public reading of Scripture")],
      "brackets": [("\"This is a trustworthy saying\"", 2, 2, "4:9", "This is a trustworthy saying")]},
     {"label": "Widows, elders, slaves", "short": "Household", "quote": "\"I solemnly charge you before God and Christ Jesus\" (5:21)", "end": "6:2",
      "blocks": [("Older and younger", "5:1", "Do not rebuke an older man"), ("Widows", "5:3", "Honor the widows"), ("Elders", "5:17", "Elders who lead effectively"),
                 ("The charge", "5:21", "I solemnly charge you"), ("Slaves", "6:1", "under the yoke of slavery")]},
     {"label": "Money, the last charge", "short": "Last", "quote": "\"I charge you in the presence of God\" (6:13)", "end": "6:21",
      "blocks": [("Teachers", "6:3", "teaches another doctrine"), ("Contentment", "6:6", "godliness with contentment"), ("Money", "6:9", "want to be rich"),
                 ("O man of God", "6:11", "O man of God"), ("The charge", "6:13", "I charge you in the presence of God"), ("Praise", "6:15", "blessed and only Sovereign"),
                 ("The rich", "6:17", "rich in the present age"), ("Guard", "6:20", "O Timothy, guard")],
      "brackets": [("\"To Him be honor\"", 5, 5, "6:16", "To Him be honor")]}],
    articles=["timothy-first-epistle-to"], refs=["1 Timothy 1:15", "1 Timothy 3:15", "1 Timothy 4:9", "1 Timothy 6:20"])

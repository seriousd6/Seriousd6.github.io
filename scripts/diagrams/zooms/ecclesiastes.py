# Ecclesiastes: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py ecclesiastes
BLURB = "Ecclesiastes' own shape: the Teacher's cry of futility at both ends, what he tested and saw under the sun, the refrain to eat and drink, and the conclusion to fear God."
ZOOM = zoom("ecclesiastes", "Ecclesiastes", "ecclesiastes", "wisdom", "Ecclesiastes: the shape of the book",
    "The shape of Ecclesiastes, drawn from its own repeated words. The Teacher's cry \"Futility of futilities\" opens the book "
    "(1:2) and, in a shorter form, closes his speech (12:8). In between he reports what he tested and saw: \"under the sun\" "
    "is in 27 verses, and \"a pursuit of the wind\" in nine (1:14; 6:9). Four times he says to eat and drink and enjoy one's work "
    "(2:24; 3:13; 5:18; 8:15). The book ends with \"Fear God and keep His commandments\" (12:13). Boxes are to scale in verses "
    "within their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. Tap a box "
    "to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "The Teacher begins", "short": "Begins", "quote": "\"These are the words of the Teacher, the son of David, king in Jerusalem\" (1:1)", "end": "1:11",
      "blocks": [("The Teacher", "1:1", "words of the Teacher"), ("Futility", "1:2", "Futility of futilities", "accent"),
                 ("Nothing new", "1:9", "nothing new under the sun")],
      "brackets": [("\"Futility of futilities\"", 1, 1, "1:2", "Futility of futilities")]},
     {"label": "What he tested", "short": "Tested", "quote": "\"I, the Teacher, was king over Israel in Jerusalem\" (1:12)", "end": "2:26",
      "blocks": [("The king", "1:12", "I, the Teacher"), ("Wisdom", "1:16", "grown and increased in wisdom"),
                 ("Pleasure", "2:1", "test you with pleasure"), ("Works", "2:4", "I expanded my pursuits"),
                 ("The same fate", "2:12", "turned to consider wisdom"), ("Eat and drink", "2:24", "eat and drink", "hope")],
      "brackets": [("\"a pursuit of the wind\"", 1, 4, "1:17 2:11 2:17", "pursuit of the wind")]},
     {"label": "Time and oppression", "short": "Time", "quote": "\"To everything there is a season\" (3:1)", "end": "4:16",
      "blocks": [("A time for all", "3:1", "To everything there is a season"), ("Judgment", "3:16", "I saw under the sun"),
                 ("The oppressed", "4:1", "I looked"), ("Two are better", "4:9", "Two are better than one")],
      "brackets": [("\"nothing better\"", 0, 1, "3:12 3:22", "nothing better")]},
     {"label": "God and wealth", "short": "Wealth", "quote": "\"Guard your steps when you go to the house of God\" (5:1)", "end": "6:12",
      "blocks": [("Before God", "5:1", "house of God"), ("Money", "5:10", "loves money"),
                 ("An evil seen", "5:13", "grievous evil I have seen under the sun"), ("Another evil", "6:1", "another evil I have seen under the sun")],
      "brackets": [("\"eat and drink\"", 2, 2, "5:18", "eat and drink")]},
     {"label": "Wisdom and its limits", "short": "Wisdom", "quote": "\"A good name is better than fine perfume\" (7:1)", "end": "8:17",
      "blocks": [("Better", "7:1", "better than"), ("The two ends", "7:15", "futile life"), ("Beyond me", "7:23", "it was beyond me"),
                 ("The king", "8:1", "Who is like the wise man"), ("The wicked", "8:10", "burial of the wicked"),
                 ("Enjoy life", "8:15", "eat and drink and be merry", "hope"), ("The work of God", "8:16", "applied my mind to know wisdom")],
      "brackets": [("\"eat and drink\"", 5, 5, "8:15", "eat and drink")]},
     {"label": "One fate, and what to do", "short": "Fate", "quote": "\"There is a common fate for the righteous and the wicked\" (9:2)", "end": "11:10",
      "blocks": [("One fate", "9:1", "righteous and the wise"), ("Eat your bread", "9:7", "eat your bread with joy", "hope"),
                 ("Time and chance", "9:11", "time and chance"), ("The small city", "9:13", "also seen this wisdom", "story"),
                 ("Folly", "10:1", "dead flies"), ("Cast your bread", "11:1", "Cast your bread"),
                 ("Rejoice", "11:9", "Rejoice, O young man", "hope")]},
     {"label": "Remember, and the end", "short": "End", "quote": "\"Remember your Creator in the days of your youth\" (12:1)", "end": "12:14",
      "blocks": [("Remember", "12:1", "Remember your Creator"), ("Futility again", "12:8", "Futility of futilities", "accent"),
                 ("The Teacher", "12:9", "was the Teacher wise"), ("Conclusion", "12:13", "Fear God and keep His commandments", "accent")],
      "brackets": [("\"Futility of futilities\"", 1, 1, "12:8", "Futility of futilities")]}],
    articles=["ecclesiastes"], refs=["Ecclesiastes 1:2", "Ecclesiastes 3:1", "Ecclesiastes 12:8", "Ecclesiastes 12:13"])

# The parables of Matthew 13 in order, with Jesus' own explanations where He gives them. Teaching drawings survey item 23.
ORDER = 41
BLURB = "The seven parables of Matthew 13 in order, plus the scribe of 13:52, with the explanations Jesus gives for the sower, the weeds and the net."

DIAGRAM = cards(
    "kingdom-parables-matthew-13", "The kingdom parables of Matthew 13",
    "Matthew 13 gathers seven parables, most of them beginning \"The kingdom of heaven is like\". Jesus tells the first four to the crowd by the sea "
    "and the last three to His disciples in the house. He explains the sower and the weeds Himself, and later the net. An eighth picture, the scribe "
    "who brings out old and new treasures, closes the chapter (Matthew 13:52). Read each in order.",
    [
        (None, None, [
            card("seed", "The sower", "Some fell on rocky ground, where it did not have much soil.", "Matthew 13:5",
                 [("Picture", "seed falls on the path, rocky ground, thorns and good soil", "Matthew 13:3"),
                  ("Jesus explains", "\"This is the seed sown along the path\"; the others are those who hear and fall away, are choked, or bear fruit", "Matthew 13:19"),
                  ("Said", "to the crowd")], a="sower", tone="a"),
            card("wheat", "The weeds", "Let both grow together until the harvest.", "Matthew 13:30",
                 [("Picture", "an enemy sows weeds among the wheat"),
                  ("Jesus explains", "\"The field is the world\"; the harvest is the end of the age", "Matthew 13:38"),
                  ("Said", "to the crowd; explained in the house", "Matthew 13:36")], a="tares", tone="a"),
            card("mustard", "The mustard seed", "yet it grows into the largest of garden plants and becomes a tree", "Matthew 13:32",
                 [("Picture", "the smallest of seeds grows large enough for birds to nest"),
                  ("Jesus explains", "no explanation is given"),
                  ("Said", "to the crowd")], a="mustard-seed", tone="a"),
            card("leaven", "The leaven", "mixed into three measures of flour, until all of it was leavened.", "Matthew 13:33",
                 [("Picture", "a woman hides leaven in the flour"),
                  ("Jesus explains", "no explanation is given; see the note below"),
                  ("Said", "to the crowd")], a="leaven", tone="a"),
            card("treasure", "The hidden treasure", "in his joy he went and sold all he had and bought that field.", "Matthew 13:44",
                 [("Picture", "a man finds treasure in a field and hides it again"),
                  ("Jesus explains", "no explanation is given"),
                  ("Said", "to the disciples in the house")], a="treasure", tone="b"),
            card("pearl", "The pearl", "he went away and sold all he had and bought it.", "Matthew 13:46",
                 [("Picture", "a merchant finds one very precious pearl"),
                  ("Jesus explains", "no explanation is given"),
                  ("Said", "to the disciples")], a="pearl", tone="b"),
            card("net", "The net", "sorted the good fish into containers, but threw the bad away.", "Matthew 13:48",
                 [("Picture", "a net catches every kind of fish"),
                  ("Jesus explains", "\"So will it be at the end of the age\": the angels separate the wicked from the righteous", "Matthew 13:49"),
                  ("Said", "to the disciples")], a="net", tone="b"),
            card("scroll", "The scribe and the storeroom", "brings out of his storeroom new treasures as well as old.", "Matthew 13:52",
                 [("Picture", "a homeowner brings out new and old from his storeroom"),
                  ("Jesus explains", "He applies it to \"every scribe who has been discipled in the kingdom of heaven\"", "Matthew 13:52"),
                  ("Said", "to the disciples, after \"Have you understood all these things?\"", "Matthew 13:51")], tone="c"),
        ]),
    ],
    numbered=True,
    legend={"a": "Told to the crowd", "b": "Told to the disciples", "c": "The closing picture"},
    views=[{"title": "The leaven",
            "text": "Jesus gives no explanation. Many readers take the leaven as the kingdom spreading through the world from a small start. "
                    "Others point out that leaven stands for something corrupting elsewhere (\"the leaven of the Pharisees\", Matthew 16:6) and read it as something "
                    "that spreads through the kingdom's visible form. Each reading has long-standing teachers."},
           {"title": "Why parables?",
            "text": "Matthew says Jesus \"did not tell them anything without using a parable\" and ties this to the words \"I will open My mouth in parables\" (Matthew 13:34-35). "
                    "His own answer to the disciples about why He spoke this way is in Matthew 13:10-17."}],
    refs=["Matthew 13:1-9", "Matthew 13:10-17", "Matthew 13:18-23", "Matthew 13:24-30", "Matthew 13:31-33", "Matthew 13:36-43", "Matthew 13:44-52"],
    articles=["parables", "kingdom-of-god"],
    first_on=[],
    members=["sower", "tares", "mustard-seed", "leaven", "treasure", "pearl", "net"],
)

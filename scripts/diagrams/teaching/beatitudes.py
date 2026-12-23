# The eight blessings of Matthew 5:3-12, each with its promise, and Luke's four blessings and four woes beside them.
# Teaching drawings survey item 28. "Ladder" and "two sets of four" are teaching devices, said so in the picture.
ORDER = 22
BLURB = "The eight Beatitudes of Matthew 5, each blessing with its promise, and Luke's four blessings and four woes beside them."

DIAGRAM = cards(
    "beatitudes", "The Beatitudes",
    "Jesus opens the Sermon on the Mount with eight blessings, each in the same form: \"Blessed are...\", and then a promise. "
    "The first and the eighth end with the same promise, \"theirs is the kingdom of heaven\" (Matthew 5:3, 10). The text only lists them; "
    "the order and the sets of four below are ways teachers have read them, and are not in the verses.",
    [
        ("Four blessings of need", "A common way to divide them, not the text's.", [
            card("dot", "The poor in spirit", "Blessed are the poor in spirit, for theirs is the kingdom of heaven", "Matthew 5:3",
                 [("Promise", "the kingdom of heaven"),
                  ("Luke", "\"Blessed are you who are poor, for yours is the kingdom of God\"", "Luke 6:20")], a="poor", tone="a"),
            card("water", "Those who mourn", "Blessed are those who mourn, for they will be comforted", "Matthew 5:4",
                 [("Promise", "comfort"),
                  ("Luke", "\"Blessed are you who weep now, for you will laugh\"", "Luke 6:21")], a="mourn", tone="a"),
            card("staff", "The meek", "Blessed are the meek, for they will inherit the earth", "Matthew 5:5",
                 [("Promise", "the earth"), ("Behind it", "\"the meek will inherit the land\"", "Psalm 37:11")], a="meekness", tone="a"),
            card("bread", "Hunger and thirst for righteousness", "Blessed are those who hunger and thirst for righteousness, for they will be filled", "Matthew 5:6",
                 [("Promise", "to be filled"),
                  ("Luke", "\"Blessed are you who hunger now, for you will be filled\"", "Luke 6:21")], tone="a"),
        ]),
        ("Four blessings of life with others and with God", "The same device.", [
            card("hand", "The merciful", "Blessed are the merciful, for they will be shown mercy", "Matthew 5:7",
                 [("Promise", "mercy shown to them")], a="mercy", tone="b"),
            card("eye", "The pure in heart", "Blessed are the pure in heart, for they will see God", "Matthew 5:8",
                 [("Promise", "they will see God")], a="purity", tone="b"),
            card("handshake", "The peacemakers", "Blessed are the peacemakers, for they will be called sons of God", "Matthew 5:9",
                 [("Promise", "to be called sons of God")], a="peace", tone="b"),
            card("crown", "Persecuted for righteousness", "Blessed are those who are persecuted because of righteousness, for theirs is the kingdom of heaven", "Matthew 5:10",
                 [("Promise", "the kingdom of heaven"),
                  ("Then", "\"Blessed are you when people insult you, persecute you\" (Matthew 5:11), \"Rejoice and be glad, because great is your reward in heaven\" (Matthew 5:12)")],
                 a="persecution", tone="b"),
        ]),
    ],
    numbered=True, cols=4,
    legend={"a": "Matthew 5:3-6", "b": "Matthew 5:7-10"},
    views=[{"title": "Luke's blessings and woes",
            "text": "Luke 6:20-26 gives four blessings and four woes, spoken to the disciples. The blessings: \"Blessed are you who are poor\" (Luke 6:20), "
                    "\"you who hunger now\" (Luke 6:21), \"you who weep now\" (Luke 6:21), and \"you when people hate you\" (Luke 6:22). "
                    "Each has a woe against it: \"woe to you who are rich\" (Luke 6:24), \"Woe to you who are well fed now\" (Luke 6:25), "
                    "\"Woe to you who laugh now\" (Luke 6:25), and \"Woe to you when all men speak well of you\" (Luke 6:26). "
                    "Matthew says \"poor in spirit\" and \"hunger and thirst for righteousness\" where Luke says only poor and hungry. "
                    "Some readers take them as one teaching told in two ways; some as two occasions on which Jesus taught alike."},
           {"title": "A ladder, or a list?",
            "text": "Some teachers read the eight as steps, each leading to the next, from poverty of spirit to peacemaking. That is a teaching device. "
                    "Matthew gives the blessings in a row and does not number them or say that one comes before another. "
                    "Another way to read them is as eight pictures of one kind of person, a citizen of the kingdom."}],
    refs=["Matthew 5:3-12", "Luke 6:20-26", "Psalm 37:11"],
    articles=["sermon-on-the-mount", "kingdom-of-god"],
    first_on=[],
    members=["poor", "mourn", "meekness", "mercy", "purity", "peace", "persecution", "righteousness"],
)

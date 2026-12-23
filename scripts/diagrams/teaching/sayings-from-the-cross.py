# The seven sayings from the cross in the order often taught, with the Gospel that records each. Teaching drawings survey item 70.
ORDER = 112
BLURB = "The seven sayings of Jesus from the cross in the order often taught, each with the Gospel that records it."

DIAGRAM = cards(
    "sayings-from-the-cross", "Seven sayings from the cross",
    "Each Gospel records some of what Jesus said while He hung on the cross, and no Gospel has all seven. "
    "The numbering here is a harmony of the four Gospels, a teaching tradition that sets the sayings in the order most often taught; the Gospels themselves do not number them. "
    "Luke gives three, John three, and Matthew and Mark one, the same cry.",
    [
        ("In the order often taught", None, [
            card("prayer", "1. Father, forgive them", "Father, forgive them, for they do not know what they are doing.", "Luke 23:34",
                 [("Gospel", "Luke only")], a="forgiveness-of-sin", tone="a"),
            card("gate", "2. Today in Paradise", "Truly I tell you, today you will be with Me in Paradise.", "Luke 23:43",
                 [("Gospel", "Luke only; said to one of the two men crucified beside Him"),
                  ("Place", "the man had asked, \"Jesus, remember me when You come into Your kingdom\"", "Luke 23:42")], a="paradise", tone="a"),
            card("family", "3. Here is your son", "Woman, here is your son.", "John 19:26",
                 [("Gospel", "John only"),
                  ("Then", "\"Here is your mother.\" The disciple \"took her into his home\"", "John 19:27")], tone="b"),
            card("cloud", "4. Why have You forsaken Me?", "My God, My God, why have You forsaken Me?", "Matthew 27:46",
                 [("Gospel", "Matthew and Mark; in Mark He cries \"Eloi, Eloi, lema sabachthani?\"", "Mark 15:34"),
                  ("Behind it", "the first words of Psalm 22: \"My God, my God, why have You forsaken me?\"", "Psalm 22:1")], tone="c"),
            card("water", "5. I am thirsty", "I am thirsty.", "John 19:28",
                 [("Gospel", "John only"),
                  ("Then", "\"a jar of sour wine was sitting there\"", "John 19:29")], tone="b"),
            card("scroll", "6. It is finished", "It is finished.", "John 19:30",
                 [("Gospel", "John only"),
                  ("Then", "\"bowing His head, He yielded up His spirit\"", "John 19:30")], tone="b"),
            card("hand", "7. Into Your hands", "Father, into Your hands I commit My Spirit.", "Luke 23:46",
                 [("Gospel", "Luke only"),
                  ("Behind it", "\"Into Your hands I commit my spirit\"", "Psalm 31:5")], tone="a"),
        ]),
    ],
    legend={"a": "Luke", "b": "John", "c": "Matthew and Mark"},
    views=[{"title": "The order is a harmony",
            "text": "Because no Gospel has all seven, the order comes from fitting the four accounts together, and writers differ on where a saying belongs. "
                    "Most place the saying about thirst (John 19:28) and \"It is finished\" (John 19:30) late, as John does, and the cry from Psalm 22 near the ninth hour (Matthew 27:46)."}],
    refs=["Luke 23:34", "Luke 23:43", "John 19:26", "Matthew 27:46", "John 19:28", "John 19:30", "Luke 23:46"],
    articles=["crucifixion", "cross"],
    first_on=["crucifixion"],
    members=["golgotha", "paradise", "penitent", "forgiveness-of-sin", "jesus-christ"],
    numbered=True,
)

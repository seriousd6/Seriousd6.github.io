# The seven "I am" sayings with a picture in John, each with where it was said and the Old Testament words behind it;
# then the sayings where "I am" stands alone. Teaching drawings survey item 26.
ORDER = 10
BLURB = "The seven \"I am\" sayings of John with a picture, each with its setting and the Old Testament words behind it, and the \"I am\" that stands alone."

DIAGRAM = cards(
    "i-am-sayings", "The \"I am\" sayings in John",
    "Seven times in John's Gospel Jesus says \"I am\" with a picture: bread, light, a gate, a shepherd, the resurrection, the way, a vine. "
    "Each is spoken into a scene, and most take up a picture the Old Testament had already given to the LORD or to His promised King. "
    "Beside them stand sayings where \"I am\" has no picture at all, which sent His hearers back to the name God gave Moses at the bush: "
    "\"I AM WHO I AM\" (Exodus 3:14).",
    [
        ("Seven sayings with a picture", None, [
            card("bread", "The bread of life", "I am the bread of life. Whoever comes to Me will never hunger", "John 6:35",
                 [("Said", "in the synagogue at Capernaum, the day after the five thousand were fed", "John 6:59"),
                  ("Behind it", "manna, \"bread from heaven\" in the wilderness", "Exodus 16:4")], a="bread", tone="a"),
            card("lamp", "The light of the world", "I am the light of the world. Whoever follows Me will never walk in the darkness", "John 8:12",
                 [("Said", "in the temple courts at the Feast of Tabernacles; said again before He opened a blind man's eyes", "John 9:5"),
                  ("Behind it", "the Servant made \"a light for the nations\"", "Isaiah 49:6")], a="light", tone="a"),
            card("door", "The gate", "I am the gate. If anyone enters through Me, he will be saved", "John 10:9",
                 [("Said", "to the Pharisees who had cast out the man born blind", "John 10:7"),
                  ("Behind it", "\"This is the gate of the LORD; the righteous shall enter through it\"", "Psalm 118:20")], a="gate", tone="a"),
            card("staff", "The good shepherd", "I am the good shepherd. The good shepherd lays down His life for the sheep", "John 10:11",
                 [("Said", "in the same talk, against the hired hand who runs", "John 10:14"),
                  ("Behind it", "\"The LORD is my shepherd\" (Psalm 23:1), and the one shepherd God promised, \"My servant David\"", "Ezekiel 34:23")],
                 a="shepherd", tone="a"),
            card("sunrise", "The resurrection and the life", "I am the resurrection and the life. Whoever believes in Me will live, even though he dies", "John 11:25",
                 [("Said", "to Martha at Bethany, before He called Lazarus out of the tomb", "John 11:43"),
                  ("Behind it", "\"Your dead will live; their bodies will rise\"", "Isaiah 26:19")], a="resurrection", tone="a"),
            card("road", "The way, the truth and the life", "I am the way and the truth and the life. No one comes to the Father except through Me", "John 14:6",
                 [("Said", "to the disciples at the supper, the night He was betrayed", "John 13:1"),
                  ("Behind it", "\"Prepare the way for the LORD\", the voice John the Baptist took up", "Isaiah 40:3")], tone="a"),
            card("vine", "The true vine", "I am the true vine, and My Father is the keeper of the vineyard", "John 15:1",
                 [("Said", "the same night, after \"Get up! Let us go on from here\"", "John 14:31"),
                  ("Behind it", "Israel the vine brought out of Egypt, the vineyard that gave bad fruit", "Psalm 80:8")], a="vine", tone="a"),
        ]),
        ("\"I am\" with no picture", "Here the words stand alone. The hearers took the last one as a claim to God's own name: they picked up stones (John 8:59).", [
            card("fire", "Before Abraham", "before Abraham was born, I am!", "John 8:58",
                 [("Behind it", "\"I AM WHO I AM\"", "Exodus 3:14")], a="i-am-that-i-am", tone="b"),
            card("dot", "Unless you believe", "unless you believe that I am He, you will die in your sins", "John 8:24",
                 [("Note", "\"He\" is added in English; the Greek has only \"I am\", as in 8:58")], tone="b"),
            card("dot", "When it comes to pass", "when it comes to pass, you will believe that I am He", "John 13:19",
                 [("Note", "spoken of Judas's betrayal, before it happened")], tone="b"),
            card("dot", "In the garden", "When Jesus said, \"I am He,\" they drew back and fell to the ground", "John 18:6",
                 [("Note", "to the soldiers who came to arrest Him")], tone="b"),
        ]),
    ],
    legend={"a": "With a picture", "b": "\"I am\" alone"},
    views=[{"title": "How many?",
            "text": "The seven with a picture are the usual count. Some add \"I am the light of the world\" again at John 9:5, or count \"I am the gate\" "
                    "twice (John 10:7, 9) and \"I am the good shepherd\" twice (10:11, 14), but these are the same sayings repeated. The sayings with "
                    "no picture are counted in different ways too, because in some of them \"I am\" can also be read as an ordinary \"It is I\"."}],
    refs=["John 6:35", "John 8:12", "John 10:9", "John 10:11", "John 11:25", "John 14:6", "John 15:1", "John 8:58", "Exodus 3:14"],
    articles=["i-am-that-i-am", "john-gospel-of"],
    first_on=["i-am-that-i-am"],
    members=["bread", "light", "gate", "shepherd", "resurrection", "vine", "manna", "lazarus", "tabernacles-feast-of"],
)

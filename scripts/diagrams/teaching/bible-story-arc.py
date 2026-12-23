# The Bible's story told in six acts (creation, fall, Israel, Christ, the church, new creation), with the four-act and five-act counts noted.
# Teaching drawings survey item 5. The acts are a teaching device; the Bible does not number them.
ORDER = 71
BLURB = "The Bible's one story in six numbered acts, from creation to new creation, each with its key passage, and how teachers count the acts differently."

DIAGRAM = cards(
    "bible-story-arc", "The Bible's story in acts",
    "Teachers often tell the Bible as one story with acts, like a play. The six here run from creation to new creation, and each card gives a key passage and the words of the text. "
    "The numbering is a teaching device: the Bible does not divide itself into acts, and teachers count them in different ways (see the note below the cards).",
    [
        (None, None, [
            card("seed", "Creation", "In the beginning God created the heavens and the earth.", "Genesis 1:1",
                 [("Where", "Genesis 1-2"),
                  ("Verdict", "\"it was very good\"", "Genesis 1:31"),
                  ("Placed in", "the garden \"to cultivate and keep it\"", "Genesis 2:15")], a="creation", tone="a"),
            card("tree", "Fall", "she took the fruit and ate it. She also gave some to her husband who was with her, and he ate it.", "Genesis 3:6",
                 [("Where", "Genesis 3"),
                  ("Result", "\"through one man\" sin entered the world, and death through sin", "Romans 5:12"),
                  ("Hope", "the woman's offspring \"will crush your head\"", "Genesis 3:15")], a="fall-of-man", tone="b"),
            card("family", "Israel", "unto Me you shall be a kingdom of priests and a holy nation.", "Exodus 19:6",
                 [("Where", "Genesis 12 to the Old Testament's close"),
                  ("Begins", "\"all the families of the earth will be blessed through you\"", "Genesis 12:3"),
                  ("The LORD said", "\"I am the LORD your God, who brought you out of the land of Egypt\"", "Exodus 20:2")], a="israel", tone="c"),
            card("son", "Christ", "But when the time had fully come, God sent His Son, born of a woman, born under the law,", "Galatians 4:4",
                 [("Where", "the four Gospels"),
                  ("He said", "\"The time is fulfilled... and the kingdom of God is near.\"", "Mark 1:15"),
                  ("John says", "\"The Word became flesh and made His dwelling among us.\"", "John 1:14")], a="jesus-christ", tone="d"),
            card("fire", "The church", "you will be My witnesses in Jerusalem, and in all Judea and Samaria, and to the ends of the earth.", "Acts 1:8",
                 [("Where", "Acts and the letters"),
                  ("Who", "\"a chosen people, a royal priesthood, a holy nation\"", "1 Peter 2:9"),
                  ("Built", "\"with Christ Jesus Himself as the cornerstone\"", "Ephesians 2:20")], a="church", tone="e"),
            card("sunrise", "New creation", "Then I saw a new heaven and a new earth, for the first heaven and earth had passed away", "Revelation 21:1",
                 [("Where", "Revelation 21-22"),
                  ("God with us", "\"the dwelling place of God is with man\"", "Revelation 21:3"),
                  ("He says", "\"Behold, I make all things new.\"", "Revelation 21:5")], a="new-heavens", tone="a"),
        ]),
    ],
    numbered=True,
    legend={"a": "God's good world, made and made new", "b": "The break", "c": "The people of the promise", "d": "The promised Son", "e": "The people sent out"},
    views=[{"title": "Four acts, five, or six?",
            "text": "Many teachers count four: creation, fall, redemption, consummation (the new creation). Here redemption is split into three acts (Israel, Christ, the church), "
                    "and some teachers split it differently: one common five-act form is creation, fall, Israel, Jesus, the church, with the new creation as the last scene of the fifth act, "
                    "and some six-act tellings put the return of the King as its own act. All of them tell the same story; they differ only in where they draw the lines."},
           {"title": "The fall",
            "text": "All the historic churches teach that humanity fell and that Christ answers the fall: \"as in Adam all die, so in Christ all will be made alive\" (1 Corinthians 15:22). "
                    "They differ on how to speak about what the fall passed to Adam's children (Romans 5:12), for example whether to call it inherited guilt or inherited death and weakness."}],
    refs=["Genesis 1:1", "Genesis 3:6", "Exodus 19:6", "Galatians 4:4", "Acts 1:8", "Revelation 21:1"],
    links=[{"label": "The promise thread", "href": "biblepedia/?cat=diagrams#diagram-promise-thread"}],
    articles=["creation", "fall-of-man", "redemption", "church"],
    members=["israel", "abraham", "jesus-christ", "new-heavens", "adam"],
)

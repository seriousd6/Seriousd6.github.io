# Luke 24:44, "the Law of Moses, the Prophets, and the Psalms", laid on the Hebrew Bible's three parts in the order Jesus' Bible was arranged.
# Teaching drawings survey item 13.
ORDER = 73
BLURB = "The Hebrew Bible's three parts, Torah, Prophets and Writings, with the books in each, and what Jesus said of them in Luke 24."

DIAGRAM = cards(
    "law-prophets-psalms", "The Law, the Prophets and the Psalms",
    "Jews of Jesus' day arranged their Scriptures in three parts, and Jesus names them on the evening of the resurrection: \"the Law of Moses, the Prophets, and the Psalms\" (Luke 24:44). "
    "The three cards show the books in each part in the order of the Hebrew Bible, which is not the order of most English Old Testaments. "
    "The last two cards give what Jesus says of all three.",
    [
        ("Jesus' Bible, in three parts", "The same books as the Protestant Old Testament, grouped and ordered differently", [
            card("tablets", "The Law (Torah)", "the Law of Moses", "Luke 24:44",
                 [("Books", "Genesis, Exodus, Leviticus, Numbers, Deuteronomy"),
                  ("Also called", "\"Book of the Law\"", "Deuteronomy 31:26"),
                  ("Count", "five books")], a="law-of-moses", tone="a"),
            card("scroll", "The Prophets", "all the Prophets", "Luke 24:27",
                 [("Former", "Joshua, Judges, Samuel, Kings"),
                  ("Latter", "Isaiah, Jeremiah, Ezekiel, and the Twelve (Hosea to Malachi) as one book"),
                  ("Count", "eight books")], a="prophets", tone="b"),
            card("book", "The Writings", "the Psalms", "Luke 24:44",
                 [("Books", "Psalms, Proverbs, Job; Song of Songs, Ruth, Lamentations, Ecclesiastes, Esther; Daniel, Ezra-Nehemiah, Chronicles"),
                  ("Count", "eleven books, ending with Chronicles")], a="hagiographa", tone="c"),
        ]),
        ("What Jesus says of all three", "Luke 24, the evening of the resurrection", [
            card("scroll", "On the road to Emmaus", "beginning with Moses and all the Prophets, He explained to them what was written in all the Scriptures about Himself.", "Luke 24:27",
                 [("They said", "\"Were not our hearts burning within us\" as He \"opened the Scriptures\" to them", "Luke 24:32"),
                  ("He had asked", "\"Was it not necessary for the Christ to suffer these things and then to enter His glory?\"", "Luke 24:26")], a="emmaus", tone="d"),
            card("eye", "To the eleven", "Everything must be fulfilled that is written about Me in the Law of Moses, the Prophets, and the Psalms.", "Luke 24:44",
                 [("Then", "\"He opened their minds to understand the Scriptures\"", "Luke 24:45"),
                  ("What is written", "\"The Christ will suffer and rise from the dead on the third day\"", "Luke 24:46")], tone="d"),
        ]),
    ],
    legend={"a": "Part one", "b": "Part two", "c": "Part three", "d": "What Jesus says"},
    views=[{"title": "\"The Psalms\" or \"the Writings\"?",
            "text": "Jesus names the Psalms, not the whole third part. Many scholars read this as the Psalms standing for that part, since the Psalms are its first and largest book; others read it as naming the book itself. "
                    "Often Jesus and the writers of the New Testament use a shorter phrase, \"the Law and the Prophets\" (Matthew 22:40), for the whole of Scripture."},
           {"title": "Two orders",
            "text": "The Hebrew order above, with 24 books by the Jewish count, holds the same writings as the 39 books of the Protestant Old Testament. English Bibles follow the order of the Greek Old Testament: law, history, poetry, prophets. "
                    "Catholic and Orthodox Old Testaments also hold books that are not in the Hebrew Bible; see \"The Bible in numbers\"."}],
    refs=["Luke 24:27", "Luke 24:44-47", "Matthew 22:40", "Deuteronomy 31:24-26"],
    links=[{"label": "The Bible in numbers", "href": "biblepedia/?cat=diagrams#diagram-bible-in-numbers"}],
    articles=["law-of-moses", "prophets", "hagiographa", "canon-of-the-old-testament"],
    first_on=["hagiographa"],
    members=["psalms", "moses", "scripture", "old-testament"],
)

# The witnesses to the Old and New Testament text. Teaching drawings survey item 67.
ORDER = 106
BLURB = "The Old Testament witnesses and the New Testament text families, with the Textus Receptus and critical-text positions given fairly."

DIAGRAM = cards(
    "manuscript-families", "The witnesses to the Bible's text",
    "No original of any biblical book survives. We have thousands of copies, grouped by kind. The picture lists the main witnesses for the Old Testament and for the New Testament, "
    "with dated facts. Christians weigh them in different ways; the view below gives the two main positions on the New Testament equal space.",
    [
        ("The Old Testament", None, [
            card("scroll", "Masoretic Text", "they have been entrusted with the very words of God.", "Romans 3:2",
                 [("What", "the Hebrew text as the Masoretes fixed it, with vowel points, in the Middle Ages"),
                  ("Oldest", "the Leningrad Codex, dated AD 1008 or 1009")], tone="a", a="manuscripts-of-the-old-testament"),
            card("scroll", "Septuagint", None, None,
                 [("What", "the Hebrew Scriptures in Greek, translated in Alexandria from the third century BC"),
                  ("Early copies", "great Christian codices of the fourth century")], tone="a", a="septuagint"),
            card("jar", "Dead Sea Scrolls", None, None,
                 [("Found", "from 1947 in caves at Qumran"),
                  ("Date", "copies from about the third century BC to the first century AD, including a full Isaiah scroll")], tone="a", a="dead-sea"),
            card("scales", "Samaritan Pentateuch", None, None,
                 [("What", "the five books of Moses as the Samaritan community has kept them"),
                  ("Note", "agrees with the Masoretic Text in most places and differs in some")], tone="a", a="samaritan-pentateuch"),
        ]),
        ("The New Testament", None, [
            card("scroll", "The papyri", None, None,
                 [("What", "fragments and books on papyrus, from the second century on"),
                  ("Earliest", "the John Rylands fragment of John 18, from the early second century")], tone="b", a="papyrus"),
            card("book", "Sinaiticus and Vaticanus", None, None,
                 [("What", "two great Greek codices of the fourth century, each with most of the Bible"),
                  ("Found", "Sinaiticus at Saint Catherine's Monastery, shown to the West in the 1840s and 1859; Vaticanus in the Vatican Library")], tone="b", a="sinaiticus-codex"),
            card("wheat", "The Byzantine majority", None, None,
                 [("What", "the large body of later Greek manuscripts, mostly from the ninth century on, that agree with one another more often than with the earlier witnesses"),
                  ("Used", "in the Greek Church through the Middle Ages")], tone="b", a="manuscripts-of-the-new-testament"),
            card("table", "The Textus Receptus", None, None,
                 [("1516", "Erasmus published the first printed Greek New Testament"),
                  ("Then", "later editions followed (Stephanus 1550, Elzevir 1633); the King James Version (1611) was made from this tradition")], tone="b"),
            card("star", "Today's critical editions", None, None,
                 [("1881", "Westcott and Hort published a critical Greek text"),
                  ("Now", "the Nestle-Aland and United Bible Societies editions, which weigh all the witnesses and are revised as new manuscripts are found")], tone="b"),
        ]),
    ],
    legend={"a": "Old Testament", "b": "New Testament"},
    views=[{"title": "Which text?",
            "text": "Two positions are held by Christians today. "
                    "One holds that God preserved His word through the Church's use of the Greek text, and so follows the Textus Receptus or the Byzantine Majority Text; "
                    "its supporters point to the great number of manuscripts that agree and to the long use of that text in the churches. "
                    "The other follows the critical text, which weighs all the witnesses and gives great weight to the earliest, such as the papyri, Sinaiticus and Vaticanus; "
                    "its supporters point to their age and to the variations among the later copies. "
                    "Most differences are in spelling and word order; a few longer passages are in question, such as Mark 16:9-20, John 7:53-8:11 and the added words of 1 John 5:7-8, and each side weighs them by its own method."}],
    refs=["Romans 3:2"],
    articles=["manuscripts-of-the-old-testament", "manuscripts-of-the-new-testament"],
    first_on=[],
    members=[],
    cols=2,
)

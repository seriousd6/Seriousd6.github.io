# One card for each group of Bible books, naming where the New Testament itself finds Christ in that group.
# Teaching drawings survey item 15, kept to links with New Testament backing; no line is made for a single book on the drawing's own say-so.
ORDER = 75
BLURB = "Eight groups of Bible books, each with the New Testament verse that finds Christ in it: the Law, History, Poetry, Prophets, Gospels, Acts, Letters and Revelation."

DIAGRAM = cards(
    "christ-in-every-book", "Christ in every part of the Bible",
    "Jesus said that all the Scriptures speak of Him (Luke 24:27), and the New Testament writers follow Him. The cards give one for each group of books, with the New Testament verse that finds Christ there. "
    "Only links the New Testament itself makes are drawn, so the cards are for groups, not for each of the 66 books.",
    [
        ("The Old Testament", "What Jesus and the apostles say of it", [
            card("tablets", "The Law", "If you had believed Moses, you would believe Me, because he wrote about Me.", "John 5:46",
                 [("Also", "\"The LORD your God will raise up for you a prophet like me\"", "Deuteronomy 18:15"),
                  ("Peter says", "that prophet is Jesus", "Acts 3:20-22")], a="law-of-moses", tone="a"),
            card("crown", "History", "From the descendants of this man, God has brought to Israel the Savior Jesus, as He promised.", "Acts 13:23",
                 [("Said of", "David, \"a man after My own heart\"", "Acts 13:22"),
                  ("Also", "\"The Lord God will give Him the throne of His father David\"", "Luke 1:32")], a="david", tone="a"),
            card("scroll", "Poetry and Psalms", "David spoke about the resurrection of the Christ, that He was not abandoned to Hades, nor did His body see decay.", "Acts 2:31",
                 [("Old Testament", "Psalm 16:10"),
                  ("Also", "the Father says of the Son, \"Your throne, O God, endures forever and ever\"", "Hebrews 1:8"),
                  ("Jesus", "\"Everything must be fulfilled that is written about Me... and the Psalms\"", "Luke 24:44")], a="psalms", tone="a"),
            card("mouth", "The Prophets", "the prophets who foretold the grace to come to you searched and investigated carefully", "1 Peter 1:10",
                 [("They asked about", "\"the sufferings of Christ and the glories to follow\"", "1 Peter 1:11"),
                  ("Also", "\"All the prophets testify about Him\"", "Acts 10:43"),
                  ("Isaiah 53", "Philip \"told him the good news about Jesus\" from it", "Acts 8:35")], a="prophets", tone="a"),
        ]),
        ("The New Testament", "What it says of itself", [
            card("book", "The Gospels", "these are written so that you may believe that Jesus is the Christ, the Son of God", "John 20:31",
                 [("Mark begins", "\"the gospel of Jesus Christ, the Son of God\"", "Mark 1:1"),
                  ("Matthew begins", "\"Jesus Christ, the son of David, the son of Abraham\"", "Matthew 1:1")], a="gospels", tone="b"),
            card("feet", "Acts", "explaining and proving that the Christ had to suffer and rise from the dead.", "Acts 17:3",
                 [("Paul", "\"persuading them about Jesus from the Law of Moses and the Prophets\"", "Acts 28:23"),
                  ("Before Agrippa", "\"nothing beyond what the prophets and Moses said would happen\"", "Acts 26:22")], a="acts-of-the-apostles", tone="b"),
            card("scroll", "The Letters", "the gospel He promised beforehand through His prophets in the Holy Scriptures, regarding His Son", "Romans 1:2-3",
                 [("Paul's first point", "\"Christ died for our sins according to the Scriptures\"", "1 Corinthians 15:3"),
                  ("And", "\"He was raised on the third day according to the Scriptures\"", "1 Corinthians 15:4")], tone="b"),
            card("lamp", "Revelation", "This is the revelation of Jesus Christ", "Revelation 1:1",
                 [("An angel says", "\"the testimony of Jesus is the spirit of prophecy\"", "Revelation 19:10"),
                  ("Names", "\"the Lion of the tribe of Judah, the Root of David\"", "Revelation 5:5")], a="revelation", tone="b"),
        ]),
    ],
    legend={"a": "In the Old Testament", "b": "In the New Testament"},
    views=[{"title": "Which books are left out?",
            "text": "The New Testament names no link to Christ for every book, and the drawing does not invent one. Esther, Ruth, Ecclesiastes and the Song of Songs, for example, are never quoted that way. "
                    "Teachers have long found Christ in these books too, and Christians differ on how far such readings may go; the cards here keep to what the New Testament says in its own words."},
           {"title": "How to read the verses",
            "text": "\"Beginning with Moses and all the Prophets, He explained to them what was written in all the Scriptures about Himself\" (Luke 24:27). "
                    "The New Testament does not give a list of verses, so each group card shows a sample, not the whole."}],
    refs=["Luke 24:27", "John 5:46", "Acts 13:22-23", "Acts 2:25-31", "1 Peter 1:10-11", "John 20:31", "Acts 17:2-3", "Romans 1:1-4", "Revelation 1:1"],
    links=[{"label": "Shadow and substance", "href": "biblepedia/?cat=diagrams#diagram-shadow-and-substance"}],
    articles=["scripture", "messiah", "prophets"],
    first_on=["messiah"],
    members=["law-of-moses", "psalms", "gospels", "acts-of-the-apostles", "revelation", "david"],
)

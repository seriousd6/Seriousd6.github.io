# Scripture and Tradition in the three traditions. Teaching drawings survey item 49, framed as N - theology asked (2026-12-22).
ORDER = 93
BLURB = "What all churches say of Scripture, then the Protestant, Catholic and Orthodox teaching on how Scripture and Tradition relate."

DIAGRAM = cards(
    "scripture-and-tradition", "Scripture and Tradition",
    "All the historic churches hold that Scripture is God's word, given by the Holy Spirit through men. They differ on how Scripture "
    "relates to the teaching handed down in the Church. The three cards give each tradition's view in its own terms and with equal "
    "room, citing its own documents. The verse at the heart of the question is 2 Thessalonians 2:15, which each reads in its own way.",
    [
        ("What every church holds", None, [
            card("book", "Scripture is God-breathed", "All Scripture is God-breathed", "2 Timothy 3:16",
                 [("Why", "\"no such prophecy was ever brought forth by the will of man, but men spoke from God as they were carried along by the Holy Spirit\" (2 Peter 1:21)"),
                  ("Also", "no prophecy of Scripture \"comes from one's own interpretation\" (2 Peter 1:20)")], tone="plain", a="inspiration"),
        ]),
        ("How Scripture and Tradition relate", "Each in its own words, given equal room.", [
            card("book", "Scripture first and only", "able to make you wise for salvation through faith in Christ Jesus", "2 Timothy 3:15",
                 [("Taught in", "Protestant churches: Westminster Confession 1 (Scripture the rule of faith and life)"),
                  ("In brief", "Scripture is the only infallible rule; creeds, councils and teachers are tested by it"),
                  ("Evangelicals", "the Chicago Statement on Biblical Inerrancy (1978) states that Scripture is without error")], tone="b", a="scripture"),
            card("scroll", "Scripture and Tradition together", "cling to the traditions we taught you, whether by speech or by letter", "2 Thessalonians 2:15",
                 [("Taught in", "Catholic teaching: Dei Verbum 9-11; Council of Trent, session 4"),
                  ("In brief", "Scripture and Tradition flow from one source; the Church's teaching office, under the pope and bishops, gives the authentic reading"),
                  ("On error", "Dei Verbum 11: Scripture teaches without error the truth God willed for our salvation")], tone="a", a="tradition"),
            card("lampstand", "Scripture within Holy Tradition", "They devoted themselves to the apostles' teaching", "Acts 2:42",
                 [("Taught in", "Orthodox teaching"),
                  ("In brief", "Scripture is the heart of Holy Tradition, which is the Church's whole life of faith: worship, the councils and the Fathers"),
                  ("Reading", "Scripture is read within the Church that received and handed it on")], tone="c", a="canon"),
        ]),
    ],
    legend={"plain": "Common ground", "a": "Catholic teaching", "b": "Protestant teaching", "c": "Orthodox teaching"},
    views=[{"title": "Reading 2 Thessalonians 2:15",
            "text": "Paul tells the church to hold to the teaching he gave \"by speech or by letter\" (2 Thessalonians 2:15). Catholic and "
                    "Orthodox teaching read this as showing that apostolic teaching came by two channels, and that the unwritten one continues in the Church. "
                    "Protestant teaching reads it as the apostles' teaching, given by word then and now fixed in their writings."}],
    refs=["2 Timothy 3:14-17", "2 Peter 1:19-21", "2 Thessalonians 2:13-17", "John 17:17"],
    articles=["scripture", "tradition"],
    first_on=[],
    members=["inspiration", "canon", "church"],
)

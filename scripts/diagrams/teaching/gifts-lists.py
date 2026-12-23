# The lists of gifts in Romans 12, 1 Corinthians 12, Ephesians 4 and 1 Peter 4, four groups, lists only; then the two readings on sign gifts.
# Teaching drawings survey item 33.
ORDER = 29
BLURB = "The four New Testament lists of gifts side by side: Romans 12, 1 Corinthians 12, Ephesians 4 and 1 Peter 4, and where Christians differ."

DIAGRAM = cards(
    "gifts-lists", "The lists of gifts",
    "Four passages list gifts God gives to His people. No two lists are the same, and none says it is complete. "
    "Romans 12 and 1 Peter 4 speak of what a believer does, 1 Corinthians 12 gives two lists, and Ephesians 4 names people given to the church. "
    "This picture gives the lists only; where Christians differ over some of the gifts is set out below.",
    [
        ("Romans 12:6-8", "Gifts \"according to the grace given us\".", [
            card("scroll", "Seven gifts", "We have different gifts according to the grace given us", "Romans 12:6",
                 [("Words", "prophecy, teaching, encouraging", "Romans 12:6"),
                  ("Deeds", "serving, giving, leading, showing mercy", "Romans 12:7"),
                  ("Manner", "\"generously\"; \"with diligence\"; \"cheerfully\"; prophecy \"in proportion to his faith\" (Romans 12:6)", "Romans 12:8")], tone="a"),
        ]),
        ("1 Corinthians 12", "Two lists in one chapter.", [
            card("key", "Gifts through the Spirit", "To one there is given through the Spirit the message of wisdom, to another the message of knowledge by the same Spirit", "1 Corinthians 12:8",
                 [("Then", "faith, healing, miracles, prophecy, distinguishing spirits", "1 Corinthians 12:9"),
                  ("And", "speaking in various tongues, interpretation of tongues", "1 Corinthians 12:10")], a="spiritual-gifts", tone="b"),
            card("body", "Appointed in the church", "in the church God has appointed first of all apostles, second prophets, third teachers", "1 Corinthians 12:28",
                 [("Then", "miracles, healing, helping, administration, tongues", "1 Corinthians 12:28"),
                  ("Why", "the chapter begins, \"I do not want you to be uninformed\"", "1 Corinthians 12:1")], tone="b"),
            card("dot", "Not all the same", "Do all have gifts of healing? Do all speak in tongues? Do all interpret?", "1 Corinthians 12:30",
                 [("Before", "\"Are all apostles? Are all prophets? Are all teachers?\"", "1 Corinthians 12:29")], tone="b"),
        ]),
        ("Ephesians 4:11", "Gifts that are people.", [
            card("staff", "Given to the church", "it was He who gave some to be apostles, some to be prophets, some to be evangelists, and some to be pastors and teachers", "Ephesians 4:11",
                 [("Note", "four gifts that are people", "Ephesians 4:11")], a="evangelist", tone="c"),
        ]),
        ("1 Peter 4:10-11", "Two kinds, speaking and serving.", [
            card("hand", "Good stewards of grace", "As good stewards of the manifold grace of God, each of you should use whatever gift he has received to serve one another", "1 Peter 4:10",
                 [("Speaking", "\"as one conveying the words of God\"", "1 Peter 4:11"),
                  ("Serving", "\"with the strength God provides\"", "1 Peter 4:11"),
                  ("Aim", "\"so that in all things God may be glorified through Jesus Christ\"", "1 Peter 4:11")], tone="d"),
        ]),
    ],
    legend={"a": "Romans 12", "b": "1 Corinthians 12", "c": "Ephesians 4", "d": "1 Peter 4"},
    views=[{"title": "Do all the gifts continue?",
            "text": "Christians agree that the Spirit gives gifts to the church and that love comes first (1 Corinthians 13). They differ on whether some gifts, such as "
                    "tongues, prophecy and healing, continue today. The verse both sides discuss is 1 Corinthians 13:8-10: \"where there are prophecies, they will cease; "
                    "where there are tongues, they will be restrained\" (1 Corinthians 13:8), \"but when the perfect comes, the partial passes away\" (1 Corinthians 13:10)."},
           {"title": "Cessationist reading",
            "text": "Cessationists hold that the sign gifts, such as the office of apostle, prophecy, tongues and miraculous healing, were given to found the church and ceased "
                    "when that work was done. Many read \"the perfect\" in 1 Corinthians 13:10 as the completed Scripture, so that prophecy and tongues "
                    "are no longer needed. They hold that teaching, serving and helping continue, and that God still heals in answer to prayer."},
           {"title": "Continuationist reading",
            "text": "Continuationists hold that all the gifts continue until Christ returns. They read \"the perfect\" as His return, since only then will we \"see face to face\" "
                    "(1 Corinthians 13:12), and they point out that Paul tells the church to use these gifts in order (1 Corinthians 12). "
                    "Many seek to test any prophecy against Scripture. Some take a middle way, open to the gifts but cautious about claims. "
                    "Catholic teaching also holds that gifts of the Spirit, which it calls charisms, are given in every age (Catechism 799-801)."}],
    refs=["Romans 12:6-8", "1 Corinthians 12:8-10", "1 Corinthians 12:28-30", "Ephesians 4:11", "1 Peter 4:10-11", "1 Corinthians 13:8-10"],
    links=[{"label": "The love chapter", "href": "biblepedia/?cat=diagrams#diagram-love-chapter"}],
    articles=["spiritual-gifts", "tongues-gift-of"],
    first_on=[],
    members=["prophecy", "evangelist", "pastor", "apostles", "helps", "love"],
)

# How many sacraments. Teaching drawings survey item 54, framed as N - theology asked (2026-12-22).
ORDER = 95
BLURB = "Two, seven, or seven mysteries: how many sacraments each tradition counts, with the seven named."

DIAGRAM = cards(
    "sacraments-count", "How many sacraments?",
    "Every church holds that Christ gave baptism and the Lord's Supper. The churches differ on whether other rites are sacraments too, "
    "partly because they define the word differently. Each card gives a tradition's count in its own terms and with equal room, citing "
    "its own document. The two diagrams linked below take baptism and the Lord's Supper in turn.",
    [
        ("What every church holds", None, [
            card("water", "Baptism and the Lord's Supper", "baptizing them in the name of the Father, and of the Son, and of the Holy Spirit", "Matthew 28:19",
                 [("Baptism", "given by Christ, and received by all the churches"),
                  ("The Lord's Supper", "\"you proclaim the Lord's death until He comes\" (1 Corinthians 11:26)")], tone="plain", a="sacraments"),
        ]),
        ("The count, tradition by tradition", "Each in its own words, given equal room.", [
            card("water", "Two", "Go and make disciples of all nations", "Matthew 28:19",
                 [("Taught in", "Reformed churches and most Protestant churches; Westminster Confession 27"),
                  ("Which", "baptism and the Lord's Supper, the two Christ ordained with a command"),
                  ("Others", "marriage, ordination and the rest are honoured, not counted as sacraments")], tone="b", a="sacraments"),
            card("scroll", "Two, or three with absolution", "If you forgive anyone his sins, they are forgiven", "John 20:23",
                 [("Taught in", "Lutheran churches; Apology of the Augsburg Confession 13"),
                  ("Which", "baptism and the Lord's Supper; absolution is also called a sacrament in the Apology"),
                  ("Note", "Lutheran writers vary on whether to count it as a third")], tone="b", a="absolution"),
            card("altar", "Seven sacraments", "This mystery is profound, but I am speaking about Christ and the church.", "Ephesians 5:32",
                 [("Taught in", "Catholic teaching; Council of Trent, session 7, canon 1"),
                  ("Which", "baptism, confirmation, the Eucharist, penance, anointing of the sick, holy orders, matrimony")], tone="a", a="sacraments"),
            card("lampstand", "Seven mysteries", "Is any one of you sick? He should call the elders of the church", "James 5:14",
                 [("Taught in", "Orthodox teaching; Confession of Dositheus, decree 15"),
                  ("Which", "baptism, chrismation, the Eucharist, repentance (confession), holy orders, marriage, anointing of the sick"),
                  ("Note", "the Orthodox also call the whole life of the Church a mystery, so the number seven is not a fence")], tone="c", a="sacraments"),
        ]),
    ],
    legend={"plain": "Common ground", "a": "Catholic teaching", "b": "Protestant teaching", "c": "Orthodox teaching"},
    views=[{"title": "Why the counts differ",
            "text": "The count depends on what the word means. The Reformed count only rites Christ instituted with a visible sign and a command for the whole Church (Westminster Confession 27.4); "
                    "Catholic and Orthodox teaching hold that Christ instituted seven rites through which He gives grace (Trent, session 7, canon 1). "
                    "The Orthodox name for them, \"mysteries\", is the word the New Testament uses in Ephesians 5:32."}],
    refs=["Matthew 28:19-20", "1 Corinthians 11:23-26", "John 20:21-23", "James 5:14-15", "Ephesians 5:31-32"],
    links=[{"label": "Baptism: the traditions side by side", "href": "biblepedia/?cat=diagrams#diagram-baptism-views"},
           {"label": "The Lord's Supper: the traditions side by side", "href": "biblepedia/?cat=diagrams#diagram-lords-supper-views"}],
    articles=["sacraments"],
    first_on=[],
    members=["baptism", "lords-supper", "absolution", "ordination", "marriage", "communion"],
)

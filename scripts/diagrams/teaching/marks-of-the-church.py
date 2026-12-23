# The Nicene marks and the Reformation marks. Teaching drawings survey, doctrine set.
ORDER = 96
BLURB = "The four marks of the church in the Nicene Creed, held by all, and the marks the Reformation churches added, with where the churches differ."

DIAGRAM = cards(
    "marks-of-the-church", "The marks of the church",
    "The Nicene Creed says of the church: \"one, holy, catholic and apostolic\". Catholic, Orthodox and Protestant churches all say these "
    "words, and each card gives the verse behind one of them. The churches do not all mean the same by \"catholic\" and \"apostolic\". "
    "The Reformation churches also named marks of their own for knowing a true church; these are shown below, labelled as Protestant.",
    [
        ("The four marks of the Nicene Creed", "Held by Catholic, Orthodox and Protestant churches.", [
            card("link", "One", "There is one body and one Spirit", "Ephesians 4:4",
                 [("Verses", "one Lord, one faith, one baptism, one God and Father of all (Ephesians 4:5-6)")], tone="plain", a="church"),
            card("fire", "Holy", "a holy nation", "1 Peter 2:9",
                 [("Meaning", "set apart for God and made holy by Him, not by its own goodness")], tone="plain", a="holiness"),
            card("net", "Catholic", "make disciples of all nations", "Matthew 28:19",
                 [("Meaning", "\"catholic\" means \"according to the whole\": for all people, all places, all times")], tone="plain", a="church"),
            card("house", "Apostolic", "built on the foundation of the apostles and prophets", "Ephesians 2:20",
                 [("Meaning", "founded on the apostles and faithful to their teaching")], tone="plain", a="apostles"),
        ]),
        ("The Reformation marks", "A Protestant teaching, from the 1500s.", [
            card("book", "The word rightly preached", "They devoted themselves to the apostles' teaching", "Acts 2:42",
                 [("Taught in", "Augsburg Confession 7 (Lutheran); Belgic Confession 29 (Reformed)"),
                  ("Meaning", "where the gospel is purely taught, there is the church")], tone="b", a="scripture"),
            card("water", "The sacraments rightly given", "baptizing them in the name of the Father, and of the Son, and of the Holy Spirit", "Matthew 28:19",
                 [("Taught in", "Augsburg Confession 7; Belgic Confession 29"),
                  ("Meaning", "where baptism and the Lord's Supper are given as Christ gave them, there is the church")], tone="b", a="sacraments"),
            card("key", "Discipline", "tell it to the church", "Matthew 18:17",
                 [("Taught in", "Belgic Confession 29 and other Reformed confessions"),
                  ("Meaning", "a church corrects sin among its members; the Lutheran confessions do not name it as a third mark")], tone="b", a="church"),
        ]),
    ],
    legend={"plain": "Held by all the historic churches", "b": "Protestant teaching"},
    views=[{"title": "What \"catholic\" and \"apostolic\" require",
            "text": "Catholic teaching holds that the church is catholic and apostolic in communion with the bishop of Rome and the bishops in succession "
                    "from the apostles. Orthodox teaching holds that it is so in the one faith of the apostles kept by the bishops in succession, "
                    "without a single head over all. Protestant churches generally hold that the church is catholic as the whole body of believers "
                    "in every place, and apostolic in keeping the apostles' teaching. These differences are the reason for the divisions between the churches."}],
    refs=["Ephesians 4:1-6", "1 Peter 2:4-10", "Matthew 28:18-20", "Ephesians 2:19-22"],
    articles=["church"],
    first_on=[],
    members=["apostles", "holiness", "sacraments", "scripture", "bishop"],
)

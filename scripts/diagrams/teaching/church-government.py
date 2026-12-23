# Three ways churches are governed. Teaching drawings survey item 50, framed as N - theology asked (2026-12-22).
ORDER = 94
BLURB = "Government by bishops, by elders together, or by the congregation: the three patterns of church order, each in its own churches' words."

DIAGRAM = cards(
    "church-government", "How churches are governed",
    "All Christians read that Christ gave His church people to lead and teach. Churches have organised that leadership in three main "
    "patterns, and each points to New Testament passages. The cards give each pattern in its own churches' terms and with equal "
    "room. The churches do not all agree on whether one pattern is required or only a good order.",
    [
        ("What every church holds", None, [
            card("staff", "Christ gave leaders to His church", "some to be apostles, some to be prophets, some to be evangelists, and some to be pastors and teachers",
                 "Ephesians 4:11",
                 [("Held by", "all churches: leaders are given by Christ for the work of ministry")], tone="plain", a="church"),
        ]),
        ("Government by bishops (episcopal)", "A bishop oversees the churches of an area.", [
            card("staff", "Catholic: bishops in succession", "If anyone aspires to be an overseer, he desires a noble task.", "1 Timothy 3:1",
                 [("Taught in", "Lumen Gentium 20; Catechism of the Catholic Church 861-862"),
                  ("In brief", "the bishops are the apostles' successors, ordained in an unbroken line, and with the pope as head of the college of bishops"),
                  ("Also", "bishops, priests and deacons are the three orders")], tone="a", a="bishop"),
            card("staff", "Orthodox: bishops in succession", "an overseer must be above reproach", "Titus 1:7",
                 [("Taught in", "Orthodox teaching"),
                  ("In brief", "each bishop, in succession from the apostles, leads his church; the bishops together, in council, guard the faith"),
                  ("Also", "bishops, priests and deacons; no single head over all the churches, though the Patriarch of Constantinople holds a primacy of honour")], tone="c", a="bishop"),
            card("staff", "Anglican and Lutheran bishops", "If anyone aspires to be an overseer", "1 Timothy 3:1",
                 [("Taught in", "Anglican churches; some Lutheran churches (for example in Sweden and Finland)"),
                  ("In brief", "keep the historic episcopate (Lambeth Quadrilateral, 1888); Anglicans differ on whether it belongs to the church's being; Lutheran churches that keep bishops treat it as good order"),
                  ("Note", "other Lutheran churches have no bishops")], tone="b", a="bishop"),
        ]),
        ("Government by elders (presbyterian)", None, [
            card("staff", "Elders govern together", "Paul and Barnabas appointed elders for them in each church", "Acts 14:23",
                 [("Taught in", "Presbyterian and Reformed churches"),
                  ("In brief", "elders (presbyters) rule together in session, presbytery and assembly; teaching and ruling elders are equal in office"),
                  ("Also", "appoint elders in every town (Titus 1:5)")], tone="b", a="elder"),
        ]),
        ("Government by the congregation", None, [
            card("house", "The whole church decides", "tell it to the church", "Matthew 18:17",
                 [("Taught in", "Congregational and Baptist churches"),
                  ("In brief", "each local church governs itself under Christ; members choose their leaders and judge matters of discipline"),
                  ("Also", "the whole group chose the seven (Acts 6:3-5)")], tone="b", a="congregation"),
        ]),
    ],
    legend={"plain": "Common ground", "a": "Catholic teaching", "b": "Protestant churches", "c": "Orthodox teaching"},
    views=[{"title": "Required, or good order?",
            "text": "Catholic and Orthodox teaching hold that the bishops' succession from the apostles belongs to the church's being. Most "
                    "Protestant churches hold that the New Testament does not fix one pattern, and use the one they judge most faithful to it. "
                    "The New Testament uses \"elder\" and \"overseer\" for the same office in Titus 1:5 and 1:7, and each pattern reads that fact in its own way."}],
    refs=["Acts 6:1-6", "Acts 14:21-23", "Ephesians 4:11-16", "1 Timothy 3:1-13", "Titus 1:5-9"],
    articles=["church", "elder"],
    first_on=[],
    members=["bishop", "deacon", "ordination", "congregation", "apostles"],
)

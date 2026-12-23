# How three catechisms order the faith. Teaching drawings survey item 55.
ORDER = 103
BLURB = "Three catechisms, three orders: Luther's Small Catechism, the Heidelberg Catechism and the Catechism of the Catholic Church, each shown in its own sequence."

DIAGRAM = cards(
    "catechism-shapes", "How three catechisms order the faith",
    "A catechism teaches the faith in an order. Here are three, each in its own order and with its own parts. They share the Creed, the commandments and the Lord's Prayer, "
    "and they place them differently. No order is ranked above another; the picture shows only how each church chose to teach.",
    [
        ("Luther's Small Catechism (1529)", "Six chief parts, as the Lutheran churches print them.", [
            card("tablets", "1. The Ten Commandments", "You shall have no other gods before Me.", "Exodus 20:3", [("Part", "the Law")], tone="a"),
            card("book", "2. The Creed", "if you confess with your mouth, \"Jesus is Lord,\" and believe in your heart that God raised Him from the dead, you will be saved.", "Romans 10:9",
                 [("Part", "the faith")], tone="a"),
            card("prayer", "3. The Lord's Prayer", "Our Father in heaven, hallowed be Your name.", "Matthew 6:9", [("Part", "prayer")], tone="a"),
            card("water", "4. Baptism", "baptizing them in the name of the Father, and of the Son, and of the Holy Spirit", "Matthew 28:19", [("Part", "the sacrament")], tone="a"),
            card("key", "5. Confession", "If we confess our sins, He is faithful and just to forgive us our sins", "1 John 1:9", [("Part", "confession and absolution")], tone="a"),
            card("bread", "6. The Lord's Supper", "This is My body, which is for you; do this in remembrance of Me.", "1 Corinthians 11:24", [("Part", "the sacrament")], tone="a"),
        ]),
        ("The Heidelberg Catechism (1563)", "Three parts, from what we are to what we do.", [
            card("tomb", "Guilt: our misery", "I would not have been mindful of sin if not for the law.", "Romans 7:7", [("Questions", "3-11"), ("Part", "how great our sin is, known from God's law")], tone="b"),
            card("cross", "Grace: our deliverance", "it is by grace you have been saved through faith", "Ephesians 2:8", [("Questions", "12-85"), ("Part", "how we are set free: the Creed and the sacraments")], tone="b"),
            card("heart", "Gratitude: our thanks", "we are God's workmanship, created in Christ Jesus to do good works", "Ephesians 2:10", [("Questions", "86-129"), ("Part", "how we live in thanks: the commandments and the Lord's Prayer")], tone="b"),
        ]),
        ("The Catechism of the Catholic Church (1992)", "Four parts.", [
            card("book", "1. The profession of faith", "with your heart you believe and are justified", "Romans 10:10", [("Part", "the Creed")], tone="c"),
            card("altar", "2. The celebration of the mystery", "you proclaim the Lord's death until He comes", "1 Corinthians 11:26", [("Part", "the sacraments")], tone="c"),
            card("road", "3. Life in Christ", "If you love Me, you will keep My commandments.", "John 14:15", [("Part", "the commandments")], tone="c"),
            card("prayer", "4. Christian prayer", "Lord, teach us to pray", "Luke 11:1", [("Part", "prayer, with the Lord's Prayer")], tone="c"),
        ]),
    ],
    legend={"a": "Lutheran", "b": "Reformed", "c": "Catholic"},
    views=[{"title": "Where the Law goes",
            "text": "Luther's catechism begins with the commandments, which show a person his sin and his need of Christ; Lutheran teaching also holds that the Law guides the believer's life "
                    "(Formula of Concord, article 6). The Heidelberg Catechism places the commandments after grace, as the way a thankful believer lives; Reformed teaching calls this the third use of the Law. "
                    "The Catholic Catechism places the commandments in its third part, under life in Christ. "
                    "The orders differ, and each church has a reason for its own."}],
    refs=["Exodus 20:1-3", "Matthew 6:9-13", "Romans 7:7", "Ephesians 2:8-10"],
    articles=["apostles-creed-the", "sacraments"],
    first_on=[],
    members=[],
    numbered=True,
)

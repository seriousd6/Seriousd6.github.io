# Cranach's Law and Gospel (1529), as a teaching picture: the Law on the left, the Gospel on the right, each scene with its verses.
# Teaching drawings survey item 1. Labelled, as N - theology asked, as a Lutheran way of drawing it.
ORDER = 61
BLURB = "Law and Gospel, after Lucas Cranach's painting of 1529: what the Law shows on one side, what the Gospel gives on the other. A Lutheran way of drawing it."

DIAGRAM = cards(
    "law-and-gospel", "Law and Gospel, after Cranach",
    "In 1529 Lucas Cranach, a friend of Martin Luther, painted a picture of the whole Bible's message in two halves, with Scripture written "
    "beneath each. On the left, the Law: it shows sin, it accuses, and the sinner is driven toward death. On the right, the Gospel: John the "
    "Baptist points the same man to Christ crucified and risen. The cards below follow its scenes, the Law's beside the Gospel's. It is a "
    "Lutheran way of drawing it; other traditions teach law and grace in other words (see below). As John puts it, \"the law was given "
    "through Moses; grace and truth came through Jesus Christ\" (John 1:17).",
    [
        (None, None, [
            card("fruit", "The fall", "just as sin entered the world through one man, and death through sin", "Romans 5:12",
                 [("In the picture", "Adam and Eve take the fruit, far back on the Law's side", "Genesis 3:6")], tone="e", sub="The Law"),
            card("cross", "The Lamb of God", "Look, the Lamb of God, who takes away the sin of the world!", "John 1:29",
                 [("In the picture", "John the Baptist points the man to the cross")], tone="d", sub="The Gospel"),
            card("tablets", "The law shows sin", "no one will be justified in His sight by works of the law", "Romans 3:20",
                 [("In the picture", "Moses and the prophets hold out the tablets of the law"),
                  ("What it does", "\"the law merely brings awareness of sin\"", "Romans 3:20")], tone="e", sub="The Law"),
            card("sunrise", "A righteousness from God", "apart from the law, the righteousness of God has been revealed", "Romans 3:21",
                 [("How it comes", "\"through faith in Jesus Christ to all who believe\"", "Romans 3:22")], tone="d", sub="The Gospel"),
            card("scroll", "The curse", "Cursed is everyone who does not continue to do everything written in the Book of the Law.", "Galatians 3:10",
                 [("What it brings", "\"the law brings wrath\" (Romans 4:15)")], tone="e", sub="The Law"),
            card("cross", "The curse carried", "Christ redeemed us from the curse of the law by becoming a curse for us", "Galatians 3:13",
                 [("In the picture", "a stream from Christ's side falls on the man, with the dove of the Spirit")], tone="d", sub="The Gospel"),
            card("fire", "Driven to death", "The sting of death is sin, and the power of sin is the law.", "1 Corinthians 15:56",
                 [("In the picture", "Death and the devil drive the man toward the fire"),
                  ("The end of it", "\"the wages of sin is death\" (Romans 6:23)")], tone="e", sub="The Law"),
            card("tomb", "Victory over death", "thanks be to God, who gives us the victory through our Lord Jesus Christ!", "1 Corinthians 15:57",
                 [("In the picture", "the risen Christ stands over the empty tomb, death and the devil under His feet"),
                  ("The gift", "\"the gift of God is eternal life in Christ Jesus our Lord\" (Romans 6:23)")], tone="d", sub="The Gospel"),
        ]),
    ],
    cols=2,
    legend={"e": "The Law: what it shows", "d": "The Gospel: what it gives"},
    views=[{"title": "Is the law bad?",
            "text": "No. Paul asks, \"Do we, then, nullify the law by this faith? Certainly not! Instead, we uphold the law\" (Romans 3:31). "
                    "The picture shows what the law cannot do for a sinner, not that the law is wrong. Lutheran and Reformed teaching both speak of "
                    "three uses of the law: a curb on evil, a mirror that shows sin, and a guide for those already saved (Formula of Concord, "
                    "article 6; Calvin, Institutes 2.7). Lutherans put the mirror first; Reformed teachers give more room to the law as a guide."},
           {"title": "Other ways of teaching it",
            "text": "Catholic teaching speaks of the Old Law as a preparation for the Gospel, and of the New Law as the grace of the Holy Spirit "
                    "given through faith in Christ (Catechism of the Catholic Church 1961-1966). Orthodox teaching speaks of the law as a "
                    "teacher leading to Christ, as Paul does: \"the law became our guardian to lead us to Christ\" (Galatians 3:24)."},
           {"title": "The bronze serpent",
            "text": "Cranach also painted the bronze serpent on the Gospel side: Israel, bitten in the desert, looked at it and lived (Numbers 21:8), "
                    "and Jesus said, \"Just as Moses lifted up the snake in the wilderness, so the Son of Man must be lifted up\" (John 3:14)."}],
    refs=["Romans 3:19-26", "Galatians 3:10-14", "1 Corinthians 15:54-57", "John 1:17"],
    articles=["law", "gospel"],
    first_on=[],
    members=["grace", "justification"],
)

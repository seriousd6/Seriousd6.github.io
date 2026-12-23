# Justification: the common ground, then Protestant, Catholic and Orthodox teaching in three equal columns, each in its own
# terms; Paul and James in a view. Teaching drawings survey items 10 and 11, framed as N - theology asked (2026-12-22).
ORDER = 63
BLURB = "How a sinner is made right with God: what the churches share, then Protestant, Catholic and Orthodox teaching side by side, and how each reads Paul and James."

DIAGRAM = cards(
    "justification-views", "Justification: three traditions side by side",
    "Paul's words are the meeting point: \"a man is not justified by works of the law, but by faith in Jesus Christ\" (Galatians 2:16). "
    "Every historic church holds that we are made right with God by His grace, because of Christ, and not by anything we do to earn "
    "it. They differ on what justification is: a verdict God declares, or a renewal God works within, or one part of a wider healing "
    "and union with God. Each column below is in its own tradition's terms.",
    [
        ("What the churches share", None, [
            card("cross", "By grace, because of Christ", "it is by grace you have been saved through faith, and this not from yourselves; it is the gift of God",
                 "Ephesians 2:8",
                 [("Not by earning", "\"not by works, so that no one can boast\"", "Ephesians 2:9"),
                  ("Made for good works", "\"created in Christ Jesus to do good works\" (Ephesians 2:10)")], tone="plain"),
        ]),
        ("Three ways of teaching it", "Equal columns, each in its own words.", [
            card("scales", "Declared righteous", "his faith is credited as righteousness", "Romans 4:5",
                 [("Taught by", "Lutheran and Reformed churches, and most Protestants (Augsburg Confession 4; Westminster Confession 11)"),
                  ("In brief", "God declares the sinner righteous for Christ's sake, crediting Christ's righteousness to him, received by faith alone"),
                  ("Then", "a changed life follows as its fruit; growth in holiness is sanctification, distinct from justification but never apart from it (Westminster Confession 13)"),
                  ("Also", "\"not having my own righteousness from the law, but... the righteousness from God\" (Philippians 3:9)")], tone="b"),
            card("water", "Made righteous within", "God has poured out His love into our hearts through the Holy Spirit", "Romans 5:5",
                 [("Taught by", "the Catholic Church (Council of Trent, session 6, chapter 7)"),
                  ("In brief", "justification is the forgiveness of sins and also the renewal of the inner person by grace given by God, first received in baptism"),
                  ("Then", "this grace can grow, and if lost through grave sin it can be restored"),
                  ("Also", "\"faith, expressed through love\" (Galatians 5:6)")], tone="a"),
            card("sunrise", "Healed and joined to God", "you may become partakers of the divine nature", "2 Peter 1:4",
                 [("Taught by", "the Orthodox Church (Confession of Dositheus, decree 13)"),
                  ("In brief", "justification belongs within salvation as healing and union with God (theosis), by faith working through love, by grace throughout"),
                  ("Then", "the believer grows into God's likeness through the life of the Church"),
                  ("Also", "\"faith, expressed through love\" (Galatians 5:6)")], tone="c"),
        ]),
    ],
    legend={"b": "Protestant", "a": "Catholic", "c": "Orthodox"},
    views=[{"title": "Paul and James",
            "text": "Paul writes, \"a man is justified by faith apart from works of the law\" (Romans 3:28); James writes, \"a man is justified by his "
                    "deeds and not by faith alone\" (James 2:24), for \"faith by itself, if it does not result in action, is dead\" (James 2:17). "
                    "Protestant teaching reads James as showing what true faith looks like: faith alone justifies, but the faith that justifies is "
                    "never alone. Catholic teaching reads James as showing that justification grows through faith working in love, and the Council "
                    "of Trent rejects the phrase \"faith alone\" in the Protestant sense (session 6, canon 9). Orthodox teaching reads the two "
                    "together as one life of faith and love. All agree that both apostles speak truly."},
           {"title": "Agreement reached",
            "text": "In 1999 the Lutheran World Federation and the Catholic Church signed a Joint Declaration on the Doctrine of Justification, "
                    "stating a shared understanding of basic truths while naming differences that remain. Other Protestant bodies have their own "
                    "responses to it."}],
    refs=["Galatians 2:15-21", "Romans 3:21-4:8", "James 2:14-26", "Ephesians 2:8-10"],
    links=[{"label": "The order of salvation, four traditions", "href": "biblepedia/?cat=diagrams#diagram-order-of-salvation"}],
    articles=["justification"],
    first_on=[],
    members=["faith", "grace", "sanctification"],
)

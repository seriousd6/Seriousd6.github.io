# How the churches explain the cross: the common ground first, then each tradition's emphasis in equal panels, then other
# names readers meet. Teaching drawings survey item 9, framed as N - theology asked (2026-12-22).
ORDER = 62
BLURB = "What every church confesses about the cross, then how Catholic, Protestant and Orthodox teaching each explain it, with the other names you will meet."

DIAGRAM = cards(
    "atonement-views", "How Christians explain the cross",
    "All the historic churches confess the same facts: the Son of God was crucified \"for us and for our salvation\" (the Nicene Creed), "
    "\"Christ died for our sins according to the Scriptures\" (1 Corinthians 15:3), and He rose again. They differ in which of Scripture's "
    "pictures they put at the centre when they explain how His death saves. The three middle cards give each tradition's emphasis in its "
    "own terms and with equal room; none of them denies the Scriptures the others lean on.",
    [
        ("What every church confesses", None, [
            card("cross", "Christ died for our sins", "Christ died for our sins according to the Scriptures", "1 Corinthians 15:3",
                 [("Freely", "\"I lay it down of My own accord\"", "John 10:18"),
                  ("Once for all", "\"Christ also suffered for sins once for all, the righteous for the unrighteous, to bring you to God\" (1 Peter 3:18)"),
                  ("Confessed in", "the Apostles' and Nicene Creeds, held by Catholic, Orthodox and Protestant churches")], tone="plain"),
        ]),
        ("How the traditions explain it", "Each in its own words, given equal room.", [
            card("altar", "Satisfaction and sacrifice", "who through the eternal Spirit offered Himself unblemished to God", "Hebrews 9:14",
                 [("Stressed in", "Catholic teaching, after Anselm of Canterbury (about 1098)"),
                  ("In brief", "by His obedience unto death Christ atoned for our faults and made satisfaction for our sins to the Father (Catechism of the Catholic Church 615-616)"),
                  ("Also", "\"through the obedience of the one man the many will be made righteous\" (Romans 5:19)")], tone="a"),
            card("scales", "Penal substitution", "the LORD has laid upon Him the iniquity of us all", "Isaiah 53:6",
                 [("Stressed in", "Lutheran and Reformed teaching, and most evangelical churches"),
                  ("In brief", "Christ bore in our place the penalty our sins deserved, so that God is shown \"to be just and to justify the one who has faith in Jesus\" (Romans 3:26)"),
                  ("Also", "\"God made Him who knew no sin to be sin on our behalf\" (2 Corinthians 5:21)")], tone="b"),
            card("crown", "Victory and union", "so that by His death He might destroy him who holds the power of death", "Hebrews 2:14",
                 [("Stressed in", "Orthodox teaching, from the early Fathers"),
                  ("In brief", "Christ entered death and broke it from within, \"trampling down death by death\" (the Easter hymn), to bring us to share in God's life"),
                  ("Also", "\"you may become partakers of the divine nature\" (2 Peter 1:4)")], tone="c"),
        ]),
        ("Other names you will meet", None, [
            card("chain", "Ransom", "to give His life as a ransom for many", "Mark 10:45",
                 [("Taught by", "many early Fathers, who asked to whom the ransom was paid and gave different answers"),
                  ("Today", "taken up into the views above")], tone="plain"),
            card("crown", "Christus Victor", "triumphing over them by the cross", "Colossians 2:15",
                 [("The name", "given by Gustaf Aulén (1931) to the Fathers' teaching of victory over sin, death and the devil"),
                  ("Today", "held alongside other views by many Protestants as well as the Orthodox")], tone="plain"),
            card("heart", "Moral influence", "God proves His love for us in this: While we were still sinners, Christ died for us.", "Romans 5:8",
                 [("Taught by", "Peter Abelard (died 1142), and later liberal Protestant teachers"),
                  ("Note", "the cross does show God's love and leaves us \"an example\" (1 Peter 2:21); the historic churches hold that it does more, and that this alone falls short")],
                 tone="e"),
        ]),
    ],
    legend={"a": "Catholic emphasis", "b": "Protestant emphasis", "c": "Orthodox emphasis", "e": "Partial: true as far as it goes"},
    views=[{"title": "Shared verses",
            "text": "The traditions draw on the same verses. Catholic teaching also speaks of Christ bearing our sins and of His victory; Protestant "
                    "confessions also speak of Christ's obedience and His triumph over the devil; Orthodox prayers also call Christ the sacrifice "
                    "offered for the world. Where they differ is whether the cross is first explained as a penalty borne, a satisfaction offered, or a victory and healing, and which picture each puts first when it explains the rest."}],
    refs=["Isaiah 53", "Mark 10:45", "Romans 3:21-26", "2 Corinthians 5:21", "Colossians 2:13-15", "Hebrews 2:14-15", "Hebrews 9:11-14"],
    links=[{"label": "Pictures of salvation in the New Testament", "href": "biblepedia/?cat=diagrams#diagram-salvation-pictures"}],
    articles=["atonement", "propitiation"],
    first_on=["atonement"],
    members=["ransom", "redemption", "salvation"],
)

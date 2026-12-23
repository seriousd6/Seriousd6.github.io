# The three uses of the law. Teaching drawings survey, doctrine set; labelled a Protestant teaching device.
ORDER = 98
BLURB = "The curb, the mirror and the guide: a Protestant way of sorting what God's law does, with the Lutheran and Reformed emphasis and a Catholic note."

DIAGRAM = cards(
    "three-uses-of-the-law", "The three uses of the law",
    "Lutheran and Reformed teachers sort what God's law does into three uses. This sorting is a teaching device from the "
    "Reformation, not a list Scripture gives; the verses on each card are the ones usually cited. Catholic teaching speaks of the "
    "law in its own terms, given in the card at the end.",
    [
        ("A Protestant teaching device", "Lutheran and Reformed teaching.", [
            card("chain", "A curb", "law is not enacted for the righteous, but for the lawless and rebellious", "1 Timothy 1:9",
                 [("The use", "the law holds sin back in society by warning and punishment, whether or not people believe"),
                  ("Also", "verses 9-10 list the kinds of wrongdoing the law was made for")], tone="b", a="law"),
            card("eye", "A mirror", "the law merely brings awareness of sin", "Romans 3:20",
                 [("The use", "the law shows us our sin and our need of Christ"),
                  ("Also", "it does not justify anyone, for no one will be justified by works of the law (Romans 3:20)")], tone="b", a="law"),
            card("lamp", "A guide", "Your word is a lamp to my feet and a light to my path.", "Psalm 119:105",
                 [("The use", "for those who belong to Christ, the law shows how to live to please God")], tone="b", a="moral-law"),
        ]),
        ("Where Lutheran and Reformed teaching differ", None, [
            card("scales", "Lutheran emphasis", "the law is holy, and the commandment is holy, righteous, and good", "Romans 7:12",
                 [("Taught in", "Formula of Concord 6"),
                  ("In brief", "teaches all three uses; stresses the law's work as a mirror driving us to Christ; the believer does the law's works freely, by the Spirit, not by compulsion")],
                 tone="b", a="law"),
            card("scales", "Reformed emphasis", "Oh, how I love Your law!", "Psalm 119:97",
                 [("Taught in", "Calvin, Institutes 2.7; the Westminster Confession 19"),
                  ("In brief", "Calvin counted the third use as the chief one for believers, as the guide of the Spirit-led life")], tone="b", a="law"),
        ]),
        ("A Catholic note", None, [
            card("heart", "The New Law of love", "the fruit of the Spirit is love, joy, peace", "Galatians 5:22",
                 [("Taught in", "Catholic teaching; Catechism of the Catholic Church 1965-1972"),
                  ("In brief", "the moral law of the Old Testament is fulfilled and completed in the New Law, the law of the Gospel, whose heart is love and whose power is the Holy Spirit"),
                  ("Note", "Catholic teaching does not use the three-uses scheme")], tone="a", a="moral-law"),
        ]),
    ],
    legend={"a": "Catholic teaching", "b": "Protestant teaching"},
    views=[{"title": "The order differs",
            "text": "Lutheran books usually list the uses as curb, mirror, guide, and give the mirror the central place. Calvin listed the mirror first, "
                    "then the curb, then the guide, and called the guide the chief use. Both teach all three."}],
    refs=["Romans 3:19-20", "Romans 7:7-14", "1 Timothy 1:8-11", "Psalm 119"],
    articles=["law", "moral-law"],
    first_on=[],
    members=["commandments", "lawgiver", "grace", "justification"],
)

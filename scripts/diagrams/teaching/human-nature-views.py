# How Christians count the parts of a person. Teaching drawings survey item 46, framed as N - theology asked (2026-12-22).
ORDER = 91
BLURB = "Two parts, three parts, or the soul as the form of the body: how Christians have explained what a person is, after what all of them hold."

DIAGRAM = cards(
    "human-nature-views", "Body, soul and spirit: how many parts?",
    "All the historic churches teach that a human being is made by God, bears His image, and is one person with a body and an inner "
    "life that lives on after death. Christians have counted the parts of a person in more than one way. Scripture does not give a "
    "fixed count, so the three cards below are ways of explaining the verses; only the third is a defined teaching, and only in the Catholic Church. No tradition denies that the person is one.",
    [
        ("What every church holds", None, [
            card("body", "One person, made by God", "the man became a living being", "Genesis 2:7",
                 [("Made", "from the dust and given the breath of life"),
                  ("Held by", "Catholic, Orthodox and Protestant teaching alike: the body is good, and the person is one whole")],
                 tone="plain", a="man"),
        ]),
        ("Ways of counting", "Each reads the same verses.", [
            card("body", "Two parts: body and soul", "fear the One who can destroy both soul and body in hell", "Matthew 10:28",
                 [("The reading", "a person is a body and a soul (sometimes called spirit); the words \"soul\" and \"spirit\" are different names for the inner person"),
                  ("Taught in", "many Catholic, Orthodox and Protestant writers")], tone="plain", a="soul"),
            card("body", "Three parts: body, soul and spirit", "may your entire spirit, soul, and body be kept blameless", "1 Thessalonians 5:23",
                 [("The reading", "soul and spirit are separate parts: the soul as the life of mind and feeling, the spirit as the part that meets God"),
                  ("Also read", "Hebrews 4:12, which speaks of \"dividing soul and spirit\" (Hebrews 4:12)"),
                  ("Taught in", "some Protestant writers; others read these verses as one inner life described by two words")], tone="plain", a="spirit"),
            card("body", "The soul as the form of the body", "breathed the breath of life into his nostrils", "Genesis 2:7",
                 [("The reading", "body and soul are not two things side by side: the soul gives the body its life and shape, so they make one nature"),
                  ("Source", "Council of Vienne (1312); Catechism of the Catholic Church 365"),
                  ("Also", "the word spirit names the soul as made for God, not a third part (Catechism 367)")], tone="a", a="anthropology"),
        ]),
    ],
    legend={"plain": "Common ground, or a reading found in several traditions", "a": "Catholic teaching"},
    views=[{"title": "Where readers differ",
            "text": "Those who hold two parts read Hebrews 4:12 as showing that God's word reaches the whole inner person, not two separate parts. Those "
                    "who hold three read 1 Thessalonians 5:23 as naming three parts. Orthodox writers use both ways of speaking, and stress the "
                    "unity of the person. Whatever the count, the churches agree that the whole person is raised at the last day."}],
    refs=["Genesis 1:26-27", "Genesis 2:7", "Matthew 10:28", "1 Thessalonians 5:23", "Hebrews 4:12"],
    articles=["anthropology"],
    first_on=[],
    members=["soul", "spirit", "body", "image-of-god", "man"],
)

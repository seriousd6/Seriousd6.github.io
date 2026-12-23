# The church as one body with many members and Christ as the head: 1 Corinthians 12:12-27, Romans 12:4-5, Ephesians 4:15-16.
# Teaching drawings survey item 58.
ORDER = 77
BLURB = "The church as one body with many members and Christ the head, point by point from 1 Corinthians 12, Romans 12 and Ephesians 4."

DIAGRAM = cards(
    "body-of-christ", "The body of Christ",
    "Paul uses the human body three times to say what the church is: one body with many members, each needed and each belonging to the others, and Christ Himself the head. "
    "The cards take the points of 1 Corinthians 12:12-27 in order, then the head (Ephesians 4 and Colossians 1) and what Romans 12 adds.",
    [
        ("One body, many members", "1 Corinthians 12:12-20", [
            card("body", "One body, many parts", "The body is a unit, though it is composed of many parts. And although its parts are many, they all form one body. So it is with Christ.", "1 Corinthians 12:12",
                 [("And", "\"the body does not consist of one part, but of many\"", "1 Corinthians 12:14")], a="body", tone="a"),
            card("water", "One Spirit", "in one Spirit we were all baptized into one body, whether Jews or Greeks, slave or free, and we were all given one Spirit to drink.", "1 Corinthians 12:13",
                 [("Who", "every kind of person, whatever their background")], tone="a"),
            card("feet", "\"I do not belong\"", "If the foot should say, \"Because I am not a hand, I do not belong to the body,\" that would not make it any less a part of the body.", "1 Corinthians 12:15",
                 [("Also", "the ear, and the eye", "1 Corinthians 12:16")], tone="a"),
            card("hand", "God's design", "God has arranged the members of the body, every one of them, according to His design.", "1 Corinthians 12:18",
                 [("And", "\"If they were all one part, where would the body be?\"", "1 Corinthians 12:19")], tone="a"),
        ]),
        ("Needing one another", "1 Corinthians 12:21-27", [
            card("eye", "\"I do not need you\"", "The eye cannot say to the hand, \"I do not need you.\" Nor can the head say to the feet, \"I do not need you.\"", "1 Corinthians 12:21",
                 [("And", "\"the parts of the body that seem to be weaker are indispensable\"", "1 Corinthians 12:22")], tone="b"),
            card("heart", "No division", "God has composed the body and has given greater honor to the parts that lacked it, so that there should be no division in the body, but that its members should have mutual concern for one another.", "1 Corinthians 12:24-25",
                 tone="b"),
            card("family", "Sharing joy and pain", "If one part suffers, every part suffers with it; if one part is honored, every part rejoices with it.", "1 Corinthians 12:26",
                 tone="b"),
            card("body", "You are the body", "Now you are the body of Christ, and each of you is a member of it.", "1 Corinthians 12:27",
                 tone="b"),
        ]),
        ("Christ the head", "Ephesians 4 and Colossians 1", [
            card("crown", "He is the head", "He is the head of the body, the church; He is the beginning and firstborn from among the dead, so that in all things He may have preeminence.", "Colossians 1:18",
                 tone="c"),
            card("vine", "Growing into Him", "speaking the truth in love, we will in all things grow up into Christ Himself, who is the head.", "Ephesians 4:15",
                 [("And", "\"From Him the whole body, fitted and held together by every supporting ligament, grows and builds itself up in love\"", "Ephesians 4:16")], tone="c"),
        ]),
        ("Belonging to one another", "Romans 12:4-5", [
            card("link", "Different work, one body", "each of us has one body with many members, and not all members have the same function, so in Christ we who are many are one body, and each member belongs to one another.", "Romans 12:4-5",
                 [("Then", "Paul names gifts to use \"in proportion to his faith\" (Romans 12:6) and to \"serve one another\"", "1 Peter 4:10")], tone="d"),
        ]),
    ],
    legend={"a": "One body, many members", "b": "Needing one another", "c": "Christ the head", "d": "Belonging to one another"},
    views=[{"title": "What \"the body\" is",
            "text": "All the churches teach that the church is one body, with Christ as its head. They differ on what the one body looks like: "
                    "Catholic and Orthodox Christians teach that it is one visible communion with bishops in the apostles' line, and many Protestants teach that it is made up of all who belong to Christ, "
                    "seen in many churches and known fully only to God. The drawing shows what Paul says of the body and takes no side on that."}],
    refs=["1 Corinthians 12:12-27", "Romans 12:4-5", "Ephesians 4:15-16", "Colossians 1:18"],
    articles=["church", "body", "fellowship"],
    first_on=["church"],
    members=["jesus-christ"],
)

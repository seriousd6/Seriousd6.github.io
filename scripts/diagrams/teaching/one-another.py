# The New Testament's "one another" commands, grouped, each with its verse. Teaching drawings survey item 76.
ORDER = 118
BLURB = "The New Testament's \"one another\" commands, grouped: love, serve, bear with, forgive, encourage, pray, welcome and humble yourselves."

DIAGRAM = cards(
    "one-another", "The \"one another\" commands",
    "Again and again the letters tell believers what to do for \"one another\". "
    "The eight cards group the commands by what they ask: love, serve, bear with, forgive, encourage, pray, welcome and be humble. "
    "The groups are a teaching device for gathering verses; each card gives its main verse and a second one.",
    [
        ("Eight ways to treat one another", None, [
            card("heart", "Love", "A new commandment I give you: Love one another. As I have loved you, so you also must love one another.", "John 13:34",
                 [("Also", "\"if God so loved us, we also ought to love one another\"", "1 John 4:11"),
                  ("Also", "\"Be devoted to one another in brotherly love\"", "Romans 12:10")], a="love", tone="a"),
            card("basin", "Serve", "serve one another in love", "Galatians 5:13",
                 [("Also", "\"Carry one another's burdens, and in this way you will fulfill the law of Christ.\"", "Galatians 6:2")], tone="a"),
            card("hand", "Bear with", "bearing with one another in love", "Ephesians 4:2",
                 [("Also", "\"Bear with one another and forgive any complaint you may have against someone else.\"", "Colossians 3:13")], tone="a"),
            card("key", "Forgive", "Be kind and tenderhearted to one another, forgiving each other just as in Christ God forgave you.", "Ephesians 4:32",
                 [("Also", "\"Forgive as the Lord forgave you.\"", "Colossians 3:13")], a="forgiveness-of-sin", tone="a"),
            card("mouth", "Encourage", "encourage and build one another up", "1 Thessalonians 5:11",
                 [("Also", "\"let us consider how to spur one another on to love and good deeds\"", "Hebrews 10:24")], tone="a"),
            card("prayer", "Pray", "confess your sins to each other and pray for each other so that you may be healed", "James 5:16",
                 [("Also", "\"teach and admonish one another with all wisdom\"", "Colossians 3:16")], a="prayer", tone="a"),
            card("handshake", "Welcome", "Accept one another, then, just as Christ accepted you, in order to bring glory to God.", "Romans 15:7",
                 [("Also", "\"Show hospitality to one another without complaining.\"", "1 Peter 4:9")], a="hospitality", tone="a"),
            card("sandal", "Be humble", "clothe yourselves with humility toward one another", "1 Peter 5:5",
                 [("Also", "\"Submit to one another out of reverence for Christ.\"", "Ephesians 5:21"),
                  ("Also", "\"Live in harmony with one another.\"", "Romans 12:16")], a="humility", tone="a"),
        ]),
    ],
    legend={"a": "A \"one another\" command"},
    refs=["John 13:34", "Galatians 5:13", "Ephesians 4:2", "Ephesians 4:32", "1 Thessalonians 5:11", "James 5:16", "Romans 15:7", "1 Peter 5:5"],
    articles=["church", "love"],
    first_on=["church"],
    members=["forgiveness-of-sin", "hospitality", "prayer", "humility", "body"],
    cols=4,
)

# A topical map of prayer in the style of Torrey's New Topical Textbook (1897): groups, each card a sub-topic with its verse.
# Teaching drawings survey item 18. The layout is this site's own.
ORDER = 76
BLURB = "Prayer laid out by topic: to whom we pray, how, what for, what hinders it and what is promised, each with its verse."

DIAGRAM = cards(
    "topical-prayer", "Prayer, by topic",
    "A topical map gathers the Bible's verses on one subject under headings, as R. A. Torrey did in the New Topical Textbook (1897). "
    "Prayer is mapped here in five groups: to whom we pray, how, what for, what hinders prayer, and what is promised. "
    "Each card is one sub-topic and gives one verse; many more could stand under each heading.",
    [
        ("To whom we pray", None, [
            card("family", "The Father", "this is how you should pray: 'Our Father in heaven, hallowed be Your name.", "Matthew 6:9",
                 [("Also", "\"whatever you ask the Father in My name, He will give you\"", "John 16:23")], a="prayer", tone="a"),
            card("handshake", "Through one mediator", "there is one God, and there is one mediator between God and men, the man Christ Jesus", "1 Timothy 2:5",
                 [("And", "\"let us then approach the throne of grace with confidence\"", "Hebrews 4:16")], tone="a"),
            card("dove", "Helped by the Spirit", "the Spirit helps us in our weakness. For we do not know how we ought to pray, but the Spirit Himself intercedes for us", "Romans 8:26",
                 [("Also", "\"Pray in the Spirit at all times\"", "Ephesians 6:18")], tone="a"),
        ]),
        ("How we pray", None, [
            card("door", "In secret", "when you pray, go into your inner room, shut your door, and pray to your Father, who is unseen.", "Matthew 6:6",
                 [("And", "\"do not babble on like pagans\"", "Matthew 6:7")], tone="b"),
            card("heart", "Without ceasing", "Pray without ceasing.", "1 Thessalonians 5:17",
                 [("Jesus taught", "\"their need to pray at all times and not lose heart\"", "Luke 18:1")], tone="b"),
            card("ear", "In faith", "he should ask God, who gives generously to all without finding fault, and it will be given to him.", "James 1:5",
                 [("And", "\"he must ask in faith, without doubting\"", "James 1:6")], tone="b"),
            card("hand", "In God's will", "this is the confidence that we have before Him: If we ask anything according to His will, He hears us.", "1 John 5:14",
                 [("Jesus prayed", "\"not My will, but Yours be done\"", "Luke 22:42")], tone="b"),
        ]),
        ("What we pray for", None, [
            card("sheep", "For all people", "petitions, prayers, intercessions, and thanksgiving be offered for everyone", "1 Timothy 2:1",
                 [("Including", "\"kings and all those in authority\"", "1 Timothy 2:2"),
                  ("And", "\"pray for those who persecute you\"", "Matthew 5:44")], tone="c"),
            card("water", "For forgiveness", "God, have mercy on me, a sinner!", "Luke 18:13",
                 [("And", "\"forgive us our debts, as we also have forgiven our debtors\"", "Matthew 6:12"),
                  ("Also", "\"confess your sins to each other and pray for each other\"", "James 5:16")], tone="c"),
            card("bread", "For needs, with thanks", "in everything, by prayer and petition, with thanksgiving, present your requests to God.", "Philippians 4:6",
                 [("And", "\"Devote yourselves to prayer, being watchful and thankful\"", "Colossians 4:2")], tone="c"),
            card("lamp", "For wisdom and the Spirit", "how much more will your Father in heaven give the Holy Spirit to those who ask Him!", "Luke 11:13",
                 [("Wisdom", "\"if any of you lacks wisdom, he should ask God\"", "James 1:5")], tone="c"),
        ]),
        ("What hinders prayer", None, [
            card("chain", "Wrong motives", "you do not receive, because you ask with wrong motives, that you may squander it on your pleasures.", "James 4:3",
                 tone="d"),
            card("veil", "Cherished sin", "If I had cherished iniquity in my heart, the Lord would not have listened.", "Psalm 66:18",
                 [("Also", "\"your iniquities have built barriers between you and your God\"", "Isaiah 59:2")], tone="d"),
            card("house", "Unforgiveness, a strained home", "when you stand to pray, if you hold anything against another, forgive it", "Mark 11:25",
                 [("And", "husbands treat wives with honor, \"so that your prayers will not be hindered\"", "1 Peter 3:7")], tone="d"),
        ]),
        ("What God promises", None, [
            card("key", "Ask, seek, knock", "Ask, and it will be given to you; seek, and you will find; knock, and the door will be opened to you.", "Matthew 7:7",
                 tone="e"),
            card("vine", "Abiding in Him", "If you remain in Me and My words remain in you, ask whatever you wish, and it will be done for you.", "John 15:7",
                 tone="e"),
            card("family", "Gathered in His name", "if two of you on the earth agree about anything you ask for, it will be done for you by My Father in heaven.", "Matthew 18:19",
                 [("And", "\"where two or three gather together in My name, there am I with them\"", "Matthew 18:20")], tone="e"),
            card("star", "He is near", "The LORD is near to all who call on Him, to all who call out to Him in truth.", "Psalm 145:18",
                 [("And", "\"Call to Me, and I will answer\"", "Jeremiah 33:3")], tone="e"),
        ]),
    ],
    legend={"a": "To whom we pray", "b": "How we pray", "c": "What for", "d": "What hinders", "e": "What God promises"},
    views=[{"title": "Unanswered prayer",
            "text": "The promises above are read with the hindrances and with Jesus' own prayer, \"not My will, but Yours\" (Luke 22:42). "
                    "Christians in every church teach that God hears every prayer made in faith and answers as He wills, which is sometimes \"no\" or \"wait\"; they do not read these verses as a promise to give whatever is asked."},
           {"title": "Praying to the saints",
            "text": "This map shows prayer to God the Father, through Christ, by the Spirit. Catholic and Orthodox Christians also ask the saints to pray for them, as one asks a friend; most Protestants do not. The map shows only what the verses above say."}],
    refs=["Matthew 6:5-13", "Romans 8:26", "1 Timothy 2:1-5", "Philippians 4:6", "James 1:5-6", "James 4:3", "John 15:7", "Psalm 145:18"],
    articles=["prayer", "psalms"],
    first_on=["prayer"],
    members=["fast", "fellowship", "hannah", "daniel-book-of", "nehemiah-book-of", "moses"],
)

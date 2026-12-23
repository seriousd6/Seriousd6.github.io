# The seven letters of Revelation 2-3: how Christ is named, the praise, the rebuke, the call and the promise to each church.
# Teaching drawings survey item 42. The plain table only; the church-ages reading is set out neutrally in a view.
ORDER = 28
BLURB = "The seven letters of Revelation 2-3: for each church, the praise, the rebuke, the call and the promise."

DIAGRAM = cards(
    "seven-churches", "The seven letters",
    "In Revelation 2-3 Christ dictates a letter to each of seven churches, in this order. Each begins with a title for Himself, then \"I know\", and moves through praise, "
    "rebuke and a call to change, and ends with a promise \"to the one who overcomes\" and the words \"He who has an ear, let him hear what the Spirit says to the churches\" "
    "(Revelation 2:7). Two letters have no rebuke and two have little or no praise.",
    [
        (None, None, [
            card("lampstand", "1. Ephesus", "These are the words of Him who holds the seven stars in His right hand and walks among the seven golden lampstands.", "Revelation 2:1",
                 [("Praise", "\"your perseverance\"; \"you cannot tolerate those who are evil\"", "Revelation 2:2"),
                  ("Rebuke", "\"You have abandoned your first love\"", "Revelation 2:4"),
                  ("Call", "\"Repent and perform the deeds you did at first\"", "Revelation 2:5"),
                  ("Promise", "\"the right to eat from the tree of life\"", "Revelation 2:7")], a="ephesus", tone="a"),
            card("crown", "2. Smyrna", "These are the words of the First and the Last, who died and returned to life.", "Revelation 2:8",
                 [("Praise", "\"I know your affliction and your poverty\u2014though you are rich!\"", "Revelation 2:9"),
                  ("Rebuke", "none"),
                  ("Call", "\"Do not fear what you are about to suffer\"", "Revelation 2:10"),
                  ("Promise", "\"I will give you the crown of life\"", "Revelation 2:10")], a="smyrna", tone="b"),
            card("sword", "3. Pergamum", "These are the words of the One who holds the sharp, double-edged sword.", "Revelation 2:12",
                 [("Praise", "\"you have held fast to My name\"", "Revelation 2:13"),
                  ("Rebuke", "some \"hold to the teaching of Balaam\" and of the Nicolaitans", "Revelation 2:14"),
                  ("Call", "\"Therefore repent!\"", "Revelation 2:16"),
                  ("Promise", "\"the hidden manna\" and \"a white stone inscribed with a new name\"", "Revelation 2:17")], a="pergamos", tone="a"),
            card("fire", "4. Thyatira", "These are the words of the Son of God, whose eyes are like a blazing fire and whose feet are like polished bronze.", "Revelation 2:18",
                 [("Praise", "\"your love, your faith, your service, your perseverance\"", "Revelation 2:19"),
                  ("Rebuke", "\"You tolerate that woman Jezebel\"", "Revelation 2:20"),
                  ("Call", "\"hold fast to what you have until I come\"", "Revelation 2:25"),
                  ("Promise", "\"authority over the nations\"; also \"the morning star\" (Revelation 2:28)", "Revelation 2:26")], a="thyatira", tone="a"),
            card("star", "5. Sardis", "These are the words of the One who holds the seven Spirits of God and the seven stars.", "Revelation 3:1",
                 [("Praise", "only for \"a few people in Sardis who have not soiled their garments\"", "Revelation 3:4"),
                  ("Rebuke", "\"you have a reputation for being alive, yet you are dead\"", "Revelation 3:1"),
                  ("Call", "\"Wake up and strengthen what remains\"", "Revelation 3:2"),
                  ("Promise", "\"dressed in white\"; \"I will never blot out his name from the Book of Life\"", "Revelation 3:5")], a="sardis", tone="c"),
            card("key", "6. Philadelphia", "These are the words of the One who is holy and true, who holds the key of David.", "Revelation 3:7",
                 [("Praise", "\"you have only a little strength, yet you have kept My word and have not denied My name\"", "Revelation 3:8"),
                  ("Rebuke", "none"),
                  ("Call", "\"Hold fast to what you have, so that no one will take your crown\"", "Revelation 3:11"),
                  ("Promise", "\"a pillar in the temple of My God\"", "Revelation 3:12")], a="philadelphia", tone="b"),
            card("table", "7. Laodicea", "These are the words of the Amen, the faithful and true Witness, the Originator of God's creation.", "Revelation 3:14",
                 [("Praise", "none"),
                  ("Rebuke", "\"you are neither cold nor hot\"", "Revelation 3:15"),
                  ("Call", "\"Behold, I stand at the door and knock\"", "Revelation 3:20"),
                  ("Promise", "\"the right to sit with Me on My throne\"", "Revelation 3:21")], a="laodicea", tone="c"),
        ]),
    ],
    numbered=False, cols=4,
    legend={"a": "Praise and rebuke", "b": "Praise, no rebuke", "c": "Little or no praise"},
    views=[{"title": "Seven churches, or seven ages?",
            "text": "Revelation 1-3 is addressed to seven churches, and the plain sense of the letters is that they were written to seven real churches of the time. "
                    "Some readers, in the historicist and some dispensationalist traditions, also take the seven in order as seven ages of church history, "
                    "from Ephesus at the beginning to Laodicea at the end. Other Christians hold that the letters speak to the church of every age, "
                    "since each closes with \"what the Spirit says to the churches\" (Revelation 2:7). This picture gives the letters as they are written "
                    "and takes no side on the ages."}],
    refs=["Revelation 2:1-3:22"],
    articles=["seven-churches-of-revelation", "revelation-of-john"],
    first_on=[],
    members=["ephesus", "smyrna", "pergamos", "thyatira", "sardis", "philadelphia", "laodicea", "nicolaitans", "balaam", "jezebel", "antipas", "lukewarmness"],
)

# The promise of a coming Redeemer, traced in Bible order from Genesis 3:15 to the Gospels.
# Teaching drawings survey item 12 (the scarlet thread), kept to the links the New Testament itself makes.
ORDER = 72
BLURB = "One promise followed through the Bible in order: the woman's offspring, Abraham's offspring, Judah's scepter, David's son, the prophets, and the Gospels' answer."

DIAGRAM = cards(
    "promise-thread", "The promise of a coming Redeemer",
    "The Old Testament keeps returning to one promise, and each card narrows it: to a woman's offspring, to Abraham's family, to the tribe of Judah, to David's house, and then to a child and a town. "
    "The last cards show where the New Testament says it is answered. Read the numbers in Bible order; the arrow is the order of the books, and the New Testament names the final link.",
    [
        (None, None, [
            card("seed", "The woman's offspring", "I will put enmity between you and the woman, and between your seed and her seed. He will crush your head, and you will strike his heel.", "Genesis 3:15",
                 [("Said", "to the serpent, after the first sin", "Genesis 3:14"),
                  ("Narrows to", "one offspring who defeats the serpent")], a="promise", tone="a"),
            card("star", "Abraham's offspring", "through your offspring all nations of the earth will be blessed", "Genesis 22:18",
                 [("First said", "\"all the families of the earth will be blessed through you\"", "Genesis 12:3"),
                  ("Narrows to", "a family, and through it all nations")], a="abraham", tone="a"),
            card("staff", "Judah's scepter", "The scepter will not depart from Judah, nor the staff from between his feet, until Shiloh comes", "Genesis 49:10",
                 [("Said", "in Jacob's words over his sons"),
                  ("Narrows to", "one tribe, and a ruler to come")], a="judah", tone="a"),
            card("crown", "David's descendant", "I will raise up your descendant after you, who will come from your own body, and I will establish his kingdom.", "2 Samuel 7:12",
                 [("Added", "\"I will establish the throne of his kingdom forever.\"", "2 Samuel 7:13"),
                  ("Narrows to", "one house, and a king without end")], a="david", tone="a"),
            card("son", "A child, a son", "For unto us a child is born, unto us a son is given, and the government will be upon His shoulders.", "Isaiah 9:6",
                 [("Names", "\"Wonderful Counselor, Mighty God, Everlasting Father, Prince of Peace\"", "Isaiah 9:6"),
                  ("Reign", "\"He will reign on the throne of David\"", "Isaiah 9:7")], a="messiah", tone="a"),
            card("house", "A ruler from Bethlehem", "out of you will come forth for Me One to be ruler over Israel", "Micah 5:2",
                 [("Town", "\"Bethlehem Ephrathah\", \"small among the clans of Judah\"", "Micah 5:2"),
                  ("His origins", "\"of old, from the days of eternity\"", "Micah 5:2")], a="prophets", tone="a"),
            card("star", "\"One, who is Christ\"", "The promises were spoken to Abraham and to his seed. The Scripture does not say, \"and to seeds,\" meaning many, but \"and to your seed,\" meaning One, who is Christ.", "Galatians 3:16",
                 [("Paul reads", "the promise to Abraham as pointing to one offspring")], tone="b"),
            card("crown", "The angel to Mary", "The Lord God will give Him the throne of His father David, and He will reign over the house of Jacob forever.", "Luke 1:32-33",
                 [("Said", "before His birth", "Luke 1:31"),
                  ("Echoes", "the promise to David, and the words \"His kingdom will never end\"", "Luke 1:33")], a="jesus-christ", tone="b"),
            card("son", "When the time had come", "when the time had fully come, God sent His Son, born of a woman, born under the law", "Galatians 4:4",
                 [("Echoes", "\"born of a woman\", the woman's offspring"),
                  ("Matthew opens", "with \"Jesus Christ, the son of David, the son of Abraham\"", "Matthew 1:1")], tone="b"),
        ]),
    ],
    numbered=True,
    legend={"a": "The promise in the Old Testament", "b": "Where the New Testament says it is answered"},
    views=[{"title": "How far back does it reach?",
            "text": "Christians agree that the New Testament reads these promises as fulfilled in Jesus (Luke 24:44; Acts 13:32-33). They differ on how far each Old Testament verse looked ahead on its first hearing: "
                    "some read Genesis 3:15 as a promise of the Redeemer from the first, others as a general word that grows clearer as the story goes on. Jewish readers do not read these passages as pointing to Jesus, and \"Shiloh\" in Genesis 49:10 is read in several ways, so the card gives the verse and takes no side on the word."},
           {"title": "A thread, not a list",
            "text": "Other promises run beside this one (a land, a covenant, a prophet like Moses). The drawing follows only the offspring and king thread, in the order the books come."}],
    refs=["Genesis 3:15", "Genesis 12:3", "Genesis 22:18", "Genesis 49:10", "2 Samuel 7:12-13", "Isaiah 9:6-7", "Micah 5:2", "Galatians 3:16", "Luke 1:32-33"],
    links=[{"label": "The Bible's story in acts", "href": "biblepedia/?cat=diagrams#diagram-bible-story-arc"}],
    articles=["promise", "messiah", "covenant"],
    first_on=["promise"],
    members=["abraham", "judah", "david", "prophets"],
)

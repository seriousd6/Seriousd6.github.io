# Christ's three offices: prophet, priest and king, each with the Old Testament office and the New Testament verse that says He fills it.
# Teaching drawings survey item 68.
ORDER = 110
BLURB = "Christ's three offices, prophet, priest and king: the Old Testament office, and where the New Testament says Jesus fills it."

DIAGRAM = cards(
    "prophet-priest-and-king", "Prophet, priest and king",
    "In the Old Testament God set apart three kinds of people to serve Him and His people: prophets who spoke for Him, priests who stood before Him for the people, and kings who ruled. "
    "Each card gives the office with its verse, then the New Testament verse that says Jesus fills it. "
    "Calling these the three offices of Christ is a teaching device that gathers those verses; the New Testament does not list the three together under one heading.",
    [
        ("Three offices, one Christ", None, [
            card("mouth", "Prophet", "The LORD your God will raise up for you a prophet like me from among your brothers.", "Deuteronomy 18:15",
                 [("The office", "God says, \"I will put My words in his mouth\"", "Deuteronomy 18:18"),
                  ("In Christ", "Peter says Jesus is that prophet: \"You must listen to Him in everything He tells you.\"", "Acts 3:22"),
                  ("Also", "\"in these last days He has spoken to us by His Son\"", "Hebrews 1:2")], a="prophet", tone="a"),
            card("altar", "Priest", "Every high priest is appointed from among men to represent them in matters relating to God, to offer gifts and sacrifices for sins.", "Hebrews 5:1",
                 [("The office", "Aaron and his sons were brought \"to serve Me as priests\"", "Exodus 28:1"),
                  ("In Christ", "\"we have a great high priest who has passed through the heavens, Jesus the Son of God\"", "Hebrews 4:14"),
                  ("Also", "\"He always lives to intercede for them\"", "Hebrews 7:25")], a="priest", tone="b"),
            card("crown", "King", "I will establish the throne of his kingdom forever.", "2 Samuel 7:13",
                 [("The office", "The LORD installs His King: \"I have installed My King on Zion, upon My holy mountain.\"", "Psalm 2:6"),
                  ("In Christ", "\"KING OF KINGS AND LORD OF LORDS\"", "Revelation 19:16"),
                  ("Also", "\"The Lord God will give Him the throne of His father David\"", "Luke 1:32")], a="king", tone="c"),
        ]),
        ("A priest and a king in one verse", "Psalm 110 speaks to a king who is also a priest.", [
            card("scroll", "Psalm 110", "The LORD has sworn and will not change His mind: \"You are a priest forever in the order of Melchizedek.\"", "Psalm 110:4",
                 [("The king", "\"Sit at My right hand until I make Your enemies a footstool for Your feet.\"", "Psalm 110:1"),
                  ("In Christ", "\"We do have such a high priest, who sat down at the right hand of the throne of the Majesty in heaven\"", "Hebrews 8:1")],
                 a="melchizedek", tone="d"),
        ]),
    ],
    legend={"a": "Prophet", "b": "Priest", "c": "King", "d": "Priest and king"},
    views=[{"title": "A widely held teaching",
            "text": "The three-office teaching is old and wide. Eusebius of Caesarea wrote of Christ as prophet, priest and king in the early 300s. "
                    "Calvin sets it out in the Institutes (2.15) and the Heidelberg Catechism asks about it in Question 31. "
                    "The Catechism of the Catholic Church speaks of Christ as priest, prophet and king at 436 and 783. "
                    "The churches stress and order the three offices differently, but all can point to the verses on the cards."}],
    refs=["Deuteronomy 18:15", "Hebrews 5:1", "2 Samuel 7:13", "Acts 3:22", "Hebrews 4:14", "Revelation 19:16", "Psalm 110:4"],
    articles=["offices-of-christ", "christ-as-king-priest-prophet"],
    first_on=["offices-of-christ"],
    members=["prophet", "priest", "king", "kingly-office-of-christ", "melchizedek", "high-priest", "jesus-christ"],
)

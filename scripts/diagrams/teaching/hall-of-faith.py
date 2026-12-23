# Hebrews 11: the people the chapter names, grouped by period, each with the act of faith and its words.
# Teaching drawings survey item 35. "Hall of faith" is a teaching name; the chapter does not use it.
ORDER = 25
BLURB = "Hebrews 11 as a gallery: the people it names, grouped by period, each with the act of faith the chapter gives."

DIAGRAM = cards(
    "hall-of-faith", "The people of Hebrews 11",
    "Hebrews 11 begins, \"Now faith is the assurance of what we hope for and the certainty of what we do not see\" (Hebrews 11:1). It then names people "
    "one after another, each time with \"By faith\". \"Hall of faith\" is a name teachers give it, not the chapter's. The people are grouped here by period, "
    "in the order the chapter tells them, and each card gives the act of faith in the chapter's own words.",
    [
        ("Before the flood", None, [
            card("altar", "Abel", "By faith Abel offered God a better sacrifice than Cain did", "Hebrews 11:4",
                 [("Also", "\"by faith he still speaks, even though he is dead\"", "Hebrews 11:4")], a="abel", tone="a"),
            card("cloud", "Enoch", "By faith Enoch was taken up so that he did not see death", "Hebrews 11:5",
                 [("Also", "\"he was commended as one who pleased God\"", "Hebrews 11:5")], a="enoch", tone="a"),
            card("ark", "Noah", "By faith Noah, when warned about things not yet seen, in godly fear built an ark to save his family", "Hebrews 11:7",
                 [("Also", "\"became heir of the righteousness that comes by faith\"", "Hebrews 11:7")], a="noah", tone="a"),
        ]),
        ("The patriarchs and their families", None, [
            card("road", "Abraham leaves", "By faith Abraham, when called to go to a place he would later receive as his inheritance, obeyed and went, without knowing where he was going", "Hebrews 11:8",
                 [("Also", "\"he was looking forward to the city with foundations, whose architect and builder is God\"", "Hebrews 11:10")], a="abraham", tone="b"),
            card("altar", "Abraham offers Isaac", "By faith Abraham, when he was tested, offered up Isaac on the altar", "Hebrews 11:17",
                 [("His reasoning", "\"God could raise the dead\"", "Hebrews 11:19")], a="isaac", tone="b"),
            card("son", "Sarah", "By faith Sarah, even though she was barren and beyond the proper age, was enabled to conceive a child", "Hebrews 11:11",
                 [("Why", "\"she considered Him faithful who had promised\"", "Hebrews 11:11")], a="sarah", tone="b"),
            card("hand", "Isaac", "By faith Isaac blessed Jacob and Esau concerning the future", "Hebrews 11:20", tone="b"),
            card("staff", "Jacob", "By faith Jacob, when he was dying, blessed each of Joseph's sons and worshiped as he leaned on the top of his staff", "Hebrews 11:21",
                 tone="b", a="jacob"),
            card("tomb", "Joseph", "By faith Joseph, when his end was near, spoke about the exodus of the Israelites and gave instructions about his bones", "Hebrews 11:22",
                 tone="b", a="joseph"),
        ]),
        ("Moses and the way into the land", None, [
            card("family", "Moses' parents", "By faith Moses' parents hid him for three months after his birth", "Hebrews 11:23",
                 [("Why", "\"they were unafraid of the king's edict\"", "Hebrews 11:23")], tone="c"),
            card("treasure", "Moses chooses", "By faith Moses, when he was grown, refused to be called the son of Pharaoh's daughter", "Hebrews 11:24",
                 [("Also", "\"He valued disgrace for Christ above the treasures of Egypt, for he was looking ahead to his reward\"", "Hebrews 11:26")], a="moses", tone="c"),
            card("feet", "Moses leaves Egypt", "By faith Moses left Egypt, not fearing the king's anger", "Hebrews 11:27",
                 [("Also", "\"he persevered because he saw Him who is invisible\"", "Hebrews 11:27")], tone="c"),
            card("door", "The Passover", "By faith he kept the Passover and the sprinkling of blood", "Hebrews 11:28",
                 [("Why", "\"so that the destroyer of the firstborn would not touch Israel's own firstborn\"", "Hebrews 11:28")], a="passover", tone="c"),
            card("waves", "The Red Sea", "By faith the people passed through the Red Sea as on dry land", "Hebrews 11:29", a="red-sea", tone="c"),
            card("gate", "Jericho", "By faith the walls of Jericho fell, after the people had marched around them for seven days", "Hebrews 11:30", a="jericho", tone="c"),
            card("house", "Rahab", "By faith the prostitute Rahab, because she welcomed the spies in peace, did not perish with those who were disobedient", "Hebrews 11:31",
                 a="rahab", tone="c"),
        ]),
        ("Judges, kings and prophets", "Named in a list; the chapter says \"Time will not allow\" more (Hebrews 11:32).", [
            card("sword", "Gideon to Samuel, and the prophets", "Time will not allow me to tell of Gideon, Barak, Samson, Jephthah, David, Samuel, and the prophets", "Hebrews 11:32",
                 [("Their faith", "\"conquered kingdoms, administered justice, and gained what was promised\"", "Hebrews 11:33")], tone="d"),
            card("crown", "What faith did", "who shut the mouths of lions", "Hebrews 11:33",
                 [("Also", "\"quenched the raging fire, and escaped the edge of the sword\"", "Hebrews 11:34"),
                  ("And", "\"gained strength from weakness, became mighty in battle\"", "Hebrews 11:34")], tone="d"),
        ]),
        ("Others, not named", "The chapter gives no names here.", [
            card("tomb", "Raised to life again", "Women received back their dead, raised to life again", "Hebrews 11:35",
                 [("Also", "\"Others were tortured and refused their release, so that they might gain a better resurrection\"", "Hebrews 11:35")], tone="e"),
            card("chain", "Mocking, chains, death", "Still others endured mocking and flogging, and even chains and imprisonment", "Hebrews 11:36",
                 [("Also", "\"The world was not worthy of them\"", "Hebrews 11:38")], tone="e"),
            card("star", "Not yet received", "These were all commended for their faith, yet they did not receive what was promised", "Hebrews 11:39",
                 [("Why", "\"God had planned something better for us, so that together with us they would be made perfect\"", "Hebrews 11:40")], tone="e"),
        ]),
    ],
    legend={"a": "Before the flood", "b": "The patriarchs", "c": "Moses and the land", "d": "Judges, kings, prophets", "e": "Unnamed"},
    views=[{"title": "Who are the unnamed?",
            "text": "Hebrews does not say whom it means in 11:35-38. For the women who \"received back their dead\" (Hebrews 11:35) readers point "
                    "to the sons raised by Elijah and Elisha in the Old Testament. For those who were tortured and refused release, some "
                    "readers think of the martyrs told in 2 Maccabees, a book Catholic and Orthodox Bibles hold as Scripture and "
                    "Protestant Bibles do not. Others think of the prophets killed in Israel's history. The text names none of these."}],
    refs=["Hebrews 11:1-40"],
    articles=["faith", "hebrews"],
    first_on=[],
    members=["abel", "enoch", "noah", "abraham", "sarah", "isaac", "jacob", "joseph", "moses", "passover", "red-sea", "jericho", "rahab", "gideon", "barak", "samson", "jephthah", "samuel", "david"],
)

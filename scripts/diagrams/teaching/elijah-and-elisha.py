# The miracles of Elijah and Elisha side by side where the text pairs them. Teaching drawings survey item 39.
ORDER = 45
BLURB = "The miracles of Elijah and Elisha side by side - food that did not run out, a son raised, the Jordan parted - and the double portion Elisha asked for."

DIAGRAM = cards(
    "elijah-and-elisha", "Elijah and Elisha, side by side",
    "From 1 Kings 17 to 2 Kings 13 the prophets Elijah and Elisha work signs that echo each other. This board sets them in pairs, Elijah first and Elisha second, "
    "where the text itself makes the pairing: a widow's food, a son raised, the Jordan parted. Below them stand miracles told of one prophet only. "
    "Elisha asked Elijah for \"a double portion of your spirit\" (2 Kings 2:9) before Elijah was taken up.",
    [
        ("Food that did not run out", "A widow, a jar and some oil.", [
            card("jar", "Elijah: flour and oil", "The jar of flour will not be exhausted and the jug of oil will not run dry", "1 Kings 17:14",
                 [("Where", "Zarephath, a widow gathering sticks", "1 Kings 17:10"),
                  ("Result", "food every day for Elijah and the woman and her household", "1 Kings 17:15")], a="zarephath", tone="a"),
            card("jar", "Elisha: the widow's oil", "Go, sell the oil, and pay your debt.", "2 Kings 4:7",
                 [("Where", "a prophet's widow with a jar of oil and a creditor at the door", "2 Kings 4:1"),
                  ("Result", "jar after borrowed jar filled until \"there are no more jars\"", "2 Kings 4:6")], a="widows", tone="b"),
            card("bread", "Elisha: twenty loaves", "They will eat and have some left over.", "2 Kings 4:43",
                 [("Where", "Gilgal, in a famine"),
                  ("Result", "a hundred men ate \"according to the word of the LORD\"", "2 Kings 4:44")], tone="b"),
        ]),
        ("A son raised", "Each prophet stretches himself over the child.", [
            card("tomb", "Elijah: the widow's son", "O LORD my God, please let this boy's life return to him!", "1 Kings 17:21",
                 [("How", "stretched himself out over the child three times", "1 Kings 17:21"),
                  ("Result", "\"Look, your son is alive\"", "1 Kings 17:23")], a="zarephath", tone="a"),
            card("tomb", "Elisha: the Shunammite's son", "Then Elisha got on the bed and lay on the boy, mouth to mouth, eye to eye, and hand to hand.", "2 Kings 4:34",
                 [("Before", "the son was promised a year earlier, to a woman who had none", "2 Kings 4:16-17"),
                  ("Result", "the boy sneezed seven times and opened his eyes", "2 Kings 4:35")], a="shunem", tone="b"),
        ]),
        ("The Jordan parted", "The same cloak, the same river.", [
            card("waves", "Elijah: the cloak strikes the water", "And Elijah took his cloak, rolled it up, and struck the waters, which parted to the right and to the left", "2 Kings 2:8",
                 [("Result", "the two of them crossed over on dry ground", "2 Kings 2:8")], a="jordan", tone="a"),
            card("waves", "Elisha: the same cloak", "Where now is the LORD, the God of Elijah?", "2 Kings 2:14",
                 [("Result", "they parted, and \"Elisha crossed over\"", "2 Kings 2:14"),
                  ("Seen by", "the sons of the prophets: \"The spirit of Elijah rests on Elisha.\"", "2 Kings 2:15")], a="mantle", tone="b"),
        ]),
        ("Told of one prophet only", None, [
            card("dove", "Elijah: fed by ravens", "The ravens would bring him bread and meat in the morning and evening", "1 Kings 17:6",
                 [("Where", "the Brook of Cherith, east of the Jordan", "1 Kings 17:3")], tone="a"),
            card("fire", "Elijah: fire on the altar", "Then the fire of the LORD fell and consumed the sacrifice, the wood, the stones, and the dust", "1 Kings 18:38",
                 [("Then", "the people said \"The LORD, He is God!\"", "1 Kings 18:39")], a="carmel", tone="a"),
            card("cloud", "Elijah: taken up", "Elijah went up into heaven in a whirlwind.", "2 Kings 2:11",
                 [("Seen", "a chariot of fire with horses of fire parted the two"), ("Elisha cried", "\"My father, my father, the chariots and horsemen of Israel!\"", "2 Kings 2:12")], a="whirlwind", tone="a"),
            card("salt", "Elisha: bad water healed", "I have healed this water.", "2 Kings 2:21",
                 [("How", "salt thrown into the spring at Jericho", "2 Kings 2:20-21")], tone="b"),
            card("water", "Elisha: Naaman cleansed", "Naaman went down and dipped himself in the Jordan seven times", "2 Kings 5:14",
                 [("Who", "an Aramean army commander with leprosy", "2 Kings 5:1")], a="naaman", tone="b"),
            card("tree", "Elisha: the axe head", "made the iron float.", "2 Kings 6:6",
                 [("Where", "the Jordan, where the sons of the prophets were cutting trees", "2 Kings 6:4")], tone="b"),
            card("tomb", "Elisha: the bones", "as soon as his body touched the bones of Elisha, the man was revived", "2 Kings 13:21",
                 [("Where", "Elisha's tomb, when raiders came upon a burial")], tone="b"),
        ]),
    ],
    legend={"a": "Elijah", "b": "Elisha"},
    views=[{"title": "The double portion",
            "text": "Elisha asked for \"a double portion of your spirit\" (2 Kings 2:9). Elijah called it \"a difficult thing\" and said it would be Elisha's if he saw Elijah taken (2 Kings 2:10). "
                    "Some readers take the double portion as the share of a chief heir, a successor to Elijah's work; others as twice the signs, since more miracles are told of Elisha. "
                    "The text gives the request and the sign, not a count."},
           {"title": "Read in later Scripture",
            "text": "The New Testament draws on these stories. Jesus names the widow of Zarephath and Naaman the Syrian (Luke 4:25-27). "
                    "This board keeps to what 1 Kings 17 to 2 Kings 13 says."}],
    refs=["1 Kings 17:1-24", "1 Kings 18:36-39", "2 Kings 2:1-15", "2 Kings 4:1-44", "2 Kings 5:1-14", "2 Kings 6:1-7", "2 Kings 13:20-21"],
    articles=["elijah", "elisha"],
    first_on=[],
    members=["zarephath", "shunem", "jordan", "naaman", "carmel", "widows", "mantle", "whirlwind"],
)

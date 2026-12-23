# Psalm 23: the shepherd scene and the host scene. Teaching drawings survey item 37.
ORDER = 101
BLURB = "Psalm 23 as two scenes: the LORD as shepherd (verses 1-4) and the LORD as host (verses 5-6), each picture with its verse."

DIAGRAM = cards(
    "psalm-23", "Psalm 23: the shepherd and the host",
    "The psalm has two pictures. In the first the LORD is a shepherd, and the speaker is His sheep, led to pasture, water and along safe paths, "
    "even through a dark valley. In the second the LORD is a host, and the speaker is His guest at a table, anointed and honoured, who comes home to His house. "
    "Read each card with its verse.",
    [
        ("The shepherd (verses 1-4)", None, [
            card("sheep", "He provides", "The LORD is my shepherd; I shall not want.", "Psalm 23:1",
                 [("Picture", "a shepherd who knows what his flock needs")], tone="a", a="shepherd"),
            card("water", "He gives rest", "He makes me lie down in green pastures; He leads me beside quiet waters.", "Psalm 23:2",
                 [("Picture", "grass and still water, where the flock is fed and rests")], tone="a"),
            card("road", "He guides", "He guides me in the paths of righteousness for the sake of His name.", "Psalm 23:3",
                 [("Also", "\"He restores my soul\" (Psalm 23:3)")], tone="a"),
            card("staff", "He is with me", "Even though I walk through the valley of the shadow of death, I will fear no evil, for You are with me; Your rod and Your staff, they comfort me.", "Psalm 23:4",
                 [("Picture", "the shepherd's rod and staff, to guard and to guide")], tone="a"),
        ]),
        ("The host (verses 5-6)", None, [
            card("table", "He sets a table", "You prepare a table before me in the presence of my enemies.", "Psalm 23:5",
                 [("Picture", "a guest honoured at a meal, with his enemies looking on")], tone="b"),
            card("jar", "He anoints and fills", "You anoint my head with oil; my cup overflows.", "Psalm 23:5",
                 [("Picture", "oil for the guest's head, and a cup filled to the brim")], tone="b"),
            card("feet", "Goodness and mercy follow", "Surely goodness and mercy will follow me all the days of my life", "Psalm 23:6",
                 [("Picture", "the guest is followed, not chased")], tone="b"),
            card("house", "His house, for ever", "I will dwell in the house of the LORD forever.", "Psalm 23:6",
                 [("Picture", "the guest becomes one who lives in the host's house")], tone="b"),
        ]),
    ],
    legend={"a": "The shepherd", "b": "The host"},
    views=[{"title": "Two images in one psalm",
            "text": "The shepherd and the host are the psalm's own two pictures; the text does not join them, and the psalm does not say how they relate. "
                    "Some readers take the table and the house as the same care carried on in a new setting, and some hear the Lord's Supper or the age to come in them. "
                    "The cards give what the verses say."}],
    refs=["Psalm 23:1-6"],
    articles=["shepherd", "psalms"],
    first_on=[],
    members=["table", "oil"],
    cols=2,
)

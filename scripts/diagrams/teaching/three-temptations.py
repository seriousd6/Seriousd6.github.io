# Eve, Israel in the wilderness and Jesus: three tests that line up. Teaching drawings survey item 61.
ORDER = 47
BLURB = "Eve in the garden, Israel in the wilderness and Jesus in the wilderness: three tests set in rows, with the Old Testament words Jesus answers from and 1 John 2:16 as a teaching link."

DIAGRAM = cards(
    "three-temptations", "Eve, Israel and Jesus: three tests",
    "Three times in Scripture someone is tested over food, over what they see and want, and over trusting God. Eve fails in the garden (Genesis 3:6), Israel fails in the wilderness, and Jesus, "
    "led into the wilderness, answers each test with words from Deuteronomy, the book that looks back on Israel's forty years there. Each row lines up the three. "
    "The rows are a way teachers draw the pattern; Matthew himself does not state it.",
    [
        ("1. Bread: the test of hunger", "Eve: food; Israel: manna; Jesus: stones to bread.", [
            card("fruit", "Eve", "When the woman saw that the tree was good for food", "Genesis 3:6",
                 [("Fell", "she took the fruit and ate it, though God had said not to", "Genesis 3:3")], a="eve", tone="a"),
            card("bread", "Israel", "in your hunger He gave you manna to eat", "Deuteronomy 8:3",
                 [("Fell", "in the desert they grumbled that Moses had brought them out to starve", "Exodus 16:3")], a="manna", tone="b"),
            card("bread", "Jesus", "It is written: 'Man shall not live on bread alone, but on every word that comes from the mouth of God.'", "Matthew 4:4",
                 [("Test", "\"tell these stones to become bread\"", "Matthew 4:3"),
                  ("Answers from", "Deuteronomy 8:3")], a="temptation-of-christ", tone="c"),
        ]),
        ("2. Seeing and having: worship", "Eve: pleasing to the eyes; Israel: other gods; Jesus: the kingdoms of the world.", [
            card("eye", "Eve", "and pleasing to the eyes", "Genesis 3:6",
                 [("Fell", "she took what she saw and wanted")], tone="a"),
            card("altar", "Israel", "Do not follow other gods, the gods of the peoples around you.", "Deuteronomy 6:14",
                 [("Fell", "they made a molten calf and bowed down to it", "Exodus 32:8")], a="golden-calf", tone="b"),
            card("mountain", "Jesus", "Worship the Lord your God and serve Him only.", "Matthew 4:10",
                 [("Test", "the devil showed Him \"all the kingdoms of the world and their glory\": \"if You will fall down and worship me\"", "Matthew 4:8-9"),
                  ("Answers from", "Deuteronomy 6:13")], tone="c"),
        ]),
        ("3. Being like God: testing God", "Eve: be like God; Israel: testing the LORD at Massah; Jesus: the pinnacle of the temple.", [
            card("tree", "Eve", "you will be like God, knowing good and evil", "Genesis 3:5",
                 [("Also", "the tree \"desirable for obtaining wisdom\"", "Genesis 3:6")], tone="a"),
            card("water", "Israel", "Do not test the LORD your God as you tested Him at Massah.", "Deuteronomy 6:16",
                 [("Fell", "\"Why do you test the LORD?\", Moses asked the thirsty people", "Exodus 17:2")], a="massah", tone="b"),
            card("house", "Jesus", "It is also written: 'Do not put the Lord your God to the test.'", "Matthew 4:7",
                 [("Test", "\"throw Yourself down\" from the pinnacle of the temple", "Matthew 4:6"),
                  ("Answers from", "Deuteronomy 6:16")], tone="c"),
        ]),
    ],
    legend={"a": "Eve", "b": "Israel", "c": "Jesus"},
    views=[{"title": "A link teachers draw: 1 John 2:16",
            "text": "John writes that \"all that is in the world\" is \"the desires of the flesh, the desires of the eyes, and the pride of life\" (1 John 2:16). "
                    "Many teachers set this beside the three rows: food for the flesh, what is seen for the eyes, and being like God or testing Him for pride. "
                    "John does not mention Eve or Jesus' temptation, so this is a link drawn by teachers, and some readers find it fits better in one row than another."},
           {"title": "Matthew and Luke",
            "text": "Luke gives the tests in another order: bread, then the kingdoms, then the pinnacle of the temple (Luke 4:3-12). Matthew puts the pinnacle second. "
                    "Neither is said to be the right order, so the rows above follow the pattern, not the page."},
           {"title": "Why it matters",
            "text": "Hebrews says Jesus \"was tempted in every way that we are, yet was without sin\" (Hebrews 4:15). Where Eve and Israel fell, He answered with Scripture and stood."}],
    refs=["Genesis 3:1-6", "Deuteronomy 8:2-3", "Deuteronomy 6:13-16", "Matthew 4:1-11", "Luke 4:1-13", "1 John 2:15-16", "Hebrews 4:15"],
    articles=["temptation-of-christ", "temptation"],
    first_on=["temptation-of-christ"],
    members=["eve", "manna", "massah", "golden-calf", "fall-of-man", "devil"],
)

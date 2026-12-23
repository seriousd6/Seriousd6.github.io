# Where the Hebrew Bible is written as an alphabet acrostic. Teaching drawings survey item 38. No letter meanings, structure only.
ORDER = 48
BLURB = "The alphabet acrostics of the Hebrew Bible - Psalms 9-10, 25, 34, 37, 111, 112, 119, 145, Proverbs 31:10-31 and Lamentations 1-4 - and what each is about."

DIAGRAM = cards(
    "alphabet-acrostics", "Alphabet acrostics in the Hebrew Bible",
    "An alphabet acrostic is a poem whose lines or verses begin with the letters of the Hebrew alphabet in order, from Aleph to Tav. "
    "The Hebrew alphabet has 22 letters, so many of these poems have 22 verses or lines. English cannot show the pattern, but it is the framework of each poem. "
    "This board lists where it is used and what each poem is about. The letters give the poem its order; they are not given any hidden meaning.",
    [
        ("Psalms of trust and prayer", None, [
            card("prayer", "Psalm 25", "To You, O LORD, I lift up my soul;", "Psalm 25:1",
                 [("About", "a prayer for guidance, forgiveness and rescue", "Psalm 25:4-5"),
                  ("Shape", "one verse for each letter, with small gaps in the pattern")], a="psalms", tone="a"),
            card("prayer", "Psalm 34", "I will bless the LORD at all times; His praise will always be on my lips.", "Psalm 34:1",
                 [("About", "thanks to the LORD for rescue, and a call to others to trust Him"),
                  ("Shape", "22 verses, with one small break in the pattern")], tone="a"),
            card("tree", "Psalm 37", "Do not fret over those who do evil; do not envy those who do wrong.", "Psalm 37:1",
                 [("About", "do not envy the wicked; trust in the LORD and wait"),
                  ("Shape", "a new letter about every two verses")], tone="a"),
            card("heart", "Psalms 9-10", "I will give thanks to the LORD with all my heart; I will recount all Your wonders.", "Psalm 9:1",
                 [("About", "thanks for the LORD's justice, then a cry: \"Why, O LORD, do You stand far off?\"", "Psalm 10:1"),
                  ("Shape", "one acrostic runs across the two psalms, and some letters are missing or out of place")], tone="a"),
        ]),
        ("Psalms of praise", None, [
            card("crown", "Psalm 111", "I will give thanks to the LORD with all my heart in the council of the upright and in the assembly.", "Psalm 111:1",
                 [("About", "praise for the LORD's works and His covenant"),
                  ("Shape", "22 short lines, each begins with the next letter")], tone="b"),
            card("crown", "Psalm 112", "Blessed is the man who fears the LORD, who greatly delights in His commandments.", "Psalm 112:1",
                 [("About", "the blessing of the person who fears the LORD"),
                  ("Shape", "the same shape as Psalm 111, and the two are often read as a pair")], tone="b"),
            card("scroll", "Psalm 119", "Your word is a lamp to my feet and a light to my path.", "Psalm 119:105",
                 [("About", "love for God's word and His law"),
                  ("Shape", "22 stanzas of eight verses, each verse in a stanza beginning with the same letter"),
                  ("See", "the board on Psalm 119 in this library")], tone="b"),
            card("crown", "Psalm 145", "I will exalt You, my God and King; I will bless Your name forever and ever.", "Psalm 145:1",
                 [("About", "praise to the King for His greatness and kindness"),
                  ("Shape", "the usual Hebrew text lacks one letter's line; some ancient copies have it")], tone="b"),
        ]),
        ("Wisdom", None, [
            card("pearl", "Proverbs 31:10-31", "A wife of noble character, who can find? She is far more precious than rubies.", "Proverbs 31:10",
                 [("About", "a portrait of a wife of noble character"),
                  ("Shape", "22 verses, one for each letter"),
                  ("Ends", "\"a woman who fears the LORD is to be praised\"", "Proverbs 31:30")], a="proverbs", tone="c"),
        ]),
        ("Lamentations", "Four of the five poems are acrostics; the fifth has 22 verses but no letter pattern.", [
            card("tomb", "Lamentations 1", "How lonely lies the city, once so full of people!", "Lamentations 1:1",
                 [("About", "Jerusalem alone, a city like a widow"),
                  ("Shape", "22 verses, one for each letter")], a="lamentations-book-of", tone="d"),
            card("tomb", "Lamentations 2", "How the Lord has covered the Daughter of Zion with the cloud of His anger!", "Lamentations 2:1",
                 [("About", "the anger of the Lord at the city and the temple"),
                  ("Shape", "22 verses, one for each letter")], tone="d"),
            card("lamp", "Lamentations 3", "Because of the loving devotion of the LORD we are not consumed", "Lamentations 3:22",
                 [("About", "one man's grief, and then hope: \"great is Your faithfulness\"", "Lamentations 3:23"),
                  ("Shape", "66 verses, three for each letter")], tone="d"),
            card("tomb", "Lamentations 4", "How the gold has become tarnished, the pure gold has become dull!", "Lamentations 4:1",
                 [("About", "the ruin of the city, from its treasures to its children"),
                  ("Shape", "22 verses, one for each letter")], tone="d"),
        ]),
    ],
    legend={"a": "Psalms of trust and prayer", "b": "Psalms of praise", "c": "Proverbs", "d": "Lamentations"},
    views=[{"title": "Gaps in the pattern",
            "text": "Several of the poems do not follow the alphabet perfectly: a letter may be missing, or a verse added at the end. "
                    "Some scholars think the poets did this on purpose; others think the text was altered in copying. "
                    "The alphabet is a framework for the poem, not a code, and the Bible gives the letters no secret meaning."}],
    refs=["Psalm 9:1", "Psalm 25:1-5", "Psalm 34:1", "Psalm 37:1-3", "Psalm 111:1", "Psalm 112:1", "Psalm 145:1-3", "Proverbs 31:10-31", "Lamentations 1:1", "Lamentations 3:22-23"],
    articles=["acrostic", "psalms"],
    first_on=["acrostic"],
    members=["proverbs", "lamentations-book-of", "alphabet"],
)

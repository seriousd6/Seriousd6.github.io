# Six kinds of psalm, each with example psalms and a quote. A modern teaching device, not the psalms' own labels.
# Teaching drawings survey item 77.
ORDER = 119
BLURB = "Six kinds of psalm, praise, lament, thanksgiving, royal, wisdom and trust, each with examples and a quote; a modern way of sorting them."

DIAGRAM = cards(
    "kinds-of-psalms", "Kinds of psalms",
    "Readers sort the 150 psalms by what they do: praise, lament, thanksgiving, royal, wisdom and trust. "
    "These categories are a modern teaching device, worked out in the early 1900s from the study of Hermann Gunkel; they are not the psalms' own labels. "
    "The psalms' own titles give other labels, such as mizmor (a psalm), maskil and miktam, and many psalms mix kinds.",
    [
        ("Six kinds", None, [
            card("mouth", "Praise", "Great is the LORD and greatly to be praised; His greatness is unsearchable.", "Psalm 145:3",
                 [("Examples", "Psalms 145 and 100"),
                  ("Marks", "calls to bless the LORD for who He is: \"Enter His gates with thanksgiving and His courts with praise\"", "Psalm 100:4")], a="praise", tone="a"),
            card("water", "Lament", "How long, O LORD? Will You forget me forever? How long will You hide Your face from me?", "Psalm 13:1",
                 [("Examples", "Psalms 13 and 42"),
                  ("Marks", "a cry to God in trouble, often turning at the end: \"But I have trusted in Your loving devotion\"", "Psalm 13:5")], tone="b"),
            card("altar", "Thanksgiving", "Give thanks to the LORD, for He is good; His loving devotion endures forever.", "Psalm 118:1",
                 [("Examples", "Psalms 118 and 30"),
                  ("Marks", "thanks for a rescue already given: \"I cried to You for help, and You healed me\"", "Psalm 30:2")], tone="c"),
            card("crown", "Royal", "I have installed My King on Zion, upon My holy mountain.", "Psalm 2:6",
                 [("Examples", "Psalms 2 and 45"),
                  ("Marks", "about the king, his throne and his rule")], tone="d"),
            card("tree", "Wisdom", "He is like a tree planted by streams of water, yielding its fruit in season, whose leaf does not wither, and who prospers in all he does.", "Psalm 1:3",
                 [("Examples", "Psalms 1 and 32"),
                  ("Marks", "teaches two ways, with the blessed one first: \"Blessed is the man who does not walk in the counsel of the wicked\"", "Psalm 1:1")], tone="e"),
            card("staff", "Trust", "The LORD is my shepherd; I shall not want.", "Psalm 23:1",
                 [("Examples", "Psalms 23 and 16"),
                  ("Marks", "rests in God's care: \"Even though I walk through the valley of the shadow of death, I will fear no evil\"", "Psalm 23:4")], tone="f"),
        ]),
    ],
    legend={"a": "Praise", "b": "Lament", "c": "Thanksgiving", "d": "Royal", "e": "Wisdom", "f": "Trust"},
    views=[{"title": "Where the sorting is loose",
            "text": "The groups overlap. Psalm 13 begins as a lament and ends in trust and song (Psalm 13:5-6). "
                    "Writers also draw the lines differently: some add psalms of repentance, of pilgrimage or of history, and some count more or fewer groups than the six here."}],
    refs=["Psalm 145:3", "Psalm 13:1", "Psalm 118:1", "Psalm 2:6", "Psalm 1:3", "Psalm 23:1"],
    articles=["psalms"],
    first_on=["psalms"],
    members=["praise", "selah", "shepherd", "psalms-imprecatory", "wisdom-literature"],
)

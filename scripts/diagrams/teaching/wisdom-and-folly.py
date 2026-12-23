# Proverbs 9's two women: two houses, two invitations, two ends; with Proverbs 1 and 7 as further readings.
# Teaching drawings survey item 74.
ORDER = 116
BLURB = "Proverbs 9's two women, Wisdom and Folly: two houses, two invitations that begin the same way, and two ends."

DIAGRAM = cards(
    "wisdom-and-folly", "Wisdom and Folly",
    "Proverbs 9 draws two women, each with a house in the city and each calling to the same passers-by. "
    "Read down the rows: the houses, the invitations, the ends. The picture is the book's own, drawn as two women; many Christian teachers have also read Wisdom here and in Proverbs 8 as pointing to Christ, \"the wisdom of God\" (1 Corinthians 1:24). "
    "Proverbs 1:20-33 and Proverbs 7 are further readings of the same two voices.",
    [
        ("Two houses", None, [
            card("house", "Wisdom's house", "Wisdom has built her house; she has carved out her seven pillars.", "Proverbs 9:1",
                 [("Table", "\"She has prepared her meat and mixed her wine; she has also set her table.\"", "Proverbs 9:2")], tone="a"),
            card("door", "Folly's house", "She sits at the door of her house, on a seat in the heights of the city", "Proverbs 9:14",
                 [("Her name", "\"The woman named Folly is loud; she is naive and knows nothing.\"", "Proverbs 9:13")], tone="b"),
        ]),
        ("Two invitations", "Both call with the same first words: \"Whoever is simple, let him turn in here!\" (Proverbs 9:4, 9:16).", [
            card("table", "Wisdom calls", "Come, eat my bread and drink the wine I have mixed.", "Proverbs 9:5",
                 [("Also", "\"The fear of the LORD is the beginning of wisdom\"", "Proverbs 9:10")], tone="a"),
            card("bread", "Folly calls", "Stolen water is sweet, and bread eaten in secret is tasty!", "Proverbs 9:17", tone="b"),
        ]),
        ("Two ends", None, [
            card("road", "The way of life", "Leave your folly behind, and you will live; walk in the way of understanding.", "Proverbs 9:6",
                 [("Also", "\"through wisdom your days will be multiplied, and years will be added to your life\"", "Proverbs 9:11")], tone="a"),
            card("tomb", "The depths of Sheol", "But they do not know that the dead are there, that her guests are in the depths of Sheol.", "Proverbs 9:18", tone="b"),
        ]),
        ("Further readings", "The same two voices in other chapters of Proverbs.", [
            card("mouth", "Wisdom in the street", "Wisdom calls out in the street, she lifts her voice in the square", "Proverbs 1:20",
                 [("Ends", "\"whoever listens to me will dwell in safety, secure from the fear of evil\"", "Proverbs 1:33"),
                  ("But", "those who refuse \"will eat the fruit of their own way\"", "Proverbs 1:31")], tone="c"),
            card("feet", "The other voice, Proverbs 7", "a woman came out to meet him, with the attire of a harlot and cunning of heart", "Proverbs 7:10",
                 [("The one she meets", "\"a young man lacking judgment\"", "Proverbs 7:7")], tone="c"),
        ]),
    ],
    legend={"a": "Wisdom", "b": "Folly", "c": "Further reading"},
    refs=["Proverbs 9:1", "Proverbs 9:5", "Proverbs 9:6", "Proverbs 9:14", "Proverbs 9:17", "Proverbs 9:18", "Proverbs 1:20", "Proverbs 7:10"],
    articles=["wisdom", "proverbs"],
    first_on=["proverbs"],
    members=["wisdom-literature", "wise-wisdom", "fool", "harlot", "house"],
    cols=2,
)

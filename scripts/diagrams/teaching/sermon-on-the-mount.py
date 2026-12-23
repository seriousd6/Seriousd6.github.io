# The Sermon on the Mount, Matthew 5-7, as twelve sections in order, each with a quotation.
# Teaching drawings survey item 29. The section breaks are the reader's; the text has no headings.
ORDER = 24
BLURB = "The Sermon on the Mount, Matthew 5-7, in twelve sections in order, each with a quotation."

DIAGRAM = cards(
    "sermon-on-the-mount", "The Sermon on the Mount",
    "Matthew 5-7 is one long teaching from Jesus, and it ends with the crowds \"astonished at His teaching, because He taught as one who had authority\" "
    "(Matthew 7:28-29). The text has no headings, so the twelve sections here are one common way to cut it, given in order. Each has a line from "
    "the sermon itself.",
    [
        ("Matthew 5", None, [
            card("mountain", "Blessings", "Blessed are the poor in spirit, for theirs is the kingdom of heaven", "Matthew 5:3",
                 [("Verses", "5:3-12; see the Beatitudes picture")], a="sermon-on-the-mount", tone="a"),
            card("salt", "Salt and light", "You are the light of the world. A city on a hill cannot be hidden.", "Matthew 5:14",
                 [("Verses", "5:13-16"), ("Also", "\"You are the salt of the earth\"", "Matthew 5:13")], a="salt", tone="a"),
            card("tablets", "The Law fulfilled", "I have not come to abolish them, but to fulfill them", "Matthew 5:17",
                 [("Verses", "5:17-20")], tone="a"),
            card("ear", "\"You have heard... but I tell you\"", "But I tell you that anyone who is angry with his brother will be subject to judgment", "Matthew 5:22",
                 [("Verses", "5:21-48"), ("Six topics", "anger, lust, divorce, oaths, revenge, enemies"),
                  ("End", "\"love your enemies and pray for those who persecute you\"", "Matthew 5:44")], tone="a"),
        ]),
        ("Matthew 6", None, [
            card("hand", "Giving, prayer, fasting", "your Father, who sees what is done in secret, will reward you", "Matthew 6:4",
                 [("Verses", "6:1-18"), ("Inside it", "the Lord's Prayer, 6:9-13")], a="lords-prayer", tone="b"),
            card("treasure", "Treasure and two masters", "You cannot serve both God and money", "Matthew 6:24",
                 [("Verses", "6:19-24"), ("Also", "\"where your treasure is, there your heart will be also\"", "Matthew 6:21")], a="mammon", tone="b"),
            card("wheat", "Do not worry", "seek first the kingdom of God and His righteousness", "Matthew 6:33",
                 [("Verses", "6:25-34"), ("Also", "\"Look at the birds of the air\"", "Matthew 6:26")], a="anxiety", tone="b"),
        ]),
        ("Matthew 7", None, [
            card("scales", "Do not judge", "Do not judge, or you will be judged", "Matthew 7:1",
                 [("Verses", "7:1-6"), ("Also", "\"First take the beam out of your own eye\"", "Matthew 7:5")], tone="c"),
            card("door", "Ask, seek, knock", "Ask, and it will be given to you; seek, and you will find; knock, and the door will be opened to you", "Matthew 7:7",
                 [("Verses", "7:7-11")], tone="c"),
            card("handshake", "The Golden Rule", "do to others as you would have them do to you", "Matthew 7:12",
                 [("Verses", "7:12"), ("Then", "\"this is the essence of the Law and the Prophets\"", "Matthew 7:12")], a="golden-rule", tone="c"),
            card("gate", "Two gates, two trees", "Enter through the narrow gate", "Matthew 7:13",
                 [("Verses", "7:13-23"), ("Trees", "\"by their fruit you will recognize them\"", "Matthew 7:20")], a="gate", tone="c"),
            card("house", "Two builders", "everyone who hears these words of Mine and acts on them is like a wise man who built his house on the rock", "Matthew 7:24",
                 [("Verses", "7:24-27"), ("End", "\"the crowds were astonished at His teaching\"", "Matthew 7:28")], a="rock", tone="c"),
        ]),
    ],
    numbered=True, cols=4,
    legend={"a": "Matthew 5", "b": "Matthew 6", "c": "Matthew 7"},
    views=[{"title": "How Christians read the Sermon",
            "text": "All take it as the teaching of Jesus. They differ on how it applies. Some read it as the way of life He calls His disciples to live now. "
                    "Some read it as showing a standard no one meets alone, which sends a person to Christ for mercy. "
                    "Some read its commands as meant first for the kingdom still to come. Many hold more than one of these together."}],
    refs=["Matthew 5:1-7:29"],
    articles=["sermon-on-the-mount", "kingdom-of-god"],
    first_on=["sermon-on-the-mount"],
    members=["salt", "light", "golden-rule", "lords-prayer", "mammon", "anxiety", "gate", "rock"],
    links=[{"label": "The Beatitudes", "href": "biblepedia/?cat=diagrams#diagram-beatitudes"},
           {"label": "The Lord's Prayer", "href": "biblepedia/?cat=diagrams#diagram-lords-prayer"}],
)

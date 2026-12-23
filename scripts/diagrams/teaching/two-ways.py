# Two gates and two ways (Matthew 7:13-14) with the two builders (7:24-27), the choice in Deuteronomy 30 and the two paths of Psalm 1.
# Teaching drawings survey item 4. Not drawn as salvation by works: the card "What the way is" says what Jesus says it is.
ORDER = 70
BLURB = "The wide gate and the narrow gate, the two builders, and the older choice of life and death in Deuteronomy 30 and Psalm 1, with what Jesus says the way is."

DIAGRAM = cards(
    "two-ways", "Two gates, two ways",
    "Near the end of the Sermon on the Mount Jesus sets two gates, two roads and two builders side by side, and each pair ends in a different place. "
    "The picture is older than the Sermon: Moses had set \"life and death\" before Israel (Deuteronomy 30:19), and Psalm 1 draws two paths. "
    "Read the cards left to right, then read the third group: it says what Jesus Himself says the way is.",
    [
        ("Two gates and two ways", "Matthew 7:13-14", [
            card("gate", "The wide gate", "wide is the gate and broad is the way that leads to destruction, and many enter through it", "Matthew 7:13",
                 [("Ends", "destruction"), ("Who", "\"many\" enter it")], a="gate", tone="a"),
            card("gate", "The narrow gate", "small is the gate and narrow the way that leads to life, and only a few find it", "Matthew 7:14",
                 [("Ends", "life"), ("Who", "\"only a few find it\"")], a="gate", tone="b"),
            card("road", "The command", "Enter through the narrow gate.", "Matthew 7:13",
                 [("Said", "in the Sermon on the Mount, just before the warning about false prophets", "Matthew 7:15")], a="sermon-on-the-mount", tone="b"),
        ]),
        ("Two builders", "Matthew 7:21-27", [
            card("house", "Built on the rock", "everyone who hears these words of Mine and acts on them is like a wise man who built his house on the rock", "Matthew 7:24",
                 [("The storm", "\"The rain fell, the torrents raged, and the winds blew\"", "Matthew 7:25"),
                  ("Result", "\"it did not fall, because its foundation was on the rock\"", "Matthew 7:25")], tone="b"),
            card("house", "Built on the sand", "everyone who hears these words of Mine and does not act on them is like a foolish man who built his house on sand", "Matthew 7:26",
                 [("The same storm", "the same rain, torrents and winds"),
                  ("Result", "\"it fell, and great was its collapse\"", "Matthew 7:27")], tone="a"),
            card("mouth", "Words are not enough", "Not everyone who says to Me, 'Lord, Lord,' will enter the kingdom of heaven, but only he who does the will of My Father in heaven.", "Matthew 7:21",
                 [("The sad word", "\"I never knew you; depart from Me\"", "Matthew 7:23"),
                  ("Note", "the test is knowing Him and acting on His words, not the loudest religion")], tone="a"),
        ]),
        ("What the way is", "In Jesus' own words", [
            card("road", "The way is a person", "I am the way and the truth and the life. No one comes to the Father except through Me.", "John 14:6",
                 [("Said", "to the disciples the night He was betrayed", "John 13:1")], tone="c"),
            card("door", "The gate is a person", "I am the gate. If anyone enters through Me, he will be saved.", "John 10:9",
                 [("Who is saved", "\"If anyone enters through Me\", not those who count their own good deeds")], a="gate", tone="c"),
            card("heart", "The work of God", "The work of God is this: to believe in the One He has sent.", "John 6:29",
                 [("Asked by", "a crowd who wanted to know what work God required", "John 6:28")], tone="c"),
        ]),
        ("The older choice", "Deuteronomy 30 and Psalm 1", [
            card("scales", "Life and death", "I have set before you life and death, blessing and cursing. Therefore choose life", "Deuteronomy 30:19",
                 [("Life", "\"to love the LORD your God, to walk in His ways\"", "Deuteronomy 30:16"),
                  ("Death", "if the heart \"turns away\" to other gods you \"will surely perish\"", "Deuteronomy 30:17-18"),
                  ("Why choose life", "\"For He is your life\"", "Deuteronomy 30:20")], a="deuteronomy", tone="d"),
            card("tree", "The blessed man", "his delight is in the Law of the LORD, and on His law he meditates day and night", "Psalm 1:2",
                 [("Like", "\"a tree planted by streams of water\"", "Psalm 1:3"),
                  ("Guarded by", "\"the LORD guards the path of the righteous\"", "Psalm 1:6")], a="psalms", tone="d"),
            card("wheat", "The wicked", "Not so the wicked! For they are like chaff driven off by the wind.", "Psalm 1:4",
                 [("Their way", "\"the way of the wicked will perish\"", "Psalm 1:6")], a="psalms", tone="d"),
        ]),
    ],
    legend={"a": "The way to destruction", "b": "The way to life", "c": "What Jesus says the way is", "d": "The same two paths in the Old Testament"},
    views=[{"title": "Doing and believing",
            "text": "Jesus says only the one \"who does the will of My Father\" enters (Matthew 7:21), and He says the work of God is \"to believe in the One He has sent\" (John 6:29). "
                    "Christians in every church read these together and agree that the way is Christ Himself (John 14:6). They differ in how they put works beside faith: "
                    "many Protestants teach that good works grow out of faith and never earn entry; Catholic and Orthodox teaching speaks of faith that is alive in love and obedience. "
                    "The drawing does not settle that, and it does not show a ladder of deeds."},
           {"title": "How many?",
            "text": "Jesus says \"only a few find it\" (Matthew 7:14). Christians read this as a warning to take the question seriously, not as a count. "
                    "Elsewhere He says people will \"come from east and west\" to the feast of the kingdom (Luke 13:29)."}],
    refs=["Matthew 7:13-14", "Matthew 7:21-27", "John 14:6", "John 10:9", "John 6:29", "Deuteronomy 30:15-20", "Psalm 1"],
    articles=["gate", "sermon-on-the-mount", "deuteronomy", "psalms"],
    first_on=["gate"],
    members=["rock", "covenant", "law"],
)

# The armor of God, Ephesians 6:10-18: six pieces and then prayer, each with the Isaiah words it echoes where there are some.
# Teaching drawings survey item 31. No soldier is drawn: Paul gives only the list.
ORDER = 20
BLURB = "The armor of God in Ephesians 6, piece by piece: belt, breastplate, sandals, shield, helmet, sword, then prayer, with the Isaiah words behind them."

DIAGRAM = cards(
    "armor-of-god", "The armor of God",
    "Paul tells the church to \"put on the full armor of God\" (Ephesians 6:11) because \"our struggle is not against flesh and blood\" (Ephesians 6:12). "
    "He names six pieces and then prayer, and says nothing more about how they look or fit together, so this picture is a list and not a soldier. "
    "Four of the pieces have words in Isaiah behind them, where the armor belongs to the LORD or to His chosen King and Servant.",
    [
        ("Six pieces", "Each is named in Ephesians 6:14-17.", [
            card("belt", "The belt of truth", "with the belt of truth buckled around your waist", "Ephesians 6:14",
                 [("Isaiah", "of the coming ruler, \"Righteousness will be the belt around His hips, and faithfulness the sash around His waist\"", "Isaiah 11:5")],
                 a="girdle", tone="a"),
            card("breastplate", "The breastplate of righteousness", "the breastplate of righteousness arrayed", "Ephesians 6:14",
                 [("Isaiah", "of the LORD, \"He put on righteousness like a breastplate\"", "Isaiah 59:17")], a="breastplate", tone="a"),
            card("sandal", "Feet fitted with the gospel of peace", "your feet fitted with the readiness of the gospel of peace", "Ephesians 6:15",
                 [("Isaiah", "\"How beautiful on the mountains are the feet of those who bring good news, who proclaim peace\"", "Isaiah 52:7")],
                 a="sandals", tone="a"),
            card("shield", "The shield of faith", "take up the shield of faith, with which you can extinguish all the flaming arrows of the evil one", "Ephesians 6:16",
                 [("Isaiah", "none that uses the same words"),
                  ("Elsewhere", "\"He is a shield to all who take refuge in Him\"", "Psalm 18:30")], a="shield", tone="b"),
            card("helmet", "The helmet of salvation", "take the helmet of salvation", "Ephesians 6:17",
                 [("Isaiah", "of the LORD, \"the helmet of salvation on His head\"", "Isaiah 59:17")], a="helmet", tone="a"),
            card("sword", "The sword of the Spirit", "the sword of the Spirit, which is the word of God", "Ephesians 6:17",
                 [("Isaiah", "the Servant says, \"He made My mouth like a sharp sword\"", "Isaiah 49:2"),
                  ("Also", "the ruler will \"strike the earth with the rod of His mouth\" (Isaiah 11:4)")], a="sword", tone="a"),
        ]),
        ("Then prayer", "Paul gives no piece of armor for it; it comes after the list.", [
            card("prayer", "Pray at all times", "Pray in the Spirit at all times, with every kind of prayer and petition", "Ephesians 6:18",
                 [("How", "\"stay alert with all perseverance in your prayers for all the saints\"", "Ephesians 6:18")], a="prayer", tone="c"),
        ]),
    ],
    numbered=True,
    legend={"a": "With words of Isaiah behind it", "b": "No Isaiah words with it", "c": "Prayer"},
    views=[{"title": "Whose armor?",
            "text": "In Isaiah 59 the LORD puts on righteousness and salvation Himself, because He \"saw that there was no man\" (Isaiah 59:16). In Ephesians "
                    "the church is told to put on \"the full armor of God\" (Ephesians 6:13), so the pieces are His and are given for the church to wear. "
                    "Teachers often set the pieces beside a Roman soldier's gear, but Paul draws no soldier and the Isaiah links above are the "
                    "ones the text itself invites."}],
    refs=["Ephesians 6:10-18", "Isaiah 11:5", "Isaiah 59:17", "Isaiah 52:7", "Isaiah 49:2", "Isaiah 11:4", "Psalm 18:30"],
    articles=["armour", "shield", "breastplate", "helmet", "sword", "girdle", "sandals"],
    first_on=[],
    members=["prayer", "truth", "righteousness", "gospel", "salvation", "faith", "word-of-god", "peace"],
)

# The acts of the flesh and the fruit of the Spirit in Galatians 5:16-26, as two groups with the verses that join them.
# Teaching drawings survey item 32.
ORDER = 21
BLURB = "Galatians 5: the acts of the flesh and the fruit of the Spirit side by side, with the verses that set one against the other."

DIAGRAM = cards(
    "fruit-and-works", "The acts of the flesh and the fruit of the Spirit",
    "In Galatians 5:16-26 Paul sets two ways of living side by side: \"the flesh craves what is contrary to the Spirit, and the Spirit what is contrary "
    "to the flesh\" (Galatians 5:17). The acts of the flesh are \"obvious\" (Galatians 5:19), and Paul gives them as a list; the Spirit gives \"fruit\". "
    "The groupings below are ours, to make the lists easier to read, and are not in the text.",
    [
        ("The acts of the flesh", "Galatians 5:19-21, in four groups", [
            card("fire", "Desires of the body", "sexual immorality, impurity, and debauchery", "Galatians 5:19", tone="a"),
            card("altar", "False worship", "idolatry and sorcery", "Galatians 5:20", tone="a"),
            card("chain", "Broken fellowship", "hatred, discord, jealousy, and rage; rivalries, divisions, factions", "Galatians 5:20",
                 [("Then", "\"and envy\"", "Galatians 5:21")], tone="a"),
            card("jar", "Excess", "drunkenness, orgies, and the like", "Galatians 5:21",
                 [("Warning", "\"those who practice such things will not inherit the kingdom of God\"", "Galatians 5:21")], tone="a"),
        ]),
        ("The fruit of the Spirit", "Galatians 5:22-23, nine words. Three groups of three is a teaching device, a common way to remember them.", [
            card("heart", "Love, joy, peace", "love, joy, peace", "Galatians 5:22", tone="b"),
            card("hand", "Patience, kindness, goodness", "patience, kindness, goodness", "Galatians 5:22", tone="b"),
            card("fruit", "Faithfulness, gentleness, self-control", "gentleness, and self-control", "Galatians 5:23",
                 [("Also", "\"faithfulness\"", "Galatians 5:22"),
                  ("And", "\"Against such things there is no law\"", "Galatians 5:23")], tone="b"),
        ]),
        ("The verses that join them", "Paul tells how the two meet.", [
            card("road", "Walk by the Spirit", "walk by the Spirit, and you will not gratify the desires of the flesh", "Galatians 5:16", tone="c"),
            card("scales", "Two sides opposed", "They are opposed to each other, so that you do not do what you want", "Galatians 5:17", tone="c"),
            card("dove", "Led by the Spirit", "if you are led by the Spirit, you are not under the law", "Galatians 5:18", tone="c"),
            card("cross", "The flesh crucified", "Those who belong to Christ Jesus have crucified the flesh with its passions and desires", "Galatians 5:24", tone="c"),
            card("feet", "In step with the Spirit", "Since we live by the Spirit, let us walk in step with the Spirit", "Galatians 5:25",
                 [("Then", "\"Let us not become conceited, provoking and envying one another\"", "Galatians 5:26")], tone="c"),
        ]),
    ],
    legend={"a": "Acts of the flesh", "b": "Fruit of the Spirit", "c": "How the two meet"},
    views=[{"title": "Acts and fruit",
            "text": "Paul says \"acts\" of the flesh, many separate deeds, but \"fruit\" of the Spirit, one growth with nine parts. Many teachers "
                    "read that as the point: the fruit is what the Spirit grows in a person, where the acts are what a person does."},
           {"title": "The warning in 5:21",
            "text": "Paul says that \"those who practice such things will not inherit the kingdom of God\" (Galatians 5:21). Christians agree it is a serious "
                    "warning. Some read it as showing that a life given over to these things is a life without Christ, so that those He has "
                    "saved will persevere; others read it as a warning that a believer can turn away. Both take the verse seriously."}],
    refs=["Galatians 5:16-26"],
    articles=["flesh", "fruit", "holy-spirit", "galatians-epistle-to"],
    first_on=[],
    members=["love", "peace", "faithfulness", "meekness", "idolatry", "envy", "joy"],
)

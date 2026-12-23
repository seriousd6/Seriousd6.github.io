# Old Testament shadows that the New Testament itself says point to Christ: the Old Testament passage beside the New Testament line.
# Teaching drawings survey item 14. Only links the New Testament makes; no further types are drawn.
ORDER = 74
BLURB = "Ten Old Testament shadows the New Testament itself names as pointing to Christ, each with its Old Testament passage and the New Testament line that makes the link."

DIAGRAM = cards(
    "shadow-and-substance", "Shadow and substance",
    "The New Testament says in so many words that parts of the old covenant were \"a shadow of the things to come, but the body that casts it belongs to Christ\" (Colossians 2:17). "
    "Each card shows one shadow, the Old Testament passage it comes from and the New Testament line that names the link. "
    "Only links the New Testament makes are drawn here; teachers who find more are going beyond what is written.",
    [
        ("The law and the tabernacle", None, [
            card("tablets", "Feasts and Sabbaths", "These are a shadow of the things to come, but the body that casts it belongs to Christ.", "Colossians 2:17",
                 [("Shadow", "food, drink, a feast, a New Moon, a Sabbath", "Colossians 2:16"),
                  ("Substance", "Christ")], a="shadow", tone="a"),
            card("tablets", "The law's sacrifices", "the law is only a shadow of the good things to come, not the realities themselves.", "Hebrews 10:1",
                 [("Shadow", "the same sacrifices \"offered year after year\"", "Hebrews 10:1"),
                  ("Substance", "\"the good things to come\"")], a="atonement", tone="a"),
            card("house", "The tabernacle", "The place where they serve is a copy and shadow of what is in heaven.", "Hebrews 8:5",
                 [("Old Testament", "\"make everything according to the pattern shown you on the mountain\"", "Exodus 25:40"),
                  ("Substance", "Christ \"went through the greater and more perfect tabernacle\"", "Hebrews 9:11")], a="tabernacle", tone="a"),
        ]),
        ("Rescue and food in the wilderness", None, [
            card("sheep", "The Passover lamb", "Christ, our Passover lamb, has been sacrificed.", "1 Corinthians 5:7",
                 [("Old Testament", "\"slaughter the Passover lamb\"", "Exodus 12:21"),
                  ("Also", "\"Look, the Lamb of God, who takes away the sin of the world!\"", "John 1:29")], a="passover", tone="b"),
            card("bread", "Manna", "it was not Moses who gave you the bread from heaven, but it is My Father who gives you the true bread from heaven.", "John 6:32",
                 [("Old Testament", "\"I will rain down bread from heaven for you\"", "Exodus 16:4"),
                  ("Substance", "\"the true bread\"")], a="manna", tone="b"),
            card("water", "The rock", "they drank from the spiritual rock that accompanied them, and that rock was Christ.", "1 Corinthians 10:4",
                 [("Old Testament", "\"when you strike the rock, water will come out of it\"", "Exodus 17:6"),
                  ("Paul adds", "they \"passed through the sea\" and were \"baptized into Moses\"", "1 Corinthians 10:1-2")], a="rock", tone="b"),
            card("staff", "The bronze serpent", "Just as Moses lifted up the snake in the wilderness, so the Son of Man must be lifted up", "John 3:14",
                 [("Old Testament", "\"If anyone who was bitten looked at the bronze snake, he would live.\"", "Numbers 21:9"),
                  ("Substance", "\"that everyone who believes in Him may have eternal life\"", "John 3:15")], a="brazen-serpent", tone="b"),
        ]),
        ("People and signs", None, [
            card("family", "Adam", "He is a pattern of the One to come.", "Romans 5:14",
                 [("Shadow", "\"death reigned from Adam until Moses\"", "Romans 5:14"),
                  ("Substance", "\"For as in Adam all die, so in Christ all will be made alive.\"", "1 Corinthians 15:22")], a="adam", tone="c"),
            card("fish", "Jonah", "as Jonah was three days and three nights in the belly of the great fish, so the Son of Man will be three days and three nights in the heart of the earth.", "Matthew 12:40",
                 [("Old Testament", "\"Jonah spent three days and three nights in the belly of the fish\"", "Jonah 1:17"),
                  ("Jesus calls it", "\"the sign of the prophet Jonah\"", "Matthew 12:39")], a="jonah", tone="c"),
            card("crown", "Melchizedek", "like the Son of God, he remains a priest for all time.", "Hebrews 7:3",
                 [("Old Testament", "\"priest of God Most High\" who blessed Abram", "Genesis 14:18-19"),
                  ("His name", "\"king of righteousness\" and \"king of peace\"", "Hebrews 7:2")], a="melchizedek", tone="c"),
        ]),
    ],
    legend={"a": "Law and tabernacle", "b": "Rescue and food in the wilderness", "c": "People and signs"},
    views=[{"title": "How far do types go?",
            "text": "Christians agree on the links the New Testament makes. They differ on whether more may be drawn. Some teach only the types the New Testament names; others, following many Church Fathers and medieval teachers, "
                    "find further patterns in the Old Testament, while saying that these are not on the same level. This drawing keeps to the first, so that every card rests on a verse of the New Testament."}],
    refs=["Colossians 2:16-17", "Hebrews 8:5", "Hebrews 10:1", "1 Corinthians 5:7", "John 6:32", "1 Corinthians 10:1-4", "John 3:14-15", "Romans 5:14", "Matthew 12:40", "Hebrews 7:1-3", "John 1:29"],
    links=[{"label": "Christ in every book", "href": "biblepedia/?cat=diagrams#diagram-christ-in-every-book"}],
    articles=["shadow", "tabernacle", "atonement"],
    first_on=["shadow"],
    members=["passover", "manna", "rock", "brazen-serpent", "adam", "jonah", "melchizedek", "lamb", "moses"],
)

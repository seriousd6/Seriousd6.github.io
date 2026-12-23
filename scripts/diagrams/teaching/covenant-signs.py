# The signs God attached to His covenants: rainbow, circumcision, Sabbath, blood, the cup, and baptism.
# Teaching drawings survey item 75.
ORDER = 117
BLURB = "The signs God gave with His covenants: the rainbow, circumcision, the Sabbath, the blood, the cup, and where baptism stands."

DIAGRAM = cards(
    "covenant-signs", "Signs of the covenants",
    "God joins a promise to a visible sign. The first three cards name their sign in so many words: the rainbow, circumcision and the Sabbath are each called \"a sign\". "
    "The blood at Sinai and the cup at the supper are not called signs in these verses, but each is spoken over as the mark of a covenant. "
    "The last card, baptism, is joined to circumcision in Colossians 2:11-12, and churches read that link differently (see the note below).",
    [
        ("Signs in the Old Testament", None, [
            card("cloud", "The rainbow", "I have set My rainbow in the clouds, and it will be a sign of the covenant between Me and the earth.", "Genesis 9:13",
                 [("With", "\"every living creature with you, a covenant for all generations to come\"", "Genesis 9:12")], a="rainbow", tone="a"),
            card("family", "Circumcision", "You are to circumcise the flesh of your foreskin, and this will be a sign of the covenant between Me and you.", "Genesis 17:11",
                 [("With", "\"This is My covenant with you and your descendants after you\"", "Genesis 17:10")], a="circumcision", tone="a"),
            card("tablets", "The Sabbath", "Surely you must keep My Sabbaths, for this will be a sign between Me and you for the generations to come", "Exodus 31:13",
                 [("Called", "\"a permanent covenant for the generations to come\"", "Exodus 31:16"),
                  ("Because", "\"in six days the LORD made the heavens and the earth, but on the seventh day He rested\"", "Exodus 31:17")], a="sabbath", tone="a"),
            card("altar", "The blood of the covenant", "This is the blood of the covenant that the LORD has made with you in accordance with all these words.", "Exodus 24:8",
                 [("Done", "Moses \"sprinkled it on the people\"", "Exodus 24:8")], a="blood", tone="b"),
        ]),
        ("Signs in the New Testament", None, [
            card("table", "The cup of the new covenant", "This cup is the new covenant in My blood, which is poured out for you.", "Luke 22:20",
                 [("Also", "\"This is My blood of the covenant, which is poured out for many for the forgiveness of sins.\"", "Matthew 26:28")], a="lords-supper", tone="b"),
            card("water", "Baptism and circumcision", "having been buried with Him in baptism, you were raised with Him through your faith in the power of God, who raised Him from the dead", "Colossians 2:12",
                 [("Joined to", "\"In Him you were also circumcised\", with \"the circumcision performed by Christ and not by human hands\"", "Colossians 2:11")], a="baptism", tone="c"),
        ]),
    ],
    legend={"a": "Called a sign", "b": "Blood and cup", "c": "Baptism"},
    views=[{"title": "Baptism and circumcision",
            "text": "Churches agree that Colossians 2:11-12 joins baptism to circumcision and that baptism belongs to the new covenant. They read the link differently. "
                    "Churches that baptize infants (Catholic, Orthodox, Lutheran, Reformed and others) see baptism as the sign of entering God's covenant people, as circumcision was, and so given to the children of believers; Catholic, Orthodox and Lutheran teaching hold too that baptism gives new birth, and Reformed teaching calls it a sign and seal of the covenant of grace (Westminster Confession 28.1). "
                    "Churches that baptize those who profess faith (Baptist and others) see the sign of the new covenant as given to those who already believe, since the circumcision Paul names is one \"performed by Christ and not by human hands\" (Colossians 2:11). "
                    "Each reading answers to the same verses, and both read them with Paul's words to the Galatians: \"You are all sons of God through faith in Christ Jesus\" (Galatians 3:26)."}],
    refs=["Genesis 9:13", "Genesis 17:11", "Exodus 31:13", "Exodus 24:8", "Luke 22:20", "Colossians 2:11", "Colossians 2:12"],
    articles=["covenant", "baptism"],
    first_on=["covenant"],
    members=["rainbow", "circumcision", "sabbath", "blood", "new-covenant", "lords-supper", "baptism-infant", "baptism-christian", "noah", "abraham", "passover"],
)

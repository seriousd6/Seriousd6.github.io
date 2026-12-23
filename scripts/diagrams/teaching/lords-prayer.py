# The Lord's Prayer as Matthew gives it: an address, three petitions about God ("Your"), three about us; Luke's shorter form beside it.
# Teaching drawings survey item 30. The doxology is said neutrally.
ORDER = 23
BLURB = "The shape of the Lord's Prayer in Matthew 6: an address, three \"Your\" petitions and three \"us\" petitions, with Luke's form beside it."

DIAGRAM = cards(
    "lords-prayer", "The Lord's Prayer",
    "Jesus gives the prayer in Matthew 6:9-13 with the words \"this is how you should pray\" (Matthew 6:9). It opens by naming the Father, then asks three "
    "things about God Himself (\"Your name, Your kingdom, Your will\") and three about us (bread, forgiveness, and being kept from temptation). "
    "Luke 11:2-4 gives a shorter form, which each card shows beside Matthew's.",
    [
        ("The address", None, [
            card("prayer", "Our Father in heaven", "Our Father in heaven", "Matthew 6:9",
                 [("Luke", "\"Father\"", "Luke 11:2")], a="lords-prayer", tone="a"),
        ]),
        ("Three petitions about God", "Each begins with \"Your\".", [
            card("mouth", "Your name", "hallowed be Your name", "Matthew 6:9",
                 [("Luke", "\"hallowed be Your name\"", "Luke 11:2")], a="hallow", tone="b"),
            card("crown", "Your kingdom", "Your kingdom come", "Matthew 6:10",
                 [("Luke", "\"Your kingdom come\"", "Luke 11:2")], a="kingdom-of-god", tone="b"),
            card("scroll", "Your will", "Your will be done, on earth as it is in heaven", "Matthew 6:10",
                 [("Luke", "not in Luke's form as the BSB prints it")], tone="b"),
        ]),
        ("Three petitions about us", None, [
            card("bread", "Bread", "Give us this day our daily bread", "Matthew 6:11",
                 [("Luke", "\"Give us each day our daily bread\"", "Luke 11:3")], a="bread", tone="c"),
            card("coin", "Forgiveness", "forgive us our debts, as we also have forgiven our debtors", "Matthew 6:12",
                 [("Luke", "\"forgive us our sins, for we also forgive everyone who sins against us\"", "Luke 11:4"),
                  ("Then", "\"if you forgive men their trespasses, your heavenly Father will also forgive you\"", "Matthew 6:14")], a="debt", tone="c"),
            card("shield", "Kept from temptation and evil", "lead us not into temptation, but deliver us from the evil one", "Matthew 6:13",
                 [("Luke", "\"lead us not into temptation\"; no second clause in the BSB", "Luke 11:4")], a="temptation", tone="c"),
        ]),
    ],
    legend={"a": "Address", "b": "About God", "c": "About us"},
    views=[{"title": "The ending",
            "text": "The BSB text of Matthew 6:13 ends at \"deliver us from the evil one\". The longer ending, a praise to God for the kingdom, the power and the glory, "
                    "is not in the oldest Greek manuscripts but appears in later ones, and many translations put it in a note. Protestant churches "
                    "commonly pray it and so do the Orthodox, who say it in the liturgy. Catholics do not add it to the prayer itself; at Mass the people "
                    "say it after the priest's prayer that follows the Lord's Prayer."},
           {"title": "How many petitions?",
            "text": "Some teachers count six petitions, treating \"lead us not into temptation, but deliver us from the evil one\" as one. "
                    "Others count seven, taking \"deliver us\" as a seventh. Some translations read \"deliver us from evil\" where the BSB has "
                    "\"the evil one\". The Greek can be read either way."},
           {"title": "Debts, trespasses, sins",
            "text": "Matthew says \"debts\" and Luke says \"sins\". The English word \"trespasses\" in many church prayers is a long-used rendering that "
                    "matches Matthew 6:14, where Jesus speaks of men's \"trespasses\". Churches differ in which wording they pray aloud."}],
    refs=["Matthew 6:9-13", "Luke 11:2-4", "Matthew 6:14-15"],
    articles=["lords-prayer", "doxology"],
    first_on=[],
    members=["hallow", "kingdom-of-god", "bread", "debt", "temptation", "prayer", "forgiveness-of-sin"],
)

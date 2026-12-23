# The names of God in the Old Testament, and (as a separate group) names given to places and altars. New item.
ORDER = 44
BLURB = "The names of God in the Old Testament - El, Elohim, El Shaddai, El Elyon, the LORD, Adonai, I AM, LORD of Hosts - and, apart, the names given to altars and places."

DIAGRAM = cards(
    "names-of-god", "The names of God in the Old Testament",
    "The Old Testament uses several names and titles for God. The BSB prints \"the LORD\" in capitals where the Hebrew has the personal name, "
    "and \"Lord\" where the Hebrew has a title. The first group lists the names of God; the second lists names that people gave to a place or an altar. "
    "Those name the place or the altar, not God, though each one speaks of something the LORD did there.",
    [
        ("Names of God", None, [
            card("hand", "El", None, None,
                 [("Hebrew", "El, the short common word for God"),
                  ("Note", "it sits inside longer names, such as El Shaddai and El Elyon")], tone="a"),
            card("scroll", "Elohim", "In the beginning God created the heavens and the earth.", "Genesis 1:1",
                 [("Hebrew", "Elohim, \"God\"; a plural form used of the one God"),
                  ("Note", "the first name of God in the Bible")], a="elohim", tone="a"),
            card("mountain", "El Shaddai", "I am God Almighty. Walk before Me and be blameless.", "Genesis 17:1",
                 [("Hebrew", "El Shaddai, \"God Almighty\""),
                  ("Note", "the name by which He appeared to the fathers", "Exodus 6:3")], a="shaddai", tone="a"),
            card("crown", "El Elyon", "blessed be God Most High, who has delivered your enemies into your hand.", "Genesis 14:20",
                 [("Hebrew", "El Elyon, \"God Most High\""),
                  ("Said by", "Melchizedek, priest of God Most High", "Genesis 14:18")], a="melchizedek", tone="a"),
            card("fire", "YHWH, the LORD", "The LORD, the God of your fathers", "Exodus 3:15",
                 [("Hebrew", "four letters, Y H W H, usually said Yahweh"),
                  ("Note", "\"This is My name forever\"; Jewish readers say Adonai in its place, and many Bibles print LORD", "Exodus 3:15")], a="jehovah", tone="a"),
            card("fire", "I AM WHO I AM", "I AM WHO I AM. This is what you are to say to the Israelites", "Exodus 3:14",
                 [("Hebrew", "Ehyeh asher ehyeh"),
                  ("Note", "God's answer when Moses asks His name; \"I AM\" gives it to Israel")], a="i-am-that-i-am", tone="a"),
            card("crown", "Adonai, Lord", "O LORD, our Lord, how majestic is Your name in all the earth!", "Psalms 8:1",
                 [("Hebrew", "Adonai, from adon, \"master\""),
                  ("Note", "printed Lord, in lower case after the capitals LORD")], a="adonai", tone="a"),
            card("shield", "LORD of Hosts", "Holy, holy, holy is the LORD of Hosts; all the earth is full of His glory.", "Isaiah 6:3",
                 [("Hebrew", "Yahweh Tsevaot, \"the LORD of hosts\""),
                  ("First in the Bible", "Elkanah worshiped the LORD of Hosts at Shiloh", "1 Samuel 1:3")], tone="a"),
            card("eye", "El Roi", "You are the God who sees me", "Genesis 16:13",
                 [("Hebrew", "El Roi, \"the God who sees me\""),
                  ("Note", "a name Hagar gave to the LORD who spoke to her in the wilderness")], a="hagar", tone="a"),
        ]),
        ("Names of places and altars", "These name a place or an altar. They are not new names of God, but each one remembers something the LORD did.", [
            card("mountain", "The LORD Will Provide", "And Abraham called that place The LORD Will Provide.", "Genesis 22:14",
                 [("Hebrew", "Yahweh Yireh"),
                  ("Named", "a place on a mountain in Moriah, after the ram in the thicket", "Genesis 22:13")], a="jehovah-jireh", tone="b"),
            card("altar", "The LORD Is My Banner", "And Moses built an altar and named it The LORD Is My Banner.", "Exodus 17:15",
                 [("Hebrew", "Yahweh Nissi"),
                  ("Named", "an altar, after the battle with Amalek at Rephidim")], a="jehovah-nissi", tone="b"),
            card("altar", "The LORD Is Peace", "So Gideon built an altar to the LORD there and called it The LORD Is Peace.", "Judges 6:24",
                 [("Hebrew", "Yahweh Shalom"),
                  ("Named", "an altar at Ophrah, which stands \"to this day\"")], a="jehovah-shalom", tone="b"),
            card("altar", "El-Elohe-Israel", "There he set up an altar and called it El-Elohe-Israel.", "Genesis 33:20",
                 [("Named", "an altar set up by Jacob, a name that means \"God, the God of Israel\"")], a="el-elohe-isreal", tone="b"),
            card("house", "El-bethel", "There Jacob built an altar, and he called that place El-bethel", "Genesis 35:7",
                 [("Named", "a place, after God revealed Himself there when Jacob fled")], a="el-bethel", tone="b"),
            card("gate", "THE LORD IS THERE", "from that day on the name of the city will be: THE LORD IS THERE.", "Ezekiel 48:35",
                 [("Hebrew", "Yahweh Shammah"),
                  ("Named", "the city in Ezekiel's vision of the future")], a="jehovah-shammah", tone="b"),
        ]),
    ],
    legend={"a": "A name of God", "b": "A name of a place or altar"},
    views=[{"title": "How to say the name",
            "text": "Ancient Hebrew was written without vowels, so the four letters YHWH do not show how the name was spoken. "
                    "Most scholars say \"Yahweh\". The older English form \"Jehovah\" comes from joining those letters to the vowels of Adonai. "
                    "Whichever way it is said, the BSB prints it as the LORD."},
           {"title": "Shaddai and Elyon",
            "text": "\"Almighty\" and \"Most High\" are the traditional English for Shaddai and Elyon, and both are old and well attested. "
                    "The roots of Shaddai are uncertain; scholars have proposed \"mountain\", \"breast\" and \"destroyer\", and the translators keep the long-standing \"Almighty\"."}],
    refs=["Genesis 1:1", "Genesis 14:18-20", "Genesis 17:1", "Exodus 3:13-15", "Exodus 6:2-3", "Isaiah 6:1-3", "Genesis 22:14", "Exodus 17:15", "Judges 6:24"],
    articles=["god", "jehovah"],
    first_on=["jehovah"],
    members=["elohim", "adonai", "shaddai", "melchizedek", "jehovah-jireh", "jehovah-nissi", "jehovah-shalom", "jehovah-shammah", "el-elohe-isreal", "el-bethel", "i-am-that-i-am"],
)

# The book of Jonah as four numbered scenes, with Jesus' sign of Jonah. Teaching drawings survey item 40.
ORDER = 46
BLURB = "The book of Jonah in four scenes - the flight, the storm and the fish, Nineveh, the vine - each with its words, and the sign of Jonah that Jesus names."

DIAGRAM = cards(
    "jonah-in-four-scenes", "Jonah in four scenes",
    "The book of Jonah has four chapters, and each one is a scene: Jonah runs, is thrown into the sea and swallowed, preaches in Nineveh, and sulks under a vine. "
    "The book ends on a question God asks, which the reader is left to answer. Jesus speaks of \"the sign of the prophet Jonah\" (Matthew 12:39). "
    "Read the scenes in order.",
    [
        (None, None, [
            card("road", "1. The flight", "Jonah, however, got up to flee to Tarshish, away from the presence of the LORD.", "Jonah 1:3",
                 [("Sent", "\"Get up! Go to the great city of Nineveh and preach against it\"", "Jonah 1:2"),
                  ("Where", "he went down to Joppa and took a ship bound for Tarshish", "Jonah 1:3")], a="joppa", tone="a"),
            card("waves", "2. The storm and the fish", "Now the LORD had appointed a great fish to swallow Jonah", "Jonah 1:17",
                 [("The storm", "\"Pick me up... and cast me into the sea, so it may quiet down for you\"", "Jonah 1:12"),
                  ("The prayer", "from inside the fish: \"Salvation is from the LORD!\"", "Jonah 2:9"),
                  ("Ending", "the fish vomited Jonah onto dry land", "Jonah 2:10")], a="whale", tone="b"),
            card("gate", "3. Nineveh", "And the Ninevites believed God.", "Jonah 3:5",
                 [("Sent again", "the word came to Jonah a second time", "Jonah 3:1"),
                  ("Message", "\"Forty more days and Nineveh will be overturned!\"", "Jonah 3:4"),
                  ("Result", "God saw that they had turned from their evil ways and relented", "Jonah 3:10")], a="nineveh", tone="c"),
            card("vine", "4. The vine", "So should I not care about the great city of Nineveh", "Jonah 4:11",
                 [("Jonah's anger", "\"I knew that You are a gracious and compassionate God\"", "Jonah 4:2"),
                  ("The plant", "God appointed a vine for shade, then a worm that withered it", "Jonah 4:6"),
                  ("Left open", "the book ends on God's question and gives no reply from Jonah")], a="gourd", tone="d"),
        ]),
    ],
    numbered=True,
    legend={"a": "Running from God's call", "b": "In the sea", "c": "The call answered", "d": "Anger and God's question"},
    views=[{"title": "The sign of Jonah",
            "text": "Jesus said no sign would be given \"except the sign of the prophet Jonah\", and added, \"For as Jonah was three days and three nights in the belly of the great fish, "
                    "so the Son of Man will be three days and three nights in the heart of the earth\" (Matthew 12:39-40). He also said the men of Nineveh \"repented at the preaching of Jonah, "
                    "and now One greater than Jonah is here\" (Matthew 12:41)."},
           {"title": "History or parable?",
            "text": "Christians read the book in two ways. Some take it as the record of a real prophet and real events. "
                    "Others take it as a story told to teach, as Jesus told parables. Both readings agree on what the book teaches about God's mercy."}],
    refs=["Jonah 1:1-3", "Jonah 1:4-17", "Jonah 2:1-10", "Jonah 3:1-10", "Jonah 4:1-11", "Matthew 12:38-41"],
    articles=["jonah-book-of", "jonah"],
    first_on=["jonah-book-of"],
    members=["nineveh", "tarshish", "joppa", "whale", "gourd"],
)

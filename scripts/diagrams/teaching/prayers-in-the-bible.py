# Great prayers of the Bible as cards in Bible order, each with what it asks and one quote.
# Teaching drawings survey items 41 and 62: the ACTS acronym is a modern device, shown only where the text plainly has the part.
ORDER = 79
BLURB = "Eleven great prayers of the Bible, from Abraham to the church in Acts, each with what it asks, one line of its words and which parts the text plainly shows."

DIAGRAM = cards(
    "prayers-in-the-bible", "Great prayers of the Bible",
    "The Bible records many prayers in full. These eleven are set in Bible order, each with what it asks for and one line in its own words. "
    "The last line on each card says which of four parts the text plainly shows: adoration (praising God), confession, thanks and supplication (asking). "
    "Those four are the letters of ACTS, a modern teaching device; none of these prayers follows it as a pattern, and the cards claim a part only where the words are there.",
    [
        (None, None, [
            card("prayer", "Abraham for Sodom", "Will not the Judge of all the earth do what is right?", "Genesis 18:25",
                 [("Asks", "that the city be spared for the sake of the righteous in it, from fifty down to ten", "Genesis 18:32"),
                  ("Parts", "supplication")], tone="a"),
            card("tablets", "Moses at Sinai", "Turn from Your fierce anger and relent from doing harm to Your people.", "Exodus 32:12",
                 [("Asks", "that the LORD not destroy Israel after the golden calf; he pleads the promise to Abraham, Isaac and Israel", "Exodus 32:13"),
                  ("Parts", "supplication; Moses names the people's sin", "Exodus 32:31")], a="moses", tone="a"),
            card("heart", "Hannah", "O LORD of Hosts, if only You will look upon the affliction of Your maidservant", "1 Samuel 1:11",
                 [("Asks", "for a son, whom she vows to give to the LORD"),
                  ("Later", "\"My heart rejoices in the LORD\"", "1 Samuel 2:1"),
                  ("Parts", "supplication, then adoration and joy in His salvation")], a="hannah", tone="a"),
            card("house", "Solomon at the temple", "will God indeed dwell upon the earth? Even heaven, the highest heaven, cannot contain You", "1 Kings 8:27",
                 [("Asks", "that God hear the prayers made toward the temple, and \"hear and forgive\"", "1 Kings 8:30"),
                  ("Parts", "adoration (1 Kings 8:23), confession of the people's sin (8:46-47), supplication")], a="solomon", tone="a"),
            card("shield", "Jehoshaphat", "We do not know what to do, but our eyes are upon You.", "2 Chronicles 20:12",
                 [("Asks", "that God judge the vast army that comes against Judah"),
                  ("Parts", "adoration (\"Power and might are in Your hand\", 2 Chronicles 20:6), supplication")], a="jehoshaphat", tone="a"),
            card("veil", "Ezra", "O my God, I am ashamed and embarrassed to lift up my face to You, my God", "Ezra 9:6",
                 [("Asks", "no request is made; the prayer is confession for the people's guilt"),
                  ("Parts", "confession; \"You are righteous!\" (Ezra 9:15)")], a="ezra", tone="b"),
            card("scroll", "Nehemiah", "O Lord, may Your ear be attentive to my prayer and to the prayers of Your servants who delight to revere Your name.", "Nehemiah 1:11",
                 [("Asks", "for success and mercy \"in the sight of this man\", the king", "Nehemiah 1:11"),
                  ("Parts", "adoration (Nehemiah 1:5), confession (1:6-7), supplication")], a="nehemiah", tone="b"),
            card("tomb", "Daniel", "we are not presenting our petitions before You because of our righteous acts, but because of Your great compassion.", "Daniel 9:18",
                 [("Asks", "that God forgive and act for His city and His people", "Daniel 9:19"),
                  ("Parts", "confession (Daniel 9:4-5), supplication")], a="daniel", tone="b"),
            card("water", "David, Psalm 51", "Create in me a clean heart, O God, and renew a right spirit within me.", "Psalm 51:10",
                 [("Asks", "mercy, washing and a clean heart"),
                  ("Parts", "confession (\"Against You, You only, have I sinned\", Psalm 51:4), supplication")], a="psalms", tone="c"),
            card("crown", "Jesus, John 17", "Father, the hour has come. Glorify Your Son, that Your Son may glorify You.", "John 17:1",
                 [("Asks", "for Himself, then for the disciples \"Holy Father, protect them by Your name\" (John 17:11), then for all who will believe, \"that all of them may be one\"", "John 17:21"),
                  ("Parts", "supplication; He has no confession")], tone="d"),
            card("fire", "The church in Acts", "enable Your servants to speak Your word with complete boldness", "Acts 4:29",
                 [("Asks", "for boldness when threatened, and that God stretch out His hand to heal and do signs", "Acts 4:30"),
                  ("Parts", "adoration (\"You made the heaven and the earth\", Acts 4:24), supplication")], tone="d"),
        ]),
    ],
    numbered=True,
    legend={"a": "Law and history", "b": "Exile and return", "c": "Psalms", "d": "New Testament"},
    views=[{"title": "ACTS is a modern device",
            "text": "Adoration, confession, thanksgiving and supplication is a memory aid taught in recent times. The Bible does not give it as a pattern, and Jesus' own pattern is the Lord's Prayer (Matthew 6:9-13). "
                    "Most of these prayers hold only two or three of the four parts, and few of them plainly give thanks, so the cards do not fill in a part that the words do not show."},
           {"title": "Jesus' prayer",
            "text": "Jesus has no confession in John 17 because Christians in every church teach that He was without sin. His prayer is also a different kind: He speaks to the Father as the Son who \"came from\" Him (John 17:8)."}],
    refs=["Genesis 18:22-33", "Exodus 32:11-14", "1 Samuel 1:10-11", "1 Kings 8:22-53", "2 Chronicles 20:5-12", "Ezra 9:5-15", "Nehemiah 1:5-11", "Daniel 9:4-19", "Psalm 51", "John 17", "Acts 4:24-30"],
    articles=["prayer"],
    members=["hannah", "solomon", "jehoshaphat", "ezra", "nehemiah", "daniel", "moses", "abraham", "psalms"],
)

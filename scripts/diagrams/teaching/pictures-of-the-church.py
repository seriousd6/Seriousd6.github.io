# Seven pictures the New Testament uses for the church, each with its verse. Teaching drawings survey item 72.
ORDER = 114
BLURB = "Seven pictures the New Testament uses for the church: body, bride, temple, flock, household, branches and a chosen people."

DIAGRAM = cards(
    "pictures-of-the-church", "Pictures of the church",
    "The New Testament never defines the church in one sentence. It gives pictures, and each shows something the others do not. "
    "A body is many parts and one life, a bride is loved, a temple is where God dwells, and a flock is cared for. "
    "The list of seven is a teaching device; the pictures overlap, and the New Testament uses others.",
    [
        ("Seven pictures", None, [
            card("body", "A body", "Now you are the body of Christ, and each of you is a member of it.", "1 Corinthians 12:27",
                 [("Head", "\"He is the head of the body, the church\"", "Colossians 1:18")], a="body", tone="a"),
            card("heart", "A bride", "I saw the holy city, the new Jerusalem, coming down out of heaven from God, prepared as a bride adorned for her husband.", "Revelation 21:2",
                 [("Also", "\"Christ loved the church and gave Himself up for her\"", "Ephesians 5:25"),
                  ("Also", "\"I promised you to one husband, to present you as a pure virgin to Christ\"", "2 Corinthians 11:2")], a="bride", tone="a"),
            card("house", "A temple", "you yourselves are God's temple, and that God's Spirit dwells in you", "1 Corinthians 3:16",
                 [("Also", "\"In Him the whole building is fitted together and grows into a holy temple in the Lord\"", "Ephesians 2:21"),
                  ("Foundation", "\"Christ Jesus Himself as the cornerstone\"", "Ephesians 2:20")], a="temple", tone="a"),
            card("sheep", "A flock", "I have other sheep that are not of this fold. I must bring them in as well, and they will listen to My voice. Then there will be one flock and one shepherd.", "John 10:16",
                 [("Also", "\"Be shepherds of God's flock that is among you\"", "1 Peter 5:2")], a="sheep", tone="a"),
            card("family", "A household", "you are no longer strangers and foreigners, but fellow citizens with the saints and members of God's household", "Ephesians 2:19",
                 [("Also", "\"God's household, which is the church of the living God\"", "1 Timothy 3:15")], a="house", tone="a"),
            card("vine", "Branches", "I am the vine and you are the branches. The one who remains in Me, and I in him, will bear much fruit.", "John 15:5",
                 [("Also", "a wild olive shoot \"grafted in among the others to share in the nourishment of the olive root\"", "Romans 11:17")], a="vine", tone="a"),
            card("star", "A chosen people", "you are a chosen people, a royal priesthood, a holy nation, a people for God's own possession", "1 Peter 2:9",
                 [("Then", "\"Once you were not a people, but now you are the people of God\"", "1 Peter 2:10"),
                  ("Also", "\"living stones, are being built into a spiritual house to be a holy priesthood\"", "1 Peter 2:5")], a="chosen", tone="a"),
        ]),
    ],
    legend={"a": "A picture of the church"},
    refs=["1 Corinthians 12:27", "Revelation 21:2", "1 Corinthians 3:16", "John 10:16", "Ephesians 2:19", "John 15:5", "1 Peter 2:9"],
    articles=["church"],
    first_on=["church"],
    members=["body", "bride", "bridegroom", "temple", "sheep", "shepherd", "house", "vine", "olive-tree", "chosen", "cornerstone"],
)

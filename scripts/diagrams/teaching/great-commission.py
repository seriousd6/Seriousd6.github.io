# The sending of the disciples in Matthew 28, Mark 16, Luke 24, John 20 and Acts 1, each with its own words and stress.
# Teaching drawings survey item 73.
ORDER = 115
BLURB = "The sending of the disciples told five ways, in Matthew, Mark, Luke, John and Acts, each in its own words and with its own stress."

DIAGRAM = cards(
    "great-commission", "The Great Commission, five times",
    "After the resurrection Jesus sends His followers out, and five books record it, each in different words. "
    "The Great Commission is most often a name for Matthew 28:18-20, but laying the five side by side shows what each stresses: disciples, preaching, witness to His death and rising, being sent as He was sent, and power from the Spirit. "
    "The Berean Standard Bible brackets Mark 16:9-20, the longer ending: some early manuscripts lack it, and many churches read it as Scripture.",
    [
        ("Five accounts", None, [
            card("mountain", "Matthew 28: make disciples", "go and make disciples of all nations, baptizing them in the name of the Father, and of the Son, and of the Holy Spirit", "Matthew 28:19",
                 [("Where", "on a mountain in Galilee that Jesus \"had designated\"", "Matthew 28:16"),
                  ("Stresses", "authority, then teaching \"to obey all that I have commanded you\", and \"I am with you always\"", "Matthew 28:20")], tone="a"),
            card("mouth", "Mark 16: preach the gospel", "Go into all the world and preach the gospel to every creature.", "Mark 16:15",
                 [("Where", "to the Eleven \"as they were eating\"", "Mark 16:14"),
                  ("Stresses", "preaching to everyone, belief and baptism: \"Whoever believes and is baptized will be saved\"", "Mark 16:16"),
                  ("Note", "this is the longer ending, 16:9-20")], tone="b",
                 note="The BSB brackets Mark 16:9-20. Some early manuscripts lack it; many churches read it as Scripture."),
            card("scroll", "Luke 24: repentance and forgiveness", "in His name repentance and forgiveness of sins will be proclaimed to all nations, beginning in Jerusalem", "Luke 24:47",
                 [("Where", "after He \"opened their minds to understand the Scriptures\"", "Luke 24:45"),
                  ("Stresses", "witness: \"You are witnesses of these things\", and waiting for power \"from on high\" (Luke 24:49)", "Luke 24:48")], tone="a"),
            card("sandal", "John 20: as the Father sent Me", "As the Father has sent Me, so also I am sending you.", "John 20:21",
                 [("Where", "the evening of the first day, in a locked room", "John 20:19"),
                  ("Stresses", "His own sending is the pattern; \"Receive the Holy Spirit\"", "John 20:22")], tone="a"),
            card("sunrise", "Acts 1: witnesses to the ends of the earth", "you will receive power when the Holy Spirit comes upon you, and you will be My witnesses in Jerusalem, and in all Judea and Samaria, and to the ends of the earth", "Acts 1:8",
                 [("Where", "in answer to a question about the kingdom", "Acts 1:6"),
                  ("Stresses", "the Spirit's power and the widening circle of witness")], tone="a"),
        ]),
    ],
    legend={"a": "In all early manuscripts", "b": "In the longer ending of Mark"},
    views=[{"title": "The longer ending of Mark",
            "text": "Some of the earliest manuscripts end Mark at 16:8, and others carry 16:9-20. Some Christians therefore set Mark 16:15 beside the other four with care; "
                    "others read the whole ending as Scripture, as their churches have for centuries. The commission is also in Matthew, Luke, John and Acts, so no teaching about being sent rests on Mark 16 alone."}],
    refs=["Matthew 28:19", "Mark 16:15", "Luke 24:47", "John 20:21", "Acts 1:8"],
    articles=["ascension", "apostles"],
    first_on=["ascension"],
    members=["baptism", "holy-spirit", "pentecost", "resurrection-of-christ", "jesus-christ"],
    numbered=True,
)

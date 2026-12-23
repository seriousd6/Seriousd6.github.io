# The seven signs of John 2-11, each with its place, what Jesus said or did, what followed and the saying it stands beside.
# Teaching drawings survey items 25 and 27 (the pairing with the "I am" sayings is one line on each card).
ORDER = 11
BLURB = "The seven signs John tells, in order: where, what Jesus did, what followed, and the saying each stands beside."

DIAGRAM = cards(
    "signs-in-john", "The seven signs in John",
    "John calls Jesus' miracles \"signs\": acts that point past themselves to who He is. He numbers the first two (John 2:11; 4:54) and tells "
    "seven before the cross, then says why he wrote: \"so that you may believe that Jesus is the Christ, the Son of God, and that by "
    "believing you may have life in His name\" (John 20:31). Each sign divides its watchers: some believe, some turn away. Three of them "
    "stand beside an \"I am\" saying: the bread, the light and the resurrection.",
    [
        (None, None, [
            card("jar", "Water into wine", "This, the first of His signs", "John 2:11",
                 [("Where", "a wedding at Cana in Galilee", "John 2:1"),
                  ("What followed", "\"He thus revealed His glory, and His disciples believed in Him\"", "John 2:11")], a="cana", tone="a"),
            card("hand", "The official's son healed", "Your son will live.", "John 4:50",
                 [("Where", "spoken at Cana; the boy lay sick at Capernaum, down by the lake", "John 4:46"),
                  ("What followed", "\"he and all his household believed\"", "John 4:53"),
                  ("John's count", "\"the second sign\"", "John 4:54")], a="nobleman", tone="a"),
            card("feet", "The man at the pool", "Get up, pick up your mat, and walk.", "John 5:8",
                 [("Where", "the pool of Bethesda in Jerusalem; he had been ill thirty-eight years", "John 5:5"),
                  ("What followed", "because it was the Sabbath, \"the Jews began to persecute Him\"", "John 5:16")], a="bethesda", tone="a"),
            card("bread", "Five thousand fed", "When the people saw the sign that Jesus had performed", "John 6:14",
                 [("Where", "across the Sea of Galilee, on a hillside with \"plenty of grass\"", "John 6:10"),
                  ("What followed", "they called Him \"the Prophet\" (John 6:14); next day many came only because \"you ate the loaves\"", "John 6:26"),
                  ("Beside it", "\"I am the bread of life\"", "John 6:35")], a="galilee-sea-of", tone="b"),
            card("waves", "Walking on the sea", "It is I; do not be afraid.", "John 6:20",
                 [("Where", "on the sea at night, three or four miles out", "John 6:19"),
                  ("What followed", "\"at once the boat reached the shore\"", "John 6:21"),
                  ("Beside it", "His words are \"I am\" in Greek, the words of the sayings")], tone="b"),
            card("eye", "The man born blind", "I was blind, but now I see!", "John 9:25",
                 [("Where", "Jerusalem; sent to wash in the Pool of Siloam, \"which means Sent\"", "John 9:7"),
                  ("What followed", "\"there was division\" among the Pharisees; the man said \"Lord, I believe\" (John 9:38) and worshiped Him", "John 9:16"),
                  ("Beside it", "\"I am the light of the world\"", "John 9:5")], a="siloam-pool-of", tone="b"),
            card("tomb", "Lazarus raised", "Lazarus, come out!", "John 11:43",
                 [("Where", "Bethany, four days after Lazarus was buried", "John 11:39"),
                  ("What followed", "\"many of the Jews... believed in Him\"; from that day the leaders \"plotted to kill Him\" (John 11:53)", "John 11:45"),
                  ("Beside it", "\"I am the resurrection and the life\"", "John 11:25")], a="lazarus", tone="b"),
        ]),
    ],
    numbered=True,
    legend={"a": "Signs with no saying beside them", "b": "Signs that stand beside an \"I am\""},
    views=[{"title": "Seven, or eight?",
            "text": "John numbers only the first two signs, so the count of seven is the reader's. Some leave out the walking on the sea, because no "
                    "crowd saw it; others add the great catch of fish after the resurrection, \"153\" large fish in a net that was not torn "
                    "(John 21:11), or count the resurrection itself as the greatest sign (John 2:18-22). The seven above are the miracles John "
                    "tells between Cana and the cross."},
           {"title": "Signs and sayings",
            "text": "Three signs come with a saying that explains them: the bread, the light and the resurrection. The gate, the shepherd, the "
                    "way and the vine have no sign of their own, so the pairs are not a pattern of seven. Read each sign in its chapter, with "
                    "its talk around it, and the sign and the saying explain each other."}],
    refs=["John 2:1-11", "John 4:46-54", "John 5:1-18", "John 6:1-21", "John 9:1-41", "John 11:1-53", "John 20:30-31"],
    links=[{"label": "The \"I am\" sayings in John", "href": "biblepedia/?cat=diagrams#diagram-i-am-sayings"}],
    articles=["miracles", "john-gospel-of", "sign"],
    first_on=["sign"],
    members=["cana", "nobleman", "bethesda", "galilee-sea-of", "siloam-pool-of", "lazarus", "bethany", "capernaum"],
)

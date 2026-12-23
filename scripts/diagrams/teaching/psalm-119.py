# Psalm 119: eight words for God's word, then its 22 stanzas of eight verses, one for each Hebrew letter. Teaching drawings survey item 38.
ORDER = 49
BLURB = "Psalm 119 at a glance: the eight words it uses for God's word, and its 22 stanzas of eight verses, each named for a Hebrew letter, with one line from each."

WORDS = [
    ("tablets", "Law", "Blessed are those whose way is blameless, who walk in the Law of the LORD.", "Psalm 119:1", "torah, the teaching"),
    ("scroll", "Testimonies", "Blessed are those who keep His testimonies and seek Him with all their heart.", "Psalm 119:2", "what God has borne witness to"),
    ("staff", "Precepts", "You have ordained Your precepts, that we should keep them diligently.", "Psalm 119:4", "orders laid down"),
    ("book", "Statutes", "Oh, that my ways were committed to keeping Your statutes!", "Psalm 119:5", "things engraved, set down"),
    ("tablets", "Commandments", "Then I would not be ashamed when I consider all Your commandments.", "Psalm 119:6", "what is commanded"),
    ("scales", "Judgments", "I will praise You with an upright heart when I learn Your righteous judgments.", "Psalm 119:7", "decisions of the Judge; also printed \"ordinances\""),
    ("mouth", "Word", "How can a young man keep his way pure? By guarding it according to Your word.", "Psalm 119:9", "what God has said"),
    ("handshake", "Promise", "May Your loving devotion come to me, O LORD, Your salvation, according to Your promise.", "Psalm 119:41", "what God has pledged"),
]

STANZAS = [
    ("Aleph", 1, "Blessed are those whose way is blameless", "the blessed way"),
    ("Beth", 9, "I have hidden Your word in my heart that I might not sin against You.", "a pure way"),
    ("Gimel", 17, "Open my eyes that I may see wondrous things from Your law.", "a stranger on earth"),
    ("Daleth", 25, "My soul cleaves to the dust; revive me according to Your word.", "down in the dust"),
    ("He", 33, "Teach me, O LORD, the way of Your statutes, and I will keep them to the end.", "a prayer to be taught"),
    ("Vav", 41, "And I will walk in freedom, for I have sought Your precepts.", "freedom and boldness"),
    ("Zayin", 49, "This is my comfort in affliction, that Your promise has given me life.", "comfort"),
    ("Heth", 57, "The LORD is my portion", "the LORD as his share"),
    ("Teth", 65, "It was good for me to be afflicted, that I might learn Your statutes.", "good out of affliction"),
    ("Yod", 73, "Your hands have made me and fashioned me", "made by God"),
    ("Kaph", 81, "My soul faints for Your salvation; I wait for Your word.", "waiting, worn down"),
    ("Lamed", 89, "Your word, O LORD, is everlasting; it is firmly fixed in the heavens.", "God's word that stands"),
    ("Mem", 97, "Oh, how I love Your law!", "love and wisdom"),
    ("Nun", 105, "Your word is a lamp to my feet and a light to my path.", "a lamp for the path"),
    ("Samekh", 113, "You are my hiding place and my shield", "a refuge"),
    ("Ayin", 121, "Therefore I love Your commandments more than gold, even the purest gold.", "worth more than gold"),
    ("Pe", 129, "The unfolding of Your words gives light; it informs the simple.", "light for the simple"),
    ("Tsadhe", 137, "Righteous are You, O LORD, and upright are Your judgments.", "God is righteous"),
    ("Qoph", 145, "I rise before dawn and cry for help; in Your word I have put my hope.", "crying out"),
    ("Resh", 153, "The entirety of Your word is truth", "affliction and life"),
    ("Shin", 161, "Abundant peace belongs to those who love Your law; nothing can make them stumble.", "peace"),
    ("Tav", 169, "I have strayed like a lost sheep; seek Your servant", "the last plea"),
]

# the verse each quoted line sits in
QV = {"Aleph": 1, "Beth": 11, "Gimel": 18, "Daleth": 25, "He": 33, "Vav": 45, "Zayin": 50, "Heth": 57, "Teth": 71, "Yod": 73, "Kaph": 81,
      "Lamed": 89, "Mem": 97, "Nun": 105, "Samekh": 114, "Ayin": 127, "Pe": 130, "Tsadhe": 137, "Qoph": 147, "Resh": 160, "Shin": 165, "Tav": 176}

DIAGRAM = cards(
    "psalm-119", "Psalm 119: the longest psalm",
    "Psalm 119 is the longest psalm and the longest chapter in the Bible: 176 verses in 22 stanzas of eight. In the Hebrew, every verse of a stanza begins with the same letter, "
    "and the stanzas follow the alphabet from Aleph to Tav. The whole psalm speaks to God about His word, and it keeps using a few words for it: law, testimonies, precepts, statutes, "
    "commandments, judgments, word and promise. The first group names the eight; the second walks through the stanzas.",
    [
        ("Eight words for God's word", "Most verses use at least one of them.", [
            card(g, t, q, r, [("Means", m)], tone="a") for (g, t, q, r, m) in WORDS
        ]),
        ("The 22 stanzas", "Each stanza has eight verses beginning with its letter.", [
            card("scroll", f"{n} ({v}-{v + 7})", q, f"Psalm 119:{QV[n]}", [("Theme", th)], tone="b") for (n, v, q, th) in STANZAS
        ]),
    ],
    cols=4,
    legend={"a": "Words for God's word", "b": "The stanzas"},
    views=[{"title": "Eight words, or more?",
            "text": "Eight is the usual count. Some count ten or more by adding words such as \"way\", and the English words shift: the BSB prints the same Hebrew as \"judgments\" in one verse and "
                    "\"ordinances\" in another (Psalm 119:30). The meanings overlap. The psalmist is not listing separate laws but looking at one gift of God from several sides."}],
    refs=["Psalm 119:1-8", "Psalm 119:9-16", "Psalm 119:105", "Psalm 119:160", "Psalm 119:169-176"],
    articles=["psalms", "acrostic"],
    first_on=[],
    members=["psalms", "acrostic", "alphabet"],
)

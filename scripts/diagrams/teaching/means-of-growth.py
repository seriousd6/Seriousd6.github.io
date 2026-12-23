# The practices the New Testament itself names for growing in Christ. Not a system and not a ladder: each card is one practice with its verse.
# Teaching drawings survey item 59, kept to the biblical practices; no contemplative techniques.
ORDER = 78
BLURB = "The practices the New Testament names for growing in Christ: the four of Acts 2:42, Scripture, prayer, fasting, giving, fellowship, the Lord's Supper and serving."

DIAGRAM = cards(
    "means-of-growth", "Practices the New Testament names",
    "The New Testament tells believers to \"grow in the grace and knowledge of our Lord and Savior Jesus Christ\" (2 Peter 3:18), and it names things they did and were told to do. "
    "The cards gather those practices, each with its verse. This is a list of what the text names, not a system, a set of steps or a way to earn anything. "
    "The first group is the four things the first church \"devoted themselves to\".",
    [
        ("The four of Acts 2:42", "The first church in Jerusalem", [
            card("book", "The apostles' teaching", "They devoted themselves to the apostles' teaching", "Acts 2:42",
                 [("Also", "\"All Scripture is God-breathed and is useful for instruction\"", "2 Timothy 3:16")], a="scripture", tone="a"),
            card("family", "Fellowship", "They devoted themselves to the apostles' teaching and to the fellowship", "Acts 2:42",
                 [("Also", "\"let us not neglect meeting together\"", "Hebrews 10:25")], a="fellowship", tone="a"),
            card("bread", "Breaking of bread", "They devoted themselves... to the breaking of bread", "Acts 2:42",
                 [("See", "the Lord's Supper, below")], tone="a"),
            card("prayer", "Prayer", "They devoted themselves... to prayer.", "Acts 2:42",
                 [("See", "prayer, below")], a="prayer", tone="a"),
        ]),
        ("Other practices the New Testament names", None, [
            card("book", "Scripture", "the Bereans were more noble-minded than the Thessalonians, for they received the message with great eagerness and examined the Scriptures every day to see if these teachings were true.", "Acts 17:11",
                 [("And", "\"Let the word of Christ richly dwell within you\"", "Colossians 3:16"),
                  ("Jesus", "\"Man shall not live on bread alone, but on every word that comes from the mouth of God\"", "Matthew 4:4")], a="scripture", tone="b"),
            card("prayer", "Prayer", "Pray without ceasing.", "1 Thessalonians 5:17",
                 [("Jesus", "\"when you pray, go into your inner room\"", "Matthew 6:6"),
                  ("Also", "\"Devote yourselves to prayer\"", "Colossians 4:2")], a="prayer", tone="b"),
            card("bread", "Fasting", "When you fast, do not be somber like the hypocrites", "Matthew 6:16",
                 [("Jesus", "\"your fasting will not be obvious to men, but only to your Father\"", "Matthew 6:18"),
                  ("In Acts", "\"they had fasted and prayed\" before sending out Barnabas and Saul", "Acts 13:3")], a="fast", tone="b"),
            card("coin", "Giving", "Each one should give what he has decided in his heart to give, not out of regret or compulsion. For God loves a cheerful giver.", "2 Corinthians 9:7",
                 [("The first church", "\"they shared with anyone who was in need\"", "Acts 2:45"),
                  ("Jesus", "\"It is more blessed to give than to receive.\"", "Acts 20:35")], a="alms", tone="b"),
            card("handshake", "Meeting together", "let us consider how to spur one another on to love and good deeds.", "Hebrews 10:24",
                 [("And", "\"let us encourage one another, and all the more as you see the Day approaching\"", "Hebrews 10:25"),
                  ("Also", "\"teach and admonish one another\"", "Colossians 3:16")], a="fellowship", tone="b"),
            card("table", "The Lord's Supper", "do this in remembrance of Me.", "Luke 22:19",
                 [("Paul", "\"as often as you eat this bread and drink this cup, you proclaim the Lord's death until He comes\"", "1 Corinthians 11:26")], a="lords-supper", tone="b"),
            card("basin", "Serving", "even the Son of Man did not come to be served, but to serve, and to give His life as a ransom for many.", "Mark 10:45",
                 [("Peter", "\"use whatever gift he has received to serve one another\"", "1 Peter 4:10"),
                  ("Paul", "\"serve one another in love\"", "Galatians 5:13")], tone="b"),
        ]),
        ("Under all of them", None, [
            card("vine", "Remaining in Christ", "I am the vine and you are the branches. The one who remains in Me, and I in him, will bear much fruit. For apart from Me you can do nothing.", "John 15:5",
                 [("Peter", "\"grow up in your salvation\"", "1 Peter 2:2")], tone="c"),
        ]),
    ],
    legend={"a": "The four of Acts 2:42", "b": "Named elsewhere in the New Testament", "c": "The root"},
    views=[{"title": "Practices, not a system",
            "text": "Jesus says that \"apart from Me you can do nothing\" (John 15:5). Christians in every church teach that growth is the Spirit's work in believers and that these practices are the ways it is received, not ways to earn favor. "
                    "They differ on how to count them: Catholic and Orthodox Christians stress the sacraments and the church's worship and fasting seasons; many Protestants stress Scripture, prayer and fellowship, "
                    "and some count only baptism and the Lord's Supper as the Lord's own acts."},
           {"title": "What is not here",
            "text": "Silent or breath-based meditation, repeated phrases and emptying the mind are not among the practices named in these verses, so they are not drawn. "
                    "Psalm 1 speaks of meditating on God's law \"day and night\" (Psalm 1:2); the cards show only what the New Testament itself names."}],
    refs=["Acts 2:42", "2 Peter 3:18", "Matthew 6:16-18", "Hebrews 10:24-25", "1 Corinthians 11:23-26", "Mark 10:45", "John 15:5"],
    articles=["fellowship", "prayer", "fast", "lords-supper"],
    first_on=["fast"],
    members=["alms", "scripture", "communion"],
)

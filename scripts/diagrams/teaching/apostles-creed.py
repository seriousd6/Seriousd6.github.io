# The Apostles' Creed line by line in its three articles (Father, Son, Spirit), each line with the Scripture it sums up;
# the Nicene Creed's additions in a view. From the never-chosen list ("Creeds' structure"), 2026-12-22.
ORDER = 66
BLURB = "The Apostles' Creed in its three parts, Father, Son and Holy Spirit, each line set beside the Scripture it sums up."

DIAGRAM = cards(
    "apostles-creed", "The Apostles' Creed and its Scripture",
    "The Apostles' Creed grew from the questions asked at baptism in the early church of Rome, and it follows the shape of the baptism "
    "Jesus gave: \"in the name of the Father, and of the Son, and of the Holy Spirit\" (Matthew 28:19). It has three parts, one for each "
    "Person, and every line sums up something Scripture says. Catholic and Protestant churches say it in worship; the Orthodox churches "
    "use the Nicene Creed, which has the same shape. The English is the agreed ecumenical text of 1988.",
    [
        ("I believe in God the Father", None, [
            card("sunrise", "God, the Father almighty, creator of heaven and earth", "In the beginning God created the heavens and the earth.", "Genesis 1:1", tone="a"),
        ]),
        ("I believe in Jesus Christ", None, [
            card("crown", "His only Son, our Lord", "He gave His one and only Son", "John 3:16",
                 [("Lord", "\"every tongue confess that Jesus Christ is Lord\" (Philippians 2:11)")], tone="b"),
            card("dove", "Conceived by the Holy Spirit, born of the Virgin Mary", "The Holy Spirit will come upon you, and the power of the Most High will overshadow you", "Luke 1:35", tone="b"),
            card("cross", "Suffered under Pontius Pilate, was crucified, died, and was buried", "Christ died for our sins according to the Scriptures", "1 Corinthians 15:3",
                 [("Buried", "\"that He was buried\" (1 Corinthians 15:4)")], tone="b"),
            card("tomb", "He descended to the dead", "He was not abandoned to Hades, nor did His body see decay", "Acts 2:31",
                 [("Older English", "\"He descended into hell\": hell here meaning the place of the dead, Hades"),
                  ("Also read", "\"He also went and preached to the spirits in prison\" (1 Peter 3:19)")], tone="b"),
            card("sunrise", "On the third day He rose again", "He was raised on the third day according to the Scriptures", "1 Corinthians 15:4", tone="b"),
            card("cloud", "He ascended into heaven, and is seated at the right hand of the Father", "He sat down at the right hand of the Majesty on high", "Hebrews 1:3",
                 [("Ascended", "\"they watched as He was taken up, and a cloud hid Him from their sight\" (Acts 1:9)")], tone="b"),
            card("scales", "He will come to judge the living and the dead", "the One appointed by God to judge the living and the dead", "Acts 10:42", tone="b"),
        ]),
        ("I believe in the Holy Spirit", None, [
            card("dove", "The Holy Spirit", "the Advocate, the Holy Spirit, whom the Father will send in My name", "John 14:26", tone="c"),
            card("house", "The holy catholic Church", "on this rock I will build My church", "Matthew 16:18",
                 [("Catholic", "means \"universal\": the one Church in every place, \"one body and one Spirit\" (Ephesians 4:4)")], tone="c"),
            card("family", "The communion of saints", "They devoted themselves to the apostles' teaching and to the fellowship", "Acts 2:42",
                 [("Fellowship", "\"this fellowship of ours is with the Father and with His Son, Jesus Christ\" (1 John 1:3)")], tone="c"),
            card("water", "The forgiveness of sins", "Repent and be baptized, every one of you, in the name of Jesus Christ for the forgiveness of your sins", "Acts 2:38", tone="c"),
            card("body", "The resurrection of the body", "What is sown is perishable; it is raised imperishable.", "1 Corinthians 15:42", tone="c"),
            card("star", "And the life everlasting", "the gift of God is eternal life in Christ Jesus our Lord", "Romans 6:23", tone="c"),
        ]),
    ],
    legend={"a": "The Father", "b": "The Son", "c": "The Holy Spirit"},
    views=[{"title": "What the Nicene Creed adds",
            "text": "The Nicene Creed (325, enlarged at Constantinople in 381) has the same three parts and adds words that guard who the Son is: "
                    "\"God from God, Light from Light, true God from true God, begotten, not made, of one Being with the Father\", against Arius. "
                    "It calls the Spirit \"the Lord, the giver of life\", worshipped and glorified with the Father and the Son, and it confesses "
                    "\"one baptism for the forgiveness of sins\". It is said by Orthodox, Catholic and most Protestant churches."},
           {"title": "\"And the Son\"",
            "text": "Western churches came to say that the Spirit proceeds \"from the Father and the Son\" (in Latin, filioque); the Orthodox "
                    "churches say \"from the Father\", as the creed was first written, and hold that the added words should not be there. It "
                    "remains a difference between East and West."},
           {"title": "\"Descended into hell\"",
            "text": "Christians explain the line in different ways: that Christ truly died and went to the place of the dead; that He proclaimed "
                    "His victory there (1 Peter 3:19); or, with Calvin, that on the cross He bore the anguish of the lost. The Orthodox and Catholic churches speak of "
                    "Christ's harrowing of Hades, freeing the righteous dead (Catechism 632-635). The historic churches' teaching on the descent is set out at 1 Peter 3:18. The modern text's \"to the dead\" keeps the older meaning."}],
    refs=["Matthew 28:19", "1 Corinthians 15:1-8", "Philippians 2:5-11", "Acts 2:22-42"],
    links=[{"label": "The Shield of the Trinity", "href": "biblepedia/?cat=diagrams#diagram-shield-of-the-trinity"},
           {"label": "Who is Jesus? Chalcedon's guard rails", "href": "biblepedia/?cat=diagrams#diagram-chalcedon-guard-rails"}],
    articles=["apostles-creed-the"],
    first_on=["apostles-creed-the"],
    members=["trinity", "church", "resurrection"],
)

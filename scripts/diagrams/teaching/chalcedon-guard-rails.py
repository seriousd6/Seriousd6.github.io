# The Definition of Chalcedon (451) as four guard rails, each with the error it shut out and the Scripture behind it.
# Teaching drawings survey item 43.
ORDER = 65
BLURB = "Truly God, truly man, one person, two natures unmixed: the Council of Chalcedon's four guard rails, with the errors they shut out."

DIAGRAM = cards(
    "chalcedon-guard-rails", "Who is Jesus? Chalcedon's guard rails",
    "In 451 the Council of Chalcedon set out what the churches had learned from Scripture about Christ: \"one and the same\" Son, truly God "
    "and truly man, \"in two natures, without confusion, without change, without division, without separation\". It does not explain the "
    "mystery; it marks the road with guard rails, each set against a teaching that had gone off it. Catholic, Orthodox and most Protestant "
    "churches confess it.",
    [
        ("The road", None, [
            card("sunrise", "Truly God", "the Word was with God, and the Word was God", "John 1:1",
                 [("Shuts out", "Arius (about 320): the Son was the first and highest creature, not God"),
                  ("Also", "\"in Christ all the fullness of the Deity dwells in bodily form\" (Colossians 2:9)")], tone="a"),
            card("body", "Truly man", "He had to be made like His brothers in every way", "Hebrews 2:17",
                 [("Shuts out", "the Docetists, who said His body only seemed real, and Apollinarius (about 370), who gave Him no human mind"),
                  ("Also", "\"Jesus grew in wisdom and stature\" (Luke 2:52); \"Jesus wept\" (John 11:35)")], tone="a"),
        ]),
        ("The four guard rails", "One person in two natures: \"without confusion, without change\" guard the natures; \"without division, without separation\" guard the one person.", [
            card("link", "Without confusion", "existing in the form of God... taking the form of a servant", "Philippians 2:6-7",
                 [("Shuts out", "Eutyches (about 448): the human nature was swallowed up in the divine, as a drop in the sea")], tone="b"),
            card("link", "Without change", "Jesus Christ is the same yesterday and today and forever.", "Hebrews 13:8",
                 [("Shuts out", "any teaching that God turned into a man, or a man into God: each nature keeps what is its own")], tone="b"),
            card("link", "Without division", "The Word became flesh and made His dwelling among us.", "John 1:14",
                 [("Shuts out", "the teaching charged to Nestorius (about 430): two persons, the Son of God and the man Jesus, joined in one partnership")], tone="c"),
            card("link", "Without separation", "one mediator between God and men, the man Christ Jesus", "1 Timothy 2:5",
                 [("Shuts out", "any parting of the natures, before or after the cross: the one who died is the Lord of glory")], tone="c"),
        ]),
    ],
    legend={"a": "What He is", "b": "The natures: not mixed, not changed", "c": "The person: not divided, not separated"},
    views=[{"title": "The churches that did not accept Chalcedon",
            "text": "The Oriental Orthodox churches (Coptic, Armenian, Ethiopian, Syriac and others) did not accept the council's wording. They confess "
                    "Christ truly God and truly man, one incarnate nature \"of two\", without mixture or change. In the late twentieth century, "
                    "agreed statements between them and the Eastern Orthodox, and with the Catholic Church, judged that both sides hold the same "
                    "faith in different words. The Church of the East, which kept the language of Nestorius's teachers, made a common "
                    "Christological declaration with the Catholic Church in 1994."},
           {"title": "Mary, Mother of God",
            "text": "The Council of Ephesus (431) called Mary Theotokos, \"God-bearer\", because the one she bore is God the Son. The title says "
                    "who Jesus is: one person, not two. Chalcedon repeats it."}],
    refs=["John 1:1-18", "Philippians 2:5-11", "Colossians 1:15-20", "Hebrews 1:1-4", "Hebrews 2:14-18"],
    links=[{"label": "The seven councils", "href": "biblepedia/?cat=diagrams#diagram-seven-councils"},
           {"label": "The Shield of the Trinity", "href": "biblepedia/?cat=diagrams#diagram-shield-of-the-trinity"}],
    articles=["person-of-christ", "christology", "incarnation"],
    first_on=["person-of-christ"],
    members=["mary"],
)

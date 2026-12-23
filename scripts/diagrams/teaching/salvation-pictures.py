# The New Testament's pictures of salvation, each from a different part of life, each naming what sin is and what Christ does.
# Teaching drawings survey item 8: a wider frame than one-picture gospel outlines.
ORDER = 60
BLURB = "Ransom, the law court, a family, a battle, healing, new birth: the New Testament's own pictures of what Christ's death and rising do."

DIAGRAM = cards(
    "salvation-pictures", "Pictures of salvation in the New Testament",
    "The New Testament has no single picture for what Christ has done. It borrows from the slave market, the law court, the temple, the "
    "family, the battlefield and the sickroom, and each picture shows sin in a different light. All of them rest on one fact, which every "
    "Christian church confesses: \"Christ died for our sins according to the Scriptures\" (1 Corinthians 15:3). Read together they give "
    "a fuller view than any one of them alone.",
    [
        ("From the market and the law court", None, [
            card("chain", "Ransom", "to give His life as a ransom for many", "Mark 10:45",
                 [("Sin is", "slavery: \"everyone who sins is a slave to sin\"", "John 8:34"),
                  ("Christ", "pays the price that sets the slave free, \"the precious blood of Christ\" (1 Peter 1:19)")], a="ransom", tone="a"),
            card("coin", "Redemption", "In Him we have redemption through His blood, the forgiveness of our trespasses", "Ephesians 1:7",
                 [("Sin is", "a debt and a bondage, bought back \"not with perishable things such as silver or gold\"", "1 Peter 1:18"),
                  ("Christ", "buys His people back for God")], a="redemption", tone="a"),
            card("scales", "Justification", "since we have been justified through faith, we have peace with God", "Romans 5:1",
                 [("Sin is", "guilt before the Judge"),
                  ("Christ", "\"God made Him who knew no sin to be sin on our behalf, so that in Him we might become the righteousness of God\"", "2 Corinthians 5:21"),
                  ("The verdict", "\"no condemnation for those who are in Christ Jesus\"", "Romans 8:1")], a="justification", tone="a"),
        ]),
        ("From the temple", None, [
            card("altar", "Atoning sacrifice", "He Himself is the atoning sacrifice for our sins", "1 John 2:2",
                 [("Sin is", "an offence against a holy God, which must be dealt with"),
                  ("Christ", "is the offering, \"a lamb without blemish or spot\"", "1 Peter 1:19")], a="propitiation", tone="b"),
            card("water", "Cleansing", "the blood of Jesus His Son cleanses us from all sin", "1 John 1:7",
                 [("Sin is", "defilement that keeps us from God's presence"),
                  ("Christ", "washes: \"you were washed, you were sanctified, you were justified\" (1 Corinthians 6:11)")], tone="b"),
        ]),
        ("From the family", None, [
            card("handshake", "Reconciliation", "God, who reconciled us to Himself through Christ", "2 Corinthians 5:18",
                 [("Sin is", "enmity: \"when we were enemies of God, we were reconciled to Him\"", "Romans 5:10"),
                  ("Christ", "makes peace, so that God is no longer \"counting men's trespasses against them\" (2 Corinthians 5:19)")],
                 a="reconciliation", tone="c"),
            card("family", "Adoption", "that we might receive our adoption as sons", "Galatians 4:5",
                 [("Sin is", "being outside the family, \"strangers and foreigners\"", "Ephesians 2:19"),
                  ("Christ", "brings us in: \"we cry, Abba! Father!\" (Romans 8:15)")], a="adoption", tone="c"),
            card("sunrise", "New birth", "no one can see the kingdom of God unless he is born again", "John 3:3",
                 [("Sin is", "death: \"you were dead in your trespasses and sins\"", "Ephesians 2:1"),
                  ("Christ", "gives life \"through the washing of new birth and renewal by the Holy Spirit\" (Titus 3:5)")], a="regeneration", tone="c"),
        ]),
        ("From the battlefield and the sickroom", None, [
            card("crown", "Victory", "having disarmed the powers and authorities... triumphing over them by the cross", "Colossians 2:15",
                 [("Sin is", "captivity to the devil and the fear of death", "Hebrews 2:15"),
                  ("Christ", "\"by His death He might destroy him who holds the power of death\" (Hebrews 2:14)")], tone="d"),
            card("healing", "Healing", "by His stripes we are healed", "Isaiah 53:5",
                 [("Sin is", "a wound and a sickness"),
                  ("Christ", "\"bore our sins in His body on the tree\"; Peter quotes Isaiah", "1 Peter 2:24")], tone="d"),
            card("link", "Union with Christ", "I have been crucified with Christ, and I no longer live, but Christ lives in me", "Galatians 2:20",
                 [("Sin is", "life cut off from God"),
                  ("Christ", "joins us to Himself: \"united with Him like this in His death... united with Him in His resurrection\"", "Romans 6:5")], tone="d"),
        ]),
    ],
    cols=4,
    legend={"a": "The market and the court", "b": "The temple", "c": "The family", "d": "The battle and the sickroom"},
    views=[{"title": "Which picture comes first?",
            "text": "Every church uses all these pictures, because all are in Scripture. Traditions lean on some more than others. Many Protestant "
                    "teachers put the law court and the sacrifice at the centre; Catholic teaching speaks of Christ's death as a satisfaction and "
                    "a sacrifice that heals and makes holy; Orthodox teaching dwells on victory over death and on union with God. The pictures "
                    "are not rivals: Paul can use three of them in one sentence: \"justified freely by His grace through the redemption that is in "
                    "Christ Jesus\" (Romans 3:24), \"the atoning sacrifice\" (Romans 3:25)."},
           {"title": "Short gospel outlines",
            "text": "Many short outlines of the gospel use one or two of these pictures, most often the law court. They can help a first "
                    "conversation, but no one picture says everything the New Testament says about the cross."}],
    refs=["1 Corinthians 15:3-4", "Romans 3:21-26", "2 Corinthians 5:17-21", "Colossians 1:13-22", "Ephesians 2:1-22"],
    articles=["salvation", "atonement"],
    first_on=[],
    members=["ransom", "redemption", "justification", "propitiation", "reconciliation", "adoption", "regeneration"],
)

# Six prayers of Paul in his letters, each with its thanks and its requests, in the order of the letters.
# Teaching drawings survey item 41.
ORDER = 27
BLURB = "Six prayers of Paul, in Ephesians, Philippians, Colossians and 1 and 2 Thessalonians, each with what he asks for."

DIAGRAM = cards(
    "prayers-of-paul", "The prayers of Paul",
    "Six times in these letters Paul stops to tell his readers what he prays for them. Each card gives the passage, and what he asks. "
    "Read together, they ask for the same kind of thing: knowing God, love that grows, strength within, and a life that is blameless "
    "and brings glory to God.",
    [
        (None, None, [
            card("prayer", "Ephesians 1:15-23", "that the God of our Lord Jesus Christ, the glorious Father, may give you a spirit of wisdom and revelation in your knowledge of Him", "Ephesians 1:17",
                 [("Thanks", "\"I have not stopped giving thanks for you\"", "Ephesians 1:16"),
                  ("Asks", "\"that the eyes of your heart may be enlightened\"", "Ephesians 1:18"),
                  ("To know", "\"the hope of His calling, the riches of His glorious inheritance in the saints\"", "Ephesians 1:18"),
                  ("And", "\"the surpassing greatness of His power to us who believe\"", "Ephesians 1:19")], a="ephesians-epistle-to-the", tone="a"),
            card("prayer", "Ephesians 3:14-21", "I ask that out of the riches of His glory He may strengthen you with power through His Spirit in your inner being", "Ephesians 3:16",
                 [("Asks", "\"so that Christ may dwell in your hearts through faith\"", "Ephesians 3:17"),
                  ("To know", "the \"length and width and height and depth\" (Ephesians 3:18) of the love of Christ"),
                  ("Aim", "\"that you may be filled with all the fullness of God\"", "Ephesians 3:19"),
                  ("Ends", "\"to Him be the glory in the church and in Christ Jesus\"", "Ephesians 3:21")], tone="a"),
            card("prayer", "Philippians 1:9-11", "And this is my prayer: that your love may abound more and more in knowledge and depth of insight", "Philippians 1:9",
                 [("So that", "\"you may be able to test and prove what is best\"", "Philippians 1:10"),
                  ("And", "\"may be pure and blameless for the day of Christ\"", "Philippians 1:10"),
                  ("Fruit", "\"filled with the fruit of righteousness that comes through Jesus Christ\"", "Philippians 1:11")], a="philippians-epistle-to-the", tone="b"),
            card("prayer", "Colossians 1:9-12", "we have not stopped praying for you and asking God to fill you with the knowledge of His will in all spiritual wisdom and understanding", "Colossians 1:9",
                 [("So that", "\"you may walk in a manner worthy of the Lord\"", "Colossians 1:10"),
                  ("Fruit", "\"bearing fruit in every good work, growing in the knowledge of God\"", "Colossians 1:10"),
                  ("Strength", "\"being strengthened with all power according to His glorious might so that you may have full endurance and patience\"", "Colossians 1:11"),
                  ("Thanks", "\"giving thanks to the Father\"", "Colossians 1:12")], a="colossians-epistle-to-the", tone="b"),
            card("prayer", "1 Thessalonians 3:11-13", "may the Lord cause you to increase and overflow with love for one another and for everyone else", "1 Thessalonians 3:12",
                 [("First", "\"May our God and Father Himself, and our Lord Jesus, direct our way to you\"", "1 Thessalonians 3:11"),
                  ("Aim", "\"that He may establish your hearts in blamelessness and holiness before our God and Father\"", "1 Thessalonians 3:13"),
                  ("When", "\"at the coming of our Lord Jesus with all His saints\"", "1 Thessalonians 3:13")], a="thessalonians-first-epistle-to-the", tone="c"),
            card("prayer", "2 Thessalonians 1:11-12", "we always pray for you, that our God will count you worthy of His calling", "2 Thessalonians 1:11",
                 [("And", "\"that He will powerfully fulfill your every good desire and work of faith\"", "2 Thessalonians 1:11"),
                  ("Aim", "\"so that the name of our Lord Jesus will be glorified in you, and you in Him\"", "2 Thessalonians 1:12"),
                  ("By", "\"the grace of our God and of the Lord Jesus Christ\"", "2 Thessalonians 1:12")], tone="c"),
        ]),
    ],
    numbered=True,
    legend={"a": "Ephesians", "b": "Philippians and Colossians", "c": "Thessalonians"},
    views=[{"title": "What the six have in common",
            "text": "None of the six asks that his readers be spared hardship. Each asks for growth in knowing God, in love, in strength, "
                    "or in blamelessness, and four end with God's glory or the day of Christ's coming."}],
    refs=["Ephesians 1:15-23", "Ephesians 3:14-21", "Philippians 1:9-11", "Colossians 1:9-12", "1 Thessalonians 3:11-13", "2 Thessalonians 1:11-12"],
    articles=["prayer", "ephesians-epistle-to-the"],
    first_on=[],
    members=["colossians-epistle-to-the", "philippians-epistle-to-the", "thessalonians-epistles-to-the"],
)

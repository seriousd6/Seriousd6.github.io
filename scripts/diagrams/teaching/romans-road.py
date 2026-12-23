# The "Romans Road", a well-known evangelical outline, set inside the whole argument of Romans so each verse is read in its place.
# Teaching drawings survey item 3; N - theology: the Romans Road only with Romans' full context.
ORDER = 68
BLURB = "The \"Romans Road\" verses, each shown where it stands in Paul's argument, with the parts of Romans the short outline leaves out."

DIAGRAM = cards(
    "romans-road", "The Romans Road, in its place in Romans",
    "The \"Romans Road\" is a short outline of the gospel from Romans, much used by evangelicals for explaining the faith to a friend. "
    "Its verses are true and central, but they sit inside a long argument, and each says more when read in its place. The steps below follow "
    "the usual order of the outline; each card says where the verse stands in the letter. Then come the parts of Romans that the outline "
    "leaves out, which Paul treats as just as much a part of the gospel.",
    [
        ("The steps of the outline", None, [
            card("scales", "All have sinned", "for all have sinned and fall short of the glory of God", "Romans 3:23",
                 [("In its place", "the end of Paul's case that Jew and Gentile alike are under sin (1:18-3:20), and in the very sentence that goes on: \"justified freely by His grace\" (Romans 3:24)")], tone="a"),
            card("coin", "Sin's wages, God's gift", "For the wages of sin is death, but the gift of God is eternal life in Christ Jesus our Lord.", "Romans 6:23",
                 [("In its place", "written to believers (chapter 6): having died with Christ, do not go back to serving sin")], tone="a"),
            card("heart", "Christ died for us", "While we were still sinners, Christ died for us.", "Romans 5:8",
                 [("In its place", "chapter 5: the peace and hope of those already justified by faith")], tone="a"),
            card("mouth", "Confess and believe", "if you confess with your mouth, \"Jesus is Lord,\" and believe in your heart that God raised Him from the dead, you will be saved", "Romans 10:9",
                 [("In its place", "chapters 9-11, on Israel and the nations: the word of faith is near to all")], tone="a"),
            card("prayer", "Call on the Lord", "Everyone who calls on the name of the Lord will be saved.", "Romans 10:13",
                 [("In its place", "Paul quoting Joel, where \"the LORD\" is God's own name (Joel 2:32), and applying it to Jesus")], tone="a"),
            card("sunrise", "No condemnation", "there is now no condemnation for those who are in Christ Jesus", "Romans 8:1",
                 [("In its place", "the opening of chapter 8: life in the Spirit, sonship, and hope for the whole creation")], tone="a"),
        ]),
        ("What the short road leaves out", "Romans gives these as much room as the verses above.", [
            card("book", "The theme", "the gospel... is the power of God for salvation to everyone who believes, first to the Jew, then to the Greek", "Romans 1:16",
                 [("Why it matters", "the gospel is God's power, for one people made of Jews and Gentiles")], tone="b"),
            card("star", "God's plan for Israel and the nations", "O, the depth of the riches of the wisdom and knowledge of God!", "Romans 11:33",
                 [("Chapters", "9-11, ending in praise")], tone="b"),
            card("altar", "A changed life", "offer your bodies as living sacrifices, holy and pleasing to God", "Romans 12:1",
                 [("Chapters", "12-15: worship, love, the state, the weak and the strong")], tone="b"),
            card("family", "One church together", "Accept one another, then, just as Christ accepted you", "Romans 15:7",
                 [("Chapters", "14-16: Jew and Gentile believers welcoming each other, and Paul's greetings")], tone="b"),
        ]),
    ],
    numbered=True,
    legend={"a": "The outline's verses", "b": "The rest of the letter"},
    views=[{"title": "Where the outline comes from",
            "text": "The Romans Road is a teaching device of American evangelical churches from the twentieth century; who first set it out is not "
                    "known. Other short outlines use other verses. Like any outline, it is a door into the letter, not a summary of all of it."}],
    refs=["Romans 1:16-17", "Romans 3:21-26", "Romans 5:1-11", "Romans 8:1-4", "Romans 10:5-13"],
    links=[{"label": "Romans: the shape of the book", "href": "biblepedia/?cat=diagrams#diagram-zoom-romans"},
           {"label": "Pictures of salvation in the New Testament", "href": "biblepedia/?cat=diagrams#diagram-salvation-pictures"}],
    articles=["romans-epistle-to-the"],
    first_on=[],
    members=["salvation", "gospel"],
)

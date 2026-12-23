# Two Protestant frameworks for reading the whole Bible. Teaching drawings survey items 62 and 63 (Larkin-style charts, labelled dispensational).
ORDER = 104
BLURB = "Covenant theology and dispensationalism side by side, with progressive dispensationalism and new covenant theology between them."

DIAGRAM = cards(
    "dispensational-and-covenant", "Covenant and dispensational readings of the Bible",
    "Two Protestant frameworks organise the Bible's story. Covenant theology reads it through two covenants, works and grace, and sees one people of God. "
    "Dispensationalism reads it as a series of periods in which God deals with people in different ways, and keeps Israel and the church distinct. "
    "Each column is in its own words and has equal room. Catholic and Orthodox teaching holds neither as a system.",
    [
        ("Covenant theology", "Reformed, from the sixteenth and seventeenth centuries; Westminster Confession 7.", [
            card("scroll", "A covenant of works", "For just as through the disobedience of the one man the many were made sinners, so also through the obedience of the one man the many will be made righteous.", "Romans 5:19",
                 [("Taught", "God made a covenant of life with Adam, on condition of perfect obedience; Adam broke it (Westminster 7.2)")], tone="a", a="works-covenant-of"),
            card("cross", "A covenant of grace", "I will put enmity between you and the woman, and between your seed and her seed. He will crush your head, and you will strike his heel.", "Genesis 3:15",
                 [("Taught", "after the fall God made a covenant of grace, offered in Christ, administered one way under the law and another under the gospel (Westminster 7.3, 7.5-7.6); covenant theologians read the covenants with Abraham, Moses and David as its administrations")], tone="a", a="covenant"),
            card("family", "One people of God", "if you belong to Christ, then you are Abraham's seed and heirs according to the promise.", "Galatians 3:29",
                 [("Taught", "the church is the one people of God of both testaments")], tone="a"),
        ]),
        ("Dispensationalism", "From the nineteenth century (J. N. Darby); Scofield Reference Bible, 1909; Ryrie, Dispensationalism Today, 1965.", [
            card("sunrise", "Distinct dispensations", "Surely you have heard about the stewardship of God's grace that was given to me for you", "Ephesians 3:2",
                 [("Taught", "history is divided into periods in which God tests people by different terms; the Scofield Bible names seven"),
                  ("Word", "the older English word for stewardship is dispensation")], tone="b", a="dispensation"),
            card("star", "Israel and the church", "A hardening in part has come to Israel, until the full number of the Gentiles has come in.", "Romans 11:25",
                 [("Taught", "God has kept promises for Israel as a nation, separate from the church")], tone="b", a="israel"),
            card("key", "The sine qua non", "I ask then, did God reject His people? Certainly not!", "Romans 11:1",
                 [("Ryrie", "named three marks: Israel and the church distinct, a consistently literal reading, and God's glory as the aim of history")], tone="b"),
        ]),
        ("Two middle positions", "Brief; each moves toward the other.", [
            card("link", "Progressive dispensationalism", "Behold, the days are coming, declares the LORD, when I will make a new covenant with the house of Israel and with the house of Judah.", "Jeremiah 31:31",
                 [("Taught", "since the 1980s: the dispensations are stages in one plan, and Christ already rules as David's heir, with the kingdom still to come")], tone="c", a="new-covenant"),
            card("handshake", "New covenant theology", "By speaking of a new covenant, He has made the first one obsolete", "Hebrews 8:13",
                 [("Taught", "a recent view that stresses Christ's law and the new covenant over the older covenant of works and grace scheme")], tone="c", a="new-covenant"),
        ]),
    ],
    legend={"a": "Covenant theology", "b": "Dispensationalism", "c": "Middle positions"},
    views=[{"title": "Other churches",
            "text": "Catholic and Orthodox teaching holds neither framework as a system. They read the Bible through the Church's tradition and the rule of faith, "
                    "and speak of one covenant history fulfilled in Christ. Both frameworks here belong to Protestant churches."},
           {"title": "The charts and the end times",
            "text": "Clarence Larkin's charts (Dispensational Truth, 1918) are the classic drawing of the dispensational scheme. "
                    "The two frameworks also lead to different readings of the thousand years of Revelation 20; see the drawing of the millennium views."}],
    links=[{"label": "The millennium: views side by side", "href": "biblepedia/?cat=diagrams#diagram-millennium-views"}],
    refs=["Romans 5:12-21", "Genesis 3:15", "Ephesians 3:2", "Romans 11:1-32", "Jeremiah 31:31-34", "Galatians 3:7-29", "Hebrews 8:6-13"],
    articles=["dispensation", "covenant"],
    first_on=[],
    members=["new-covenant", "millennium", "works-covenant-of"],
    cols=2,
)

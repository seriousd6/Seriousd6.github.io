# The five points of the Synod of Dort (1619) beside the five articles of the Remonstrance (1610), point by point, each in its
# own document's terms. Teaching drawings survey item 7, framed as N - theology asked (2026-12-22).
ORDER = 64
BLURB = "Calvinist and Arminian, point by point: the five articles of the Remonstrance (1610) beside the Synod of Dort's answer (1619), each in its own terms."

DIAGRAM = cards(
    "dort-and-remonstrance", "Dort and the Remonstrance: five points side by side",
    "In 1610 followers of the Dutch teacher Jacobus Arminius set out five articles, the Remonstrance. In 1619 the Synod of Dort answered them "
    "point by point; its answer is remembered in English by the letters TULIP. Each row below sets one Remonstrant article beside Dort's "
    "answer, each in its own document's terms, with a verse each side leans on. Both sides held that salvation is by grace alone and that "
    "fallen man can do no saving good without it. Christians who hold either view are found in many churches today.",
    [
        ("1. Election", None, [
            card("scroll", "Remonstrance: election foreseen", "For those God foreknew, He also predestined", "Romans 8:29",
                 [("Article 1", "God chose in Christ those He foresaw would believe and persevere by His grace")], tone="a"),
            card("scroll", "Dort: unconditional election", "He chose us in Him before the foundation of the world", "Ephesians 1:4",
                 [("Head 1", "God chose some out of His mercy alone, not because He foresaw their faith; faith is the fruit of election"),
                  ("Also", "\"it does not depend on man's desire or effort, but on God's mercy\" (Romans 9:16)")], tone="b"),
        ]),
        ("2. For whom Christ died", None, [
            card("cross", "Remonstrance: for all", "who gave Himself as a ransom for all", "1 Timothy 2:6",
                 [("Article 2", "Christ died for every person, obtaining forgiveness for all, though only believers receive it")], tone="a"),
            card("cross", "Dort: definite redemption", "The good shepherd lays down His life for the sheep.", "John 10:11",
                 [("Head 2", "Christ's death is enough for the whole world, and God willed it to save surely all the elect and them only")], tone="b"),
        ]),
        ("3. Fallen man", "Here the two sides agree.", [
            card("dot", "Remonstrance: no good without grace", "apart from Me you can do nothing", "John 15:5",
                 [("Article 3", "fallen man cannot think, will or do anything truly good of himself, unless born again by God in Christ through the Spirit")], tone="a"),
            card("dot", "Dort: total depravity", "No one can come to Me unless the Father who sent Me draws him", "John 6:44",
                 [("Heads 3-4", "all are conceived in sin, unable to turn to God or to do saving good, unless the Spirit regenerates them")], tone="b"),
        ]),
        ("4. Grace", None, [
            card("dove", "Remonstrance: grace can be resisted", "You always resist the Holy Spirit", "Acts 7:51",
                 [("Article 4", "all good in us is from grace, from first to last, but grace does not work in a way that cannot be resisted")], tone="a"),
            card("dove", "Dort: grace that will not fail", "Everyone the Father gives Me will come to Me", "John 6:37",
                 [("Heads 3-4", "God's call of the elect works so powerfully that it surely brings them to faith; it does not force the will but renews it")], tone="b"),
        ]),
        ("5. Holding on", None, [
            card("hand", "Remonstrance: question left open", "So the one who thinks he is standing firm should be careful not to fall.", "1 Corinthians 10:12",
                 [("Article 5", "believers are kept by Christ's power in every trial; whether they can fall away must be studied from Scripture before it is taught with certainty")], tone="a"),
            card("hand", "Dort: perseverance of the saints", "they will never perish. No one can snatch them out of My hand.", "John 10:28",
                 [("Head 5", "God keeps those He has called, so that they persevere in faith to the end, though they may fall into grievous sin for a time")], tone="b"),
        ]),
    ],
    cols=2,
    legend={"a": "The Remonstrance (Arminian), 1610", "b": "The Synod of Dort (Reformed), 1619"},
    views=[{"title": "Later Arminians",
            "text": "Many later Arminians, John Wesley among them, settled the fifth question: they taught that a true believer can fall away. "
                    "The verse most argued over is Hebrews 6:4-6; Dort's side reads it of those who never truly believed, and Arminians of a real "
                    "loss of faith."},
           {"title": "Other churches",
            "text": "Lutherans hold neither system: they confess God's election of His people to salvation but no election to damnation "
                    "(Formula of Concord, article 11). Catholic and Orthodox teaching holds neither set as such: the Council of Trent rejects the "
                    "claim that anyone can know without a special revelation that he is predestined (session 6, canons 15-17), and the Confession of "
                    "Dositheus teaches that God predestined those He foresaw would use their free will well (decree 3)."}],
    refs=["Romans 8:28-39", "Romans 9", "Ephesians 1:3-14", "John 6:35-45", "John 10:25-30", "Hebrews 6:4-12"],
    articles=["election", "predestination"],
    first_on=[],
    members=["grace"],
)

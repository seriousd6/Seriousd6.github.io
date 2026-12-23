# Faith, works and James: the common ground, then Paul and James, then three readings in equal columns.
# Teaching drawings survey item 11, framed as N - theology asked (2026-12-22).
ORDER = 100
BLURB = "Paul says faith apart from works; James says not by faith alone. What every church holds, then the Reformation catechisms, the Catholic Church and the Orthodox Church each in its own words."

DIAGRAM = cards(
    "faith-works-and-james", "Faith, works and James",
    "Paul and James seem to pull in two directions. Every historic church holds that saving faith is never alone: it shows itself in works, as James says. "
    "Where the churches differ is in how to put the two together and in the words used. \"Faith alone\" is the wording of the Reformation catechisms; the "
    "Catholic Church rejects it in that sense, and the Orthodox Church speaks of faith and works together. Each column below is in its own tradition's terms.",
    [
        ("What every church holds", None, [
            card("body", "Faith without deeds is dead", "As the body without the spirit is dead, so faith without deeds is dead.", "James 2:26",
                 [("Made for good works", "\"created in Christ Jesus to do good works\"", "Ephesians 2:10"),
                  ("Not by earning", "\"not by works, so that no one can boast\"", "Ephesians 2:9")], tone="plain", a="works-good"),
        ]),
        ("The two texts", "Both are in the Bible; each church reads them together.", [
            card("scroll", "Paul: apart from works of the law", "For we maintain that a man is justified by faith apart from works of the law.", "Romans 3:28",
                 [("Abraham", "\"Abraham believed God, and it was credited to him as righteousness\"", "Romans 4:3"),
                  ("Gift", "\"it is by grace you have been saved through faith\"", "Ephesians 2:8")], tone="d", a="romans-epistle-to-the"),
            card("hand", "James: not by faith alone", "a man is justified by his deeds and not by faith alone", "James 2:24",
                 [("Abraham", "\"his faith was working with his actions, and his faith was perfected by what he did\"", "James 2:22"),
                  ("Rahab", "justified \"by her actions when she welcomed the spies\"", "James 2:25")], tone="d", a="james-epistle-of"),
        ]),
        ("Three readings", "Equal columns, each in its own words.", [
            card("book", "Faith alone, never alone", "to the one who does not work, but believes in Him who justifies the wicked, his faith is credited as righteousness", "Romans 4:5",
                 [("Taught in", "the Reformation catechisms and confessions: Heidelberg Catechism Q60-64; Augsburg Confession 4, 6 and 20"),
                  ("In brief", "we are righteous before God by faith alone, and the faith that justifies is never alone: good works follow as its fruit"),
                  ("James", "shows what true faith looks like, and how it is proved before others"),
                  ("Note", "\"faith alone, never alone\" is a common Protestant summary; compare Westminster Confession 11.2")], tone="b", a="faith"),
            card("heart", "Faith working through love", "All that matters is faith, expressed through love.", "Galatians 5:6",
                 [("Taught in", "the Catholic Church; Council of Trent, session 6, chapters 7-8 and 10; canon 9 rejects faith alone in that sense"),
                  ("In brief", "faith is the beginning, and justification grows as faith works through love"),
                  ("James", "shows that justification is increased by good works done in grace")], tone="a", a="justification"),
            card("handshake", "Faith and works together", "his faith was working with his actions", "James 2:22",
                 [("Taught in", "the Orthodox Church; Confession of Dositheus, decree 13"),
                  ("In brief", "faith and works act together, by grace, in one life of love and growth toward God"),
                  ("James", "is read with Paul as a single teaching, not as a quarrel")], tone="c", a="sanctification"),
        ]),
    ],
    legend={"plain": "Common ground", "d": "The texts", "b": "Protestant teaching", "a": "Catholic teaching", "c": "Orthodox teaching"},
    views=[{"title": "Why the wording matters",
            "text": "The Reformation catechisms say faith alone to deny that any work of ours earns forgiveness. The Council of Trent rejected faith alone where it means "
                    "that nothing else is required to cooperate in obtaining justification (session 6, canon 9). Protestant teaching answers that it never meant faith "
                    "without works: the faith that justifies is never alone. Catholic teaching replies that good works done in grace truly increase justification (session 6, chapter 10 and canon 24), "
                    "which James 2:24 is read to teach. Both sides cite Galatians 5:6 and James 2:26. "
                    "For justification itself, see the linked drawing."}],
    refs=["Romans 3:28", "Romans 4:1-5", "Ephesians 2:8-10", "James 2:14-26", "Galatians 5:6"],
    links=[{"label": "Justification: three traditions side by side", "href": "biblepedia/?cat=diagrams#diagram-justification-views"}],
    articles=["james-epistle-of", "faith", "justification"],
    first_on=[],
    members=["works-good", "grace", "sanctification"],
)

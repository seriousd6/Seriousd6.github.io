# What happens between death and the resurrection. Teaching drawings survey items 52-53, framed as N - theology asked (2026-12-22).
ORDER = 92
BLURB = "What the historic churches share about death and the resurrection, then the Catholic, Orthodox and Protestant teaching on the time between, and views held outside them."

DIAGRAM = cards(
    "after-death-views", "After death: what the churches teach",
    "All the historic churches teach that the soul lives on after death, that every person will be judged, and that the body will be raised. "
    "They differ on what happens in between. The three middle cards give each tradition's teaching in its own terms and with equal "
    "room. The last card is different: soul sleep and conditional immortality are taught by some groups, but not by the historic "
    "churches' confessions, so it is shown apart and not as an equal option.",
    [
        ("What the historic churches share", None, [
            card("tomb", "The soul lives on; the body will rise", "all who are in their graves will hear His voice", "John 5:28",
                 [("Protestant", "Westminster Confession 32.1: at death the soul does not die or sleep but returns to God, and the body is raised at the last day"),
                  ("Catholic", "Benedict XII, Benedictus Deus (1336): souls live on after death and meet God before the resurrection, and the body is raised at the last day"),
                  ("Orthodox", "the soul lives on after death and awaits the resurrection of the body and the judgment")], tone="plain", a="resurrection-of-the-dead"),
        ]),
        ("The time between: three teachings", "Each in its own words, given equal room.", [
            card("fire", "Purgatory", "He himself will be saved, but only as if through the flames", "1 Corinthians 3:15",
                 [("Taught in", "Catholic teaching: Catechism of the Catholic Church 1030-1032"),
                  ("In brief", "those who die in God's grace but are not fully cleansed are made holy after death before they enter heaven; the living can pray for them"),
                  ("Reading", "1 Corinthians 3:13-15 is one of the passages cited")], tone="a", a="judgment-the-final"),
            card("prayer", "Prayer for the dead, no purgatory", "the souls of those who had been slain for the word of God", "Revelation 6:9",
                 [("Taught in", "Orthodox teaching; Confession of Dositheus, decree 18"),
                  ("In brief", "the departed are alive in Christ; the Church prays for them at every liturgy and hopes in God's mercy"),
                  ("Not taught", "purgatory as a place of purifying fire or of satisfaction for temporal punishment")], tone="c", a="hades"),
            card("door", "With Christ, or apart from Him", "today you will be with Me in Paradise", "Luke 23:43",
                 [("Taught in", "Protestant teaching, for example Westminster Confession 32.1"),
                  ("In brief", "the souls of believers go at once to be with Christ; the souls of the lost go to hell, kept for the judgment of the last day"),
                  ("Verses", "\"I desire to depart and be with Christ\" (Philippians 1:23); \"at home with the Lord\" (2 Corinthians 5:8)")], tone="b", a="paradise"),
        ]),
        ("Held outside the historic churches", "Not an equal option; the confessions of the historic churches teach otherwise.", [
            card("tomb", "Soul sleep; conditional immortality", "fear the One who can destroy both soul and body in hell", "Matthew 10:28",
                 [("Soul sleep", "the dead are unaware until the resurrection; held by some Adventist and other groups"),
                  ("Conditional immortality", "only the saved live forever; the lost cease to exist; held by some Adventist and some Protestant writers"),
                  ("The historic churches", "teach that the soul lives on and that the lost do not cease to be; they read the verses on those who \"sleep\" (1 Thessalonians 4:13) as a word for death")],
                 tone="e", a="immortality"),
        ]),
    ],
    legend={"plain": "Common ground", "a": "Catholic teaching", "b": "Protestant teaching", "c": "Orthodox teaching",
            "e": "Held outside the historic churches, not an equal option"},
    views=[{"title": "Reading 1 Corinthians 3:13-15",
            "text": "Paul writes of a Day when fire tests each builder's work (1 Corinthians 3:13). Catholic teaching sees in it a witness to cleansing "
                    "after death. Protestant churches read it as the Day's testing of each worker's work and reward, not a cleansing of souls. "
                    "Orthodox teaching does not use it to teach purgatory."}],
    refs=["Luke 16:19-31", "Luke 23:39-43", "2 Corinthians 5:1-10", "Philippians 1:21-24", "Revelation 20:11-15"],
    articles=["resurrection-of-the-dead"],
    first_on=[],
    members=["judgment-the-final", "hades", "paradise", "immortality", "death", "hell", "eternal-life"],
)

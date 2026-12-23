# How we got our Bible: a numbered strip, then the three canons side by side. Teaching drawings survey item 65, framed as N - theology asked (2026-12-22).
ORDER = 105
BLURB = "From spoken word to scrolls, codices and printing, then the Protestant, Catholic and Orthodox canons side by side."

DIAGRAM = cards(
    "how-we-got-our-bible", "How we got our Bible",
    "The strip runs in order, from the spoken word to the printed and translated Bible. It gives dated facts only. The last row sets out the three canons "
    "in use today, Protestant, Catholic and Orthodox, side by side. They agree on the Old Testament of the Hebrew Scriptures and on the twenty-seven books of the New Testament, "
    "and differ on the deuterocanonical books, kept in the Greek Old Testament.",
    [
        ("From word to book", None, [
            card("mouth", "1. Spoken and written word", "faith comes by hearing, and hearing by the word of Christ.", "Romans 10:17",
                 [("Also", "\"Moses wrote down all the words of the LORD\"", "Exodus 24:4")], tone="plain"),
            card("scroll", "2. Scrolls", "When you come, bring the cloak that I left with Carpus at Troas, and my scrolls, especially the parchments.", "2 Timothy 4:13",
                 [("Made of", "papyrus and parchment, rolled and read aloud")], tone="plain", a="scroll"),
            card("book", "3. The Hebrew Scriptures", "Everything must be fulfilled that is written about Me in the Law of Moses, the Prophets, and the Psalms.", "Luke 24:44",
                 [("Known as", "the Law, the Prophets and the Writings")], tone="plain", a="canon-of-the-old-testament"),
            card("scroll", "4. The Septuagint", None, None,
                 [("Date", "begun in Alexandria in the third century BC"),
                  ("What", "the Hebrew Scriptures in Greek, the Bible of many early Christians")], tone="plain", a="septuagint"),
            card("scroll", "5. The apostles' letters", "After this letter has been read among you, make sure that it is also read in the church of the Laodiceans", "Colossians 4:16",
                 [("Also", "\"Paul also wrote you with the wisdom God gave him\"", "2 Peter 3:15")], tone="plain"),
            card("book", "6. The codex", None, None,
                 [("Date", "by the second century Christians copied their books as codices, pages bound like a modern book"),
                  ("Examples", "Codex Sinaiticus and Codex Vaticanus, both fourth century")], tone="plain", a="sinaiticus-codex"),
            card("scales", "7. The canon lists", None, None,
                 [("AD 367", "Athanasius's thirty-ninth Festal Letter names the twenty-seven books of the New Testament"),
                  ("Later", "the councils of Hippo (393) and Carthage (397) gave lists of the same books")], tone="plain", a="canon-of-the-new-testament"),
            card("hand", "8. Copying by hand", None, None,
                 [("Method", "for about fourteen centuries every copy was made by a scribe"),
                  ("Example", "Jerome's Latin Vulgate, completed about AD 405, was copied by hand for centuries")], tone="plain", a="scribes"),
            card("tablets", "9. Printing", None, None,
                 [("About 1455", "Johannes Gutenberg printed the Bible in Latin at Mainz, the first major book printed in Europe with movable type")], tone="plain"),
            card("mouth", "10. Translations", "How is it then that each of us hears them in his own native language?", "Acts 2:8",
                 [("Dates", "Luther's German New Testament, 1522; Tyndale's English New Testament, 1526; the King James Version, 1611")], tone="plain"),
        ]),
        ("Three canons", "Equal columns; each church names its own list.", [
            card("book", "Protestant: 66 books", "Women received back their dead, raised to life again.", "Hebrews 11:35",
                 [("Count", "39 Old Testament and 27 New Testament"),
                  ("Basis", "the Hebrew Scriptures as the Old Testament; Westminster Confession 1.3 and the Thirty-nine Articles, article 6, read the deuterocanonical books (the Apocrypha) \"for example of life and instruction of manners\" but not to establish any doctrine"),
                  ("Reads", "the first half from 1 Kings 17 and 2 Kings 4; the second may recall the martyrs of 2 Maccabees 7, read as history, not as Scripture")], tone="b", a="apocrypha"),
            card("book", "Catholic: 73 books", "Others were tortured and refused their release, so that they might gain a better resurrection.", "Hebrews 11:35",
                 [("Count", "46 Old Testament and 27 New Testament"),
                  ("Basis", "Council of Trent, session 4 (1546), names the list, including Tobit, Judith, Wisdom, Sirach, Baruch and 1 and 2 Maccabees"),
                  ("Reads", "the second half as an echo of 2 Maccabees 7")], tone="a", a="deutero-canonical-books"),
            card("book", "Orthodox: a wider list", "that they might gain a better resurrection", "Hebrews 11:35",
                 [("Count", "the Catholic list and more, such as 3 Maccabees, 1 Esdras and Psalm 151; the lists differ a little between Orthodox churches"),
                  ("Basis", "the Synod of Jerusalem (1672) and the Greek Old Testament in the churches' use"),
                  ("Reads", "the second half as an echo of 2 Maccabees 7")], tone="c", a="deutero-canonical-books"),
        ]),
    ],
    legend={"plain": "From word to book", "b": "Protestant", "a": "Catholic", "c": "Orthodox"},
    views=[{"title": "Reading Hebrews 11:35",
            "text": "Hebrews 11 names people of faith from the Hebrew Scriptures, and verse 35 has two halves. "
                    "Catholic and Orthodox teaching hears in the second half an echo of 2 Maccabees 7, a book in their canons. "
                    "Protestant teaching holds that the New Testament can recall a true event from a book without making the book Scripture, as Jude names a saying of Enoch (Jude 14), and keeps the Hebrew list as the Old Testament. "
                    "Catholic and Orthodox teaching does not rest the canon on this verse but on the Church's received use of the books (Trent, session 4)."}],
    refs=["Hebrews 11:35", "Luke 24:44", "2 Peter 3:15-16", "Colossians 4:16"],
    articles=["canon-of-scripture-the", "septuagint", "deutero-canonical-books", "canon-of-the-new-testament"],
    first_on=[],
    members=["apocrypha", "athanasius", "vulgate-the", "papyrus"],
    numbered=True,
)

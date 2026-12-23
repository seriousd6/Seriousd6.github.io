# Plain counts for the Bible: books, writers, languages, chapters and verses, with who added the chapter and verse numbers and when.
# Teaching drawings survey item 65 (a start of "How we got our Bible"); only well-known facts.
ORDER = 81
BLURB = "The Bible in plain numbers: 66 books, about 40 writers, three languages, and the chapter and verse numbers that were added later."

DIAGRAM = cards(
    "bible-in-numbers", "The Bible in numbers",
    "Plain counts that readers often ask about: how many books, how many writers, which languages, and how the chapters and verses came to be numbered. "
    "The numbers are those of a Protestant Bible, and the first group says where Catholic and Orthodox Bibles differ.",
    [
        ("Books", None, [
            card("book", "66 books", None, None,
                 [("Old Testament", "39 books"),
                  ("New Testament", "27 books"),
                  ("In a Protestant Bible", "the number most English Bibles have")], a="bible", tone="a"),
            card("book", "73 books in a Catholic Bible", None, None,
                 [("Old Testament", "46 books, including books not in the Hebrew Bible (the deuterocanonical books)"),
                  ("New Testament", "27 books, as in every Bible")], a="deutero-canonical-books", tone="b"),
            card("book", "Orthodox Bibles", None, None,
                 [("Old Testament", "larger than the Protestant one, and the list differs among the Orthodox churches"),
                  ("New Testament", "27 books")], a="canon-of-the-old-testament", tone="b"),
        ]),
        ("Writers and time", None, [
            card("scroll", "About 40 writers", None, None,
                 [("Why \"about\"", "several books do not name their writer, and scholars count some books as the work of more than one hand"),
                  ("Over", "many centuries: how many, and when each book was written, is argued among scholars"),
                  ("The Bible says", "\"men spoke from God as they were carried along by the Holy Spirit\"", "2 Peter 1:21")], a="scripture", tone="c"),
        ]),
        ("Languages", "Three", [
            card("mouth", "Hebrew", None, None,
                 [("Where", "most of the Old Testament")], a="hebrew-language", tone="d"),
            card("mouth", "Aramaic", None, None,
                 [("Where", "parts of Daniel (from 2:4 to the end of chapter 7) and Ezra (4:8-6:18 and 7:12-26), and one verse in Jeremiah", "Jeremiah 10:11"),
                  ("Marked in the text", "\"the astrologers answered the king in Aramaic\"", "Daniel 2:4"),
                  ("In the Gospels", "Jesus' own words \"Talitha koum\"", "Mark 5:41")], a="aramaic", tone="d"),
            card("mouth", "Greek", None, None,
                 [("Where", "all of the New Testament"),
                  ("Also", "the Septuagint, an early Greek translation of the Old Testament, was read in the first century")], a="septuagint", tone="d"),
        ]),
        ("Chapters and verses", "Added long after the books were written", [
            card("scroll", "Chapters: about 1227", None, None,
                 [("By", "Stephen Langton, a teacher in Paris who later became Archbishop of Canterbury"),
                  ("For", "the Latin Bible; the chapter divisions in use today come from his"),
                  ("Count", "1,189 chapters in a Protestant Bible: 929 in the Old Testament, 260 in the New")], a="chapter", tone="e"),
            card("scroll", "Verses: 1551", None, None,
                 [("By", "Robert Estienne (Stephanus), a Paris printer, in his Greek New Testament of 1551"),
                  ("Later", "he numbered the whole Latin Bible in 1555; the Geneva Bible of 1560 was the first English Bible to print verse numbers throughout"),
                  ("Count", "about 31,000 verses; the exact number differs a little from one text to another")], tone="e"),
            card("scroll", "The longest and the shortest", None, None,
                 [("Longest chapter", "Psalm 119, with 176 verses: \"Blessed are those whose way is blameless\"", "Psalm 119:1"),
                  ("Shortest chapter", "Psalm 117, with 2 verses: \"Praise the LORD, all you nations!\"", "Psalm 117:1"),
                  ("Note", "numbers differ between English and Hebrew texts for some psalms, because of the titles")], a="psalms", tone="e"),
        ]),
    ],
    legend={"a": "Protestant Bibles", "b": "Other canons", "c": "Writers", "d": "Languages", "e": "Numbers added later"},
    views=[{"title": "Different Old Testaments",
            "text": "Protestant churches hold the 39 books that Jews hold, counted differently (24 in the Hebrew Bible, see the Law, the Prophets and the Psalms). Catholic and Orthodox churches also hold other books, "
                    "which Protestants call the Apocrypha and Catholics call deuterocanonical. The churches differ on which books are Scripture; all hold the same 27 books of the New Testament."},
           {"title": "The numbers are not inspired",
            "text": "The chapter and verse numbers are a finding tool added by editors. Readers sometimes find that a chapter break falls in the middle of a thought, and the original books had no chapters or verses."}],
    refs=["Daniel 2:4", "Jeremiah 10:11", "Ezra 4:7", "Mark 5:41", "Psalm 119:1", "Psalm 117:1"],
    links=[{"label": "The Law, the Prophets and the Psalms", "href": "biblepedia/?cat=diagrams#diagram-law-prophets-psalms"}],
    articles=["bible", "canon", "chapter"],
    first_on=["chapter"],
    members=["canon-of-the-old-testament", "deutero-canonical-books", "apocrypha", "aramaic", "septuagint", "vulgate-the", "hebrew-language"],
)

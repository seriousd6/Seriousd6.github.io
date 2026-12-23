# English Bible translations in order from word-for-word to thought-for-thought to paraphrase: when each was made and its aim. Facts only; no ranking of quality.
# Teaching drawings survey item 66.
ORDER = 80
BLURB = "Eight English Bibles from word-for-word to paraphrase, each with when it was made, who made it and what it aims to do, with no ranking of quality."

DIAGRAM = cards(
    "translation-spectrum", "English Bible translations, word for word to paraphrase",
    "Translators must choose between keeping the shape of the original words and saying the same thing in natural English, and translations fall along a line between the two. "
    "The cards run from the closest to the original wording on the left to the freest on the right, with the date, the maker and the aim of each. "
    "The order inside each group is approximate, and it is not a ranking of quality: each approach gives something up to gain something else.",
    [
        ("Word for word", "Keeps the original wording and word order as closely as English allows", [
            card("book", "King James Version (KJV)", None, None,
                 [("Made", "1611, by scholars of the Church of England, at the order of King James I; a revision of the Bishops' Bible"),
                  ("Aim", "an English Bible for public reading, close to the original words"),
                  ("Base", "the Hebrew Masoretic Text; for the New Testament, Greek texts of the Textus Receptus family")], a="versions-authorized", tone="a"),
            card("book", "New American Standard Bible (NASB)", None, None,
                 [("Made", "1971, by the Lockman Foundation; revised 1995 and 2020"),
                  ("Aim", "a strictly literal, word-for-word rendering, taking the American Standard Version (1901) as its starting point"),
                  ("Base", "the Masoretic Text and modern critical Greek editions")], tone="a"),
            card("book", "English Standard Version (ESV)", None, None,
                 [("Made", "2001, by Crossway; revised in 2007, 2011 and 2016"),
                  ("Aim", "\"essentially literal\" translation, from the line of the Revised Standard Version (1952)"),
                  ("Base", "the Masoretic Text and modern critical Greek editions")], tone="a"),
            card("book", "Berean Standard Bible (BSB)", None, None,
                 [("Made", "by the Berean Bible Translation Committee; first released in 2016; in the public domain since 2023"),
                  ("Aim", "a literal translation that is readable in plain English"),
                  ("Note", "the text this site quotes")], tone="a"),
        ]),
        ("In between", "Weighs the original wording against how the English reads", [
            card("book", "New Revised Standard Version (NRSV)", None, None,
                 [("Made", "1989, by a committee under the National Council of Churches; revised as the NRSVue in 2021"),
                  ("Aim", "\"as literal as possible, as free as necessary\"; also used in Catholic and Orthodox editions with the books of their canons"),
                  ("Base", "the Masoretic Text and modern critical Greek editions")], tone="b"),
            card("book", "New International Version (NIV)", None, None,
                 [("Made", "1978 (New Testament 1973), by the Committee on Bible Translation; sponsored by what is now Biblica; revised 1984 and 2011"),
                  ("Aim", "a balance of word-for-word and thought-for-thought, in clear English"),
                  ("Base", "the Masoretic Text and modern critical Greek editions")], tone="b"),
        ]),
        ("Thought for thought and paraphrase", "Puts the sense into everyday English, more freely", [
            card("book", "New Living Translation (NLT)", None, None,
                 [("Made", "1996, by a team for Tyndale House Publishers; second edition 2004; begun as a revision of The Living Bible (1971, a paraphrase by Kenneth Taylor)"),
                  ("Aim", "thought-for-thought translation, \"dynamic equivalence\"")], tone="c"),
            card("book", "The Message", None, None,
                 [("Made", "by Eugene Peterson; New Testament 1993, whole Bible 2002; NavPress"),
                  ("Aim", "a paraphrase in contemporary American speech, made from the Hebrew and Greek, not a word-for-word version")], tone="d"),
        ]),
    ],
    numbered=True,
    legend={"a": "Word for word", "b": "In between", "c": "Thought for thought", "d": "Paraphrase"},
    views=[{"title": "Not a ranking",
            "text": "A closer rendering keeps more of the original's shape and can read stiffly; a freer rendering reads easily and makes more choices for the reader. "
                    "Many Christians read two or more translations side by side, one from each end, for that reason. No place on the line is the \"correct\" one."},
           {"title": "Which text, and which books",
            "text": "The cards differ in the Greek text behind the New Testament: the KJV follows the Textus Receptus family, most later versions follow modern critical editions, and churches and scholars disagree about which is better. "
                    "They also differ in which books they hold: the NRSV, for example, has editions that add the books of the Catholic and Orthodox canons, while the others shown here are Protestant 66-book Bibles."}],
    refs=[],
    articles=["versions-authorized", "version", "bible"],
    first_on=["versions-authorized"],
    members=["vulgate-the", "septuagint", "manuscripts-of-the-new-testament"],
)

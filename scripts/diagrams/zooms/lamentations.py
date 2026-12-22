# Lamentations: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py lamentations
BLURB = "Lamentations' own shape: four alphabet poems and a fifth with twenty-two lines and no letters, the middle poem three times as long."
_LAM_ABC = [("\u05d0", "Aleph"), ("\u05d1", "Beth"), ("\u05d2", "Gimel"), ("\u05d3", "Daleth"), ("\u05d4", "He"), ("\u05d5", "Waw"),
            ("\u05d6", "Zayin"), ("\u05d7", "Heth"), ("\u05d8", "Teth"), ("\u05d9", "Yodh"), ("\u05db", "Kaph"), ("\u05dc", "Lamedh"),
            ("\u05de", "Mem"), ("\u05e0", "Nun"), ("\u05e1", "Samekh"), ("\u05e2", "Ayin"), ("\u05e4", "Pe"), ("\u05e6", "Tsadhe"),
            ("\u05e7", "Qoph"), ("\u05e8", "Resh"), ("\u05e9", "Shin"), ("\u05ea", "Taw")]
def _lam_row(c, label, short, quote, per=1, pe_first=False, tones=None, more=()):
    """One poem: a box for each letter of the Hebrew alphabet, `per` verses to a letter (the first words of each are the phrase)."""
    ch = json.load(open(os.path.join(ROOT, "data", "bible", "BSB", "lamentations.json"), encoding="utf8"))["chapters"][str(c)]
    abc = list(_LAM_ABC)
    if pe_first: abc[15], abc[16] = abc[16], abc[15]
    blocks = []
    for i, (glyph, nm) in enumerate(abc):
        v = i * per + 1
        blocks.append((glyph, f"{c}:{v}", " ".join(ch[str(v)].split()[:2]), (tones or {}).get(nm), nm))
    row = {"label": label, "short": short, "quote": quote, "end": f"{c}:{len(ch)}", "blocks": blocks, "bare": True}
    if pe_first:
        row["brackets"] = [("Pe before Ayin, in the Hebrew", 15, 16, None, None)]
    if more: row["brackets"] = list(more) + row.get("brackets", [])
    return row
ZOOM = zoom("lamentations", "Lamentations", "lamentations-book-of", "major", "Lamentations: the shape of the book",
    "Five poems for fallen Jerusalem. Four are acrostics: each verse (in the third poem, each set of three verses) begins with the next "
    "letter of the Hebrew alphabet, from Aleph to Taw. The fifth keeps the alphabet's twenty-two lines but drops its letters. Each box "
    "is one letter, to scale in verses within its row, and the strip at the foot is the whole book, to scale: the middle poem is three "
    "times as long as the others. In the second, third and fourth poems the Hebrew puts Pe before Ayin, which no English translation "
    "can show. Tap a box to read it; the verses are the Berean Standard Bible's.",
    [_lam_row(1, "First poem", "1", "\"How lonely lies the city\" (1:1): a verse to each letter"),
     _lam_row(2, "Second poem", "2", "\"How the Lord has covered the Daughter of Zion\" (2:1)", pe_first=True),
     _lam_row(3, "Third poem", "3", "\"I am the man who has seen affliction\" (3:1): three verses to each letter", per=3, pe_first=True,
              tones={"Heth": "hope"}, more=[("\"Great is Your faithfulness\"", 7, 7, "3:23", "great is Your faithfulness")]),
     _lam_row(4, "Fourth poem", "4", "\"How the gold has become tarnished\" (4:1)", pe_first=True),
     {"label": "Fifth poem", "short": "5", "quote": "Twenty-two verses, as many as the letters, but no alphabet", "end": "5:22",
      "blocks": [("\"Remember, O LORD, what has happened to us\"", "5:1", "Remember, O LORD"),
                 ("\"Restore us to Yourself, O LORD\"", "5:21", "Restore us to Yourself")]}],
    articles=["lamentations-book-of"], refs=["Lamentations 1:1", "Lamentations 3:22-23", "Lamentations 5:21"])

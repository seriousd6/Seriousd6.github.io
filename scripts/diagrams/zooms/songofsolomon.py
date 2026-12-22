# Song of Songs: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py songofsolomon
BLURB = "The Song of Songs' own shape: a poem of love, three times the plea not to awaken love before its time, and three times the question \"Who is this\"."
ZOOM = zoom("songofsolomon", "Song of Songs", "solomon-song-of", "wisdom", "Song of Songs: the shape of the book",
    "The shape of the Song of Songs, drawn from its own repeated words. It is titled \"Solomon's Song of Songs\" (1:1). "
    "Three times comes the plea \"Do not arouse or awaken love until the time is right\" (2:7; 3:5; 8:4), and each is "
    "addressed to the daughters of Jerusalem, who are named in seven verses in all (first in 1:5). Three times the poem asks \"Who "
    "is this coming up from the wilderness\" (3:6; 8:5) or \"Who is this who shines like the dawn\" (6:10). The poem ends with "
    "\"Come away, my beloved\" (8:14). Boxes are to scale in verses within their row (a box too short for its name is widened), and "
    "the strip at the foot is the whole book, to scale. Tap a box to read it; the phrases are the Berean Standard Bible's. "
    "Jewish readers have long taken the Song as God's love for Israel; most Christian readers since the Fathers read it as Christ "
    "and the church, or Christ and the soul; many also read it as the love of husband and wife, which does not exclude the others. "
    "The drawing shows only how the book is laid out.",
    [{"label": "Longing and praise", "short": "Longing", "quote": "\"Let him kiss me with the kisses of his mouth!\" (1:2)", "end": "2:7",
      "blocks": [("Title", "1:1", "Song of Songs"), ("Longing", "1:2", "kiss me"), ("Dark, yet lovely", "1:5", "dark, yet lovely"),
                 ("Praise", "1:9", "I compare you"), ("The rose", "2:1", "rose of Sharon")],
      "brackets": [("\"Do not arouse or awaken love\"", 4, 4, "2:7", "Do not arouse or awaken love")]},
     {"label": "He comes; she seeks", "short": "Seeks", "quote": "\"Listen! My beloved approaches.\" (2:8)", "end": "3:5",
      "blocks": [("He comes", "2:8", "My beloved approaches"), ("Come away", "2:10", "Come away with me"),
                 ("Mine and his", "2:16", "My beloved is mine"), ("The night search", "3:1", "I sought the one I love")],
      "brackets": [("\"Do not arouse or awaken love\"", 3, 3, "3:5", "Do not arouse or awaken love")]},
     {"label": "Carriage and garden", "short": "Garden", "quote": "\"Who is this coming up from the wilderness\" (3:6)", "end": "5:1",
      "blocks": [("Who is this", "3:6", "Who is this coming up from the wilderness", "accent"), ("Solomon's day", "3:7", "Solomon’s carriage"),
                 ("How beautiful", "4:1", "How beautiful you are, my darling"), ("My bride", "4:8", "Come with me from Lebanon, my bride"),
                 ("A garden", "4:12", "a garden locked up"), ("Come to it", "4:16", "Let my beloved come into his garden"),
                 ("In the garden", "5:1", "I have come to my garden")],
      "brackets": [("\"my bride\"", 3, 6, "4:8 4:9 5:1", "my bride")]},
     {"label": "The door and the search", "short": "Door", "quote": "\"I sleep, but my heart is awake.\" (5:2)", "end": "6:13",
      "blocks": [("The door", "5:2", "my heart is awake"), ("The watchmen", "5:7", "watchmen"), ("Sick with love", "5:8", "sick with love"),
                 ("His beauty", "5:9", "How is your beloved better"), ("Gone down", "6:1", "Where has your beloved gone"),
                 ("Who shines", "6:10", "Who is this who shines like the dawn", "accent"), ("Come back", "6:13", "Come back, come back")],
      "brackets": [("\"I belong to my beloved\"", 4, 4, "6:3", "I belong to my beloved")]},
     {"label": "Belonging", "short": "Belong", "quote": "\"I belong to my beloved, and his desire is for me.\" (7:10)", "end": "8:4",
      "blocks": [("How fair", "7:1", "How beautiful are your sandaled feet"), ("I belong", "7:10", "I belong to my beloved"),
                 ("Not yet", "8:1", "like a brother")],
      "brackets": [("\"Do not arouse or awaken love\"", 2, 2, "8:4", "Do not arouse or awaken love")]},
     {"label": "The seal", "short": "Seal", "quote": "\"Set me as a seal over your heart\" (8:6)", "end": "8:14",
      "blocks": [("Who is this", "8:5", "Who is this coming up from the wilderness", "accent"), ("The seal", "8:6", "seal over your heart", "accent"),
                 ("The vineyard", "8:11", "Solomon had a vineyard")],
      "brackets": [("\"love is as strong as death\"", 1, 1, "8:6", "love is as strong as death"),
                   ("\"Come away, my beloved\"", 2, 2, "8:14", "Come away, my beloved")]}],
    articles=["solomon-song-of"], refs=["Song of Songs 2:7", "Song of Songs 3:6", "Song of Songs 8:6", "Song of Songs 8:14"])

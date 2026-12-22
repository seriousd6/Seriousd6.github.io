# 1 Kings: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 1kings
BLURB = "1 Kings' own shape: Solomon's temple and fall, the kingdom divided, then a run of kings each closed with the same notices, and Elijah set among them."
ZOOM = zoom("1kings", "1 Kings", "kings-the-books-of", "history", "1 Kings: the shape of the book",
    "The shape of 1 Kings, drawn from its own repeated words. The book opens with David's last days and Solomon's reign: the house of the LORD "
    "built (6:1) and filled with \"the glory of the LORD\" (8:11), then Solomon's heart turned away (11:9). At Shechem the kingdom is divided "
    "(12:1-19). From there each king is told in the same notices: in 12 verses \"the rest of the acts\" of a king is sent to a book, and in 11 "
    "of them it is \"the Book of the Chronicles\" of the kings of Israel or of Judah; in 11 verses a king \"rested with his fathers\". Kings of "
    "Israel are said to have done \"evil in the sight of the LORD\" (15:26, 15:34, 16:19, 16:25, 16:30); Asa and Jehoshaphat \"did what was right in the eyes of the LORD\" "
    "(15:11, 22:43). Set among the kings are the stories of Elijah, from \"neither dew nor rain\" (17:1) to the word spoken against Ahab "
    "(21:17-19). Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, "
    "to scale. Dashed boxes are stories set among the notices of the kings. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "David, Solomon's rise", "short": "Solomon", "quote": "\"the way of all the earth\" (2:2); \"appeared to Solomon in a dream\" (3:5)", "end": "4:34",
      "blocks": [("David is old", "1:1", "King David was old"), ("David's charge", "2:1", "charged his son Solomon"),
                 ("The dream", "3:5", "appeared to Solomon in a dream"), ("His officials", "4:1", "King Solomon ruled over Israel")],
      "brackets": []},
     {"label": "The house of the LORD", "short": "Temple", "quote": "\"began to build the house of the LORD\" (6:1)", "end": "9:9",
      "blocks": [("Hiram", "5:1", "Hiram king of Tyre"), ("Built", "6:1", "began to build the house of the LORD"),
                 ("The palace", "7:1", "his entire palace"), ("The glory fills it", "8:1", "Solomon assembled", "accent"),
                 ("The LORD appears again", "9:1", "finished building the house of the LORD")],
      "brackets": [("\"the glory of the LORD filled the house\"", 3, 3, "8:11", "glory of the LORD filled the house of the LORD")]},
     {"label": "Solomon's glory and fall", "short": "Fall", "quote": "\"his heart had turned away from the LORD\" (11:9)", "end": "11:43",
      "blocks": [("Twenty years", "9:10", "twenty years"), ("Sheba", "10:1", "queen of Sheba"),
                 ("Foreign wives", "11:1", "loved many foreign women"), ("Adversaries", "11:14", "raised up against Solomon an adversary"),
                 ("Jeroboam", "11:26", "Jeroboam son of Nebat"), ("Solomon dies", "11:41", "the rest of the acts of Solomon")],
      "brackets": [("\"the rest of the acts of Solomon\"", 5, 5, "11:41", "rest of the acts of Solomon")]},
     {"label": "The kingdom divided", "short": "Division", "quote": "\"Israel has been in rebellion against the house of David\" (12:19)", "end": "14:20",
      "blocks": [("Shechem", "12:1", "Rehoboam went to Shechem", "accent"), ("Two golden calves", "12:28", "two golden calves"),
                 ("The man of God", "13:1", "man of God"), ("Ahijah", "14:1", "Abijah son of Jeroboam became ill")],
      "brackets": [("\"the sin\" of Jeroboam's house", 1, 3, "13:34 14:16", "the sin")]},
     {"label": "Kings of Judah and Israel", "short": "Kings", "quote": "\"the rest of the acts of\" (14:29, 15:7, 15:23, 15:31, 16:5, 16:14, 16:20, 16:27)", "end": "16:34",
      "blocks": [("Rehoboam", "14:21", "Rehoboam son of Solomon reigned in Judah"), ("Abijam", "15:1", "Abijam became king of Judah"),
                 ("Asa", "15:9", "Asa became king of Judah"), ("Nadab", "15:25", "Nadab son of Jeroboam became king of Israel"),
                 ("Baasha", "15:33", "Baasha son of Ahijah became king of all Israel"), ("Elah", "16:8", "Elah son of Baasha became king of Israel"),
                 ("Zimri", "16:15", "Zimri reigned in Tirzah"), ("Omri", "16:23", "Omri became king of Israel"),
                 ("Ahab", "16:29", "Ahab son of Omri became king of Israel")],
      "brackets": [("\"the rest of the acts\"", 0, 7, "14:29 15:7 15:23 15:31 16:5 16:14 16:20 16:27", "the rest of the acts"),
                   ("\"evil in the sight\"", 3, 8, "15:26 15:34 16:19 16:25 16:30", "evil in the sight of the LORD")]},
     {"label": "Elijah and Ahab", "short": "Elijah", "quote": "\"the word of the LORD came to Elijah\" (17:8, 18:1, 21:17)", "end": "22:53",
      "blocks": [("Drought", "17:1", "neither dew nor rain", "story"), ("Widow", "17:17", "the son of the woman", "story"),
                 ("Carmel", "18:1", "word of the LORD came to Elijah", "story"), ("Horeb", "19:1", "Jezebel", "story"),
                 ("Ben-hadad", "20:1", "Ben-hadad king of Aram"), ("Naboth", "21:1", "Naboth the Jezreelite", "story"),
                 ("Micaiah", "22:1", "three years passed"), ("Two kings", "22:41", "Jehoshaphat son of Asa became king of Judah", "near")],
      "brackets": [("\"He is God\"", 2, 2, "18:39", "The LORD, He is God"),
                   ("\"know that I am the LORD\"", 4, 4, "20:13 20:28", "know that I am the LORD")]}],
    articles=["kings-the-books-of"], refs=["1 Kings 8:11", "1 Kings 12:19", "1 Kings 18:39", "1 Kings 21:19"])

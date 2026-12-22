# 2 Kings: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 2kings
BLURB = "2 Kings' own shape: Elijah taken up and Elisha's signs, Israel's kings measured against Jeroboam until Samaria falls, then Judah's kings to Jerusalem's fall."
ZOOM = zoom("2kings", "2 Kings", "kings-the-books-of", "history", "2 Kings: the shape of the book",
    "The shape of 2 Kings, drawn from its own repeated words. The book opens with Elijah taken up to heaven (2:11) and the signs of Elisha, "
    "\"the man of God\". Then each king gets the same notices: in 22 verses \"the rest of the acts\" of a king is sent to \"the Book of the "
    "Chronicles\" of the kings of Israel or Judah, in 14 verses a king \"rested with his fathers\", in 20 verses a king \"did evil in the sight of the LORD\" "
    "and in 7 \"what was right in the eyes of the LORD\". Israel's kings are measured against \"Jeroboam son of Nebat\" (13:2, 13:11, 14:24, 15:9, "
    "15:18, 15:24, 15:28), and the book says why Samaria fell (17:6-7). Judah goes on through Hezekiah, Manasseh and Josiah to Jerusalem's fall "
    "(25:1-21), and ends with Jehoiachin released in Babylon (25:27-30). Boxes are to scale in verses within their row (a box too short for its "
    "name is widened), and the strip at the foot is the whole book, to scale. Dashed boxes are stories set among the notices of the kings. Tap a "
    "box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Elijah's last days", "short": "Elijah", "quote": "\"the LORD took Elijah up to heaven in a whirlwind\" (2:1)", "end": "3:27",
      "blocks": [("Ahaziah", "1:1", "Moab rebelled", "story"), ("Taken up", "2:1", "took Elijah up to heaven", "accent"),
                 ("Moab", "3:1", "Jehoram son of Ahab became king of Israel")],
      "brackets": []},
     {"label": "Elisha, the man of God", "short": "Elisha", "quote": "\"the man of God\" (4:7, 5:14, 6:6, 7:2, 8:7)", "end": "8:29",
      "blocks": [("Signs", "4:1", "sons of the prophets", "story"), ("Naaman", "5:1", "Naaman", "story"),
                 ("Axe head", "6:1", "sons of the prophets", "story"), ("Siege", "6:24", "Ben-hadad king of Aram assembled", "story"),
                 ("Famine", "8:1", "woman whose son he had restored", "story"), ("Hazael", "8:7", "Ben-hadad king of Aram was sick"),
                 ("Judah's kings", "8:16", "Jehoram son of Jehoshaphat succeeded his father", "near")],
      "brackets": [("\"the man of God\"", 0, 5, "4:7 5:14 6:6 7:2 8:7", "man of God")]},
     {"label": "Jehu, Athaliah, Joash", "short": "Jehu", "quote": "\"Jehu is king!\" (9:13)", "end": "12:21",
      "blocks": [("Anointed", "9:1", "Elisha the prophet summoned"), ("Jezebel", "9:30", "Jezebel heard of it"),
                 ("Ahab's sons", "10:1", "Ahab had seventy sons"), ("Baal", "10:18", "Jehu will serve him a lot"),
                 ("Hazael", "10:32", "began to reduce the size of Israel"), ("Athaliah", "11:1", "Athaliah the mother of Ahaziah"),
                 ("Jehoiada", "11:4", "in the seventh year"), ("Joash", "12:1", "Joash became king")],
      "brackets": [("\"Jehu is king!\"", 0, 0, "9:13", "Jehu is king")]},
     {"label": "Israel to its end", "short": "Samaria", "quote": "\"Jeroboam son of Nebat\" (13:2, 13:11, 14:24, 15:9, 15:18, 15:24, 15:28, 17:21)", "end": "17:41",
      "blocks": [("Jehoahaz", "13:1", "Jehoahaz son of Jehu became king"), ("Amaziah", "14:1", "Amaziah son of Joash became king"),
                 ("Jeroboam", "14:23", "Jeroboam son of Jehoash became king of Israel"), ("Azariah", "15:1", "Azariah son of Amaziah became king"),
                 ("Last kings", "15:8", "Zechariah son of Jeroboam became king of Israel"), ("Jotham", "15:32", "Jotham son of Uzziah became king"),
                 ("Ahaz", "16:1", "Ahaz son of Jotham became king of Judah"), ("Hoshea", "17:1", "Hoshea son of Elah became king of Israel"),
                 ("Why it fell", "17:7", "All this happened because", "accent")],
      "brackets": [("\"Jeroboam son of Nebat\"", 0, 8, "13:2 13:11 14:24 15:9 15:18 15:24 15:28 17:21", "Jeroboam son of Nebat")]},
     {"label": "Hezekiah", "short": "Hezekiah", "quote": "\"Hezekiah trusted in the LORD\" (18:5)", "end": "20:21",
      "blocks": [("Hezekiah", "18:1", "Hezekiah son of Ahaz became king of Judah"), ("Sennacherib", "18:13", "Sennacherib king of Assyria attacked"),
                 ("Prayer", "19:1", "tore his clothes"), ("The angel", "19:35", "angel of the LORD went out"),
                 ("Illness", "20:1", "Hezekiah became mortally ill"), ("Babylon", "20:12", "Merodach-baladan")],
      "brackets": [("\"for the sake of My servant David\"", 2, 4, "19:34 20:6", "for the sake of My servant David")]},
     {"label": "Manasseh and Josiah", "short": "Josiah", "quote": "\"did evil in the sight of the LORD\" (21:2, 21:20); \"did what was right in the eyes of the LORD\" (22:2)", "end": "23:30",
      "blocks": [("Manasseh", "21:1", "Manasseh was twelve years old"), ("Amon", "21:19", "Amon was twenty-two years old"),
                 ("Josiah", "22:1", "Josiah was eight years old"), ("The Book", "22:8", "found the Book of the Law", "accent"),
                 ("Covenant", "23:1", "the king summoned all the elders"), ("Reforms", "23:4", "remove from the temple of the LORD"),
                 ("Josiah dies", "23:29", "Pharaoh Neco king of Egypt")],
      "brackets": [("\"evil in the sight\"", 0, 1, "21:2 21:20", "evil in the sight of the LORD"),
                   ("\"what was right\"", 2, 2, "22:2", "what was right in the eyes of the LORD")]},
     {"label": "Judah falls", "short": "Exile", "quote": "\"did evil in the sight of the LORD\" (23:32, 23:37, 24:9, 24:19)", "end": "25:30",
      "blocks": [("Jehoahaz", "23:31", "Jehoahaz was twenty-three years old"), ("Jehoiakim", "23:36", "Jehoiakim was twenty-five years old"),
                 ("Jehoiachin", "24:8", "Jehoiachin was eighteen years old"), ("Zedekiah", "24:18", "Zedekiah was twenty-one years old"),
                 ("Jerusalem falls", "25:1", "ninth year of Zedekiah", "accent"), ("Gedaliah", "25:22", "appointed Gedaliah"),
                 ("Jehoiachin freed", "25:27", "released King Jehoiachin", "hope")],
      "brackets": [("\"evil in the sight\"", 0, 3, "23:32 23:37 24:9 24:19", "evil in the sight of the LORD")]}],
    articles=["kings-the-books-of"], refs=["2 Kings 2:11", "2 Kings 17:7", "2 Kings 23:25", "2 Kings 25:27"])

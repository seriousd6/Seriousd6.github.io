# 1 Chronicles: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py 1chronicles
BLURB = "1 Chronicles' own shape: nine chapters of family lists from Adam, Saul's death, David's kingdom, the ark, and his long preparation of the house of the LORD."
ZOOM = zoom("1chronicles", "1 Chronicles", "chronicles-books-of", "history", "1 Chronicles: the shape of the book",
    "The shape of 1 Chronicles, drawn from its own repeated words. The book opens with nine chapters of family lists, from \"Adam, Seth, Enosh\" (1:1) "
    "through the tribes, each list begun with \"the sons of\" or \"the descendants of\" someone; \"These were the sons of\" is in "
    "11 verses of those chapters (1:31 to 9:44). Then Saul dies (10:1-14), because he \"failed to inquire of the LORD\" (10:14), "
    "and the kingdom is turned over to David, who \"inquired of God\" (14:10, 14:14). The ark is brought up to Jerusalem (chapters 13-16), the LORD "
    "promises David a house (17:10), and after the census (21:1) David names the place of the house of the LORD (22:1). The last seven "
    "chapters are David's preparation for it: the Levites, priests, singers and gatekeepers in \"divisions\" (23:6, 24:1, 26:1) and the plans "
    "he hands to Solomon (28:11). Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the "
    "foot is the whole book, to scale. Paler boxes are lists. Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Family lists from Adam", "short": "Lists", "quote": "\"Adam, Seth, Enosh\" (1:1); \"These were the sons of\" (1:31, 2:1, 3:1, 5:1)", "end": "9:44",
      "blocks": [("Adam", "1:1", "Adam, Seth, Enosh", "near"), ("Israel", "2:1", "These were the sons of Israel", "near"),
                 ("David", "3:1", "These were the sons of David"), ("Judah", "4:1", "descendants of Judah", "near"),
                 ("Reuben", "5:1", "These were the sons of Reuben", "near"), ("Levi", "6:1", "The sons of Levi", "near"),
                 ("Other tribes", "7:1", "The sons of Issachar", "near"), ("Jerusalem", "9:1", "all Israel was recorded in the genealogies", "near")],
      "brackets": [("\"These were the sons of\"", 0, 7, "1:31 2:1 2:18 3:1 4:3 5:1 5:14 7:18 7:19 8:38 9:44", "These were the sons of")]},
     {"label": "Saul falls, David is king", "short": "Kingdom", "quote": "\"failed to inquire of the LORD\" (10:14)", "end": "12:40",
      "blocks": [("Saul dies", "10:1", "Philistines fought against Israel", "accent"),
                 ("Hebron", "11:1", "all Israel came together to David at Hebron"), ("Mighty men", "11:10", "chiefs of David's mighty men"),
                 ("Who came", "12:1", "these were the men who came to David at Ziklag"), ("Armed men", "12:23", "numbers of men armed for battle")],
      "brackets": [("\"failed to inquire of the LORD\"", 0, 0, "10:14", "failed to inquire of the LORD")]},
     {"label": "The ark", "short": "Ark", "quote": "\"His loving devotion endures forever\" (16:34, 16:41)", "end": "16:43",
      "blocks": [("Ark set out", "13:1", "David conferred with all his leaders"), ("Uzzah", "13:9", "Uzzah reached out"),
                 ("Palace, wars", "14:1", "Hiram king of Tyre sent envoys"), ("David inquires", "14:8", "David learned of this"),
                 ("Levites carry it", "15:1", "prepared a place for the ark of God"), ("Brought up", "16:1", "brought the ark of God"),
                 ("The song", "16:7", "song of thanksgiving")],
      "brackets": [("\"David inquired of God\"", 3, 3, "14:10 14:14", "inquired of God"),
                   ("\"His loving devotion endures forever\"", 5, 6, "16:34 16:41", "His loving devotion endures forever")]},
     {"label": "The promise, the wars", "short": "Promise", "quote": "\"the LORD will build a house for you\" (17:10)", "end": "20:8",
      "blocks": [("The promise", "17:1", "house of cedar", "hope"), ("David's prayer", "17:16", "sat before the LORD"),
                 ("Wars", "18:1", "David defeated the Philistines"), ("Ammon", "19:1", "Nahash king of the Ammonites died"),
                 ("Rabbah", "20:1", "besieged it")],
      "brackets": [("\"the LORD will build a house for you\"", 0, 0, "17:10", "the LORD will build a house for you")]},
     {"label": "The census, the place", "short": "Census", "quote": "\"Satan rose up against Israel\" (21:1)", "end": "22:19",
      "blocks": [("The census", "21:1", "Satan rose up against Israel", "accent"), ("The plague", "21:14", "plague upon Israel"),
                 ("Ornan's floor", "21:18", "threshing floor of Ornan"), ("The house", "22:1", "Here shall be the house of the LORD God"),
                 ("To Solomon", "22:6", "instructed him to build a house")],
      "brackets": [("\"Here shall be the house of the LORD God\"", 3, 3, "22:1", "Here shall be the house of the LORD God")]},
     {"label": "Preparing the house", "short": "Preparing", "quote": "\"divisions\" (23:6, 24:1, 26:1, 28:1)", "end": "29:30",
      "blocks": [("Levites", "23:1", "installed his son Solomon as king"), ("Priests", "24:1", "divisions of the descendants of Aaron"),
                 ("Singers", "25:1", "sons of Asaph, Heman, and Jeduthun"), ("Gatekeepers", "26:1", "divisions of the gatekeepers"),
                 ("Officers", "27:1", "list of the Israelites"), ("The plans", "28:1", "David summoned all the leaders of Israel"),
                 ("Gifts", "29:1", "whole assembly"), ("Anointed", "29:22", "designated David's son Solomon as king"),
                 ("David dies", "29:26", "David son of Jesse was king")],
      "brackets": [("\"divisions\"", 1, 5, "24:1 26:1 26:12 26:19 27:1 28:1", "divisions")]}],
    articles=["chronicles-books-of"], refs=["1 Chronicles 10:14", "1 Chronicles 17:10", "1 Chronicles 22:1", "1 Chronicles 28:19"])

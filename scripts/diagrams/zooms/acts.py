# Acts: the book's own shape (a book zoom, level 2 of the book plan). The method: docs/agents/biblepedia-diagrams.md,
# "Book zooms". Check this book alone: python -X utf8 scripts/diagrams/zoom-check.py acts
BLURB = "Acts' own shape: the plan of 1:8, five reports of the word spreading and the churches growing, and an ending in Rome."
ZOOM = zoom("acts", "Acts", "acts-of-the-apostles", "history", "Acts: the shape of the book",
    "The shape of Acts, drawn from its own repeated words. The book names no writer. Jesus says \"you will be My witnesses in Jerusalem, and in all Judea and Samaria, and to the ends of the earth\" (1:8), "
    "and the story goes that way. Five times the narrator stops to report: the word of God spreading (6:7; 12:24; 19:20) and the church or churches growing (9:31; 16:5). "
    "Each of the first five rows runs up to one of those lines, and the sixth ends on the last two verses, Paul in Rome (28:30-31). "
    "Saul's meeting with Jesus on the Damascus road is told three times (9:3-5; 22:6-8; 26:13-15). "
    "In four stretches the narrator says \"we\" (16:10-17; 20:5-15; 21:1-18; 27:1-28:16), beginning with \"we got ready to leave for Macedonia\" (16:10). "
    "Boxes are to scale in verses within their row (a box too short for its name is widened), and the strip at the foot is the whole book, to scale. "
    "Tap a box to read it; the phrases are the Berean Standard Bible's.",
    [{"label": "Jerusalem", "short": "Jerusalem", "quote": "\"the word of God continued to spread\" (6:7)", "end": "6:7",
      "blocks": [("Wait", "1:1", "first book"), ("Pentecost", "2:1", "day of Pentecost", "accent"),
                 ("Peter, John", "3:1", "ninth hour"), ("Shared", "4:32", "one in heart and soul"), ("Jailed", "5:17", "high priest and all his associates")],
      "brackets": [("\"Jerusalem, and in all Judea and Samaria, and to the ends of the earth\"", 0, 0, "1:8", "Judea and Samaria")]},
     {"label": "Stephen to Saul", "short": "Samaria", "quote": "\"the church throughout Judea, Galilee, and Samaria\" (9:31)", "end": "9:31",
      "blocks": [("Stephen", "6:8", "Stephen, who was full of grace"), ("His speech", "7:2", "The God of glory appeared"), ("Stoned", "7:54", "gnashed their teeth"),
                 ("Scattered", "8:1", "persecution broke out"), ("Samaria", "8:5", "city in Samaria"), ("The Ethiopian", "8:26", "desert road"),
                 ("Damascus road", "9:1", "Saul was still breathing", "accent")],
      "brackets": [("\"a light from heaven\"", 6, 6, "9:3", "light from heaven")]},
     {"label": "Peter and the Gentiles", "short": "Gentiles", "quote": "\"the word of God continued to spread and multiply\" (12:24)", "end": "12:24",
      "blocks": [("Peter", "9:32", "Lydda"), ("Cornelius", "10:1", "Cornelius"), ("Jerusalem", "11:1", "Gentiles also had received"),
                 ("Antioch", "11:19", "Antioch"), ("Herod", "12:1", "King Herod")]},
     {"label": "Sent out; the council", "short": "Journey 1", "quote": "\"the churches were strengthened in the faith\" (16:5)", "end": "16:5",
      "blocks": [("Back to Antioch", "12:25", "Barnabas and Saul had fulfilled"), ("Cyprus", "13:4", "sent forth by the Holy Spirit"), ("Pisidian Antioch", "13:14", "Pisidian Antioch"),
                 ("Iconium", "14:1", "Iconium"), ("Lystra", "14:8", "In Lystra"), ("The council", "15:1", "came down from Judea", "accent"),
                 ("Paul and Silas", "15:36", "Paul said to Barnabas")],
      "brackets": [("\"strengthening the churches\" (15:41)", 6, 6, "15:41", "strengthening the churches")]},
     {"label": "Macedonia to Ephesus", "short": "Journey 2", "quote": "\"the word of the Lord powerfully continued to spread and prevail\" (19:20)", "end": "19:20",
      "blocks": [("Asia closed", "16:6", "prevented them"), ("Macedonia", "16:11", "Samothrace"), ("Thessalonica", "17:1", "Thessalonica"), ("Berea", "17:10", "Berea"),
                 ("Athens", "17:16", "Athens"), ("Corinth", "18:1", "Corinth"), ("Ephesus", "19:1", "Ephesus")],
      "brackets": [("The narrator says \"we\"", 0, 0, "16:10", "we got ready")]},
     {"label": "To Rome", "short": "To Rome", "quote": "\"I must see Rome as well\" (19:21); \"Boldly and freely he proclaimed the kingdom of God\" (28:31)", "end": "28:31",
      "blocks": [("On the way", "19:21", "I must see Rome as well"), ("Jerusalem", "21:17", "arrived in Jerusalem"),
                 ("Arrested", "21:27", "seized him"), ("Felix", "24:1", "Tertullus"), ("Festus", "25:1", "Festus"), ("Agrippa", "26:1", "Agrippa"),
                 ("At sea", "27:1", "sail for Italy"), ("Rome", "28:16", "arrived in Rome", "hope")],
      "brackets": [("\"we\" (20:5-15; 21:1-18)", 0, 0, "20:6 21:1", "we sailed"), ("\"we\"", 6, 7, "27:1 28:16", "we ")]}],
    articles=["acts-of-the-apostles"], refs=["Acts 1:8", "Acts 2:1", "Acts 9:3", "Acts 15:6"])

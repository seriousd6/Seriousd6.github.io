"""Book posters: the hand-chosen parts, one entry a book. The build (section 70) adds what it counts itself: the book's
strongest cross-references, the people around person= (shared verses of the book in Nave's lists; drop= leaves out an ambiguous
article, one name shared by several people; no person, no people card), the stats and every word fact. Here: two words that mark the book (Strong's code, the English head, one
line about it), where the book stands in the story (place: a sentence; "quoted words" (Ref) are checked against the BSB),
a short chain of steps (a step with c:v is a reference and becomes a link) and the drawings to open next (diagram ids).
Nothing here repeats the book's zoom, which draws its inside."""

P = {}
def p(book, words, place, story, next=(), person=None, drop=()):
    P[book] = {"words": words, "place": place, "story": story, "next": list(next), "person": person, "drop": list(drop)}

# ── Law ──
p("Genesis", [("H3205", "bear, father", "Hebrew yalad, to bear or father: the book moves on by its family lines (Genesis 5:1; 11:27)."),
              ("H1285", "covenant", "Hebrew berith: God's covenants with Noah and with Abraham (Genesis 9; 15; 17).")],
  "The beginning of the world, and of the family through whom \"all the families of the earth will be blessed\" (Genesis 12:3).",
  ["Creation", "The fall", "The flood", "Abraham", "Isaac and Jacob", "Joseph in Egypt", "Exodus 1:8"],
  ["patriarchs", "lifespans-adam-to-abraham", "table-of-nations", "promise-thread"], person="jacob")
p("Exodus", [("H4908", "tabernacle", "Hebrew mishkan, the dwelling: God coming to live among his people."),
             ("H3318", "bring out", "Hebrew yatsa, to go or bring out: \"I am the LORD your God, who brought you out of the land of Egypt\" (Exodus 20:2).")],
  "From slavery in Egypt to the glory of the LORD filling the tabernacle (Exodus 40:34).",
  ["Jacob's family in Egypt", "Moses", "The plagues", "The sea", "Sinai", "The tabernacle", "Leviticus 1:1"],
  ["ten-plagues", "ten-commandments-numbered", "tabernacle", "tabernacle-walk"], person="moses")
p("Leviticus", [("H2930", "unclean", "Hebrew tame, unclean or defiled: what keeps a person from the holy place."),
                ("H3722", "make atonement", "Hebrew kaphar, to atone: the way back to the holy God.")],
  "Spoken from the tent of meeting (Leviticus 1:1): how a holy God can live among an unclean people.",
  ["The tabernacle", "Offerings", "Priests", "Clean and unclean", "The Day of Atonement", "Be holy", "Hebrews 9:11-12"],
  ["five-offerings", "day-of-atonement-route", "feasts", "high-priest-garments"])
p("Numbers", [("H5265", "set out", "Hebrew nasa, to pull up stakes and set out: the camp on the move."),
              ("H6485", "number", "Hebrew paqad, to count or muster (also to visit or punish): the two censuses (Numbers 1; 26).")],
  "Forty years from Sinai to the plains of Moab, one generation dying in the wilderness (Numbers 14:33-34).",
  ["Sinai", "The first census", "The spies at Kadesh", "Forty years", "The second census", "The plains of Moab", "Deuteronomy 1:1-3"],
  ["camp-of-israel", "twelve-tribes", "levi-and-the-priests"], person="moses")
p("Deuteronomy", [("H3423", "possess", "Hebrew yarash, to take possession: the land is ahead, across the Jordan."),
                  ("H8104", "keep", "Hebrew shamar, to keep or guard: the covenant's call to obey.")],
  "Moses' last words to Israel, on the plains of Moab before the crossing (Deuteronomy 1:1-5).",
  ["The wilderness", "Moses' sermons", "The covenant renewed", "Moses dies", "Joshua 1:1-2", "Matthew 4:4"],
  ["ten-commandments-numbered", "three-temptations", "covenants"])
# ── History ──
p("Joshua", [("H5159", "inheritance", "Hebrew nachalah: each tribe's share of the land."),
             ("H1366", "border", "Hebrew gebul, border or territory: the land marked out tribe by tribe.")],
  "Israel crosses the Jordan and receives the land promised to Abraham (Joshua 21:43-45).",
  ["Moses dies", "The Jordan crossed", "Jericho", "The land taken", "The land shared out", "Joshua 24:15", "Judges 2:8-10"],
  ["twelve-tribes", "covenants"])
p("Judges", [("H8199", "judge", "Hebrew shaphat, to judge or rule: the leaders God raised up to rescue Israel."),
             ("H3898", "fight", "Hebrew lacham, to fight: a book of wars against the peoples around.")],
  "After Joshua's generation died, Israel turned from the LORD again and again, and he raised up judges to save them (Judges 2:10-19).",
  ["Joshua dies", "The cycle", "Deborah", "Gideon", "Samson", "No king in Israel", "Ruth 1:1"],
  ["judges"])
p("Ruth", [("H1350", "redeem", "Hebrew ga'al, the kinsman who buys back."),
           ("H2617", "loving devotion", "Hebrew chesed, used of Ruth's kindness and of the LORD's (Ruth 1:8; 2:20; 3:10).")],
  "Set \"in the days when the judges ruled\" (Ruth 1:1), it ends with a family line (Ruth 4:17-22).",
  ["Judges", "Boaz and Ruth", "Obed", "Jesse", "David", "Matthew 1:5"],
  ["judges", "house-of-david"], person="boaz")
p("1 Samuel", [("H4886", "anoint", "Hebrew mashach, to anoint: the word behind \"messiah\". Samuel anoints Saul, then David."),
               ("H727", "ark", "Hebrew aron: the ark of the covenant, taken by the Philistines and sent back (1 Samuel 4-6).")],
  "From the last judge to the first kings: Samuel anoints Saul, then David (1 Samuel 10:1; 16:13).",
  ["Judges", "Hannah and Samuel", "The ark taken", "Saul made king", "David anointed", "Saul dies", "2 Samuel 1:1"],
  ["house-of-saul", "house-of-david"], person="david")
p("2 Samuel", [("H1004", "house", "Hebrew bayith, house: David would build the LORD a house, and the LORD promised David a house (2 Samuel 7:5-16)."),
               ("H5650", "servant", "Hebrew ebed: \"your servant\", David's word for himself before the LORD (2 Samuel 7:18-29).")],
  "David's reign, and the LORD's promise that David's house and throne will last forever (2 Samuel 7:16).",
  ["Saul dies", "David king at Hebron", "Jerusalem", "The promise to David", "Bathsheba", "Absalom", "1 Kings 1:1"],
  ["house-of-david", "covenants"], person="david", drop=['tamar'])
p("1 Kings", [("H1129", "build", "Hebrew banah, to build: Solomon's temple and palace (1 Kings 6-7)."),
              ("H5030", "prophet", "Hebrew navi: Nathan, Ahijah, Elijah, Micaiah and others speak to the kings.")],
  "From Solomon's temple to a kingdom torn in two (1 Kings 11:29-36) and Elijah's stand against Baal (1 Kings 18).",
  ["David dies", "Solomon", "The temple", "The kingdom divides", "Ahab", "Elijah", "2 Kings 1:1"],
  ["solomons-temple", "kings-and-prophets", "house-of-omri", "elijah-and-elisha"], person="solomon")
p("2 Kings", [("H4427", "reign", "Hebrew malak, to reign: king after king, each weighed by what he did in the LORD's eyes."),
              ("H5612", "book", "Hebrew sepher, book or letter: the book of the law found under Josiah (2 Kings 22:8).")],
  "Elisha, then the fall of Israel to Assyria (2 Kings 17:6) and of Judah to Babylon (2 Kings 25:8-11).",
  ["Elijah taken up", "Elisha", "Samaria falls", "Hezekiah", "Josiah", "Jerusalem falls", "Ezra 1:1"],
  ["elijah-and-elisha", "kings-and-prophets", "exile", "prophets-and-empires"], person="elisha")
p("1 Chronicles", [("H3205", "father", "Hebrew yalad, to father: nine chapters of family lines open the book."),
                   ("H4256", "division", "Hebrew machaloqeth: the courses of priests, Levites and singers set by David (1 Chronicles 23-27).")],
  "Israel's story retold from Adam to David, for the people home from exile (1 Chronicles 9:1-2).",
  ["Adam", "The family lines", "David", "The ark to Jerusalem", "Plans for the temple", "2 Chronicles 1:1"],
  ["priestly-courses", "house-of-david", "levi-and-the-priests"])
p("2 Chronicles", [("H1875", "seek", "Hebrew darash, to seek: \"if My people ... seek My face\" (2 Chronicles 7:14)."),
                   ("H2388", "strengthen", "Hebrew chazaq, to be strong or repair: kings who took courage and repaired the temple.")],
  "Solomon to the exile, ending with Cyrus' decree to rebuild (2 Chronicles 36:22-23).",
  ["David", "Solomon's temple", "Judah's kings", "Hezekiah", "Josiah", "Exile", "Ezra 1:1-3"],
  ["solomons-temple", "kings-and-prophets", "exile"])
p("Ezra", [("H1124", "build (Aramaic)", "Aramaic bena, to build: the temple rebuilt, in the letters Ezra quotes in Aramaic (Ezra 4:8-6:18)."),
           ("H8451", "law", "Hebrew torah: Ezra \"had set his heart to study the Law of the LORD\" (Ezra 7:10).")],
  "Exiles come home from Babylon to rebuild the temple (Ezra 1:1-3), and Ezra comes to teach the law (Ezra 7:10).",
  ["Exile", "Cyrus' decree", "The temple rebuilt", "Ezra comes", "Nehemiah 1:1"],
  ["exile", "nehemiahs-gates", "between-the-testaments"])
p("Nehemiah", [("H2346", "wall", "Hebrew chomah: Jerusalem's wall, rebuilt in fifty-two days (Nehemiah 6:15)."),
               ("H8179", "gate", "Hebrew sha'ar: the gates repaired one by one (Nehemiah 3).")],
  "Nehemiah rebuilds Jerusalem's walls (Nehemiah 6:15), Ezra reads the law, and the people renew the covenant (Nehemiah 8-10).",
  ["Ezra", "The walls rebuilt", "The law read", "The covenant renewed", "Malachi"],
  ["nehemiahs-gates", "jerusalem-growing", "between-the-testaments"], person="nehemiah", drop=['meshullam', 'eliashib', 'jeshua', 'shemaiah', 'bani', 'hezekiah', 'hanan', 'maaseiah'])
p("Esther", [("H1881", "edict", "Hebrew dath, decree or law: one edict to destroy the Jews, a second to let them defend themselves."),
             ("H4960", "feast", "Hebrew mishteh: the book turns on its banquets, from Xerxes' to Purim.")],
  "In Persia, a Jewish queen and her cousin save their people from Haman's plot (Esther 4:14); God is not named in the Hebrew book (the Greek additions, in Catholic and Orthodox Bibles, name him).",
  ["Exile", "Xerxes' feast", "Esther made queen", "Haman's edict", "The reversal", "Purim"],
  ["exile", "prophets-and-empires"], person="esther")
# ── Poetry and wisdom ──
p("Job", [("H433", "God (Eloah)", "Hebrew Eloah, a name for God used far more in Job than anywhere else."),
          ("H6030", "answer", "Hebrew anah: speech after speech answers, until the LORD answers (Job 38:1).")],
  "A righteous man suffers; his friends' answers fail, and the LORD answers out of the whirlwind (Job 38:1).",
  ["The heavenly court", "Job's losses", "The friends speak", "Elihu", "The LORD speaks", "Job restored", "James 5:11"],
  ["wisdom-and-folly", "attributes-of-god"], person="job")
p("Psalms", [("H2617", "loving devotion", "Hebrew chesed, the LORD's steadfast covenant love: \"His loving devotion endures forever\" (Psalm 136:1)."),
             ("H1984", "praise", "Hebrew halal, to praise: the root of \"hallelujah\".")],
  "Israel's songbook, gathered over centuries, from a prayer of Moses (Psalm 90) to songs after the exile (Psalm 137).",
  ["Moses", "David", "The temple singers", "Exile", "Return", "Luke 24:44"],
  ["five-books-of-psalms", "kinds-of-psalms", "psalm-23", "psalm-119", "alphabet-acrostics"])
p("Proverbs", [("H3684", "fool", "Hebrew kesil: the fool, wisdom's opposite, who will not learn."),
               ("H2451", "wisdom", "Hebrew chokmah: skill for living, which begins with the fear of the LORD (Proverbs 9:10).")],
  "Wisdom for daily life, gathered mostly under Solomon (Proverbs 1:1; 25:1).",
  ["Solomon", "Hezekiah's men copy", "Agur and Lemuel", "1 Corinthians 1:24", "James 1:5"],
  ["wisdom-and-folly", "two-ways"])
p("Ecclesiastes", [("H1892", "futility", "Hebrew hevel, breath or vapour: \"Futility of futilities\" (Ecclesiastes 1:2)."),
                   ("H8121", "sun", "Hebrew shemesh: life weighed \"under the sun\" (Ecclesiastes 1:3).")],
  "The Teacher weighs life under the sun, and ends: fear God and keep his commandments (Ecclesiastes 12:13).",
  ["Solomon's wisdom", "Everything is breath", "Enjoy God's gifts", "Fear God", "Romans 8:20"],
  ["wisdom-and-folly"])
p("Song of Songs", [("H1730", "beloved", "Hebrew dod: \"my beloved\", the bride's word for the groom."),
                    ("H160", "love", "Hebrew ahavah: \"love is as strong as death\" (Song of Songs 8:6).")],
  "A love song between a bride and her beloved; many Christians have also read in it Christ and the church (compare Ephesians 5:31-32), as Jewish readers have read in it God and Israel.",
  ["Solomon", "The bride", "Her beloved", "The wedding", "Ephesians 5:31-32", "Revelation 19:7"],
  ["pictures-of-the-church", "wisdom-and-folly"])
# ── Prophets ──
p("Isaiah", [("H6918", "holy", "Hebrew qadosh: \"the Holy One of Israel\", Isaiah's name for God (Isaiah 6:3)."),
             ("H3444", "salvation", "Hebrew yeshuah: Isaiah's own name means \"the LORD saves\".")],
  "A prophet in Jerusalem under four kings of Judah (Isaiah 1:1), who sees beyond Babylon to the Servant and a new creation.",
  ["Uzziah to Hezekiah", "Assyria", "Babylon foretold", "Isaiah 53:5", "New heavens and earth", "Luke 4:17-21"],
  ["kings-and-prophets", "prophets-and-empires", "christ-in-every-book"], person="isaiah", drop=['ephraim', 'ariel'])
p("Jeremiah", [("H7725", "turn back", "Hebrew shuv, to turn or return: the call to repent, and the promise to bring the exiles home."),
               ("H5002", "declares", "Hebrew ne'um: \"declares the LORD\", which marks the prophet's words as God's.")],
  "A prophet through Judah's last forty years and the fall of Jerusalem (Jeremiah 1:1-3), who promises a new covenant (Jeremiah 31:31).",
  ["Josiah", "Babylon rises", "Jerusalem falls", "Exile", "Jeremiah 31:31", "Hebrews 8:8"],
  ["kings-and-prophets", "exile", "covenants"], person="jeremiah", drop=['shemaiah', 'johanan'])
p("Lamentations", [("H341", "enemy", "Hebrew oyev: the enemy who has triumphed over Jerusalem."),
                   ("H1323", "daughter", "Hebrew bath: \"Daughter Zion\", the city mourned as a woman.")],
  "Five laments over Jerusalem after Babylon burned it (2 Kings 25:8-10); the first four are alphabet acrostics.",
  ["Jerusalem falls", "Five laments", "Lamentations 3:22-23", "Exile", "Return"],
  ["alphabet-acrostics", "exile"])
p("Ezekiel", [("H1544", "idol", "Hebrew gillul, a contemptuous word for idols; most of its uses are in Ezekiel."),
              ("H4058", "measure", "Hebrew madad, to measure: the new temple measured cubit by cubit (Ezekiel 40-42).")],
  "A priest among the exiles in Babylon (Ezekiel 1:1-3) sees the LORD's glory leave the temple and come back (Ezekiel 10:18; 43:2-5).",
  ["Exile of 597 BC", "The vision of glory", "The glory leaves", "Jerusalem falls", "Dry bones", "The new temple", "Revelation 21:22"],
  ["ezekiels-temple", "exile"])
p("Daniel", [("H4437", "kingdom (Aramaic)", "Aramaic malku, kingdom: the kingdoms of men and the kingdom God sets up (Daniel 2:44)."),
             ("H2493", "dream (Aramaic)", "Aramaic chelem: Nebuchadnezzar's dreams, which only Daniel can tell.")],
  "Exiles in Babylon and Persia, and visions of kingdoms until the kingdom that will never be destroyed (Daniel 2:44).",
  ["Exile", "Nebuchadnezzar", "The lions' den", "Four kingdoms", "Seventy weeks", "Mark 14:62"],
  ["daniel-four-kingdoms", "seventy-weeks", "daniel-11"], person="daniel")
p("Hosea", [("H2181", "prostitute", "Hebrew zanah: Israel's worship of other gods pictured as unfaithfulness in marriage."),
            ("H157", "love", "Hebrew ahav: \"I will freely love them\" (Hosea 14:4).")],
  "A prophet to the northern kingdom before it fell (Hosea 1:1); his marriage pictures Israel's unfaithfulness and the LORD's love (Hosea 3:1).",
  ["Jeroboam II", "Hosea's marriage", "Israel's unfaithfulness", "Samaria falls", "Hosea 11:1", "Matthew 2:15"],
  ["kings-and-prophets"])
p("Joel", [("H3117", "day", "Hebrew yom: \"the day of the LORD\" (Joel 1:15; 2:1, 11, 31)."),
           ("H7307", "Spirit", "Hebrew ruach: \"I will pour out My Spirit on all people\" (Joel 2:28).")],
  "A locust plague becomes a picture of the day of the LORD (Joel 1:4; 2:1).",
  ["Locusts", "The day of the LORD", "Return to the LORD", "Joel 2:28", "Acts 2:16-17"],
  ["pictures-of-the-spirit", "kings-and-prophets"])
p("Amos", [("H6588", "transgression", "Hebrew pesha, rebellion: \"For three transgressions of Damascus, even four\" (Amos 1:3)."),
           ("H34", "needy", "Hebrew evyon: the poor, sold \"for a pair of sandals\" (Amos 2:6).")],
  "A shepherd from Tekoa sent to the northern kingdom in a time of plenty (Amos 1:1; 7:14-15).",
  ["Jeroboam II", "Amos 5:24", "Visions of judgment", "Samaria falls", "Amos 9:11", "Acts 15:16"],
  ["kings-and-prophets"])
p("Obadiah", [("H3423", "possess", "Hebrew yarash: the house of Jacob will possess its possessions (Obadiah 1:17)."),
              ("H2022", "mountain", "Hebrew har: Mount Esau judged, Mount Zion delivered (Obadiah 1:21).")],
  "Against Edom, Esau's people, who stood by when Jerusalem fell (Obadiah 1:10-14).",
  ["Jacob and Esau", "Edom", "Jerusalem falls", "Obadiah 1:21"],
  ["patriarchs", "prophets-and-empires"])
p("Jonah", [("H1419", "great", "Hebrew gadol: a great city, a great wind, a great fish, a great fear."),
            ("H2904", "hurl", "Hebrew tul, to hurl: the LORD hurls the wind; the sailors hurl the cargo, then Jonah (Jonah 1:4-15).")],
  "A prophet of Jeroboam II's day (2 Kings 14:25), sent to Nineveh, the great city of Assyria.",
  ["Jeroboam II", "The storm", "The fish", "Nineveh repents", "Matthew 12:40-41"],
  ["jonah-in-four-scenes", "kings-and-prophets"])
p("Micah", [("H6588", "transgression", "Hebrew pesha, rebellion: \"What is the transgression of Jacob? Is it not Samaria?\" (Micah 1:5)."),
            ("H7611", "remnant", "Hebrew she'erith: the remnant the LORD will gather and shepherd (Micah 2:12; 7:18).")],
  "From Moresheth, in the days of Jotham, Ahaz and Hezekiah (Micah 1:1).",
  ["Assyria", "Micah 5:2", "Micah 6:8", "Matthew 2:5-6"],
  ["kings-and-prophets"])
p("Nahum", [("H7393", "chariot", "Hebrew rekev: the chariots racing through Nineveh's streets (Nahum 2:4)."),
            ("H341", "enemy", "Hebrew oyev: the LORD takes vengeance on his enemies (Nahum 1:2).")],
  "Nineveh's fall foretold (Nahum 1:1), a century and more after Jonah; it fell in 612 BC.",
  ["Jonah at Nineveh", "Samaria falls to Assyria", "Nahum", "Nineveh falls"],
  ["prophets-and-empires"])
p("Habakkuk", [("H2555", "violence", "Hebrew chamas: \"How long, O LORD, must I call for help\" (Habakkuk 1:2)."),
               ("H530", "faith", "Hebrew emunah, faithfulness: the righteous will live by faith (Habakkuk 2:4).")],
  "A prophet asks why God allows violence, and is answered that the righteous will live by faith (Habakkuk 2:4).",
  ["Judah's violence", "Babylon rises", "Habakkuk 2:4", "Romans 1:17", "Galatians 3:11"],
  ["prophets-and-empires", "justification-views"])
p("Zephaniah", [("H7611", "remnant", "Hebrew she'erith: a humble remnant left after the day of the LORD (Zephaniah 3:12-13)."),
                ("H8077", "desolation", "Hebrew shemamah: cities and lands left desolate.")],
  "In Josiah's days (Zephaniah 1:1), the day of the LORD for Judah and the nations, then joy for a humble remnant.",
  ["Josiah", "The day of the LORD", "Zephaniah 3:17", "Jerusalem falls"],
  ["kings-and-prophets"])
p("Haggai", [("H6635", "hosts", "Hebrew tseva'oth: \"the LORD of Hosts\", in almost every paragraph."),
             ("H1004", "house", "Hebrew bayith: your paneled houses, and the LORD's house in ruins (Haggai 1:4).")],
  "After the return, Haggai stirs the people to finish the temple, in 520 BC (Haggai 1:1-4).",
  ["Cyrus' decree", "Work stops", "Haggai 2:9", "The temple finished", "Ezra 6:14-15"],
  ["exile", "herods-temple"])
p("Zechariah", [("H4397", "angel", "Hebrew mal'ak, angel or messenger: the angel who talks with the prophet in his night visions."),
                ("H7462", "shepherd", "Hebrew ra'ah: the good shepherd rejected, and struck (Zechariah 11; 13:7).")],
  "With Haggai, after the return (Zechariah 1:1): visions, a coming king, and a pierced shepherd.",
  ["The return", "Night visions", "Zechariah 9:9", "Zechariah 12:10", "Matthew 21:5", "John 19:37"],
  ["passion-week", "names-of-jesus"])
p("Malachi", [("H898", "faithless", "Hebrew bagad, to deal faithlessly: with one another, and with the wife of one's youth (Malachi 2:10-16)."),
              ("H1285", "covenant", "Hebrew berith: the covenant with Levi, the covenant of marriage, and \"the messenger of the covenant\" (Malachi 3:1).")],
  "The last of the Twelve, and the last book of the prophets; the next to come is the messenger who prepares the way (Malachi 3:1; Mark 1:2).",
  ["The temple rebuilt", "Nehemiah", "Malachi 3:1", "Between the Testaments", "Mark 1:2", "Luke 1:17"],
  ["between-the-testaments", "hasmoneans"])
# ── Gospels and Acts ──
p("Matthew", [("G932", "kingdom", "Greek basileia: \"the kingdom of heaven\", Matthew's usual phrase."),
              ("G4137", "fulfil", "Greek pleroo: \"this took place to fulfill\" what the prophets said (Matthew 1:22).")],
  "The Gospel that opens with Jesus' family line from Abraham (Matthew 1:1) and keeps showing Scripture fulfilled.",
  ["Abraham", "David", "Exile", "Jesus' birth", "The cross and rising", "Matthew 28:19"],
  ["genealogy-of-jesus", "sermon-on-the-mount", "kingdom-parables-matthew-13", "synoptic-gospels-shared"], person="jesus-christ", drop=['john', 'james', 'mary', 'joseph', 'judas-jude', 'jacob', 'rehoboam', 'publicans', 'simeon', 'simon'])
p("Mark", [("G2112", "immediately", "Greek eutheos: the word that keeps Mark moving."),
           ("G2098", "gospel", "Greek euangelion: \"The beginning of the gospel of Jesus Christ\" (Mark 1:1).")],
  "The shortest Gospel, moving fast from John the Baptist to the empty tomb (Mark 1:1; 16:6).",
  ["Isaiah 40:3", "John the Baptist", "Galilee", "Jerusalem", "The cross", "The empty tomb"],
  ["synoptic-gospels-shared", "miracles-of-jesus", "passion-week"], person="jesus-christ", drop=['john', 'james', 'mary', 'joseph', 'judas-jude', 'jacob', 'rehoboam', 'publicans', 'simeon', 'simon'])
p("Luke", [("G4982", "save", "Greek sozo: \"the Son of Man came to seek and to save the lost\" (Luke 19:10)."),
           ("G2097", "bring good news", "Greek euangelizo, to bring good news (Luke 2:10; 4:18).")],
  "An orderly account for Theophilus (Luke 1:3), carried on in Acts (Acts 1:1).",
  ["Zechariah and Elizabeth", "Jesus' birth", "Galilee", "The road to Jerusalem", "The cross and rising", "Acts 1:1"],
  ["parables-of-jesus", "life-of-christ", "synoptic-gospels-shared"], person="jesus-christ", drop=['john', 'james', 'mary', 'joseph', 'judas-jude', 'jacob', 'rehoboam', 'publicans', 'simeon', 'simon'])
p("John", [("G4100", "believe", "Greek pisteuo: the Gospel's purpose in one verb (John 20:31)."),
           ("G3306", "remain", "Greek meno, to remain or abide: \"Remain in Me, and I will remain in you\" (John 15:4).")],
  "Written \"so that you may believe that Jesus is the Christ, the Son of God\" (John 20:31).",
  ["Genesis 1:1", "John 1:14", "Seven signs", "The upper room", "The cross", "The risen Lord"],
  ["i-am-sayings", "signs-in-john", "vine-and-branches"], person="jesus-christ", drop=['john', 'james', 'mary', 'joseph', 'judas-jude', 'jacob', 'rehoboam', 'publicans', 'simeon', 'simon'])
p("Acts", [("G4151", "Spirit", "Greek pneuma: the Holy Spirit poured out and leading the church (Acts 2:4)."),
           ("G3144", "witness", "Greek martys: \"you will be My witnesses\" (Acts 1:8).")],
  "Luke's second volume, from Jerusalem to Rome (Acts 1:8; 28:16).",
  ["Luke 24:49", "Pentecost", "Stephen", "Paul turned", "The gentiles", "Rome"],
  ["acts-and-letters", "twelve-apostles"], person="paul", drop=['ananias', 'demetrius'])
# ── Letters ──
p("Romans", [("G1343", "righteousness", "Greek dikaiosune: \"the righteousness of God is revealed\" in the gospel (Romans 1:17)."),
             ("G3551", "law", "Greek nomos: what the law can and cannot do (Romans 3:20-21; 8:3).")],
  "Paul's letter to a church he had not yet visited, written before he took the gift to Jerusalem (Romans 15:22-25).",
  ["Acts 20:2-3", "Romans 1:16-17", "Romans 3:23-24", "Romans 8:1", "Acts 28:14"],
  ["romans-road", "justification-views", "two-adams"])
p("1 Corinthians", [("G4983", "body", "Greek soma: the body joined to the Lord, the church as Christ's body, the body raised (1 Corinthians 6; 12; 15)."),
                    ("G1100", "tongue", "Greek glossa: speaking in tongues weighed against love and order (1 Corinthians 12-14).")],
  "Paul answers a divided church in Corinth (1 Corinthians 1:10-12), founded on his second journey (Acts 18:1-11).",
  ["Acts 18:1", "Divisions", "Questions answered", "1 Corinthians 13:13", "1 Corinthians 15:3-4"],
  ["love-chapter", "gifts-lists", "body-of-christ"])
p("2 Corinthians", [("G2744", "boast", "Greek kauchaomai: Paul will boast only in his weakness (2 Corinthians 12:9)."),
                    ("G3874", "comfort", "Greek paraklesis: \"the God of all comfort\" (2 Corinthians 1:3).")],
  "Paul defends his ministry to a church that had doubted him (2 Corinthians 10:10).",
  ["1 Corinthians", "A painful visit", "2 Corinthians 5:17", "The collection", "2 Corinthians 12:9"],
  ["acts-and-letters"])
p("Galatians", [("G3551", "law", "Greek nomos: \"a man is not justified by works of the law\" (Galatians 2:16)."),
                ("G1860", "promise", "Greek epangelia: the promise to Abraham, older than the law (Galatians 3:17).")],
  "Paul warns the churches of Galatia against a different gospel (Galatians 1:6-9).",
  ["Genesis 15:6", "Paul's call", "The meeting in Jerusalem", "Galatians 2:16", "Galatians 5:22-23"],
  ["law-and-gospel", "fruit-and-works", "justification-views"])
p("Ephesians", [("G3466", "mystery", "Greek mysterion: God's plan, once hidden, now made known in Christ (Ephesians 3:3-6)."),
                ("G5485", "grace", "Greek charis: \"by grace you have been saved\" (Ephesians 2:8).")],
  "From prison (Ephesians 3:1), Paul writes of God's plan to bring all things together in Christ (Ephesians 1:10).",
  ["Acts 19:1", "Ephesians 1:10", "Ephesians 2:8-9", "One body", "Ephesians 6:11"],
  ["armor-of-god", "body-of-christ", "prayers-of-paul"])
p("Philippians", [("G5463", "rejoice", "Greek chairo: \"Rejoice in the Lord always\" (Philippians 4:4), written in chains."),
                  ("G5426", "mind", "Greek phroneo, to think or set the mind: \"Let this mind be in you\" (Philippians 2:5).")],
  "A prison letter of joy to the church at Philippi, the first in Europe (Acts 16:12-15).",
  ["Acts 16:14", "Philippians 1:21", "Philippians 2:5-8", "Philippians 4:4"],
  ["acts-and-letters", "prayers-of-paul"])
p("Colossians", [("G4678", "wisdom", "Greek sophia: all the treasures of wisdom hidden in Christ (Colossians 2:3)."),
                 ("G4138", "fullness", "Greek pleroma: \"in Christ all the fullness of the Deity dwells in bodily form\" (Colossians 2:9).")],
  "To a church Paul had not met (Colossians 2:1), on Christ as head over all (Colossians 1:15-18).",
  ["Epaphras", "Colossians 1:15-16", "Colossians 2:9", "Colossians 3:1", "Philemon 1:1-2"],
  ["names-of-jesus", "acts-and-letters"])
p("1 Thessalonians", [("G3952", "coming", "Greek parousia: the Lord's coming, in every chapter (1 Thessalonians 4:15)."),
                      ("G3870", "encourage", "Greek parakaleo: \"encourage one another with these words\" (1 Thessalonians 4:18).")],
  "To a young church, soon after Paul was forced to leave Thessalonica (Acts 17:1-10).",
  ["Acts 17:1-4", "Turned from idols", "1 Thessalonians 4:16-17", "1 Thessalonians 5:16-18"],
  ["already-not-yet", "after-death-views"])
p("2 Thessalonians", [("G3952", "coming", "Greek parousia: the Lord's coming, and what comes first (2 Thessalonians 2:1-3)."),
                      ("G2038", "work", "Greek ergazomai: \"If anyone is unwilling to work, he shall not eat\" (2 Thessalonians 3:10).")],
  "A second letter to Thessalonica: the day of the Lord has not yet come (2 Thessalonians 2:1-3).",
  ["1 Thessalonians", "Persecution", "2 Thessalonians 2:3", "2 Thessalonians 3:10"],
  ["already-not-yet", "millennium-views"])
p("1 Timothy", [("G2150", "godliness", "Greek eusebeia: \"the mystery of godliness is great\" (1 Timothy 3:16)."),
                ("G1319", "teaching", "Greek didaskalia: sound teaching to be guarded (1 Timothy 1:10; 4:16).")],
  "Paul to Timothy, left at Ephesus to guard the teaching (1 Timothy 1:3).",
  ["Acts 16:1-3", "Ephesus", "1 Timothy 3:15", "1 Timothy 3:16", "2 Timothy 1:5"],
  ["church-government"])
p("2 Timothy", [("G225", "truth", "Greek aletheia: \"the word of truth\", to be handled rightly (2 Timothy 2:15)."),
                ("G4506", "rescue", "Greek rhyomai: \"the Lord rescued me\" (2 Timothy 3:11), and he \"will rescue me from every evil action\" (2 Timothy 4:18).")],
  "Paul's last letter, from prison, as his life is poured out (2 Timothy 4:6-8).",
  ["2 Timothy 1:5", "2 Timothy 2:2", "2 Timothy 3:16", "2 Timothy 4:7"],
  ["how-we-got-our-bible", "means-of-growth"])
p("Titus", [("G5198", "sound", "Greek hygiaino, to be healthy: sound teaching and sound faith (Titus 1:9, 13; 2:1-2)."),
            ("G2041", "deeds", "Greek ergon, works or deeds: saved not by our own deeds, then devoted to good deeds (Titus 3:5, 8).")],
  "Paul to Titus, left on Crete to appoint elders (Titus 1:5).",
  ["Titus 1:5", "Titus 2:11-14", "Titus 3:5"],
  ["church-government"])
p("Philemon", [("G26", "love", "Greek agape: Paul appeals \"on the basis of love\" (Philemon 1:9)."),
               ("G80", "brother", "Greek adelphos: Onesimus sent back as \"a beloved brother\" (Philemon 1:16).")],
  "Paul sends Onesimus back to Philemon \"no longer as a slave, but better than a slave, as a beloved brother\" (Philemon 1:16).",
  ["Colossae", "Onesimus with Paul", "Philemon 1:16", "Colossians 4:9"],
  ["acts-and-letters"])
p("Hebrews", [("G2378", "sacrifice", "Greek thysia: the many sacrifices, and Christ's one sacrifice for sins (Hebrews 10:12)."),
              ("G1242", "covenant", "Greek diatheke: \"the covenant He mediates is better\" (Hebrews 8:6).")],
  "To believers tempted to turn back: Christ is better than the angels, Moses and the old priesthood (Hebrews 1:4; 3:3; 8:6).",
  ["Psalm 110:4", "Melchizedek", "Hebrews 4:14", "Hebrews 9:12", "Hebrews 11:1"],
  ["shadow-and-substance", "hall-of-faith", "day-of-atonement-route", "covenants"])
# ── General letters and Revelation ──
p("James", [("G2041", "deeds", "Greek ergon, works or deeds: \"faith without deeds is dead\" (James 2:26)."),
            ("G4102", "faith", "Greek pistis: a faith that is tested, and shows itself (James 1:3; 2:18).")],
  "James writes to believers scattered abroad (James 1:1): faith shows itself in what it does (James 2:17).",
  ["Acts 15:13", "James 1:22", "James 2:17", "James 5:16"],
  ["faith-works-and-james"])
p("1 Peter", [("G5485", "grace", "Greek charis: \"the true grace of God. Stand firm in it\" (1 Peter 5:12)."),
              ("G1680", "hope", "Greek elpis: \"a living hope through the resurrection\" (1 Peter 1:3).")],
  "To believers scattered across five provinces of Asia Minor (1 Peter 1:1), suffering for their faith.",
  ["1 Peter 1:3", "1 Peter 2:9", "1 Peter 3:15", "1 Peter 5:7"],
  ["apol-case-at-a-glance", "pictures-of-the-church"])
p("2 Peter", [("G2150", "godliness", "Greek eusebeia: everything needed for life and godliness (2 Peter 1:3)."),
              ("G1922", "knowledge", "Greek epignosis: grace and peace through the knowledge of God and of Jesus (2 Peter 1:2).")],
  "A last letter (2 Peter 1:14) against false teachers who scoff at the Lord's return (2 Peter 3:3-4).",
  ["2 Peter 1:16-18", "2 Peter 1:21", "2 Peter 3:9", "2 Peter 3:13"],
  ["already-not-yet", "how-we-got-our-bible"])
p("1 John", [("G3306", "abide", "Greek meno, to remain or abide: \"whoever abides in love abides in God\" (1 John 4:16)."),
             ("G25", "love", "Greek agapao: \"We love because He first loved us\" (1 John 4:19).")],
  "Written \"so that you may know that you have eternal life\" (1 John 5:13).",
  ["John 1:1", "1 John 1:9", "1 John 3:2", "1 John 4:8"],
  ["attributes-of-god", "one-another"])
p("2 John", [("G225", "truth", "Greek aletheia: \"walking in the truth\" (2 John 1:4)."),
             ("G1785", "commandment", "Greek entole: \"that we love one another\" (2 John 1:5).")],
  "The elder writes \"to the chosen lady and her children\" (2 John 1:1): walk in truth and love.",
  ["2 John 1:4", "2 John 1:6", "2 John 1:9"],
  ["one-another"])
p("3 John", [("G225", "truth", "Greek aletheia: \"my children are walking in the truth\" (3 John 1:4)."),
             ("G27", "beloved", "Greek agapetos: \"Beloved\", the elder's word for Gaius (3 John 1:2).")],
  "The elder writes to Gaius about welcoming travelling teachers (3 John 1:5-8).",
  ["3 John 1:4", "3 John 1:8", "3 John 1:11"],
  ["one-another"])
p("Jude", [("G5083", "keep", "Greek tereo: kept for Jesus Christ; keep yourselves in God's love (Jude 1:1, 21)."),
           ("G2920", "judgment", "Greek krisis: the judgment that awaits the ungodly (Jude 1:6, 15).")],
  "Jude, brother of James (Jude 1:1), urges the church to contend for the faith (Jude 1:3).",
  ["Genesis 19:24", "Numbers 16:31-33", "Jude 1:3", "Jude 1:24-25"],
  ["apostles-creed"])
p("Revelation", [("G2362", "throne", "Greek thronos: the throne at the centre of heaven (Revelation 4:2)."),
                 ("G2033", "seven", "Greek hepta: seven churches, seals, trumpets and bowls.")],
  "John on Patmos (Revelation 1:9) sees the risen Christ, his churches, and the end of the story: a new heaven and a new earth (Revelation 21:1).",
  ["Genesis 2:9", "Seven churches", "The throne", "Seals, trumpets, bowls", "Revelation 21:1", "Revelation 22:20"],
  ["seven-churches", "revelation-seals-trumpets-bowls", "millennium-views", "bible-story-arc"])

# -*- coding: utf-8 -*-
"""The Aramaic course, part one: "the" at the end, "of", plurals, "he did" and "he is doing" (lessons 1 to 5).

Read by scripts/build-aramaic-lessons.py, which checks every word against the Aramaic chapters of the Old Testament
(Daniel 2:4b-7:28, Ezra 4:8-6:18 and 7:12-26, Jeremiah 10:11). The fields are those of the Hebrew course
(scripts/lessons/hebrew.py): WORDS gives each word's Strong's number(s) g, English en, its plural pl, one (no plural "s"),
show (how the card prints it), v (a verb's English), stems (English where a stem changes the sense), tr ({form or parsing
pattern: English}) and pre (a joined prefix). A lesson has words, also, allow, idea, table, story, practice and bible.

The reader is expected to read the Hebrew letters and vowels already (Hebrew lessons 1 to 3): Aramaic is written with
them. The stories retell Daniel 2 to 7 in easy Aramaic, so that the chapters themselves can be read at the end.
Grammar is taught from the forms of Daniel and Ezra themselves.
"""

BY_RULE = []
NEW = {}
PAUSE_OK = {'שָׁתֵה', 'כָּתְבָה'}                             # the usual form, which happens to stand only at a pause in Daniel
SAY = {}                                                       # form → stressed syllable, counted from the end, where no accent tells
SHORT_O = set()                                                # forms whose first ָ is said "o"
GENDER = {'אֶבֶן': 'f', 'רוּחַ': 'c', 'נוּר': 'c', 'אֲנָשׁ': 'm'}
OBJECT_OK = set()
LEANS_OK = {'כֹּל'}                                            # words that lean on the next without being "… of"
READ = [('daniel', 2), ('daniel', 3), ('daniel', 4), ('daniel', 5), ('daniel', 6), ('daniel', 7)]

WORDS = {
    # joined to the next word
    'וְ': {'pre': 'Conj-w', 'g': '', 'en': 'and, but (joined)', 'say': 've'},
    'לְ': {'pre': 'Prep-l', 'g': '', 'en': 'to, for (joined)', 'say': 'le'},
    'בְּ': {'pre': 'Prep-b', 'g': '', 'en': 'in, by (joined)', 'say': 'be', 'show': 'בְּ'},
    'כְּ': {'pre': 'Prep-k', 'g': '', 'en': 'like, as (joined)', 'say': 'ke', 'show': 'כְּ'},
    # lesson 1
    'מֶלֶךְ': {'g': 'H4430', 'en': 'king', 'pl': 'kings'},
    'חֵלֶם': {'g': 'H2493', 'en': 'dream'},
    'אֱלָהּ': {'g': 'H426', 'en': 'God, a god', 'pl': 'gods', 'tr': {'*N-mp': 'gods', '*N-msd': 'God'}},
    'צְלֵם': {'g': 'H6755', 'en': 'statue, image'},
    'דְּנָה': {'g': 'H1836', 'en': 'this', 'tr': {'כִדְנָה': 'like this'}},
    'אֲנָה': {'g': 'H576', 'en': 'I'},
    'אַנְתָּה': {'g': 'H607', 'en': 'you', 'show': 'אַנְתָּה, אַנְתְּ'},
    'הוּא': {'g': 'H1932', 'en': 'he; that one', 'show': 'הוּא, הִיא', 'say': 'hoo, hee', 'tr': {'*Pro-3fs': 'she'}},
    # lesson 2
    'דִּי': {'g': 'H1768', 'en': 'who, which, that; of', 'tr': {'כְדִי': 'when', '*Prep-k | Pro-r': 'when'}},
    'דְּהַב': {'g': 'H1722', 'en': 'gold', 'one': 1},
    'כְּסַף': {'g': 'H3702', 'en': 'silver', 'one': 1},
    'נְחָשׁ': {'g': 'H5174', 'en': 'bronze', 'one': 1},
    'פַּרְזֶל': {'g': 'H6523', 'en': 'iron', 'one': 1},
    'חֲסַף': {'g': 'H2635', 'en': 'clay', 'one': 1},
    'רֵאשׁ': {'g': 'H7217', 'en': 'head', 'pl': 'heads'},
    'אֶבֶן': {'g': 'H69', 'en': 'stone'},
    'רַב': {'g': 'H7229', 'en': 'great, big', 'tr': {'*Adj-msc': 'chief of'}},
    'טָב': {'g': 'H2869', 'en': 'good, fine'},
    'נְבוּכַדְנֶצַּר': {'g': 'H5020', 'en': 'Nebuchadnezzar'},
    'עֲבַד': {'g': 'H5648', 'en': 'made, did', 'show': 'עֲבַד', 'v': 'make made made making'},
    'דָּא': {'g': 'H1668', 'en': 'this; for a woman, or a thing called “she”'},
    # lesson 3
    'גְּבַר': {'g': 'H1400', 'en': 'man', 'pl': 'men'},
    'חַכִּים': {'g': 'H2445', 'en': 'wise man', 'pl': 'wise men'},
    'אֱנָשׁ': {'g': 'H606', 'en': 'a human being, man; people', 'pl': 'men', 'tr': {'*N-msd': 'mankind, people'}},
    'חֵיוָה': {'g': 'H2423', 'en': 'beast, animal', 'pl': 'beasts'},
    'אַרְיֵה': {'g': 'H744', 'en': 'lion', 'pl': 'lions'},
    'עַם': {'g': 'H5972', 'en': 'people, nation', 'pl': 'peoples'},
    'כֹּל': {'g': 'H3606', 'en': 'all, every', 'show': 'כֹּל, כָּל', 'say': 'kol', 'one': 1, 'tr': {'*N-msd': 'all of it, everything', '*N-msc': 'all, every'}},
    'אִלֵּךְ': {'g': 'H479', 'en': 'these, those'},
    'רַבְרְבָן': {'g': 'H7260', 'en': 'great ones (of more than one)', 'show': 'רַבְרְבִין, רַבְרְבָן', 'say': 'rav-re-VEEN, rav-re-VAN', 'tr': {'*Adj-?p*': 'great'}},
    'בָּבֶל': {'g': 'H895', 'en': 'Babylon'},
    'דָּנִיֵּאל': {'g': 'H1841', 'en': 'Daniel'},
    # lesson 4
    'אֲמַר': {'g': 'H560', 'en': 'said', 'show': 'אֲמַר', 'v': 'say said said saying', 'tr': {'*Prtcpl-ms': 'saying', '*Prtcpl-mp': 'saying'}},
    'חֲזָה': {'g': 'H2370', 'en': 'saw', 'show': 'חֲזָה', 'v': 'see saw seen seeing'},
    'שְׁלַח': {'g': 'H7972', 'en': 'sent', 'show': 'שְׁלַח', 'v': 'send sent sent sending'},
    'נְפַל': {'g': 'H5308', 'en': 'fell', 'show': 'נְפַל', 'v': 'fall fell fallen falling'},
    'אֲזַל': {'g': 'H236', 'en': 'went', 'show': 'אֲזַל', 'v': 'go went gone going'},
    'עֲלַל': {'g': 'H5954', 'en': 'went in, came in', 'show': 'עַל', 'say': 'al', 'v': 'go_in went_in gone_in going_in', 'stems': {'Hifil': 'bring_in brought_in brought_in bringing_in'}},
    'יְהַב': {'g': 'H3052', 'en': 'gave', 'show': 'יְהַב', 'v': 'give gave given giving'},
    'הֲוָה': {'g': 'H1934', 'en': 'was, became', 'show': 'הֲוָה', 'v': 'be was been being', 'tr': {'*Perf-1cs': 'I was', '*Perf-3mp': 'they were', '*Perf-3fs': 'she was, it was', '*Perf-3ms': 'he was, it was'}},
    'עַל': {'g': 'H5922', 'en': 'on, over; to, about, against'},
    'קֳדָם': {'g': 'H6925', 'en': 'before, in front of'},
    # lesson 5
    'עֲנָה': {'g': 'H6032', 'en': 'answered', 'show': 'עָנֵה', 'v': 'answer answered answered answering'},
    'יְדַע': {'g': 'H3046', 'en': 'knew', 'show': 'יְדַע', 'v': 'know knew known knowing', 'stems': {'Hifil': 'make_known made_known made_known making_known'}},
    'סְגִד': {'g': 'H5457', 'en': 'bowed down, worshipped', 'show': 'סְגִד', 'v': 'bow_down bowed_down bowed_down bowing_down'},
    'פְּלַח': {'g': 'H6399', 'en': 'served, worshipped', 'show': 'פָּלַח', 'v': 'serve'},
    'לָא': {'g': 'H3809', 'en': 'not, no'},
    'מִן': {'g': 'H4481', 'en': 'from, out of; than'},
    'מָה': {'g': 'H4101', 'en': 'what?', 'tr': {'לְמָה': 'why?'}},
    'מַן': {'g': 'H4479', 'en': 'who?'},
    'אַתּוּן': {'g': 'H861', 'en': 'furnace'},
    'אַרְבַּע': {'g': 'H703', 'en': 'four', 'show': 'אַרְבַּע, אַרְבְּעָה', 'say': 'ar-BA, ar-be-A'},
    'נוּר': {'g': 'H5135', 'en': 'fire', 'one': 1},
}

PARTS = [['the-king', 'Daniel 2 and 3', 'The dream, the statue, and the fire'], ['my-dream', 'Daniel 4 to 7', 'The tree, the writing, the lions, the beasts'],
         ['read-daniel-2', 'Reading Daniel', 'The Aramaic chapters, Daniel 2 to 7']]

LESSONS = [
    {
        'id': 'the-king', 'title': 'This is the king', 'sub': 'Same letters as Hebrew; “the” comes at the end',
        'words': ['מֶלֶךְ', 'חֵלֶם', 'אֱלָהּ', 'צְלֵם', 'דְּנָה', 'אֲנָה', 'אַנְתָּה', 'הוּא', 'וְ', 'דָּנִיֵּאל'],
        'allow': ['the'],
        'idea': ['Six chapters of Daniel, part of Ezra and one verse of Jeremiah are written in **Aramaic**, the language of the Babylonian and Persian courts. It is written with the Hebrew letters and vowel signs. If you cannot read them yet, take the first three lessons of the Hebrew course first.',
                 'Many words are close to Hebrew ones: **מֶלֶךְ** “king”, **אֱלָהּ** “God”. Aramaic has no word for “is” here either: **דְּנָה מֶלֶךְ**, “this a king”, is “This is a king.”',
                 'The great difference: Aramaic says “the” with an **ending**, not with **הַ** in front. **מֶלֶךְ** is “a king”; **מַלְכָּא** is “the king”. The ending is **־ָא**, and the word often changes its vowels to take it.',
                 '“And” is **וְ**, joined on in front, as in Hebrew.'],
        'table': {'title': 'A thing, and the thing', 'cols': ['', 'a …', 'the …'], 'rows': [['king', 'מֶלֶךְ', 'מַלְכָּא'], ['dream', 'חֵלֶם', 'חֶלְמָא'], ['God, a god', 'אֱלָהּ', 'אֱלָהָא'], ['statue', 'צְלֵם', 'צַלְמָא']], 'fill': True},
        'story': {'title': 'דְּנָה חֶלְמָא', 'en': 'This is the dream', 'note': 'Written for this course, after Daniel 2.', 'frames': [
            ['room king@160,160*1.6', 'דְּנָה מֶלֶךְ.', 'This is a king.'],
            ['room king@160,160*1.6', 'דְּנָה מַלְכָּא.', 'This is the king.'],
            ['room king@160,160*1.6', 'אֲנָה מַלְכָּא!', 'I am the king!'],
            ['night lying@160,150*1.4 think@215,60', 'דְּנָה חֵלֶם.', 'This is a dream.'],
            ['night statue@160,165*1.6', 'דְּנָה צְלֵם, וּדְנָה חֶלְמָא.', 'This is a statue, and this is the dream.'],
            ['room youth@100,160*1.4 king@220,160*1.4', 'אַנְתָּה מַלְכָּא, וַאֲנָה דָּנִיֵּאל.', 'You are the king, and I am Daniel.'],
            ['temple youth@160,160*1.4 sun@160,45', 'אֱלָהָא — הוּא אֱלָהּ!', 'God: he is God!'],
        ]},
        'practice': [
            ['gap', 'דְּנָה ___.', ['מַלְכָּא', 'אֲנָה', 'אַנְתָּה'], 'This is the king.', '“The king” is **מַלְכָּא**: the ending **־ָא** is “the”.'],
            ['mean', 'דְּנָה חֶלְמָא.', ['This is the dream.', 'This is a dream.', 'I am the dream.'], '', '**חֶלְמָא** ends in **־ָא**: “the dream”.'],
            ['gap', 'אֲנָה ___.', ['מַלְכָּא', 'מֶלֶךְ', 'צְלֵם'], 'I am the king.', '“The king”: **מַלְכָּא**, with the ending.'],
            ['mean', 'אַנְתָּה מַלְכָּא.', ['You are the king.', 'I am the king.', 'This is the king.'], '', '**אַנְתָּה** is “you”, **אֲנָה** is “I”.'],
        ],
        'bible': {'words': ['נְבוּכַדְנֶצַּר'], 'lines': [['daniel', 2, 36, 'דְּנָה חֶלְמָא', 'This is the dream'], ['daniel', 4, 18, 'אֲנָה מַלְכָּא נְבוּכַדְנֶצַּר', 'I, King Nebuchadnezzar']],
                  'note': 'The first line is Daniel’s, to the king; the second, the king’s own words about another dream. A name follows “the king”: **מַלְכָּא נְבוּכַדְנֶצַּר**, “King Nebuchadnezzar”. **מַלְכָּא** is also how a king is spoken to: “O king”.'},
    },
    {
        'id': 'of-gold', 'title': 'A statue of gold', 'sub': 'דִּי: “which”, and “of”',
        'words': ['דִּי', 'דְּהַב', 'כְּסַף', 'נְחָשׁ', 'פַּרְזֶל', 'חֲסַף', 'רֵאשׁ', 'אֶבֶן', 'רַב', 'דָּא'],
        'allow': ['constr'],
        'idea': ['**דִּי** is the busiest word in Aramaic. It means “who” or “which”, and it is also the usual way to say “of”: **צְלֵם דִּי דְהַב**, “a statue which (is) gold”, a statue of gold.',
                 'A word can also lean on the next to mean “… of”, as in Hebrew: **רֵאשׁ צַלְמָא**, “the head of the statue”. Only the last word takes “the”.',
                 'A describing word follows its noun, and takes “the” when the noun does: **צְלֵם רַב** “a great statue”.',
                 '“This” is **דְּנָה** for a man or a thing called “he”, and **דָּא** for a woman or a thing called “she”. **אֶבֶן** “stone” is one of these.'],
        'table': {'title': 'Made of …', 'cols': ['', 'Aramaic', ''], 'rows': [['a statue of gold', 'צְלֵם דִּי דְהַב', ''], ['the head of the statue', 'רֵאשׁ צַלְמָא', ''], ['a great statue', 'צְלֵם רַב', '']]},
        'story': {'title': 'צְלֵם רַב{ms}', 'en': 'A great statue', 'note': 'Written for this course, after Daniel 2:31-35.', 'frames': [
            ['night statue@160,165*1.6', 'דְּנָה צְלֵם רַב{ms}.', 'This is a great statue.'],
            ['night statue@160,165*1.6 eye@250,50*0.5', 'רֵאשׁ צַלְמָא דִּי דְהַב.', 'The head of the statue is of gold.'],
            ['night statue@160,165*1.6', 'וּדְנָה דִּי כְסַף, וּדְנָה דִּי נְחָשׁ.', 'And this is of silver, and this of bronze.'],
            ['night statue@160,165*1.6', 'וּדְנָה דִּי פַרְזֶל, וּדְנָה דִּי חֲסַף.', 'And this is of iron, and this of clay.'],
            ['hills stone@160,150*1.4', 'וְדָא אֶבֶן.', 'And this is a stone.'],
            ['room youth@100,160*1.4 king@220,160*1.4', 'אַנְתָּה מַלְכָּא — אַנְתָּה הוּא רֵאשָׁה דִּי דַהֲבָא.', 'You, O king: you are the head of gold.'],
        ]},
        'practice': [
            ['gap', 'צְלֵם ___ דְהַב.', ['דִּי', 'דְּנָה', 'הוּא'], 'A statue of gold.', '“Of” is **דִּי**: “a statue which is gold”.'],
            ['mean', 'רֵאשׁ צַלְמָא.', ['the head of the statue', 'the statue’s gold', 'a head and a statue'], '', '**רֵאשׁ** leans on the next word: “the head of …”'],
            ['gap', 'דְּנָה צְלֵם ___.', ['רַב{ms}', 'רַבָּא', 'דִּי'], 'This is a great statue.', '**צְלֵם** has no “the”, so neither has “great”: **רַב**, not **רַבָּא**.'],
            ['gap', 'וְ___ אֶבֶן.', ['דָא', 'דְנָה', 'הוּא'], 'And this is a stone.', '**אֶבֶן** is called “she”: “this” is **דָּא**.'],
        ],
        'bible': {'words': ['טָב'], 'lines': [['daniel', 2, 32, 'הוּא צַלְמָא רֵאשֵׁהּ דִּי־דְהַב טָב', 'As for that statue, its head was of fine gold']],
                  'note': '**רֵאשֵׁהּ** is “its head”: the ending **־ֵהּ** is “his” or “its”, which a later lesson teaches. **טָב** is “good”: “good gold”, fine gold.'},
    },
    {
        'id': 'the-wise-men', 'title': 'The wise men of Babylon', 'sub': 'More than one: -in and -ayya',
        'words': ['גְּבַר', 'חַכִּים', 'אֱנָשׁ', 'חֵיוָה', 'אַרְיֵה', 'עַם', 'כֹּל', 'אִלֵּךְ', 'רַבְרְבָן', 'בָּבֶל'],
        'allow': ['pl'],
        'idea': ['Most words for men or things called “he” add **־ִין** for more than one: **גְּבַר** “a man”, **גֻּבְרִין** “men”. With “the”, the ending is **־ַיָּא**: **גֻּבְרַיָּא** “the men”.',
                 'Words for women or things called “she” add **־ָן**, and with “the” **־ָתָא**: **חֵיוָן** “beasts”, **חֵיוָתָא** “the beasts”.',
                 'A word that leans on the next one (“… of”) ends in **־ֵי** when there are more than one: **חַכִּימֵי בָבֶל**, “the wise men of Babylon”.',
                 '**כֹּל** “all” leans on its word too: **כָּל חַכִּימֵי בָבֶל**, “all the wise men of Babylon”.'],
        'table': {'title': 'One, and more than one', 'cols': ['', 'a …', 'the …', '… (more)', 'the … (more)'], 'rows': [['man', 'גְּבַר', '', 'גֻּבְרִין', 'גֻּבְרַיָּא'], ['king', 'מֶלֶךְ', 'מַלְכָּא', 'מַלְכִין', 'מַלְכַיָּא'], ['beast', 'חֵיוָה', 'חֵיוְתָא', 'חֵיוָן', 'חֵיוָתָא'], ['wise man', '', '', 'חַכִּימִין', 'חַכִּימַיָּא']]},
        'story': {'title': 'חַכִּימֵי בָבֶל', 'en': 'The wise men of Babylon', 'note': 'Written for this course, after Daniel 2 and 7.', 'frames': [
            ['city king@160,160*1.6', 'דְּנָה מֶלֶךְ בָּבֶל.', 'This is the king of Babylon.'],
            ['room oldman@80,160*1.2 manb@160,160*1.2 manc@240,160*1.2', 'וְאִלֵּךְ כָּל חַכִּימֵי בָבֶל.', 'And these are all the wise men of Babylon.'],
            ['room oldman@80,160*1.2 manb@160,160*1.2 manc@240,160*1.2', 'חַכִּימִין — גֻּבְרִין חַכִּימִין!', 'Wise men: wise men indeed!'],
            ['room youth@160,160*1.5', 'וְדָנִיֵּאל — גְּבַר דִּי אֱלָהָא.', 'And Daniel is a man of God.'],
            ['seadusk wind@160,60', 'וְאִלֵּךְ חֵיוָן רַבְרְבָן.', 'And these are great beasts.'],
            ['cave lion@120,160*1.3 lion@220,160*-1.3', 'וְאִלֵּךְ אַרְיָוָתָא.', 'And these are the lions.'],
        ]},
        'practice': [
            ['gap', 'וְאִלֵּךְ ___ בָבֶל.', ['חַכִּימֵי', 'חַכִּימִין', 'חַכִּימַיָּא'], 'And these are the wise men of Babylon.', 'Leaning on **בָבֶל**, “wise men of” is **חַכִּימֵי**.'],
            ['mean', 'גֻּבְרַיָּא', ['the men', 'men', 'a man'], '', '**־ַיָּא** is “the”, for more than one.'],
            ['gap', 'וְאִלֵּךְ חֵיוָן ___.', ['רַבְרְבָן', 'רַב', 'רַבָּא'], 'And these are great beasts.', 'Beasts are “she”, and more than one: **רַבְרְבָן**.'],
            ['mean', 'אַרְיָוָתָא', ['the lions', 'a lion', 'lions of'], '', 'The ending **־ָתָא** is “the”, for more than one.'],
        ],
        'bible': {'words': [], 'lines': [['daniel', 2, 12, 'לְכֹל חַכִּימֵי בָבֶל', 'all the wise men of Babylon'], ['daniel', 7, 3, 'חֵיוָן רַבְרְבָן', 'great beasts']],
                  'note': '“All” is joined to **חַכִּימֵי** in the first line with **לְ**, “to” or “for”: the king ordered death for all the wise men of Babylon. The second is from Daniel’s own dream of four beasts.'},
    },
    {
        'id': 'i-saw-a-dream', 'title': 'I saw a dream', 'sub': 'Done: “he saw”, “I saw”, “they went”',
        'words': ['חֲזָה', 'אֲמַר', 'שְׁלַח', 'נְפַל', 'אֲזַל', 'עֲלַל', 'יְהַב', 'הֲוָה', 'לְ', 'עַל', 'קֳדָם'],
        'allow': ['Perf3', 'Perf12', 'ConjPerf'],
        'idea': ['For something done, Aramaic has a form much like the Hebrew one. **חֲזָה** is “he saw”, **אֲמַר** “he said”, **שְׁלַח** “he sent”. The first letter usually has only the two dots: **שְׁ**.',
                 'Endings say who did it: **־ִית** or **־ֵית** “I”: **חֲזֵית** “I saw”; **־ְתָּ** “you”; **־וּ** “they”: **אֲזַלוּ** “they went”.',
                 'With “and” in front, **וַאֲמַר** is still “and he said”. Aramaic has no special form for telling a story, as Hebrew has.',
                 '**לְ** “to” is joined on, as in Hebrew. **עַל** is “on”, “over”, “to” or “against”; **עַל** is also “he went in”. **קֳדָם** is “before”, in front of someone.'],
        'table': {'title': 'He saw, I saw', 'cols': ['', 'he …', 'they …', 'I …'], 'rows': [['saw', 'חֲזָה', '', 'חֲזֵית'], ['was', 'הֲוָה', '', 'הֲוֵית'], ['sent', 'שְׁלַח', 'שְׁלַחוּ', ''], ['went', 'אֲזַל', 'אֲזַלוּ', ''], ['fell', 'נְפַל', 'נְפַלוּ', '']]},
        'story': {'title': 'חֵלֶם חֲזֵית', 'en': 'I saw a dream', 'note': 'Written for this course, after Daniel 2.', 'frames': [
            ['night lying@160,150*1.4 think@215,60', 'מַלְכָּא חֲזָה חֵלֶם.', 'The king saw a dream.'],
            ['room king@160,160*1.6', 'וַאֲמַר מַלְכָּא: חֵלֶם חֲזֵית!', 'And the king said: I saw a dream!'],
            ['room king@70,160*1.3 oldman@170,160*1.1 manb@230,160*1.1 manc@285,160*1.1', 'וּשְׁלַח מַלְכָּא לְחַכִּימַיָּא.', 'And the king sent for the wise men.'],
            ['room youth@100,160*1.4 king@220,160*1.4', 'וְעַל{V} דָּנִיֵּאל קֳדָם מַלְכָּא.', 'And Daniel went in before the king.'],
            ['temple youth@160,160*1.4 sun@160,45', 'וֶאֱלָהָא יְהַב חֶלְמָא לְדָנִיֵּאל.', 'And God gave the dream to Daniel.'],
            ['room youth@100,160*1.4 king@220,160*1.4', 'וַאֲמַר דָּנִיֵּאל לְמַלְכָּא: דְּנָה חֶלְמָא.', 'And Daniel said to the king: This is the dream.'],
            ['room youth@100,160*1.4 king@220,160*1.4', 'וּנְפַל מַלְכָּא קֳדָם דָּנִיֵּאל.', 'And the king fell down before Daniel.'],
        ]},
        'practice': [
            ['gap', 'מַלְכָּא ___ חֵלֶם.', ['חֲזָה', 'חֲזֵית', 'הֲוֵית'], 'The king saw a dream.', '“He saw” is **חֲזָה**; **חֲזֵית** is “I saw”.'],
            ['mean', 'חֵלֶם חֲזֵית.', ['I saw a dream.', 'He saw a dream.', 'They saw a dream.'], '', 'The ending **־ֵית** is “I”.'],
            ['gap', 'וּשְׁלַח מַלְכָּא ___.', ['לְחַכִּימַיָּא', 'חַכִּימַיָּא', 'לְמַלְכָּא'], 'And the king sent for the wise men.', '“To” or “for” is **לְ**, joined on.'],
            ['mean', 'וַאֲמַר דָּנִיֵּאל לְמַלְכָּא.', ['And Daniel said to the king.', 'And the king said to Daniel.', 'And Daniel went to the king.'], '', '**לְמַלְכָּא** “to the king”: the one with **לְ** is spoken to.'],
        ],
        'bible': {'words': ['עֲבַד'], 'lines': [['daniel', 2, 16, 'וְדָנִיֵּאל עַל', 'And Daniel went in'], ['daniel', 3, 1, 'נְבוּכַדְנֶצַּר מַלְכָּא עֲבַד צְלֵם דִּי־דְהַב', 'King Nebuchadnezzar made a statue of gold']],
                  'note': 'Aramaic may put the doer first, as Daniel 3:1 does, or the deed first, as the story did: **וַאֲמַר מַלְכָּא**. **עֲבַד** is “he made”.'},
    },
    {
        'id': 'answered-and-said', 'title': 'Answered and said', 'sub': 'The verb that describes: “bowing”, “seeing”',
        'words': ['עֲנָה', 'יְדַע', 'סְגִד', 'פְּלַח', 'לָא', 'מַן', 'מִן', 'אַתּוּן', 'נוּר', 'אַרְבַּע'],
        'allow': ['Prtcpl'],
        'idea': ['A verb can describe, as “seeing” or “bowing” does in English: **חָזֵה** “seeing”, **סָגְדִין** “bowing” (more than one). It has a long **ָ** after the first letter.',
                 'It says what is going on: **אֲנָה חָזֵה** is “I am seeing”, I see. With **לָא** “not”: **לָא סָגְדִין**, “(they) are not bowing”.',
                 'Daniel tells stories with it too. The commonest line in the book is **עָנֵה מַלְכָּא וְאָמַר**, “the king answering and saying”: the king answered and said.',
                 '**מַן** is “who?”, and **מָה** “what?”. **מִן** is “from”: it stands on its own, as Aramaic writes it, not joined on as in Hebrew.'],
        'table': {'title': 'Seeing, bowing', 'cols': ['', 'one', 'more than one'], 'rows': [['seeing', 'חָזֵה', 'חָזַיִן'], ['answering', 'עָנֵה', 'עָנַיִן'], ['saying', 'אָמַר', 'אָמְרִין'], ['bowing down', '', 'סָגְדִין'], ['serving', 'פָּלַח', 'פָּלְחִין']]},
        'story': {'title': 'אַתּוּן נוּרָא', 'en': 'The furnace of fire', 'note': 'Written for this course, after Daniel 3.', 'frames': [
            ['plain statue@160,165*1.6 manb@60,160*0.9 manc@260,160*0.9', 'וְכָל עַמְמַיָּא סָגְדִין לְצַלְמָא.', 'And all the peoples are bowing down to the statue.'],
            ['plain youth@100,160*1.1 youth@160,160*1.1 youth@220,160*1.1', 'וְאִלֵּךְ גֻּבְרַיָּא לָא סָגְדִין.', 'And these men are not bowing down.'],
            ['room king@160,160*1.6 ask@215,70', 'עָנֵה מַלְכָּא וְאָמַר: וּמַן הוּא אֱלָהּ?', 'The king answered and said: And who is a god?'],
            ['room youth@100,160*1.1 youth@160,160*1.1 youth@220,160*1.1', 'עָנַיִן גֻּבְרַיָּא וְאָמְרִין: לְצַלְמָא לָא סָגְדִין.', 'The men answered and said: To the statue we do not bow down.'],
            ['plain fire@160,160*1.8', 'וְאִלֵּךְ גֻּבְרַיָּא נְפַלוּ לְאַתּוּן נוּרָא.', 'And these men fell into the furnace of fire.'],
            ['plain fire@160,160*1.8 youth@110,150*0.9 youth@150,150*0.9 youth@190,150*0.9 angel@235,150*0.9', 'וּמַלְכָּא אֲמַר: אֲנָה חָזֵה גֻּבְרִין אַרְבְּעָה!', 'And the king said: I see four men!'],
            ['room king@160,160*1.6', 'וּמַלְכָּא יְדַע דִּי אֱלָהָא אֱלָהּ רַב{ms}.', 'And the king knew that God is a great God.'],
        ]},
        'practice': [
            ['gap', 'עָנֵה מַלְכָּא ___.', ['וְאָמַר', 'וְאָמְרִין', 'אֲמַר'], 'The king answered and said.', 'One king: **עָנֵה … וְאָמַר**.'],
            ['mean', 'לָא סָגְדִין.', ['(They) are not bowing down.', 'They bowed down.', 'Who is bowing down?'], '', '**סָגְדִין** describes: “bowing”, more than one.'],
            ['gap', 'אֲנָה ___ גֻּבְרִין.', ['חָזֵה', 'חָזַיִן', 'חֲזָה'], 'I see men.', 'One person, seeing now: **חָזֵה**.'],
            ['mean', 'וּמַן הוּא אֱלָהּ?', ['And who is a god?', 'And what is God?', 'And he is a god.'], '', '**מַן** is “who?”.'],
        ],
        'bible': {'words': [], 'lines': [['daniel', 2, 5, 'עָנֵה מַלְכָּא וְאָמַר', 'The king answered and said'], ['daniel', 3, 25, 'אֲנָה חָזֵה גֻּבְרִין אַרְבְּעָה', 'I see four men']],
                  'note': 'In Daniel 3:25 the king goes on: the four are walking about in the fire, unhurt, and the fourth looks like a son of the gods.'},
    },
]

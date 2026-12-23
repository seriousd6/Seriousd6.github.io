# Site evaluation and improvement plan — 2026-12-15

> The owner asked for the site to be split into its aspects, each given a first evaluation (gaps,
> how well it works as a Bible study tool, improvements), and for a plan that improves the whole
> site **one aspect at a time**.
>
> **How it was done.** The live pages were opened in a browser at desktop and phone size, in light
> and dark, and used: passages opened, tools clicked, twelve searches typed, word studies followed.
> Coverage was then counted from the files in `data/`. Statements marked *(read from code or data)*
> were not seen on screen.
>
> **What it is not.** A first evaluation. Not tested: offline use, Google Drive sync, audio, the
> Desk's linked panels, text inside Library works, and the doctrine and history in the topical
> studies and Biblepedia. Each step below starts with that closer look at its own aspect.
>
> **Step 0, the eight repairs, was done on 2026-12-15** (see the end of section 1). The owner has approved
> Step 1, which is under way. Each later step waits for the owner's go-ahead.
>
> **Revised 2026-12-16** with three additions from the owner (aspects N, O and the wider J) and six
> changes the owner agreed to. Section 3 keeps the evaluation as it was found on 2026-12-15, apart from
> notes marked *Update*.

## 1. The headline

The site has far more material than most free Bible study sites, and it treats its commentary with
care. Its weak point is that **the tools in front of the material are less reliable than the
material**. A reader who trusts a label, a map or a word study can be let down or misled.

Eight faults should be repaired before anything is improved (Step 0):

| # | Fault | Evidence |
|---|---|---|
| 1 | **Every map background reads "API KEY REQUIRED".** CARTO stopped serving its raster map tiles without a key on 25 September 2026. | Seen on Maps, Time-Lapse and Passage Study → Places. Biblepedia's and the reader's place maps use the same address *(read from code)*. |
| 2 | **Word Dossier says "Full dossier unavailable"** for words we do have. The page never loads the curated word file. | *agapaō* G25, *pistis* G4102, *chesed* H2617, each opened by link; all three were in `data/translation/phase1.json` or `phase2.json`, which nothing loaded; those files were removed on 2026-12-19. |
| 3 | **"Thayer (1889)" and "BDB (1906)" are not those lexicons.** They hold Strong's short definitions. | `thayer.json`: 5,428 of 5,489 entries repeat Strong's wording. `bdb.json`: 8,564 of 8,674. The About page and `provenance.json` name them as Thayer and BDB too. |
| 4 | **Other people's words are printed in red as Jesus' words.** Red ranges run across whole conversations. | John 3:3–21 is one red range, so Nicodemus's questions in vv. 4 and 9 are red. 48 such places found, mostly in John. |
| 5 | **John the Baptist is identified as the apostle John**, and vv. 14–21 of John 3 as the apostle's narration. | Passage Study, John 3, Speakers. The key `john` always links to the apostle; 135 paragraph rows that only mean "no break here" are read as narrator. |
| 6 | **Memphis, Egypt, is listed as a place in John 3.** Its alias "No" matches "No one…". | Same page, Places. A capital "No" stands in 227 BSB verses, in 188 chapters. |
| 7 | **Original Language Verse shows a leftover developer panel**: how to run a Python script, "5,523 lemmas to review". | `/ol/verse/`, right-hand column. |
| 8 | **That page's labels cannot be read in dark mode**, and its Prev/Next bar is nearly black in light mode. | `/ol/verse/`, both themes. |

**What was done (2026-12-15)**

| # | Repair |
|---|---|
| 1 | Our own map background in `data/maps/base/`, drawn from public-domain land, coast and river data. Every map uses it, asks no other server, and works offline. |
| 2 | The word page now works for every Strong's number: definition, origin, grammar, authors, word family, and every reference, counted from one source. The "curated" entries turned out to hold only Strong's text, so they are no longer used there. |
| 3 | The labels now say Strong's, and the real Thayer and Brown-Driver-Briggs were added. |
| 4 | Red letters go by phrase in BSB, MSB, LSV, WEB, KJV and ASV; other versions go by whole verses where Jesus speaks most of the words. 166 verses lost red that was wrong, 160 gained it. |
| 5 | John the Baptist is named in John 1 and 3. A paragraph row that means "no break" no longer changes the speaker. |
| 6 | The alias "No" was removed from Memphis. |
| 7 | The developer panel is gone; a one-line hint takes its place. |
| 8 | Colour names that had no value now follow the theme, on every page that used them. Word markers have their own dark colours. |
| + | **Found on the way:** word families were wrong, because "compare" notes in Strong's had been read as derivations (*chesed* stood in the family of "bless"). Rebuilt by `scripts/build-cognate-families.py`. |
| + | **Guard:** `tools/check-pages.mjs` opens nine key pages in a browser after every push. |

## 2. What "works as a Bible study tool" means here

A person studying a passage does seven things. This is how the site serves each one today.

| The reader needs to… | Served by | Today |
|---|---|---|
| 1. Read the passage well | Reader, Compare | **Good** |
| 2. Know who wrote it, when, to whom, and how it is laid out | Passage Study, book introductions | **Good**, with the speaker and place faults above |
| 3. Understand the words | Interlinear, word study, lexicons | **Weak.** The least trustworthy part of the site |
| 4. Compare Scripture with Scripture | Cross-references, echoes, parallels | **Good** for links, uneven for explanation |
| 5. Hear how the church has read it | Commentary, synthesis, Library | **Strong.** The site's best feature |
| 6. Answer a question or follow a subject | Search, Answers, Studies, Biblepedia | Finds the right verses since Step 2; written answers come in Step 5 |
| 7. Apply it, remember it, pass it on | Notes, memory, plans, export | **Useful**, but nothing leads the reader from 1–6 to here |

Two gaps run through everything:

- **Nothing leads a person through a study.** There are 18 menu entries and many tools, but no path
  that says "observe, then understand, then compare, then hear others, then apply".
- **Beginners and scholars get the same screen.** John 3 with commentary and interlinear on runs to
  33,000 pixels, and abbreviations such as "SYNTH", "COMM." and "VERS." assume the reader knows.

## 3. The aspects

Ratings: **Strong**, **Useful** (works, with clear gaps), **Weak** (do not rely on it yet).

### A. Original languages — Weak when evaluated; all six improvements built 2026-12-16
Interlinear, word studies, lexicons, grammar, original-language verse page, flashcards.

- **Good:** every word in the reader can be tapped; occurrence lists; word families; grammar debates;
  Septuagint links; a real Greek-and-Hebrew flashcard deck.
- **Gaps**
  - The interlinear is **not in the order of the Greek or Hebrew**. Words are sorted by Strong's number
    (John 1:1 begins "the beginning, In, was, was, was, God, God…"). It shows dictionary forms, the KJV's
    English, and **no parsing**: no tense, case, number or person.
  - Because of that, a reader cannot see emphasis, word order or verb forms, which is most of what an
    interlinear is for.
  - The about 400 "curated" word entries hold only Strong's text. All words have automatic glosses, some cut off in
    mid-phrase ("to love (in a"), and every one of the 5,523 Greek entries is still marked "draft".
  - Strong's raw shorthand is shown as meaning: *theos* = "X exceeding, God, god(-ly, -ward)".
  - No real lexicon stands behind the two lexicon names. *Update: the real Thayer and Brown-Driver-Briggs are live since 2026-12-15.*
  - Eight Hebrew headwords have wrong vowels, among them *chesed* (חֵסֵד for חֶסֶד), "bless" (H1288) and
    "angel" (H4397).
- **Improvements**
  1. Rebuild the interlinear from the **BSB Translation Tables**, which tie the BSB, our default
     version, to the Greek and Hebrew word by word. The publisher's download page says: "All download
     files are now Public Domain". Confirm on arrival that they carry original order and parsing.
  2. Explain each parsing code in plain words ("he *keeps on* believing: present tense").
  3. Import the real Thayer and BDB, or drop the names. *Done 2026-12-15.*
  4. Replace Strong's shorthand with a clean short meaning everywhere it is shown.
  5. Grow the full word studies by importance: the words people search for and the key words of each book.
  6. Finish Phase 4b of [OL-DESK-PLAN.md](OL-DESK-PLAN.md): remove the retired workshop code.

### B. Search and finding your way — Weak for questions when evaluated; all six improvements built 2026-12-16
Explore, the home page, menu, tour, first visit.

- **Good:** "anxiety" and "Melchizedek" lead with the right verses; one misspelling is forgiven; results
  span verses, sections, dictionaries and Library.
- **Gaps** (from twelve searches)

  | Typed | What came back |
  |---|---|
  | should christians keep the sabbath | nothing at all |
  | how do I forgive someone who hurt me | nothing at all |
  | born again | John 3:3 and 3:7, then Genesis 29:34 (Leah gave birth again); no topic, no article |
  | agape | "agate", a gemstone in Exodus, above the Greek word |
  | hesed | Ben-hesed, a district officer, as the answer |
  | divorce | begins with selling a daughter as a servant (Exodus 21) |
  | for god so loved the wrld | John 3:16, correctly |
  | predestination | one topic and four Library works; no verse, no study |

  - **Commentary cannot be searched**, though it is the site's largest and best body of text *(read from code)*.
  - Empty groups are listed one after another ("No topics found. No Torrey topics found…").
  - On a computer the first visit lands on the Desk, a two-panel workbench, behind a welcome box.
  - Four menu entries lead to lists of subjects (Explore, Answers, Studies, Biblepedia) with no hint of which to use.
  - A mistyped address shows GitHub's own error page, with no way back into the site.
- **Improvements**
  1. Keep a fixed list of about 100 real questions with the passages they should find. Measure every
     change against it.
  2. Drop question words, join related words, and lead with the matching topic, study or article.
  3. Know common transliterations (*agape*, *hesed*, *logos*, *shalom*) before correcting spelling.
  4. Add commentary and the synthesis to search.
  5. Give newcomers a "Start here" with three doors: read a passage, ask a question, study a book.
  6. Show only the groups that found something. Add our own "page not found" page.
- **Result (2026-12-16).** [tools/search-questions.json](../../tools/search-questions.json) holds the 100 questions.
  `node tools/check-pages.mjs --search` scores the built site against them.

  | | Before | After |
  |---|---|---|
  | A right answer in the first three results | 30 of 100 | 90 of 100 |
  | Of these, the 40 questions never used for tuning | 9 of 40 | 34 of 40 |
  | Questions that find nothing | 45 | 0 |

  A right answer is a verse, topic, article or word on the list's own answers, which Claude chose; a topic page counts
  only when a right verse stands beside it. The page check fails if the score drops below 94 (raised from 86 on 2026-12-22, at a score of 97). What the score does
  **not** say: these are the right verses, not a written answer. Written answers are Step 5.
  Commentary search covers the site's own commentary and the summaries of the older commentators. The older
  commentators' full text (296 MB) is not indexed.
- **Still weak:** questions whose subject is not one word ("how do I know God's will for my life", "will we know each
  other in heaven"). Step 5's answers are the cure.

### C. The reader — Useful, close to strong
Reading, versions, Compare, Apocrypha, notes on the page, audio.

- **Good:** clear type, footnotes, words and names that open explanations, two versions side by side,
  six public-domain translations, commentary or interlinear beside the text.
- **Gaps**
  - The red letters (Step 0).
  - The chapter box is **blank** after opening a passage by link, on computer and phone.
  - On a phone the first verse begins about two thirds of the way down the first screen; controls fill the space above it.
  - The note panel is open by default and takes a third of the width, even with no notes.
  - "Jon 3" opens Jonah without a word; a reader who meant John is not asked.
  - Apocrypha opens at Genesis 1 in the Douay-Rheims, not at the Apocrypha.
  - Compare has no site menu.
  - The page has no main heading, which screen readers rely on.
- **Improvements:** red letters by phrase, not by verse; fix the chapter box; one compact phone toolbar;
  a plain reading view (text only, whole book) beside the study view; open the Apocrypha on Tobit with a
  line on who receives these books.
- **Other languages** (added 2026-12-16): the reader in 16 other languages, with parallel passages, titles and
  headings in the chosen language. Built, but held back: it is not on GitHub, the live site or the box, and
  goes there only when the owner has tried it and approves.

### D. Passage Study and the Desk — Useful
The study drawer, the Passage Study panel, the linked multi-panel Desk.

- **Good:** this is the nearest thing to a guided study: outline, speakers, key words, places, setting,
  cross-references, echoes, commentary by section. All but five chapters (all in Proverbs) have section headings.
- **Gaps**
  - Wrong speakers and wrong places (Step 0). These are the facts a beginner cannot check.
  - Passages open as a list of everything found. Nothing says what matters most.
  - Key words are ranked by count, so John 3 leads with "God", "come", "say" and "is"; "believe" and "born" come fifth and sixth.
  - The Desk is powerful but asks the reader to build their own layout.
- **Improvements**
  1. **A guided path** for any passage: Read · Observe · Words · Compare · Hear the church · Apply · Save.
     It uses what exists and adds three or four questions at each stop.
  2. Rank key words by how unusual they are in this passage.
  3. Ready-made Desk layouts by purpose: Read, Word study, Sermon or lesson, Compare versions.
  4. Spell out the side labels.

### E. Answers — Weak
4,916 "What does the Bible say about…?" pages from Nave's Topical Bible.

- **Good:** fast, plain, honest about its source; every verse opens the study tools.
- **Gaps**
  - The pages **answer nothing**. They list verses in Bible order, with no summary. Divorce opens on
    Exodus 21:7; the words of Jesus come far down.
  - 1,360 topics rest on a single verse. Many are only names.
  - The index is a flat A–Z. Someone in grief or doubt has nowhere to begin.
- **Improvements**
  1. Pick about 150 questions people really ask. For each write a short answer: the plain teaching, the
     key passages in a sensible order, where faithful Christians differ, and where to read more.
  2. Put key passages first on every other page.
  3. Group the index by need: God, Jesus, salvation, the Christian life, suffering, family, the church, last things.
  4. Leave one-verse name pages to Biblepedia.

### F. Commentary — Strong
The Cloud of Witnesses, its synthesis, context, original-language and Christ notes, expositions, the *Biblical Illustrator*.

- **Good:** about 200,000 attributed comments; every chapter has a synthesis that names who said what and
  shows disagreement. The repaired John 3 reads like a careful teacher.
- **Gaps**
  - The source is labelled **"Cloud of Witnesses — Church Fathers"**, but most of it is from Protestant
    writers of the 1500s to 1900s. In the Old Testament Augustine appears only on the Psalms.
  - The OT averages 5.6 comments a verse, the NT 9.5. Spurgeon is on the Psalms alone.
  - Augustine appears twice on John 3:1, once without date or tradition. Augustine and Chrysostom each go by two names in the data.
  - "Reformed" is the label for most voices. Readers cannot filter by age or tradition.
  - New commentators are not yet in the synthesis (known; theology session, book by book).
- **Done 2026-12-16 (theology):** the label corrected, the voices grouped by era, the doubled names merged.
- **Improvements:** ~~correct the label and merge the doubled names~~; a short "start with this" comment for each
  passage; filters by era and tradition; continue the synthesis refresh; then add Fathers on the Old
  Testament. Content work belongs to the theology session.
- **Done 2026-12-21 (theology, Step 8 item 3):** the Fathers' own comments on Old Testament passages, from the
  Church Fathers source (human translations, checked against the edition), are now in the Cloud of Witnesses with
  their work and edition: Gregory the Great on Job (134 verses before, about 976 now, from the clean Library of
  Fathers text), Hippolytus on Genesis, Proverbs, the Song, Isaiah and Daniel, Origen on Ezekiel, Dionysius on
  Ecclesiastes, Gregory of Nyssa and Theophilus on Genesis, Julius Africanus on Daniel, Hilary on the Psalms
  (`scripts/import-commentary-sources.py`, reader `fathers`). Verses only quoted in other works stay in the Church
  Fathers source. No more public-domain human translations of Old Testament commentaries were found in the
  2026-12-16 survey. Gregory's prefaces to the books of the Morals exist only in OCR text and were left out of the
  catena; they stay in the library copy.

### G. Connections — Useful
Cross-references, echoes, parallels, Old Testament in the New.

- **Good:** 341,000 cross-references reach 94% of verses, ranked by strength. 8,219 echoes come with a written reason.
- **Gaps:** a fifth of all echoes belong to John and Romans. Psalms has 3 a chapter, Hosea 2.6. Echoes are labelled
  with 14 overlapping types ("type/typology", "quote/quotation/citation", "shadow/foreshadow"). Cross-references
  give no reason for the link.
- **Improvements:** reduce to six clear types; show the top five links with their text first; fill echoes where
  the NT quotes the OT most (Psalms, Isaiah, Deuteronomy, the Minor Prophets); show the two passages side by side.

### H. Studies — Useful, thin
Book treatments, topical studies, study guides.

- **Good:** Romans has an introduction, argument, people, words and commentary with sources named. The 18 topical
  studies are substantial (Christology alone has 100 verse links).
- **Gaps**
  - Full treatments exist for **5 of 66 books** (Psalms, Romans, Philemon, Hebrews, Revelation). No Gospel, nothing from the Law or Prophets.
  - They are for reading. There are few questions, no pages to fill in and nothing for a group.
  - The topical list has no order: Korah's Rebellion stands beside Christology.
  - The key verse on the Romans page is a bare reference, without its text.
  - "Full Treatment" and "Study" are not explained.
- **Improvements:** order the next books by use: **John**, Mark, Genesis, Ephesians, James, Isaiah. Add questions, a
  leader's page and a print version to each. Group topical studies by subject with a suggested order.
  Check doctrine and history in all 18.

### I. Maps and timeline — Weak until Step 0, then useful
- **Good:** 16 maps with explanation and verses; 900 located places; a moving map of Bible history; Bible and church timelines.
- **Gaps**
  - No background (Step 0). Even when it worked, it needed the internet, so **it has never worked offline**.
  - Galilee, Samaria and Judea are drawn as rounded blobs.
  - Dates such as Creation "c. 4000 BC" are printed as fact, with no note that Christians differ.
  - Church history has 46 events, mostly Western after AD 500. The Eastern, African and Asian churches appear
    after that only in the splits with Rome, Carey's mission and one entry on "Global Christianity".
- **Improvements:** **our own map background**, drawn from public-domain geography (coast, rivers, hills), stored on the
  site. It needs no key, works offline and on the box, and shows no modern roads or borders. Then better region
  shapes, a dating note on each era, and more church history outside Europe.

### J. Biblepedia and dictionaries — Useful
- **Good:** 4,594 articles of our own plus five large encyclopedias, dictionaries and Torrey.
- **Gaps:** our articles are short (the Capernaum page is about 1,900 characters) and only 9 have sections. The page says "4,600+ articles" and does
  not say that about 41,000 encyclopedia articles are there as well. Old works' outdated views are not flagged.
- **Improvements** (widened by the owner, 2026-12-16: "a strong look at the Biblepedia", with "articles on pretty
  much everything")
  1. **A true subject list first.** Gather every headword from our own articles, the five encyclopedias, the
     dictionaries, Nave and Torrey; join the ones that mean the same thing; mark what has a good article, a
     thin one or none. This shows how large "everything" is before any writing starts.
     **Done 2026-12-16.** `data/biblepedia/subjects.json` joins 71,792 headwords into 43,097 subjects and marks each
     good, thin, section, none or pointer (good and thin measure length only, not quality). 1,392 articles are thin.
     950 Bible subjects and 960 church history subjects have 200+ words in the old dictionaries but no article of
     ours. **The missing Bible subjects are done (2026-12-16, c2d1b5cc5):** 194 articles written, 185 titles forward to an
     article that covers them, 9 left to the modern questions. 93 of the 194 are complete but short, so the thin
     list was 1,524. Fifty of the largest short ones are rewritten (2026-12-16, f7464bb34); the owner approved the other 1,474 on
      2026-12-19 (B - Biblepedia). Of 47 live doubled pairs, 33 are merged and 14 stay apart because they are different subjects; 32 folded
     subjects that had dropped out of search are findable again, and old addresses forward. Report:
     [biblepedia-subjects.md](biblepedia-subjects.md). A draft list of 88 modern questions is in
     [modern-questions.md](modern-questions.md); its "Christians differ" notes are from general knowledge, not yet
     checked against the churches' own statements. Waiting for the owner: edits to that list and its six decisions,
     and how far to write from the subject list.
  2. **One page per subject**: our article first, then every older work's article on it, each with its date and
     point of view.
  3. **One shape for every article**: what it is, why it matters, key passages, history, what is disputed, read more.
  4. **Write in order of use**: the 200 most-linked, then people, places, books, doctrines and events of the Bible,
     with its customs, objects, plants and animals; then church history and worship; then modern questions.
  5. **Every article rests on named sources** held on the site, and every Bible reference is checked by script.
     A subject with no good source gets a short entry that says so, not a guess.
  6. Flag outdated views in the old works.

### K. Library — Strong
- **Good:** 347 works with a "Start here" list, reading level, summaries and Christian responses to critics.
- **Gaps:** the opening screen is four narrow columns starting with Plato, sorted by year. On a phone the list is below
  a long introduction. Very small type in many places. No path by subject ("read on prayer"). Known text faults are in TODO.
- **Improvements:** open with subjects and reading paths; keep the columns for advanced use; let a passage in a
  work be noted and linked; finish the open items in
  [library-quality-and-expansion.md](library-quality-and-expansion.md).

### L. Practice and personal tools — Useful
Today, plans, devotionals, memory, journal, notes, bookmarks, progress.

- **Good:** no account, all data stays with the reader, export and Drive backup, eight plans, spaced repetition.
- **Gaps**
  - A first-time visitor is told they are on **day 349 of 365, 0%, "CATCHING UP"**, for a plan they never began.
  - Progress, Discipline, Today, Bookmarks and My Study are five menu entries for one subject: my own record.
  - Memory starts empty, with no suggested verses.
  - Notes are kept by verse. There is no place for a whole study, lesson or sermon.
- **Improvements:** start plans when the reader starts them; a starter set of memory verses; a **study notebook** that gathers
  passages, word studies, quotations and notes and prints cleanly; one "My Study" home.
- **Built 2026-12-21 (Step 11):** all of these, plus catching up on a plan, disciplines that tick themselves, a history
  calendar and a natural reading voice. See Step 11 in section 4.

### M. Foundations — Useful
Speed, phones, accessibility, offline, trust.

- **Good:** pages open quickly and no page scrolled sideways on a phone; no script errors on the pages opened; every
  control checked had a name; AI use is stated openly.
- **Gaps:** type below 11 pixels on most study pages (777 pieces in the Library); many touch targets under 24 pixels;
  menu headings too pale in light mode (3.5:1, the standard is 4.5:1); the reader, Passage Study, Desk and word
  pages lack a main heading; the original-language pages lack a main landmark too. **No check would have caught
  the broken maps**, which have been down since September.
- **Improvements:** a small automatic browser check of twelve key pages in `validate.yml`, plus a weekly check of the
  live site; minimum type size and contrast; headings; `_source` fields (open in TODO).

### N. The original-language Bible, and learning to read it — New (owner, 2026-12-16)
A full beginner's course in biblical **Greek, Hebrew and Aramaic**, inside the site: from the alphabet to reading
the Bible in its own words.

- **What we have:** flashcards with spaced repetition (kept on the word page when the workshop is retired;
  saved decks carry over), short meanings for every word, both lexicons, and Step 1's word-by-word text. **There are no
  lessons, no grammar tables and no graded reading.** The workshop's old primers are machine-written, unchecked
  and doubtful in places, so the course is written fresh and does not use them.
- **What the word data gives:** every Greek, Hebrew and Aramaic word with its form and parsing, from the BSB
  Translation Tables. Two limits: they name Aramaic verb stems with Hebrew names ("Qal" for Peal), which the course
  must correct; and our files do not yet mark which words are Aramaic, though the source does. 17 verses that are not
  in the tables (such as John 5:4) have no parsing.
- **The Bible in its original languages** (owner, 2026-12-16). Today the Greek and Hebrew appear only under or beside
  the English, word by word. They become versions of their own, read in the reader like any other:
  1. *Old Testament:* the Hebrew, with its Aramaic chapters marked. *New Testament:* the Greek.
  2. Alone as running text, or side by side with any English version, verse by verse.
  3. Tap any word for its meaning, form and parsing in plain words. Vowel points and accents can be hidden.
  4. Linked to the course: words already learned look plain and new ones are marked, so a learner sees how much
     of a chapter they can read. Lessons open the real chapter, not a copy.
  5. Later: the Greek Old Testament (Septuagint), which the New Testament writers often quote, and a second Greek New Testament
     text, so the places where manuscripts differ can be seen.
  6. Name each edition and its licence on the page. Choose the editions when this part starts, so that the text matches the
     word data from Step 1.
  7. The right-to-left layout already built for the other languages (3d) can be reused.
- **What it teaches**
  - *Letters and sounds:* reading aloud, writing the letters, vowel points and accents.
  - *Words:* the most frequent first. A few hundred words cover most of the running text of each Testament.
  - *Greek:* the article, noun cases, adjectives, pronouns, prepositions; the verb by tense, voice and mood;
    participles and infinitives; how sentences are built.
  - *Hebrew:* nouns, the construct chain, attached pronouns; the verb by stem and form; weak verbs; how stories
    and poetry are told.
  - *Aramaic:* taken after Hebrew, as what is the same and what differs. The Bible's Aramaic is small (parts of
    Daniel and Ezra, one verse of Jeremiah, two words in Genesis), so it can be read in full.
- **How it teaches: by reading.** Each lesson gives a few words and one idea, then a story that uses only what has
  been taught.
  1. *Children's stories:* very short, with pictures and much repetition.
  2. *Fiction:* longer tales, using existing ones before writing our own: Aesop's fables in Greek, Berechiah
     ha-Nakdan's fox fables in Hebrew, the story of Ahiqar in Aramaic.
  3. *Bible verses:* single verses early, as soon as one can be read whole; then passages; then whole chapters
     (John 1, 1 John, Genesis 1, Ruth, Jonah, Daniel 2–7).
- **Stories we can draw on** (terms read on each site's own pages, 2026-12-16; read again before use)

  | Source | What | Terms |
  |---|---|---|
  | [Project Ben-Yehuda](https://benyehuda.org/page/about) | Hebrew with vowel points: Berechiah's fables (medieval), Bialik's legends for children | Works marked public domain are free for any use; check each work |
  | [Lingua Graeca Per Se Illustrata](https://seumasjeltzz.github.io/LinguaeGraecaePerSeIllustrata/) | Ancient Greek, a graded story for beginners | CC BY-SA: credit, and share our version on the same terms |
  | [BiblicalHebrew.com](https://biblicalhebrew.com/creative-commons/) | Eight Bible stories as Hebrew cartoons (video) | Generally CC BY-NC-SA; check each one |
  | [Davidson's *Introductory Hebrew Grammar*](https://archive.org/details/introductoryhebr0000davi_w1b2), 22nd ed. (1923), and its [answer key](https://archive.org/details/keytoexercisesin0000mcfa) (1924) | Graded biblical Hebrew sentences with answers | Public domain in the United States |
  | [coursekit](https://github.com/fatihd/coursekit) | 659 short Hebrew sentences in teaching order, each form found in the Hebrew Bible or Davidson; the same for Greek after Machen | Terms differ by part (code MIT; lesson text CC BY-SA; word data CC BY or CC BY-SA). Read the part's own licence file before use |
  | [hebrew-book](https://github.com/ninjaaron/hebrew-book) | A biblical Hebrew textbook with exercises from the Bible's own sentences | CC BY-SA 3.0 |

  We do not ask anyone for permission: only works already free to use (owner, 2026-12-16). No openly licensed picture
  stories in biblical Hebrew have been found, so the first Hebrew children's stories are written for the course, as the
  Greek ones were, with Davidson's sentences as the pattern. Ben-Yehuda's tales serve the fiction stage.

  Medieval and modern Hebrew differ from the Bible's in words and verb use, so those texts need adapting or come
  late in the course, labelled for what they are. The two share-alike licences cannot be mixed in one story.
- **Practice:** tap any word for its form in plain words; build-the-form and fill-the-gap exercises; tables that
  fill in as they are learned; daily review; progress kept with the reader's other data. Works offline.
- **Keeping it correct.** No teacher of these languages will check the stories, so the method must:
  1. Every word form in a story must be found in, or built by rule from, a checked table of forms. A script refuses
     any other.
  2. Sentences follow patterns found in the Bible or another ancient text, and each story lists them.
  3. Stories written for the course are labelled as ours, so nobody takes them for ancient texts.
  4. Grammar follows standard public-domain grammars, named in each lesson. Confirm the licence of every source
     before use.

### O. Notes, highlights and snippets — New (owner, 2026-12-16)
One system for the Bible reader and the Library, and later for Biblepedia and the studies.

- **What we have** *(read from code):* in the Bible reader, notes, tags and ten highlight colours, but only for
  **whole verses**. In the Library, the place where you stopped and "mark as read", but **no notes, highlights or
  saved passages at all**. Notes sit in several separate stores (verse, study desk, word, map place, sermon).
- **Improvements**
  1. **Select any words** in the Bible or a Library work, then: highlight, note, save as snippet, copy with its source.
  2. **Snippets keep their source**: work, author, section and a link back to the exact place.
  3. **One notebook** for everything saved: search it, sort by passage, work, tag or colour, group it into a study or
     lesson, print or export it.
  4. A margin mark wherever something was saved, and a list of one's own notes beside the text.
  5. Bookmarks inside Library works.
  6. Highlights still find their place after a text is corrected, by remembering the words and not only the position.
- **Before building:** everything is kept in the browser's small local store, commonly limited to about 5 MB.
  Snippets will outgrow it, so move to the browser's database first, carry every existing note across, and prove
  that backup, restore and Google Drive sync still work. **No reader may lose a note.**

## 4. The plan, one aspect at a time

**Order.** First what is broken or untrue. Then what most limits real study. Then what adds breadth.

| Step | Aspect | Why here | Done when |
|---|---|---|---|
| **0** | **Repairs** (the eight faults) | Readers are being misled now | All eight are gone on the live site and the box; the browser check guards them |
| **1** | **A. Original languages** | Weakest at something every serious reader needs; D and G build on it | John 3:16 reads in Greek order with parsing in plain words; lexicon names are true |
| **2** | **B. Search and finding your way** | Opens up everything already built. **Built 2026-12-16** | A target set from what the site can answer today is met; the 90-in-100 goal is measured after Step 5, when the answers exist |
| **3** | **C. Reader, K. Library, O. Notes** | The pages used most, and one notes system serves both | See 3a–3d below |
| **4** | **D. Passage Study and Desk** | Turns tools into a way of studying. **Built 2026-12-19:** a "Study this chapter" button in the reader's bar (on a phone, the first chip above the chapter); Passage Study opens with one line saying what to do, and "Your notes" comes straight after the key words; the notes are a note in My Study ("John 3"), old passage notes moved in, saved as you type and when you leave; My Study opens them again with only the study panel; a Bible panel on the Desk opens at the last passage read. Used as a reader: John 3, read, study, write, My Study and back, on a computer and a phone. Checked by check-pages --study (the path, and five linked Desk panels: two Bibles, Passage Study, map and Word Dossier follow; an unlinked one stays) **2026-12-22, the owner's go: improvement 1, the study path** (Read · Observe · Words · Compare · Hear the church · Apply · Save: a line on what to do, three or four questions and buttons to the sections and tabs that answer them at each stop; the questions can be put in the notes; the stop reached is kept per chapter). **Improvement 2 the same day:** key words ranked by how unusual they are in the passage (John 3 now leads with *born* and *believe*; Aramaic chapters measured against the Bible's Aramaic). **Improvement 3 the same day:** ready-made Desk layouts (Read, Word study, Sermon or lesson, Compare versions) in the Desk's toolbar, opening at the last passage read with their panels linked. **Improvement 4 the same day:** the side tabs in whole words (Summary, Commentary, Versions, Biblepedia). All four improvements are built. | A beginner can take John 3 from reading to a saved page in the notebook along one path; the Desk's linked panels tested |
| **5** | **E. Answers** | Most visitors come with a question. **88 of about 150 written and live 2026-12-16 (the modern questions). The owner, 2026-12-19: "a great voice"** **2026-12-19: about 62 classic questions (God, salvation, prayer, suffering, last things) assigned to B - Biblepedia, doctrine checked by N - theology. Pages: key passages already lead every topic page; the index now opens with Topics by need (eight groups, data/topical/needs.json); 549 people and places named once in the Bible are left to Biblepedia (src/lib/answers-handover.mjs: their pages show the verse and send the reader to the article, out of the A to Z and the sitemap)** | 150 real answers written and checked; 90 of the 100 test questions put a right passage, answer or study in the first three results |
| **6** | **H. Studies** | Needs 1–5; depth for groups. **Piece 1 built 2026-12-20:** /studies/ is built from data/books-content.json: three kinds explained in a line each (group guide, Full Treatment, book guide), a card per book listing what exists, and the 18 topical studies in six numbered groups (topical_groups). Group guides can now be data (data/study-guides/<slug>.json, drawn by src/pages/study-guides/[guide]/): John, 10 sessions, written by hand, doctrine-read by N - theology (five edits made), with a leader's page (aim, opener, a note per question, close, a 75-minute plan) and a print version (assets/css/study-print.css: a session per page, ruled lines after each question). The four older guides and every Full Treatment print too; a Full Treatment prints its key verse in full from the BSB. scripts/check-study-guides.py (in validate.yml) holds every curly quote to the BSB's wording and every reference to a real passage. **Piece 2 built 2026-12-20:** group guides for Mark (11 sessions), Genesis (13), James (6) and Isaiah (12), each with a leader's page and a print version, each doctrine-read by N - theology and corrected (where Christians differ, the guides name the positions instead of giving one as the church's answer). The local model (gemma3:12b) drafted outlines first, but its drafts could not be corrected line by line (misquotes, wrong verses, generic notes), so every session was written by hand; the drafting was stopped at 33 of 42 sessions. Done when is met: John and five more books (Mark, Genesis, James, Isaiah, with Ephesians already there), each with questions and a print version. **Piece 3 built 2026-12-20:** leader's pages for the four older hand-built guides (Ephesians, Romans 1–8, Sermon on the Mount, Psalms) from data/study-guides/leader/, their questions checked against the pages, notes doctrine-read by N - theology (one edit). N - theology checked the 18 topical studies for doctrine and history (a2cdc1a48). Step 6 is done. | John and five more books, each with questions and a print version |
| **6b** | **H. Studies for every book** | The owner, 2026-12-20: complete the study guides, leader guides and overviews for all Bible books. On 2026-12-20, 9 books have a group guide with a leader's page and a print version (John, Mark, Genesis, James, Isaiah, Ephesians, Romans 1–8, Matthew's Sermon on the Mount, Psalms), and 3 have a book overview (Psalms, Matthew, Ephesians). Written by hand, with quotations held to the BSB by scripts/check-study-guides.py and doctrine read by N - theology before anything goes live (local-model drafts proved unusable in Step 6). Order by use: the Gospels and Acts, then the letters, the Law, the Prophets, the rest. Shorter books (Philemon, Jude, Obadiah) may have 1–3 sessions. **Review first (2026-12-21):** before more guides are written, the nine are held to Bible-study teaching practice (pacing, the kinds and order of questions, maps and charts that the questions use); the findings and six proposed changes are in docs/plans/study-guides-teaching.md; the owner approved changes A–F the same day (recorded in docs/agents/study-guides.md), and every live guide now uses that shape. **Owner from 2026-12-23: N - Bible Study** (David moved them here from the search work that day). (1) A Full Treatment for every book, drafted by Sonnet helpers (two at a time) and read by N - Bible Study, with N - theology reading the doctrine: John first, then the Gospels and Acts, then the letters; each Old Testament book waits until the second Step 8 summary refresh has finished it. (2) Group guides written by N - Bible Study: 1 and 2 Corinthians, 1 and 2 Thessalonians, then 1 and 2 Timothy and Titus. Lane guide: docs/agents/treatments.md; checker: scripts/treatments/check.py. | All 66 books have a book overview and a group guide with questions, a leader's page and a print version |
| **7** | **J. Biblepedia** | The owner wants articles on nearly everything | The subject list is true; the first 200 articles are enriched; every subject on it from the Bible, church history and modern questions has a sourced article |
| **8** | **F. Commentary** | Already strong; refresh is under way | Labels true, voices filterable, synthesis refreshed |
| **9** | **I. Maps and timeline** | The background is repaired in Step 0. **Done 2026-12-20:** every map draws its regions from data/maps/regions.json (no rounded rectangles left; new shapes for Samaria, Judea, Roman Syria, Yehud, Persian Samaria, the Ptolemaic and Hasmonean kingdoms and others; two wrong regions fixed). Each era of the Bible timeline has an "About these dates" note naming the main views. The church-history timeline gained 22 entries from Africa, Asia and the East (68 in all). The owner asked for the seats of the churches and church history on maps: two new maps, "The Churches Today" (30 seats in five families) and "Church History: Where It Happened" (50 places linked to the timeline), on a new whole-world background sheet. All text read by N - theology. **Next (the owner, 2026-12-21): our own map engine.** Maps blur when zoomed in and name no major places: the background is four fixed pictures (sharp only to zoom 6 outside the Levant) carrying 13 names. Three steps, measured and written in docs/TODO.md: (1) our own tiles, sharp to zoom 12 across the Bible world and 15 around Jerusalem, offline and on the box; (2) place names on the background from data/maps/places.json, major places first; (3) our own map code in place of Leaflet, which is removed last. Lane: B - Biblepedia. | Better regions, dating notes, wider church history; then sharp maps at every zoom with place names, on our own code |
| **10** | **G. Connections** | Uses the new word data. **Done 2026-12-20:** connection labels point the right way, in six types (0cd2b0163); every echo has its return link and cross-references give their reason (6013a1e0e); an opened connection shows both passages side by side (b0abf1d22); quotation and fulfilment cards say how the New Testament uses the passage, with the Septuagint line in Brenton's English (3185a1345); 274 more NT quotations of the OT explained, 335 in all, drafted by a local model, corrected by hand, read by N - theology and marked AI-assisted (f29163911) | Six types; NT quotations of the OT fully explained |
| **11** | **L. Personal tools** | Gathers the fruit of the rest. **Built 2026-12-21, six items the owner approved:** (1) plans start when the reader starts them, with ways to catch up: spread the missed days, pick up from the first one, or mark them read elsewhere (955b084ff); (2) one My Study home at /notes/ (today's reading, disciplines, memory verses due, journal and sermon notes, bookmarks, progress, history, then the notes), the menu's Practice reduced to Today and My Study, and disciplines that tick themselves: a chapter is read when its end is reached after 30 seconds, a plan day when its chapters are, the devotional after about 20 seconds on screen, memory on the first rating (b56b02e71; it also mended the Mark chapter button, which had never shown, and stopped chapters counting as read on opening); (3) history rebuilt as a month calendar with streaks and hand ticks (412a29996); (4) one notebook: gratitude, sermon notes and fasts join prayers and reflections (a42ed2488); (5) 48 starter memory verses in six groups, read by N - theology (062b07ca5); (6) reading aloud: dependable device voices, Listen on Today, and a natural voice (Kokoro, about 113 MB, downloaded once from the site itself, no outside requests) (6ee563284). Audio tested by machine on a computer; the owner's own test on a computer and a phone is still to come | One "My Study" home; plans start when started; audio tested |
| **12** | **M. Foundations** | Checked in every step; finished here. **Done 2026-12-21:** every page meets the standard (type, contrast, a main heading, a main landmark, 24px buttons), held by 173 checks in four views, with menus, dialogs and panels measured open; offline use is tested on every push; the whole site downloads by category from the Settings page (dfc4441cc, ab9927ce5, 948a7a8a2, 8b6f14b69; closed in 979ac7998). | Type, contrast and headings meet the standard on all pages; offline use tested throughout |
| **13** | **P. Apologetics** | Owner-approved plans, 2026-12-21, and an adversarial review the same day. **Scheduled: the first edition of 42 pages** ([apologetics-first-edition.md](apologetics-first-edition.md)): a hub, the core case, the resurrection, eight root heresies, three movements and faiths, doubt, and six pages on the gospel and sharing it ([evangelism.md](evangelism.md), the evangelist's work, added by the owner). Pages are listed once in [apologetics-pages.md](apologetics-pages.md) (201 lines). The wider plans (heresies and movements, modern debates, eleven further sections, a treatise, visuals, 104 Library works) are the map and are not scheduled until the owner has read the first edition. Lane guide: [docs/agents/apologetics.md](../agents/apologetics.md). | The apologist; B - Mgr assigns what touches other lanes |
| **14** | **E + J. Answers become Biblepedia Questions** | The owner approved, 2026-12-22 (as reported by N - Bible Study, who builds it). **Piece 1 (pages and code):** the 179 written answers move to /biblepedia/q/<slug>/ as Biblepedia articles labelled "Question" (subject article, key verses, linked pages, sources); every /answers/<slug>/ of a written answer becomes a small page sending the reader there; Biblepedia gains a Questions category in the 18 answer groups, and concept articles a card with their question; search and the site page list use the new addresses, and a Biblepedia-scoped search includes Questions. The answer text stays where it is: data/answers/written.json, docs/plans/answers/*.txt and scripts/add-answers.py remain the apologist's; diagram files stay with the diagrams lane. **Later pieces, each its own push:** Nave verse lists fold into their matching articles; the 33 subjects with both an answer and an article lose their repeated sections, read first by N - theology. B - Mgr tells the apologist when piece 1 is on the box. **Piece 1 live 2026-12-22** (N - Bible Study): 179 Questions and the two hubs under /biblepedia/q/, a Questions tile first on the Biblepedia home, a question card on 117 articles (one question: its short answer; several: a list), a preview of linked pages on a Question page, and the old /answers/ addresses forwarding; the addresses live in src/lib/questions.mjs. /answers/ is now the Topics page. **Piece 2 live 2026-12-22** (N - Bible Study): the verse lists of 3,088 topics now sit in a Verses section of 3,098 articles (`/biblepedia/<id>/#verses`: the main verses written out, every list in full up to 400), and their old /answers/<slug>/ pages forward there (src/lib/topic-fold.mjs, topic-verses.mjs); about 1,800 topics with no article keep their page. **Piece 3 done 2026-12-23, without cuts:** the 31 subjects with both a Question and an article (33 was a looser count) were measured, and outside quoted Scripture almost nothing repeats (2 article sections over 15% shared phrases), since the article describes and the Question argues. N - theology read all 31 pairs for agreement instead: 2 clashes (Baptists on the Supper, Lutherans on free will) and 6 other fixes applied to 6 answers and 3 articles (see docs/agents/apologetics.md). Step 14 is complete. | Every written answer reads as a Biblepedia Question at its new address, the old addresses forward, and search finds them there |
| **beside** | **N. Original-language Bible and course** | Long, and separate from the other pages | See below |

**Step 3 in four parts**

| Part | What | Done when |
|---|---|---|
| **3a** | Reader repairs and the phone layout; the site-wide standard for type size and contrast, used by every later step. **Done 2026-12-16:** all eleven items; the standard (nothing under 12px but 11px marks, contrast 4.5:1, a main heading, 24px buttons) is now measured by `tools/check-pages.mjs` | First verse visible on a phone without scrolling; reader faults cleared |
| **3b** | Notes, highlights and snippets, with a simple notebook. **Built 2026-12-16 (N - Bible Study).** Select any words in the Bible or a Library work to highlight, note, save or copy them with their source; My Study holds everything in one list, with search, studies, print, text download and backup. Notes are kept in the browser's database (`notes-db.js`), with a second copy of verse notes where they were before. Marks are found again by their words after a text is corrected (`anchor.js`). Checked on the built site: old notes, cleared and full storage, backup, restore and a browser without a database. *2026-12-19: Google Drive sync removed at the owner's request; in its place a sync folder (`folder-sync.js`): the reader chooses a folder that OneDrive, Dropbox or iCloud Drive copies, and the site keeps `kbs-study.json` there, joining notes from both sides and taking other changes key by key (checked against a stand-in folder; Chrome and Edge on a computer only).* A mark in one Bible version shows in another only as an underlined verse number. *2026-12-22: marking words in the two-version table built: each column shows the marks of its own version, and words chosen in a column are marked in that column's version (page check "Marking words in the Bible", the table part).* | Words highlighted in John and in a Library work both appear in the notebook and survive backup, restore and Drive sync; no old note lost |
| **3c** | The Library: opens by subject with reading paths; text faults closed. **Built 2026-12-16 (N - Bible Study).** The page opens with one search box (subjects, titles, writers) and 18 subjects; each has its own page, `/library/subjects/<id>/`, with five to ten readings, a line on why, the time it takes and a link straight to the chapter (`data/library/paths.json`, checked by N - theology and by `scripts/update-library-paths.py --check`). The four columns are folded under "Browse all works" and old addresses still open them. Fourteen works that had lost chapters are complete again (Law, the *Cloud*, Benedict, Murray's *Deeper Christian Life*, the *Exercises*, *Holy Living*, Leo's *Tome*, Cyril, *Cur Deus Homo*, the Small Catechism, Tertullian's *Apology*, *Religious Affections*, *Rerum Novarum*, Trent), the Savoy Declaration is whole, headings are mended in a dozen more, and nine works that are only parts now say so. The site search knows the sections of all 347 works, not 158. Not done: *Divino Afflante Spiritu* (no public-domain text found) and Kuyper (no clean text found), both still labelled | A newcomer finds something to read on prayer in two taps: done, from the Library, on a phone |
| **3d** | The other languages | The owner has tried them and approved |

**The language course** starts when Step 1's word data is finished, and runs beside the later steps.

| Part | What | Done when |
|---|---|---|
| **N0** | The Hebrew, Aramaic and Greek Bible as versions in the reader. **Built 2026-12-16** | John 1, Genesis 1 and Daniel 2 read as running text, alone and beside the BSB, on computer and phone; every word opens its form and meaning |
| **N1** | A trial: the Greek letters, about ten lessons and the first children's stories. **Done 2026-12-16:** the owner likes the stories and asked for the full course | The owner has worked through it and approved the way it teaches |
| **N2** | Greek, full course: 45 lessons, ending with 1 John read whole. **Done 2026-12-16, live at /learn/greek/** | A learner who finishes can read 1 John with help only on rare words |
| **N3** | Hebrew, full course: 50 lessons, ending with Jonah and Ruth read whole. **Done 2026-12-16, live at /learn/hebrew/** | The same for Ruth and Jonah (about 85–90% of each chapter's words known; Jonah 2, a psalm, 68%) |
| **N4** | Aramaic, after Hebrew | The same for Daniel 2–7 |

**Biblepedia's subject list** (J, point 1) was made early, so that the owner sees the size of the job before Step 7.
**Done 2026-12-16;** see J, point 1. No articles have been written from it yet.

**How each step runs**

1. A closer look at that aspect, including what this evaluation did not test.
2. A short list of changes for the owner to approve or strike.
3. Build in small pieces. Each is validated, published, put on the box and checked in the browser.
4. Use it again as a reader would, then record the result here.

**Who does what.** N - Bible Study owns tools, pages and checks. New sources, synthesis and doctrine belong to the
theology session. Bulk writing uses local models unless the owner approves another for that job.

## 5. Decisions for the owner

| # | Question | Recommendation |
|---|---|---|
| 1 | Map background: our own, or a free CARTO key? | **Done in Step 0: our own.** A key would sit openly in the page, could be withdrawn again, and does not work offline. |
| 2 | Until real lexicons are in: relabel or hide "Thayer" and "BDB"? | **Done:** relabelled, and the real works are in. |
| 3 | Answers state doctrine. Whose voice? | **Decided 2026-12-15:** a short plain answer drawn from the verses, then a note where Christians differ. Plain shared Christian teaching, with differences between traditions named fairly. The owner reads the first ten before the rest are written. **Added 2026-12-16:** the answer is the strong historic Christian one, stated first. A group that approves what Scripture calls sin is not listed as a Christian view; "where Christians differ" is only for disputes among those who hold to Scripture. The full rule is at the top of [modern-questions.md](modern-questions.md) and guides the Answers too, with its decision 7 (the office of pastor is for men). |
| 4 | Is the order right? | **Decided 2026-12-15:** Answers before Studies. Revised 2026-12-16, as above. |
| 5 | How wide is "everything" in Biblepedia? | **Decided 2026-12-16:** everything in the Bible, church history, and modern questions. |
| 6 | Which pronunciation does the course teach? | **Decided 2026-12-16: the most common.** Greek: the Erasmian sounds used in most seminaries, where each letter has its own sound. Hebrew: the modern Israeli sounds. |

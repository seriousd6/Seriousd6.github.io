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
> **Step 0, the eight repairs, was done on 2026-12-15** (see the end of section 1). Steps 1–13 wait for the owner.

## 1. The headline

The site has far more material than most free Bible study sites, and it treats its commentary with
care. Its weak point is that **the tools in front of the material are less reliable than the
material**. A reader who trusts a label, a map or a word study can be let down or misled.

Eight faults should be repaired before anything is improved (Step 0):

| # | Fault | Evidence |
|---|---|---|
| 1 | **Every map background reads "API KEY REQUIRED".** CARTO stopped serving its raster map tiles without a key on 25 September 2026. | Seen on Maps, Time-Lapse and Passage Study → Places. Biblepedia's and the reader's place maps use the same address *(read from code)*. |
| 2 | **Word Dossier says "Full dossier unavailable"** for words we do have. The page never loads the curated word file. | *agapaō* G25, *pistis* G4102, *chesed* H2617, each opened by link; all three are in `data/translation/phase1.json` or `phase2.json`. |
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
| 6. Answer a question or follow a subject | Search, Answers, Studies, Biblepedia | **Weak for plain questions**, good for a single known word |
| 7. Apply it, remember it, pass it on | Notes, memory, plans, export | **Useful**, but nothing leads the reader from 1–6 to here |

Two gaps run through everything:

- **Nothing leads a person through a study.** There are 18 menu entries and many tools, but no path
  that says "observe, then understand, then compare, then hear others, then apply".
- **Beginners and scholars get the same screen.** John 3 with commentary and interlinear on runs to
  33,000 pixels, and abbreviations such as "SYNTH", "COMM." and "VERS." assume the reader knows.

## 3. The aspects

Ratings: **Strong**, **Useful** (works, with clear gaps), **Weak** (do not rely on it yet).

### A. Original languages — Weak when evaluated; improvements 1 to 5 done 2026-12-16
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
  - No real lexicon stands behind the two lexicon names.
  - Eight Hebrew headwords have wrong vowels, among them *chesed* (חֵסֵד for חֶסֶד), "bless" (H1288) and
    "angel" (H4397).
- **Improvements**
  1. Rebuild the interlinear from the **BSB Translation Tables**, which tie the BSB, our default
     version, to the Greek and Hebrew word by word. The publisher's download page says: "All download
     files are now Public Domain". Confirm on arrival that they carry original order and parsing.
  2. Explain each parsing code in plain words ("he *keeps on* believing: present tense").
  3. Import the real Thayer and BDB, or drop the names.
  4. Replace Strong's shorthand with a clean short meaning everywhere it is shown.
  5. Grow the full word studies by importance: the words people search for and the key words of each book.
  6. Finish Phase 4b of [OL-DESK-PLAN.md](OL-DESK-PLAN.md): remove the retired workshop code.

### B. Search and finding your way — Weak for questions, good for words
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
- **Improvements:** correct the label and merge the doubled names; a short "start with this" comment for each
  passage; filters by era and tradition; continue the synthesis refresh; then add Fathers on the Old
  Testament. Content work belongs to the theology session.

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
- **Gaps:** our articles are short (the Capernaum page is about 1,900 characters) and only 9 have sections. `gaps.json` is out of
  date: it lists 425 subjects to write, and all but six have an article. The page says "4,600+ articles" and does
  not say that about 41,000 encyclopedia articles are there as well. Old works' outdated views are not flagged.
- **Improvements:** enrich the 200 most-linked articles first (who, where, why it matters, key passages, what is
  disputed); refresh the gap list; one page per subject that gathers every work's article.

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

## 4. The plan, one aspect at a time

**Order.** First what is broken or untrue. Then what most limits real study. Then what adds breadth.

| Step | Aspect | Why here | Done when |
|---|---|---|---|
| **0** | **Repairs** (the eight faults) | Readers are being misled now | All eight are gone on the live site and the box; the browser check guards them |
| **1** | **A. Original languages** | Weakest at something every serious reader needs; D and G build on it | John 3:16 reads in Greek order with parsing in plain words; lexicon names are true |
| **2** | **B. Search and finding your way** | Opens up everything already built | 90 of the 100 test questions put a right passage, answer or study in the first three results |
| **3** | **C. Reader** | The page used most | First verse visible on a phone without scrolling; reader faults cleared |
| **4** | **D. Passage Study and Desk** | Turns tools into a way of studying | A beginner can take John 3 from reading to a saved page along one path |
| **5** | **E. Answers** | Most visitors come with a question | 150 real answers written, checked, and found first by search |
| **6** | **H. Studies** | Needs 1–5; depth for groups | John and five more books, each with questions and a print version |
| **7** | **F. Commentary** | Already strong; refresh is under way | Labels true, voices filterable, synthesis refreshed |
| **8** | **I. Maps and timeline** | The background is repaired in Step 0 | Better regions, dating notes, wider church history |
| **9** | **G. Connections** | Uses the new word data | Six types; NT quotations of the OT fully explained |
| **10** | **J. Biblepedia** | Breadth | Top 200 articles enriched, gap list true again |
| **11** | **L. Personal tools** | Gathers the fruit of the rest | Study notebook in use; plans start when started |
| **12** | **K. Library** | Already strong | Opens by subject; text faults closed |
| **13** | **M. Foundations** | Checked in every step; finished here | Type, contrast and headings meet the standard on all pages |

**How each step runs**

1. A closer look at that aspect, including what this evaluation did not test.
2. A short list of changes for the owner to approve or strike.
3. Build in small pieces. Each is validated, published, put on the box and checked in the browser.
4. Use it again as a reader would, then record the result here.

**Who does what.** This session owns tools, pages and checks. New sources, synthesis and doctrine belong to the
theology session. Bulk writing uses local models unless the owner approves another for that job.

## 5. Decisions for the owner

| # | Question | Recommendation |
|---|---|---|
| 1 | Map background: our own, or a free CARTO key? | **Our own.** A key would sit openly in the page, could be withdrawn again, and does not work offline. |
| 2 | Until real lexicons are in: relabel or hide "Thayer" and "BDB"? | **Relabel as Strong's** now; import the real works in Step 1. |
| 3 | Answers state doctrine. Whose voice? | Plain shared Christian teaching, with differences between traditions named fairly. The owner reads the first ten before the rest are written. |
| 4 | Is the order right? | Yes as drafted. If groups and teaching matter most, move Studies (6) ahead of Answers (5). |

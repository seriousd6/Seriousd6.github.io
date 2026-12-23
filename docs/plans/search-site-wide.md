# Search: site-wide, fast, and scoped to where you are

Owner's request (2026-12-22): "start on the verse ranking in search … evaluate search for many other improvements. right
now the omnisearch doesn't include answers, biblepedia, etc. I want it to be lightning fast and site wide. once it is
improved, adding the reduction in focus for specific sections, like while in biblepedia just search biblepedia
articles, with the toggle to search the entire site."

Lane: N - Bible Study (search). Working guide: [../agents/search.md](../agents/search.md); progress:
[../agents/search-checklist.md](../agents/search-checklist.md).

## 1. What was measured (2026-12-22, before any change)

**Score** (`node tools/check-pages.mjs --search --all`, 100 real questions): 97 have a right answer in the first three
results; 94 show a right verse among the first five verses. A finer measure was added the same day, *verse place*:
1 when the first verse shown is right, ½ when the second is, and so on. It was 0.835 on the tuning questions and
0.767 on the held-back ones.

**Speed** (a computer with the site served locally, so a phone on mobile data is slower by several times):

| | Time to the verses | What it fetched |
|---|---|---|
| First search of a visit | 0.5–1.0 s | 13 MB in all on a first visit (the offline copy being saved at the same time); the search's own share: five base files of 130–310 KB each (words, topics, notes list, headings, a letter of the verse index), then whole Bible books |
| A later search, same page | 0.1–0.3 s | 4–21 files a search: index letters, and **up to 18 whole Bible books** (100–220 KB each) only to show ten verses' text, then commentary chapters for the snippets |
| The Library group | — | its 2.6 MB passage list, whole, on the first search |

**What the search reaches.** The Search page answers from the Bible (BSB index), the site's commentary and the
summaries of the older commentators, passage headings, the Greek and Hebrew words, and then the "Also found" groups:

| Part of the site | Pages | Searched today? |
|---|---|---|
| Bible verses | 31,086 | Yes, by every word (BSB; other versions by a slow book-by-book scan) |
| Commentary and summaries of the older commentators | — | Yes, by word |
| Answers (written answers, Reasons for faith, Teachings) | 179 written, 4,900 topic pages | **Titles only.** The text of an answer is not searched |
| Biblepedia | 4,618 articles (9.6 million characters) | **Titles and other names only.** "Who wrote Hebrews" does not reach the article that discusses it |
| Library | 403 works | Section headings and the **first 240 characters** of each section; the rest of the 224 MB is not searched |
| Studies and study guides | about 430 pages | Titles only |
| Church history and the timeline | 171 events | **No** |
| Maps | 95 places | **No** |
| Learn Greek, Hebrew, Aramaic | 3 courses, 22 readings | **No** |
| The site's own tools (Desk, Compare, My Study, Settings, plans …) | about 30 | **No** ("settings", "flashcards" find nothing useful) |

**Where a search can start.** Only on /search/. No other page has a search box for the whole site; Biblepedia and the
Library each have their own, which search only themselves, in their own way.

## 2. Findings

1. Most of what the site has written is out of the search's reach: the text of every answer, every Biblepedia
   article, every Library work past its first lines, the studies, history, maps and lessons.
2. Each group reads its own files in its own way (titles here, a 2.6 MB list there), so the more the search covers,
   the slower it gets. A site-wide search needs one index built ahead of time, read a small piece at a time.
3. The verses' text costs the most: whole books are downloaded to show ten verses.
4. A search can be started only from one page.
5. Verse order: a long verse that holds the words outranked a short one that holds the same words (fixed, §3 step 1).

## 3. The plan, in order

1. **Verse order** — *done 2026-12-22.* A long verse stands a little behind a short one with the same words
   ((24 / words)^0.15, at most 1.1; a topic's key verse is left alone). Verse place 0.835 → 0.849 (tuning) and
   0.767 → 0.777 (held back); total unchanged at 97. A bonus for the words standing close together was tried and
   dropped: it raised verses that only share the question's words and lowered every score.
2. **One index for the whole site** — *done 2026-12-22*, built with the site (`tools/build-site-index.mjs`): every answer, topic page,
   Biblepedia article, Library section (its whole text), study, history event, place, lesson and tool page, as one list
   of documents with a kind, a title and an address; and one word index over all of them, cut by the words' first two
   letters so a search reads only the few small pieces its words need. Titles and headings weigh most; a word that
   says little ("the", "lord") keeps only its best documents, so no piece grows large. The Search page's Biblepedia,
   Library and Studies groups became one "On the site" group read from this index (with a chip for each kind); the
   2.6 MB Library list is no longer read by a search. Topics (with Torrey's) and the meaning of names keep their own
   rows. Built: 18,291 pages, 151,524 words in 2,727 pieces (none over about 61 KB), 11.5 MB in all, in the offline
   download's "Site pages" group; a search reads the page list once (1.3 MB, about 240 KB as sent) and then one small
   piece a word.
3. **Faster verses** — *done 2026-12-22* (the groups under the verses are still heavy; see below). Measured on a first
   visit with the files compressed and over HTTP/2, the service worker bypassed, five questions:

   | | Slow phone (150 ms, 1.6 Mbit/s) | Faster phone (40 ms, 9 Mbit/s) |
   |---|---|---|
   | Before (HTTP/1.1) | 8.1–9.9 s to the verses | 1.9–2.3 s |
   | After (HTTP/2) | 4.4–5.7 s | 1.1–1.3 s |

   - The verses' text comes a chapter at a time (`search-index/text/<book>/<ch>.json`), unless the book is already
     stored or more than eight of its chapters are wanted: 360–675 KB of whole books became 2–75 KB.
   - The verse index is cut by two letters, not one (the "t" piece was 76 KB compressed; the largest now, "th", 44
     KB). The spelling check reads its own list of words, so a slip in the second letter is still found.
   - Commentary pieces are cut again past 40 KB (the largest was 272 KB): 19–214 KB became 1–43 KB a search.
   - The Greek and Hebrew spellings (83 KB of the base files) are read only for a one-word search.
   - The base files start as soon as the search script runs, and the article and study lists alongside the search.
   - Score unchanged at 97; verse place 0.857 and 0.777.

   **Lighter groups** (live): "Greek and Hebrew words" reads `strongs/` (the entries whose definition holds each
   word, cut by two letters, and a short line per entry) instead of all of Strong's (909 KB compressed): "agape" now
   fetches 8 KB. The Passages group reads `passages/` (each word's passages, cut by two letters) instead of the
   passages' whole text (444 KB), and its verses a chapter at a time. The old text file left the install list too.
   A first search: 2.6–2.9 MB in all → 1.3–1.5 MB; the time to the verses is unchanged (3G 4.4–5.2 s, 4G 1.1–1.3 s).

   **Smaller base files** (live): the verses waited on 250 KB of base files. The commentary list (82 KB) became
   `notes-at.json` (13 KB: places only, packed by book; the label comes from the chapter file the card reads anyway);
   the headings (44 KB, scanned whole) became `heads/` pieces by the stems of their words (3–8 KB a search, started
   beside the verse pieces). A book's text is read whole only past 60% of its chapters, not past 8 (a chapter file is
   1.7 KB against 1.25 KB a chapter in the book: "born again" read all of Genesis, 61 KB). Base 250 KB → 142 KB;
   verses at 3G 4.4–5.2 s → 3.9–4.5 s; 4G unchanged (1.1–1.3 s, bound by round trips). Old and new code give the same
   results for all 107 questions, whole Bible and New Testament only.

   **Topics and article names** (live): `topics-lite.json` (92 KB) became `search-index/topics.json` (46 KB: slug,
   count, asking words, `w` for a written answer, a title only where it is not the slug in capitals); the question and
   short answer of the two or three topics a search picks come from `asked/<slug>.json`, fetched beside their
   key.json, so no round trip is added. `articles.json` (41 KB) became `articles/<two letters>.json` (226 pieces, at
   most 1.8 KB); the panel reads the pieces of the names it may look up, and the words as typed start theirs at once.
   Verses at 3G 3.9–4.5 s → 3.4–4.0 s; 4G 0.9–1.2 s; a first search 1.0–1.16 MB in all. findAnswers gives the same
   results for all 107 questions (two topics share the slug "sin": the written one is marked); all 5,206 article
   names resolve as before.

   **The site's page list by kind** (live 2026-12-23): `site/docs.json` (226 KB, read whole by every site search, even
   one kept to Biblepedia) became `head.json` (5 KB: kinds, works, each kind's range of ids, the cut word pieces) and
   `d/<kind>.json` (documents sorted by kind, so a kind is one range: Biblepedia 34 KB, the Library's sections 137 KB).
   A search reads head.json, then its kinds' files beside its word pieces (they were three round trips in a row); the
   page lines come 100 a file (`ds/`, about 6 KB) instead of 1,000 (40-60 KB: a window of results read about 300 KB of
   them). The search window starts reading on opening (`warm()`). Search window, cold, processor slowed 4x, typing at
   once: whole site 4G 0.42 → 0.31 s, 3G 2.1 → 1.4 s; in Biblepedia 4G 1.4 → 0.25 s, 3G 2.4 → 0.94 s; with a second's
   pause to type, 3G 0.4-0.6 s. Fetched 422-533 KB → 47-281 KB. A page check holds it: a search in Biblepedia reads
   only head.json and d/a, d/b.

   **Torrey's topics** (live 2026-12-23): the Topics row reads `torrey-titles.json` (slug, title, count: 8 KB) instead
   of the whole book (126 KB).

   **Left whole, on purpose:** the Library's section titles (read by every whole-site search: ranking needs the title
   of every section the words find). Tried on 120 queries: each touched all 15 blocks of 500, so blocks would save
   nothing. *Smaller since 2026-12-23:* written by work (`{ l: [[work id, work, [titles]]] }`, each address made in
   the reader) and titles cut at 120 letters for showing (their words stay in the word index): 143 KB → 100 KB as sent.
   A cold whole-site search on slow 4G, typed at once: 1.40 s → 1.10 s (median of 3). With the window reading on
   opening, a reader who takes a second to type does not wait for them.

   **The Search page's site group** (2026-12-23): its files were fetched only once the verses were drawn, beside the
   other groups' 280 KB, and came about 3 s after the verses (cold, slow 4G). They are now fetched as soon as the verses
   are found, at low priority, and parsed when the group is drawn: the group 8.0 → 7.2 s, the verses unchanged. Started
   with the search itself it came with the verses but cost them 0.2-0.5 s, so it waits for the verses to be found.

   **The Search page's base files** (2026-12-23): `<link rel="preload" as="fetch">` for words, topics, fame and
   notes-at (95 KB) in the page's head; they began only once the page's scripts had run (2.0 s cold, slow 4G). First
   verse, interleaved runs: 5.19 → 4.53 s and 4.84 → 4.53 s. Preloading the scripts' chunks too changed nothing.
4. **A search box on every page** — *done 2026-12-22*: in the site menu and on the phone's top bar, opened with the "/" key too.
   Results come as you type (titles first, then text), each marked with what it is (Answer, Biblepedia, Library …);
   Enter opens the full Search page.
5. **Scoped to where you are** — *done 2026-12-22*; since Step 14 of the site plan the Biblepedia scope also holds the
   Questions (the written answers, `/biblepedia/q/`), and the old Answers scope is Topics (a topic with an article is
   read in its Verses section, `/biblepedia/<id>/#verses`, since piece 2): on a Biblepedia page the box searches Biblepedia first, in the Library the Library,
   and so on, with one tap for "Whole site". The Search page takes `?in=biblepedia` (etc.) the same way, and its
   result groups can be narrowed to one kind.
6. **Held by checks**: the 100 questions keep their floor; new questions for the parts not searched before (an
   answer's text, an article's text, a Library passage, an event, a place, a tool) join the file; and the page checks
   time a search and count what it fetches, so it cannot quietly slow down again. *Begun 2026-12-23:* a check counts
   what a Biblepedia search window reads; the timing itself is measured by hand (a throttled timing in the page
   checks would fail at random). *Questions added 2026-12-23:* 64 whole-site questions in
   `tools/search-questions-site.json` (sets `site` and `site-held`), asked in the search window as on /about/; right when
   a named page is in the first three rows. Floor `SITE_LEAST` 61 of 64 (first measured 26 of 34). The same questions cut short while typing and
   misspelt are held too (`SLIP_LEAST` 46 of 52 and 59 of 62; misspelt was 28 before slips were taken as such).

Each step is pushed when it passes its checks; B - Mgr refreshes the box after each.

## 4. Other improvements found, not in the plan above (for the owner to choose)

- **Other Bible versions** are searched by a slow book-by-book scan; an index for the KJV and the other public versions
  would make them as fast as the BSB (about 2 MB each).
- **The older commentators' full text** (296 MB) is searched only through the site's summaries of them.
- **My Study**: the reader's own notes and highlights could appear in the results (they stay in the browser).
- **Questions whose subject is not one word** still depend on written answers (plan Step 5).

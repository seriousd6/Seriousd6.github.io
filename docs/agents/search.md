# Search and finding your way (plan Step 2)

This is the working guide for the site search, Start here and the page-not-found page. Any session can
pick it up from here. Status is in [search-checklist.md](search-checklist.md). The plan's section is
"B. Search and finding your way" in
[../plans/site-evaluation-and-improvement.md](../plans/site-evaluation-and-improvement.md).

**What and why.**
- **The evaluation (2026-12-15):** twelve real searches showed the search failed at questions.
  - "should christians keep the sabbath" found nothing.
  - "agape" led with agate, a gemstone.
  - "hesed" led with Ben-hesed, a district officer.
  - Commentary could not be searched.
- **David approved the six improvements (2026-12-15)** and they were built on 2026-12-16:
  1. a fixed list of 100 real questions to measure against;
  2. question words dropped and related words joined, leading with the matching topic, study or
     article;
  3. transliterations known before spelling is corrected;
  4. commentary and the synthesis searchable;
  5. Start here;
  6. only the groups that found something shown, and our own page-not-found page.
- **The result:** 90 of the 100 questions have a right answer in the first three results (it was
  30), and none find nothing (it was 45).

**Site-wide (owner, 2026-12-22):** site-wide, fast, and scoped to the section you are in. The plan and its
measurements: [../plans/search-site-wide.md](../plans/search-site-wide.md).
- **Live:** one index of the whole site (about 18,300 pages: answers, topics, Biblepedia, the Library's works and
  sections, studies, history, places, lessons, site pages); a search box on every page (the sidebar, the phone's top
  bar, "/" or Ctrl+K) whose window shows results as you type; on a section's pages it searches that section, with
  "Whole site" beside it; the Search page's "On the site" group, and `?in=<section>`.
- **Faster first search (step 3, live):** the verses' text a chapter at a time, the verse index cut by two letters,
  commentary pieces cut to 40 KB, the Greek and Hebrew spellings read only for a one-word search, and the base files
  started as soon as the page's script runs. A first visit's search on a slow phone connection: 8.1–9.9 s → 4.4–5.7 s.
- **Lighter groups (step 3, live):** the Greek and Hebrew group reads a small index of Strong's by meaning instead of
  all of Strong's (909 KB), and the Passages group a small index of the passages' words instead of their whole text
  (444 KB). A first search now downloads 1.3–1.5 MB in all (it was 2.6–2.9 MB).
- **Smaller base files (step 3, live):** the commentary list is packed by book (82 KB → 13 KB; a section's label is
  read from its chapter file when shown), the passage headings are cut by the stems of their words (44 KB read whole →
  3–8 KB a search, fetched beside the verse pieces), and a book is read whole only when more than 60% of its chapters
  are wanted (Genesis whole was 61 KB for a dozen chapters). Verses on a slow phone connection: 4.4–5.2 s → 3.9–4.5 s.
  The 107 questions give the same results as before, checked by running the old and new code side by side.
- **Topics and article names (step 3, live):** the topic list every search reads keeps only slug, count, asking words
  and the titles that are not the slug in capitals (`search-index/topics.json`, 92 KB → 46 KB); a written answer's
  question and short answer come from `search-index/asked/<slug>.json` beside its key verses. The article names are
  cut by their first two letters (41 KB → a few 1–2 KB pieces). Verses on a slow phone: 3.9–4.5 s → 3.4–4.0 s; 4G
  0.9–1.2 s. Same results for all questions; every article name resolves as before.
- **Questions in Biblepedia (plan Step 14, live):** the written answers are Questions at `/biblepedia/q/<slug>/`
  (src/lib/questions.mjs holds the addresses). The verse search's lead says "Question" and links there; in the site
  index they are kind `a` ("Question"), and the Biblepedia scope (`?in=biblepedia`, the box on a Biblepedia page) keeps
  kinds `a` and `b`. The `answers` scope is now "Topics" (kind `t`, `/answers/`). Their key verses are still read from
  `/answers/<slug>/key.json`, which every topic keeps. The score counts a Question link as it counted the old answer
  page: right only with a right verse in the first six.
- **Topics folded into Biblepedia (plan Step 14 piece 2, live):** a topic whose subject has a Biblepedia article
  (src/lib/topic-fold.mjs: the article of the same name, else the first that lists the topic among its Nave's topics)
  is read in that article's Verses section, `/biblepedia/<id>/#verses`; its old `/answers/<slug>/` page forwards there
  and leaves the sitemap and the site index. topics.json marks such a topic `b` (1: the article of the same name, else
  its id) and search-index.js `topicHref` builds every topic link (lead, Explore). The score counts a `#verses` link as a
  topic page. About 1,800 topics with no article keep their page.
- **Still to do:** the site's page list (242 KB, could be split by kind), Torrey's topics (126 KB), smaller blocks of
  page lines; new questions for the newly searched parts and a timing check (step 6).
- **Score watch:** the Step 8 refresh of the Genesis commentary (79bac2108, 333fb804c) moved the score from 97 to 96
  ("why did jesus die" now has Genesis 2:17 before 1 Peter 2:24; "what does it mean to be blessed" lost its right verse
  from the first ten). The search code gives the same results before and after. Re-tune once that refresh ends.

**Roles.**
- **N - Bible Study** owns the search code and the score.
- **B - Biblepedia** writes Answers and articles: Step 5 is the cure for questions whose subject is
  not one word.
- **B - Mgr** refreshes the box after a push.

## Files

| File | What it does |
|---|---|
| `assets/js/search.js` | The Search page: groups, ranking, the query in the address (`?q=` always opens the Search tab) |
| `assets/js/search-index.js` | Reads the built index files and scores verses (word weights by rarity, asked-topic boosts) |
| `assets/js/search-words.js` | STOP, WEAK, ASKED and TRANSLIT lists. The build reads it too |
| `assets/js/search-synonyms.js` | How people ask → how the text says it. Shared with `src/lib/answers-topics.mjs` |
| `tools/build-search-index.mjs` | Writes `dist/assets/search-index/` at build time: the BSB verse index (`BSB/<two letters>.json`, every piece written even when empty) and its spelling lists (`BSB/spell-<letter>.json`), the verses' text a chapter at a time (`text/<book>/<ch>.json`, kept out of the offline download), how well known each verse is, the commentary sections (`notes/`, cut again past 40 KB; `words.json` lists the cuts and the pieces), the Greek and Hebrew words (`words.json`, the rest in `words-all/<letter>.json`), the passage headings by the stems of their words (`heads/<two letters>.json`; `words.json` lists the pieces), where each commentary section is (`notes-at.json`, packed by book), the Biblepedia article names (`articles/<two letters>.json`), Strong's by meaning (`strongs/<two letters>.json` lists the entries whose definition holds a word, `strongs/cards/` a short line for each entry) and the passages' words (`passages/<two letters>.json`, read by `findInBodies` in `assets/js/sections.js`); run by `npm run build` |
| `tools/build-assets.mjs` (6.6) | The topic list the search reads (`search-index/topics.json`) and each written answer's question and short answer (`search-index/asked/<slug>.json`) |
| `tools/build-site-index.mjs` | Writes `dist/assets/search-index/site/`: `head.json` (kinds, works, each kind's range of ids, the longer word cuts), `d/<kind>.json` (that kind's pages: title, address, work; pages are sorted by kind, so a scoped search reads only its kinds), `w/<letters>.json` (the word index, cut by first letters), `ds/<n>.json` (a line about each page, 100 a file). Every file carries the build's stamp `_v`; run by `tools/build-assets.mjs` (about 2 minutes) |
| `assets/js/site-search.js` | Searches the site index: `search(q, { kinds, typing })`, `describe(ids)`, and `SCOPES`, the sections a search can keep to. A file whose stamp differs from the list's was cached by an older build and is fetched again |
| `assets/js/quick-search.js` | The search window every page opens; `core-boot.js` (`buildSearchNav`) loads it on first use |
| `src/lib/verse-weight.mjs` | How well known each verse is, which breaks ties |
| `tools/search-questions.json` | The 100 questions and their right answers, in two sets: tuning and held back |
| `tools/search-questions-site.json` | 64 whole-site questions for the search window (sets `site` and `site-held`); a page is named by its `?event=`/`?doc=`, address, address#part, last address part, or `title:` and its title. `node tools/check-pages.mjs --site` prints the misses |
| `src/pages/start/`, `src/pages/404.astro` | Start here (three doors) and the page-not-found page |

## How to make one change, start to finish

1. Run `npm run build`, then `node tools/check-pages.mjs --search` **before** the change, and note
   the total and the *verse place* (1 when the first verse shown is right). Add `--all` to list every question with
   where its first right answer came and, in the fourth column, where its first right verse came.
   For a change to search code alone, `node tools/build-assets.mjs` (30 seconds) rebuilds the scripts and the index
   without the pages.
2. Make the change: usually a word list in `search-words.js` or `search-synonyms.js`, or a weight
   in `search-index.js`.
3. Build, and score again.
   - The total must not drop.
   - Look at the held-back questions separately. A gain only on the tuning set is overfitting.
   - **Never add a word only because a held-back question needs it.**
   **Timing a first visit.** Time it with the files compressed and over HTTP/2, as GitHub Pages serves them, with the
   service worker bypassed (its fetches are not slowed by the browser's network throttling), on a fresh profile, at
   a slow phone connection (150 ms, 1.6 Mbit/s) and a faster one (40 ms, 9 Mbit/s). The local check server sends
   files uncompressed over HTTP/1.1, which overstates both bytes and the cost of many small files.
4. Search the words by hand in the built site (`node tools/check-pages.mjs --serve 4403`). Check
   the questions you meant to fix, and two or three that already worked.
5. Validate the usual way: `bash scripts/validate-local.sh` (the steps of validate.yml), `node tools/check-bible-versions.mjs` and
   `node tools/check-pages.mjs`. The page check fails if the search score is under
   `SEARCH_LEAST` (94 since 2026-12-22, when the score was 97) in check-pages.mjs. Raise that number when the search improves; **never
   lower it** to let a change through. The same holds for `SITE_LEAST` (61 of 64 since 2026-12-23), the whole-site questions
   asked in the search window, and `SLIP_LEAST` (the same questions cut short and misspelt: 46 of 52, 59 of 62).
6. Commit by path, push master, and send B - Mgr the commit for the box. Update the checklist.

## Gotchas

- **The index covers the BSB only.** Other versions fall back to a slower book-by-book scan in
  search.js.
- **The older commentators' full text (296 MB) is not indexed:** only the site's own commentary and
  the summaries are.
- **A topic page counts as a right answer** in the score only when a right verse stands beside it.
- **The verse-id encoding** (`bookIdx << 16 | ch << 8 | v`, delta-encoded) is written in
  build-search-index.mjs and read in search-index.js. Change both together.
- **Words a written answer lists in its Asked rules count as known** (ecd96ab3f, from B - Apologetics):
  spelling correction leaves them alone, so "big bang" is no longer turned into "bag".
- **search-words.js is read at build time as well,** so a change needs a rebuild before it is
  scored.

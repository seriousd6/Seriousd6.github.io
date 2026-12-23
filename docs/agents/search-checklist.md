# Search checklist

The guide is [search.md](search.md). Update this file with every push in this lane.

| # | Item | Status | Commit or note |
|---|---|---|---|
| 1 | 100 real questions and a way to score the search against them | live 2026-12-16 | 62dde3c47 |
| 2 | Question words dropped, related words joined, topics and articles lead | live 2026-12-16 | ade311193 |
| 3 | Transliterations (agape, hesed, logos, shalom) before spelling correction | live 2026-12-16 | ade311193 |
| 4 | Commentary and the synthesis searchable | live 2026-12-16 | ade311193 (the older commentators' full text is not indexed) |
| 5 | Start here: three doors | live 2026-12-16 | ade311193 |
| 6 | Only groups that found something; our own page-not-found page | live 2026-12-16 | ade311193 |
| 7 | Result recorded: 90 of 100 in the first three; 0 find nothing | done 2026-12-16 | 677e132d4 |
| 8 | Better matching of Answers in search | live 2026-12-16 | 42afceb9d |
| 9 | A question in the address always opens the Search tab | live 2026-12-19 | 3786beda5 |
| 10 | Questions whose subject is not one word | open | waits on Step 5's written answers (B - Biblepedia) |
| 11 | Score re-measured at 97 of 100 (after ecd96ab3f); the page check's minimum raised from 86 to 94 | live 2026-12-22 | 51affab22 |
| 12 | Verse order: a long verse a little behind a short one with the same words; "verse place" added to the score | live 2026-12-22 | ffb221f8b (0.835 → 0.849 tuning, 0.767 → 0.777 held back; nearness tried and dropped) |
| 13 | Site-wide search: one index for the whole site, a search box on every page, scoped to where you are, "On the site" on the Search page, `?in=` | live 2026-12-22 | 01f0cab4d; five page checks |
| 14 | Faster first search: verse text by chapter, two-letter verse pieces, commentary pieces cut to 40 KB, base files started at once (slow phone 8.1–9.9 s → 4.4–5.7 s) | live 2026-12-22 | 7cb593a57 |
| 15 | Lighter groups under the verses: Strong's by meaning and the passages' words as small indexes (a first search 2.6–2.9 MB → 1.3–1.5 MB) | live 2026-12-22 | 639a14f76 |
| 16 | Smaller base files: commentary places packed by book, headings by word, a book whole only past 60% of its chapters (slow phone 4.4–5.2 s → 3.9–4.5 s; same results for all questions) | live 2026-12-22 | f486f870f |
| 17 | The topic list cut to what every search needs (92 KB → 46 KB; answers' questions read for the topics picked) and the article names cut by two letters (41 KB → 1–2 KB pieces); slow phone 3.9–4.5 s → 3.4–4.0 s | live 2026-12-22 | this commit (score 96: the Genesis commentary refresh, not this change) |
| 18 | Re-tune after the Step 8 commentary refresh ends (score 97 → 96 from the new Genesis commentary) | open | docs/agents/search.md, Score watch |
| 19 | The rest of the heavy files (Torrey's topics done: row 23; the Library's section titles 137 KB stay, see row 23); new questions for the newly searched parts (done: row 24); a timing check (begun: row 22) | open | [../plans/search-site-wide.md](../plans/search-site-wide.md) steps 3 and 6 |
| 20 | Answers become Biblepedia Questions (plan Step 14, piece 1): search links, the Biblepedia scope takes Questions, `answers` scope becomes Topics; the score counts Questions as it counted answers | live 2026-12-22 | 4d7d228a1; eight new page checks, score 96 unchanged |
| 21 | Topic verse lists fold into their Biblepedia articles (plan Step 14, piece 2): topic links go to `/biblepedia/<id>/#verses`, the score counts them as topic pages | live 2026-12-22 | fca90c62b; two new page checks, three changed |
| 22 | The site's page list split by kind (head.json + d/<kind>.json), page lines 100 a file, kinds and word pieces read side by side, the window starts reading on opening: Biblepedia window 3G 2.4 → 0.94 s, whole site 3G 2.1 → 1.4 s (0.4-0.6 s with a second to type) | live 2026-12-23 | 6f1baae2c; one new page check |
| 23 | The Topics row reads Torrey's titles (search-index/torrey-titles.json, 8 KB) instead of the whole book (126 KB). The Library's section titles (137 KB) stay whole: 120 queries each touched all 15 blocks of 500, so splitting saves nothing | live 2026-12-23 | 290725999; scripts/validate-local.sh (the steps of validate.yml) |
| 24 | 64 whole-site questions (tools/search-questions-site.json: Library works and passages, history, places, lessons, studies, Questions, tools) asked in the search window, floor `SITE_LEAST` 61. First measure 26 of 34. What they called for: lessons indexed by their own text (it was empty), the letter lessons by "alphabet"; a work's author beneath its title and counted with it; "study"/"guide"/"lesson" put that kind first; word forms (born → birth, died → death/martyrdom, ladder → stairway, weed → marijuana); title words matched by stem with a plain ending; a title holding part of the query lifted by that part (not a paragraph-long heading); a title equal to the query less its little words one step below one equal to all of it; site pages named by the phrases of their description ("verse of the day" → Today) unless a title begins with the query; the word cloud, bookmarks and reader pages indexed. Left: "david and goliath in hebrew" (the lesson says "the Philistine"), "take up and read augustine" (words too common), "how to share the gospel with a friend" (the answer says "share my faith") | live 2026-12-23 | d7f5b8107; tour step 7 link fixed (/memorize/ did not exist) |
| 25 | Slips in the search window: the 64 whole-site questions cut short while typing and misspelt (`SLIP_LEAST`: cut 46 of 52, misspelt 59 of 62, measured under Node in check-pages; `--slips` prints the misses). Misspelt was 28 of 62: a word the index lacks is taken as a slip, the nearest word of its piece (one change, two from seven letters), a swap of letters first, also by the swapped word's stem ("moess" → moses); a slip of a little word is dropped ("vesre of the day"); titles held by stems once a word is corrected. While typing: the start of a kind word counts as it ("study gui"), the start of a little word is not needed ("read the bib"), page names match by their start | live 2026-12-23 | this commit |

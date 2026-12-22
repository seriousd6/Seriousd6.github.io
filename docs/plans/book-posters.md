# Book posters and structure bands: plans to choose from

Written 2026-12-22 by B - Visuals for David. Nothing here is built. The mockups that go with it are low-fidelity pictures of
layout only (a single HTML file, sent separately).

## David's choice (2026-12-22)

"C and d are my favorites. I liek D's overview of all, and C as a zoom in for each."

- **Level 1, the overview:** option D's structure band, the same component for all 66 books.
- **Level 2, the zoom-in:** option C, structure first, for each book. Options A and B are not built; the Genesis sample stays parked,
  and Genesis gets a C zoom built on its own headings.

Defaults for the questions he has not answered yet (he can change any of them):
- **Where the band appears:** our pages first (the diagrams browse page, and a band per spine from the bookshelf). The head of each
  book's article and the Studies pages only after their owners agree.
- **Outlines:** the band uses the site's book-introduction outlines after a check pass, drawn dashed and labelled "this site's outline".
  Fixes go to the introductions' owner.
- **Scholars' proposals (chiasms):** not drawn. The zooms keep to the text's own repeated words, headings, numbering and acrostics.
- **Books without a clear shape of their own** (several history books and letters): the zoom is the band drawn large, with the markers
  the book does have and its parts to scale. No invented shape.
- **Order:** bands for all 66 first. Then the zooms, starting with the books that have the clearest shape: Amos, Judges, Lamentations,
  Psalms, Revelation, Matthew, Genesis, Deuteronomy, Ezekiel. One kind at a time, so each new drawing type is proved on its best book.

## What David asked

2026-12-22: "For the book posters and structure bands i would like a few more options, well thought out with a common structure to
be shared with all or with similar book types (poetry, history, etc.) i would like to see a few plans before we get started on that."

Background: one sample exists, "Genesis at a glance", parked on `parked/book-poster` (222a2f97e renderer, 92f0a9ef2 data; N - theology
approved its text). It has seven movements as panels funnelled onto a to-scale chapter bar, the book's ten "This is the account of"
headings, four themes traced by verse, the people's spans, and where the book fits. David liked it "as a per book project down the road".
The survey ranks a "book structure band" 11th of 15 (survey.md section 6), with the warning to say "proposed structure (source)".

## The goal

A reader opens any book and sees its shape in a few seconds: how long each part is, where the book itself marks its turns, and
where it sits in the Bible and in history. Each element carries its verse. Our own style: no BibleProject material, art or layout.

## Rules every option keeps

1. **The text's own markers come first.** Repeated words or headings the book itself uses (Genesis "This is the account of", Judges
   "did evil in the sight of the LORD", Matthew "When Jesus had finished", the Psalter's closing blessings) are drawn solid and
   quoted from the BSB. A modern outline is drawn dashed, with a line saying whose it is ("this site's outline", or "proposed by
   [scholar, work, year]"). A chiasm is never drawn as fact: "one proposed structure (name)".
2. **Positions come from references, not by hand.** The Genesis sample typed positions such as `at: 24.529`. In every option the
   build script works them out from the reference and the BSB verse counts.
3. **The build checks the words.** Each marker names its phrase; the build script fails if the phrase is not in the BSB at that verse.
   This catches a wrong reference before anyone sees it (example: BSB Matthew 11:1 reads "After Jesus had finished", not "When").
4. **One question per drawing.** Each layer answers one question; anything that does not fit goes in the words list or a link.
5. **Link, don't redraw.** Where a diagram already exists (the judges cycle, kings and prophets, the five books of Psalms, the ten
   plagues, Acts and the letters, the seals, trumpets and bowls, the Passion week, Daniel 11), the poster links to it. Maps and the
   timeline stay with their own lanes; the poster links to them.
6. **Phone at 390 px, light and dark, offline, and a folded "The same, in words" list.** All as the lane guide says.
7. **Only Christian traditions; plain short sentences; dates as "about", with named chronologies; authorship given as the church has
   received it, with other views in a fold.**

## The shared skeleton

Every poster, in every option, has the same slots in the same order. Only slot 4 changes with the kind of book.

| # | Slot | Required? | What it holds | N - theology reads? |
|---|---|---|---|---|
| 1 | Head | Required | Name, kind of book (the bookshelf colour), one-line purpose, key verse | The purpose line, yes |
| 2 | Structure band | Required | Chapters to scale (verses for one-chapter books); the main movements, with whose outline it is | Movement labels that name a doctrine |
| 3 | The book's own markers | Required where the text has them | Repeated words or headings; a verse for each; quoted | No (quotes only) |
| 4 | Kind-of-book layer | Required | The genre's own layer (see "Genre variants") | Only where it interprets |
| 5 | Themes traced by verse | Optional | Up to four threads, each dot a verse | Yes: the choice and the labels |
| 6 | People and places | Optional | Spans on the band; each links to its article and the map | No, unless a label interprets |
| 7 | Where it fits | Required | Its place among the 66 (a strip to scale), its era on the timeline, written when and where | Dates and authorship, yes |
| 8 | Key verses | Required | Three to five, quoted from the BSB | No |
| 9 | Christ in the book; views | Optional, folded | How the church has read it; where Christians differ | Yes, always |
| 10 | The same, in words | Required, folded | Everything above as a list | Follows the slots above |
| 11 | Links | Required | Articles, existing diagrams, map, timeline, the book's Studies page | No |

### One data shape for all books

A sketch, to be settled once an option is chosen. It extends the `book` kind of the Genesis sample.

```
{
  "id": "book-judges", "kind": "book", "bookId": "judges", "genre": "history",
  "purpose": {"text": "...", "ref": "Judges 2:11-19"},
  "key": ["Judges 21:25"],                       // quote filled from the BSB at build time
  "outline": {"source": "site introduction", "parts": [{"label": "...", "range": "3:7-16:31"}]},
  "markers": [{"label": "did evil in the sight of the LORD", "phrase": "did evil in the sight of the LORD",
               "refs": ["2:11", "3:7", "3:12", "4:1", "6:1", "10:6", "13:1"]}],
  "layer": {"type": "refrains" | "letter" | "oracles" | "discourses" | "sevens" | "acrostic" | "books" | "rings" | "dated" | "language", ...},
  "threads": [...], "people": [{"label": "Gideon", "range": "6:1-8:35", "a": "gideon"}],
  "fits": {"eras": ["judges"], "written": "...", "next": "..."},
  "views": [...], "links": {"diagrams": ["judges"], "articles": ["judges-book-of"]},
  "review": ["purpose", "views"]                // fields N - theology must read
}
```

Build checks: every `phrase` is found at every ref; every range is a real verse span; outline parts cover the book with no overlap
(gaps allowed only when named); every dashed element has a `source`; the `review` list names every doctrinal field; the drawing
passes render-check at 390 px.

## Genre variants

The kinds follow `SHELF_OT` and `SHELF_NT` in the build script (law, history, wisdom, major, minor, gospel, paul, general, prophecy),
with Acts on its own. Every marker quoted below was checked in the BSB text unless marked "to check".

### Law (Genesis to Deuteronomy)
- **Layer:** story and law blocks along the band (where the text tells, where it gives commands, where it gives building plans);
  stations of the journey (Egypt, the sea, Sinai, the plains of Moab) as links to the maps.
- **Own markers:** Genesis "This is the account of" at 2:4, 6:9, 10:1, 11:10, 11:27, 25:12, 25:19, 36:1, 36:9, 37:2, and "This is the
  book of the generations of Adam" at 5:1 (eleven headings; the sample drew ten, leaving out the second Esau heading at 36:9). Exodus
  19:1 dates the arrival at Sinai. Numbers has two censuses (1:2, 26:2). Deuteronomy heads its parts at 1:1 ("These are the words"),
  4:44 ("This is the law"), 29:1 ("These are the words of the covenant"), 33:1 ("This is the blessing").
- **Links:** ten plagues, tabernacle, camp of Israel, five offerings, feasts, Day of Atonement route, ten commandments.
- **First book to prove it:** Exodus (story, law and tabernacle in one book). Deuteronomy second: its own four headings make a clean band.

### History (Joshua to Esther)
- **Layer:** the book's refrains or formulas on their own rows; leaders' spans. Kings and Chronicles use the regnal formula and link
  to the kings and prophets diagram rather than redraw it.
- **Own markers:** Judges "did evil in the sight of the LORD" (2:11, 3:7, 3:12, 4:1, 6:1, 10:6, 13:1), "cried out to the LORD" (3:9,
  3:15, 4:3, 6:6, 6:7, 10:10), "the land had rest" (3:11, 3:30, 5:31, 8:28), "no king in Israel" (17:6, 18:1, 19:1, 21:25).
- **Links:** judges cycle, kings and prophets, house of Saul, house of David, house of Omri, exile, Nehemiah's gates.
- **First book:** Judges (drawn in the mockups, option A). Ruth as the short case.

### Poetry and wisdom (Job to Song of Songs)
- **Layer:** the parts the book names (Psalms' five books; Proverbs' collection headings), acrostics shown as verse counts, prose frame
  against poetry (Job), refrains (Ecclesiastes). A specimen verse set out in its lines shows parallelism once per book.
- **Own markers:** Psalms' books end in a blessing of God at 41:13, 72:19 (with 72:20, "Thus conclude the prayers of David son of
  Jesse"), 89:52 and 106:48; Psalm 150 closes the fifth. Psalm 119 has 176 verses (22 x 8). Proverbs heads its collections at 1:1,
  10:1, 22:17, 24:23, 25:1, 30:1 and 31:1; 31:10-31 is 22 verses. Job's poetry runs from 3:1 to the prose close at 42:7. Ecclesiastes
  opens and closes with "Futility of futilities" (1:2, 12:8; the BSB word is "futility", not "meaningless").
- **Scale:** Psalms by psalm (each one unit), with a verse-scale option; otherwise chapters.
- **Links:** five books of Psalms.
- **First book:** Psalms. Proverbs second (its own headings make it cheap and honest).

### Major prophets (Isaiah to Daniel)
- **Layer:** oracle blocks; dated oracles placed on a small time strip; oracles against the nations as one block; narrative
  interludes; for Daniel, the language band (Aramaic from 2:4 to 7:28). A judgment and hope colouring is an interpretation and is
  labelled as ours.
- **Own markers:** Ezekiel's dated headings, for example 1:1, 8:1, 20:1, 24:1, 26:1, 29:1, 29:17, 30:20, 31:1, 32:1, 32:17, 33:21, 40:1.
  Daniel 2:4 "answered the king in Aramaic"; 7:28 "Thus ends the matter". Lamentations' poems of 22, 22, 66, 22 and 22 verses
  (chapters 1-4 are alphabet acrostics in Hebrew; chapter 5 is not).
- **Doctrine:** authorship and dates of Isaiah and Daniel follow the church's received view, with other views in the fold. N - theology reads.
- **Links:** kings and prophets, exile, Daniel 11, Daniel's four kingdoms, seventy weeks, Solomon's temple.
- **First book:** Ezekiel (its own dates carry the layer). Lamentations as the short poetry case.

### Minor prophets (the Twelve)
- **Layer:** each book alone, as for the major prophets; and **the Twelve as one scroll**, 67 chapters in one band (Hosea 14, Joel 3,
  Amos 9, Obadiah 1, Jonah 4, Micah 7, Nahum 3, Habakkuk 3, Zephaniah 3, Haggai 2, Zechariah 14, Malachi 4), since the Hebrew count
  of 24 books treats them as one. Books whose opening verse names kings (Hosea, Amos, Micah, Zephaniah, Haggai, Zechariah: to check
  each) are placed in time; the others are drawn "not dated in the text".
- **Own markers:** Amos "For three transgressions of ..., even four" (1:3, 1:6, 1:9, 1:11, 1:13, 2:1, 2:4, 2:6), "Hear this word" (3:1,
  4:1, 5:1), "Woe" (5:18, 6:1), "This is what the Lord GOD showed me" (7:1, 7:4, 7:7, 8:1), "I saw the Lord" (9:1); the LORD relents
  after the first two visions (7:3, 7:6) and will "no longer spare them" after the next two (7:8, 8:2).
- **First book:** Amos (drawn in the mockups, option C), then the Twelve scroll.

### Gospels
- **Layer:** the Passion's share of the book; places (Galilee, the road, Jerusalem) as a row linked to the maps; the book's own
  sections. Shares from the entry into Jerusalem to the end, by verses: Matthew 21:1 on 36%, Mark 11:1 on 37%, Luke 19:28 on 25%,
  John 12:12 on 38%.
- **Own markers:** Matthew "When Jesus had finished" (7:28, 13:53, 19:1, 26:1) and "After Jesus had finished" (11:1); "From that time
  on Jesus began" (4:17, 16:21). John's numbered signs ("the first of His signs" 2:11, "the second sign" 4:54), three Passovers (2:13,
  6:4, 11:55) and his purpose (20:31). Luke 9:51, "Jesus resolutely set out for Jerusalem".
- **Links:** life of Christ, Passion week, synoptic gospels shared, genealogy of Jesus, twelve apostles, Herods.
- **First book:** Matthew (five discourses by its own words). Mark second (shortest; the Passion share stands out).

### Acts
- **Layer:** the plan of 1:8 (Jerusalem, Judea and Samaria, the ends of the earth) as bands of colour; Peter and Paul as people spans;
  journeys linked to the Acts and the letters diagram and the maps. Where the rings begin and end is an interpretation; say so.
- **Own markers:** growth reports, "the word of God continued to spread" and the like: 6:7, 9:31, 12:24, 16:5, 19:20; the last verse
  28:31. The "we" passages (from 16:10) are the text's own feature; their exact limits are to check verse by verse.
- **First book:** Acts.

### Paul's letters (Romans to Philemon)
- **Layer:** the letter form (greeting, thanksgiving, body, closing), to scale; hinge words; an occasion card from the letter's own
  words; Old Testament quotations as dots; where it falls in Acts (a link). Short letters use a verse scale.
- **Own markers:** Romans "Therefore" (5:1, 8:1, 12:1), praise at 11:33 and 16:25; Tertius wrote it down (16:22); Spain plans (15:24, 28).
  Galatians has no thanksgiving: after the greeting (1:3) comes "I am amazed how quickly you are deserting" (1:6).
- **Doctrine:** movement labels in this kind often name doctrines (the site's Romans outline says "Justification by Faith Alone").
  N - theology reads every label.
- **Links:** Acts and the letters.
- **First book:** Romans (drawn in the mockups, option B). Philippians to prove the verse scale on a short letter.

### General letters (Hebrews to Jude)
- **Layer:** the letter form where present and its absence where not (Hebrews has no greeting and calls itself a "word of exhortation",
  13:22); in Hebrews, teaching and warning sections (an interpretation, named); Old Testament quotations.
- **Fits:** Hebrews' writer is not named; say so.
- **First book:** Hebrews.

### Revelation
- **Layer:** the numbered sevens (letters, seals, trumpets, bowls), drawn from the text's own numbering, linking to the existing
  seals, trumpets and bowls diagram. Whether the sevens follow one another or tell the same events again is shown as two readings
  side by side, never as fact (the site's genre note currently states recapitulation as fact; that is not to be copied).
- **Own markers:** "in the Spirit" at 1:10, 4:2, 17:3, 21:10.
- **Doctrine:** the reading schemes and the millennium link (millennium views diagram) are N - theology's read.
- **First book:** Revelation.

### One-chapter books (Obadiah, Philemon, 2 John, 3 John, Jude)
A band on a verse scale; no full poster.

## Four options

Each is drawn in the mockups on a different kind of book, with real chapter counts and markers checked in the BSB.

### Option A: Band first

**What it looks like.** One horizontal to-scale chapter band is the spine. Every slot is a row above or below it on the same x-axis:
the outline (thin, dashed) and the book's own markers above; people, themes, the canon strip and the era chips below; the key verse
at the foot. Minimal; no prose inside the drawing.

**By kind.** Slot 4 becomes one or more rows: refrains (Judges), letter form (Romans), oracle runs (Amos), discourse markers (Matthew),
the sevens (Revelation), the five books (Psalms).

**Phone.** A second, upright drawing: chapters run down the page and each row becomes a column. Not a shrunken copy. This costs a
second layout in the renderer, written once.

**Effort.** Renderer about 10-14 hours (both layouts). Per book about 2-3 hours: find and check markers, check the outline, people
spans, themes, key verses. All 66: about 150-200 hours.

**Data.** BSB (counts, marker checks); site introductions (outline, key verses, people); study/book-context and book-places (fits, places);
hand-found markers.

**Risks.** Dense on long books (Psalms needs a psalm scale; Isaiah's 66 chapters crowd labels). Little prose, so a newcomer gets
less explanation unless the words list does that work.

**Keeps from Genesis.** The chapter bar, the headings row, the theme rows, the people row, where it fits. Drops the panels.

### Option B: Panels (the Genesis sample, generalised)

**What it looks like.** A row of movement panels across the top, each with a title, its range, a two-sentence summary and a verse,
each funnelled onto its true length on the band. All of option A's rows sit below.

**By kind.** The panels are always the movements. Slot 4 rows sit below the band as in A. Panel titles can be the text's own opening
words (as in the Romans mockup) to keep interpretation out of the headings.

**Phone.** The panels stack as cards; each card carries a thin band with its own chapters lit. This is ordinary HTML, so it reflows
without a second drawing. The rows below become full-width strips.

**Effort.** The renderer exists; generalising it and the card layout about 8-10 hours. Per book about 5-7 hours (the panel prose and any
icons are most of it). All 66: about 330-450 hours, with the heaviest review load.

**Data.** As A, plus written summaries for 4-8 panels a book.

**Risks.** Every panel is prose that interprets, so every poster needs a full N - theology read. Narrow panels on books with one long
movement. Hand-drawn icons per panel (the sample has seven) do not scale to 66 books; use none or a small shared set.

**Keeps from Genesis.** All of it.

### Option C: Structure first

**What it looks like.** The book's literary shape is the picture: repeated formulas in boxes to scale in verses (Amos's eight oracles,
three "Hear this word", five visions), cycles, the sevens, acrostics as verse ticks (Lamentations), or a named proposal drawn as an
indented chiasm with matching pairs shaded. The chapter band is a thin strip at the foot.

**By kind.** It needs a drawing type per shape: formula runs, cycles, sevens, acrostic, five books, discourse and narrative
alternation, letter form, named chiasm. About seven drawing types.

**Phone.** Already a column; blocks wrap. The best of the four on a phone.

**Effort.** Seven drawing types at about 4-6 hours each: 30-40 hours. Per book about 3-8 hours, uneven. Not every book has a clear shape
of its own (many of the history books, several letters); those fall back to option A. A fair guess is 25-35 books suit it.

**Data.** Hand-found markers (BSB); for proposals, a named scholar and work. `data/literary/structures.json` holds 20 passage
structures but names no source for any of them, so none can be shown as "proposed by" until sourced.

**Risks.** Over-reading: the survey's warning about imposed chiasms. Books without a shape look thin. Teaches the shape well but the
"how long is each part" question less well.

**Keeps from Genesis.** The headings (the toledot are a structure in themselves), where it fits. Drops the panels and most rows.

### Option D: Two levels

**What it looks like.** Level 1: a small **structure band** for every book, the same component everywhere: the book's chapters to
scale, the outline as shaded segments with dashed edges, and the book's own markers as diamonds; a one-line note says what the
diamonds are. It is the same width for every book so they can be compared (the mockup shows eight books and the Twelve as one
scroll). Level 2: a **full poster** for chosen books only, built around the same band.

**Where the band could appear.** On the diagrams browse page; at the head of each book's Biblepedia article; opened from a spine of the
bookshelf diagram; on the book's Studies page. The article and Studies placements belong to other lanes (B - Biblepedia, and the
Studies owner) and need their agreement, as the Answers mount did.

**By kind.** Level 1 does not change by kind except for its markers and its scale (verses for one-chapter books, psalms for Psalms).
Level 2 uses the genre variants above.

**Phone.** A band row fits 390 px with the name above it. The full poster follows whichever layout is chosen for level 2.

**Effort.** Band renderer and placements about 8-12 hours. Per band about 20-40 minutes (check the outline, find the markers): all 66
about 35-45 hours, plus fixing introduction outlines where they are wrong. Full posters about 3-5 hours each when built on the band:
ten posters about 30-50 hours.

**Data.** For bands: BSB, site introduction outlines (all 66 have one, 2-8 parts each, with ranges), hand-found markers. For posters:
as A.

**Risks.** The bands lean on the site's introduction outlines. They vary: Matthew's lists "Discourse 1" and "Discourse 3" but not the
other three; Romans' labels name doctrines. They need a check pass, and the band should label them "this site's outline". A band
alone teaches less than a poster.

**Keeps from Genesis.** The poster as level 2, unchanged in kind; its chapter bar and headings become the level 1 band.

## Comparison

| | A Band first | B Panels | C Structure first | D Two levels |
|---|---|---|---|---|
| Main question it answers | How long is each part, and where does the book mark its turns? | What happens in each part? | What shape did the writer give it? | Every book's shape at a glance; more for some |
| The text's own markers lead | Yes | Below the panels | Yes, most strongly | Yes |
| Interpretation load | Low | High (prose panels) | Medium (named proposals) | Low (bands); per poster after |
| Works for every book | Yes | Yes | No, 25-35 books | Yes |
| Phone | Second, upright drawing | Cards; good | Column; best | Band rows fit; poster as chosen |
| Renderer work | 10-14 h | 8-10 h | 30-40 h | 8-12 h, then poster renderer |
| Per book | 2-3 h | 5-7 h | 3-8 h | 0.5 h band; 3-5 h poster |
| All 66 | 150-200 h | 330-450 h | not all books | 35-45 h bands; posters as chosen |
| N - theology per book | Purpose, themes, views | Every panel, plus A's | Each proposal and layer | Bands: outline labels only |
| Reuses the Genesis sample | Most of it | All of it | Little | All of it, as level 2 |

Hours are rough session hours for this lane, including render checks and fix rounds, not N - theology's turnaround.

## Recommendation

**Option D, with full posters drawn in the option A layout.** Use option C's drawings as the genre layer inside a poster when the
book has a clear shape of its own (Amos's oracles, Revelation's sevens, Lamentations' acrostics), and keep option B's panel row as an
optional top row for narrative books (Genesis keeps its panels).

Why:
- One component at every scale. The band in the article header is the same band at the centre of the poster, so readers learn it once.
- Every book gets something soon and cheaply (about 40 hours for 66 bands) with almost no doctrinal review, because the bands are
  quotes and counts.
- The text's own markers lead everywhere, which is the honest place to start; modern outlines stay labelled and thin.
- Effort goes into full posters only where they teach most, and in the order David chooses.
- Nothing of the Genesis sample is lost: it becomes the first level 2 poster.

Suggested order once chosen:
1. Settle the data shape and the build checks (phrase found at each ref; ranges; sources; review list).
2. Band renderer; bands for the eight books in the mockup, then for all 66 (check each introduction outline as you go; list the ones
   that need fixing for their owner).
3. Placements: browse page and bookshelf first (ours); article header and Studies pages only with their owners' agreement.
4. Full posters, one per kind, in this order: Genesis (unpark the sample), Judges, Psalms, Amos with the Twelve, Matthew, Acts,
   Romans, Revelation, then Exodus, Ezekiel, Hebrews. Each goes to N - theology on a review branch before master.

## What N - theology reads, by part

- Always: purpose lines, theme choices and labels, "Christ in the book", views folds, authorship and dates, any colouring that
  interprets (judgment and hope in the prophets, the ring limits in Acts, Hebrews' teaching and warning parts, Revelation's readings).
- Movement labels that name a doctrine (common in the letters).
- Not needed: chapter and verse counts, quoted markers, people spans read straight from the text, canon position. These go straight
  to master under the lane's rule for diagrams built from the Bible text alone.

## Data sources and known problems

- `data/bible/BSB/<book>.json`: counts and marker checks. BSB numbering skips some verses (Romans 16:24), so positions must use the
  file's own verse lists.
- `data/books/introductions/<book>.json`: outline (all 66), key verse and key verses, key people, themes. Problems seen: Matthew's
  outline names only discourses 1 and 3; Romans' labels name doctrines; Obadiah's ranges are verses. Read-only for us; send fixes to
  its owner.
- `data/literary/genre.json`: genre and structure notes for all 66. Use as hints only. It says Genesis has "twelve" toledot (the BSB
  shows eleven headings with "This is the account of" or "the book of the generations of"), calls Genesis 1-11 "myth-form history", and
  states the recapitulation reading of Revelation as fact.
- `data/literary/structures.json`: 20 passage structures, none with a named source.
- `data/study/book-context.json` (author, when, where written with a confidence, sent to, setting era) and `book-places.json`
  (places with counts): occasion card, where it fits, places row.
- `data/ot-in-nt/quotations.json` (335 entries): quotation dots. Mixed reference forms ("Rom 3:10-18" and "Romans 3:11") and
  duplicates; normalise before use.
- Existing diagrams to link: listed under each genre above.

## Questions for David

1. Which option? (Recommended: D, posters in the A layout.)
2. Where should the band appear: diagrams page and bookshelf only, or also at the head of each book's article and on its Studies page
   (those need their owners' agreement)?
3. The panel row on full posters: narrative books only (recommended), every book, or none?
4. May bands use the site's introduction outlines after a check pass (labelled "this site's outline"), or should every outline be
   redrawn from the text alone?
5. Named scholarly proposals (chiasms and the like): show them as "one proposed structure (name)", or keep to the text's own markers only?
6. Which books first for full posters? (Proposed: one per kind, in the order above.)

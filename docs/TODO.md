# TODO — canonical task list

Rules: pick tasks here; mark yours `*(in progress — <date>)*`; move finished
items to [todo-archive.md](todo-archive.md) **in the same commit as the work**.
Keep [STATUS.md](STATUS.md) current in that same commit.

## Now

### Site evaluation and improvement plan (2026-12-15)

> Whole-site evaluation, thirteen aspects, worked one at a time:
> [plans/site-evaluation-and-improvement.md](plans/site-evaluation-and-improvement.md). **Step 0 is done and Step 1 is under way; each later step waits for the owner's go-ahead. Revised 2026-12-16.**

- [x] **Step 0, repairs** (done 2026-12-15): what was done for each fault is in section 1 of the plan.
- [x] Left over from Step 0 (fixed in hebrew.json 2026-12-15; the old spellings swapped out of translation notes, word cloud and book studies 2026-12-20): eight wrong Hebrew headwords remain in `data/strongs/hebrew.json` (H1288, H1494, H2617,
  H3276, H3389, H4397, H5420, H7376); the word page now reads the right spelling from `data/strongs/refs/`,
  other pages still show the wrong one.
- [ ] **Steps 1-12**, in order: original languages, search, reader with Library and notes (3a-3d), Passage Study and
  Desk, Answers, Studies, Biblepedia, commentary, maps and timeline, connections, personal tools, foundations.
- [x] **Step 3a, the reader** (2026-12-16). Phone bar, "Just read", notes closed at first, short names that fit two books, Apocrypha,
  Compare's menu; and on every page one smallest type size, readable contrast, a main heading and buttons of at least 24px.
  `tools/check-pages.mjs` holds each of these.
  The site menu is on Time-lapse, the study guides, the original-language verse and word pages and the Translation Workshop too
  (not inside the Desk).
- [x] **Step 3d, the other languages** (2026-12-20, owner-approved): 17 Bibles in 15 languages in the reader, each with its
  credit (`data/SOURCES.md`). AYT (Indonesian) is held back: eBible lists both CC BY-NC-SA and CC BY-ND 4.0 for it; the
  owner chose box only (2026-12-20): the box's private Bible folder, re-applied by every refresh.
- [x] **Common words taken for names** (2026-12-16): "so", "on", "no", "put", "ram", "mark" and "hen" open the article on the person or
  place only in the verses where the Hebrew or Greek has the name (`assets/js/name-words.js`).
- [ ] **Step 8 item 4, the synthesis refresh** *(in progress — 2026-12-22)*: the owner's word ("continue the synthesis refresh, you
  can have 3 helpers"). The Cloud of Witnesses summaries for the letters (Romans to Jude), Genesis, Psalms and Isaiah are rewritten
  from all the voices, each with a "Start with this" line, as the Gospels and Acts were: 2,523 keys in batches 43–112
  ([step8-batches.json](agents/step8-batches.json)), progress in [step8-checklist.md](agents/step8-checklist.md), method in
  [step8-gospels-acts.md](agents/step8-gospels-acts.md) with N - theology's new standard sentences. B - Reader runs three helpers;
  N - theology reviews each batch.
- [ ] **Step 6b, studies for every book** *(in progress — 2026-12-21)*. First, by the owner's word (2026-12-21): before any more
  guides are written, evaluate Bible-study practice and teaching (pacing, the kinds and order of questions, diagrams, maps and charts)
  and hold the nine existing guides to it, so a study is a useful tool and not a mountain of words. Findings and a short list of
  changes go to the owner first. Findings written 2026-12-21: [plans/study-guides-teaching.md](plans/study-guides-teaching.md);
  the owner approved changes A–F the same day. **Pilot built: John 1–12** (`data/study-guides/john-1-12.json`, twelve sessions, one
  page each, maps for John 4 and John 11, the signs-and-sayings chart, the leader's page; `check-study-guides.py` holds it to the
  new shape). The owner read it and approved the shape (2026-12-21). **John 13–21 built** (`john-13-21.json`, eleven sessions, a map of
  Jerusalem on the last night, a chart of the last sayings and the promised Spirit); the whole-book John guide is retired and
  /study-guides/john/ redirects, old session links to the matching new session. **Mark built in two parts** (2026-12-21):
  `mark-1-8.json` "Who Is This?" (eight sessions) and `mark-8-16.json` "The Way of the Cross" (ten), split at Peter's confession,
  three maps and a chart each; the whole-book Mark guide is retired and /study-guides/mark/ redirects the same way. **Genesis
  built in two parts** (2026-12-21): `genesis-1-11.json` "In the Beginning" (seven sessions) and `genesis-12-50.json` "The God of
  Promise" (ten), three maps and a chart each (the far maps cut from the world sheet); the thirteen-session guide is retired and
  /study-guides/genesis/ redirects. **James rebuilt** (2026-12-21) at its own address: seven sessions, a map of the
  Dispersion, a chart of hearers and doers; old session links go to the new sessions. **Isaiah rebuilt** (2026-12-21) at its own
  address: thirteen sessions, three maps, a chart of Isaiah in the New Testament. **Ephesians rebuilt** (2026-12-21), the first of
  the four hand-built ones: eight sessions, a map of Asia, a chart of who we are and how we walk. **Psalms, Romans 1–8 and the
  Sermon on the Mount rebuilt** (2026-12-21): eight, nine and seven sessions, a map and a chart each; no hand-built guide is
  left. **Luke 1–9 built** (2026-12-21), the first new book: "Good News of Great Joy", ten sessions, three maps, a chart
  of the good news; N - theology read the doctrine. **Luke 9–24 built** (2026-12-21): "To Seek and to Save the Lost", twelve
  sessions, three maps, a chart of the road to Jerusalem and beyond; N - theology read the doctrine. **Acts built**
  (2026-12-21) in two parts: "You Will Be My Witnesses" (1–12) and "To the Ends of the Earth" (13–28), eleven sessions
  each, seven maps; N - theology read the doctrine. **Philippians, 1 John and Galatians built** (2026-12-21): "To Live
  Is Christ", "That You May Know" and "Set Free in Christ", seven, seven and eight sessions on the whole letter; 1 John
  has no map (the letter names no place). **Hebrews, 1 Peter and Colossians built** (2026-12-21): Hebrews in two parts,
  "Our Great High Priest" (1–7, seven sessions) and "Run with Endurance" (8–13, ten sessions); "1 Peter: A Living Hope"
  (seven) and "Colossians: Christ Above All" (six) on the whole letter; N - theology read the doctrine. **Matthew built**
  (2026-12-21) in two parts around the Sermon on the Mount guide: "The King Has Come" (1–13, ten sessions) and "All
  Authority" (14–28, twelve), chosen passages, six maps; N - theology read the doctrine. **Exodus built** (2026-12-21)
  in two parts: "I Will Redeem You" (1–18) and "That I May Dwell Among Them" (19–40), ten sessions each on chosen
  passages, five maps; N - theology read the doctrine. **Proverbs built** (2026-12-21): "The Fear of the LORD", twelve
  sessions on chosen chapters, no map; N - theology read the doctrine. **Daniel built** (2026-12-21): "The Most High
  Rules", ten sessions on chosen chapters (8 and 11 left out), a map of the empires; N - theology read the doctrine.
  **Revelation built** (2026-12-22): "Worthy Is the Lamb", twelve sessions on chosen chapters, a map of the seven
  churches; the leader's notes give the ways Christians read it. **Romans 9–16 built** (2026-12-22): "Living
  Sacrifices", eight sessions, a chapter each, a map of Paul's plans. N - theology read the doctrine of both.
  **Ruth and Jonah built** (2026-12-22): "Under His Wings" and "The Compassionate God", four sessions each, a chapter
  to a session, a map each; N - theology read the doctrine. That completes David's 2026-12-21 list (by how often each
  book is studied in groups): all 24 books, 33 guides, live on the site and the box and verified by N - theology
  (2026-12-22). The lane is written down for a fresh agent in
  [agents/study-guides.md](agents/study-guides.md), with the checklist beside it. **2026-12-23, every book:** David: "focus
  on the study guides and complete treatment for each book". N - Bible Study holds the lane: a group guide and a Full
  Treatment for all 66 books ([agents/treatments.md](agents/treatments.md); `scripts/treatments/check.py`). **1 Corinthians
  built** (2026-12-23): "The Word of the Cross", twelve sessions on the whole letter, a map of Corinth, Ephesus and
  Macedonia; N - theology read the doctrine (six changes in). **2 Corinthians** ("Power in Weakness", nine sessions),
  **1 Thessalonians** ("Waiting for His Son", four) and **2 Thessalonians** ("Stand Firm", three, no map) built the same
  day, each read by N - theology. Next guides: the Pastorals (1 Timothy written, with N - theology). Full Treatment
  of John under way (chapters 1-3 read by N - theology).
- [ ] **Beside them, the languages** (N0-N4). N0, the Hebrew, Aramaic and Greek Bible in the reader, is built (2026-12-16). Next: N1, a trial of the
  Greek lessons for the owner to approve. Later for N0: the Septuagint, a second Greek text, and marking words already learned.

- [x] **Biblepedia subject list** (section J, point 1; 2026-12-16): `data/biblepedia/subjects.json`, read in
  [plans/biblepedia-subjects.md](plans/biblepedia-subjects.md). It replaces `gaps.json`.
- [x] **Biblepedia merges** (2026-12-16): 33 doubled articles merged, 137 left-over files removed, 32 lost subjects findable again,
  old addresses forward (`scripts/apply-biblepedia-merges.py`).
- [x] **Missing Bible subjects** (2026-12-16): the 950 sorted by hand; 194 articles written, 185 titles forward to the article that covers them.
  To add more, write a batch as text in `docs/plans/biblepedia-articles/`; `scripts/add-biblepedia-articles.py` checks and adds it.
- [x] **Thin Bible articles, the first 50** (2026-12-16): Jerusalem, Prayer, Faith, Sin, Salvation, David, Paul and 43 more written afresh at about 770 words
  each, with BSB quotations in place of uncredited ESV wording.
- [x] **Thin Bible articles, the rest** (approved 2026-12-19, first pass finished 2026-12-20; isidore-of-pelusium left short for want of sources): 1 still short; 1,474 more done in batches 0-55 of `enrich-queue.json`. To go on, write a batch in
  `docs/plans/biblepedia-articles/` and run `scripts/add-biblepedia-articles.py BATCH.txt --enrich --write`.
- [x] **Tables in Biblepedia articles, a sweep after the first pass** (David, 2026-12-19: "surprised that the 10 commandments
  article didn't include a table ... search for similar improvements in other articles after the first pass"). Articles can now
  hold tables (`|` rows, see ENRICHING.md); Ten Commandments has one, and batches from 19 on add them as they go. When every
  short article is done, go back through the subjects that are a set of things readers look up and add a table where a study
  Bible would print a chart. Found so far: apostles, twelve, twelve-tribes-of-israel, jacob, judges, kings-of-israel,
  kings-of-judah, high-priest, herod, maccabees, feast, passover, sabbath, jubilee, year, month, calendar, plagues-of-egypt,
  plagues-the-ten, sacrifices, offering, tithe, tabernacle, levites, priest, weights-and-measures, weights, money, coin, shekel,
  seven-churches-of-revelation, seven-deacons, seventy-weeks, lords-prayer, miracles, parables, pentateuch, old-testament,
  new-testament, major-prophets, minor-prophets, prophets, psalms, canon, genealogy-of-jesus-christ. Also look for the same kind
  of gap beyond tables: a map-worthy journey with no route, a timeline with no dates in order, a family with no tree.
  Progress (2026-12-20): the first pass is done. The older articles on the apostles, tribes, judges, kings, seven churches and
  prophets already list theirs as linked tables. tables-01.txt added nine: sacrifices, tabernacle, psalms, jacob, levites,
  pentateuch, old-testament, new-testament, herod. The older feast, offering, jubilee, weights and shekel articles got
  linked tables (link_tables) the same day. tables-02.txt (2026-12-20) closed the map, timeline and family-tree gaps: routes for Paul,
  Abraham and the Exodus (with links to the time-lapse map), Noah's sons, David's sons, and a timeline of the captivity and return.
- [ ] **Maps: our own map engine in place of Leaflet, a sharp background and place names** (David, 2026-12-21: "add to the
  biblepedia roadmap to replace the leaflet with our own backend as well. also, i noticed that our map is low resolution when
  zoomed in, and has no map data for major places"). What the maps ran on before: Leaflet 1.x, self-hosted
  (formerly `assets/js/leaflet-loader.js`), drawing our own background (`assets/js/base-map.js`, built by `scripts/build-map-base.py`)
  in place of CARTO's tiles since Step 0. Every map uses it: Maps, Time-lapse, Passage Study places, Biblepedia and the reader's place maps.
  Why it blurs (measured 2026-12-21): the background is four fixed pictures, not tiles. The world sheet (3961 px over 87° of
  longitude) is sharp only to zoom 6. Outside the Levant (Egypt, Babylon, Persia, Asia Minor, Greece, Rome) nothing sharper
  exists, so at zoom 9 it is stretched 8 times. The Levant sheet is sharp to zoom 10 and stretched 4 times at 12, and the
  Jerusalem sheet is sharp to 13 and stretched 4 times at 15. Why no places: the background carries only 13 names (seas and
  rivers). The 900 located places in `data/maps/places.json` appear only as a map's own markers, never as names on the
  background, so Rome, Babylon or Jerusalem are unnamed unless a map pins them.
  Steps: (1) the background as tiles we build and serve ourselves: hill shading and land and water drawn per zoom level
  from public-domain data (Natural Earth, SRTM/GEBCO relief), cut into a tile pyramid under `data/maps/tiles/`, sharp at
  every zoom up to at least 12 everywhere in the Bible world and 15 around Jerusalem. Kept offline and on the box, and its size
  weighed against the offline download (by category, so maps stay optional). (2) Place names on the background from our own
  places data, ranked so major cities show first and smaller places appear as one zooms in, in their biblical names, never
  modern roads or borders. (3) Our own map code in place of Leaflet: pan and zoom (mouse, touch, keyboard), the tile layer,
  markers, routes, region shapes, popups and the time-lapse. Everything the five map users call is listed first, then each is
  moved over and checked, and the Leaflet files are deleted last. `tools/check-pages.mjs` keeps its "map draws a background"
  check, and gains checks that the tiles are sharp at high zoom and that the major places are named. Maps lane: B - Biblepedia (assigned 2026-12-21);
  guide `docs/agents/maps-engine.md`, progress `docs/agents/maps-checklist.md`. **Steps 1 and 2 done 2026-12-21** (David: "yes"): 12,120 relief tiles
  (40.5 MB), sharp to zoom 9 across the Bible lands, 10 from Greece to Susa, 12 in Israel and 15 in Jerusalem; 371 place names on the
  background that give way to the maps' own labels; the close-up tiles are their own offline category. **Step 3 done 2026-12-21**:
  every map runs on our own engine (`assets/js/kbs-map.js`, 48.7 KB minified against Leaflet's 147 KB), and Leaflet is deleted.
- [ ] **Visualizations on article pages** *(in progress — 2026-12-20)* (David, 2026-12-20: "identify articles, concepts,
  family trees, series of events, etc. that would qualify to be a good target for an improved visualization, diagram, etc.
  on the article page. I want impactful visualizations. Do a survey of the most common Christian visualizations, tools etc
  to communicate concepts as a starting ground, and we can build from there"). Steps: (1) survey the charts and diagrams
  study Bibles, Bible atlases, Bible software and teaching resources use most, and what makes them work; (2) list Biblepedia
  articles, concepts, family trees and series of events that would gain most from a diagram beyond the tables they now
  hold, ranked by impact; (3) show David the survey and the ranked list, then build the ones he picks, reusing the site's
  maps and timeline where they fit. Survey and list in [plans/article-visualizations.md](plans/article-visualizations.md).
  Progress (2026-12-20): steps 1 and 2 done (survey, 50 ranked candidates, overlap with N's maps and timeline agreed: link, never
  rebuild); ~~David picked (2026-12-20) the kings and prophets lanes, the patriarchs' tree and the tabernacle plan~~ (done 2026-12-20, b05c436cc). ~~David picked (2026-12-21) Passion week, the genealogy of Jesus and the Herods~~ (done 2026-12-21: Passion week as a four-Gospel harmony by day, 46 events, Friday as the historic view with Thursday and Wednesday noted; Matthew's and Luke's genealogies side by side, meeting at Shealtiel and Joseph, with the two classic explanations; the Herods' family with a table of who ruled which land). ~~Covenants, the feasts wheel and the seventy weeks~~ (picked and done 2026-12-21: the covenants from Adam to the new covenant as a chain of cards, each with its promise, sign and fulfilment in Christ, with the Reformed and dispensational readings labelled; the feasts on a year wheel with the BSB month names, the farming year and a panel for each feast, typology of the autumn feasts marked as interpretation; Daniel's seventy weeks with one bar for each of four readings). ~~The camp of Israel, the house of Omri and the judges~~ (picked and done 2026-12-21: the camp as a plan, each tribe drawn to its numbers and numbered by the order of march, with a panel for every tribe and Levite clan; Omri's house married into David's, with both Jehorams and both Ahaziahs; the judges' cycle from Judges 2 and a chart of every judge's years, with why they must overlap). ~~Levi and the high priests, Acts and the apostles~~ (picked and done 2026-12-21: Levi's family to Zadok and Abiathar with a table of every high priest Scripture names, to Christ; Acts as the rings of Acts 1:8 and a timeline of AD 30-68 with Paul's letters set where he wrote them, early and late Galatians both shown; the four lists of the Twelve side by side in their three groups of four). Also fixed: article pages with a wide diagram no longer scroll sideways on phones (the article grid column could not shrink). ~~A way to browse the diagrams~~ (David asked, done 2026-12-21: a Diagrams tile on the Biblepedia home opens ?cat=diagrams, every diagram as a card under Old Testament / New Testament / Across Scripture with what it shows and the articles it opens in, drawn in place on request; ?cat=diagrams#diagram-ID opens one; every diagram's footer links there. A new diagram needs a line in SECTIONS and BLURB in scripts/build-biblepedia-diagrams.py, which the script asserts). ~~The life of Christ, the house of David and Solomon's temple~~ (picked and done 2026-12-21: eight phases with the ministry to scale by John's feasts and which Gospels tell each part, the length of the ministry and AD 30 or 33 as views; David's family from Boaz and Ruth to Zerubbabel with Saul's house joined through Michal and Jonathan; the temple from above and from the south, to scale, every part with its verses). An article that opens one diagram now also shows folded the others it appears in. ~~Noah's ark~~ (David asked for the ark article, done 2026-12-21: lengths beside ships, a 747 and a football field to scale, the three decks from the side and end on with a person for scale, floor area and volume worked out from Genesis 6:15, and the flood year by the dates of Genesis 7-8; opens first on ark, and on noah and flood). ~~The twelve tribes, the exile, Herod's temple and the Shield of the Trinity~~ (David said continue, done 2026-12-21: six tribe lists from Genesis to Revelation grouped by mother, with why Joseph counts twice, why Levi has no land and why Dan is missing; the exile as a to-scale timeline of the three deportations and three returns, with rulers, prophets and both counts of the seventy years; Herod's temple from the Mishnah's measurements, courts as rings of access, inner court drawn larger; the Shield with a verse for each line and why water, egg and sun pictures fall short. New kinds: timeline and shield; plan gets a scale and a paint order). ~~The canon shelves and money in days' wages~~ (done 2026-12-21: the books Protestants, Catholics and the Orthodox receive, with the Protestant Apocrypha shown and Trent, Article VI and Jerusalem 1672 as views; New Testament money from the lepton to ten thousand talents on a log scale of days' wages, with the Old Testament weights as a ladder). ~~Grids comparing views~~ (done 2026-12-21, read by N - theology: the Lord's Supper, baptism and the millennium). Lane guide and checklist: docs/agents/biblepedia-diagrams.md. Next: David picks from the ranked list again.
- [x] **Biblepedia navigation and search review** (David, 2026-12-20: "evaluate the biblepedia navigation and search scheme") *(done 2026-12-21)*. Map of entry points, browse, article navigation, the three searches and redirects done. ~~Lists stopped silently at 400 entries; moving between articles in the page never changed the address, title or Back~~ (done 2026-12-20: every entry listed with a letter bar on long lists, list entries are links; in-page moves push the address and tab title, Back/Forward re-render). ~~Site search showed no Biblepedia results beyond one exact-id lead; Biblepedia search ignored aliases; encyclopedia articles had no way back to our article~~ (done 2026-12-21: site search has a Biblepedia section and leads that follow other names, e.g. Calvary → Golgotha, and link to the static pages; Biblepedia search matches other names and ignores accents; 3,732 encyclopedia entries link back to our article through `data/encyclopedia/<work>/bp.json`; the letter bar is now a multi-select filter kept in the address as `&l=`, as David asked). ~~Left from the review~~ (done 2026-12-21): Biblepedia search shows 50 per group with "Show all", and results are links; the home count is articles only (other names no longer counted); other names are listed in A–Z and category lists with "aka", and two articles under one title (Ammon, Midian) are both listed; the breadcrumb category links to its list; `scripts/repair-biblepedia-source-ids.py` made every article's `source_ids` name real Easton, Smith and ISBE entries (358 articles: 261 found, 166 the work has none), and the page falls back to them, so the 45 hidden source sections show; an article now loads by its source_ids without the three dictionary indexes (~3.5 MB) and a pre-rendered page stays on screen until the full view is ready; Nave's and Torrey's topic links, which the old /dictionary/ page dropped on the Biblepedia home, open a topic view (`?nave=` / `?torrey=`) with every verse and our article; accented headwords are title-cased properly (Lipschütz, Lévy, Châtel: 100 headwords, 15 NSH and 85 JE). Rerun the repair script after adding articles.
- [x] **Modern questions** (2026-12-16): 88 answered from Scripture and the historic church, in [/answers/](https://kingdombiblestudy.com/answers/). To
  correct or add one, edit `docs/plans/answers/` and run `scripts/add-answers.py --write`.
- [ ] **Modern questions, owner's review**: the owner reads the live pages ([plans/modern-questions.md](plans/modern-questions.md)).

- [ ] **Step 13, apologetics** (owner-approved 2026-12-21; reviewed the same day). **Scheduled: the first edition, 42 pages**
  ([plans/apologetics-first-edition.md](plans/apologetics-first-edition.md); checklist
  [agents/apologetics-checklist.md](agents/apologetics-checklist.md); lane guide [agents/apologetics.md](agents/apologetics.md)).
  It includes six pages of the evangelist's work, the Romans Road among them ([plans/evangelism.md](plans/evangelism.md)), which the owner added to this lane.
  B - Mgr gave the lane the Answers files and the imports, and N - theology gave four rulings
  ([agents/apologetics-rulings.md](agents/apologetics-rulings.md)), both 2026-12-21. Next: fetch
  14 works. The wider plans are the map, listed in the lane guide, and are not scheduled until the owner has read the first
  edition. No new section is added before then.

### Content review follow-ups (2026-12-15)

- [x] **JFB source gaps** (2026-12-20: no better edition needed. The printed 1878 JFB, read from archive.org, has only a short introduction for these chapters, mostly a cross-reference. Each introduction had been filed under the next chapter; it now sits in its own chapter): no usable JFB for Psalms 70, 108, 139, 141, 144, 146, Matthew 24 and 26,
  Mark 3 and 15; needs a better edition.

### Library — quality fixes, then expansion

> Plan and audit: [plans/library-quality-and-expansion.md](plans/library-quality-and-expansion.md).
> Owner's decisions 2026-12-12: fixes first (Butler and the confessions); re-add every work to
> the catalog; non-Christian scriptures go only to the NOMAD box for now; the reference
> encyclopedias go both into the site's dictionary layer and onto the box.

- [x] **Step 3c: subjects, reading paths and the damaged texts** *(2026-12-16)*. See the 3c row in
  [plans/site-evaluation-and-improvement.md](plans/site-evaluation-and-improvement.md). After any
  change to a text run `scripts/update-library-paths.py` and `scripts/update-library-search-index.py`.
- [ ] **Works with no recorded edition** (about 170 in `data/library/index.json`) came from the first
  importer, which dropped chapters from at least twelve works. Compare each with its source, and
  record the edition as it is checked.
- [ ] **Works we hold only in part** (`textType: selections`): the Westminster Directory and Form of
  Government, Luther's German Mass, Lateran IV, Vatican I, the 1662 Ordinal, Francis of Assisi,
  Jerusalem 1672, the Book of Common Prayer. Replace with whole texts where a free one exists.
- [x] **Butler and the confessions replaced with complete texts** *(2026-12-13)*. `butler-analogy`
  held another book (Howells' *The Garroters*); now Butler's *Analogy* (Malcolm ed., 303 notes).
  Westminster Confession and Larger Catechism (1647, with proof texts), 1689, Belgic, Dort,
  Thirty-Nine Articles, Augsburg, Smalcald, Dordrecht, Schleitheim, Methodist Articles and New
  Hampshire rebuilt whole by `scripts/import-library-texts.py`; the old abridged pages under
  `/library/<slug>/` now redirect to the reader. Verse index rebuilt
  (`scripts/update-library-verse-index.py`), which also fixed the Confessions tab ("WCF
  undefined", links into the Bible reader).
- [x] **Catalog: 72 hidden works re-added** *(2026-12-13)*: 41 dropped on 2026-06-14 and 31 never
  listed (`scripts/update-library-index.py`); section counts and tradition tags corrected;
  `edition`/`source` recorded for rebuilt works.
- [ ] **Savoy Declaration** is still the 802-word abridgment: Schaff gives the Confession only as its
  differences from Westminster; a full 1658 text is needed (Walker 1893 is one source).
- [x] **Mechanical cleanup** *(2026-12-13, `scripts/clean-library-texts.py`)*: punctuation
  re-decoded in Calvin I–II, Brainerd, *Everlasting Man*; 2,000+ notes placed beside their
  citations (Calvin II, Pascal, Newman, Ryle, Spe Salvi, Deus Caritas Est); Pascal's title page,
  contents, index and transcriber's notes removed; Chrysostom and Origen headings repaired;
  Zwingli's split words rejoined; Catherine's accents; stray scan symbols in Bede and Gregory;
  113 of the *Imitation*'s 114 lost chapter initials restored; Bonaventure serves its fuller text.
- [ ] **Re-import *Divino Afflante Spiritu* and *Rerum Novarum* with their notes** — the files never
  had them; their markers were removed in the cleanup.
- [ ] **Remaining OCR** in Bede, Gregory's *Morals* and Zwingli (garbled Greek, "voL", "lOs") needs
  a cleaner source rather than more regexes.
- [x] **Excerpts replaced with full texts** *(2026-12-13, `scripts/import-ccel-works.py`)*: City of
  God, On Christian Doctrine, On the Trinity, Tractates on John, Eusebius, On the Incarnation,
  Five Theological Orations, John of Damascus, Bondage of the Will, Catherine's Dialogue,
  Pseudo-Dionysius, Dark Night, Interior Castle, Owen's Mortification, Bonaventure, Watson's Body
  of Divinity, Pilgrim's Progress (both parts), Eckhart's Sermons — from CCEL, with the editors'
  notes as footnotes.
- [x] **The seven ecumenical councils** *(2026-12-13)*: Nicaea I, Constantinople I, Ephesus,
  Chalcedon, Constantinople II, Constantinople III, Nicaea II — the councils' documents from NPNF
  II.14 (creeds, definitions, letters such as Cyril's and Leo's Tome, canons, extracts from the
  Acts), without Percival's introductions, excursus and canon notes; the old `/library/<slug>/`
  council pages redirect.
- [x] **Wave 1, the spine of church history** (plan §5). *Done 2026-12-13:* Schaff's *History
  of the Christian Church* (8 vols.), Eusebius' *Life of Constantine*, Socrates, Sozomen,
  Theodoret, Bede (`scripts/import-library-history.py`, CCEL); Ayer, Thatcher & McNeal, Bryce,
  Gregory of Tours (Brehaut's abridgment), Evagrius (`scripts/import-gutenberg-works.py`);
  Henderson, Hus (`scripts/import-wikisource-works.py`); *Cambridge Medieval History* II,
  Fortescue's *Orthodox Eastern Church* and *Lesser Eastern Churches*, Wigram
  (`scripts/import-scanned-works.py`: proofread Wikisource chapters where they exist, cleaned
  archive.org OCR for the rest); from Schaff's *Creeds*, the Irish Articles, the Second Helvetic
  Confession, the Formula of Concord (Epitome) and Philaret's Longer Catechism
  (`scripts/import-schaff-creeds.py`). *Left for later:* Mogila's *Orthodox Confession* (Schaff
  has only Greek and Latin; Overbury's 1898 English is a candidate) and the Formula's Solid
  Declaration (Triglot, 1921). *Not available:* Hurlbut (the only scan is the 1933
  revision, whose added matter may still be in copyright); Kidd's *Documents of the
  Continental Reformation* (mostly untranslated Latin and German). *To improve:* the OCR
  chapters (CMH II all, Fortescue OEC XII–XIII, LEC VI–XIV, Wigram IX–XIV) have their
  footnotes left out and some residual misreadings; replace them as Wikisource proofreads them.
- [ ] **Still excerpted, needing a clean transcription:** Kuyper's *Lectures on Calvinism* (CCEL's
  copy has no text; the 1899 scan interleaves long Dutch/German footnotes with the lectures) and
  Francis' *Writings* (Robinson 1906: Wikisource has 2 of 27 parts; the scan garbles the Gothic side
  headings into the text). Gregory's *Morals* (selections; no clean full text yet).
  `watson-body-of-divinity-vol1` now duplicates part of the full Watson. Maximus, Palamas and
  Symeon have no pre-1931 English translation, so they stay as selections.
- [x] **Notes beside their text** *(2026-12-13)*: the reader dropped `<aside>` notes from sub-paged
  sections and showed the rest only on a section's last chapter page (10,185 of 13,280). Each
  note now follows the paragraph that cites it (`clean-library-texts.py` place_notes), the reader
  pages ASIDE with its paragraph, and notes and markers are styled.
- [x] **Reader** *(2026-12-13)*: edition, source, summary/selection/modern-spelling labels and a
  reading-level badge in the header (live and static page); text size shared with the Bible
  reader (`bsw_fontsize`) and line spacing (`bsw_lib_lineheight`); a "jump to chapter" list in
  long sections; ARIA labels on section and chapter navigation; Greek and Hebrew marked with
  `lang`; "Start here" on the library page; modern-spelling copies of Tyndale, Cranmer, Bullinger
  and the 1662 BCP (`scripts/make-modern-spelling.py`), linked both ways.
- [x] **Wave 2, Christianity and Islam** (plan §5). *Done 2026-12-13, batch A* (clean texts,
  `scripts/import-library-islam.py`): al-Ghazali's *Confessions* and *Alchemy of Happiness*,
  Timothy I's *Apology*, Aquinas' *Summa contra Gentiles* (Rickaby, abridged), Arnold, Macdonald,
  the *Alexiad*, Villehardouin, Pears, Hughes' *Dictionary of Islam* (with a `perspective` line).
  *Done 2026-12-14, batch B* (archive.org scans, `scripts/import-library-islam-ocr.py`): Usamah
  ibn Munqidh (Hitti 1929), Baha ad-Din (PPTS 1897), Ibn Battuta (Gibb 1929), Ameer Ali (1922),
  al-Kindy (Muir, 1887 ed.), Zwemer's *Raymund Lull* (1902), Pfander's *Mizan ul Haqq* (Weakley
  1866), Dozy (Stokes 1913), Krey (1921), Joinville (Marzials 1908); `perspective` lines on
  al-Kindy, Pfander and Zwemer.
- [ ] **Pickthall's Qur'an (1930), box only** (plan §7.2): needs a box-only library pack in
  nomad-pantry; never in this repo.
- [ ] **Wave 3, other beliefs** (plan §5). *Done 2026-12-14, batch A* (clean texts,
  `scripts/import-library-beliefs.py`, 27 works): Clement's *Exhortation*, Lactantius (*Divine
  Institutes*, *Deaths of the Persecutors*), Athanasius *Against the Heathen*, Symmachus and
  Ambrose on the Altar of Victory, Eusebius' *Preparation for the Gospel*, Julian's *Against the
  Galileans*, Plato (*Apology*, *Phaedo*, *Timaeus*), Plotinus; Hippolytus' *Refutation*,
  Augustine's *Reply to Faustus*, the *Acts of Archelaus*; Josephus (three entries), Philo
  (selections), Edersheim, Halevi's *Kuzari*, Maimonides' *Guide*; 1 Enoch, Jubilees, the
  *Testaments of the Twelve Patriarchs*; Ephrem, Aphrahat; *The Way of a Pilgrim*, Khomiakov;
  the *Kebra Nagast* (with a `perspective` line). New in the browser: `jewish` and `classical`
  traditions, an `ancient` era, `philosophy` and `apocrypha` types. *Done, batch B part 1*
  (`scripts/import-library-beliefs-b.py`): Marco Polo (Yule–Cordier, with notes), Budge's
  *Paradise of the Holy Fathers*, M. R. James' *Apocryphal New Testament* (Wikisource + OCR),
  Isaac of Nineveh (Wensinck). *Done, batch B part 2* (archive.org OCR): Elishe's *Vartan*,
  Saeki's *Nestorian Monument*, Mingana's *Early Spread* (Central Asia and India), Stewart's
  *Nestorian Missionary Enterprise*, Rubruck (Rockhill), Legge's *Religions of China*, WMC 1910
  vol. IV, the *Russian Primary Chronicle* (Cross 1930). *Done, its own batch*: Budge's *Book of
  the Saints of the Ethiopian Church* (all four volumes, archive.org OCR). *Waiting for a clean text*: the Psalms of Solomon (Gray's APOT
  translation interleaves with its commentary in every OCR tried). The "pagan witnesses" anthology is
  not needed: Ayer already gives Pliny and Trajan and Tacitus on Nero.
- [x] **Wave 3 scriptures, box only** (plan §7.2): *Built* in nomad-pantry
  (`content/build_scripture_pack.py`): Pickthall's Qur'an (Tanzil text), the SBE Avesta (avesta.org)
  with Moulton's Gathas (1913), and from Gutenberg the Gita (Arnold), Dhammapada (Müller), Analects and
  Tao Te Ching (Legge), Pirke Avot (Gorfinkle 1913, in place of Taylor's scan). Its Christian response
  notes are in (`content/scripture-responses.json`, 30 notes). *Installed* on the box 2026-12-14
  (`scriptures-other-faiths_2026-12.zim`, nomad-pantry 361ebe0f); panels and notes checked there.
- [x] **Christian response in every non-Christian work** (plan §7.1, David 2026-12-14): reader panel
  and passage notes; script and validator; add the missing polemics (Wilson, Goreh, Slater, Kellogg,
  Muir, McCaul, Lukyn Williams, Gregory Nazianzen on Julian); then the site's 18 works and the box's
  scriptures. *Done:* the reader, script and validator; the eight polemics; notes in all 18 site
  works (48); the box scriptures' 30 notes, installed and checked on the box. Layer complete; new
  non-Christian works get a response file when they are added.
- [ ] **Wave 4** (§5, started 2026-12-14): missions, the Americas, slavery, revival, and the
  Enlightenment critics with their answers. Batch A (clean texts) first, then batch B (scans).
  *Done:* batch A, 17 works (Equiano, Douglass, Woolman, Bradford, Las Casas and MacNutt,
  Livingstone, Hudson Taylor's *Retrospect*, Wesley, Finney, Erasmus' *Folly*, Dante, Hume, Paine,
  Gibbon, Harnack, Hodge), then Richard Allen's *Life* and *The Jesuit Relations, 1632–1635*.
  Batch B begun: Watson's *Apology*, Schleiermacher *On Religion*, Vitoria *On the Indians*,
  Crowther's Niger journal, Harnack *Mission and Expansion* vol. I (CCEL), Coleridge's Xavier,
  Edinburgh 1910 vol. I, Menno Simons' *Complete Works*, *The Fundamentals* (1917, 4 vols.).
  Batch B is in; held back: Harnack vol. II
  (OCR garbles Book IV's headings, Greek and Latin), Erasmus' *Enchiridion* (OCR runs margin glosses into the lines),
  Hudson Taylor's *China's Spiritual Need* (scan mostly maps), Bartleman (no free scan found).
- [x] **Pass 4: the Christian response to wave 4's critics** (David, 2026-12-14): response files for
  Hume (11 notes), Paine (14), Gibbon (11), Schleiermacher (8) and Harnack's *What Is Christianity?* (8);
  answering works added: Watson's *Apology for Christianity* (to Gibbon), Newman's *Grammar of Assent*,
  Hodge's *Systematic Theology* vol. I; Paley's *Natural Theology* re-imported (the old copy was the
  wrong book) (plan §5, wave 4).
- [ ] **Wave 5** (§5): reference encyclopedias inside Biblepedia (`data/encyclopedia/`,
  `assets/js/encyclopedia.js`). *Done:* the layer; Wace's *Dictionary of Christian Biography*
  (928 articles); *The Catholic Encyclopedia* (11,599); the *New Schaff-Herzog* (9,434: CCEL
  vols. I, II, IX, the rest from archive.org OCR by `scripts/encyclopedia_ocr.py`); *The Jewish
  Encyclopedia* (14,896, archive.org OCR, with Christian response panels and notes on its articles
  on Jesus, Paul, the New Testament, Christianity, the Messiah and the Crucifixion); Hastings'
  *ERE* (4,078 articles, archive.org OCR). *Next:* Kiwix packs for the box (through the
  manager). *Later:* ~~link ERE's Scripture citations~~ (done 2026-12-20, `scripts/link-ere-scripture.py`: 4,978 linked where the digits can be read only one way; 3,514 left); proofread
  the NSH, JE and ERE OCR's worst pages *(in progress — 2026-12-20; phase A done: 8,742 letter confusions corrected by `scripts/fix-encyclopedia-ocr.py`, logged in plans/encyclopedia-ocr-fixes.tsv; phase B, Greek and Hebrew read as letters, needs the page images re-read. Trial of 66 lines: gemma3:12b on the box invents Greek and Hebrew (77-78% of letters), a Sonnet helper reads 98-100%; Sonnet run approved by David 2026-12-20 and done the same day: gemma sorted 10,769 garbled lines on the GPU, Sonnet read the 5,776 likely ones in 20 batches with a spot check each, 2,782 line overrides (ERE 2,137, JE 635, NSH 10) in plans/encyclopedia-ocr-lines.tsv; unsure, two-column and facsimile lines keep the OCR)*. Phase A and B done; ~~the title-case bug in headwords with accented capitals ("LipschÜTz", "Adonai BeḲOl Shofar")~~ (done 2026-12-21: 100 headwords); ~~recover the ~5% of headwords the OCR pass misses~~ (done 2026-12-20: 33 NSH and 38 ERE articles recovered, 81 junk NSH running-head articles and the ERE's parts-list stubs removed; catchword coverage NSH 95.5%, JE 92.3%, ERE 95.9%, most remaining misses being misread catchwords; JE IX's misread headwords belong to proofreading).

### Looping work — fills the Studies tool (`/studies/`)

> Shared architecture: [plans/book-capstone-plan.md](plans/book-capstone-plan.md).
> The book pipeline is claimed + tracked in one place
> ([agents/study-pipeline-tracker.md](agents/study-pipeline-tracker.md)); COW +
> provenance derive their frontier from the data tree. Every loop commits per
> work-unit and must pass its validator before committing. No pushes without
> owner approval.

- [x] **COW synthesis loop — generation complete (2026-09-12)**. **1,189/1,189
  chapters**, all 66 books; the repair queue closed the same week. Every book is
  now treatment-eligible, **Psalms included** — that unblocks the long-pending
  Psalms treatment in the Book Treatment loop below.
  Procedure: [agents/cow-synthesis-loop.md](agents/cow-synthesis-loop.md).
- [x] **COW synthesis — polish and legacy rewrite COMPLETE** *(2026-12-06)*.
  Generation, repair, polish and the legacy rewrite are all done: `status` reads
  **1189/1189 synthesized, 0 to generate, 0 to repair, 0 to polish, 0 to
  rewrite**, with 10,078 verses stamped `cow-prose-rules-2026-08-09` and every
  one of them graded **A**. The last two chapters were john 3 (`743b1d6b`) and
  john 4 (`da72748b`), both landed from tracked handoffs under `docs/plans/`;
  their records are in [archive/john-3-synthesis-record.md](archive/john-3-synthesis-record.md)
  and [archive/john-4-synthesis-record.md](archive/john-4-synthesis-record.md).
  **The only work left in any queue is numbers 31, which is blocked** — see the
  entry below; its 42 verses are the whole of the remaining
  `legacy-unversioned` count and the whole of the remaining C/D debt.
  Procedure, still current if a queue is ever refilled:
  [agents/cow-synthesis-loop.md](agents/cow-synthesis-loop.md).
- [x] **Both poke Routines turned off** *(2026-12-14, owner-approved)*: "poke
  worker A (:13)" and "poke worker B (:43)" are disabled (not deleted) — re-enable
  them from claude.ai if a queue is ever refilled. The record below is kept for
  the lesson. Was: **The poke Routine should now be turned off, not merely slowed**
  *(owner action — the queues it feeds are empty)*. With polish and the legacy
  rewrite complete, every firing of this Routine now asks a worker to run a
  batch for which no chapter exists; the only chapter left is blocklisted. The
  backlog problem below is therefore moot for throughput and live only as
  wasted context: a worker still has to drain the queued copies before it can
  report that there is nothing to do. "COW synthesis — poke worker B (:43)"
  (`trig_019Kd3xEeRNyLNuth964AEu5`) fires hourly, but a worker consumes 1-2
  batches per context window. One window drained **67 byte-identical copies and
  left 56 still queued**, at roughly 20k tokens per drain. The backlog spends
  exactly the context the chapters need, and the pokes now cost more than the
  work they ask for. **Either slow the schedule to match real throughput or
  have the Routine coalesce.** This cost john 4 mid-chapter, before that chapter was finished from a handoff. Note
  that no human has answered twenty-plus reports from inside the loop, so a
  report is not a fix — the schedule needs changing at the Routine.
- [ ] **Nothing claims a chapter off the queue** *(it cost an hour of duplicated drafting before the queue emptied, and will again if one is refilled)*
  *(the loop runs two workers against one queue)*. The picker reads the data
  tree, not the plan directories, so it offered **john 3 with exit 0 while
  another session was already mid-chapter on it** — the handoff directories
  under [plans/](plans/) are currently the only coordination point, and they
  are invisible to `synthesis-loop.py next`. It worked out this time only
  because the two sessions happened to be on different chapters and each read
  the other's handoff before starting. Exit 5 already exists for "the other
  worker got there first", so the missing piece is a claim written at pick
  time and cleared at finish or on expiry.
- [x] **numbers 31 — source repaired and chapter rewritten** *(2026-12-14)*. Studylight
  still refuses automated fetches, so the source was checked against Bible Hub's per-verse
  pages for the same public-domain commentators. That settled the "missing" verses: no
  witness comments on vv.33-47 one by one — Gill ("from hence to the end of v.47"), JFB
  (32-47), Henry (25-47) and Keil and Delitzsch all treat 32-47 as one unit, filed under 32.
  `cow/numbers/31.json` now carries those keys present but empty, the nine JFB blocks on
  Numbers 7 are gone, and JFB's real notes on this chapter (twelve, at the start of each of
  his ranges) are in. The chapter is rewritten as nine pericopes (1-2, 3-6, 7-8, 9-12,
  13-18, 19-24, 25-31, 32-47, 48-54), all graded A and stamped to the current standard;
  the blocklist is empty and every queue reads zero.
- [ ] **Book Treatment loop** — the single per-book study that fills the Studies
  tool: **one Full Treatment** per book (auto-assembled intro + synthesized
  multi-perspective commentary in per-chapter divisions, chapter picker +
  lazy-load for big books). One tracker, agent-claimed. Entry:
  [agents/study-pipeline.md](agents/study-pipeline.md); tracker:
  [agents/study-pipeline-tracker.md](agents/study-pipeline-tracker.md).
  **Eligibility: only books with complete COW synthesis — all 66 since
  2026-09-12.** Done: **Philemon** (seed), **Hebrews**, **Romans** (16 ch),
  **Revelation** (22 ch); 62 books remain, none added since 2026-07-22 —
  **restarted 2026-12-14 with Psalms**: drafting on the local model with
  `scripts/generate-exposition-local.py` (see study-pipeline.md, "Local drafting"); drafts
  are reviewed before they are committed, and Psalms needs the big-book nav before going live. **Psalms is no longer blocked** — its
  synthesis is complete and its overview `_book.json` is already there as a
  head-start (not wired); it still needs a big-book nav (grouped by the 5 books /
  search) before its 150-ch picker scales.
- [x] **COW synthesis quality debt — 43% of the corpus is filler** *(closed: repair
  done 2026-09-12, polish and legacy rewrite done 2026-12-06; only numbers 31 left,
  tracked above)*
  *(audit done 2026-08-09, repair NOT started —
  [plans/cow-synthesis-quality-audit.md](plans/cow-synthesis-quality-audit.md))*.
  The 2026-07-22 mass batch (19,178 verses, 88% of the corpus) reached the
  350-word floor with stock carrier phrases and re-quoted scripture: 9,354
  grade-D verses across 356 chapters. Everything generated 07-23 onward is
  clean (0.0%), so the current per-chapter procedure is sound and the debt is
  historical. Anti-template lint recovered as
  `scripts/audit-synthesis-quality.py`. **Prevention is DONE (2026-08-09):** the
  six prose rules are in the loop prompt, the lint is a required pre-commit gate
  alongside the validator, and the owner chose the `thin` exemption for the
  350-word floor (source-checked, implemented in `validate-synthesis.py`).
  **The repair is DONE (2026-09-12)**: the grade-D population is down from
  ~9,354 verses in ~356 chapters to **41 verses in one chapter** — numbers 31,
  which is blocklisted on a source defect (see its entry above). What is left is
  softer debt, tracked as its own item above: 1,063 grade-B verses and the 8,700
  verses still stamped `legacy-unversioned`.
  `scripts/synthesis-frontier.py` derives all four queues (repair / generate /
  polish / legacy) from the qa metadata, `synthesis-loop.py` drives it unattended (verify → lint →
  fidelity → stamp → gate → commit, reverting anything that fails), and the
  repair procedure is documented in
  [agents/cow-synthesis-loop.md](agents/cow-synthesis-loop.md). Launch prompt:
  [agents/cow-synthesis-loop-prompt.md](agents/cow-synthesis-loop-prompt.md);
  the run's notebook is
  [agents/cow-synthesis-notes.json](agents/cow-synthesis-notes.json) — read it
  after a run, it is where an unattended loop puts what it could not stop to ask.
  **Scheduled since 2026-08-14**: two Routines fire a bounded 3-chapter batch
  every 30 minutes into a fresh session, using
  [agents/cow-synthesis-scheduled-prompt.md](agents/cow-synthesis-scheduled-prompt.md).
  Those runs overlap, so they pick with `--spread 40` and land work with
  `finish --push`, which drops a chapter another run already finished (exit 5)
  instead of clobbering it. Progress is the two meters in
  `synthesis-loop.py status`, not the number of runs.
  **Tooling fix 2026-08-15**: the expansion ratio now measures a pericope
  against the union of the verses its `range` covers, as the thin exemption
  always did — measuring the start key alone made every ranged entry read as a
  stretch it was not (Numbers 32 `18-19` at a reported 9.6x is really 1.09x;
  Numbers 7 reported up to 24.1x). `QA.span_source_text` is the one answer to
  "what does this entry stand on", used by both `synthesis-fidelity.py` and the
  `expansion` that `backfill-synthesis-qa.py` stamps; the 50 affected entries in
  the four range-using chapters were re-stamped with the new
  `--keep-generated`, so only the numbers moved.
  **The lint is now a CI gate** (`validate.yml`), exempting the legacy debt via
  `qa.standard` so it is green today while protecting all new and repaired work;
  the exempt count doubles as the repair progress meter. **The backlog is now
  machine-readable**: every verse carries a `qa` block with the standard it was
  written to and the grade it scored, so the repair loop can select work by
  query (`qa.grade == "D"`) instead of re-scanning. **Also found: 101 verses
  attribute views to a commentator absent from every source corpus** (98
  Ellicott, in Joshua and Nehemiah) — flagged `UNSOURCED` by the lint and
  recorded per-verse as `qa.ungrounded_voices`.
- [ ] **Provenance loop — add `_source` fields** across the data tree, AI-generated
  content first. [agents/provenance-loop.md](agents/provenance-loop.md).
- [ ] **Owner: run [REVIEW-CHECKLIST.md](REVIEW-CHECKLIST.md)** (19 points,
  2026-07-14). Item 13's answer (which dossier sections you use) gates the
  workshop.js purge below.
- [ ] **Recover from the other machine** (working/ tree): `site-overview.md`,
  `*_AGENT_GUIDE.md` / `*_SCRIPT_GUIDE.md`, `*_PROGRESS.md`, `MOTIFS_DESIGN.md`,
  `CODING_RULES.md`, `CODING_PHILOSOPHY.md`, and the generation scripts
  (`cow-merge.py`, `split-commentary.py`, `link-refs.py`, the anti-template
  lint). Commit knowledge into `docs/` + `scripts/`; then update the two
  MOTIFS_DESIGN pointers (`assets/js/biblepedia.js:49`,
  `data/biblepedia/motifs.json` note).
- [x] **OL-DESK-PLAN Phase 4b** ([plans/OL-DESK-PLAN.md](plans/OL-DESK-PLAN.md)) — done 2026-12-22:
  `/translation/workshop/` forwards with its parameters; the dead code went 2026-12-16 (5,135 → about
  2,770 lines); the primers stay retired and the verse page's Grammar tab links the site's own course.
  The 21 MB of unread `data/translation/` files were removed earlier (b93dc65fe).

## Next

- [x] **Topical study: How the Church Took Shape** (2026-08-27) — single-page
  hand-authored study at `topics/doctrine-sacrament-order/` on the
  `topic-guide.css` component set (sticky TOC, no per-study CSS), registered in
  the `topical` array of `data/books-content.json`. Owner-requested subject: the
  doctrines, sacraments, and hierarchy of Christianity — when each developed,
  why, the Bible's supporting texts, when things split, how the branches differ
  now, and the through line of the faithful. Twelve sections in three arcs
  (doctrine: rule of faith/creeds/canon → Trinity/Christology → sin/grace/
  justification; sacraments: category-and-count → baptism → supper; hierarchy:
  NT pattern → elders-to-patriarchs), then the four great splits (431, 451,
  1054, 1517) on a timeline, a six-row branch-comparison table (`tg-compare`),
  and a closing through-line section anchored on Acts 2:42 / Eph 4:4–6 /
  Rev 7:9–10. Complements the chronological Walk Through Church History
  (thematic vs. era-by-era; cross-linked both ways via Related Studies).
  Primary-source quotes (Didache 7/9/15, Ignatius Smyrn. 7–8 + Eph. 20,
  Irenaeus AH I.10.1, Vincent Comm. II.6, Orange 529, Chalcedon definition,
  Augsburg IV, 39 Articles XXV, Schleitheim I, 1 Clement 44) verified verbatim
  against `data/library/` with `/library/read/<id>/` links; out-of-corpus quotes
  (Justin 66, Jerome, Gregory the Great) cited by standard editions. All 224
  `data-ref` anchors machine-checked against `data/bible/BSB` (parseRef-
  equivalent grammar, incl. single-chapter-book forms `Jude 3`, `Jude 24-25`);
  TOC anchors, Library links, and cross-study links all verified.
- [x] **One Full Treatment page** built — `topics/[book]/commentary.astro`: rich
  intro (overview, timeline, key people, vocabulary, language, reception, literary/
  cultural) + synthesized commentary in per-chapter divisions + per-chapter
  reflection + chapter-picker/lazy-load. **Philemon** seeds it. (2026-07-20 reshape
  collapsed the three tiers into this; the Guide/Study-Guide pages + docs were removed.)
- [ ] Retire/redirect the hand-authored `topics/psalms/` {index,deep-dive} pages +
  `study-guides/psalms/` once the Psalms Full Treatment is generated (reframe folds
  their content in — see [agents/study-pipeline.md](agents/study-pipeline.md)).
  **Done:** Hebrews, Romans, Revelation — their `topics/<book>/{index,deep-dive}`
  (+ `study-guides/hebrews/`) now redirect to the Full Treatment. Also still to do:
  the `/study-guides/` hub itself once Psalms is retired.
- [x] **Delete stale remote branches** — done 2026-12-14 with owner OK: nine merged
  `claude/*` / `ccr-*` branches deleted; the four open dependabot PRs (#6 svgo, #7
  sharp+astro, #13 undici, #14 devalue) closed with their branches.
- [x] **Dependency bump** — done 2026-12-14 from a clean clone: astro 7.2.8 → 7.5.1,
  @astrojs/sitemap 3.7.3 → 3.7.8 (brings vite 8.4.3, devalue 6.0.4, undici 8.14.1,
  zod 4.6.7, source-map-js 1.3.0). Audit 11 → 4 (all moderate). `esbuild` is now a
  declared devDependency: tools/build-assets.mjs imports it and it used to arrive only as
  a hoisted vite dependency (override now `$esbuild`). Build output compared page by
  page with the old build: identical apart from whitespace and bundle hashes.
- [ ] **Stale COW tags: voices fewer than the prose names** (found 2026-12-14 by the Psalms
  drafter). In these Psalms entries `cow-synthesis-tags` `voices` (and probably `schools`/`debates`)
  still describe an older, shorter prose: 4:7 (lists Henry; prose names Gill, Spurgeon, Clarke,
  Ellicott too), 4:8, 1:1 (Spurgeon), 1:3 (Henry), 2:10 (Delitzsch), 17:13 and 36:11 (Augustine).
  The qa stamp still says `tags-match`, so that check doesn't catch it. Re-derive the tags from the prose
  and extend the check to all books. The exposition drafter now allows any voice the prose names.
- [ ] **css-what advisory (moderate, build-time only)** — astro → svgo 4.1.0 →
  css-select 6 / css-what 7; the fix is css-what 8.1.0, which svgo does not accept yet.
  npm's suggested fix (downgrade astro to 5) is wrong. Bump when svgo releases.
- [ ] Audit leftovers ([archive/AUDIT.md](archive/AUDIT.md)): verse-ranking
  depth (proximity/length normalization); sw.js precache tiering (225 assets on
  install); phone reader-toolbar density; answers build scans the BSB twice;
  Desk A/B/C link groups; answers preview caps/notes.
- [ ] About page (`src/pages/about/index.astro`): its prompt copies now mirror
  `docs/agents/` — keep them in sync when prompts change.
- [x] **Reader: per-chapter commentary in multi-chapter views** (2026-09-13) —
  owner-reported: with several chapters on the page ("John 3; John 4", "John 3-4",
  a whole book), Commentary mode showed the FIRST chapter's notes against every
  later chapter. `_commModeChData` held one chapter's data per source, but
  `_buildCommGrid` renders a grid per result group and a whole-book view puts all
  150 chapters in ONE group, so every cell resolved against chapter 1's file.
  Data is now keyed `<srcId>|<bookId>:<ch>` and looked up from each verse's own
  `data-book`/`data-ch`, so books and chapters both resolve. Two things keep the
  cost down: only the selected source is fetched (was: all five, always), and an
  IntersectionObserver fetches a chapter as it nears the viewport — whole-book
  Psalms went from 150 files/~15 MB/20.5 s to 2 files/4.2 s, the rest arriving on
  scroll. The same first-book-wins defect in Cross-Refs mode is fixed alongside
  (Romans 8 was given John's cross refs). Grid building also moved out of the
  render loop into `_applyInlineGridModes` at the end of `_finalizeLookup`: it ran
  while only group 1 existed, which is why a second group never got its own data.
  Verified in Chromium against the live data tree — multi-ref, chapter range,
  cross-book, all three sources, source switching, paragraph view, scroll-in.
- [x] **Discipline: catch-up + manual ticks** (2026-08-09) — two owner-reported gaps.
  (1) A missed reading-plan day was invisible and unmarkable: the card only ever
  showed *today*. Enrolled plans now carry a **catch-up list** (every past
  unmarked day, with its calendar date, its passage links and a tick), and the
  **full schedule is clickable**, so any day — past, today or ahead — can be
  marked or unmarked. That is the "select the date" path. (2) The home-page and
  Discipline checklists were read-only and purely auto-detected, so a devotional
  read on paper never counted. `tracker.js` now carries a **three-state manual
  override** per discipline per date (force-on / force-off / auto) that every
  `is*Done` consults first; the home checklist circles are buttons. Covered by
  27 unit assertions + 20 browser assertions (see the commit).
- [x] **Topical study: The Faith Once Delivered — Apostolic and Confessional
  Belief** (2026-09-13) — single-page hand-authored study at
  `topics/confessional-apostolic-beliefs/` on the `topic-guide.css` component set
  (sticky TOC, no per-study CSS), registered in the `topical` array of
  `data/books-content.json`. Owner-requested subject: confessional and apostolic
  belief for a modern believer, with the overlap identified, per-denominational
  development traced, and a final table of confessional beliefs by tradition with
  the supporting evidence. Ten sections — the *apostolic* / *confessional*
  distinction (source vs method, `homologia`, `norma normans` vs `norma normata`);
  the proto-creeds inside the NT (1 Cor 15:3–5 with the
  `paredōka`/`parelabon` transmission pair, Rom 10:9, 1 Cor 8:6, Phil 2:6–11,
  1 Tim 3:16, Eph 4:4–6, Heb 6:1–2) and the `parathēkē` deposit language;
  the pre-Nicene rule of faith in three independent witnesses (Irenaeus,
  Tertullian, Origen) plus the Old Roman Symbol; the four ecumenical creeds
  including `homoousios` and the filioque; **the overlap** — a 13-row table of
  what is confessed in common, each row carrying both its confessional anchor and
  its scriptural anchor, plus the 1999 Joint Declaration on Justification as a
  genuine convergence and six honest exceptions (Oriental Orthodox/Assyrian,
  filioque, Nicaea II, Oneness Pentecostalism, lapsed subscription,
  non-Trinitarian groups); **per-denominational development** — a 13-row era
  timeline then a tradition-by-tradition account of why each confession was
  written and what it was written against; the seven flashpoints with the note
  that six are downstream of authority; `quia`/`quatenus` subscription and
  three-order doctrinal triage; then **the deliverable** — seven comparison tables
  (authority, justification, baptism, the Supper, election/perseverance, church
  and ministry, last things), each row a tradition with its confessional evidence
  (document + article + quotation) and the scripture that position rests on;
  closing with a 30-row register of the confessional documents themselves.
  Internal divisions are stated rather than smoothed (Baptists on the Supper and
  on election; AG's deliberate silence on eternal security; millennial views
  flagged as cross-cutting rather than confessional). All 195 unique `data-ref`
  anchors verified against `data/bible/books.json` through the real `parseRef`
  logic — canonical book names, in-range chapters, single-chapter verse
  convention (`Jude 3`); 10 TOC anchors verified to match their section ids.
  Cross-links to Church Authority, Walk Through Church History, Holy Catholic
  Church, Justification, and Assurance of Salvation.
- [x] **Topical study: The Straight and Narrow Path** (2026-08-16) — single-page
  hand-authored study at `topics/narrow-path/` on the `topic-guide.css`
  component set (sticky TOC, no per-study CSS), registered in the `topical`
  array of `data/books-content.json`. Owner-requested subject: what it means to
  walk with the Lord. Nine sections — the narrow gate read in its Sermon on the
  Mount context (including the "strait"→"straight" mishearing and θλίβω, the
  pressed-in road); the `hithhallēk` walk vocabulary from Enoch to 1 John;
  doing what is right in one's own eyes (Judges 17:6 / 21:25, Deut 12:8,
  Prov 21:2) with the four external correctives; Korah's use of a *true* text
  (Exod 19:6) for personal gain, with four marks that separate it from honest
  disagreement and a note on the passage's own abuse; the wilderness grumbling
  that Jude 11/16 files alongside Korah, with the lament-vs-grumbling
  distinction (direction, not intensity) and Paul's Deut 32:5 inversion in
  Phil 2:15; love as the road's surface rather than a further rule; abiding
  (John 15, μένω) as what powers the walking; and endurance, with the
  call-to-endure / promise-of-preservation texts set in one table rather than
  resolved in favour of one tradition. Closes with a concrete-habits section.
  All 86 `data-ref` anchors use canonical book names and the single-chapter
  verse convention (`Jude 11`); TOC anchors and section ids verified to match.
  Cross-links to Korah's Rebellion, Assurance of Salvation, the Sermon on the
  Mount, and the Holy Spirit.
- [x] **Topical study: The Papacy** (2026-08-15) — six-part hand-authored study at
  `topics/papacy/` (Overview + Parts I–V + a **Sources** tab) on the
  `topic-guide.css` component set, registered in the `topical` array of
  `data/books-content.json`. Deliberately distinct from `topics/church-authority/`,
  which covers the general authority question and treats the papacy in one
  section; this study is the deep-dive. Method: the debate is unbundled into
  **seven separately-graded claims** (Petrine primacy → Rome → transmissible
  office → exclusivity → universal jurisdiction → infallibility), each side is
  stated at full strength before it is answered, and every patristic/conciliar
  quotation is taken from a primary text — most of them from `data/library/`, so
  the page links into `/library/read/<id>/` for the reader to check. Verified
  verbatim from the local corpus: 1 Clement 1/5/44, Ignatius *Rom.* salutation +
  ch. 4, Irenaeus *AH* III.3.1–3, Cyprian *De Unit.* 4–5 (the **primitive**
  recension — ANF prints it, so the "Primacy Text" phrases are correctly absent),
  Vincent *Comm.* II.6, Nicaea c. VI, Constantinople I c. III, Chalcedon c. XXVIII.
  All 95 distinct `data-ref` values were machine-checked against `data/bible/BSB`.
  A small scoped `<style is:inline>` block adds the two table/citation classes the
  shared component set lacks (`.pp-grade`, `.pp-src`).
- [x] **Topical study: Assurance of Salvation** (2026-08-09, extended 2026-08-15)
  — six-part hand-authored study at `topics/salvation-assurance/` (`index` hub +
  `part-1`…`part-6`) on the `topic-guide.css` component set: the OT→NT thread of
  salvation, the competing verses read in context, seven traditions at their
  strongest, the tests of faith, keeping the fire / the way back, and the
  whole-canon register. Registered
  in the `topical` array of `data/books-content.json` so it lists under
  `/studies/`. Structure and pastoral balance (even-handed) were owner-chosen
  before drafting.
  **Part VI (2026-08-15)** answers the owner's ask for exhaustive sourcing and a
  most-right stance that survives *all* of Scripture rather than a curated
  shortlist: ~200 passages walked corpus by corpus, the six hard texts the study
  had been avoiding worked closely, pinpoint confessional citations for all seven
  traditions, and a forced-reading count per position (frame 4 → **1**;
  "believers really fall" 15; Free Grace 9+; Trent 6) with the argument for why
  zero would be a warning sign rather than a win. All 549 scripture refs on the
  page are wired as `data-ref` anchors. The rest of the study was reconciled to
  six parts in the same pass — hero, page description, part kickers, the
  overview's part map, and forward links from Part II's and Part III's verdicts
  to the fuller register, so the earlier "carries every hard text" claim now
  reads at its true scope.
- [x] **Topical study: Korah's Rebellion** (2026-08-09) — five-part hand-authored
  study at `topics/korahs-rebellion/` (`index` hub + `part-1`…`part-5`) on the
  `topic-guide.css` component set. Registered in the `topical` array of
  `data/books-content.json` so it lists under `/studies/`. Part V (spiritual
  abuse) was owner-reviewed before the page was built.

## Done

→ [todo-archive.md](todo-archive.md)

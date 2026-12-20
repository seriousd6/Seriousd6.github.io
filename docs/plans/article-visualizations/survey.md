# Visualizations for teaching the Bible: a survey for a Bible encyclopedia

Scope: the charts, diagrams and visual tools that recur in study Bibles, atlases, reference works, theology teaching and digital Scripture projects. For each type: what it teaches, why it works or fails, how common it is, how hard it is to build as SVG/HTML, and where Christians differ. Images are described, not copied.

Ratings used throughout:
- **Commonness**: 5 = in nearly every study Bible and chart book; 1 = rare or niche.
- **Build effort** (static SVG/HTML from structured data): **L** = a day or less, template-able; **M** = a few days, needs layout logic; **H** = a week or more, or needs a large dataset or interaction.

---

## 1. Study Bible charts and diagrams

Modern study Bibles carry a lot of visual material. Crossway lists the ESV Study Bible at "200+ charts" and 240 maps and illustrations (the student edition has about 80). The NIV Zondervan Study Bible, Reformation Study Bible, Life Application Study Bible and NLT Study Bible are similar in kind, if not always in number. Older Bibles had fewer charts but more influential ones. The Scofield Reference Bible (1909/1917) shaped dispensational charts. Dake's Annotated Reference Bible (1963) put dense schematic charts in the margins. The Thompson Chain-Reference Bible teaches through its topical chain index and its "Archaeological Supplement" rather than through charts. The same 15 or so chart types recur in all of them:

### 1.1 Genealogies (Adam to Abraham, the patriarchs, the tribes, the line of David, Jesus in Matthew 1 and Luke 3)
- **Teaches:** continuity of the promise ("seed of the woman" to Abraham to David to Christ), and who is related to whom in narratives full of similar names.
- **Why it works:** it turns lists of names into a shape. The reader sees branching, the chosen line and dead ends. Peter of Poitiers' *Compendium historiae in genealogia Christi* (c. 1200) was already a scroll-shaped genealogy of Christ, so this is the oldest biblical diagram form still in use.
- **Failure modes:** charts that show every name lose the story, so prune to the line that matters and fold the rest. A second failure is putting dates on pre-Abrahamic generations without saying that this assumes no gaps in Genesis 5 and 11, and that the Masoretic, Septuagint and Samaritan numbers differ.
- **Differences to show:** Matthew's and Luke's lines of Jesus. The views are Joseph's line vs Mary's line, levirate marriage, and legal vs natural descent (Africanus, Annius, modern views). Whether the genealogies in Genesis have gaps.
- **Commonness:** 5. **Build:** M (tree layout, collapsible branches; data from Theographic or hand-curated).

### 1.2 Kings of Israel and Judah, with the prophets
- **Teaches:** the divided monarchy as two parallel lanes, with good and evil kings, overlapping reigns, the prophet active under each king, and the outside powers (Assyria, Babylon) pressing in.
- **Why it works:** 1-2 Kings switches back and forth between kingdoms, and a two-lane chart puts the story back in order. Colour for "did right / did evil" is a strong, simple key.
- **Failure modes:** single exact dates (for example "931 BC") shown as if certain. The figures depend on choices about coregencies, accession-year vs non-accession-year reckoning, and Nisan vs Tishri new years.
- **Differences to show:** Edwin Thiele's chronology (*Mysterious Numbers of the Hebrew Kings*, 1951; 3rd ed. 1983) is used in many study Bibles and the Cambridge Ancient History. Leslie McFall and Rodger Young refine it with added coregencies. Critical alternatives include Hayes-Hooker (1988) and Galil. Honest version: a lane chart with bars, plus a note or toggle naming the system; prefer "c." and range bars where a reign is uncertain.
- **Commonness:** 5. **Build:** M (horizontal swimlanes; data is small, about 40 kings and 16 writing prophets).

### 1.3 Tabernacle, its furniture and the priestly garments
- **Teaches:** the floor plan, the movement inward from altar to laver to Holy Place to Most Holy Place, and the theology of approach to God. Hebrews 8-10 builds directly on it.
- **Why it works:** Exodus 25-40 is hard to picture from the text alone, and a plan with labelled furniture is an immediate gain. A numbered path from the gate to the ark adds the teaching point.
- **Failure modes:** photo-realistic 3D renderings that invent details the text does not give, such as the colours of the coverings and the shape of the cherubim. A plan view is more honest.
- **Differences to show:** cubit length (about 18 in common vs about 20.6 in royal), and where the incense altar stood (compare Hebrews 9:4).
- **Commonness:** 5. **Build:** L-M for a plan view (rectangles to scale, labels, clickable items). 3D is H and not recommended.

### 1.4 Temples (Solomon, Ezekiel's vision, Zerubbabel/Herod) and Jerusalem plans
- **Teaches:** layout and growth. Herod's Temple Mount courts (Gentiles, Women, Israel, Priests) explain scenes in the Gospels and Acts (Acts 21; the "dividing wall" of Ephesians 2:14). City plans by period show Jerusalem expanding from the City of David to Hezekiah's walls to the city of Jesus' day.
- **Failure modes:** a single "Jerusalem" map with no date. The walls changed a great deal. The Second and Third Walls and the location of Golgotha are disputed.
- **Differences to show:** Golgotha at the Church of the Holy Sepulchre or Gordon's Garden Tomb (most archaeologists favour the Holy Sepulchre). Ezekiel 40-48 read as a literal future temple (dispensational) or as symbolic (most other traditions).
- **Commonness:** 4. **Build:** M (period-layered plan; the site's existing map engine could overlay walls by era).

### 1.5 Feasts and the Hebrew calendar
- **Teaches:** the seven feasts of Leviticus 23 on a year wheel or strip: month names, the agricultural season, the meaning and the New Testament fulfilment (Passover/cross, Firstfruits/resurrection, Pentecost/Spirit).
- **Why it works:** cyclic data suits a circle, and pairing each feast with its New Testament link makes the typology concrete.
- **Failure modes:** presenting typological "fulfilments" of the autumn feasts (Trumpets as the rapture, Tabernacles as the millennium) as settled. These are mostly dispensational readings. Calendar mismatch: Hebrew months are lunar and drift against Gregorian months.
- **Commonness:** 5. **Build:** L (radial or linear SVG, 12 to 13 segments).

### 1.6 Weights, measures and money
- **Teaches:** what a talent, denarius, shekel, cubit, ephah or Sabbath day's journey meant, in modern units and in daily wages.
- **Why it works:** expressing value in days' wages makes parables land. Ten thousand talents (Matthew 18) is about 200,000 years of a labourer's wages, and that number does the teaching.
- **Failure modes:** false precision ("1 talent = 75.6 lb"). Standards varied by period and region.
- **Commonness:** 5. **Build:** L (a table plus proportional bars; ideal as small inline "scale" graphics).

### 1.7 Harmony of the Gospels and life of Christ
- **Teaches:** which events appear in which Gospels, in what order, set against the years of Jesus' ministry and place (Galilee, Judea, Perea).
- **Formats:** a four-column table (the classic, from the Eusebian Canons of the 4th century to A.T. Robertson); a timeline with a map; Robert Rouse's visual harmony at viz.bible, which colour-codes each Gospel's material along a single timeline.
- **Failure modes:** forcing a single sequence where the Gospels arrange material by theme. A 1-year, 2-year or 3-year ministry length is sometimes shown as fact.
- **Differences to show:** a ministry of about 3.5 years (John's three or four Passovers) vs shorter. Birth c. 6-4 BC. Crucifixion in AD 30 or AD 33. Temple cleansing once or twice.
- **Commonness:** 5. **Build:** M (a matrix table is L; a linked timeline and map is M-H).

### 1.8 Passion week, day by day
- **Teaches:** Palm Sunday to Resurrection morning: each day's events, where they happened, and the verses in each Gospel.
- **Why it works:** a strip of 8 days with icons and a small Jerusalem inset is compact and memorable.
- **Differences to show:** crucifixion on Friday (majority, historic) vs Thursday or Wednesday (minority, from "three days and three nights", Matthew 12:40). John's Passover timing vs the Synoptics (Last Supper as Passover meal or not). Show the Friday layout with a noted alternative instead of three competing charts.
- **Commonness:** 5. **Build:** L-M.

### 1.9 Acts and Paul: journeys, chronology, letters
- **Teaches:** the three missionary journeys and the voyage to Rome on maps, plus a timeline that slots each letter into Acts.
- **Failure modes:** letter dates shown as facts. Journey maps that merge the three journeys into a tangle; separate panels or an animated sequence work better, and the site's time-lapse already covers this.
- **Differences to show:** Galatians early (South Galatian theory, before the Council of Jerusalem in Acts 15) or later (North Galatian theory). Where the Prison Epistles were written (Rome, Ephesus, Caesarea). Authorship of the Pastorals and of Hebrews. A possible release and fourth journey after Acts 28.
- **Commonness:** 5. **Build:** M (the map exists; the timeline-of-letters strip is L).

### 1.10 Herod family tree
- **Teaches:** which Herod is which: Herod the Great; Archelaus, Antipas and Philip; Agrippa I (Acts 12); Agrippa II with Bernice (Acts 25-26); and Herodias' double marriage.
- **Why it works:** it resolves the confusion that comes from one name used for four rulers in the New Testament.
- **Commonness:** 4. **Build:** L-M (a small tree; add New Testament reference tags on each node).

### 1.11 Covenants
- **Teaches:** the biblical covenants (Noahic, Abrahamic, Mosaic, Davidic, New) with parties, sign, promise and text. It often doubles as the backbone of a "story of the Bible" chart.
- **Differences to show:** see section 3.2; how the covenants relate is exactly where the traditions differ.
- **Commonness:** 4. **Build:** L (a card row or table).

### 1.12 Structure of the Old Testament canon
- **Teaches:** the Protestant 39 in five groups (Law, History, Poetry, Major and Minor Prophets), the Hebrew Tanakh's 24 books in three parts, and the Catholic and Orthodox deuterocanon.
- **Why it works:** a bookshelf image is the most common form, and for children it is often the first Bible diagram they meet.
- **Differences to show:** the canon itself differs (Protestant, Catholic, Orthodox, Ethiopian). Show all of them in parallel columns, not one shelf.
- **Commonness:** 4. **Build:** L.

### 1.13 Overall Bible timeline and book-placement chart
- **Teaches:** where each book's events and its writing fall in history (the "when were the prophets" chart), alongside world empires.
- **Failure modes:** a uniform scale that crushes the early chapters of Genesis, or a uniform-looking precision for the patriarchs and the Exodus.
- **Differences to show:** the Exodus about 1446 BC (early date, from 1 Kings 6:1's 480 years) or about 1270-1260 BC (late date, from Raamses in Exodus 1:11 and archaeology). The age of the earth (young-earth chronology vs old-earth views), which is best left off the axis entirely. Dates of Daniel and Isaiah 40-66 (traditional vs critical).
- **Commonness:** 5. **Build:** M (the site already has a timeline page; add uncertainty bands).

---

## 2. Atlases and reference works

### 2.1 Bible atlases (Carta, Holman, Zondervan, Oxford, Crossway's ESV Bible Atlas)
- The *Carta Bible Atlas* (Aharoni, Avi-Yonah, Rainey and others) is the scholarly benchmark: more than 270 small, single-event maps, each tied to a passage, with arrows for campaigns and routes. It shows that **many small event maps beat a few crowded ones.**
- The *Holman Bible Atlas* and similar popular atlases add terrain shading, then-and-now photographs and regional cross-sections (a west-to-east relief profile from the coast to the Jordan rift is very effective for explaining "going up to Jerusalem").
- **Recurring map types:** the Patriarchs' journeys; the Exodus route (with competing routes and Sinai locations); tribal allotments; the extent of David and Solomon's kingdom; Assyrian, Babylonian and Persian empires; Jesus' ministry; Paul's journeys; the seven churches of Revelation.
- **Differences to show:** the Exodus route and Mount Sinai (Jebel Musa vs Arabian proposals vs northern routes), and the location of Ai and other disputed sites. OpenBible.info's geocoding data gives a confidence score for each identification, so a map can grade certainty (solid vs hollow markers).
- **Commonness:** 5. **Build:** M per map on an existing engine. The relief cross-section is L-M.

### 2.2 Chart books: the *Rose Book of Bible Charts, Maps and Time Lines* and its successors
- Rose Publishing's chart books (Volume 1, about 230 pages, plus Volumes 2 and 3) are the most widely used chart books in churches. They include tabernacle and temple illustrations, the high priest's garments, then-and-now maps, a fold-out Bible timeline and a genealogy of Jesus, 12 tribes, book overviews, a translation comparison, and a Jerusalem timeline.
- Their style is bright colours, clean grids and many tables in place of diagrams. They show that **a well-designed table is often the right "diagram".** Their weakness is dates given with little hedging.
- H. Wayne House's *Chronological and Background Charts of the New Testament* and John Walton's *Chronological and Background Charts of the Old Testament* (Zondervan) are the academic counterparts: mostly tables, carefully sourced, and more willing to put competing views side by side, for example several Exodus date and crucifixion date columns. **This is the model for showing options honestly.**

### 2.3 Software timelines and visual libraries (Logos, Accordance)
- Logos's *Timeline* tool is a zoomable, layered timeline (biblical events, church history, world history) with uncertainty shown as fuzzy or ranged bars. Its *Factbook* and *Bible Facts* link people, places and events, and its "Visual Library" gathers thousands of maps, charts and infographics from licensed books. Accordance has a similar timeline and an atlas with a 3D terrain view and a drawable route layer.
- **Lesson:** layers (Bible, church history, world) that the user can switch on and off, and ranged bars instead of points.
- **Build:** H for a full zoomable multi-layer timeline; M for a two-layer static version.

### 2.4 BibleProject videos and posters
- BibleProject (Tim Mackie and Jon Collins) makes illustrated overview posters for every book in the Protestant canon (also published as a poster collection book) and theme videos (Temple, Covenants, the Day of the Lord). Each poster is a hand-drawn "map" of the book's literary structure: sections, main characters, recurring themes, drawn as a left-to-right journey. The posters are free to download for personal use.
- **Why they work:** they teach a book's *shape* and *argument*, not just its facts, and they unify text, image and structure. They are the most influential Bible visual of the last decade.
- **Caution:** they carry a definite reading (a biblical-theology, literary-structural approach; some readers object to particular emphases). They are copyrighted: describe and link, never copy.
- **Commonness:** high in churches since about 2015. **Build:** a "book outline band" (coloured sections proportional to chapter count, labelled with the movement of the book) is L-M; hand-drawn illustration is out of scope.

### 2.5 Chris Harrison's cross-reference arcs
- In 2007-2008 Chris Harrison and pastor Christoph Römhild drew all 63,779 cross-references in the KJV as arcs over a bar chart of the 1,189 chapters, with arc colour showing the distance between linked chapters. It won an honourable mention in the 2008 NSF/Science visualization challenge and is reproduced widely as an image of Scripture's unity.
- Harrison also built a network of about 2,600 people and places, linking names that occur in the same verse.
- **Why it works:** awe; it shows that Scripture is woven together. **Limitation:** it is decorative. It answers nothing specific, and since cross-reference lists are editorial (the Treasury of Scripture Knowledge base), the density reflects editors as much as authors.
- **Teaching use on a site:** filtered arcs work far better: "all New Testament quotations of Isaiah" or "references into Genesis 3".
- **Commonness:** 3 (famous, but one image). **Build:** M (arcs in SVG are easy; OpenBible.info's cross-reference dataset of about 340,000 votes-weighted links is free; filter to keep it readable).

### 2.6 viz.bible and Theographic
- Robert Rouse's viz.bible: interactive genealogies (Adam to Jesus, zoomable), "Who was alive in Jesus' day?" (lifespan bars of contemporaries), a Gospel harmony, chapter dashboards (people, places, words and timeline for each chapter), and a periodic table of Bible people.
- The underlying **Theographic Bible Metadata** (GitHub, CC BY-SA 4.0) is a knowledge graph of about 3,000 people, 1,200 places with coordinates from OpenBible, about 450 events, and verse links. It is directly usable for a static site, with attribution and share-alike.
- **Commonness:** 2 (niche, but the best open model). **Build:** M-H, depending on interactivity.

### 2.7 OpenBible.info
- Bible geocoding (every place, with candidate modern sites and confidence; CC BY), cross-references with community votes, and topical search. Its blog has a long series of experimental visualizations (for example, Bible places in Google Earth and sentiment across books).
- **Value:** honest uncertainty data for places, and free reuse licences. **Build:** L-M to consume.

---

## 3. Theology teaching diagrams

### 3.1 Shield of the Trinity (Scutum Fidei)
- First attested in a manuscript of Peter of Poitiers (c. 1208-1216). Four nodes (Father, Son, Spirit around the edge, God in the centre) and six links: "is" (*est*) from each person to the centre, "is not" (*non est*) between the persons. It is a compact picture of the Athanasian Creed's first half. It was widespread in the 15th and 16th centuries, including as heraldry.
- **Why it works:** it rules out the two classic errors at once (modalism: the persons are the same; tritheism: three gods) without pretending to explain the mystery. Public domain, and trivial to redraw.
- **Bad versions:** analogies drawn as diagrams (water/ice/steam, the three-leaf clover, the egg) tend to teach modalism or partialism. A note on why the shield avoids these is itself good teaching.
- **Commonness:** 4. **Build:** L.

### 3.2 Dispensational and covenant charts
- **Dispensational charts** (Larkin; Scofield's seven dispensations: Innocence, Conscience, Human Government, Promise, Law, Grace, Kingdom). Clarence Larkin, a former draftsman, drew wall charts and published *Dispensational Truth* (1918, expanded 1920; 90+ charts). His great chart "Rightly Dividing the Word of Truth" puts all history on one 22 x 11 inch sheet: the ages as arches or "mountain peaks" of prophecy, the church age as a valley between the two comings of Christ, the rapture, the tribulation and the millennium. These charts are visually powerful and very dense.
- **Covenant theology charts:** usually a single line of the covenant of grace running through successive administrations (Adam to Noah, Abraham, Moses, David, New Covenant), with a covenant of works before it and a covenant of redemption above it. They are less common as printed charts and usually drawn as nested or continuous bands.
- **Middle views:** progressive dispensationalism and progressive covenantalism or New Covenant theology (for example Gentry and Wellum, *Kingdom through Covenant*). They are usually shown as covenants that build and are fulfilled in Christ.
- **Honest design:** one shared timeline of the biblical covenants, with each system drawn as an overlay. Where do the breaks fall? Is the church a "parenthesis" (classic dispensational) or the continuation of Israel's line (covenant)? Do not adopt one system's chart as the encyclopedia's backbone.
- **Commonness:** 3 (strong in some circles, absent in others). **Build:** M.

### 3.3 End-times (millennial views) charts
- The standard comparison chart sets four timelines side by side: amillennial, postmillennial, historic premillennial and dispensational premillennial (pre-, mid- and post-tribulation rapture as variants). It appears in many systematic theologies and teaching handouts, and it is one of the most effective "differences" diagrams because the format forces equal treatment.
- Add the hermeneutical schools of Revelation (preterist, historicist, futurist, idealist) as a second small grid.
- **Commonness:** 4. **Build:** L-M (parallel horizontal timelines with markers).

### 3.4 Ordo salutis
- The order of salvation (calling, regeneration, faith, repentance, justification, adoption, sanctification, perseverance, glorification), often as a chain from Romans 8:29-30, the "golden chain" (William Perkins drew a famous elaborate chart of it in *A Golden Chaine*, 1591).
- **Differences to show (essential):** Reformed (regeneration precedes faith), Arminian/Wesleyan (prevenient grace, then faith, then regeneration), Lutheran (baptismal regeneration; justification central), Roman Catholic (justification as a process including sanctification, with sacraments) and Orthodox (theosis rather than a forensic chain). A parallel-column flow is the honest form. One chain alone presents a confessional position as "the" order.
- **Commonness:** 3. **Build:** L-M.

### 3.5 Chiasms and literary-structure diagrams
- An indented A-B-C-B'-A' layout (Genesis 6-9 flood, Leviticus' structure, the Abraham cycle, Mark's sandwiches, Philippians 2:5-11, the Johannine prologue). Common in study Bibles' introductions, the *NIV Zondervan Study Bible* and BibleProject.
- **Why it works:** indentation instantly shows the turning point and the parallel pairs, which is often where the author puts the emphasis.
- **Failure mode:** over-reading. Many proposed chiasms are imposed by commentators, and the same passage can be "chiasmed" several ways. Present as "a proposed structure (author)" with matching key words highlighted so readers can check it.
- **Commonness:** 3. **Build:** L (indented HTML with colour-matched pairs; easy to template from data).

### 3.6 The Bridge diagram and other gospel illustrations
- The Navigators' Bridge to Life (c. 1969): God and humanity on two cliffs separated by the chasm of sin (Romans 3:23, 6:23), with the cross as the bridge. Relatives include the Four Spiritual Laws (Campus Crusade, 1950s), the "Two Ways to Live" six-box sequence (Matthias Media) and the Romans Road.
- **Why it works:** a simple spatial metaphor with verses anchored to each part. **Limitations:** it is evangelistic, not encyclopedic. It foregrounds a forensic and individual view of salvation and can flatten other biblical images (adoption, union with Christ, new creation).
- **For an encyclopedia:** describe it in an "atonement" or "evangelism" article, perhaps alongside a small panel of the main biblical images of salvation, rather than as a central diagram.
- **Commonness:** 4 (in evangelical tracts). **Build:** L.

### 3.7 Church history trees: denominations and councils
- The familiar "tree of Christian denominations": one trunk to AD 1054 (East and West), then the Reformation branches (Lutheran, Reformed, Anabaptist, Anglican) and the later shoots (Baptist, Methodist, Pentecostal). Variants are made by nearly every tradition, and **each puts itself near the trunk**. Councils charts list the seven ecumenical councils (Nicaea 325 to Nicaea II 787) with the heresy addressed, the key figures and the outcome.
- **Failure modes:** a tree implies clean splits and a single line of descent. Mergers (United churches), the Oriental Orthodox split after Chalcedon (451) and the Church of the East after Ephesus (431) are often left out. Bias in placement.
- **Honest design:** a stream or alluvial chart over time, including the 431 and 451 splits, and a neutral note that churches differ on which body is the continuation of the early church. Councils: a clean table plus a small timeline, noting which councils each tradition accepts (Protestants generally the first four to seven; Orthodox seven; Catholics 21).
- **Commonness:** 4. **Build:** M-H (an alluvial chart is the hardest SVG layout here; a curated static tree is M).

### 3.8 Creeds' structure
- The Apostles' and Nicene Creeds laid out in their three articles (Father, Son, Spirit and the Church), with a parallel column showing the 381 additions and the Western *filioque*. Side-by-side text with highlighted differences is the whole diagram.
- **Commonness:** 2-3. **Build:** L.

### 3.9 Other theology diagrams that recur
- **Hypostatic union / Chalcedon:** two natures, one person, the four "withouts" (confusion, change, division, separation) as guard rails. **L.**
- **Types and antitypes:** pairs linked across the Testaments (Adam/Christ, Passover lamb, bronze serpent). **L** as linked pairs.
- **Old Testament quotations in the New Testament:** arcs or a matrix. **M.**
- **Views comparison tables:** baptism, the Lord's Supper (transubstantiation, sacramental union, spiritual presence, memorial), church government, and the "five views" format. **L,** and among the most useful honest-differences tools.

---

## 4. Data and interactive visualizations of Scripture

### 4.1 Social networks of biblical people
- Academic work: Massey (2016) on the network of the Pentateuch around Moses; co-occurrence networks of the Gospels and Acts (arXiv 2012.04753); Grandjean's SBL work on the Gospels' relational structure; de Vree's Hebrew co-occurrence networks. Popular versions: Harrison's people-and-places network and Theographic's graph.
- **Works when:** scoped to one book or story (the people of Acts 13-28; David's court; Jesus' circle) with edges by relationship type (family, conflict, travel).
- **Fails when:** whole-Bible "hairballs". Verse co-occurrence also links people who merely appear in the same list.
- **Commonness:** 2. **Build:** M (precomputed static layout from a force simulation, exported to SVG; avoid live physics).

### 4.2 Word frequency and distribution
- Strip plots or "barcode" charts of where a word occurs across the canon (for example *hesed*, "covenant", "kingdom of God" vs "kingdom of heaven", "love" in John's writings), word clouds per book, and lemma counts from Hebrew and Greek (STEPBible data, open).
- **Works when:** the plot uses original-language lemmas and shows distribution, not just counts. A single book-by-book bar is plain and effective.
- **Fails when:** English word clouds (translation choices drive the counts; clouds are imprecise).
- **Commonness:** 2. **Build:** L-M (a barcode strip over 66 book segments is easy; the data needs a lemma-tagged text).

### 4.3 Cross-reference arcs: see 2.5. Filtered, per-article arcs are the strongest web form.

### 4.4 Reading heatmaps and plans
- Calendar heatmaps of reading progress (YouVersion-style streaks), heatmaps of which chapters are most read or cited (from OpenBible topic votes or citation counts), and reading-plan grids (canonical, chronological, M'Cheyne).
- **Encyclopedia use:** limited. A "where this subject appears" heatmap across books and chapters is the useful variant: a 66-column, chapter-cell grid for an article topic.
- **Commonness:** 2. **Build:** L-M.

### 4.5 Contemporaries and lifespan bars
- viz.bible's "Who was alive in Jesus' day", lifespans of the patriarchs (Genesis 5 and 11 showing that Noah's and Abraham's lives overlap on the Masoretic numbers), and prophets set against kings. Gantt-style bars are intuitive.
- **Caution:** state the textual basis (Masoretic vs Septuagint ages change the overlaps a great deal).
- **Commonness:** 3. **Build:** L.

---

## 5. Cross-cutting design lessons

1. **One question per diagram.** The best charts (Carta's single-event maps, the Shield, the millennial comparison) answer one question. Larkin-style "everything on one sheet" charts impress but teach poorly on a screen.
2. **Show uncertainty visibly.** Use ranged bars, "c.", hollow markers for uncertain sites, and a note naming the chronology system (Thiele, early or late Exodus). False precision is the most common failure in popular charts.
3. **Show options in parallel, not as footnotes.** Parallel columns or timelines (Walton/House charts, millennial views) treat views fairly. A toggle ("show late Exodus date") works well on the web.
4. **Tie every element to a verse.** Labels that link to passages turn a picture into a study tool.
5. **Plan views over realistic 3D.** They are honest about what the text says and much cheaper to build.
6. **Tables are diagrams too.** Many of the most-used "charts" (weights, Herods, covenants, views comparisons) are well-designed tables.
7. **Accessibility:** SVG with `<title>` and `<desc>`, a table or text fallback for every chart, colour plus pattern or label (do not rely on red/green "good/evil king" colours alone), and print-friendly layouts.
8. **Open data available:** Theographic (CC BY-SA), OpenBible geocoding (CC BY), OpenBible cross-references, STEPBible lexical and name data (CC BY). Public-domain sources: Larkin (1918/1920), Scofield 1917 notes, Peter of Poitiers. Modern study-Bible, Rose, Carta and BibleProject art is copyrighted: redraw ideas from data, never trace images.

---

## 6. Top 15 visualization types for a Bible encyclopedia (ranked)

Ranked by teaching impact per unit of build effort, weighted by how often readers expect them. Impact: 5 = transforms understanding of the subject.

| # | Type | Commonness (1-5) | Teaching impact (1-5) | Build effort | Notes on honesty |
|---|------|:---:|:---:|:---:|---|
| 1 | **Kings of Israel and Judah with prophets** (two-lane chart) | 5 | 5 | M | Name the chronology (Thiele); range bars for uncertain reigns |
| 2 | **Genealogies** (Adam to Christ, patriarchs, David's line), collapsible | 5 | 5 | M | Matthew vs Luke views; gaps in Genesis 5/11 |
| 3 | **Tabernacle and temple plans** (plan view, clickable furniture) | 5 | 5 | L-M | Plan view only; cubit note |
| 4 | **Passion week day by day** with Jerusalem inset | 5 | 5 | L-M | Friday default; Wednesday/Thursday noted |
| 5 | **Views comparison grids** (millennium, baptism, Lord's Supper, ordo salutis, covenants) | 4 | 5 | L | Parallel columns give equal weight |
| 6 | **Event maps per article** (single-event routes on the existing map) | 5 | 5 | M | Grade site certainty (OpenBible confidence) |
| 7 | **Feasts calendar wheel** with New Testament fulfilment | 5 | 4 | L | Mark disputed typology of the autumn feasts |
| 8 | **Weights, measures and money** in days' wages | 5 | 4 | L | "c." values; period varies |
| 9 | **Gospel harmony / life of Christ** matrix and timeline | 5 | 4 | M | Ministry length; AD 30/33 |
| 10 | **Paul's letters within Acts** timeline strip | 5 | 4 | L | Galatians early/late; Pastorals authorship |
| 11 | **Book structure band** (sections proportional to chapters, plus chiasm indent where apt) | 4 | 4 | L | "Proposed structure (source)"; highlight key words |
| 12 | **Herod family tree** with New Testament tags | 4 | 4 | L-M | Low controversy |
| 13 | **Bible timeline with uncertainty bands** (extend the existing page) | 5 | 4 | M | Exodus toggle; no age-of-earth axis |
| 14 | **Shield of the Trinity and Chalcedon guard-rails** | 4 | 4 | L | Note why popular analogies fail |
| 15 | **Filtered cross-reference arcs / quotation links** (for example, Isaiah in the New Testament) | 3 | 4 | M | Note that cross-references are editorial |

Honourable mentions: canon comparison shelves (Protestant, Catholic, Orthodox, Ethiopian; L), church-history stream with councils (M-H), Jerusalem by period overlays (M), contemporaries lifespan bars (L), word-distribution barcodes from Hebrew and Greek lemmas (L-M), and per-book people networks (M).

Suggested build order: start with the L items that reuse one component. A **horizontal lane timeline component** serves items 1, 4, 9, 10, 13 and the lifespan bars. A **tree component** serves items 2 and 12 and the church tree. A **parallel-columns comparison component** serves item 5 and the canon chart. Three reusable components cover about two-thirds of the list.

---

## Sources consulted

- Crossway, ESV Study Bible product pages (charts and maps counts): https://www.crossway.org/bibles/esv-study-bible-none-hconly/
- Chris Harrison, Bible Cross-References visualization: https://www.chrisharrison.net/index.php/Visualizations/BibleViz ; Christianity Today, "Reference Rainbow" (2008): https://www.christianitytoday.com/2008/11/reference-rainbow/
- viz.bible (Robert Rouse): https://viz.bible/about ; https://viz.bible/interactive-bible-genealogies-gallery/ ; https://viz.bible/who-was-alive-in-jesus-day-gallery/ ; data: https://viz.bible/bible-data/
- OpenBible.info geocoding: https://www.openbible.info/geo ; data: https://github.com/openbibleinfo/Bible-Geocoding-Data
- Rose Book of Bible Charts (Tyndale/Rose listing): https://www.tyndale.com/p/rose-book-of-bible-charts-maps-and-time-lines/9781596360228/
- BibleProject poster collection: https://bibleproject.com/products/poster-book-collection
- Clarence Larkin: https://en.wikipedia.org/wiki/Clarence_Larkin ; Yale MAVCOR on "Rightly Dividing the Word of Truth": https://mavcor.yale.edu/node/453 ; Christian History, "Enraptured with Order": https://christianhistoryinstitute.org/magazine/article/enraptured-with-order
- Thiele chronology: https://en.wikipedia.org/wiki/The_Mysterious_Numbers_of_the_Hebrew_Kings ; McFall, AUSS 1992: https://www.andrews.edu/library/car/cardigital/Periodicals/AUSS/1992-1/1992-1-03.pdf
- Shield of the Trinity: https://en.wikipedia.org/wiki/Shield_of_the_Trinity
- Navigators, Bridge to Life: https://www.navigators.org/resource/the-bridge-to-life/
- Network analysis: Massey 2016, https://appliednetsci.springeropen.com/articles/10.1007/s41109-016-0012-1 ; Gospels/Acts names, https://arxiv.org/pdf/2012.04753
- STEPBible data: https://github.com/STEPBible/STEPBible-Data

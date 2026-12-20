# Biblepedia diagrams: inventory and ranked candidates

Read-only survey of `kbs-subjects`, 2026-12-20. 4,618 article files. Every article id below is in backticks and was checked against `data/biblepedia/articles/<id>.json` (see "Id check" at the end). Ids that are only redirect stubs (for example `pentecost` goes to `feast#pentecost`, `burnt-offering` goes to `offering#burnt-offering`) are not used as targets. The parent article is named instead.

Ratings: **Impact** H/M/L, a mix of how central the subject is (indeg, the inbound mention count in `data/biblepedia/links.json`), how much a picture explains that prose and tables cannot, and how thin the article is now. **Effort** S (under a day: small hand-made JSON and a simple SVG), M (1 to 3 days), L (a new renderer or a lot of data entry).

## 1. Visual tools the site already has

- **Article page** (`assets/js/biblepedia.js`, `_populateArticleBody`). It shows the `intro` HTML (the synthesis, which may contain plain `<table>`s: 134 articles have one), then a region hero map (category `regions` only), then `_linkTablesHtml` (curated `link_tables` JSON: title, columns, rows with `id` links; 60 articles have them), then facet sections from umbrellas, then the Easton/Smith/ISBE source sections. The side panels are a Location mini-map (Leaflet, from `data/maps/place-coords.json`, place articles only), Region-of and Member-of backlinks (`data/biblepedia/groups.json`: 16 groups such as apostles, kings-of-judah, kings-of-israel, judges, twelve-tribes, herodian-dynasty, patriarchs), motifs, Connections (link graph) and the Library panel.
- **No diagram renderer at all.** No article holds an SVG, and nothing in `assets/js` draws a family tree, genealogy or chart. The only SVG drawing code is `assets/js/lesson-pictures.js` (small scenes for the language lessons) and the category icons. A family tree or chart therefore needs a new small renderer. A good shape for it is one optional `diagram` field in the article JSON, drawn by biblepedia.js after the intro (the same place as the region map), with types such as `tree`, `lanes` and `plan`. Plans (tabernacle, temple, camp) can instead be static SVG files under `assets/`.
- **Maps** (`/maps/`, `assets/js/maps.js` + `base-map.js`): 18 maps by `#id` (jerusalem, ancient-near-east, patriarchal-journeys, exodus, conquest, twelve-tribes, judges, david-kingdom, solomon-kingdom, divided-kingdom, invasions, return-exile, intertestamental, holy-land, paul-journeys, seven-churches, church-history-map, churches-today), plus `?focus=lat,lon,zoom`. Data: `data/maps/places.json` (95), `place-coords.json` (article slug to coordinates, from OpenBible), `regions.json` (polygons for tribes, empires, provinces).
- **Time-lapse map** (`/maps/timelapse/`, `timelapse-map.js`, `data/maps/timelapse.json`): 22 routes with start times (abraham-journey@5, jacob-journey@108, joseph-sold@162, exodus-route@321, conquest-south@341, conquest-north@356, deborah-campaign@428, ruth-journey@465, assyrian-march@660, jonah-sea@667, babylon-march@731, jeremiah-egypt@745, return-exile@767, alexander-march@862, peter/john-apostle-journeys@1046, philip-journey@1047, paul-journey1@1049, paul-journey2@1053, paul-journey3@1055, paul-rome@1063), 32 figures, 12 tribe polygons, 16 empires, 88 events. Deep link `#t=<0-1080>`.
- **Timeline** (`/timeline/`, `timeline.js`, `data/timeline/events.json` + `detail.json`): 10 eras, 103 events, each with a `dating` note where Christians differ (the creation era already explains Ussher and the alternatives). Deep link `?era=<id>&event=<id>`. Church history (`/church-history/`, `church-events.json`): 68 events, including nicaea-i, constantinople-i, council-of-ephesus, chalcedon and canon-completed.
- **Other reusable data:** `data/study/journeys.json` (Paul's four journeys as coordinate paths), `data/study/era-powers.json`, the `/topics/covenants/` page, `synoptic.js` (parallel passages in the reader). There is **no genealogy dataset**: family trees must be hand-entered from the Bible text (small, at 10 to 60 people each).

Cheap reuse: the kings tables in `judah-kingdom-of` (reign lengths and verdicts), `judges-book-of` (oppression and rest years), `antediluvians` (ages), `herod` (rulers, territories, dates), `maccabees` (leaders, dates), `calendar` (months and feasts), `temple-herods` (courts and who could enter), `tabernacle` (furnishings), `christology` (councils) and `weights-and-measures` already hold most of the numbers their diagrams need.

## 2. Top 15 in detail

### 1. Kings and prophets of Israel and Judah: three-lane chronology
- **Articles:** `kings-of-judah`, `kings-of-israel`, `judah-kingdom-of`, `israel-kingdom-of`, mirrored on each king (`rehoboam`, `jeroboam`, `ahab`, `hezekiah`, `josiah`, `manasseh`, `ahaz`, `zedekiah` ...) with the current king highlighted. Hub indeg is low, but the kings are heavily linked (`solomon` 244, `hezekiah` 71, `manasseh` 96).
- **Type:** swimlane chronology. Lanes: Judah | prophets | Israel | foreign powers (Aram, Assyria, Babylon, Egypt). Bars are coloured by the Kings verdict (did right / did evil), Israel's dynasties are bracketed, co-regencies are hatched, and the falls of Samaria (722) and Jerusalem (586) are marked.
- **Shows:** what no table can: who reigned alongside whom, which prophet spoke to which king (Elijah and Ahab, Isaiah and Hezekiah, Jeremiah and Josiah to Zedekiah), and Israel's short, violent dynasties against David's single line.
- **Data:** reign lengths and verdicts are already in the `judah-kingdom-of` table. Israel's kings and the prophet links come from Kings, Chronicles and the prophets' opening verses. The absolute years need entering (about 40 rows).
- **Christians differ:** on the dates, not the order. Label the years "about" and name the scheme used (Thiele's, used in most evangelical reference works), and add a one-line note that other schemes move early reigns by 10 to 20 years. The overlaps in Thiele are co-regencies, shown hatched.
- **Overlap:** **fills N's gap "kings and prophets".** Link to `/maps/#divided-kingdom` and `/timeline/?era=monarchy&event=kingdom-divides`. Lane data could go into `data/timeline/` so the timeline can use it too.
- **Impact H · Effort L** (new lanes renderer plus about 60 data rows; that renderer then serves items 2, 3, 7 and 15).

### 2. Passion Week: day-by-day strip with a Jerusalem inset
- **Articles:** `passion`, `crucifixion`, `trial-of-jesus`, `jesus-christ` (`jesus-christ` has 12 sections but no chronology of the life). Places: `gethsemane`, `golgotha`, `olives-mount-of`.
- **Type:** eight columns (Palm Sunday to Resurrection Sunday) with the events of each day from all four Gospels and refs. Below them, a schematic Jerusalem inset tracing Thursday night: upper room, Gethsemane, Annas and Caiaphas, Pilate, Herod, Pilate, Golgotha, tomb.
- **Data:** the Gospel text. Coordinates for Gethsemane, Golgotha and Bethany are already in `place-coords.json`. The six trials could reuse the `trial-of-jesus` prose.
- **Christians differ:** on the day of the crucifixion (Friday is the majority view; some argue Thursday or Wednesday from "three days and three nights") and on whether the Last Supper was the Passover meal (Synoptics against John's timing). Draw Friday and mark the alternatives in a footnote band. The traditional sites (Holy Sepulchre or Garden Tomb) get "traditional site" labels.
- **Overlap:** **fills N's gap "Passion week"** (no map). Link to `/timeline/?era=gospels&event=triumphal-entry`, `...&event=last-supper`, `...&event=crucifixion`, `...&event=resurrection`, and to `/maps/#jerusalem` for the city. If N later builds a Passion map, the inset should link to it rather than redraw it.
- **Impact H · Effort M.**

### 3. Patriarchal family tree: Terah to the twelve sons
- **Articles:** `abraham` (indeg 204), `isaac` (77), `jacob` (173), `patriarchs`, `twelve-tribes-of-israel`, plus `ishmael`, `esau`, `laban`, `leah`, `rachel`, `joseph`, `benjamin`, `ephraim`, `terah`. One shared tree, with the current person highlighted on each page.
- **Type:** family tree with marriage links and the mothers shown: Terah's three sons (Lot under Haran); Abraham with Sarah, Hagar and Keturah; Isaac and Rebekah's twins; Jacob's four wives with their twelve sons and Dinah; Joseph's two sons. Cousin marriages (Rebekah, Leah and Rachel are Nahor's line) are drawn as cross links, which is the thing prose explains worst.
- **Data:** Genesis 11 to 50. `jacob` already has a Mother/Children table and `abraham` a stages table. About 35 nodes.
- **Christians differ:** no.
- **Overlap:** the journeys are already on `/maps/#patriarchal-journeys` and `/maps/timelapse/#t=5` (abraham-journey) and `#t=108` (jacob-journey). Link to them, do not redraw the route.
- **Impact H · Effort M** (the tree renderer; it then makes items 4, 5, 9 and 12 cheap).

### 4. The Herods: family tree plus who ruled what
- **Articles:** `herod` (indeg 74, table of rulers and dates), `herodian-dynasty` (group hub), `herod-the-great`, `herod-archelaus` and `archelaus` (a duplicate pair), `herod-antipas`, `herod-philip-i`, `herod-philip-ii`, `herod-agrippa-i`, `herod-arippa-ii` (sic, the id is misspelt), `herodias`, `salome`, `bernice`, `drusilla`, `aristobulus`, `procurator`.
- **Type:** family tree (Herod's wives Doris, Mariamne I, Mariamne II, Malthace and Cleopatra of Jerusalem, and their sons). The NT figures are badged with their verses, and Herodias marrying her uncles is drawn as cross links. Beside it, a territory strip from 37 BC to AD 100 with lanes for Judea, Galilee and Perea, and the tetrarchy of Philip, showing Herodian rulers and Roman prefects or procurators (from the `procurator` table).
- **Data:** the NT, plus Josephus for dates. The `herod` and `procurator` tables give most of the strip.
- **Christians differ:** not doctrinally. Historians differ on whether "Philip" the husband of Herodias (Mark 6:17) is the same man as Herod II. Note it on that node.
- **Overlap:** none. Link to the regions (`judea`, `galilee`, `perea`) and to `/maps/#holy-land`.
- **Impact H · Effort M.** The six short Herod articles (500 to 900 characters) gain most.

### 5. Genealogy of Jesus: Matthew and Luke side by side
- **Articles:** `genealogy-of-jesus-christ` (it has a 7-row comparison table), `genealogy` (indeg 190), with links from `jesus-christ`, `david`, `ruth`, `tamar`, `boaz`, `perez`, `jesse`, `obed`.
- **Type:** two converging lines. Matthew runs down from Abraham; Luke runs up from Jesus to Adam. The two lines share Abraham to David, split at Solomon and Nathan, touch again at Shealtiel and Zerubbabel, and split again to Joseph. Matthew's three groups of fourteen are bracketed, the four women are marked, and the kings Matthew leaves out (Ahaziah, Joash, Amaziah) are shown dashed.
- **Data:** Matthew 1, Luke 3, 1 Chronicles 3.
- **Christians differ:** on why the lines differ. The views are Luke giving Mary's line, Joseph's legal and natural fathers through levirate marriage (Africanus), and others. Label the Luke column "Luke 3 (many hold: Mary's line; others: Joseph's legal line)". Do not settle it.
- **Overlap:** none.
- **Impact H · Effort M** (about 80 names, in two simple columns).

### 6. Tabernacle floor plan
- **Articles:** `tabernacle` (indeg 194, furnishings table), with links to `laver`, `lampstand`, `shewbread`, `altar` (117), `holy-of-holies`, `veil`, `ark`. `day-of-atonement` (item 7) reuses it.
- **Type:** to-scale floor plan in cubits: court 100x50, tent 30x10, Holy Place and Most Holy Place. Each furnishing is clickable to its article, and a movement arrow runs east to west (altar, laver, holy place, veil, ark), the order of approach.
- **Data:** Exodus 25 to 27 and 36 to 40. The furnishings table is already in the article.
- **Christians differ:** only on small reconstruction details (how the boards were arranged, the colours). Note "plan after Exodus 26 and 27".
- **Overlap:** none.
- **Impact H · Effort M** (static SVG with hotspots).

### 7. Camp of Israel (Numbers 2 and 3)
- **Articles:** `camp`, `encamp`, `numbering-of-the-people`, `twelve-tribes-of-israel`, `levites` (indeg 242), `kohath`, `gershon`, `merari`.
- **Type:** square plan with the tabernacle at the centre. The inner ring holds the Levite clans (Gershon west, Kohath south, Merari north, Moses and Aaron with the priests east). The outer ring holds four three-tribe camps under their standards, Judah, Reuben, Ephraim and Dan, with the census figures. The order of march can be shown as a second state.
- **Data:** Numbers 1 to 3 and 10.
- **Christians differ:** a little on the size of the census figures (some read *eleph* as "clan" or "unit"). Footnote it. The layout itself is not disputed.
- **Overlap:** the tribes' later land is on `/maps/#twelve-tribes`. Link to it.
- **Impact M-H · Effort S.**

### 8. Covenants: chain and signs
- **Articles:** `covenant` (indeg 582), `covenant-in-the-old-testament` (table: covenant, made with, promise, sign), `new-covenant`, `covenant-in-the-new-testament`, `works-covenant-of`.
- **Type:** horizontal chain: Noahic (rainbow), Abrahamic (circumcision), Mosaic (Sabbath, blood), Davidic (throne), New (cup and Spirit). Arrows show what each promise carries forward to Christ, with the Bible refs.
- **Data:** the table in `covenant-in-the-old-testament`. The long `/topics/covenants/` page can be linked.
- **Christians differ:** yes, on the framework. Draw the five covenants all agree on as the main row. Add a labelled overlay row showing that covenant theology also names a covenant of works (Adam) and of grace over the whole, and that dispensational and new-covenant theology read the Mosaic-to-New relation differently. Every view gets its own label, and none is shown as the plain truth.
- **Overlap:** the timeline has the events (`?era=creation&event=rainbow-covenant`, `?era=patriarchs&event=abrahamic-covenant`, `?era=exodus&event=sinai-covenant`, `?era=monarchy&event=davidic-covenant`). Link each node to them.
- **Impact H · Effort S.**

### 9. House of Omri and the two Jehorams
- **Articles:** `omri`, `ahab` (57), `jezebel`, `athaliah`, `jehoram`, `joram`, `ahaziah`, `jehu`, with `elijah` and `elisha` as context.
- **Type:** family tree across two kingdoms. Omri, then Ahab and Jezebel, then Ahaziah and Joram (Israel) and Athaliah, who married Jehoram of Judah, then Ahaziah of Judah, then Joash, saved by Jehosheba. Jehu's purge is marked with crosses. Two kings named Jehoram/Joram and two named Ahaziah rule at once, and the tree untangles them.
- **Data:** 1 Kings 16 to 2 Kings 11.
- **Christians differ:** on a textual point only. Athaliah is called "daughter of Ahab" (2 Kings 8:18) and "daughter of Omri" (8:26, usually read as granddaughter). Show the Ahab link with that note.
- **Overlap:** none (the kings lanes of item 1 can link here).
- **Impact M-H · Effort S** (once the tree renderer exists).

### 10. Feasts and months: the year wheel
- **Articles:** `feast` (link table of 8 feasts, 12,911 characters), `calendar` (months table with feasts), `month`, `nisan`, `abib`, `day-of-atonement`, `tabernacles-feast-of`, `new-year`, `jubilee`, `sabbatical-year`, `fast`.
- **Type:** circular calendar. Inner ring: the Hebrew months (sacred year from Nisan, with Tishri marked as the civil new year). Middle ring: the feasts in their days. Outer ring: the agricultural season (barley, wheat, grapes and olives, early and late rains) and the approximate Gregorian months.
- **Data:** the `calendar` and `feast` tables. Leviticus 23, Numbers 28 and 29, Deuteronomy 16.
- **Christians differ:** on prophetic fulfilment. Many see the spring feasts fulfilled at the cross, the resurrection and Pentecost, and some read the autumn feasts as future. Keep fulfilment to a toggled layer with refs, and say that it is interpretation.
- **Overlap:** none.
- **Impact M-H · Effort M.**

### 11. Seventy weeks of Daniel 9: the views as parallel bars
- **Articles:** `seventy-weeks` (2,675 characters, no table), `daniel-book-of`, `daniel` (171).
- **Type:** a bar divided 7 + 62 + 1 weeks, repeated in parallel lanes, one per view: messianic and continuous (from Artaxerxes' decree, 457 or 444 BC, to Christ), dispensational (a gap before the 70th week), and the view that ends the weeks with Antiochus IV. Each lane names who holds it.
- **Data:** Daniel 9:24-27 and the article text.
- **Christians differ:** strongly, and the diagram is itself the honest presentation. Order the lanes historically, not by preference. Where the page draws the traditional messianic reading, mark it as the main historic Christian reading.
- **Overlap:** none.
- **Impact M · Effort S.**

### 12. Levi, the priests and the high priests
- **Articles:** `levites` (242, table of clans' duties), `levi`, `kohath`, `gershon`, `merari`, `aaron`, `eleazar`, `ithamar`, `phinehas`, `zadok`, `abiathar`, `eli`, `priest` (246), `high-priest` (167), `courses`.
- **Type:** family tree. Levi's three sons, then Amram, then Aaron, Moses and Miriam, then Aaron's four sons, with Nadab and Abihu struck out. The Eleazar line runs to Zadok and the Ithamar line through Eli to Abiathar, with Solomon's removal of Abiathar marked (1 Kings 2:27). Colour shows the roles: priest, high priest, Levite.
- **Data:** Exodus 6, Numbers 3, 1 Chronicles 6 and 24.
- **Christians differ:** no. Eli's descent from Ithamar is inferred (1 Chronicles 24:3 and the Ahimelech link), so draw that edge dashed and labelled "inferred".
- **Overlap:** none.
- **Impact M-H · Effort S-M.**

### 13. The Twelve Apostles: the four lists aligned
- **Articles:** `apostles` (indeg 165, group hub with link table), `matthias`, `judas`, `simon`, `thaddaeus` (all in the group).
- **Type:** aligned comparison of Matthew 10, Mark 3, Luke 6 and Acts 1. Three groups of four, each list headed by the same name (Peter, Philip, James son of Alphaeus). Links show where names differ (Thaddaeus or Lebbaeus against Judas son of James), Judas Iscariot is last and missing in Acts, and Matthias is added.
- **Data:** the four Bible lists.
- **Christians differ:** a little. Identifying Thaddaeus with Judas son of James, and Bartholomew with Nathanael, is traditional but not stated in Scripture. Show those links dashed and labelled "traditionally identified".
- **Overlap:** none.
- **Impact M-H · Effort S.**

### 14. Judges: the cycle and the years
- **Articles:** `judges` (indeg 356, group hub), `judges-book-of` (table: judge, enemy, years of oppression, years of rest), `othniel`, `ehud`, `deborah`, `gideon`, `jephthah`, `samson`.
- **Type:** cycle diagram (sin, oppression, cry, deliverer, rest, then back to sin) next to a bar chart of oppression against rest years for each judge. The rest years shrink and Samson brings no rest at all, so the downward spiral can be seen.
- **Data:** the `judges-book-of` table.
- **Christians differ:** on the absolute dates. The judges probably overlapped, and the sum of the years is set against the 480 years of 1 Kings 6:1. Chart the sequence and lengths without a year axis, and footnote the overlap.
- **Overlap:** the places are on `/maps/#judges`, and Deborah's campaign is at `/maps/timelapse/#t=428`. Link to both.
- **Impact M-H · Effort S.**

### 15. Acts and Paul's letters: the gospel's spread, with the letters in place
- **Articles:** `acts-of-the-apostles`, `paul` (indeg 679, journeys table), plus the letters (`romans-epistle-to-the`, `galatians-epistle-to`, `corinthians-first-epistle-to-the`, `thessalonians-first-epistle-to-the`, `pastoral-epistles`).
- **Type:** two linked pieces. (a) An Acts 1:8 diagram of widening rings, Jerusalem (Acts 1-7), Judea and Samaria (8-12), the ends of the earth (13-28), with the key turning points. (b) A lanes chronology, with Paul's journeys as bars and each letter as a dot at its place and time of writing, prison letters included.
- **Data:** Acts, and the letters' own notes on place. Journey dates are already in `journeys.json` and the `paul` table.
- **Christians differ:** on dating. Galatians may come before or after the Jerusalem council (the South and North Galatian views), the prison letters may come from Rome or from Ephesus or Caesarea, and some doubt that Paul wrote the pastoral letters. Show the date ranges and put a "?" badge on the disputed placements. The site's historic stance (Pauline authorship) should still be visible.
- **Overlap:** the routes already exist at `/maps/#paul-journeys` and `/maps/timelapse/#t=1049`, `#t=1053`, `#t=1055` and `#t=1063` (paul-rome), with Peter and Philip at `#t=1046` and `#t=1047`. Link to them and do not draw a route. The Acts rings piece **fills N's gap "Acts beyond paul-journeys"** as a structure diagram. If a map is wanted, ask N for it (N offers `?route=`). Timeline: `/timeline/?era=church&event=pentecost` through `...&event=paul-rome`.
- **Impact H · Effort M.**

## 3. All candidates, grouped by diagram type

`#` is the rank (1 to 15 above). Impact and effort as defined at the top.

### Family trees (one tree renderer serves all of them)
| # | Articles | Shows | Data | Differ? | Impact | Effort |
|---|---|---|---|---|---|---|
| 3 | `abraham` `isaac` `jacob` `patriarchs` | Terah to the twelve sons and their mothers | Genesis | No | H | M |
| 4 | `herod` `herodian-dynasty` | Herod's wives, sons, the NT Herods; territory strip | NT, Josephus, `herod` table | Philip identity (historical) | H | M |
| 5 | `genealogy-of-jesus-christ` `genealogy` | Matthew and Luke lines, their meeting points | Matt 1, Luke 3 | Why they differ | H | M |
| 9 | `omri` `ahab` `athaliah` `jehoram` | House of Omri across both kingdoms | 1 Kgs 16 to 2 Kgs 11 | "daughter" of Ahab or Omri | M-H | S |
| 12 | `levites` `aaron` `zadok` `high-priest` | Levi's clans, Aaron's line, Zadok and Abiathar | Ex 6, 1 Chr 6, 24 | Eli edge inferred | M-H | S-M |
| 16 | `david` `jesse` `solomon` | Jesse's sons, David's wives and sons (table exists), the line to Zerubbabel; Saul linked through Michal and Jonathan | 1 Chr 2-3, 2 Sam 3, 5 | No | H | M |
| 17 | `saul` `jonathan` `mephibosheth` `abner` | House of Saul (Kish to Mica; Rizpah's sons) | 1 Sam 14:49-51, 1 Chr 8:33-40 | No | M | S |
| 18 | `maccabees` `mattathias` `judas-maccabaeus` `aristobulus` | Hasmoneans: Mattathias's five sons to Mariamne, who joins the Herod tree | 1-2 Macc, Josephus, `maccabees` table | 1-2 Macc are canonical for Catholic and Orthodox, not for Protestants (say so, as `maccabees-books-of` does) | M | S |
| 19 | `table-of-nations` `sons-of-noah` `noah` `shem` `ham` `japheth` | Genesis 10's seventy nations as a radial tree; optional links to place pins | Gen 10, `table-of-nations` table | The identifications are tentative: label them "usually linked with" | M-H | M |
| 20 | `ruth` `boaz` `tamar` `perez` `obed` | Perez to David (Ruth 4:18-22); the women in Matthew's line | Ruth 4, Gen 38 | No | M | S (part of 16/5) |
| 21 | `twelve-tribes-of-israel` `tribe` | The tribes grouped by mother; Joseph splits in two, Levi has no land; matrix of the lists (Gen 49, Num 2, Deut 33, Ezek 48, Rev 7 without Dan) | The Bible lists | Why Dan is missing in Rev 7 (several views; note it) | M-H | S |

### Lifespans and chronologies (one lanes renderer serves all of them)
| # | Articles | Shows | Data | Differ? | Impact | Effort |
|---|---|---|---|---|---|---|
| 1 | `kings-of-judah` `kings-of-israel` `judah-kingdom-of` `israel-kingdom-of` | Judah, prophets, Israel and the powers in lanes | `judah-kingdom-of` table, Kings, Chronicles | Absolute dates (Thiele and others) | H | L |
| 2 | `passion` `crucifixion` `trial-of-jesus` | Day-by-day Passion Week with a Jerusalem inset | The four Gospels | Day of the crucifixion; the Passover question | H | M |
| 15 | `acts-of-the-apostles` `paul` | Acts 1:8 rings; letters placed on the journeys | Acts, `journeys.json` | Galatians, prison letters, pastoral letters | H | M |
| 14 | `judges` `judges-book-of` | Cycle plus oppression and rest bars | `judges-book-of` table | Overlap and dates | M-H | S |
| 22 | `jesus-christ` `gospels` | Life of Christ by phases (early Judean, Galilean, later Judean and Perean, Passion), with John's three Passovers marking the years | The Gospels, timeline gospels era | One-year or three-year ministry; harmonies differ | H | M |
| 23 | `antediluvians` `adam` `methuselah` `enoch` | Overlapping lifespans from Gen 5 and 11 (Adam lived into Lamech's life; Methuselah died in the flood year) | `antediluvians` table | Masoretic, Septuagint and Samaritan numbers differ, and some see gaps: toggle the numbers between texts | M | S |
| 24 | `exile` `captivity` `captivities-of-the-jews` `babylonian-captivity` | Three deportations (605, 597, 586) and three returns (538, 458, 445) as arcs; the seventy-years window | Kings, Jeremiah, Ezra, Nehemiah | How the 70 years are counted (605-536 or 586-516) | M-H | S |
| 25 | `between-the-testaments` `seleucid-empire` | Persian, Greek (Ptolemies and Seleucids alternating), Hasmonean and Roman ages in one bar | `between-the-testaments` table | No | M | S |
| 26 | `ptolemaeus-or-ptolemy` `daniel-book-of` | Daniel 11 ladder: kings of the north and the south | `ptolemaeus-or-ptolemy` table | 11:36-45 read as Antiochus, as Antichrist, or as both | M | M |
| 27 | `christology` `council` `council-of-ephesus` | The seven councils on a line, each with the error it answered and which churches receive it; a spectrum from Arius to Eutyches with Chalcedon at the centre | `christology` table, church-history events | Who receives which council (the Oriental Orthodox and the Church of the East; Protestants the first four): show it as a column | M | S-M |
| 28 | `millennium` `millennium-premillennial-view` `millennium-postmillennial-view` `eschatology` | The millennial views as lanes from the first coming to the new creation | The articles | Yes: the diagram is the comparison, with every view labelled | M | S |
| 29 | `procurator` | Roman governors of Judea together with the Herods (merge into 4) | `procurator` table | No | M | S |

### Plans and structures (static SVG with hotspots)
| # | Articles | Shows | Data | Differ? | Impact | Effort |
|---|---|---|---|---|---|---|
| 6 | `tabernacle` | To-scale plan, furnishings, the way of approach | Exodus 25-27 | Small details | H | M |
| 7 | `camp` `encamp` `numbering-of-the-people` | Tribes and Levites around the tabernacle | Numbers 2-3 | The *eleph* numbers | M-H | S |
| 30 | `temple` `temple-solomons` `jachin-and-boaz` | Plan and elevation of Solomon's temple (porch, holy place, inner sanctuary, side rooms, the sea and lavers) | 1 Kgs 6-7, 2 Chr 3-4 | Reconstruction details | H (`temple` indeg 598) | M |
| 31 | `temple-herods` `temple-the-second` | Courts as rings of access (Gentiles, the soreg, Women, Israel, Priests), from the article's table | `temple-herods` table, Josephus, Mishnah Middot | The reconstructions differ: say whose plan it follows | M-H | M |
| 32 | `vestments` `ephod` `breastplate` | The high priest's garments, labelled; the 4x3 breastplate grid | Exodus 28 | Which modern stones match the Hebrew names, and the order of the tribes: label them uncertain | M | M |
| 33 | `day-of-atonement` | The Lev 16 sequence traced on the tabernacle plan (reuses 6); the two goats (`azazel` has a table) | Leviticus 16 | Meaning of Azazel | M | S after 6 |
| 34 | `gate` `nehemiah` | Nehemiah 3's gates and builders round the wall (the `gate` table) | Nehemiah 3, 12 | Where some gates stood: say "approximate" | M | S-M |
| 35 | `jerusalem` | The city growing over time (Jebusite, Solomon, Hezekiah, Nehemiah, Herod) | Bible, archaeology | Wall lines | H | **check `/maps/#jerusalem` first** (N's) |

### Concept diagrams (cycle, structure, comparison)
| # | Articles | Shows | Data | Differ? | Impact | Effort |
|---|---|---|---|---|---|---|
| 8 | `covenant` `covenant-in-the-old-testament` `new-covenant` | The covenant chain with its signs | Table in the article | Covenant theology and dispensational | H | S |
| 10 | `feast` `calendar` `month` | The year wheel | `calendar` and `feast` tables | Fulfilment readings | M-H | M |
| 11 | `seventy-weeks` | 7+62+1 with views as lanes | Daniel 9 | Strongly | M | S |
| 36 | `trinity` | The Shield of the Trinity (Scutum Fidei, used since the Middle Ages) | Athanasian Creed (`athanasian;-creed`) | No among historic Christians (an optional note on the filioque) | M-H | S |
| 37 | `offering` `sacrifices` | Five offerings as a matrix: voluntary or required; burned whole or shared; who eats (altar, priest, worshipper) | `offering` link table, Lev 1-7 | No | M | S |
| 38 | `plagues-of-egypt` `plagues-the-ten` | The 3x3+1 pattern (warnings, the magicians, Goshen spared) | The tables | The gods-of-Egypt pairing: label it as a proposal. These two articles nearly duplicate each other: flag for merging | M | S |
| 39 | `daniel-book-of` `image` `beast` | Daniel 2's statue beside Daniel 7's beasts | Daniel 2, 7 | The four kingdoms read as Babylon, Medo-Persia, Greece, Rome (traditional) or with Media and Persia separate (critical) | M | M |
| 40 | `kingdom-of-god` | Overlapping ages, "already and not yet", between the two comings | The article | The framing is widely held; label the millennial views (link 28) | M | S |
| 41 | `salvation` `justification` `sanctification` `election` `predestination` | Order of salvation in lanes: Reformed, Lutheran, Wesleyan-Arminian, Catholic, Orthodox | The articles, the confessions | Yes: each lane labelled with its own confession's words | M-H | M |
| 42 | `canon-of-the-old-testament` `canon-of-the-new-testament` `old-testament` | Canon grid: Hebrew 24, Protestant 39, Catholic 46, Orthodox; NT stages (Muratorian, Athanasius 367, Carthage 397) | `old-testament` table, church history `canon-completed` | Yes: the grid shows it | M-H | M |
| 43 | `ten-commandments` | Two tablets with both numberings (the table already exists) | Ex 20, Deut 5 | Numbering (the table covers it) | M | S |
| 44 | `revelation-of-john` | Seals, trumpets and bowls in sequence or recapitulation (two views); the letters link to `/maps/#seven-churches` | Revelation | Yes | M | M |
| 45 | `pharisees` `sadducees` `essenes` `zealots` `sanhedrin` | Matrix of the Jewish parties (resurrection, angels, oral law, attitude to Rome, the temple) | Acts 23:8, Josephus, `essenes` table | No | M | S |
| 46 | `synoptic-gospels` | Venn of the shared material (triple tradition, double, special M and L, John apart) | Published tallies | The synoptic problem: name the hypotheses neutrally. Link `synoptic.js` and `/compare/` | M | S |

### Comparisons and quantities
| # | Articles | Shows | Data | Differ? | Impact | Effort |
|---|---|---|---|---|---|---|
| 13 | `apostles` | The four lists aligned | The Gospels and Acts | The identifications | M-H | S |
| 47 | `weights-and-measures` `weights` `shekel` `cubit` `money` `talent` `denarius` | Proportional ladders (gerah, bekah, shekel, mina, talent; ephah, omer, hin, bath); a cubit on a human figure; a talent as a labourer's wages (the denarius as a day's pay) | `weights-and-measures` tables, `weights` link table | The modern equivalents vary (the cubit is about 44 to 52 cm): show ranges | M | S |
| 48 | `psalms` | The five books of Psalms with their closing doxologies (table exists) | The article | No | L-M | S |
| 49 | `pentateuch` `new-testament` | The canon as a bookshelf coloured by kind (law, history, poetry, prophets, gospels, letters) | Tables in the articles | No | L-M | S |
| 50 | `courses` | The 24 priestly courses as a ring; the course of Abijah to Zechariah in Luke 1 | 1 Chr 24 | No | L | S |

## 4. Overlap with maps and timeline

N (Bible Study) owns `/maps/`, `/maps/timelapse/`, `/timeline/` and `/church-history/`. The rule is that Biblepedia links to them or reuses their data and never builds a second map or timeline. No candidate above draws a geographic route; where a candidate is map- or timeline-shaped, the table below says which existing view covers it.

| Candidate | Covered by an existing view (deep link) | Gap N listed? | What the article diagram adds |
|---|---|---|---|
| 1 Kings and prophets | `/maps/#divided-kingdom`, `/timeline/?era=monarchy&event=kingdom-divides` (and `elijah`, `isaiah`, `fall-samaria` ...) | **Yes, "kings and prophets"** | Concurrency of the lanes. Store the lane data where the timeline can use it, as one dataset, not two |
| 2 Passion Week | `/timeline/?era=gospels&event=triumphal-entry` ... `&event=resurrection`; `/maps/#jerusalem` for the city | **Yes, "Passion week"** | A day strip. The Jerusalem inset is schematic and should link to N's map, or be dropped if N builds a Passion map |
| 22 Life of Christ | `/maps/#holy-land`, `/timeline/?era=gospels`, `/maps/timelapse/#t=1028` | **Yes, "life of Christ"** | Phases and Passovers, not a map. Any route map is N's |
| 15 Acts and letters | `/maps/#paul-journeys`, `/maps/timelapse/#t=1049` (`#t=1053`, `#t=1055`, `#t=1063`; Peter and John `#t=1046`, Philip `#t=1047`), `/timeline/?era=church&event=pentecost` | **Yes, "Acts beyond paul-journeys"** | Acts 1:8 structure rings and the letters on the time axis. An Acts map is N's; ask for `?route=` |
| 3 Patriarchs tree | `/maps/#patriarchal-journeys`, `/maps/timelapse/#t=5`, `#t=108`, `#t=162` (Joseph sold) | No | The family tree only |
| 14 Judges | `/maps/#judges`, `/maps/timelapse/#t=428`, `/timeline/?era=conquest&event=judges-era` | No | The cycle and years chart |
| 24 Exile and return | `/maps/#invasions`, `/maps/#return-exile`, `/maps/timelapse/#t=731`, `#t=767`, `/timeline/?era=exile` | No | A compact arc chart; could be built from the timeline exile events |
| 25 Between the Testaments | `/maps/#intertestamental`, `/timeline/?era=intertestamental` | No | A one-bar summary; low priority because the timeline nearly covers it |
| 7 Camp, 21 Tribes | `/maps/#twelve-tribes` (land) | No | The camp plan and list matrix: not geographic |
| 35 Jerusalem growth | `/maps/#jerusalem` | No | **Do not build** unless N's map lacks the phases. Ask N |
| 27 Councils | `/church-history/` (nicaea-i, constantinople-i, council-of-ephesus, chalcedon) | No | The error spectrum and reception column. Link the events |
| 8 Covenants | `/timeline/` covenant events (rainbow-covenant, abrahamic-covenant, sinai-covenant, davidic-covenant) | No | The chain. Link each node |
| 44 Revelation | `/maps/#seven-churches` | No | The structure only |
| Exodus and wilderness (`exodus`, `wandering-in-the-wilderness`, `wilderness-of-sinai`) | `/maps/#exodus`, `/maps/timelapse/#t=321`, `/timeline/?era=exodus` | No | **Nothing new.** The route is N's. At most a link card on the article; if a single-route view is wanted, N's `?route=exodus-route`. The route, the Sinai site and the date (early or late exodus) are disputed, which N's map should note |
| `abraham` life stages, `paul` journeys | Maps and timelapse above | No | The tables suffice; add "See on the map" links |

A general suggestion for N, not part of this work: an article-to-map "link card" (one small component showing the deep links above on each article that matches a map id, timelapse route or timeline event) would give most of the map and timeline value with no new drawing at all.

## 5. Notes found on the way
- `herod-arippa-ii` is a misspelt id (Agrippa); `herod-archelaus` and `archelaus` are duplicates; `plagues-of-egypt` (events) and `plagues-the-ten` (concepts) nearly duplicate each other; so do `temple-solomons` and `temple`, `decalogue` and `ten-commandments`, and `millennium` and its view pages. Several umbrella-style articles have indeg 0 because links go to their parents.
- The group hubs `kings-of-judah`, `kings-of-israel` and `herodian-dynasty` have thin link tables (King / Also / In brief) with no years. The chronology data from item 1 would improve them too.
- Build order, if adopted: the tree renderer (3, then 4, 5, 9, 12, 16-21 come cheap), then the lanes renderer (1, 2, 15, 22-29), then the static plans (6, 7, 30-34), then the small one-off concept SVGs.

## Id check
All ids in backticks in sections 2 and 3 exist as `data/biblepedia/articles/<id>.json` (checked by `C:\Users\David Seis\AppData\Local\Temp\claude\s\091401201797\scratchpad\viz\check_ids.py`). Result: 235 backticked tokens, with the only non-article hits being intended ones: `pentecost` and `burnt-offering` (named in the header as redirect examples), `canon-completed` and `fall-samaria` (timeline and church-history event ids, not articles) and the repo name. No candidate points at a redirect stub.

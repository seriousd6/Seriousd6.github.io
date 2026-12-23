# Visualizations on Biblepedia article pages

David, 2026-12-20: "identify articles, concepts, family trees, series of events, etc. that would
qualify to be a good target for an improved visualization, diagram, etc. on the article page. I
want impactful visualizations. Do a survey of the most common Christian visualizations, tools etc
to communicate concepts as a starting ground, and we can build from there."

Supporting files:
- [survey.md](article-visualizations/survey.md): the charts and diagrams that study Bibles, atlases,
  chart books, Bible software and theology teaching use most, why they work, and where they fail.
- [inventory.md](article-visualizations/inventory.md): what the site already draws, and 50 ranked
  Biblepedia candidates. Every article id in it has been checked.

## What we found

- **Study Bibles keep printing the same 13 charts.** They are genealogies; the kings of Israel and
  Judah with the prophets; plans of the tabernacle, temple and Jerusalem; the feasts calendar;
  weights and money; a harmony of the Gospels; Passion week; Paul's letters placed within Acts; the
  Herod family tree; the covenants; the structure of the canon; and an overall timeline. Readers
  expect these.
- **Good charts do two things.** They show at a glance what prose cannot: who reigned at the same
  time, how one generation leads to the next, where things stood. And they are honest where the
  dates or the meaning are uncertain. They fail through false precision ("1446 BC" stated as fact),
  through one school's chart presented as the only view, and through crowded "hairball" networks.
- **Biblepedia draws no diagrams yet.** There are tables (in 134 intros, plus 60 linked tables),
  place mini-maps and the region map. No family-tree or chart renderer exists, and there is no
  genealogy data, so every tree is entered by hand from the Bible text. Each holds about 10 to 80
  people.
- **Much of the data is already here.** The tables in `judah-kingdom-of`, `judges-book-of`,
  `antediluvians`, `herod`, `maccabees`, `calendar`, `tabernacle`, `temple-herods` and
  `weights-and-measures` hold most of the numbers.

## Maps and timeline: link, don't rebuild

N - Bible Study owns `/maps/` (18 maps, `#id`), the time-lapse (`/maps/timelapse/#t=`), `/timeline/`
(`?era=&event=`) and `/church-history/`. Article diagrams link to these views and never draw a
second map or timeline. Where a lane chart needs dates, they are stored once, in a form the
timeline can also use.

- **Already covered; the article only links:** the Exodus and wilderness, the patriarchs' journeys,
  and Paul's journeys.
- **Gaps N listed that an article diagram fills (not a map):** kings and prophets, Passion week,
  life of Christ, and Acts beyond Paul's journeys. Each diagram links to N's map and timeline.
- **Ask N first:** Jerusalem's growth by period (does their Jerusalem map show the phases?), and a
  `?route=` filter for a single journey, which N has offered to add.

## Ranked list (both reports merged)

Impact: how much the diagram changes understanding (5 = transforms it). Effort: S, M or L.

| # | Diagram | Articles | Kind | Impact | Effort | Where Christians differ, shown honestly |
|---|---|---|---|:-:|:-:|---|
| 1 | Kings of Israel and Judah with the prophets, in lanes (built, b05c436cc) | kings-of-israel, kings-of-judah, judah-kingdom-of, prophets | lanes | 5 | L | One chronology, named (Thiele), with "about" and range bars for co-regencies |
| 2 | Passion week, day by day (built, 2026-12-21) | passion, crucifixion, trial-of-jesus | lanes | 5 | M | Friday crucifixion as the historic view; Wednesday and Thursday noted |
| 3 | Patriarchs: Terah to the twelve sons (built, b05c436cc) | abraham, isaac, jacob, twelve-tribes-of-israel | tree | 5 | M | Little disputed |
| 4 | Genealogy of Jesus, Matthew and Luke side by side (built, 2026-12-21) | genealogy-of-jesus-christ | tree | 5 | M | The classic explanations of why the lists differ (Joseph's line and Mary's line, legal and natural descent) |
| 5 | Tabernacle plan, with each piece of furniture clickable (built, b05c436cc) | tabernacle, its furnishings | plan | 5 | M | Plan view only; a note on the cubit |
| 6 | The Herods, with who ruled which territory (built, 2026-12-21) | herod, herodian-dynasty | tree | 4 | M | Little disputed |
| 7 | Covenants as a chain, each with its sign (built, 2026-12-21) | covenant and the covenant articles | concept | 4 | S | Covenant and dispensational framings in labelled columns |
| 8 | Feasts and months on a year wheel (built, 2026-12-21) | feast, calendar | wheel | 4 | M | Typology of the autumn feasts marked as interpretation |
| 9 | Seventy weeks of Daniel 9, one bar per view (built, 2026-12-21) | seventy-weeks | lanes | 4 | S | Each historic view as its own labelled bar |
| 10 | Camp of Israel (Numbers 2 and 3) (built, 2026-12-21) | camp, twelve-tribes-of-israel | plan | 4 | S | Little disputed |
| 11 | House of Omri and the two Jehorams (built, 2026-12-21) | ahab, jezebel, jehoram | tree | 4 | S | Little disputed |
| 12 | Levi, the priests and the high priests (built, 2026-12-21) | levites, high-priest, aaron | tree | 4 | S-M | Little disputed |
| 13 | Judges: the cycle, with a chart of their years (built, 2026-12-21) | judges, judges-book-of | cycle and bars | 4 | S | Overlapping judgeships noted |
| 14 | Acts 1:8 rings, with Paul's letters set on his journeys (built, 2026-12-21) | acts-of-the-apostles, paul | lanes | 4 | M | Early or late Galatians; links to N's maps for the routes |
| 15 | The twelve apostles: the four lists aligned (built, 2026-12-21) | apostles | comparison | 3 | S | Little disputed |
| 16 | Weights and money in days' wages (built, 2026-12-21) | weights-and-measures, money | quantities | 4 | S | Values marked "about"; they varied by period |
| 17 | Shield of the Trinity (built, 2026-12-21) | trinity | concept | 4 | S | Public domain; notes why the popular analogies fail |
| 18 | Canon shelves: Protestant, Catholic, Orthodox (built, 2026-12-21) | canon, apocrypha | comparison | 3 | S | Shown as each church receives it |
| 19 | Grids comparing views: millennium, baptism, Lord's Supper (built, 2026-12-21; read by N - theology; order of salvation not built) | millennium, baptism, lords-supper | comparison | 4 | S | Equal columns; only Christian traditions, as the site's doctrine rules say |
| 20 | Life of Christ by phases and Passovers (built, 2026-12-21) | jesus-christ | lanes | 4 | M | Length of the ministry; AD 30 or 33 |

Also built from the full list (inventory.md section 3), 2026-12-21: the house of David (item 16, with Ruth's line, item 20) and Solomon's temple (item 30, plan and side view). Added at David's request: Noah's ark to scale against modern ships, with its decks, the space inside and the flood year. Then (2026-12-21): the twelve tribes in six lists, the exile and the returns (timeline kind), Herod's temple (plan, from Mishnah Middot and Josephus) and the Shield of the Trinity (shield kind). Then (2026-12-21, diagrams session): the canon shelves (compare kind; a column no longer needs a reference) and money in days' wages (new money kind: a log-scale chart of New Testament coins and sums, with the Old Testament weights as a ladder and not turned into days, since wages differed).

Book posters (David, 2026-12-21: "definitely as a per book project down the road"; not now): a sample, Genesis at a glance, is parked on the branch `parked/book-poster` (kind "book", N - theology approved its text). Focus first on the diagrams already identified.

Later, or only if wanted: book-structure bands, filtered cross-reference arcs (for example Isaiah
in the New Testament), networks of the people in one book, bars of contemporaries' lifespans, and
councils with which churches receive each. The full list is in inventory.md, section 3.

## How to build them

- **Four small renderers serve almost everything.**
  - A **tree** renderer: items 3, 4, 6, 11 and 12, plus a dozen smaller trees.
  - A **lanes** renderer: items 1, 2, 9, 13, 14 and 20.
  - **Plans with clickable spots:** items 5 and 10, and later the temples.
  - **Parallel columns:** items 15, 18 and 19.
- **The data goes in one optional `diagram` field in the article's JSON,** drawn by biblepedia.js
  after the intro. The SVG is drawn from it, so it works offline and on the box with no server and
  no outside service.
- **Every person, place and event in a diagram links to its own article,** and every date or
  number comes with its Bible reference, the same as the link tables.
- **Order:** the tree renderer first (it makes about 12 diagrams cheap), then lanes, then plans,
  then the one-off concept drawings.

## The Diagrams page (2026-12-23)

David: "we need a better organization scheme for the diagrams." By then the catalog held 281 drawings, 132 of them each
book's shape and poster, all under "Across Scripture" beside the hand-made ones, with five type filters that said little
("Plans and pictures" held 145 unlike things). The page now has three doors:

- **By book** (`?cat=diagrams&dv=books`): 66 tiles in Bible order, each opening `/biblepedia/books/<book>/`, the book on one
  page, which draws its shape and poster and lists every other drawing that reads the book ("More drawings").
- **By subject** (the default): the hand-made drawings in three sections. *The Bible story*, in order: Beginnings;
  Patriarchs and the Exodus; Tabernacle and worship; Judges and kings; Exile and return; Between the Testaments; Jesus'
  life; the world of the New Testament; the apostles and the church. *Teaching*: the gospel; doctrine and the church; the
  Christian life; reasons for faith; prophecy and last things. *Words and passages*: key words; chiasms and passages
  drawn; the Bible as a whole. Each "Across Scripture" drawing was moved where a reader would look for it: Jerusalem
  growing, Elijah and Elisha, and Jonah to Judges and kings; the church's family tree, the seven councils and the
  Reformation era to the apostles and the church (church history, not doctrine); the names of God to key words.
- **Explorers** (`dv=explore`): the cross-reference explorer, the people network, and Maps and timeline (`/history/`).

Six chips filter by type: family trees, timelines, maps and buildings, comparisons and tables, teaching pictures, book
shapes and posters. The kind ("Reigns in lanes", "Views side by side") stays as free text under each title and is not a
filter. The search, `dq`, `df`, `db` and `d` addresses work as before, so old links, Back and the viewer's previous and
next keep working. Where it is set: `PERIODS`, `FAMILY` and `FAMILY_BY_ID` in `scripts/build-biblepedia-diagrams.py`,
`PLACE` in `scripts/diagrams/cardlib.py`, the page in `assets/js/biblepedia.js` (`_dgList`).

## For David

1. Pick which to build first. Suggested: the kings and prophets lanes, the patriarchs tree and the
   tabernacle plan. These three prove three of the four renderers on the charts readers expect
   most.
2. For the kings, is naming Thiele's chronology (the one most study Bibles use) with "about" on
   each date the right choice?

## Noticed on the way

`herod-arippa-ii` is a misspelt id. Some pairs duplicate each other: `herod-archelaus` and
`archelaus`; `plagues-of-egypt` and `plagues-the-ten`; `decalogue` and `ten-commandments`. The hubs
`kings-of-judah`, `kings-of-israel` and `herodian-dynasty` have no years in their tables; the data
for diagram 1 would fill them.

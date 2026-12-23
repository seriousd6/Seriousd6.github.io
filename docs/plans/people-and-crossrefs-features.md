# People web and cross-references as full features (proposal, 2026-12-23)

David, 2026-12-22: "the person web and cross reference visualizations are worthwhile to me to see if they can become fully
fleshed out features on the site". Both exist today only as diagrams: `people-network` (266 people, the ones on person
articles) and `cross-reference-arcs` (5,326 chapter-to-chapter arcs, each linked to its best verse pair), plus a small
version of each on every book poster.

## What the data can carry

- Cross-references: `data/crossrefs/` holds 341,279 verse-to-verse links (OpenBible.info, weighed by readers' votes).
  The reader already shows them per verse; nothing yet shows them as a picture at verse level.
- People: Nave's Topical Bible gives each person article a verse list (1,340 person articles). Who-appears-with-whom is
  counted from shared verses. **The blocker:** Nave's merges same-named people (Joseph, John, Mary, James, Judas, Simon,
  Simeon, Shemaiah, Joshua, ...), so a web built on names mixes different people. Every book poster already works round
  this with hand drop-lists; a full feature cannot.

## 1. Cross-reference explorer: `/biblepedia/crossrefs/` (built 2026-12-23, 029c3fe26)

- A whole-Bible arc view, like today's, that zooms: Bible → book → chapter → verse. At verse level, the arcs are the
  verse's own cross-references, thickness by votes, each a link that opens the verse.
- Pick two books to see only the links between them (Isaiah and Romans; Genesis and Hebrews), listed beneath as verse
  pairs with their text.
- A strength slider (votes) so the picture can go from the strongest 500 links to thousands.
- From the reader: a "See its links" button on any verse or chapter opens the explorer there.
- Static fallback: each book's page lists its strongest links, so it prints and works without the script.
- Size: the chapter level is the existing 275 KB file; verse level loads one book's file at a time (already split by book).

## 2. People web explorer: `/biblepedia/people/web/` (needs the name split first)

- Step 1, the name split (the real work): give each same-named person their own verse list. Sources already on the site:
  Easton and Smith split many names ("Joseph, son of Jacob", "Joseph of Arimathea"); verses can be assigned by book and
  context, then checked. About 40 names are affected; the big ones are Joseph, John, Mary, James, Judas, Simon, Zechariah.
- Step 2, the explorer: start from any person, see who appears with them, step to a neighbour and the web re-centres;
  filter by book or era; family ties (father, mother, wife, child) drawn differently from "appears with".
- On every person article, a small web (today's people-network figure) that links into the explorer.
- Later, with family ties: a family-tree view generated from the same data (the house of David, the patriarchs).

## Order (David chose it 2026-12-23)

1. The cross-reference explorer: the data is clean and the picture already works.
2. The people name split, checked person by person.
3. The people web explorer on top of it.

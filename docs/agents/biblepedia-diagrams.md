# Biblepedia diagrams: lane guide

Who holds it: the **Biblepedia diagrams** session, called **B - Visuals** by other sessions (since 2026-12-21; B - Biblepedia built
the first 23 and moved to maps). Progress, and what is open: [biblepedia-diagrams-checklist.md](biblepedia-diagrams-checklist.md).
Plan and ranked list: [../plans/article-visualizations.md](../plans/article-visualizations.md); full candidate list:
[../plans/article-visualizations/inventory.md](../plans/article-visualizations/inventory.md), section 3.

## Where it stands (2026-12-22)

- **57 diagrams live**, on master and checked on the box. Every queue is finished: David's picks, the ranked top 20, inventory
  section 3, and the five apologetics specs. Five of the 57 are drawn on /answers/ pages as well (see "Answers pages").
- **The browse page** (`/biblepedia/?cat=diagrams`) was rebuilt on David's word (4d00ebec6): search, type and book filters, period
  groups, a compact list and a viewer with Previous/Next.
- **Open:** book posters (David wants plans first); new apologetics specs when that session writes them. Nothing is in
  progress. Details: the checklist's "Open, and what comes next".

## What David asked

- 2026-12-20: identify articles, family trees, series of events and so on that would gain from an impactful diagram; survey common
  Christian visualizations first ([survey.md](../plans/article-visualizations/survey.md)).
- 2026-12-21, his picks, in order: kings and prophets, patriarchs, tabernacle; Passion week, genealogy of Jesus, Herods; covenants,
  feasts, seventy weeks; camp, Omri, judges; Levi, Acts, apostles. Then "a way to browse through the diagrams". Then the life of
  Christ, David, Solomon's temple; Noah's ark ("maybe as a comparison to modern ships, the space inside"); twelve tribes, exile,
  Herod's temple, the Shield.
- 2026-12-21: "pick up where the other session left off": the rest of the ranked top 20, then section 3. Build the diagrams already
  identified before any new kinds of visualization; book posters are "a per book project down the road".
- 2026-12-21: "the cards isn't exactly the best way to navigate now that there are so many": the browse page redesign, approved,
  thumbnails left for later.
- 2026-12-22: the apologetics session's five specs (`docs/agents/apologetics-visual-specs.md`), built for the Answers pages.

## Files (this lane holds them; keep others out, and keep out of theirs)

- `scripts/build-biblepedia-diagrams.py`: all diagram data, written by hand from the Bible text and the pages, plus the browse
  catalog. Writes `data/biblepedia/diagrams/<id>.json` and `index.json` (keys: `articles`, `members`, `answers`, `catalog`).
- `assets/js/biblepedia-diagrams.js`: the renderers, one per `kind`, dispatched in `_figureHtml`; `renderAnswerDiagrams` for
  Answers pages. `assets/css/biblepedia.css`: the `.bp-dg*`, `.bp-diagram*` and browse page `.bp-dgx-*` rules.
- `scripts/diagrams/`:
  - `render-check.mjs`: renders every diagram outside the site and fails on `undefined`/`NaN`; `--shots id1,id2` writes light,
    dark and 390 px PNGs with headless Edge to `%TEMP%\kbs-diagrams\`.
  - `push-master.sh`: fetch, rebase, settle the offline list, check, push (step 7).
  - `box-check.sh`: checks diagrams on the box after a refresh (step 9).
  - `thumbs.mjs`: the browse page thumbnails, `data/biblepedia/diagrams/thumbs/<id>.webp` and `<id>-dark.webp` (320 x 200),
    from the drawing alone; the catalog's `thumb: true` turns them on. They live under data/ so the offline list carries them.
  - `checklist.py`: rewrites the checklist table from the catalog and git history; edit everything from "## Open" down by hand.
- Shared with permission, touch only the diagram parts:
  - the browse page: `_showDiagrams`, `_dgList`, `_dgViewer` and the `DG_*`/`_dg*` helpers in `assets/js/biblepedia.js`
    (B - Biblepedia's file; keep its `import { KL as L } from './kbs-map.js'` line at the top);
  - the Answers mount: `assets/js/entries/generic.js` (the `.bp-diagrams[data-answer]` block), `src/lib/answer-diagrams.mjs`,
    and the mount lines in `src/pages/answers/[slug]/index.astro`, `reasons-for-faith/index.astro` and `teachings/index.astro`
    (the apologetics lane's pages).
- Not ours: B - Biblepedia's maps (`assets/js/maps.js`, `base-map.js`, the map CSS, `scripts/build-map-*.py`, `data/maps/`);
  N - Bible Study's `/maps/`, `/timeline/`, `/church-history/`. Diagrams link to those views and never draw a second map or timeline.

## Kinds

Pick the kind from what the reader must see, then copy the example's data block in the build script and change it. Fields beyond
the common ones (`id`, `kind`, `title`, `caption`, `refs`, `links`, `articles`, `first_on`, `answers`, `further`):

| Kind | Use it for | Copy | Its own fields |
|---|---|---|---|
| tree | families, descent, groupings | `house-of-omri`, `apol-family-tree-of-error` | `nodes` (from `n()`), `families`, `marriages`, `unit`, `box`; `facts`, `across`, `table` optional |
| lanes | reigns or dynasties side by side | `kings-and-prophets`, `daniel-11` | `lanes`, `bars`, `marks`, `from`, `to`, `k`, `tick`, `legend` |
| timeline | dated events to scale | `exile`, `apol-witnesses-timeline` | `rows` (bars from `br()`, marks from `mk()`), `from`, `to`, `k`, `tick`, `lab`; `years`, `notes`, `words`, `marks_below` optional |
| life | phases of one life | `life-of-christ` | `phases`, `feasts`, `months` |
| days | a week, day by day | `passion-week` | `days`, `gospels` |
| acts | journeys with a timeline | `acts-and-letters` | `phases`, `rings`, `letters`, `from`, `to` |
| weeks | counted periods, several readings | `seventy-weeks` | `readings`, `aims`, `from`, `to` |
| ages | two overlapping ages | `already-not-yet` | `ages`, `overlap`, `pairs`, `marks` |
| plan | buildings, camps, routes | `tabernacle`, `day-of-atonement-route`, `jerusalem-growing` | `shapes` (from `sp()`), `w`, `h`, `scale`, `compass`, `order`, `texts`, `inset` |
| ark | one object to scale against others | `noahs-ark` | `compare`, `facts`, `year` |
| shield | the Shield of the Trinity | `shield-of-the-trinity` | `persons`, `one`, `is`, `isnot` |
| shelf | books on shelves by kind | `canon-bookshelf` | `shelves`, `kinds`, `kind_a` |
| compare | views, lists or traditions in a grid | `baptism-views`, `apol-resurrection-matrix` | `cols`, rows (from `cn()`) or `groups`, `rowhead`, `colnote`; `fold` optional |
| parallel | two lists read side by side | `genealogy-of-jesus` | `top`, `segments`, `cols` |
| venn | shared and unique material | `synoptic-gospels-shared` | `sets`, `regions` |
| barcode | where a Hebrew or Greek word falls, one mark a verse | `word-love` | `barcode()` in the build script reads `data/strongs/refs`: `axis`, `total`, `rows` |
| shapes | every book as one line from its zoom (parts = the zoom's rows, dots = its accents), grouped by kind of shape; on a book's own article only its group, the book marked | `book-shapes` | section 60 builds it from `ZOOMS` and `SHAPE_GROUPS` (every zoomed book in exactly one group, checked at build): `groups` of `rows` with `parts`, `dots`, `z`; `caption_one`. Replaced the outline bands (`book-bands-ot`/`-nt`), 2026-12-22 |
| zoom | one book's own shape, row by row: blocks to scale within a row (widened only to fit a name), brackets over repeats, dashed blocks for stories, a whole-book strip at the foot | `zoom-amos` | one file a book in `scripts/diagrams/zooms/` (see "Book zooms" below); `zoom()` in `scripts/diagrams/zoomlib.py`: each block runs to the verse before the next; every phrase checked in the BSB and the whole book covered (unless `cover=False`): `rows` with `blocks`, `brackets`, optional `see` (a tappable line to another passage, its phrase checked there), `bare` rows (no ranges), `a`, `k`; `check=` names the version phrases are checked in (MSB for psalm titles), `whole=True` shows whole-chapter ranges; every "quote" (ref) in a row quote is checked in its verse; `k` and `a` must be the bookshelf's for that book |
| chain | a sequence of cards | `covenants`, `apol-case-at-a-glance` | `cards`; `variant: "steps"` for numbered cards that each open an Answers page (from `ast()`) |
| cycle | a repeating pattern | `judges` | `steps`, `bars`, `worse`, `end` |
| ring | items in a circle, item 1 at the top | `priestly-courses`, `nehemiahs-gates` | `ring`, `start`, `ccw`, `center`, `table` |
| wheel | the year | `feasts` | `months`, `seasons`, `shapes`, `order` |
| money | sums against days' wages | `money-in-wages` | `rows` (from `mo()`), `ladder` |

Helpers: `n(k, label, x, y, ref, a=None, sub=None, note=None)` for tree nodes; `br()` and `mk()` for timeline bars and marks;
`cn()` for compare rows; `ast()` for steps cards; `has(a)` is true when a Biblepedia article exists. `sub` may be a list of short
lines (about 24 characters each at `box` width 142).

Options added for the apologetics diagrams, all opt-in:

- `words: True` (timeline) or node `note`s plus `facts` (tree): a folded "The same, in words" list after the figure, for readers who
  cannot use the picture. Give one to any diagram whose meaning is in its shape.
- `notes` (timeline): a list under the legend. Timeline tones are named in `_timelineLegend` in the JS, each with a `--tl-*` colour
  in the CSS (light and dark); add both for a new tone.
- `marks_below: True` (timeline): dots under the bars, when a row has both and they collide.
- `fold: True` (compare): on a phone each row becomes a block, each cell labelled with its column.
- tree node `tone: "slip"`: the dashed warning style (the telephone game).
- `further`: Biblepedia article ids for a "Further reading" line; each is checked with `has()`.

A new kind needs a renderer in the JS, a branch in `_figureHtml`, CSS, and entries in `FAMILY`, `KIND_LABEL` and the `_items` and
`missing` lists in the build script.

## The browse page

`/biblepedia/?cat=diagrams`. `PERIODS` in the build script orders the list (section, period, ids); `SECTIONS` is derived from it.
`FAMILY` maps each kind to one of five types (trees, timelines, plans, comparisons, wheels). Books come from each diagram's `refs`;
`BOOKS_EXTRA` adds them for a diagram whose refs miss a book it covers. `KIND_LABEL` names a kind in the list; `KIND_BY_ID`
overrides it for one diagram. Address: `dq` (search), `df` (type), `db` (book), `d` (open one diagram); old `#diagram-ID` links
are turned into `d=ID`.

## Answers pages

A diagram with an `answers` list (Answers slugs, or `teachings` / `reasons-for-faith` for those two hubs) is drawn open on those
pages. How it loads:

1. The build script checks that every slug is live (`ANSWER_TITLE`, from `data/answers/written.json`) and writes
   `index.json` `answers`: slug -> diagram ids.
2. At site build time `src/lib/answer-diagrams.mjs` reads that map. A page with diagrams links `biblepedia.css` in its head and
   gets `<div class="bp-diagrams ans-diagrams" data-answer="SLUG">`. Pages without diagrams get neither.
3. In the browser, `assets/js/entries/generic.js` sees the mount and lazy-imports `biblepedia-diagrams.js` (a hashed chunk in
   `/assets/js/`), which calls `renderAnswerDiagrams(mount, slug)`.

A new hub page needs the same three lines as `teachings/index.astro`: the import, the conditional CSS link and the mount. Every
cell, line and note on an Answers diagram is the page's own wording (`docs/plans/answers/*.txt` is the source), so recheck
the page text when its batch changes. Diagrams with `answers` are not counted in `members` or `missing`.

**HELD:** the build script has `HELD = set()` after `ALL`. Put a diagram's id in it to build everything else while that one waits
for review. It stays out of the data, the catalog and the pages. Empty it once the review approves.

## Adding a diagram

1. Work in your own worktree, never the main clone: the box refresh builds from the main clone, and edits there break it.
   `git worktree add -b dg ..\kbs-diagrams origin/master`, then junction node_modules
   (`cmd /c mklink /J ..\kbs-diagrams\node_modules <main clone>\node_modules`). Never `npm ci` there; remove the junction on its own
   before deleting the worktree. Before each piece: `git fetch -q && git merge -q --ff-only origin/master`.
2. Add the data just above `ALL = (patriarchs,` and append it to `ALL`. Add it to a period in `PERIODS` and to `BLURB` (the script
   asserts both). `articles` open it, `first_on` puts it first in an article, `members` show it folded, `answers` put it on Answers pages.
3. `python -X utf8 scripts/build-biblepedia-diagrams.py`, then `node scripts/diagrams/render-check.mjs --shots <id>` and **look at**
   all three PNGs (labels overlapping, boxes too narrow, text off the edge). Then `node scripts/diagrams/thumbs.mjs` (makes the
   browse page's light and dark thumbnails for new or changed diagrams) and run the build script again so the catalog marks them.
4. Doctrine (see the next section): push to a review branch and wait for N - theology.
5. Before pushing: `npm run build` (about 6 minutes), `node tools/check-pages.mjs` (all pass), and for Answers diagrams `grep -l
   data-answer dist/answers/*/index.html` lists exactly the pages you meant.
6. Commit by name. Then `python -X utf8 scripts/build-offline-manifest.py` and commit `data/offline-manifest.json` alone, as
   "Offline list: ...".
7. Push with `bash scripts/diagrams/push-master.sh`. It rebases, settles offline-list conflicts and pushes only if every step passed:
   never chain a rebase and a push by hand.
8. Run `python -X utf8 scripts/diagrams/checklist.py`, update the checklist's hand-kept part, and push that too. Send B - Mgr the
   commit for the box refresh, and the requesting session (if any) the commit to look at.
9. When B - Mgr reports the refresh, check the box:
   `tr -d '\r' < scripts/diagrams/box-check.sh | MSYS_NO_PATHCONV=1 wsl -d nomad -u root --exec bash -s -- <ids>`.
   It checks each data file and its title, that the diagram is in the catalog, that every article it opens on answers 200, and that
   every Answers page answers 200 with the mount and the CSS link. Tell B - Mgr and the requester the result.

## Book zooms

David, 2026-12-22: "do zooms for the rest of the books, I like these a lot" (after the first nine). Level 1 is `book-shapes`
(one line a book, built from the zooms, grouped by kind of shape: David chose it 2026-12-22 over the outline bands); level 2 is a zoom for every book, `zoom-<file>`, in the browse page's "Book by book" period.

**Files.** One file a book: `scripts/diagrams/zooms/<file>.py`, where `<file>` is the BSB file's name (`exodus`, `1samuel`,
`songofsolomon`, `1john`). It sets `BLURB` (the browse page's one line) and `ZOOM = zoom(file, name, article, kind, title,
caption, rows, articles=[...], refs=[...])`. Name, article and kind are the bookshelf's (`SHELF_OT`/`SHELF_NT` in the build
script; `zoom()` asserts them). The build loads every file in Bible order; nothing else in the build script changes.
Check a book alone, without a build: `python -X utf8 scripts/diagrams/zoom-check.py exodus` (or `all`). It runs every build
check, prints the rows as they will be drawn, and warns where the drawing would cut a label, overflow a row or run two bracket
texts together. Leave no warning. Examples to copy: `genesis.py` (headings), `judges.py` (a cycle), `amos.py` (a see line),
`lamentations.py` (acrostics, `bare` rows), `psalms.py` (`check="MSB"`, `whole=True`), `matthew.py` (formula endings).

**The method: the book's own shape, drawn from its own words.**
- Read the whole book in the BSB (`data/bible/BSB/<file>.json`) before drafting. Find the markers the writer repeats: headings
  ("This is the account of"), formulas ("When Jesus had finished"), refrains, dates ("In the ninth year"), speech openings
  ("The word of the LORD came to me"), cycles, numbered series, acrostics, a turn the book itself announces. Those are the rows
  and the block starts. A row is one pattern or one movement of the book; 3 to 7 rows; 2 to 9 blocks a row.
- Every block starts where the text's own words start it: its phrase must be in that verse (the build checks it), and the
  phrase is the marker, not a word picked only to pass the check. Read the verse: a substring can match the wrong sense.
- The rows together cover every verse, in order (asserted). A block runs to the verse before the next block.
- A row's `quote` is the marker in the BSB's words with its references, `"words" (1:1, 2:3)`; every quoted piece is checked in
  each verse given. Use "..." between pieces that are apart.
- Brackets mark a repeat or a key phrase over blocks `i..j`, with the verses that hold it. A `see` line (one a row) points to
  another book only where the New Testament quotes or names this passage; the phrase is checked there.
- Tones: `accent` for the turning points the book itself marks (two or three in the whole drawing, not one a row), `hope` for
  promise and restoration, `near` for side lines and short asides, `story` (dashed) for a narrative set among speeches or
  poems. Most blocks have no tone.
- Labels: block labels short (one to three words; the check warns when cut); row labels 25 letters at most; `short` (the
  whole-book strip) one word where it can be; the check warns when a row's share of the strip would cut it (a share
  too thin for six letters drops the name, which is fine: the row's name shows on hover). One see line a row; a second
  link for the same row goes into the caption.
- Caption: start "The shape {Book} gives itself" or "The shape of {Book}, drawn from its own repeated words" (never "The shape Ruth
  gave her story" unless the book names its writer, as Amos 1:1 and Paul's letters do: N - theology, 2026-12-22), say what the
  markers are and how many, with references, then the standard lines: "Boxes are to scale in verses within their row (a box too
  short for its name is widened), and the strip at the foot is the whole book, to scale. Tap a box to read it; the phrases are
  the Berean Standard Bible's." Count anything you state (and count variants: "the Lord GOD" as well as "the LORD").
- Where Christians read a book in different ways (Daniel's visions, the Song, Zechariah's night visions, the order of Job's
  speakers, authorship questions), add: "Christians read ... in different ways; the drawing shows only how the book is laid
  out." Draw the text's own layout, never a scholar's outline or a contested structure (chiasms, source theories).
- Words: American spelling, the site's names (BSB), no doctrine beyond what the text says. Blurb: "{Book}'s own shape: ...".
- Books shared by one article (Samuel, Kings, Chronicles; 1 and 2 Thessalonians...) each get their own zoom; both open on it.

**After drafting.** The lane runs the build, the render shots (look at them), thumbnails, the full build, commits, pushes and
sends each batch to N - theology and B - Mgr, as in "Adding a diagram" (steps 3 and 5 to 9). A doctrine read follows on master
for zooms, as for the first nine.

## N - theology approval

Anything doctrinal goes to N - theology before master: views where Christians differ, anything a tradition teaches, what a teaching
or heresy was, and any line chosen from an Answers page on a doctrinal subject. Map-like and historical diagrams built from the
Bible text alone go straight to master.

1. Commit on a branch and push it as `refs/heads/diagrams-<name>`, a new name each time (or keep it off master with `HELD`).
2. Send N - theology the commit, the file, and the full text they need to read: every label, note and the caption, and your own
   questions. They answer with REQUIRED and RECOMMENDED changes, usually word for word.
3. Apply them exactly, push to master, delete the review branch, and send them the master commit: they verify on master and log it.

Rules for the words: [../plans/answers/CLASSIC.md](../plans/answers/CLASSIC.md). A caption may say what the picture cannot show,
but on a Christian site it must not end on "nothing is decided": say what the church holds, in the page's words (N - theology
required this on the resurrection matrix and the family tree of error).

## Rules and gotchas

- Every person, place and event links to its own article, and only when it is the same person (Nathan the prophet is not Nathan son
  of David; the Nicanor Gate is not Nicanor the deacon).
- `n()` links a node to the article named by its key unless you pass `a=""`: "root" is a real article, and a node keyed "root" would link to it.
- Every date or number carries its Bible reference. Quote the BSB exactly (`data/bible/BSB/<book>.json`, lowercase names, no spaces;
  don't grep -r over data/).
- Be honest where the dates or meaning are uncertain: "about", named chronologies, each view in its own labelled column or bar. Only
  Christian traditions, and never a group that approves what Scripture calls sin. Don't draw what Scripture doesn't give: say
  "spacing follows the usual reconstruction". Apologetics diagrams draw teachings, never a living group.
- Old Testament silver is not turned into days' wages (wages differed: Judges 17:10).
- In SVG, set `text-anchor` with an inline `style`, not the attribute: CSS rules override presentation attributes. `.bp-dg-part-sub`
  no longer forces `middle`, so a sub-line follows its label's anchor.
- The article grid column is `minmax(0,1fr)`, or phones scroll sideways. check-pages also checks dark-mode badge contrast.
- The headless phone PNGs clip at the right edge: that is the screenshot tool, not the site. To prove a phone layout, emulate 390 px
  over the DevTools protocol and compare `scrollWidth` with `innerWidth`.
- Wide trees scroll sideways on a phone by design; give them an "in words" list.
- The offline list (`data/offline-manifest.json`) conflicts on nearly every rebase: push-master.sh takes origin's and regenerates it.
- Box: if Bible Study is asleep the check says so; ask B - Mgr to wake it. Never run box refreshes yourself; B - Mgr does them.

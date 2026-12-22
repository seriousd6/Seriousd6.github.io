# Biblepedia diagrams: lane guide

Who holds it: the **Biblepedia diagrams** session (since 2026-12-21; B - Biblepedia built the first 23 and moved to maps).
Progress: [biblepedia-diagrams-checklist.md](biblepedia-diagrams-checklist.md). Plan and ranked list:
[../plans/article-visualizations.md](../plans/article-visualizations.md); full candidate list:
[../plans/article-visualizations/inventory.md](../plans/article-visualizations/inventory.md), section 3.

## What David asked

- 2026-12-20: identify articles, family trees, series of events and so on that would gain from an impactful diagram; survey common
  Christian visualizations first ([survey.md](../plans/article-visualizations/survey.md)).
- 2026-12-21, his picks, in order: kings and prophets, patriarchs, tabernacle; Passion week, genealogy of Jesus, Herods; covenants,
  feasts, seventy weeks; camp, Omri, judges; Levi, Acts, apostles. Then "a way to browse through the diagrams" (the Diagrams tile,
  `?cat=diagrams`, `#diagram-ID`). Then the life of Christ, David, Solomon's temple; Noah's ark ("maybe as a comparison to modern ships,
  the space inside"); twelve tribes, exile, Herod's temple, the Shield.
- 2026-12-21: "pick up where the other session left off": the rest of the ranked top 20 (canon, money, views grids), then section 3.

## Files (this lane holds them; keep others out, and keep out of theirs)

- `scripts/build-biblepedia-diagrams.py`: all diagram data, written by hand from the Bible text, plus the browse catalog. Writes
  `data/biblepedia/diagrams/<id>.json` and `index.json`.
- `assets/js/biblepedia-diagrams.js`: the renderers, one per `kind`. `assets/css/biblepedia.css`: the `.bp-dg*` and `.bp-diagram*` rules.
- `scripts/diagrams/box-check.sh`: checks diagrams on the box after a refresh (see step 8). `scripts/diagrams/checklist.py`: writes the checklist table.
- `scripts/diagrams/render-check.mjs`: renders diagrams outside the site, fails on `undefined`/`NaN`, `--shots` writes light, dark and
  390 px PNGs with headless Edge.
- Not ours: B - Biblepedia's maps (`assets/js/base-map.js`, the base-map CSS in style.css, `scripts/build-map-*.py`, `data/maps/base|tiles/`);
  N - Bible Study's `/maps/`, `/timeline/`, `/church-history/`. Diagrams link to those views and never draw a second map or timeline.

## Kinds

tree, lanes, plan (takes `scale` and a per-shape `z`), parallel, days, chain, wheel, weeks, cycle, acts, compare (takes `rowhead`,
`colnote`; a column's `ref` is optional), life, ark, timeline (takes `k` for scale, `lab`, and `years` for counts from an epoch), shield, money (log scale of days' wages, plus a `ladder`), ring (items in a circle; item 1 at the top).
`KIND_LABEL` names a kind on the browse page; `KIND_BY_ID` overrides it for one diagram. Kinds added since: ages, venn, shelf.
The browse page (`?cat=diagrams`, `_showDiagrams` in assets/js/biblepedia.js) lists the catalog by testament and period, with
search, a type filter (`FAMILY` maps each renderer kind to one of five types) and a Bible-book filter (books come from each
diagram's `refs`; `BOOKS_EXTRA` adds them for a diagram with none). `?cat=diagrams&d=ID` opens the viewer.

## Adding a diagram

1. Work in your own worktree, never the main clone: the box refresh builds from the main clone, and edits there break it.
   `git worktree add -b diagrams ..\kbs-diagrams origin/master`, then junction node_modules
   (`cmd /c mklink /J ..\kbs-diagrams\node_modules <main clone>\node_modules`). Never `npm ci` there; remove the junction on its own
   before deleting the worktree.
2. Add the data in the build script and append it to `ALL`. Add it to a period in `PERIODS` and to `BLURB` (the script asserts both),
   and add a new kind to `FAMILY`, `KIND_LABEL` and the `_items` and `missing` lists. `articles` open it; `first_on` puts it first; `members` show it folded.
3. `python scripts/build-biblepedia-diagrams.py`, then `node scripts/diagrams/render-check.mjs --shots <id>` and **look at** the PNGs.
4. Doctrine (views where Christians differ, or anything a tradition teaches): N - theology reads it before it goes live. Push it to a
   branch, send them the commit, apply their corrections. Rules: [../plans/answers/CLASSIC.md](../plans/answers/CLASSIC.md).
5. Before pushing: `npm run build`, `node tools/check-pages.mjs` (all pass), `python -X utf8 scripts/build-offline-manifest.py --check`.
6. Commit by name, then push with `bash scripts/diagrams/push-master.sh`: it rebases, settles the offline list and pushes only if every step passed (never chain rebase and push by hand). The details: `data/offline-manifest.json` conflicts nearly every time: take origin's, regenerate it,
   and commit it last as a separate "Offline list" commit. Push master.
7. Run `python -X utf8 scripts/diagrams/checklist.py` and update the plan in the same push. Send B - Mgr the commit for the box refresh.
8. When B - Mgr reports the refresh, check the box: `tr -d '\r' < scripts/diagrams/box-check.sh | MSYS_NO_PATHCONV=1 wsl -d nomad -u root --exec bash -s -- <ids>`
   (data 200 with its title, in the catalog, and every article it opens on answers 200). Tell B - Mgr the result.

## Rules and gotchas

- Every person, place and event links to its own article, and only when it is the same person (Nathan the prophet is not Nathan son
  of David; the Nicanor Gate is not Nicanor the deacon).
- Every date or number carries its Bible reference. Quote the BSB exactly (`data/bible/BSB/<book>.json`, lowercase names, no spaces;
  don't grep -r over data/).
- Be honest where the dates or meaning are uncertain: "about", named chronologies, each view in its own labelled column or bar. Only
  Christian traditions, and never a group that approves what Scripture calls sin. Don't draw what Scripture doesn't give: say
  "spacing follows the usual reconstruction".
- Old Testament silver is not turned into days' wages (wages differed: Judges 17:10).
- In SVG, set `text-anchor` with an inline `style`, not the attribute: CSS rules override presentation attributes.
- The article grid column is `minmax(0,1fr)`, or phones scroll sideways. check-pages also checks dark-mode badge contrast.

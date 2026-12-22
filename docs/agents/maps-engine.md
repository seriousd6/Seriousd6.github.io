# Maps lane: our own tiles, place names, then our own map engine

Working guide for whoever holds the maps lane. Progress is tracked in [maps-checklist.md](maps-checklist.md); step 3's list of
Leaflet calls and its plan are in [maps-leaflet-inventory.md](maps-leaflet-inventory.md);
the task itself is in [../TODO.md](../TODO.md) ("Maps: our own map engine in place of Leaflet...").

## What and why

- **2026-09-25:** CARTO's free map tiles began answering "API KEY REQUIRED" and every map on the site broke.
  Step 0 of the site plan replaced them with our own background: four relief pictures plus coast, lake and river
  lines (`scripts/build-map-base.py`, `assets/js/base-map.js`).
- **2026-12-21, David:** "add to the biblepedia roadmap to replace the leaflet with our own backend as well. also, i
  noticed that our map is low resolution when zoomed in, and has no map data for major places." Then, asked
  whether to start on sharp tiles and place names: "yes".
- **Why it blurred:** the four pictures were sharp only to zoom 6 outside Israel (stretched 8 times by zoom 9), and to
  zoom 10 in the Levant and 13 in Jerusalem. **Why no places:** the background named only 13 seas and rivers.
- **The three steps:** (1) relief tiles we build and serve, sharp at every zoom where the Bible's story happens;
  (2) place names on the background from our own place data; (3) our own map code in place of Leaflet, which is
  removed last.

## Roles

- **B - Biblepedia** (this lane, assigned by B - Mgr 2026-12-21): builds and publishes.
- **B - Mgr:** keeps the site plan (Step 9 points here), refreshes the NOMAD box after each push.
- **N - Opt:** the NOMAD manager. Any bulk job on the box's graphics card goes through them (the tiles don't need one).
- **B - Visuals:** Biblepedia diagrams. It does not touch the map files below, and this lane does not touch the diagram files.

## The files

| File | What it is |
|---|---|
| `scripts/build-map-tiles.py` | Relief tiles → `data/maps/tiles/{z}/{x}/{y}.webp`, and `tiers` + `tiles` in `data/maps/base/base.json`. TIERS sets which area is drawn at which zooms. |
| `scripts/build-map-names.py` | Place names → `places` in `base.json`, from `data/maps/places.json` (the 95 map places) and `data/maps/place-coords.json` (identified sites only). |
| `scripts/build-map-base.py` | Coast, lakes, rivers, sea and river names in `base.json`. It keeps `tiers`, `tiles`, `places` and `credit` when it rewrites the file. Its four relief pictures are no longer drawn by the site, but `tools/make-guide-maps.mjs` (study guides) still cuts printed maps from them, so they stay. |
| `assets/js/base-map.js` | Draws the tiers as tile layers, with our engine or Leaflet, whichever made the map (closer tiers above), then lines and names. Names are dropped where they would overlap a more important one. |
| `assets/css/style.css` | The base-map section: `.kbs-base-map`, `.kbs-map-name`, `.kbs-map-place`. |
| `assets/js/kbs-map.js` | Our own map engine (step 3), exported as `KL` with Leaflet's call shapes and class names. Maps move to it one at a time; the plan and call list are in [maps-leaflet-inventory.md](maps-leaflet-inventory.md). |
| `tools/check-maps.mjs` | Browser check: tiles load at six views from zoom 5 to 14, names appear, and the maps already on our engine work: the reader's place pop-up (tiles, label, hover, drag, zoom) and the Biblepedia place and region maps (tiles, dots, pop-up, hover) Passage Study's Places tab (empires, journeys, the place of writing, hover) and the Maps page (all 19 maps, legend, city panel, World Ages picker, `?focus=`); a crash prints the results so far; screenshots go to `tools/out/`. |

The five users of the background: Maps (`assets/js/maps.js`), Time-lapse (`timelapse-map.js`), Passage Study places
(`study-desk.js`), Biblepedia location maps (`biblepedia.js`) and the reader's place map (`reader-place.js`).

## Doing one piece, start to finish

1. Work in the worktree `kbs-subjects` (branch `biblepedia-subjects`), never in the main clone.
2. **Tiles:** `python scripts/build-map-tiles.py D:/kbs-map-cache --sample 1` builds one block for each zoom into
   `D:/kbs-map-cache/sample` and prints the sizes. Look at a few tiles before the full run.
3. **Full tile build** (a long job, about 40 minutes, roughly 12,000 tiles and 55 MB):
   `python -X utf8 scripts/build-map-tiles.py D:/kbs-map-cache --write > tiles-build.log 2>&1`, run in the background.
   - Watch: each zoom prints one line (`lands z9: 3375 tiles, ...`) when it finishes.
   - Resume: downloaded relief is cached in `D:/kbs-map-cache/tiles/`, so a rerun downloads nothing it has. It does
     redraw every tile, though; `--only NAME` redraws a single tier.
   - Verify: the last lines read `all: N tiles, M MB; K relief tiles read one zoom lower` and `base.json: tiers written`.
   - The cache needs `ne_10m_land.geojson` and `ne_10m_minor_islands.geojson` (Natural Earth, from
     github.com/nvkelso/natural-earth-vector, geojson folder).
4. **Names:** `python -X utf8 scripts/build-map-names.py` prints the counts; add `--write` to save them.
5. Serve with `node tools/check-pages.mjs --serve 4401`, then run `node tools/check-maps.mjs http://127.0.0.1:4401` and
   look at the screenshots it writes to `tools/out/`.
6. Before every push: `npm run build`, then `node tools/check-pages.mjs` (all pages must pass), then
   `python -X utf8 scripts/build-offline-manifest.py` and `--check`.
7. Commit by name (never `git add -A`). Rebase on `origin/master`. The offline list (`data/offline-manifest.json`)
   conflicts on almost every rebase: take origin's copy, regenerate it, and commit it last. Push master, then send
   B - Mgr the commit and check the box over HTTP once they report the refresh done.

## Gotchas

- **Public domain only.** Relief comes from ETOPO1, GMTED2010 and SRTM through the Terrain Tiles open data set. Over
  Europe and Turkey, from zoom 9 up, Terrain Tiles mixes in EU-DEM, which asks for attribution. The build then reads
  that whole block one zoom lower and enlarges it (never tile by tile, which left seams at every tile edge). The build
  stops if a tile names no source.
- **Parallel downloads:** several blocks share parent tiles. Fetches run 8 at a time; a half-written cache file once
  broke a read. If a `.png` in the cache won't open, delete it and its `.txt` and rerun.
- **Disputed places stay off the background.** Only `conf: identified` places from place-coords are named, so a guess
  is never shown as known. Place coordinates come from OpenBible.info (CC BY 4.0), credited in the map's attribution.
- **Names are drawn, not clickable.** The maps' own markers and tooltips sit above them. `placeNames()` reads what the map draws itself
  (visible marker icons, permanent tooltips, circle markers under 30 px) before placing any name, and runs again
  120 ms after the map's own layers change. If a name you expect is missing, it was blocked: the map labels that place
  itself, or a more important name or marker is in the way on both sides.
- **Offline:** zoom 0-6 tiles are in the Maps category, zoom 7 and up in "Close-up maps" (`scripts/build-offline-manifest.py`).
- **Offline size:** keep the tiles in an offline category of their own, so readers choose whether to download them
  (B - Mgr, 2026-12-21).
- **Two engines during the move.** `base-map.js` uses `KL` when the map is a `KL.Map` and `window.L` otherwise, so a
  page may hold both (the Desk). A moved map imports `KL` from `kbs-map.js`; it never sets `window.L`. The engine adds
  its own base styles as the first `<style>` in `<head>`, so the site's map CSS still wins. It keeps Leaflet's class
  names (`leaflet-container`, `leaflet-tooltip`, `leaflet-interactive` ...) because the site CSS, `placeNames()` and
  `tools/check-pages.mjs` look for them. Add a call to the engine only when a map needs it, and list it in the inventory. Match Leaflet's behaviour exactly, not
  what looks better: a tooltip sits 6 px from the layer's centre with no allowance for a circle's radius, because the
  maps pass their own offsets for that (Passage Study's `offset: [0, -6]`). Tiles: only those in view are loaded, as
  Leaflet does; `keepBuffer` is about keeping, not loading (loading a ring round the view tripled the downloads).
- **Run the whole build** (`npm run build`) before `tools/check-maps.mjs` after a page (`.astro`) change: building the
  pages alone empties the bundled scripts out of `dist/`, and every check then fails at once.
- `tools/check-pages.mjs` treats an `img` in the `kbsPaper` pane as "the map drew a background". Tiles live in that pane.
- The coast lines come from Natural Earth 1:10m, as does the land mask in the tiles, so the two line up. At zoom 12
  both are about a kilometre off the true coast.

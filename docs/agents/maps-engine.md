# Maps lane: our own tiles, place names and map engine

Working guide for whoever holds the maps lane. Progress: [maps-checklist.md](maps-checklist.md). The list of every map
call the engine answers: [maps-leaflet-inventory.md](maps-leaflet-inventory.md). The task: [../TODO.md](../TODO.md)
("Maps: our own map engine in place of Leaflet..."). The lane's other work, Biblepedia articles, has its own guide:
[biblepedia-articles.md](biblepedia-articles.md).

## Where it stands (2026-12-22)

- **All three steps are done, live and box-checked.** (1) Relief tiles we build and serve, sharp to zoom 9 across the
  Bible lands, 10 from Greece to Susa, 12 in Israel and 15 in Jerusalem. (2) 371 place names on the background.
  (3) Our own map engine, `assets/js/kbs-map.js`, runs every map on the site; Leaflet is deleted (a6fb405a8, box-checked
  at 36bf60ea0).
- **Nothing in the lane is scheduled.** What could come next is listed under "Next" in the checklist: small follow-ups
  (time-lapse labels under background names, the study-guide printed maps still cut from the old pictures), and the maps
  the apologetics plans give this lane (the finds, the religions of the world today, the first hospitals and
  universities, the Crusades), which wait until the apologist's catalogue exists and B - Mgr schedules them.

## What and why

- **2026-09-25:** CARTO's free map tiles began answering "API KEY REQUIRED" and every map on the site broke.
  Step 0 of the site plan replaced them with our own background: four relief pictures plus coast, lake and river
  lines (`scripts/build-map-base.py`, `assets/js/base-map.js`).
- **2026-12-21, David:** "add to the biblepedia roadmap to replace the leaflet with our own backend as well. also, i
  noticed that our map is low resolution when zoomed in, and has no map data for major places." Then, asked
  whether to start on sharp tiles and place names: "yes"; and to the engine plan, starting with the reader's pop-up: "yes".
- **Why it blurred:** the four pictures were sharp only to zoom 6 outside Israel (stretched 8 times by zoom 9), and to
  zoom 10 in the Levant and 13 in Jerusalem. **Why no places:** the background named only 13 seas and rivers.
- **Why our own engine:** Leaflet was 147 KB minified plus a stylesheet, loaded by three different loaders. Ours is
  48.7 KB minified (13.7 KB gzipped), answers only the calls our maps make, and ships inside the site's own bundles.

## Roles

- **B - Biblepedia** (this lane, assigned by B - Mgr 2026-12-21): builds and publishes the map files below.
- **B - Mgr:** keeps the site plan (Step 9 points here), refreshes the NOMAD box after each push.
- **N - Opt:** the NOMAD manager. Any bulk job on the box's graphics card goes through them (the tiles don't need one).
- **B - Visuals:** Biblepedia diagrams. It does not touch the map files, and this lane does not touch the diagram files.
  A diagram links to a map and never draws a second one (their guide's rule; Jerusalem's growth went to them as a schematic).
- **The apologist:** writes the content of apologetics visuals; maps among them come to this lane.

## The files

| File | What it is |
|---|---|
| `assets/js/kbs-map.js` | The map engine, exported as `KL` with Leaflet's call shapes and class names. See "The engine" below. |
| `assets/js/base-map.js` | `addBaseMap(map)`: the background every map draws first. Tile tiers (closer tiers above), coast, lakes, rivers, then place names that give way to the map's own labels. |
| `assets/css/style.css` | The base-map section: `.kbs-base-map`, `.kbs-map-name`, `.kbs-map-place`. |
| `scripts/build-map-tiles.py` | Relief tiles → `data/maps/tiles/{z}/{x}/{y}.webp`, and `tiers` + `tiles` in `data/maps/base/base.json`. TIERS sets which area is drawn at which zooms. |
| `scripts/build-map-names.py` | Place names → `places` in `base.json`, from `data/maps/places.json` (the 95 map places) and `data/maps/place-coords.json` (identified sites only). |
| `scripts/build-map-base.py` | Coast, lakes, rivers, sea and river names in `base.json`. It keeps `tiers`, `tiles`, `places` and `credit` when it rewrites the file. Its four relief pictures are no longer drawn by the site, but `tools/make-guide-maps.mjs` (study guides) still cuts printed maps from them, so they stay. |
| `tools/check-maps.mjs` | The lane's browser check (see "Checks"). |
| `tools/box-check-maps.sh` | The lane's box check (see "Checking on the box"). |

The maps themselves belong to the pages that use them, but every one draws with this engine and this background:

| Map | File | Where |
|---|---|---|
| Maps page, 19 maps | `assets/js/maps.js` | `/maps/` (and inside the Desk and the history page) |
| Time-lapse | `assets/js/timelapse-map.js` | `/maps/timelapse/`, the history page's Animated Map tab |
| Passage Study, "Where & when" | `assets/js/study-desk.js` (`_buildPeriodMap`) | the Places tab of `/study/passage/` |
| Biblepedia place and region maps | `assets/js/biblepedia.js` | place and region articles |
| Reader's place pop-up | `assets/js/reader-place.js` | tapping a place name in `/read/` |

## The engine (`assets/js/kbs-map.js`)

**Using it.** Import it and call it as you would Leaflet; the names are Leaflet's:

```js
import { KL as L } from './kbs-map.js';
import { addBaseMap } from './base-map.js';
var map = L.map(el, { zoomControl: true, attributionControl: true, scrollWheelZoom: false });
addBaseMap(map);                       // background first: tiles, coast, names; sets min zoom 1, max 15
map.setView([31.7, 35.2], 9);
L.circleMarker([lat, lon], { radius: 6, color: '#fff', fillColor: '#8c6a00', fillOpacity: .9 })
  .bindTooltip('Bethlehem', { direction: 'top', offset: [0, -6] }).addTo(map);
```

Nothing sets `window.L`, and nothing needs a script tag or a stylesheet: the engine adds its own base styles as the first
`<style>` in `<head>`, so the site's map CSS always wins. `el._kbsMap` is the map, which the checks use.

**What is in it**, top to bottom: geometry (`Point`, `LatLng`, `LatLngBounds`, Web Mercator `project`/`unproject` at
256·2^zoom); events (`on`/`off`/`once`/`fire`); `DomUtil` and `DomEvent` (the parts our controls use); the base CSS;
layers (`TileLayer`, `ImageOverlay`, `Marker` with `DivIcon`, `Polyline`, `Polygon`, `CircleMarker`, `LayerGroup`); renderers
(SVG, one per pane, which the browser hit-tests; canvas, for many plain lines such as the coast); tooltips and pop-ups;
controls (zoom bar, attribution, `Control.extend`); the map (panes, view, animation, layers, pointer/pinch/wheel/keyboard
input); and the public `KL` object at the bottom.

**How the view works.** Layer points are projected pixels minus `_pixelOrigin`; the map pane is moved by a CSS transform
(`_pos`) while dragging, and container point = layer point + `_pos`. `_resetView(center, zoom)` draws every layer again;
after a drag, `_afterMove` redraws the vectors and asks the tiles for what came into view. Zoom animation (and `flyTo`) is a
CSS scale of the map pane, drawn again at the nearest whole zoom whenever the scale leaves 0.52-1.9. Zooms are whole numbers.

**Changing it.** Add a call only when a map needs it, add it to the inventory, and match Leaflet's behaviour exactly, not
what looks better: the pages were written against Leaflet and pass their own offsets and options for it. Then run the
checks below; `tools/check-maps.mjs` covers every map.

## Doing one piece, start to finish

1. Work in the worktree `kbs-subjects` (branch `biblepedia-subjects`), never in the main clone (`Seriousd6.github.io`, read only).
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
5. **Engine or a map's code:** edit, then `npm run build` (the whole build, see Gotchas) and run the checks.
6. Before every push: `npm run build`, then `node tools/check-pages.mjs` (all pages must pass), then
   `python -X utf8 scripts/build-offline-manifest.py --check`. All three must pass.
7. Commit by name (never `git add -A`). Rebase on `origin/master`. The offline list (`data/offline-manifest.json`)
   conflicts on almost every rebase: take origin's copy, regenerate it, and commit it last. Master moves every few minutes;
   if other sessions' commits land while the checks run, rebase and run them again before pushing. Push master, keep the
   checklist current in the same push, send B - Mgr the commit, and check the box once they report the refresh done.

## Checks

- **`tools/check-maps.mjs`**, the lane's browser check. Serve the built site with `node tools/check-pages.mjs --serve 4401`
  in one shell (run in the background; stop it afterwards), then `node tools/check-maps.mjs http://127.0.0.1:4401`.
  About 4 minutes, 24 checks, screenshots in `tools/out/` (git-ignored; look at them). It covers:
  - the background on the Maps page at six views from zoom 5 to 14: tiles load, key places are named;
  - the Maps page: no Leaflet, all 19 maps draw with the legend top right, a city opens its panel, the World Ages picker
    sits top left and steps, `?focus=` flies to the place with a ring;
  - the reader's pop-up (Bethlehem): tiles, its label, a neighbour's name on hover, drag, the + button;
  - Biblepedia's place map (pop-up) and region map (hover name);
  - Passage Study's Places tab on Romans 1: empires, the place of writing, a hover name above its dot;
  - the time-lapse: play moves time, shapes and figures show, a place's hover box;
  - no page errors. If it crashes, it prints the results so far and the error.
- **`tools/check-pages.mjs`**, the site-wide check, also guards the maps: every `.leaflet-container` must be a
  `.kbs-base-map`, an `img` must have loaded in its `kbsPaper` pane ("the map drew a background"), and the credit must name
  Natural Earth. Its Desk test checks that a linked reader's places show on the Desk's map.
- **Speed** (only when the engine's drawing changes): the time-lapse at phone size with the processor slowed 4x (DevTools
  protocol `Emulation.setCPUThrottlingRate`), 5 s of play, counting frames. The numbers from the Leaflet comparison are in
  the checklist; most of the time is the browser painting, not our code.

## Checking on the box

After B - Mgr reports the refresh done, from the PC (see the nomad-box skill for why it is done this way):

```sh
export MSYS_NO_PATHCONV=1
wsl -d nomad -u root -- bash -c "cat > /root/box-check-maps.sh" < tools/box-check-maps.sh
wsl -d nomad -u root -- sh /root/box-check-maps.sh
```

It checks over HTTP that the map pages answer, the tiles and map data are served, every map script imports the chunk
holding the engine, and Leaflet is gone; it ends `== OK` or counts the problems. Then compare the engine chunk name it prints
(`base-map-XXXX.js`) with `ls dist/assets/js | grep base-map` in your own build of the same commit: the name is a hash of
the content, so the same name means the box has exactly your engine. Report the result to B - Mgr.

## Gotchas

- **Public domain only.** Relief comes from ETOPO1, GMTED2010 and SRTM through the Terrain Tiles open data set. Over
  Europe and Turkey, from zoom 9 up, Terrain Tiles mixes in EU-DEM, which asks for attribution. The build then reads
  that whole block one zoom lower and enlarges it (never tile by tile, which left seams at every tile edge). The build
  stops if a tile names no source.
- **Parallel downloads:** several blocks share parent tiles. Fetches run 8 at a time; a half-written cache file once
  broke a read. If a `.png` in the cache won't open, delete it and its `.txt` and rerun.
- **Disputed places stay off the background.** Only `conf: identified` places from place-coords are named, so a guess
  is never shown as known. Place coordinates come from OpenBible.info (CC BY 4.0), credited in the map's attribution.
- **Names are drawn, not clickable.** The maps' own markers and tooltips sit above them. `placeNames()` reads what the map
  draws itself (visible marker icons, permanent tooltips, circle markers under 30 px) before placing any name, and runs again
  120 ms after a layer is added or removed. It does not rerun when a map fades its labels in or out (the time-lapse does),
  so those can overlap a background name. If a name you expect is missing, it was blocked: the map labels that place
  itself, or a more important name or marker is in the way on both sides.
- **Offline:** zoom 0-6 tiles are in the Maps category, zoom 7 and up in "Close-up maps" (`scripts/build-offline-manifest.py`).
  Keep the tiles in an offline category of their own, so readers choose whether to download them (B - Mgr, 2026-12-21).
- **Leaflet's class names stay.** The engine names its elements as Leaflet did (`leaflet-container`, `leaflet-tooltip`,
  `leaflet-interactive` ...) because the site CSS, `placeNames()` and `tools/check-pages.mjs` look for them. Renaming them
  breaks all three.
- **Match Leaflet, found the hard way:** a tooltip sits 6 px from the layer's centre with no allowance for a circle's radius
  (the maps pass their own offsets, such as Passage Study's `offset: [0, -6]`); tiles load only what is in view
  (`keepBuffer` is about keeping, not loading; loading a ring round the view tripled the downloads); classes made with
  `Control.extend` take their options in `initialize` (without it the legend and the World Ages picker lost their corners).
- **Run the whole build** (`npm run build`) before `tools/check-maps.mjs` after a page (`.astro`) change: building the
  pages alone empties the bundled scripts out of `dist/`, and every check then fails at once.
- **Screenshots can mislead.** A clip taken just after scrolling can cut the edge of a map (twice it looked as if the credit
  line ran off the map). Measure with `getBoundingClientRect()` before changing CSS.
- **Step mode in the time-lapse** stops play at the next event not yet shown, which can be earlier than a scrubbed time, so
  "time moved" is the test, not "time went forward".
- The coast lines come from Natural Earth 1:10m, as does the land mask in the tiles, so the two line up. At zoom 12
  both are about a kilometre off the true coast.

# Maps lane checklist

Guide: [maps-engine.md](maps-engine.md). One line per piece: picked, built, live (commit), checked on the box.

## Step 1: our own relief tiles

- [x] Picked: David, 2026-12-21 ("yes" to sharp tiles and place names first)
- [x] Tile builder `scripts/build-map-tiles.py`, public-domain fallback per block (2026-12-21)
- [x] Full build written to `data/maps/tiles/` (tiers: globe 0-3, world 4-6, lands 7-9, core 10, levant 11-12, jerusalem 13-15): 12,120 tiles, 40.5 MB (2026-12-21)
- [x] `base-map.js` draws the tiers (2026-12-21). The old relief pictures are no longer drawn, but stay for `tools/make-guide-maps.mjs` (study-guide printed maps) until that tool cuts from the tiles
- [x] Tiles in their own offline category: "Close-up maps" (zoom 7 up); zoom 0-6 (about 1 MB) stay with Maps so every map has a background offline
- [x] Live 011f79924 (2026-12-21) · box checked at 3d8215db2 (2026-12-21)

## Step 2: place names on the background

- [x] Names builder `scripts/build-map-names.py` (371 names: 21 from the widest views, the rest by zoom)
- [x] Names drawn and kept apart in `base-map.js`. A name the map shows itself is left out; a place the map marks gets its name beside the marker, with no second dot; a name blocked on the right tries the left (2026-12-21)
- [x] Live 011f79924 (2026-12-21) · box checked at 3d8215db2 (2026-12-21)

## Step 3: our own map engine in place of Leaflet

- [x] List everything the five map users call on Leaflet: [maps-leaflet-inventory.md](maps-leaflet-inventory.md) (2026-12-21), with the plan
- [x] Engine `assets/js/kbs-map.js` (2026-12-21): pan and zoom (mouse, touch, keyboard), tiles, markers, routes, regions,
      tooltips, popups, controls. 48.7 KB minified, 13.7 KB gzipped (Leaflet: 147 KB minified); aim was 40 KB
- [ ] Move each user over and check it:
  - [x] Reader place pop-up (`reader-place.js`), checked by `tools/check-maps.mjs` (tiles, label, hover name, drag, + button)
  - [x] Biblepedia location maps (`biblepedia.js`): the place map and the region map, checked by `tools/check-maps.mjs`
        (tiles, dots, the place pop-up, a region hover name)
  - [x] Passage Study (`study-desk.js`): the "Where & when" map in its Places tab; its own Leaflet loader is gone.
        Checked by `tools/check-maps.mjs` (Romans 1: empires, the place of writing, a hover name above its dot)
  - [x] Maps page (`maps.js`): the page no longer loads leaflet.js or leaflet.css. Checked by `tools/check-maps.mjs`
        (all 19 maps draw, the legend top right, a city's detail panel, the World Ages picker, `?focus=`)
  - [ ] Time-lapse (`timelapse-map.js`): the engine's vectors are SVG; check its speed on a phone before moving it
- [ ] Delete the Leaflet files (`assets/vendor/leaflet/`, and `assets/js/leaflet-loader.js`, which nothing imports since the Biblepedia move)
- [ ] Live (commit) · box checked

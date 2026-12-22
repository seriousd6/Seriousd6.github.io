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
- [x] Move each user over and check it:
  - [x] Reader place pop-up (`reader-place.js`), checked by `tools/check-maps.mjs` (tiles, label, hover name, drag, + button)
  - [x] Biblepedia location maps (`biblepedia.js`): the place map and the region map, checked by `tools/check-maps.mjs`
        (tiles, dots, the place pop-up, a region hover name)
  - [x] Passage Study (`study-desk.js`): the "Where & when" map in its Places tab; its own Leaflet loader is gone.
        Checked by `tools/check-maps.mjs` (Romans 1: empires, the place of writing, a hover name above its dot)
  - [x] Maps page (`maps.js`): the page no longer loads leaflet.js or leaflet.css. Checked by `tools/check-maps.mjs`
        (all 19 maps draw, the legend top right, a city's detail panel, the World Ages picker, `?focus=`)
  - [x] Time-lapse (`timelapse-map.js`): the page no longer loads Leaflet. Speed at phone size with the processor slowed 4x,
        5 s of play: our engine 271-274 frames with 3-4 stalls of 67-217 ms, Leaflet 276-280 frames with 2-3 stalls of 67-200 ms
        (the stalls are painting in the test browser, which has no graphics card). Checked by `tools/check-maps.mjs` (play,
        shapes and figures shown, a place's hover box)
- [x] Delete the Leaflet files: `assets/vendor/leaflet/` and `assets/js/leaflet-loader.js` (2026-12-21); `base-map.js` draws with our engine only
- [x] Live a6fb405a8 (2026-12-21) · box checked at 36bf60ea0 (2026-12-22), Leaflet's file answers 404 there

Earlier pieces, each live and box-checked: engine and reader pop-up 03c57c108, Biblepedia 6517a2bfe, Passage Study
3daddffb9, Maps page cdc3d05c1. The box check is now a script in the repo: `tools/box-check-maps.sh` (2026-12-22, run OK).

## Next (nothing scheduled; ask B - Mgr before starting any)

- [ ] **Time-lapse labels under background names.** `placeNames()` in `base-map.js` reruns only when layers are added or
      removed; the time-lapse fades its tribe and kingdom labels with `setOpacity`, so a background name can sit on one
      ("United Kingdom" over Samaria, seen 2026-12-21). Fix: rerun on the time-lapse's opacity changes too, throttled. Not yet
      compared with how it looked under Leaflet.
- [ ] **Study-guide printed maps** (`tools/make-guide-maps.mjs`, B - Reader's lane) still cut from the old relief pictures
      (`data/maps/base/levant.webp`, `jerusalem.webp`). Offer that lane a cut from the tiles; the four pictures and
      `build-map-base.py`'s code for them can go once nothing reads them.
- [ ] **Jerusalem's background name** gives way at wide zooms on the Holy Land map, where the map's own marker label
      covers it; check whether the map names it itself at every zoom.
- [ ] **Engine size:** 48.7 KB minified against an aim of 40 KB. Only worth trimming if a page's weight becomes a problem.
- [ ] **Apologetics maps** (docs/plans/apologetics-visualizations.md, "Maps go to the maps lane"): the finds (from the
      Phase 16 catalogue, filtered by period and book), the religions of the world today, the first hospitals and
      universities, the Crusades in their setting. The finds catalogue is to be agreed with this lane and B - Visuals before
      it starts (apologetics-further-sections.md, Phase 16). None is scheduled: the first edition has no maps.

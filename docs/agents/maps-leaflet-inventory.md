# Maps step 3: what the site used from Leaflet, and the plan to replace it

**Done 2026-12-21.** Every map runs on `assets/js/kbs-map.js`, and Leaflet's files are deleted. This page is kept as the
list of calls the engine must keep answering; add a call here when a map starts to use one.

Taken 2026-12-21 from the code (counts are call sites). Guide: [maps-engine.md](maps-engine.md); progress:
[maps-checklist.md](maps-checklist.md).

## Where Leaflet is used

Leaflet 1.x is self-hosted in `assets/vendor/leaflet/` (leaflet.js 148 KB, leaflet.css 15 KB). It is loaded by
`assets/js/leaflet-loader.js` (Biblepedia, the reader), by `study-desk.js` (its own loader), and by the `<script>` tags in
`src/pages/maps/index.astro` and `src/pages/maps/timelapse/index.astro`.

| User | File | Maps | What it draws | How hard |
|---|---|---|---|---|
| Reader place pop-up | `reader-place.js` | 1 | one place: circle marker with a permanent tooltip, others with hover tooltips | small |
| Biblepedia location maps | `biblepedia.js` | 2 | circle markers, a region polygon, a marker, 2 popups | small |
| Passage Study places | `study-desk.js` | 1 or more | circle markers, markers with symbol icons, a route, a region, fitBounds | medium |
| Maps page | `maps.js` | 1 | 16 maps: region polygons with click and sticky tooltips, region labels, cities with click, routes, two custom controls (legend, age picker), flyTo, getBoundsZoom | large |
| Time-lapse | `timelapse-map.js` | 1 | animated routes and markers: setStyle, setOpacity, setLatLng(s); mousemove tooltips by hit-testing; flyTo | large |
| Background | `base-map.js` | all | tile tiers, coast/lake/river lines on a canvas, names as markers in their own panes | (ours) |

## The calls, all of them

- **Constructors:** `L.map`, `L.tileLayer`, `L.imageOverlay` (old pictures, unused once tiers exist), `L.marker` + `L.divIcon`,
  `L.circleMarker`, `L.polyline`, `L.polygon`, `L.layerGroup`, `L.canvas`, `L.latLng`, `L.latLngBounds` (+ `.extend`),
  `L.point`, `L.Control.extend` with `L.DomUtil.create` and `L.DomEvent.disableClickPropagation/disableScrollPropagation`.
- **Map options:** `zoomControl`, `attributionControl`, `scrollWheelZoom: false` (all small maps).
- **Map methods:** `setView` (11), `fitBounds` (7, with padding and maxZoom), `flyTo` (5, with duration), `getBoundsZoom` (1),
  `getZoom`, `getCenter`, `getBounds`, `invalidateSize` (7), `whenReady`, `remove` (2), `createPane`/`getPane`, `getContainer`,
  `setMinZoom`/`setMaxZoom`, `addLayer`/`removeLayer`/`hasLayer`, `project`, `containerPointToLayerPoint`,
  `latLngToContainerPoint`, `getPixelOrigin`, `attributionControl.addAttribution`.
- **Layer methods:** `addTo` (32), `bindTooltip` (12: hover, `permanent`, `sticky`, `direction`, `offset`, `className`),
  `openTooltip`, `bindPopup` (2), `setStyle` (8), `setOpacity` (5), `setLatLng`, `setLatLngs`, `bringToFront`, `getElement`,
  `getLatLng`, `distanceTo`.
- **Events:** `click` (5), `mouseover`/`mousemove`/`mouseout` (7, the time-lapse's hit-testing), and on the map
  `zoomend`, `viewreset`, `layeradd`, `layerremove`, `mousemove`, `mouseout`; `e.originalEvent`.
- **Path options:** `color`, `weight`, `opacity`, `fillColor`, `fillOpacity`, `dashArray`, `lineCap`, `lineJoin`, `radius`,
  `interactive`, `pane`, `renderer`, `smoothFactor`.
- **Not used** (so not needed): popups beyond two, GeoJSON, wrapping across the date line, panInside, layer controls, the
  scale control, retina tiles, marker dragging, max bounds.

## Plan

**Recommendation: our own engine with the same call shapes** (`assets/js/kbs-map.js`, for the calls listed above and
nothing more). Built 2026-12-21. It is exported as `KL`, not set as `window.L`, because a page can hold both engines
while maps move (the Desk); a map moves over by importing `KL` and using it where it used `window.L`, so every step
is small and can be checked on its own. A new, different API would mean rewriting over 4,300 lines of map code (maps.js, timelapse-map.js, reader-place.js, and the map parts of study-desk.js and biblepedia.js) at once.

What the engine needs, in the order it is built:

1. **View and projection:** Web Mercator like Leaflet's, zoom 1-15, `setView`/`fitBounds`/`getBoundsZoom`/`flyTo` (eased
   zoom and pan), `invalidateSize`, `project`/`latLngToContainerPoint` and the rest.
2. **Moving the map:** drag with the pointer (mouse, touch, pen), pinch and the wheel (off where `scrollWheelZoom: false`),
   double-click or double-tap to zoom, keyboard (arrow keys pan, + and - zoom; the map is focusable and says so).
3. **Tiles:** our tiers with `minNativeZoom`/`maxNativeZoom`/`bounds`, kept as `img` in the `kbsPaper` pane so
   `tools/check-pages.mjs` still sees a background.
4. **Vectors (built as SVG per pane, which the browser hit-tests; a canvas renderer for plain lines such as the coast):** polylines, polygons, circle markers with every path option above, `setStyle`,
   `setLatLngs`, `bringToFront`, and hit-testing for click and hover (the time-lapse relies on it).
5. **DOM markers:** `divIcon` markers (`iconSize`, `iconAnchor`, `className`, html), `setLatLng`, `setOpacity`, `getElement`.
6. **Tooltips and popups:** hover, sticky and permanent tooltips with direction and offset; the two popups.
7. **Controls:** zoom buttons, attribution, and `Control.extend` with position for the legend and the age picker.
8. **Events:** the list above, on layers and on the map.

**Order of moving over:** the reader's place pop-up, the Biblepedia location maps, Passage Study, the Maps page, then
the time-lapse. After each: `tools/check-maps.mjs`, `tools/check-pages.mjs`, and a look on a phone width. Leaflet's
files are deleted only when nothing loads them, and the engine's size is weighed against Leaflet's 163 KB (aim: under 40 KB).

**Risks:** touch gestures on phones (pinch, and a drag that must not scroll the page), the time-lapse's animation speed
on a weak phone or the box's browser, and styles that come from leaflet.css today (marker panes, tooltips, controls),
which move into our own CSS.

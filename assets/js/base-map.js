/* base-map.js — our own map background, shared by every map on the site.
 *
 * Replaces CARTO's tiles, which stopped loading without a key on 2026-09-25. Relief tiles of our own,
 * drawn for each zoom (data/maps/tiles/, in tiers: the whole world, then ever closer round the lands of
 * the Bible, Israel and Jerusalem), with coast, lakes, rivers, seas and place names drawn over them as
 * lines and text, so they stay sharp. Nothing here comes from another server, so maps work offline too.
 *
 * CHANGE? Tiles: scripts/build-map-tiles.py (TIERS). Place names: scripts/build-map-names.py. Coast,
 *   lakes, rivers and sea names: scripts/build-map-base.py. This module only reads base.json.
 * VERIFY: /maps/#holy-land shows hills, the Jordan and the Salt Sea; zoom in on /maps/#jerusalem and
 *   the Kidron and Hinnom valleys appear. tools/check-pages.mjs fails if a map draws no background.
 */
'use strict';

import { _resolve } from './core.js';
import { KL } from './kbs-map.js';

var _ROOT = _resolve('../../data/maps/base/');
var _data = null;

function _load() {
  if (_data) return _data;
  _data = fetch(_ROOT + 'base.json')
    .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error('base map ' + r.status)); })
    .catch(function (e) { _data = null; throw e; });
  return _data;
}

// [lat, lon, dlat, dlon, ...] in ten-thousandths of a degree → [[lat, lon], ...]
function _unpack(q) {
  var out = [], a = 0, b = 0;
  for (var i = 0; i < q.length; i += 2) { a += q[i]; b += q[i + 1]; out.push([a / 1e4, b / 1e4]); }
  return out;
}

function _viewKey(z, b) {
  var sw = b.getSouthWest(), ne = b.getNorthEast();
  return [z, sw.lat.toFixed(4), sw.lng.toFixed(4), ne.lat.toFixed(4), ne.lng.toFixed(4)].join(' ');
}

export function addBaseMap(map) {
  var L = KL;   // our own map engine (kbs-map.js); Leaflet is gone
  map.setMinZoom(1);           // the globe sheet covers the whole world, so world-wide maps can zoom out
  map.setMaxZoom(15);          // the closest tiles are zoom 15
  map.getContainer().classList.add('kbs-base-map');

  var paper = map.createPane('kbsPaper'), ink = map.createPane('kbsInk'), names = map.createPane('kbsNames');
  paper.style.zIndex = 200; ink.style.zIndex = 210; names.style.zIndex = 220;
  [paper, ink, names].forEach(function (p) { p.style.pointerEvents = 'none'; });

  return _load().then(function (d) {
    if (!map.getPane('kbsPaper')) return;     // the map was removed while the file loaded
    map.attributionControl && map.attributionControl.addAttribution(d.credit);

    // each tier is drawn from its first zoom on, and stretched past its last; closer tiers lie above
    (d.tiers || []).forEach(function (t, i) {
      L.tileLayer(_ROOT + d.tiles, { pane: 'kbsPaper', bounds: L.latLngBounds(t.bounds), minZoom: t.zooms[0], maxZoom: 15,
        minNativeZoom: t.zooms[0], maxNativeZoom: t.zooms[1], noWrap: true, zIndex: i + 1, keepBuffer: 1, className: 'kbs-tile' }).addTo(map);
    });
    var sheets = (d.tiers ? [] : d.sheets || []).map(function (s) {
      return { from: s.from, layer: L.imageOverlay(_ROOT + s.file, s.bounds, { pane: 'kbsPaper', interactive: false, alt: '' }) };
    });
    var pen = L.canvas({ pane: 'kbsInk', padding: 0.3 });
    function line(qs, color, weight, opacity) {   // qs: one packed line, or a list of them
      return L.polyline(typeof qs[0] === 'number' ? _unpack(qs) : qs.map(_unpack), { renderer: pen, pane: 'kbsInk', interactive: false, color: color, weight: weight, opacity: opacity, smoothFactor: 1 });
    }
    // The coast, the lakes and each kind of river are one layer each, of many lines: adding about 1,300
    // layers one by one froze a page for a third of a second on a slow phone (the Jerusalem article).
    line(d.coast, '#6f95a6', 1, 0.9).addTo(map);
    if (d.lakes.length) L.polygon(d.lakes.map(_unpack), { renderer: pen, pane: 'kbsInk', interactive: false, color: '#6f95a6', weight: 1, fillColor: '#bed3db', fillOpacity: 1 }).addTo(map);
    var riverSets = {};
    d.rivers.forEach(function (r) {
      var from = r[0] <= 2 ? 0 : r[0] <= 5 ? 5 : 7, weight = r[0] <= 3 ? 1.6 : 1.1, k = from + ' ' + weight;
      (riverSets[k] = riverSets[k] || { from: from, weight: weight, lines: [] }).lines.push(r[1]);
    });
    var rivers = Object.keys(riverSets).map(function (k) { var x = riverSets[k]; return { from: x.from, layer: line(x.lines, '#7fa6b8', x.weight, 0.95) }; });
    var labels = d.labels.map(function (l) {
      return { from: l[3], to: l[4], layer: L.marker([l[1], l[2]], { pane: 'kbsNames', interactive: false, keyboard: false,
        icon: L.divIcon({ className: 'kbs-map-name', html: '<span>' + l[0] + '</span>', iconSize: [0, 0] }) }) };
    });

    // place names: [name, lat, lon, first zoom, last zoom, kind, rank], most important first; a name that
    // would overlap one already placed at this zoom is left out
    var places = (d.places || []).map(function (p) {
      var big = p[6] >= 2000;
      return { p: p, w: p[0].length * (p[5] === 'region' ? 10.5 : big ? 7.6 : p[5] === 'site' ? 6.2 : 6.8) + (p[5] === 'region' ? 0 : 10), layer: null };
    });
    // What the map draws itself comes first: its region names, its labels and its small markers. A background
    // name it already shows is left out, and no background name is drawn over one of its markers.
    function theirs() {
      var c = map.getContainer(), cr = c.getBoundingClientRect(), o = map.getPixelOrigin(), dots = [], boxes = [], names = {};
      var abs = function (r) {
        var a = map.containerPointToLayerPoint([r.left - cr.left, r.top - cr.top]).add(o);
        return [a.x, a.y, a.x + r.width, a.y + r.height];
      };
      c.querySelectorAll('.leaflet-marker-icon:not(.kbs-map-place), .leaflet-tooltip-permanent').forEach(function (el) {
        var r = el.getBoundingClientRect(), t = (el.textContent || '').trim().toLowerCase();
        if (!r.width || getComputedStyle(el).visibility === 'hidden' || getComputedStyle(el).opacity === '0') return;
        if (t) names[t] = 1;
        if (r.width < 400) boxes.push(abs(r));
      });
      c.querySelectorAll('.leaflet-overlay-pane path.leaflet-interactive').forEach(function (el) {
        var r = el.getBoundingClientRect();
        if (r.width && r.width < 30 && r.height < 30) { var b = abs(r); boxes.push(b); dots.push(b); }
      });
      return { names: names, boxes: boxes, dots: dots };
    }
    // Only the names in or near the view are placed (and again after a pan): placing all of them made a
    // marker for every Bible place on each map, most of them far off the edge.
    var placedFor = '';
    function placeNames() {
      var z = map.getZoom(), view = map.getBounds().pad(0.5);
      placedFor = _viewKey(z, view);
      var th = theirs(), taken = th.boxes.slice();
      var hit = function (box) { return taken.some(function (b) { return box[0] < b[2] && b[0] < box[2] && box[1] < b[3] && b[1] < box[3]; }); };
      places.forEach(function (x) {
        var p = x.p, on = z >= p[3] && z <= p[4] && view.contains([p[1], p[2]]) && !th.names[p[0].toLowerCase()], dotted = true, shift = 0;
        if (on) {
          var q = map.project([p[1], p[2]], z), reg = p[5] === 'region';
          var mine = reg ? [] : th.dots.filter(function (b) { return Math.abs((b[0] + b[2]) / 2 - q.x) < 16 && Math.abs((b[1] + b[3]) / 2 - q.y) < 16; });
          if (mine.length) taken = taken.filter(function (b) { return mine.indexOf(b) < 0; });
          dotted = !mine.length;
          var r0 = mine.length ? Math.max.apply(null, mine.map(function (b) { return b[2]; })) : q.x + 5;
          var l0 = mine.length ? Math.min.apply(null, mine.map(function (b) { return b[0]; })) : q.x - 5;
          // a city's name goes right of its dot (or of the map's own marker), else left of it; a land's is centred
          var tries = reg ? [[[q.x - x.w / 2 - 4, q.y - 10, q.x + x.w / 2 + 4, q.y + 10], 0]]
                          : [[[r0 - (dotted ? 10 : 0), q.y - 9, r0 + x.w - (dotted ? 6 : 0), q.y + 9], dotted ? 0 : Math.round(r0 - q.x + 3)],
                             [[l0 - x.w + (dotted ? 6 : 0), q.y - 9, l0 + (dotted ? 10 : 0), q.y + 9], -Math.round(q.x - l0 + (dotted ? 1 : 3))]];
          var ok = tries.filter(function (t) { return !hit(t[0]); })[0];
          on = !!ok;
          if (ok) { taken.push(ok[0]); shift = ok[1]; }
          taken = taken.concat(mine);
        }
        if (x.layer && (x.dotted !== dotted || x.shift !== shift)) { map.removeLayer(x.layer); x.layer = null; }
        x.dotted = dotted; x.shift = shift;
        if (on && !x.layer) {
          x.layer = L.marker([p[1], p[2]], { pane: 'kbsNames', interactive: false, keyboard: false,
            icon: L.divIcon({ className: 'kbs-map-place is-' + p[5] + (p[6] >= 2000 ? ' is-great' : '') + (dotted ? '' : ' is-marked'), iconSize: [0, 0],
              html: (p[5] === 'region' || !dotted ? '' : '<i></i>') + '<span' + (shift > 0 ? ' style="left:' + shift + 'px"' : shift < 0 ? ' style="left:auto;right:' + (-shift) + 'px"' : '') + '>' + p[0] + '</span>' }) });
        }
        if (x.layer) {
          if (on && !map.hasLayer(x.layer)) x.layer.addTo(map);
          else if (!on && map.hasLayer(x.layer)) map.removeLayer(x.layer);
        }
      });
    }

    var all = sheets.concat(rivers, labels);
    function sync() {
      var z = map.getZoom();
      if (z === undefined) return;
      all.forEach(function (x) {
        var on = z >= x.from && (x.to === undefined || z <= x.to);
        if (on && !map.hasLayer(x.layer)) x.layer.addTo(map);
        else if (!on && map.hasLayer(x.layer)) map.removeLayer(x.layer);
      });
      // later sheets are more detailed; keep them above the earlier ones whatever order they arrived in
      sheets.forEach(function (x) { if (map.hasLayer(x.layer)) x.layer.bringToFront(); });
      placeNames();
    }
    map.on('zoomend viewreset', sync);
    // the map's own layers come and go (another map chosen, a route shown): place the names again once they settle
    var again = null;
    map.on('layeradd layerremove', function (e) {
      var pane = e.layer && e.layer.options && e.layer.options.pane;
      if (pane === 'kbsNames' || pane === 'kbsInk' || pane === 'kbsPaper') return;   // the background's own layers
      clearTimeout(again); again = setTimeout(placeNames, 120);
    });
    map.on('moveend', function () {
      clearTimeout(again);
      again = setTimeout(function () {
        if (_viewKey(map.getZoom(), map.getBounds().pad(0.5)) !== placedFor) placeNames();
      }, 120);
    });
    map.whenReady(sync);
  }).catch(function (e) {
    if (window.console) console.error('[base-map]', e.message || e);
  });
}

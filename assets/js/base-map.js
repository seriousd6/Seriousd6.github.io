/* base-map.js — our own map background, shared by every Leaflet map on the site.
 *
 * Replaces CARTO's tiles, which stopped loading without a key on 2026-09-25. Three relief pictures
 * (the biblical world, the land of Israel, Jerusalem) with coast, lakes, rivers and a few sea and
 * river names drawn over them. Nothing here comes from another server, so maps work offline too.
 *
 * CHANGE? The files are built by scripts/build-map-base.py. A new picture needs an entry in SHEETS
 *   there and a rebuild; this module only reads base.json.
 * VERIFY: /maps/#holy-land shows hills, the Jordan and the Salt Sea; zoom in on /maps/#jerusalem and
 *   the Kidron and Hinnom valleys appear. tools/check-pages.mjs fails if a map draws no background.
 */
'use strict';

import { _resolve } from './core.js';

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

export function addBaseMap(map) {
  var L = window.L;
  map.setMinZoom(1);           // the globe sheet covers the whole world, so world-wide maps can zoom out
  map.setMaxZoom(15);          // with no tile layer Leaflet would otherwise zoom without limit
  map.getContainer().classList.add('kbs-base-map');

  var paper = map.createPane('kbsPaper'), ink = map.createPane('kbsInk'), names = map.createPane('kbsNames');
  paper.style.zIndex = 200; ink.style.zIndex = 210; names.style.zIndex = 220;
  [paper, ink, names].forEach(function (p) { p.style.pointerEvents = 'none'; });

  return _load().then(function (d) {
    if (!map.getPane('kbsPaper')) return;     // the map was removed while the file loaded
    map.attributionControl && map.attributionControl.addAttribution(d.credit);

    var sheets = d.sheets.map(function (s) {
      return { from: s.from, layer: L.imageOverlay(_ROOT + s.file, s.bounds, { pane: 'kbsPaper', interactive: false, alt: '' }) };
    });
    var pen = L.canvas({ pane: 'kbsInk', padding: 0.3 });
    function line(q, color, weight, opacity) {
      return L.polyline(_unpack(q), { renderer: pen, pane: 'kbsInk', interactive: false, color: color, weight: weight, opacity: opacity, smoothFactor: 1 });
    }
    d.coast.forEach(function (q) { line(q, '#6f95a6', 1, 0.9).addTo(map); });
    d.lakes.forEach(function (q) {
      L.polygon(_unpack(q), { renderer: pen, pane: 'kbsInk', interactive: false, color: '#6f95a6', weight: 1, fillColor: '#bed3db', fillOpacity: 1 }).addTo(map);
    });
    var rivers = d.rivers.map(function (r) { return { from: r[0] <= 2 ? 0 : r[0] <= 5 ? 5 : 7, layer: line(r[1], '#7fa6b8', r[0] <= 3 ? 1.6 : 1.1, 0.95) }; });
    var labels = d.labels.map(function (l) {
      return { from: l[3], to: l[4], layer: L.marker([l[1], l[2]], { pane: 'kbsNames', interactive: false, keyboard: false,
        icon: L.divIcon({ className: 'kbs-map-name', html: '<span>' + l[0] + '</span>', iconSize: [0, 0] }) }) };
    });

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
    }
    map.on('zoomend viewreset', sync);
    map.whenReady(sync);
  }).catch(function (e) {
    if (window.console) console.error('[base-map]', e.message || e);
  });
}

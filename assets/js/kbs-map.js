/* kbs-map.js — our own map engine, in place of Leaflet.
 *
 * It answers the calls our maps make, in the same shapes as Leaflet 1.x, and nothing more: the list is in
 * docs/agents/maps-leaflet-inventory.md. Every map on the site uses it (Leaflet itself was deleted on 2026-12-21):
 *   import { KL } from './kbs-map.js';  var map = KL.map(el, {...});
 * It keeps Leaflet's class names (leaflet-container, leaflet-pane, leaflet-marker-icon, leaflet-tooltip ...) so the
 * site's map CSS and tools/check-pages.mjs keep working, and brings its own base styles, so leaflet.css is not needed.
 *
 * Web Mercator, 256-pixel tiles, whole-number zooms. Panes are absolutely placed in a map pane that is moved by a CSS
 * transform while dragging; layers are drawn again at each zoom ("view reset") and vectors again after each move.
 * Vectors are SVG (interactive, hit-tested by the browser) unless a layer names a canvas renderer.
 *
 * VERIFY: node tools/check-maps.mjs; tools/check-pages.mjs ("a map draws a background"); drag, pinch, wheel,
 *   double-click and the arrow and +/- keys on a map; hover and tap a place for its name.
 */
'use strict';

var SVGNS = 'http://www.w3.org/2000/svg';
var R = 6378137, MAXLAT = 85.0511287798;

// ── Geometry ────────────────────────────────────────────────────────────────────────────────
function Point(x, y) { this.x = x; this.y = y; }
Point.prototype = {
  add: function (p) { return new Point(this.x + p.x, this.y + p.y); },
  subtract: function (p) { return new Point(this.x - p.x, this.y - p.y); },
  multiplyBy: function (k) { return new Point(this.x * k, this.y * k); },
  divideBy: function (k) { return new Point(this.x / k, this.y / k); },
  round: function () { return new Point(Math.round(this.x), Math.round(this.y)); },
  distanceTo: function (p) { return Math.hypot(p.x - this.x, p.y - this.y); },
  clone: function () { return new Point(this.x, this.y); }
};
function toPoint(x, y) {
  if (x instanceof Point) return x;
  if (Array.isArray(x)) return new Point(x[0], x[1]);
  if (x && typeof x === 'object') return new Point(x.x, x.y);
  return new Point(x, y);
}

function LatLng(lat, lng) { this.lat = +lat; this.lng = +lng; }
LatLng.prototype = {
  distanceTo: function (o) {
    o = toLatLng(o);
    var r = Math.PI / 180, a = Math.sin((o.lat - this.lat) * r / 2), b = Math.sin((o.lng - this.lng) * r / 2);
    var h = a * a + Math.cos(this.lat * r) * Math.cos(o.lat * r) * b * b;
    return 2 * R * Math.asin(Math.min(1, Math.sqrt(h)));
  },
  equals: function (o) { o = toLatLng(o); return Math.abs(o.lat - this.lat) < 1e-9 && Math.abs(o.lng - this.lng) < 1e-9; },
  clone: function () { return new LatLng(this.lat, this.lng); }
};
function toLatLng(a, b) {
  if (a instanceof LatLng) return a;
  if (Array.isArray(a)) return new LatLng(a[0], a[1]);
  if (a && typeof a === 'object') return new LatLng(a.lat, a.lng !== undefined ? a.lng : a.lon);
  return new LatLng(a, b);
}

function LatLngBounds(a, b) {
  this._sw = null; this._ne = null;
  if (!a) return;
  var pts = b ? [a, b] : (a instanceof LatLngBounds ? [a._sw, a._ne] : a);
  for (var i = 0; i < pts.length; i++) this.extend(pts[i]);
}
LatLngBounds.prototype = {
  extend: function (o) {
    if (!o) return this;
    if (o instanceof LatLngBounds) { if (o._sw) { this.extend(o._sw); this.extend(o._ne); } return this; }
    if (Array.isArray(o) && Array.isArray(o[0])) { for (var i = 0; i < o.length; i++) this.extend(o[i]); return this; }
    var ll = toLatLng(o);
    if (!this._sw) { this._sw = ll.clone(); this._ne = ll.clone(); }
    else {
      this._sw.lat = Math.min(this._sw.lat, ll.lat); this._sw.lng = Math.min(this._sw.lng, ll.lng);
      this._ne.lat = Math.max(this._ne.lat, ll.lat); this._ne.lng = Math.max(this._ne.lng, ll.lng);
    }
    return this;
  },
  isValid: function () { return !!this._sw; },
  getSouthWest: function () { return this._sw; }, getNorthEast: function () { return this._ne; },
  getNorthWest: function () { return new LatLng(this._ne.lat, this._sw.lng); },
  getSouthEast: function () { return new LatLng(this._sw.lat, this._ne.lng); },
  getNorth: function () { return this._ne.lat; }, getSouth: function () { return this._sw.lat; },
  getEast: function () { return this._ne.lng; }, getWest: function () { return this._sw.lng; },
  getCenter: function () { return new LatLng((this._sw.lat + this._ne.lat) / 2, (this._sw.lng + this._ne.lng) / 2); },
  pad: function (r) {
    var h = (this._ne.lat - this._sw.lat) * r, w = (this._ne.lng - this._sw.lng) * r;
    return new LatLngBounds([this._sw.lat - h, this._sw.lng - w], [this._ne.lat + h, this._ne.lng + w]);
  },
  contains: function (o) {
    if (o instanceof LatLngBounds) return this.contains(o._sw) && this.contains(o._ne);
    var ll = toLatLng(o);
    return ll.lat >= this._sw.lat && ll.lat <= this._ne.lat && ll.lng >= this._sw.lng && ll.lng <= this._ne.lng;
  },
  intersects: function (o) {
    o = toBounds(o);
    return o._ne.lat >= this._sw.lat && o._sw.lat <= this._ne.lat && o._ne.lng >= this._sw.lng && o._sw.lng <= this._ne.lng;
  }
};
function toBounds(a, b) { return a instanceof LatLngBounds ? a : new LatLngBounds(a, b); }

function project(ll, z) {
  var s = 256 * Math.pow(2, z), lat = Math.max(-MAXLAT, Math.min(MAXLAT, ll.lat)), sin = Math.sin(lat * Math.PI / 180);
  return new Point((ll.lng + 180) / 360 * s, (0.5 - Math.log((1 + sin) / (1 - sin)) / (4 * Math.PI)) * s);
}
function unproject(p, z) {
  var s = 256 * Math.pow(2, z);
  return new LatLng(Math.atan(Math.sinh(Math.PI * (1 - 2 * p.y / s))) * 180 / Math.PI, p.x / s * 360 - 180);
}

// ── Events ──────────────────────────────────────────────────────────────────────────────────
var Evented = {
  on: function (types, fn, ctx) {
    if (typeof types === 'object') { for (var k in types) this.on(k, types[k], fn); return this; }
    var ev = this._ev || (this._ev = {});
    types.split(/\s+/).forEach(function (t) { if (t) (ev[t] || (ev[t] = [])).push({ fn: fn, ctx: ctx }); });
    return this;
  },
  off: function (types, fn) {
    if (!this._ev) return this;
    if (!types) { this._ev = {}; return this; }
    var ev = this._ev;
    types.split(/\s+/).forEach(function (t) { if (ev[t]) ev[t] = fn ? ev[t].filter(function (h) { return h.fn !== fn; }) : []; });
    return this;
  },
  once: function (t, fn, ctx) {
    var self = this, w = function (e) { self.off(t, w); fn.call(ctx || self, e); };
    return this.on(t, w);
  },
  fire: function (t, data) {
    var hs = this._ev && this._ev[t];
    if (!hs || !hs.length) return this;
    var e = data || {};
    e.type = t; if (!e.target) e.target = this;
    hs.slice().forEach(function (h) { h.fn.call(h.ctx || this, e); }, this);
    return this;
  },
  listens: function (t) { return !!(this._ev && this._ev[t] && this._ev[t].length); }
};
function mix(proto, src) { for (var k in src) proto[k] = src[k]; return proto; }
function extend(Parent, props) {
  var Child = function () { if (this.initialize) this.initialize.apply(this, arguments); };
  Child.prototype = Object.create(Parent.prototype);
  Child.prototype.constructor = Child;
  if (props.options && Parent.prototype.options) props.options = mix(mix({}, Parent.prototype.options), props.options);
  mix(Child.prototype, props);
  Child.extend = function (p) { return extend(Child, p); };
  return Child;
}
function setOptions(obj, o) {
  obj.options = mix(mix({}, obj.options || {}), o || {});
  return obj.options;
}

// ── DOM helpers (Leaflet's DomUtil and DomEvent, the parts we use) ─────────────────────────
var DomUtil = {
  create: function (tag, cls, parent) { var el = document.createElement(tag); if (cls) el.className = cls; if (parent) parent.appendChild(el); return el; },
  addClass: function (el, c) { c.split(/\s+/).forEach(function (x) { if (x) el.classList.add(x); }); },
  removeClass: function (el, c) { c.split(/\s+/).forEach(function (x) { if (x) el.classList.remove(x); }); },
  setPosition: function (el, p) { el.style.transform = 'translate3d(' + p.x + 'px,' + p.y + 'px,0)'; el._kbsPos = p; }
};
var stop = function (e) { e.stopPropagation(); };
var DomEvent = {
  on: function (el, t, fn) { t.split(/\s+/).forEach(function (x) { el.addEventListener(x, fn); }); return this; },
  off: function (el, t, fn) { t.split(/\s+/).forEach(function (x) { el.removeEventListener(x, fn); }); return this; },
  stopPropagation: function (e) { e.stopPropagation(); return this; },
  preventDefault: function (e) { e.preventDefault(); return this; },
  disableClickPropagation: function (el) {
    ['click', 'dblclick', 'pointerdown', 'mousedown', 'touchstart', 'contextmenu'].forEach(function (t) { el.addEventListener(t, stop); });
    el._kbsNoMap = true;
    return this;
  },
  disableScrollPropagation: function (el) { el.addEventListener('wheel', stop); el._kbsNoMap = true; return this; }
};

// ── Base styles (what leaflet.css gave us), placed first in <head> so the site's own map CSS wins ──
var CSS = [
  '.leaflet-container{position:relative;overflow:hidden;touch-action:none;-webkit-tap-highlight-color:transparent;',
  'user-select:none;-webkit-user-select:none;font:12px/1.5 system-ui,sans-serif;background:#ddd;outline-offset:1px}',
  '.leaflet-container.leaflet-grab{cursor:grab}.leaflet-container.leaflet-dragging{cursor:grabbing}',
  '.leaflet-pane,.leaflet-tile,.leaflet-marker-icon,.leaflet-tile-container,.leaflet-pane>svg,.leaflet-pane>canvas,',
  '.leaflet-zoom-box,.leaflet-image-layer{position:absolute;left:0;top:0}',
  '.leaflet-map-pane{z-index:400;transform-origin:0 0}.leaflet-tile-pane{z-index:200}.leaflet-overlay-pane{z-index:400}',
  '.leaflet-shadow-pane{z-index:500}.leaflet-marker-pane{z-index:600}.leaflet-tooltip-pane{z-index:650}.leaflet-popup-pane{z-index:700}',
  '.leaflet-tile{width:256px;height:256px;max-width:none!important;max-height:none!important;visibility:hidden;',
  'user-select:none;-webkit-user-drag:none;image-rendering:auto}',
  '.leaflet-tile-loaded{visibility:inherit}.leaflet-image-layer{max-width:none!important}',
  '.leaflet-pane>svg,.leaflet-pane>canvas{pointer-events:none}.leaflet-pane>svg path{pointer-events:none}',
  '.leaflet-pane>svg path.leaflet-interactive,.leaflet-interactive{pointer-events:visiblePainted;pointer-events:auto;cursor:pointer}',
  '.leaflet-marker-icon{display:block;outline-offset:1px}.leaflet-div-icon{background:#fff;border:1px solid #666}',
  '.leaflet-control-container .leaflet-top,.leaflet-control-container .leaflet-bottom{position:absolute;z-index:1000;pointer-events:none}',
  '.leaflet-top{top:0}.leaflet-bottom{bottom:0}.leaflet-left{left:0}.leaflet-right{right:0}',
  '.leaflet-control{position:relative;z-index:800;pointer-events:auto;float:left;clear:both}.leaflet-right .leaflet-control{float:right}',
  '.leaflet-top .leaflet-control{margin-top:10px}.leaflet-bottom .leaflet-control{margin-bottom:10px}',
  '.leaflet-left .leaflet-control{margin-left:10px}.leaflet-right .leaflet-control{margin-right:10px}',
  '.leaflet-bar{box-shadow:0 1px 5px rgba(0,0,0,.65);border-radius:4px}',
  '.leaflet-bar a{display:block;width:30px;height:30px;line-height:30px;text-align:center;text-decoration:none;color:#000;',
  'background:#fff;border-bottom:1px solid #ccc;font:bold 18px/30px "Lucida Console",Monaco,monospace}',
  '.leaflet-bar a:first-child{border-top-left-radius:4px;border-top-right-radius:4px}',
  '.leaflet-bar a:last-child{border-bottom-left-radius:4px;border-bottom-right-radius:4px;border-bottom:none}',
  '.leaflet-bar a:hover,.leaflet-bar a:focus{background:#f4f4f4}.leaflet-bar a.leaflet-disabled{cursor:default;background:#f4f4f4;color:#bbb}',
  '.leaflet-control-attribution{background:rgba(255,255,255,.8);margin:0!important;padding:0 5px;color:#333;line-height:1.4;font-size:11px;box-sizing:border-box;max-width:100%}',
  '.leaflet-bottom.leaflet-right{max-width:100%}',
  '.leaflet-control-attribution a{color:#0078a8}',
  '.leaflet-tooltip{position:absolute;padding:6px;background:#fff;border:1px solid #fff;border-radius:3px;color:#222;',
  'white-space:nowrap;user-select:none;pointer-events:none;box-shadow:0 1px 3px rgba(0,0,0,.4)}',
  '.leaflet-tooltip.leaflet-interactive{cursor:pointer;pointer-events:auto}',
  '.leaflet-tooltip-top:before,.leaflet-tooltip-bottom:before,.leaflet-tooltip-left:before,.leaflet-tooltip-right:before{',
  'position:absolute;pointer-events:none;border:6px solid transparent;background:transparent;content:""}',
  '.leaflet-tooltip-top:before{bottom:0;left:50%;margin-left:-6px;margin-bottom:-12px;border-top-color:#fff}',
  '.leaflet-tooltip-bottom:before{top:0;left:50%;margin-left:-6px;margin-top:-12px;border-bottom-color:#fff}',
  '.leaflet-tooltip-left:before{right:0;top:50%;margin-top:-6px;margin-right:-12px;border-left-color:#fff}',
  '.leaflet-tooltip-right:before{left:0;top:50%;margin-top:-6px;margin-left:-12px;border-right-color:#fff}',
  '.leaflet-popup{position:absolute;text-align:center;margin-bottom:20px}',
  '.leaflet-popup-content-wrapper{padding:1px;text-align:left;border-radius:12px;background:#fff;color:#333;box-shadow:0 3px 14px rgba(0,0,0,.4)}',
  '.leaflet-popup-content{margin:13px 24px 13px 20px;line-height:1.3;font-size:13px;min-height:1px}',
  '.leaflet-popup-tip-container{width:40px;height:20px;position:absolute;left:50%;margin-top:-1px;margin-left:-20px;overflow:hidden;pointer-events:none}',
  '.leaflet-popup-tip{width:17px;height:17px;padding:1px;margin:-10px auto 0;transform:rotate(45deg);background:#fff;box-shadow:0 3px 14px rgba(0,0,0,.4)}',
  '.leaflet-popup-close-button{position:absolute;top:0;right:0;border:none;text-align:center;width:24px;height:24px;',
  'font:16px/24px Tahoma,Verdana,sans-serif;color:#757575;text-decoration:none;background:transparent;cursor:pointer}',
  '.leaflet-zoom-anim .leaflet-tile{will-change:transform}'
].join('');
var _styled = false;
function addStyles() {
  if (_styled || typeof document === 'undefined') return;
  _styled = true;
  var st = document.createElement('style');
  st.id = 'kbs-map-base-css';
  st.textContent = CSS;
  document.head.insertBefore(st, document.head.firstChild);
}

// ── Layers ──────────────────────────────────────────────────────────────────────────────────
function Layer() {}
mix(Layer.prototype, Evented);
mix(Layer.prototype, {
  options: { pane: 'overlayPane' },
  addTo: function (map) { map.addLayer(this); return this; },
  remove: function () { if (this._map) this._map.removeLayer(this); return this; },
  removeFrom: function (m) { if (m) m.removeLayer(this); return this; },
  getPane: function (name) { return this._map.getPane(name || this.options.pane); },
  bindTooltip: function (content, o) {
    if (this._tooltip) this.unbindTooltip();
    this._tooltip = new Tooltip(content, o, this);
    this._tooltipWire(true);
    if (this._map) this._tooltip._layerAdded();
    return this;
  },
  unbindTooltip: function () {
    if (this._tooltip) { this._tooltip.close(); this._tooltipWire(false); this._tooltip = null; }
    return this;
  },
  openTooltip: function () { if (this._tooltip && this._map) this._tooltip.open(); return this; },
  closeTooltip: function () { if (this._tooltip) this._tooltip.close(); return this; },
  toggleTooltip: function () { if (this._tooltip) this._tooltip[this._tooltip._open ? 'close' : 'open'](); return this; },
  getTooltip: function () { return this._tooltip; },
  setTooltipContent: function (c) { if (this._tooltip) this._tooltip.setContent(c); return this; },
  isTooltipOpen: function () { return !!(this._tooltip && this._tooltip._open); },
  _tooltipWire: function (on) {
    var t = this._tooltip;
    if (!t || t.options.permanent) return;
    if (!this._tipH) {
      var self = this;
      this._tipH = {
        mouseover: function (e) { if (self._tooltip) self._tooltip.open(e); },
        mousemove: function (e) { if (self._tooltip && self._tooltip.options.sticky) self._tooltip._follow(e); },
        mouseout: function () { if (self._tooltip) self._tooltip.close(); },
        click: function (e) { if (self._tooltip && e.originalEvent && e.originalEvent.pointerType === 'touch') self._tooltip.open(e); }
      };
    }
    this[on ? 'on' : 'off'](this._tipH);
  },
  bindPopup: function (content, o) { this._popup = new Popup(content, o, this); this.on('click', this._openPopupOnClick, this); return this; },
  unbindPopup: function () { if (this._popup) { this._popup.close(); this.off('click', this._openPopupOnClick); this._popup = null; } return this; },
  openPopup: function (ll) { if (this._popup && this._map) this._popup.open(ll); return this; },
  closePopup: function () { if (this._popup) this._popup.close(); return this; },
  getPopup: function () { return this._popup; },
  _openPopupOnClick: function (e) { this.openPopup(e && e.latlng); },
  // DOM events on el become layer events, with the map's coordinates
  _wireDom: function (el) {
    var self = this;
    ['click', 'dblclick', 'mouseover', 'mouseout', 'mousemove', 'contextmenu'].forEach(function (t) {
      el.addEventListener(t, function (e) {
        var m = self._map;
        if (!m) return;
        if (t === 'click' && m._clickSuppressed()) { e.stopPropagation(); return; }
        if (t === 'click' || t === 'dblclick') e.stopPropagation();
        self.fire(t, m._eventData(e));
      });
    });
  },
  _anchor: function () { return this._map.latLngToLayerPoint(this.getLatLng ? this.getLatLng() : this.getCenter()); }
});

// Tile layer: whole-number zooms, tiles in a container per display zoom; the last level stays until the new one loads.
var TileLayer = extend(Layer, {
  options: { pane: 'tilePane', tileSize: 256, minZoom: 0, maxZoom: 18, zIndex: 1, opacity: 1, className: '', bounds: null, keepBuffer: 1 },
  initialize: function (url, o) { this._url = url; setOptions(this, o); if (this.options.bounds) this.options.bounds = toBounds(this.options.bounds); },
  onAdd: function (map) {
    this._el = DomUtil.create('div', 'leaflet-layer ' + (this.options.className || ''));
    this._el.style.zIndex = this.options.zIndex;
    if (this.options.opacity < 1) this._el.style.opacity = this.options.opacity;
    this.getPane().appendChild(this._el);
    this._levels = {};
    this._reset();
  },
  onRemove: function () { this._el.remove(); this._levels = {}; },
  setZIndex: function (z) { this.options.zIndex = z; if (this._el) this._el.style.zIndex = z; return this; },
  setOpacity: function (o) { this.options.opacity = o; if (this._el) this._el.style.opacity = o; return this; },
  setUrl: function (u) { this._url = u; if (this._map) this._reset(true); return this; },
  bringToFront: function () { if (this._el) this._el.parentNode.appendChild(this._el); return this; },
  _tz: function (z) {
    var o = this.options, lo = o.minNativeZoom !== undefined ? o.minNativeZoom : o.minZoom, hi = o.maxNativeZoom !== undefined ? o.maxNativeZoom : o.maxZoom;
    return Math.max(lo, Math.min(hi, z));
  },
  _reset: function (hard) {
    var m = this._map, z = m._zoom, o = this.options;
    if (hard) { this._el.innerHTML = ''; this._levels = {}; }
    if (z < o.minZoom || z > o.maxZoom) { this._el.innerHTML = ''; this._levels = {}; this._level = null; return; }
    var cur = this._levels[z];
    if (!cur) { cur = { z: z, el: DomUtil.create('div', 'leaflet-tile-container', this._el), tiles: {} }; this._levels[z] = cur; }
    this._level = cur;
    this._el.appendChild(cur.el);   // the current level above any older one
    for (var k in this._levels) if (+k !== z) this._levels[k].stale = true;
    // older levels are placed again for the new zoom (scaled), so they fill in while the new tiles load
    for (var k2 in this._levels) {
      var lv = this._levels[k2], s = Math.pow(2, z - lv.z);
      lv.el.style.transform = lv === cur ? '' : 'translate3d(' + (-m._pixelOrigin.x) + 'px,' + (-m._pixelOrigin.y) + 'px,0) scale(' + s + ')';
      lv.el.style.transformOrigin = '0 0';
      if (lv !== cur) {
        for (var tk in lv.tiles) {   // put old tiles at their absolute place at their own zoom; the level's transform does the rest
          var t = lv.tiles[tk];
          DomUtil.setPosition(t.el, new Point(t.ax, t.ay));
        }
      }
    }
    for (var tk2 in cur.tiles) {
      var c = cur.tiles[tk2];
      DomUtil.setPosition(c.el, new Point(c.ax - m._pixelOrigin.x, c.ay - m._pixelOrigin.y));
    }
    this._update();
  },
  _update: function () {
    var m = this._map, lv = this._level;
    if (!m || !lv) return;
    var z = m._zoom, tz = this._tz(z), ts = this.options.tileSize * Math.pow(2, z - tz), n = Math.pow(2, tz);
    var b = m._pixelBounds(0);   // only what is in view, as Leaflet does (keepBuffer is about keeping, not loading)
    var x0 = Math.floor(b.min.x / ts), x1 = Math.floor(b.max.x / ts), y0 = Math.floor(b.min.y / ts), y1 = Math.floor(b.max.y / ts);
    x0 = Math.max(0, x0); y0 = Math.max(0, y0); x1 = Math.min(n - 1, x1); y1 = Math.min(n - 1, y1);
    if (this.options.bounds) {
      var bb = this.options.bounds, nw = project(bb.getNorthWest(), z), se = project(bb.getSouthEast(), z);
      x0 = Math.max(x0, Math.floor(nw.x / ts)); x1 = Math.min(x1, Math.floor((se.x - 1e-6) / ts));
      y0 = Math.max(y0, Math.floor(nw.y / ts)); y1 = Math.min(y1, Math.floor((se.y - 1e-6) / ts));
    }
    var want = {}, self = this, pending = 0;
    for (var y = y0; y <= y1; y++) for (var x = x0; x <= x1; x++) {
      var key = x + ':' + y;
      want[key] = 1;
      var t = lv.tiles[key];
      if (!t) {
        var img = DomUtil.create('img', 'leaflet-tile');
        img.alt = ''; img.setAttribute('role', 'presentation'); img.draggable = false; img.decoding = 'async';
        img.style.width = img.style.height = ts + 'px';
        t = lv.tiles[key] = { el: img, ax: x * ts, ay: y * ts, ok: false };
        img.onload = (function (tt) { return function () { tt.ok = true; tt.el.classList.add('leaflet-tile-loaded'); self._prune(); }; })(t);
        img.onerror = (function (tt) { return function () { tt.ok = true; tt.el.style.display = 'none'; self._prune(); }; })(t);
        img.src = this._url.replace('{z}', tz).replace('{x}', x).replace('{y}', y).replace('{s}', 'a');
        DomUtil.setPosition(img, new Point(t.ax - m._pixelOrigin.x, t.ay - m._pixelOrigin.y));
        lv.el.appendChild(img);
      }
      if (!t.ok) pending++;
    }
    this._want = want;
    if (!pending) this._prune();
  },
  // drop older levels once the current one has loaded, and tiles far outside the view
  _prune: function () {
    var lv = this._level;
    if (!lv) return;
    var done = Object.keys(this._want || {}).every(function (k) { return lv.tiles[k] && lv.tiles[k].ok; });
    if (done) {
      for (var k in this._levels) if (this._levels[k] !== lv) { this._levels[k].el.remove(); delete this._levels[k]; }
    }
  },
  _moveEnd: function () {
    var lv = this._level, want = this._want || {};
    if (!lv) return;
    var n = 0;
    for (var k in lv.tiles) n++;
    if (n < 400) return;   // keep a generous cache; trim only when it grows large
    for (var k2 in lv.tiles) if (!want[k2]) { lv.tiles[k2].el.remove(); delete lv.tiles[k2]; }
  }
});

// Image overlay: one picture stretched over bounds (the old relief sheets; only used without tiles).
var ImageOverlay = extend(Layer, {
  options: { pane: 'overlayPane', opacity: 1, interactive: false, alt: '' },
  initialize: function (url, bounds, o) { this._url = url; this._bounds = toBounds(bounds); setOptions(this, o); },
  onAdd: function () {
    var img = this._el = DomUtil.create('img', 'leaflet-image-layer');
    img.src = this._url; img.alt = this.options.alt; img.draggable = false;
    if (this.options.opacity < 1) img.style.opacity = this.options.opacity;
    this.getPane().appendChild(img);
    this._reset();
  },
  onRemove: function () { this._el.remove(); },
  bringToFront: function () { if (this._el) this._el.parentNode.appendChild(this._el); return this; },
  _reset: function () {
    var m = this._map, a = m.latLngToLayerPoint(this._bounds.getNorthWest()), b = m.latLngToLayerPoint(this._bounds.getSouthEast());
    DomUtil.setPosition(this._el, a);
    this._el.style.width = (b.x - a.x) + 'px'; this._el.style.height = (b.y - a.y) + 'px';
  }
});

// Div icon and marker: a DOM element at a point.
function DivIcon(o) { setOptions(this, o); }
DivIcon.prototype.options = { iconSize: [12, 12], className: 'leaflet-div-icon', html: false };
var Marker = extend(Layer, {
  options: { pane: 'markerPane', interactive: true, keyboard: true, opacity: 1, zIndexOffset: 0, title: '', alt: '' },
  initialize: function (ll, o) { this._latlng = toLatLng(ll); setOptions(this, o); if (!this.options.icon) this.options.icon = new DivIcon({}); },
  onAdd: function () {
    var o = this.options, ic = o.icon.options, el = this._el = DomUtil.create('div', 'leaflet-marker-icon ' + (ic.className || ''));
    if (ic.html) { if (typeof ic.html === 'string') el.innerHTML = ic.html; else el.appendChild(ic.html); }
    var size = ic.iconSize ? toPoint(ic.iconSize) : null, anchor = ic.iconAnchor ? toPoint(ic.iconAnchor) : size ? size.divideBy(2) : null;
    if (size) { el.style.width = size.x + 'px'; el.style.height = size.y + 'px'; }
    if (anchor) { el.style.marginLeft = (-anchor.x) + 'px'; el.style.marginTop = (-anchor.y) + 'px'; }
    if (o.interactive) { el.classList.add('leaflet-interactive'); this._wireDom(el); }
    if (o.interactive && o.keyboard) { el.tabIndex = 0; el.setAttribute('role', 'button'); }
    if (o.title) el.title = o.title;
    if (o.alt) el.setAttribute('aria-label', o.alt);
    if (o.opacity < 1) el.style.opacity = o.opacity;
    this.getPane().appendChild(el);
    this._reset();
  },
  onRemove: function () { this._el.remove(); this._el = null; },
  _reset: function () {
    if (!this._el) return;
    var p = this._map.latLngToLayerPoint(this._latlng).round();
    DomUtil.setPosition(this._el, p);
    this._el.style.zIndex = p.y + this.options.zIndexOffset;
    if (this._tooltip && this._tooltip._open) this._tooltip._place();
    if (this._popup && this._popup._open) this._popup._place();
  },
  getLatLng: function () { return this._latlng; },
  setLatLng: function (ll) { this._latlng = toLatLng(ll); if (this._map) this._reset(); return this; },
  setOpacity: function (o) { this.options.opacity = o; if (this._el) this._el.style.opacity = o; return this; },
  setZIndexOffset: function (z) { this.options.zIndexOffset = z; if (this._map) this._reset(); return this; },
  setIcon: function (ic) { this.options.icon = ic; if (this._map) { var m = this._map; this.onRemove(); this.onAdd(m); } return this; },
  getElement: function () { return this._el; },
  getIcon: function () { return this.options.icon; }
});

// Renderers: SVG (one per pane) and canvas (for many plain lines, such as the coast).
var SVGRenderer = extend(Layer, {
  options: { padding: 0.5 },
  initialize: function (o) { setOptions(this, o); this._paths = []; },
  _attach: function (map, pane) {
    if (this._svg) return;
    this._svg = document.createElementNS(SVGNS, 'svg');
    this._svg.setAttribute('pointer-events', 'none');
    this._g = document.createElementNS(SVGNS, 'g');
    this._svg.appendChild(this._g);
    map.getPane(pane).appendChild(this._svg);
    this._mapRef = map;
    this._frame();
  },
  _frame: function () {
    var m = this._mapRef, b = m._layerBounds(this.options.padding), w = b.max.x - b.min.x, h = b.max.y - b.min.y;
    DomUtil.setPosition(this._svg, b.min);
    this._svg.setAttribute('width', w); this._svg.setAttribute('height', h);
    this._svg.setAttribute('viewBox', [b.min.x, b.min.y, w, h].join(' '));
  },
  _add: function (path) {
    var el = path._el = document.createElementNS(SVGNS, 'path');
    this._g.appendChild(el);
    path._style();
    if (path.options.interactive) { el.classList.add('leaflet-interactive'); el.setAttribute('pointer-events', 'visiblePainted'); path._wireDom(el); }
    if (path.options.className) DomUtil.addClass(el, path.options.className);
  },
  _remove: function (path) { if (path._el) path._el.remove(); path._el = null; },
  _redraw: function () { this._frame(); },
  _style: function (path) {
    var el = path._el, o = path.options;
    if (!el) return;
    if (o.stroke !== false) {
      el.setAttribute('stroke', o.color); el.setAttribute('stroke-opacity', o.opacity); el.setAttribute('stroke-width', o.weight);
      el.setAttribute('stroke-linecap', o.lineCap); el.setAttribute('stroke-linejoin', o.lineJoin);
      if (o.dashArray) el.setAttribute('stroke-dasharray', o.dashArray); else el.removeAttribute('stroke-dasharray');
      if (o.dashOffset) el.setAttribute('stroke-dashoffset', o.dashOffset);
    } else el.setAttribute('stroke', 'none');
    if (o.fill) { el.setAttribute('fill', o.fillColor || o.color); el.setAttribute('fill-opacity', o.fillOpacity); el.setAttribute('fill-rule', o.fillRule || 'evenodd'); }
    else el.setAttribute('fill', 'none');
  },
  _shape: function (path) { if (path._el) path._el.setAttribute('d', path._d() || 'M0 0'); },
  _front: function (path) { if (path._el) this._g.appendChild(path._el); },
  _back: function (path) { if (path._el) this._g.insertBefore(path._el, this._g.firstChild); }
});
var CanvasRenderer = extend(Layer, {
  options: { padding: 0.3 },
  initialize: function (o) { setOptions(this, o); this._paths = []; },
  _attach: function (map, pane) {
    if (this._cv) return;
    this._cv = DomUtil.create('canvas', '', map.getPane(pane));
    this._mapRef = map;
    this._frame();
  },
  _frame: function () {
    var m = this._mapRef, b = m._layerBounds(this.options.padding), w = b.max.x - b.min.x, h = b.max.y - b.min.y, r = window.devicePixelRatio || 1;
    this._b = b;
    DomUtil.setPosition(this._cv, b.min);
    this._cv.width = Math.round(w * r); this._cv.height = Math.round(h * r);
    this._cv.style.width = w + 'px'; this._cv.style.height = h + 'px';
    this._ctx = this._cv.getContext('2d');
    this._ctx.setTransform(r, 0, 0, r, -b.min.x * r, -b.min.y * r);
  },
  _add: function (path) { this._paths.push(path); this._soon(); },
  _remove: function (path) { this._paths = this._paths.filter(function (p) { return p !== path; }); this._soon(); },
  _style: function () { this._soon(); }, _shape: function () { this._soon(); },
  _front: function (p) { this._remove(p); this._add(p); }, _back: function (p) { this._paths = [p].concat(this._paths.filter(function (q) { return q !== p; })); this._soon(); },
  _soon: function () {
    var self = this;
    if (this._raf) return;
    this._raf = requestAnimationFrame(function () { self._raf = null; self._draw(); });
  },
  _redraw: function () { this._frame(); this._draw(); },
  _draw: function () {
    var c = this._ctx, b = this._b;
    if (!c) return;
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, this._cv.width, this._cv.height); c.restore();
    this._paths.forEach(function (p) {
      var o = p.options, rings = p._rings;
      if (!rings) return;
      c.beginPath();
      if (p._isCircle) { var q = rings[0][0]; c.arc(q.x, q.y, p._radius, 0, Math.PI * 2); }
      else rings.forEach(function (r) {
        for (var i = 0; i < r.length; i++) c[i ? 'lineTo' : 'moveTo'](r[i].x, r[i].y);
        if (p._closed) c.closePath();
      });
      if (o.fill) { c.globalAlpha = o.fillOpacity; c.fillStyle = o.fillColor || o.color; c.fill(o.fillRule || 'evenodd'); }
      if (o.stroke !== false && o.weight) {
        c.globalAlpha = o.opacity; c.strokeStyle = o.color; c.lineWidth = o.weight; c.lineCap = o.lineCap; c.lineJoin = o.lineJoin;
        c.setLineDash(o.dashArray ? String(o.dashArray).split(/[ ,]+/).map(Number) : []);
        c.stroke();
      }
    });
    c.globalAlpha = 1;
    void b;
  }
});

// Paths: polyline, polygon, circle marker.
var Path = extend(Layer, {
  options: { stroke: true, color: '#3388ff', weight: 3, opacity: 1, lineCap: 'round', lineJoin: 'round', dashArray: null,
             fill: false, fillColor: null, fillOpacity: 0.2, fillRule: 'evenodd', interactive: true, smoothFactor: 1 },
  onAdd: function (map) {
    this._rend = map._rendererFor(this);
    this._rend._add(this);
    this._reset();
  },
  onRemove: function () { this._rend._remove(this); },
  _reset: function () { this._projectAll(); this._rend._shape(this); if (this._tooltip && this._tooltip._open) this._tooltip._place(); if (this._popup && this._popup._open) this._popup._place(); },
  _style: function () { this._rend._style(this); },
  setStyle: function (s) { setOptions(this, s); if (this._rend) { this._rend._style(this); if (s && (s.weight !== undefined) && this._isCircle) this._rend._shape(this); } return this; },
  bringToFront: function () { if (this._rend) this._rend._front(this); return this; },
  bringToBack: function () { if (this._rend) this._rend._back(this); return this; },
  getElement: function () { return this._el; },
  redraw: function () { if (this._map) this._reset(); return this; },
  // points closer than a pixel to the last kept one are dropped
  _ring: function (lls) {
    var m = this._map, out = [], last = null, tol = this.options.smoothFactor;
    for (var i = 0; i < lls.length; i++) {
      var p = m.latLngToLayerPoint(lls[i]);
      if (!last || i === lls.length - 1 || Math.abs(p.x - last.x) + Math.abs(p.y - last.y) >= tol) { out.push(p); last = p; }
    }
    return out;
  },
  _d: function () {
    if (!this._rings) return '';
    var self = this;
    return this._rings.map(function (r) {
      if (!r.length) return '';
      var s = 'M' + r.map(function (p) { return (Math.round(p.x * 10) / 10) + ' ' + (Math.round(p.y * 10) / 10); }).join('L');
      return self._closed ? s + 'Z' : s;
    }).join('');
  }
});
function nest(lls) {   // → array of rings of LatLng, for any depth Leaflet accepts
  if (!lls || !lls.length) return [];
  var deep = function (a) { return Array.isArray(a) && (Array.isArray(a[0]) || (a[0] && typeof a[0] === 'object' && !(a[0] instanceof LatLng) && a[0].lat === undefined)); };
  if (!Array.isArray(lls[0]) && !(lls[0] instanceof LatLng) && lls[0].lat !== undefined) return [lls.map(toLatLng)];
  if (Array.isArray(lls[0]) && typeof lls[0][0] === 'number') return [lls.map(toLatLng)];
  if (lls[0] instanceof LatLng) return [lls.slice()];
  var out = [];
  lls.forEach(function (x) { if (deep(x) || (Array.isArray(x) && Array.isArray(x[0]))) out = out.concat(nest(x)); else out.push(x.map(toLatLng)); });
  return out;
}
var Polyline = extend(Path, {
  initialize: function (lls, o) { setOptions(this, o); this._src = lls; this._ll = nest(lls); },
  _projectAll: function () { var self = this; this._rings = this._ll.map(function (r) { return self._ring(r); }); },
  getLatLngs: function () { return this._src; },
  setLatLngs: function (lls) { this._src = lls; this._ll = nest(lls); if (this._map) this._reset(); return this; },
  addLatLng: function (ll) { if (!this._ll.length) this._ll.push([]); this._ll[this._ll.length - 1].push(toLatLng(ll)); if (this._map) this._reset(); return this; },
  getBounds: function () { var b = new LatLngBounds(); this._ll.forEach(function (r) { r.forEach(function (p) { b.extend(p); }); }); return b; },
  getCenter: function () { return this.getBounds().getCenter(); },
  isEmpty: function () { return !this._ll.length || !this._ll[0].length; }
});
var Polygon = extend(Polyline, { options: { fill: true }, _closed: true });
var CircleMarker = extend(Path, {
  options: { fill: true, radius: 10 },
  _isCircle: true,
  initialize: function (ll, o) { setOptions(this, o); this._latlng = toLatLng(ll); this._radius = this.options.radius; },
  _projectAll: function () { this._rings = [[this._map.latLngToLayerPoint(this._latlng)]]; },
  _d: function () {
    var p = this._rings[0][0], r = this._radius;
    if (!r) return 'M0 0';
    return 'M' + (p.x - r) + ' ' + p.y + 'a' + r + ' ' + r + ' 0 1 0 ' + (2 * r) + ' 0a' + r + ' ' + r + ' 0 1 0 ' + (-2 * r) + ' 0';
  },
  getLatLng: function () { return this._latlng; },
  setLatLng: function (ll) { this._latlng = toLatLng(ll); if (this._map) this._reset(); return this; },
  setRadius: function (r) { this._radius = this.options.radius = r; if (this._map) this._reset(); return this; },
  getRadius: function () { return this._radius; },
  getBounds: function () { return new LatLngBounds([this._latlng]); },
  getCenter: function () { return this._latlng; }
});

// Layer group
var LayerGroup = extend(Layer, {
  initialize: function (layers, o) { setOptions(this, o); this._layers = []; (layers || []).forEach(this.addLayer, this); },
  onAdd: function (map) { this._layers.forEach(function (l) { map.addLayer(l); }); },
  onRemove: function (map) { this._layers.forEach(function (l) { map.removeLayer(l); }); },
  _reset: function () {},
  addLayer: function (l) { if (this._layers.indexOf(l) < 0) this._layers.push(l); if (this._map) this._map.addLayer(l); return this; },
  removeLayer: function (l) { this._layers = this._layers.filter(function (x) { return x !== l; }); if (this._map) this._map.removeLayer(l); return this; },
  hasLayer: function (l) { return this._layers.indexOf(l) >= 0; },
  clearLayers: function () { this._layers.slice().forEach(this.removeLayer, this); return this; },
  eachLayer: function (fn, ctx) { this._layers.slice().forEach(fn, ctx); return this; },
  getLayers: function () { return this._layers.slice(); },
  setStyle: function (s) { this._layers.forEach(function (l) { if (l.setStyle) l.setStyle(s); }); return this; },
  getBounds: function () { var b = new LatLngBounds(); this._layers.forEach(function (l) { if (l.getBounds) b.extend(l.getBounds()); else if (l.getLatLng) b.extend(l.getLatLng()); }); return b; }
});

// ── Tooltips and popups ─────────────────────────────────────────────────────────────────────
function Tooltip(content, o, layer) {
  this._content = content; this._layer = layer;
  setOptions(this, mix({ direction: 'auto', offset: [0, 0], permanent: false, sticky: false, opacity: 0.9, className: '', interactive: false }, o || {}));
}
Tooltip.prototype = {
  setContent: function (c) { this._content = c; if (this._el) this._fill(); return this; },
  getContent: function () { return this._content; },
  getElement: function () { return this._el; },
  _fill: function () {
    var c = typeof this._content === 'function' ? this._content(this._layer) : this._content;
    if (typeof c === 'string') this._el.innerHTML = c; else { this._el.innerHTML = ''; if (c) this._el.appendChild(c); }
  },
  _layerAdded: function () { if (this.options.permanent) this.open(); },
  open: function (e) {
    var m = this._layer._map;
    if (!m) return;
    if (!this._el) {
      this._el = DomUtil.create('div', 'leaflet-tooltip ' + (this.options.className || '') + (this.options.permanent ? ' leaflet-tooltip-permanent' : ''));
      this._el.setAttribute('role', 'tooltip');
      if (this.options.opacity < 1) this._el.style.opacity = this.options.opacity;
      this._fill();
    }
    if (!this._el.parentNode) m.getPane('tooltipPane').appendChild(this._el);
    this._open = true;
    if (e && e.latlng && this.options.sticky) this._at = e.latlng; else this._at = null;
    this._place();
  },
  close: function () { this._open = false; if (this._el) this._el.remove(); },
  _follow: function (e) { if (this._open && e.latlng) { this._at = e.latlng; this._place(); } },
  _place: function () {
    var m = this._layer._map, el = this._el;
    if (!m || !el) return;
    var lay = this._layer, a = this._at ? m.latLngToLayerPoint(this._at) : lay._anchor(), off = toPoint(this.options.offset);
    var dir = this.options.direction, w = el.offsetWidth, h = el.offsetHeight, r = 0;   // like Leaflet: from the centre, a 6 px gap, no radius
    if (dir === 'auto') dir = m.layerPointToContainerPoint(a).x < m.getSize().x / 2 ? 'right' : 'left';
    var p;
    if (dir === 'top') p = new Point(a.x - w / 2 + off.x, a.y - h - 6 - r + off.y);
    else if (dir === 'bottom') p = new Point(a.x - w / 2 + off.x, a.y + 6 + r + off.y);
    else if (dir === 'center') p = new Point(a.x - w / 2 + off.x, a.y - h / 2 + off.y);
    else if (dir === 'left') p = new Point(a.x - w - 6 - r + off.x, a.y - h / 2 + off.y);
    else p = new Point(a.x + 6 + r + off.x, a.y - h / 2 + off.y);
    ['top', 'bottom', 'left', 'right', 'center'].forEach(function (d) { el.classList.toggle('leaflet-tooltip-' + d, d === dir); });
    DomUtil.setPosition(el, p.round());
  }
};
function Popup(content, o, layer) {
  this._content = content; this._layer = layer;
  setOptions(this, mix({ offset: [0, 7], closeButton: true, className: '', maxWidth: 300, minWidth: 50 }, o || {}));
}
Popup.prototype = {
  setContent: function (c) { this._content = c; if (this._body) this._fill(); return this; },
  _fill: function () {
    var c = typeof this._content === 'function' ? this._content(this._layer) : this._content;
    if (typeof c === 'string') this._body.innerHTML = c; else { this._body.innerHTML = ''; if (c) this._body.appendChild(c); }
  },
  open: function (ll) {
    var m = this._layer._map, self = this;
    if (!m) return;
    if (m._popup && m._popup !== this) m._popup.close();
    m._popup = this;
    if (!this._el) {
      var el = this._el = DomUtil.create('div', 'leaflet-popup ' + (this.options.className || ''));
      var wrap = DomUtil.create('div', 'leaflet-popup-content-wrapper', el);
      this._body = DomUtil.create('div', 'leaflet-popup-content', wrap);
      this._body.style.maxWidth = this.options.maxWidth + 'px'; this._body.style.minWidth = this.options.minWidth + 'px';
      var tc = DomUtil.create('div', 'leaflet-popup-tip-container', el); DomUtil.create('div', 'leaflet-popup-tip', tc);
      if (this.options.closeButton) {
        var x = DomUtil.create('button', 'leaflet-popup-close-button', el);
        x.type = 'button'; x.setAttribute('aria-label', 'Close'); x.innerHTML = '&times;';
        x.addEventListener('click', function (e) { e.stopPropagation(); self.close(); });
      }
      DomEvent.disableClickPropagation(el); DomEvent.disableScrollPropagation(el);
      this._fill();
    }
    this._at = ll ? toLatLng(ll) : null;
    m.getPane('popupPane').appendChild(this._el);
    this._open = true;
    this._place();
    m.fire('popupopen', { popup: this });
  },
  close: function () {
    if (!this._open) return;
    this._open = false;
    if (this._el) this._el.remove();
    var m = this._layer._map;
    if (m && m._popup === this) m._popup = null;
  },
  _place: function () {
    var m = this._layer._map;
    if (!m || !this._el) return;
    var a = this._at && !this._layer.getLatLng ? m.latLngToLayerPoint(this._at) : this._layer._anchor(), off = toPoint(this.options.offset);
    var el = this._el, w = el.offsetWidth, h = el.offsetHeight;
    DomUtil.setPosition(el, new Point(Math.round(a.x - w / 2 + off.x), Math.round(a.y - h - 20 + off.y)));
  }
};

// ── Controls ────────────────────────────────────────────────────────────────────────────────
function Control(o) { setOptions(this, o); }
Control.prototype = {
  options: { position: 'topright' },
  initialize: function (o) { setOptions(this, o); },   // Control.extend's classes take their options here
  getPosition: function () { return this.options.position; },
  getContainer: function () { return this._container; },
  addTo: function (map) {
    this.remove();
    this._map = map;
    var c = this._container = this.onAdd(map);
    DomUtil.addClass(c, 'leaflet-control');
    var corner = map._corners[this.options.position];
    if (this.options.position.indexOf('bottom') >= 0) corner.insertBefore(c, corner.firstChild); else corner.appendChild(c);
    return this;
  },
  remove: function () {
    if (!this._map) return this;
    if (this._container) this._container.remove();
    if (this.onRemove) this.onRemove(this._map);
    this._map = null;
    return this;
  }
};
Control.extend = function (p) { return extend(Control, p); };
var Zoom = Control.extend({
  options: { position: 'topleft' },
  onAdd: function (map) {
    var c = DomUtil.create('div', 'leaflet-control-zoom leaflet-bar');
    var mk = function (html, cls, label, fn) {
      var a = DomUtil.create('a', cls, c);
      a.innerHTML = html; a.href = '#'; a.title = label; a.setAttribute('role', 'button'); a.setAttribute('aria-label', label);
      a.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); if (!a.classList.contains('leaflet-disabled')) fn(); });
      return a;
    };
    this._in = mk('<span aria-hidden="true">+</span>', 'leaflet-control-zoom-in', 'Zoom in', function () { map.zoomIn(); });
    this._out = mk('<span aria-hidden="true">&#x2212;</span>', 'leaflet-control-zoom-out', 'Zoom out', function () { map.zoomOut(); });
    DomEvent.disableClickPropagation(c);
    var self = this;
    this._upd = function () {
      self._in.classList.toggle('leaflet-disabled', map._zoom >= map._maxZoom());
      self._out.classList.toggle('leaflet-disabled', map._zoom <= map._minZoom());
    };
    map.on('zoomend zoomlevelschange load', this._upd);
    return c;
  },
  onRemove: function (map) { map.off('zoomend zoomlevelschange load', this._upd); }
});
var Attribution = Control.extend({
  options: { position: 'bottomright', prefix: '' },
  initialize: function (o) { setOptions(this, o); this._texts = {}; },
  onAdd: function () { this._c = DomUtil.create('div', 'leaflet-control-attribution'); DomEvent.disableClickPropagation(this._c); this._draw(); return this._c; },
  addAttribution: function (t) { if (t) { this._texts[t] = (this._texts[t] || 0) + 1; this._draw(); } return this; },
  removeAttribution: function (t) { if (t && this._texts[t]) { this._texts[t]--; this._draw(); } return this; },
  setPrefix: function (p) { this.options.prefix = p; this._draw(); return this; },
  _draw: function () {
    if (!this._c) return;
    var ts = Object.keys(this._texts).filter(function (k) { return this._texts[k]; }, this);
    this._c.innerHTML = [this.options.prefix].concat(ts.length ? [ts.join(', ')] : []).filter(Boolean).join(' | ');
  }
});

// ── The map ─────────────────────────────────────────────────────────────────────────────────
function KMap(el, o) {
  addStyles();
  el = typeof el === 'string' ? document.getElementById(el) : el;
  if (el._kbsMap) throw new Error('Map container is already initialized.');
  el._kbsMap = this;
  this.options = mix({ zoomControl: true, attributionControl: true, scrollWheelZoom: true, doubleClickZoom: true, keyboard: true,
                       dragging: true, touchZoom: true, minZoom: 0, maxZoom: 18, zoomAnimation: true, trackResize: true }, o || {});
  this._container = el;
  this._layers = []; this._panes = {}; this._renderers = {}; this._loaded = false; this._zoom = 0;
  this._pos = new Point(0, 0); this._pixelOrigin = new Point(0, 0);
  DomUtil.addClass(el, 'leaflet-container kbs-map leaflet-grab');
  if (!el.hasAttribute('tabindex')) el.tabIndex = 0;
  var mp = this._mapPane = this.createPane('mapPane', el);
  ['tilePane', 'overlayPane', 'shadowPane', 'markerPane', 'tooltipPane', 'popupPane'].forEach(function (n) { this.createPane(n); }, this);
  var cc = DomUtil.create('div', 'leaflet-control-container', el);
  this._corners = {};
  ['top', 'bottom'].forEach(function (v) { ['left', 'right'].forEach(function (h) { this._corners[v + h] = DomUtil.create('div', 'leaflet-' + v + ' leaflet-' + h, cc); }, this); }, this);
  void mp;
  this._size = new Point(el.clientWidth, el.clientHeight);
  if (this.options.zoomControl) { this.zoomControl = new Zoom(); this.zoomControl.addTo(this); }
  if (this.options.attributionControl) { this.attributionControl = new Attribution(); this.attributionControl.addTo(this); }
  this._wire();
  if (this.options.center && this.options.zoom !== undefined) this.setView(this.options.center, this.options.zoom);
}
mix(KMap.prototype, Evented);
mix(KMap.prototype, {
  // panes
  createPane: function (name, parent) {
    var p = DomUtil.create('div', 'leaflet-pane leaflet-' + name.replace('Pane', '') + '-pane', parent || this._mapPane);
    if (name === 'mapPane') p.className = 'leaflet-pane leaflet-map-pane';
    else if (!/^(tile|overlay|shadow|marker|tooltip|popup)Pane$/.test(name)) p.className = 'leaflet-pane leaflet-' + name + '-pane';
    this._panes[name] = p;
    return p;
  },
  getPane: function (n) { return typeof n === 'string' ? this._panes[n] : n; },
  getPanes: function () { return this._panes; },
  getContainer: function () { return this._container; },
  getSize: function () { return this._size.clone(); },
  // view
  getZoom: function () { return this._zoom; },
  getCenter: function () { return unproject(this._pixelOrigin.add(this._size.divideBy(2)).subtract(this._pos), this._zoom); },
  getBounds: function () {
    return new LatLngBounds(this.containerPointToLatLng(new Point(0, this._size.y)), this.containerPointToLatLng(new Point(this._size.x, 0)));
  },
  getPixelOrigin: function () { return this._pixelOrigin; },
  getPixelBounds: function () { return this._pixelBounds(0); },
  getMinZoom: function () { return this._minZoom(); }, getMaxZoom: function () { return this._maxZoom(); },
  _minZoom: function () { return this.options.minZoom; }, _maxZoom: function () { return this.options.maxZoom; },
  setMinZoom: function (z) { this.options.minZoom = z; this.fire('zoomlevelschange'); if (this._loaded && this._zoom < z) this.setZoom(z); return this; },
  setMaxZoom: function (z) { this.options.maxZoom = z; this.fire('zoomlevelschange'); if (this._loaded && this._zoom > z) this.setZoom(z); return this; },
  _limit: function (z) { return Math.max(this._minZoom(), Math.min(this._maxZoom(), Math.round(z))); },
  project: function (ll, z) { return project(toLatLng(ll), z === undefined ? this._zoom : z); },
  unproject: function (p, z) { return unproject(toPoint(p), z === undefined ? this._zoom : z); },
  latLngToLayerPoint: function (ll) { return project(toLatLng(ll), this._zoom).subtract(this._pixelOrigin); },
  layerPointToLatLng: function (p) { return unproject(toPoint(p).add(this._pixelOrigin), this._zoom); },
  containerPointToLayerPoint: function (p) { return toPoint(p).subtract(this._pos); },
  layerPointToContainerPoint: function (p) { return toPoint(p).add(this._pos); },
  latLngToContainerPoint: function (ll) { return this.latLngToLayerPoint(ll).add(this._pos); },
  containerPointToLatLng: function (p) { return this.layerPointToLatLng(this.containerPointToLayerPoint(p)); },
  mouseEventToContainerPoint: function (e) { var r = this._container.getBoundingClientRect(); return new Point(e.clientX - r.left, e.clientY - r.top); },
  mouseEventToLatLng: function (e) { return this.containerPointToLatLng(this.mouseEventToContainerPoint(e)); },
  distance: function (a, b) { return toLatLng(a).distanceTo(b); },
  _pixelBounds: function (buf) {   // the view in absolute pixels at this zoom
    var tl = this._pixelOrigin.subtract(this._pos);
    return { min: new Point(tl.x - buf, tl.y - buf), max: new Point(tl.x + this._size.x + buf, tl.y + this._size.y + buf) };
  },
  _layerBounds: function (pad) {
    var tl = this._pos.multiplyBy(-1), px = this._size.x * pad, py = this._size.y * pad;
    return { min: new Point(Math.round(tl.x - px), Math.round(tl.y - py)), max: new Point(Math.round(tl.x + this._size.x + px), Math.round(tl.y + this._size.y + py)) };
  },
  whenReady: function (fn, ctx) { if (this._loaded) fn.call(ctx || this, { target: this }); else this.once('load', fn, ctx); return this; },
  setView: function (c, z, o) {
    c = toLatLng(c); z = this._limit(z === undefined ? this._zoom : z);
    var anim = this._loaded && (!o || o.animate !== false) && this.options.zoomAnimation && (o && o.animate === true || this._near(c, z));
    if (anim) this._animate(c, z, 250); else this._resetView(c, z);
    return this;
  },
  setZoom: function (z, o) { return this.setView(this.getCenter(), z, o); },
  zoomIn: function (d, o) { return this.setZoom(this._zoom + (d || 1), o); },
  zoomOut: function (d, o) { return this.setZoom(this._zoom - (d || 1), o); },
  setZoomAround: function (ll, z, o) {
    var p = ll instanceof Point ? ll : this.latLngToContainerPoint(ll);
    return this._zoomAround(p, z, !o || o.animate !== false);
  },
  panTo: function (c, o) { return this.setView(c, this._zoom, o); },
  panBy: function (off) { off = toPoint(off); this._moveBy(off.multiplyBy(-1)); this.fire('moveend'); this._afterMove(); return this; },
  flyTo: function (c, z, o) { this._animate(toLatLng(c), this._limit(z === undefined ? this._zoom : z), ((o && o.duration) || 1.0) * 1000, true); return this; },
  flyToBounds: function (b, o) { var t = this._boundsView(toBounds(b), o || {}); return this.flyTo(t.c, t.z, o); },
  fitBounds: function (b, o) { var t = this._boundsView(toBounds(b), o || {}); return this.setView(t.c, t.z, o); },
  getBoundsZoom: function (b, inside, pad) {
    b = toBounds(b);
    var size = this._size.subtract(toPoint(pad || [0, 0])), nw = project(b.getNorthWest(), 0), se = project(b.getSouthEast(), 0);
    var bw = Math.max(se.x - nw.x, 1e-9), bh = Math.max(se.y - nw.y, 1e-9);
    var z = Math.log2(Math.min(size.x / bw, size.y / bh));
    z = inside ? Math.ceil(z) : Math.floor(z + 1e-9);
    return Math.max(this._minZoom(), Math.min(this._maxZoom(), z));
  },
  _boundsView: function (b, o) {
    var tl = toPoint(o.paddingTopLeft || o.padding || [0, 0]), br = toPoint(o.paddingBottomRight || o.padding || [0, 0]);
    var z = this.getBoundsZoom(b, false, tl.add(br));
    if (o.maxZoom !== undefined) z = Math.min(o.maxZoom, z);
    var off = br.subtract(tl).divideBy(2), a = project(b.getSouthWest(), z), c = project(b.getNorthEast(), z);
    return { c: unproject(a.add(c).divideBy(2).add(off), z), z: z };
  },
  invalidateSize: function () {
    if (!this._loaded) { this._size = new Point(this._container.clientWidth, this._container.clientHeight); return this; }
    var c = this.getCenter();
    this._size = new Point(this._container.clientWidth, this._container.clientHeight);
    this._resetView(c, this._zoom, true);
    this.fire('resize');
    return this;
  },
  _near: function (c, z) {
    if (Math.abs(z - this._zoom) > 4) return false;
    var p = project(c, this._zoom).subtract(project(this.getCenter(), this._zoom));
    return Math.abs(p.x) < this._size.x * 2 && Math.abs(p.y) < this._size.y * 2;
  },
  _resetView: function (c, z, keep) {
    var first = !this._loaded, zc = z !== this._zoom;
    this._stopAnim();
    if (zc) this.fire('zoomstart');
    this.fire('movestart');
    this._zoom = z;
    this._size = this._size.x ? this._size : new Point(this._container.clientWidth, this._container.clientHeight);
    this._pixelOrigin = project(c, z).subtract(this._size.divideBy(2)).round();
    this._pos = new Point(0, 0);
    this._mapPane.style.transform = '';
    this._loaded = true;
    for (var k in this._renderers) this._renderers[k]._redraw && this._renderers[k]._frame && this._renderers[k]._frame();
    this._layers.forEach(function (l) {
      if (!l._added) { l._added = true; l.onAdd(this); if (l._tooltip) l._tooltip._layerAdded(); }
      else if (l._reset) l._reset();
    }, this);
    for (var k2 in this._renderers) if (this._renderers[k2]._draw) this._renderers[k2]._draw();
    if (this._popup) this._popup._place();
    this.fire('viewreset');
    if (zc || first) this.fire('zoom');
    this.fire('move');
    if (zc || first) this.fire('zoomend');
    this.fire('moveend');
    if (first) this.fire('load');
    void keep;
  },
  // move by a pixel offset while dragging: only the map pane moves
  _moveBy: function (d) {
    this._pos = this._pos.add(d);
    DomUtil.setPosition(this._mapPane, this._pos);
    this.fire('move');
    var self = this;
    if (!this._tileRaf) this._tileRaf = requestAnimationFrame(function () { self._tileRaf = null; self._layers.forEach(function (l) { if (l._update) l._update(); }); });
  },
  _afterMove: function () {
    for (var k in this._renderers) this._renderers[k]._redraw();
    this._layers.forEach(function (l) {
      if (l instanceof Path) l._reset();
      if (l._update) l._update();
      if (l._moveEnd) l._moveEnd();
    });
  },
  // animated change of centre and zoom: a CSS scale of the map pane, drawn again whenever the scale or the distance
  // gets large, and properly at the end
  _animate: function (c, z, ms, fly) {
    this._stopAnim();
    var self = this, z0 = this._zoom, c0 = this.getCenter(), t0 = performance.now();
    var base = { z: this._zoom, origin: this._pixelOrigin, pos: this._pos };
    var P0 = project(c0, 0), P1 = project(c, 0);
    if (z !== z0) this.fire('zoomstart');
    this.fire('movestart');
    DomUtil.addClass(this._container, 'leaflet-zoom-anim');
    var step = function (now) {
      var t = Math.min(1, (now - t0) / ms), e = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
      var zf = fly ? z0 + (z - z0) * e - (Math.abs(z - z0) < 1 && P0.distanceTo(P1) > 0 ? 0 : 0) : z0 + (z - z0) * e;
      if (fly) {   // dip out a little on long flights so the way is seen
        var dist = P0.distanceTo(P1) * Math.pow(2, Math.min(z0, z));
        var dip = Math.min(3, Math.log2(1 + dist / Math.max(self._size.x, 1)));
        zf -= dip * Math.sin(Math.PI * e);
      }
      var cf = unproject(P0.add(P1.subtract(P0).multiplyBy(e)), 0);
      var s = Math.pow(2, zf - base.z);
      var Pl = project(cf, base.z).subtract(base.origin);   // the centre in the base's layer pixels
      var tr = self._size.divideBy(2).subtract(Pl.multiplyBy(s));
      var far = Math.abs(tr.x - base.pos.x) > self._size.x * 3 * s || Math.abs(tr.y - base.pos.y) > self._size.y * 3 * s;
      if (t < 1 && (s > 1.9 || s < 0.52 || far)) {   // draw again at the nearest whole zoom and carry on from there
        var zr = self._limit(zf);
        self._zoom = zr; self._pixelOrigin = project(cf, zr).subtract(self._size.divideBy(2)).round(); self._pos = new Point(0, 0);
        self._mapPane.style.transform = '';
        self._redrawLayers();
        base = { z: zr, origin: self._pixelOrigin, pos: self._pos };
        s = Math.pow(2, zf - zr); Pl = project(cf, zr).subtract(base.origin); tr = self._size.divideBy(2).subtract(Pl.multiplyBy(s));
      }
      self._mapPane.style.transform = 'translate3d(' + tr.x + 'px,' + tr.y + 'px,0) scale(' + s + ')';
      self.fire('move');
      if (t < 1) self._anim = requestAnimationFrame(step);
      else { self._anim = null; DomUtil.removeClass(self._container, 'leaflet-zoom-anim'); self._zoom = base.z; self._resetView(c, z); }
    };
    this._anim = requestAnimationFrame(step);
  },
  _stopAnim: function () { if (this._anim) { cancelAnimationFrame(this._anim); this._anim = null; DomUtil.removeClass(this._container, 'leaflet-zoom-anim'); } },
  _redrawLayers: function () {
    for (var k in this._renderers) if (this._renderers[k]._frame) this._renderers[k]._frame();
    this._layers.forEach(function (l) { if (l._added && l._reset) l._reset(); });
    for (var k2 in this._renderers) if (this._renderers[k2]._draw) this._renderers[k2]._draw();
  },
  _zoomAround: function (p, z, anim) {
    z = this._limit(z);
    if (z === this._zoom) return this;
    var ll = this.containerPointToLatLng(p), half = this._size.divideBy(2);
    var c = unproject(project(ll, z).subtract(p.subtract(half)), z);
    return anim && this.options.zoomAnimation ? (this._animate(c, z, 250), this) : (this._resetView(c, z), this);
  },
  // layers
  addLayer: function (l) {
    if (this._layers.indexOf(l) >= 0) return this;
    l._map = this; l._added = false;
    this._layers.push(l);
    if (l instanceof LayerGroup) { l._added = true; l.onAdd(this); }
    else if (this._loaded) { l._added = true; l.onAdd(this); if (l._tooltip) l._tooltip._layerAdded(); }
    this.fire('layeradd', { layer: l });
    return this;
  },
  removeLayer: function (l) {
    var i = this._layers.indexOf(l);
    if (i < 0) return this;
    this._layers.splice(i, 1);
    if (l._tooltip) l._tooltip.close();
    if (l._popup) l._popup.close();
    if (l._added && l.onRemove) l.onRemove(this);
    l._added = false;
    this.fire('layerremove', { layer: l });
    l._map = null;
    return this;
  },
  hasLayer: function (l) { return this._layers.indexOf(l) >= 0; },
  eachLayer: function (fn, ctx) { this._layers.slice().forEach(fn, ctx); return this; },
  closePopup: function () { if (this._popup) this._popup.close(); return this; },
  closeTooltip: function (t) { if (t) t.close(); return this; },
  _rendererFor: function (path) {
    var pane = path.options.pane || 'overlayPane', r = path.options.renderer;
    if (r) { r._attach(this, r.options.pane || pane); if (!this._renderers['r' + (r._id || (r._id = ++RID))]) this._renderers['r' + r._id] = r; return r; }
    if (!this._renderers[pane]) { this._renderers[pane] = new SVGRenderer(); this._renderers[pane]._attach(this, pane); }
    return this._renderers[pane];
  },
  remove: function () {
    this._stopAnim();
    this._layers.slice().forEach(this.removeLayer, this);
    (this._unwire || []).forEach(function (f) { f(); });
    this._container.innerHTML = '';
    DomUtil.removeClass(this._container, 'leaflet-container kbs-map leaflet-grab leaflet-dragging');
    delete this._container._kbsMap;
    this.fire('unload');
    this._ev = {};
    return this;
  },
  // what a mouse or touch event means on the map
  _eventData: function (e) {
    var p = this.mouseEventToContainerPoint(e);
    return { originalEvent: e, containerPoint: p, layerPoint: this.containerPointToLayerPoint(p), latlng: this.containerPointToLatLng(p) };
  },
  _clickSuppressed: function () { return this._dragged && performance.now() - this._dragged < 250; },
  _wire: function () {
    var self = this, el = this._container, o = this.options, ptrs = {}, drag = null, pinch = null, wheelAcc = 0, wheelT = null;
    var on = function (t, x, fn, opt) { t.addEventListener(x, fn, opt); (self._unwire || (self._unwire = [])).push(function () { t.removeEventListener(x, fn, opt); }); };
    var inControl = function (t) { for (; t && t !== el; t = t.parentNode) if (t._kbsNoMap || (t.classList && (t.classList.contains('leaflet-control') || t.classList.contains('leaflet-popup')))) return true; return false; };
    on(el, 'pointerdown', function (e) {
      if (!self._loaded || inControl(e.target) || (e.pointerType === 'mouse' && e.button !== 0)) return;
      ptrs[e.pointerId] = new Point(e.clientX, e.clientY);
      var ids = Object.keys(ptrs);
      if (ids.length === 1 && o.dragging) { self._stopAnim(); drag = { start: ptrs[e.pointerId], pos: self._pos, moved: false }; }
      if (ids.length === 2 && o.touchZoom) {
        var a = ptrs[ids[0]], b = ptrs[ids[1]], r = el.getBoundingClientRect();
        if (drag && drag.moved) self._afterMove();
        drag = null;
        pinch = { d0: a.distanceTo(b), m0: a.add(b).divideBy(2).subtract(new Point(r.left, r.top)), pos: self._pos, z0: self._zoom, s: 1 };
      }
    });
    on(document, 'pointermove', function (e) {
      if (!ptrs[e.pointerId]) return;
      ptrs[e.pointerId] = new Point(e.clientX, e.clientY);
      if (drag) {
        var d = ptrs[e.pointerId].subtract(drag.start);
        if (!drag.moved && Math.abs(d.x) + Math.abs(d.y) < 4) return;
        if (!drag.moved) { drag.moved = true; DomUtil.addClass(el, 'leaflet-dragging'); self.fire('movestart'); self.fire('dragstart'); }
        self._moveBy(drag.pos.add(d).subtract(self._pos));
        self.fire('drag');
      } else if (pinch) {
        var ids = Object.keys(ptrs);
        if (ids.length < 2) return;
        var a = ptrs[ids[0]], b = ptrs[ids[1]], r = el.getBoundingClientRect();
        var s = a.distanceTo(b) / pinch.d0, m = a.add(b).divideBy(2).subtract(new Point(r.left, r.top));
        var zt = Math.max(self._minZoom(), Math.min(self._maxZoom(), pinch.z0 + Math.log2(s)));
        s = Math.pow(2, zt - pinch.z0);
        var Q = pinch.m0.subtract(pinch.pos), tr = m.subtract(Q.multiplyBy(s));
        pinch.s = s; pinch.m = m; pinch.Q = Q;
        self._mapPane.style.transform = 'translate3d(' + tr.x + 'px,' + tr.y + 'px,0) scale(' + s + ')';
      }
    });
    var up = function (e) {
      if (!ptrs[e.pointerId]) return;
      delete ptrs[e.pointerId];
      if (drag && drag.moved) {
        DomUtil.removeClass(el, 'leaflet-dragging');
        self._dragged = performance.now();
        self.fire('dragend'); self.fire('moveend'); self._afterMove();
      }
      drag = null;
      if (pinch && Object.keys(ptrs).length < 2) {
        if (pinch.m) {
          var L1 = unproject(self._pixelOrigin.add(pinch.Q), pinch.z0), zr = self._limit(pinch.z0 + Math.log2(pinch.s));
          var c = unproject(project(L1, zr).subtract(pinch.m.subtract(self._size.divideBy(2))), zr);
          self._dragged = performance.now();
          self._resetView(c, zr);
        }
        pinch = null;
        Object.keys(ptrs).forEach(function (k) { delete ptrs[k]; });
      }
    };
    on(document, 'pointerup', up); on(document, 'pointercancel', up);
    on(el, 'click', function (e) {
      if (!self._loaded || inControl(e.target) || self._clickSuppressed()) return;
      if (self._popup && !e.defaultPrevented) self._popup.close();
      self.fire('click', self._eventData(e));
    });
    on(el, 'dblclick', function (e) {
      if (!self._loaded || inControl(e.target) || !o.doubleClickZoom) return;
      e.preventDefault();
      self._zoomAround(self.mouseEventToContainerPoint(e), self._zoom + (e.shiftKey ? -1 : 1), true);
    });
    on(el, 'mousemove', function (e) { if (self._loaded && self.listens('mousemove')) self.fire('mousemove', self._eventData(e)); });
    on(el, 'mouseout', function (e) { if (self._loaded && !el.contains(e.relatedTarget)) self.fire('mouseout', self._eventData(e)); });
    on(el, 'mouseover', function (e) { if (self._loaded && !el.contains(e.relatedTarget)) self.fire('mouseover', self._eventData(e)); });
    on(el, 'wheel', function (e) {
      if (!self._loaded || !o.scrollWheelZoom || inControl(e.target)) return;
      e.preventDefault();
      wheelAcc += e.deltaY * (e.deltaMode === 1 ? 20 : e.deltaMode === 2 ? 60 : 1);
      var p = self.mouseEventToContainerPoint(e);
      clearTimeout(wheelT);
      wheelT = setTimeout(function () {
        var dz = Math.max(-2, Math.min(2, Math.round(-wheelAcc / 100) || (wheelAcc < 0 ? 1 : -1)));
        wheelAcc = 0;
        self._zoomAround(p, self._zoom + dz, true);
      }, 40);
    }, { passive: false });
    on(el, 'keydown', function (e) {
      if (!self._loaded || !o.keyboard || e.target !== el || e.altKey || e.ctrlKey || e.metaKey) return;
      var k = e.key, step = 80, d = null;
      if (k === 'ArrowLeft') d = new Point(step, 0); else if (k === 'ArrowRight') d = new Point(-step, 0);
      else if (k === 'ArrowUp') d = new Point(0, step); else if (k === 'ArrowDown') d = new Point(0, -step);
      if (d) { e.preventDefault(); self.fire('movestart'); self._moveBy(d); self.fire('moveend'); self._afterMove(); return; }
      if (k === '+' || k === '=') { e.preventDefault(); self.zoomIn(); }
      else if (k === '-' || k === '_') { e.preventDefault(); self.zoomOut(); }
    });
    if (o.trackResize) {
      var rt = null;
      on(window, 'resize', function () { clearTimeout(rt); rt = setTimeout(function () { if (self._loaded) self.invalidateSize(); }, 100); });
    }
  }
});
var RID = 0;

// ── The public face: the same names as Leaflet's ────────────────────────────────────────────
export var KL = {
  version: 'kbs-map 1',
  Map: KMap, Point: Point, LatLng: LatLng, LatLngBounds: LatLngBounds, Layer: Layer, TileLayer: TileLayer, Marker: Marker,
  Path: Path, Polyline: Polyline, Polygon: Polygon, CircleMarker: CircleMarker, LayerGroup: LayerGroup, DivIcon: DivIcon,
  Control: Control, DomUtil: DomUtil, DomEvent: DomEvent,
  map: function (el, o) { return new KMap(el, o); },
  tileLayer: function (u, o) { return new TileLayer(u, o); },
  imageOverlay: function (u, b, o) { return new ImageOverlay(u, b, o); },
  marker: function (ll, o) { return new Marker(ll, o); },
  divIcon: function (o) { return new DivIcon(o); },
  circleMarker: function (ll, o) { return new CircleMarker(ll, o); },
  polyline: function (l, o) { return new Polyline(l, o); },
  polygon: function (l, o) { return new Polygon(l, o); },
  layerGroup: function (l, o) { return new LayerGroup(l, o); },
  canvas: function (o) { return new CanvasRenderer(o); },
  svg: function (o) { return new SVGRenderer(o); },
  latLng: toLatLng, latLngBounds: toBounds, point: toPoint,
  control: { zoom: function (o) { return new Zoom(o); }, attribution: function (o) { return new Attribution(o); } }
};
KL.Control.Zoom = Zoom; KL.Control.Attribution = Attribution;

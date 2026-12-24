/* biblepedia-diagrams.js — diagrams drawn after an article's intro (family trees, reign lanes,
   plans with clickable parts).

   INTENT: Some subjects are understood at a glance and not by paragraphs: who descends from whom,
   which kings and prophets were living at once, how the tabernacle was laid out. The data is
   hand-written from the Bible text in data/biblepedia/diagrams/<id>.json; index.json lists the
   articles that show each diagram open ("articles") and the articles that appear inside one, which
   show it folded with themselves marked ("members"). Everything is static SVG drawn here, so it
   works offline and on the box with no outside service. Every person, place and object links to
   its own article; every date or fact carries its Bible reference.
   Also: the Herods with a table of who ruled which land, the genealogy of Jesus in Matthew and
   Luke side by side (kind 'parallel'), Passion week as a four-Gospel harmony by day ('days'), the
   covenants as a chain of cards ('chain'), the feasts on the year ('wheel') and Daniel's seventy
   weeks with one bar per reading ('weeks'), and the judges' cycle with their years ('cycle').
   VERIFY: ?a=abraham shows the family tree open; ?a=genealogy-of-jesus-christ shows the two lists
   meeting at Shealtiel and Joseph; ?a=passion lists the days with a column per Gospel; ?a=ahab shows the kings chart folded with Ahab
   marked; ?a=tabernacle shows the plan, and choosing the ark fills the panel under it. */
'use strict';

import { escHtml, _resolve } from './core.js';
import { BIBLEPEDIA_URL } from './library.js';
import { wireRefLinks } from './wire.js';

var DIR  = _resolve('../../data/biblepedia/diagrams/');
var SITE = _resolve('../../');
var SVGNS = 'http://www.w3.org/2000/svg';
var _idx = null;

function _loadIndex() {
  if (!_idx) {
    _idx = fetch(DIR + 'index.json')
      .then(function (r) { return r.ok ? r.json() : {}; })
      .catch(function () { return {}; });
  }
  return _idx;
}

function _href(id) { return BIBLEPEDIA_URL + '?a=' + encodeURIComponent(id); }
function _e(s) { return escHtml(s); }
function _refSpan(ref) { return '<span class="bp-diagram__ref" data-ref="' + _e(ref) + '">' + _e(ref) + '</span>'; }

// Wrap an SVG fragment in a link to its article when it has one.
function _link(a, inner, title, cls) {
  var t = title ? '<title>' + _e(title) + '</title>' : '';
  if (!a) return '<g class="' + cls + '">' + t + inner + '</g>';
  return '<a class="' + cls + '" href="' + _e(_href(a)) + '">' + t + inner + '</a>';
}

// ── Tree ────────────────────────────────────────────────────────────────────────────────────
// nodes [{k,label,sub,x,y,a,ref}] placed by hand in grid units; families [{from,to[],dashed}] run
// from one parent's box down to a bar over the children; marriages [[a,b]] join husband and wife.
function _treeSvg(d, slug) {
  var ux = d.unit[0], uy = d.unit[1], bw = d.box[0], bh = d.box[1], pad = 12;
  var by = {}, maxX = 0, maxY = 0;
  d.nodes.forEach(function (n) { by[n.k] = n; maxX = Math.max(maxX, n.x); maxY = Math.max(maxY, n.y); });
  var L = function (n) { return pad + n.x * ux; };
  var T = function (n) { return pad + n.y * uy; };
  var W = Math.ceil(pad * 2 + bw + maxX * ux + (d.sidew || 0)), H = Math.ceil(pad * 2 + bh + maxY * uy);
  var out = [];

  // d.across: generations run left to right (x is the generation, y the row), for wide families
  // such as the table of nations; each name may carry a note beside it (side) or above it (over).
  if (d.across) d.families.forEach(function (f) {
    var p = by[f.from], kids = f.to.map(function (k) { return by[k]; });
    var px = L(p) + bw, py = T(p) + bh / 2, bus = Math.min.apply(null, kids.map(L)) - 16;
    var ys = kids.map(function (c) { return T(c) + bh / 2; }).concat([py]);
    var path = 'M' + px + ' ' + py + 'H' + bus + 'M' + bus + ' ' + Math.min.apply(null, ys) + 'V' + Math.max.apply(null, ys);
    kids.forEach(function (c) { path += 'M' + bus + ' ' + (T(c) + bh / 2) + 'H' + L(c); });
    out.push('<path class="bp-dg-line' + (f.dashed ? ' is-dashed' : '') + '" d="' + path + '"/>');
  });
  if (!d.across) d.families.forEach(function (f) {
    var p = by[f.from], kids = f.to.map(function (k) { return by[k]; });
    var px = L(p) + bw / 2, py = T(p) + bh;
    var top = Math.min.apply(null, kids.map(T)), bus = top - 14;
    var xs = kids.map(function (c) { return L(c) + bw / 2; }).concat([px]);
    var path = 'M' + px + ' ' + py + 'V' + bus +
      'M' + Math.min.apply(null, xs) + ' ' + bus + 'H' + Math.max.apply(null, xs);
    kids.forEach(function (c) { path += 'M' + (L(c) + bw / 2) + ' ' + bus + 'V' + T(c); });
    out.push('<path class="bp-dg-line' + (f.dashed ? ' is-dashed' : '') + '" d="' + path + '"/>');
  });

  // Marriages: neighbours in a row get a straight line between facing edges; others an arc over
  // the row, or a straight line clipped to both boxes when they sit in different rows.
  (d.marriages || []).forEach(function (m) {
    var a = by[m[0]], b = by[m[1]];
    var ay = T(a) + bh / 2, byy = T(b) + bh / 2;
    var ax = L(a) + bw / 2, bx = L(b) + bw / 2;
    var path;
    if (Math.abs(a.y - b.y) < 0.2) {
      var lo = Math.min(a.x, b.x), hi = Math.max(a.x, b.x);
      var between = d.nodes.some(function (n) { return Math.abs(n.y - a.y) < 0.2 && n.x > lo && n.x < hi; });
      var l = ax < bx ? a : b, r = ax < bx ? b : a;
      if (!between) {
        path = 'M' + (L(l) + bw) + ' ' + ay + 'H' + L(r);
      } else {
        var y0 = T(a), lift = 16 + 4 * (hi - lo);
        path = 'M' + (L(l) + bw * 0.3) + ' ' + y0 + 'C' + (L(l) + bw * 0.3) + ' ' + (y0 - lift) + ' ' +
          (L(r) + bw * 0.7) + ' ' + (y0 - lift) + ' ' + (L(r) + bw * 0.7) + ' ' + y0;
      }
    } else {
      var clip = function (cx, cy, dx, dy) {   // where the line from a box's centre leaves the box
        var s = Math.min(dx ? (bw / 2) / Math.abs(dx) : Infinity, dy ? (bh / 2) / Math.abs(dy) : Infinity);
        return [cx + dx * s, cy + dy * s];
      };
      var p1 = clip(ax, ay, bx - ax, byy - ay), p2 = clip(bx, byy, ax - bx, ay - byy);
      path = 'M' + p1[0] + ' ' + p1[1] + 'L' + p2[0] + ' ' + p2[1];
    }
    out.push('<path class="bp-dg-marriage" d="' + path + '"/>');
  });

  d.nodes.forEach(function (n) {
    var x = L(n), y = T(n), cur = n.a && n.a === slug;
    // sub: one line under the name, or several (a list), the box sized by d.box to hold them
    var subs = !n.sub ? [] : Array.isArray(n.sub) ? n.sub : [n.sub];
    var top = y + (bh - (17 + subs.length * 14)) / 2 + 13;
    var inner = '<rect x="' + x + '" y="' + y + '" width="' + bw + '" height="' + bh + '" rx="6"/>' +
      '<text class="bp-dg-label" x="' + (x + bw / 2) + '" y="' + top + '">' + _e(n.label) + '</text>' +
      subs.map(function (s, i) {
        return '<text class="bp-dg-sub" x="' + (x + bw / 2) + '" y="' + (top + 16 + i * 14) + '">' + _e(s) + '</text>';
      }).join('');
    if (n.side) inner += '<text class="bp-dg-side" x="' + (x + bw + 7) + '" y="' + (y + bh / 2 + 4) + '">' + _e(n.side) + '</text>';
    if (n.over) inner += '<text class="bp-dg-side" x="' + (x + 2) + '" y="' + (y - 4) + '">' + _e(n.over) + '</text>';
    var title = n.label + (subs.length ? ' (' + subs.join(' ') + ')' : '') + (n.side || n.over ? ': ' + (n.side || n.over) : '') + ' — ' + n.ref;
    out.push(_link(n.a, inner, title, 'bp-dg-node' + (n.tone ? ' is-tone-' + n.tone : '') + (cur ? ' is-current' : '') + (n.a ? '' : ' is-plain')));
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--tree" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="' + _e(d.title) + '">' + out.join('') + '</svg>';
}

// ── Lanes ───────────────────────────────────────────────────────────────────────────────────
// Years run down the page (BC, so larger numbers are higher). Kings sit in two columns of bars per
// kingdom so that co-regencies and rivals can overlap; labels are pushed down past their
// neighbours and joined to their bar by a short leader when they had to move.
function _lanesSvg(d, slug) {
  var K = d.k || 2.5, TOP = 46, AX = 132, LW = 214, PW = d.pw || 196, TK = d.tick || 50;   // d.k: pixels a year; d.tick: years between ticks; d.pw: middle lane width
  var Y = function (yr) { return TOP + (d.from - yr) * K; };
  var H = Math.ceil(Y(d.to) + 16), W = AX + LW + PW + LW;
  var xI = AX, xP = AX + LW, xJ = AX + LW + PW;
  var out = [];

  // lane backgrounds and heads
  [[xI, LW, d.lanes[0].label], [xP, PW, d.lanes[1].label], [xJ, LW, d.lanes[2].label]].forEach(function (l, i) {
    out.push('<rect class="bp-dg-lane' + (i === 1 ? ' is-mid' : '') + '" x="' + l[0] + '" y="' + (TOP - 8) + '" width="' + l[1] + '" height="' + (H - TOP) + '"/>');
    out.push('<text class="bp-dg-head" x="' + (l[0] + l[1] / 2) + '" y="22">' + _e(l[2]) + '</text>');
  });
  // year ticks
  for (var yr = Math.ceil(d.to / TK) * TK; yr <= d.from; yr += TK) {
    out.push('<line class="bp-dg-tick" x1="' + (AX - 6) + '" x2="' + W + '" y1="' + Y(yr) + '" y2="' + Y(yr) + '"/>');
    var nearMark = (d.marks || []).some(function (m) { return Math.abs(m.y - yr) < 8; });
    if (!nearMark) out.push('<text class="bp-dg-year" x="' + (AX - 8) + '" y="' + (Y(yr) + 4) + '">' + yr + '</text>');
  }
  // the united kingdom, across the northern lane
  if (d.united) {
    var uy1 = Y(d.united.from), uy2 = Y(d.united.to);
    out.push('<rect class="bp-dg-united" x="' + (xI + 6) + '" y="' + uy1 + '" width="' + (LW - 12) + '" height="' + (uy2 - uy1) + '" rx="4"/>');
    _wrap(d.united.label, 22).forEach(function (s, i) {
      out.push('<text class="bp-dg-united-text" x="' + (xI + LW / 2) + '" y="' + ((uy1 + uy2) / 2 - 8 + i * 16) + '">' + _e(s) + '</text>');
    });
  }
  // events, labelled in the axis column
  var markLabels = [];
  (d.marks || []).forEach(function (m) {
    out.push('<line class="bp-dg-mark" x1="' + AX + '" x2="' + W + '" y1="' + Y(m.y) + '" y2="' + Y(m.y) + '"/>');
    markLabels.push({ want: Y(m.y) - 3, lines: _wrap(m.y + ' ' + m.label, 17), m: m });
  });
  var lastY = -1e9;
  markLabels.forEach(function (ml) {
    var y = Math.max(ml.want, lastY + 6);
    ml.lines.forEach(function (s, i) {
      out.push('<text class="bp-dg-mark-text" x="4" y="' + (y + i * 14) + '"><title>' + _e(ml.m.label + ' — ' + ml.m.ref) + '</title>' + _e(s) + '</text>');
    });
    lastY = y + (ml.lines.length - 1) * 14 + 12;
  });

  // bars, by lane
  var lanes = { israel: [], judah: [], prophets: [] };
  d.bars.forEach(function (b) { (lanes[b.lane === 'united' ? 'judah' : b.lane] || []).push(b); });
  var place = function (bars, ncol) {             // first column where a bar does not overlap
    var cols = [];
    bars.sort(function (a, b) { return b.from - a.from || b.to - a.to; }).forEach(function (b) {
      for (var c = 0; c < ncol; c++) {
        cols[c] = cols[c] || [];
        if (!cols[c].some(function (o) { return b.from > o.to + 0.01 && o.from > b.to + 0.01; })) { b._col = c; cols[c].push(b); return; }
      }
      b._col = ncol - 1; cols[ncol - 1].push(b);
    });
    return bars;
  };
  var draw = function (bars, side) {
    // side: 'israel' bars hug the right edge of the lane, labels to their left;
    // 'judah' bars hug the left edge, labels to their right; 'prophets' thin bars at the left.
    var BW = side === 'prophets' ? 7 : 11, GAP = side === 'prophets' ? 3 : 3;
    var ncol = side === 'prophets' ? 4 : 2;
    place(bars, ncol);
    var barX = function (b) {
      if (side === 'israel') return xI + LW - 6 - BW - b._col * (BW + GAP);
      if (side === 'judah') return xJ + 6 + b._col * (BW + GAP);
      return xP + 6 + b._col * (BW + GAP);
    };
    var labelX = side === 'israel' ? xI + LW - 6 - ncol * (BW + GAP) - 4
               : side === 'judah' ? xJ + 6 + ncol * (BW + GAP) + 4
               : xP + 6 + ncol * (BW + GAP) + 4;
    var last = -1e9;
    bars.slice().sort(function (a, b) { return b.from - a.from || b.to - a.to; }).forEach(function (b) {
      var y1 = Y(b.from), y2 = Math.max(Y(b.to), y1 + 3), x = barX(b);
      var cls = 'bp-dg-bar' + (b.lane === 'prophets' ? ' is-prophet' : ' is-' + (b.verdict || 'none'));
      var cur = b.a && b.a === slug;
      var bar = '';
      if (b.sole) {
        var ys = Y(b.sole);
        bar += '<rect class="' + cls + ' is-shared" x="' + x + '" y="' + y1 + '" width="' + BW + '" height="' + (ys - y1) + '"/>' +
               '<rect class="' + cls + '" x="' + x + '" y="' + ys + '" width="' + BW + '" height="' + Math.max(y2 - ys, 3) + '"/>';
      } else {
        bar += '<rect class="' + cls + '" x="' + x + '" y="' + y1 + '" width="' + BW + '" height="' + (y2 - y1) + '"/>';
      }
      var want = y1 + 10, ly = Math.max(want, last + 14);
      last = ly;
      var years = b.from === b.to ? String(b.from) : b.from + '–' + b.to;
      var anchor = side === 'israel' ? 'end' : 'start';
      var lead = '';
      if (ly - want > 3) {
        var lx = side === 'israel' ? labelX + 2 : labelX - 2;
        var bx = side === 'israel' ? x : x + BW;
        lead = '<path class="bp-dg-leader" d="M' + lx + ' ' + (ly - 4) + 'L' + bx + ' ' + (y1 + 1.5) + '"/>';
      }
      var mark = b.verdict === 'right' ? ' ✓' : '';
      var label = '<text class="bp-dg-bar-label" x="' + labelX + '" y="' + ly + '" text-anchor="' + anchor + '">' +
        _e(b.label) + mark + ' <tspan class="bp-dg-bar-years">' + years + '</tspan></text>';
      var who = d.who ? d.who[b.lane] : b.lane === 'prophets' ? 'prophet' : b.lane === 'united' ? 'king of all Israel' : 'king of ' + (b.lane === 'judah' ? 'Judah' : 'Israel');
      if (b.label === 'Athaliah') who = 'queen of Judah';
      var title = b.label + ', ' + who + ', about ' + years + ' BC. ' +
        (b.verdict && d.verdicts ? d.verdicts[b.verdict] + ' (' + b.vref + '). ' : '') + (b.note ? b.note + ' ' : '') + '— ' + b.ref;
      out.push(_link(b.a, lead + bar + label, title, 'bp-dg-king' + (cur ? ' is-current' : '') + (b.a ? '' : ' is-plain')));
    });
  };
  draw(lanes.israel, 'israel');
  draw(lanes.prophets, 'prophets');
  draw(lanes.judah, 'judah');
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--lanes" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="' + _e(d.title) + '">' + out.join('') + '</svg>';
}

function _wrap(s, n) {
  var words = String(s).split(' '), lines = [], cur = '';
  words.forEach(function (w) {
    if (cur && (cur + ' ' + w).length > n) { lines.push(cur); cur = w; } else { cur = cur ? cur + ' ' + w : w; }
  });
  if (cur) lines.push(cur);
  return lines;
}

function _lanesLegend(d) {
  var v = d.verdicts || {};
  if (d.legend) return '<p class="bp-diagram__legend">' + d.legend.map(function (l) {   // [[swatch class, text], ...]
    return '<span class="bp-diagram__key"><i class="bp-dg-swatch ' + _e(l[0]) + '"></i>' + _e(l[1]) + '</span>';
  }).join('') + '</p>';
  var sw = function (cls, text) { return '<span class="bp-diagram__key"><i class="bp-dg-swatch ' + cls + '"></i>' + _e(text) + '</span>'; };
  return '<p class="bp-diagram__legend">' +
    sw('is-right', (v.right || 'Right') + ' (✓)') + sw('is-evil', v.evil || 'Evil') + sw('is-mixed', v.mixed || 'Mixed') +
    sw('is-none', 'No verdict given') + sw('is-shared', 'Shared years: co-regency or rival') + sw('is-prophet', 'Prophet') + '</p>';
}

// ── Plan ────────────────────────────────────────────────────────────────────────────────────
// A plan to scale (units in d.w × d.h) whose parts are buttons; choosing one fills the panel under
// the drawing. d.main lists the parts drawn on the whole plan; d.inset draws one region again,
// larger, below it (d.inset.keys), so that small things are shown at their true size. Each part
// is written at its label_at [x, y, anchor], numbered in the order of d.order.
function _planSvg(d, slug) {
  var S = d.scale || 7, M = 26, TOPM = 36;
  var ins = d.inset, S2 = ins ? ins.scale : 0;
  var mainH = d.h * S, insTop = TOPM + mainH + 46;
  var W = Math.max(d.w * S, ins ? ins.w * S2 + 40 : 0) + M * 2;
  var H = ins ? insTop + ins.h * S2 + 44 : TOPM + mainH + 20;
  var frames = [{ X: function (v) { return M + v * S; }, Y: function (v) { return TOPM + v * S; }, s: S, keys: d.main || d.shapes.map(function (x) { return x.k; }), big: false }];
  if (ins) {
    var ox = M + (W - M * 2 - ins.w * S2) / 2;
    frames.push({ X: function (v) { return ox + (v - ins.x) * S2; }, Y: function (v) { return insTop + (v - ins.y) * S2; }, s: S2, keys: ins.keys, big: true });
  }
  var num = {};
  (d.order || []).forEach(function (k, i) { num[k] = i + 1; });
  var by = {};
  d.shapes.forEach(function (x) { by[x.k] = x; });
  var out = [];
  if (d.compass !== false) {                       // a front view (the high priest's garments) has none
    out.push('<text class="bp-dg-compass" x="' + M + '" y="18">N ↑</text>');
    out.push('<text class="bp-dg-compass" x="' + (W - M) + '" y="18" text-anchor="end">' + _e(d.east || 'East: the gate →') + '</text>');
  }
  (d.texts || []).forEach(function (t) {             // headings set on the plan, e.g. the four camps
    out.push('<text class="bp-dg-plan-text" x="' + (M + t.x * S) + '" y="' + (TOPM + t.y * S) + '">' + _e(t.t) + '</text>');
  });
  if (ins) {                                       // lines from the region on the plan to its enlargement
    var f0 = frames[0], f1 = frames[1];
    out.push('<path class="bp-dg-zoom" d="M' + f0.X(ins.x) + ' ' + f0.Y(ins.y + ins.h) + 'L' + f1.X(ins.x) + ' ' + f1.Y(ins.y) +
      'M' + f0.X(ins.x + ins.w) + ' ' + f0.Y(ins.y + ins.h) + 'L' + f1.X(ins.x + ins.w) + ' ' + f1.Y(ins.y) + '"/>');
    out.push('<text class="bp-dg-compass" x="' + f1.X(ins.x) + '" y="' + (f1.Y(ins.y) - 8) + '">' + _e(ins.label || '') + '</text>');
  }
  var paint = ['court', 'band', 'room', 'poly', 'gate', 'rect', 'many', 'circle', 'wings', 'lamp', 'veil', 'line', 'step'];
  frames.forEach(function (F) {
    var ks = F.keys.filter(function (k) { return by[k]; }).sort(function (a, b) {
      var za = by[a].z != null ? by[a].z : paint.indexOf(by[a].shape), zb = by[b].z != null ? by[b].z : paint.indexOf(by[b].shape);
      return za - zb;
    });
    ks.forEach(function (k) {
      var x = by[k], g = '', X = F.X, Y = F.Y, s = F.s;
      var fill = x.fill ? ' style="fill:' + _e(x.fill) + '"' : '';   // a colour of its own, e.g. each stone of the breastpiece
      if (x.shape === 'step') {                  // a numbered stop on a route, the same size at any scale
        g = '<g class="bp-dg-num"><circle cx="' + X(x.x) + '" cy="' + Y(x.y) + '" r="11"/><text x="' + X(x.x) + '" y="' + (Y(x.y) + 4) + '">' + (num[k] || '') + '</text></g>';
      } else if (x.shape === 'line') {           // an open line: pts [[x, y], ...] (Ezekiel's river)
        var dl = 'M' + x.pts.map(function (p) { return X(p[0]) + ' ' + Y(p[1]); }).join('L');
        g = '<path d="' + dl + '"/><path class="bp-dg-hit" d="' + dl + '" style="fill:none;stroke-width:12px;stroke:transparent"/>';
      } else if (x.shape === 'poly') {           // any outline: pts [[x, y], ...]
        g = '<path' + fill + ' d="M' + x.pts.map(function (p) { return X(p[0]) + ' ' + Y(p[1]); }).join('L') + 'Z"/>';
      } else if (x.shape === 'court') {
        var gate = by.gate;
        g = '<path d="M' + X(x.x + x.w) + ' ' + Y(gate ? gate.y : x.y) + 'V' + Y(x.y) + 'H' + X(x.x) + 'V' + Y(x.y + x.h) + 'H' + X(x.x + x.w) +
            'V' + Y(gate ? gate.y + gate.h : x.y + x.h) + '"/>' +
            '<rect class="bp-dg-hit" x="' + X(x.x) + '" y="' + Y(x.y) + '" width="' + (x.w * s) + '" height="' + (4 * s) + '"/>' +
            '<text class="bp-dg-room-label is-start" x="' + (X(x.x) + 8) + '" y="' + (Y(x.y) + 18) + '">' + _e(x.label) + '</text>';
      } else if (x.shape === 'circle') {
        g = '<circle' + fill + ' cx="' + X(x.x) + '" cy="' + Y(x.y) + '" r="' + x.r * s + '"/>';
      } else if (x.shape === 'lamp') {
        var cx = X(x.x), cy = Y(x.y), r = x.r * s;
        g = '<path d="M' + cx + ' ' + (cy - r) + 'V' + (cy + r) +
            'M' + (cx - r) + ' ' + (cy - r) + 'Q' + (cx - r) + ' ' + (cy + r * 0.3) + ' ' + cx + ' ' + (cy + r * 0.3) + 'Q' + (cx + r) + ' ' + (cy + r * 0.3) + ' ' + (cx + r) + ' ' + (cy - r) +
            'M' + (cx - r * 0.5) + ' ' + (cy - r) + 'Q' + (cx - r * 0.5) + ' ' + (cy - r * 0.1) + ' ' + cx + ' ' + (cy - r * 0.1) + 'Q' + (cx + r * 0.5) + ' ' + (cy - r * 0.1) + ' ' + (cx + r * 0.5) + ' ' + (cy - r) +
            'M' + (cx - r * 0.5) + ' ' + (cy + r) + 'H' + (cx + r * 0.5) + '"/>' +
            '<circle class="bp-dg-hit" cx="' + cx + '" cy="' + cy + '" r="' + (r + 4) + '"/>';
      } else if (x.shape === 'band') {           // rooms built round three sides, open to the east
        var t = x.t;
        g = '<path d="M' + X(x.x + x.w) + ' ' + Y(x.y) + 'H' + X(x.x) + 'V' + Y(x.y + x.h) + 'H' + X(x.x + x.w) + 'V' + Y(x.y + x.h - t) +
            'H' + X(x.x + t) + 'V' + Y(x.y + t) + 'H' + X(x.x + x.w) + 'Z"/>';
      } else if (x.shape === 'many') {           // a set of like things: squares (size) or dots (dot)
        g = x.pts.map(function (p) {
          return x.dot ? '<circle' + fill + ' cx="' + X(p[0]) + '" cy="' + Y(p[1]) + '" r="' + Math.max(x.dot * s, 2.5) + '"/>'
                       : '<rect x="' + X(p[0] - x.size / 2) + '" y="' + Y(p[1] - x.size / 2) + '" width="' + Math.max(x.size * s, 3) + '" height="' + Math.max(x.size * s, 3) + '"/>';
        }).join('');
      } else if (x.shape === 'wings') {          // two cherubim, their wings spanning the room
        g = '<ellipse cx="' + X(x.x) + '" cy="' + Y(x.y + x.h / 4) + '" rx="' + x.rx * s + '" ry="' + (x.h / 4) * s + '"/>' +
            '<ellipse cx="' + X(x.x) + '" cy="' + Y(x.y + x.h * 3 / 4) + '" rx="' + x.rx * s + '" ry="' + (x.h / 4) * s + '"/>';
      } else if (x.shape === 'veil') {
        g = '<line x1="' + X(x.x) + '" x2="' + X(x.x) + '" y1="' + Y(x.y) + '" y2="' + Y(x.y + x.h) + '"/>' +
            '<rect class="bp-dg-hit" x="' + (X(x.x) - 6) + '" y="' + Y(x.y) + '" width="12" height="' + (x.h * s) + '"/>';
      } else {
        g = '<rect' + fill + ' x="' + X(x.x) + '" y="' + Y(x.y) + '" width="' + Math.max(x.w * s, 3) + '" height="' + (x.h * s) + '"' + (x.rx ? ' rx="' + x.rx * s + '"' : '') + '/>';
      }
      // names: on the whole plan only for parts not drawn again in the enlargement
      var named = x.label_at && (F.big || !ins || ins.keys.indexOf(k) < 0);
      if (named) {
        var n = num[k] ? num[k] + ' ' : '';
        g += '<text class="bp-dg-part-label" x="' + X(x.label_at[0]) + '" y="' + Y(x.label_at[1]) + '" text-anchor="' + x.label_at[2] + '">' + _e(n + x.label) + '</text>';
        if (x.sub) g += '<text class="bp-dg-part-sub" x="' + X(x.label_at[0]) + '" y="' + (Y(x.label_at[1]) + 15) + '" text-anchor="' + x.label_at[2] + '">' + _e(x.sub) + '</text>';
      }
      var cur = x.a && x.a === slug;
      out.push('<g class="bp-dg-spot is-' + x.shape + (x.tone ? ' is-tone-' + x.tone : '') + (cur ? ' is-current' : '') + '" data-k="' + _e(k) + '" tabindex="' + (F.big || !ins || ins.keys.indexOf(k) < 0 ? 0 : -1) +
        '" role="button" aria-label="' + _e(x.label) + '"><title>' + _e(x.label) + '</title>' + g + '</g>');
    });
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--plan" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="group" aria-label="' + _e(d.title) + '">' + out.join('') + '</svg>';
}

// A side view under a plan: d.elevation.parts [{x, w, y, h, cls, label, lx, ly}] in cubits from the
// ground, plus narrow windows and a person for scale. Uses the plan's x scale so the two line up.
function _elevationSvg(d) {
  var e = d.elevation;
  if (!e) return '';
  var S = 7, M = 26, TOP = 30, W = d.w * S + M * 2, H = TOP + e.h * S + 30;
  var X = function (v) { return M + v * S; }, Y = function (v) { return TOP + (e.h - v) * S; };
  var out = ['<text class="bp-dg-compass" x="' + M + '" y="18">' + _e(e.label) + '</text>',
             '<text class="bp-dg-compass" x="' + (W - M) + '" y="18" text-anchor="end">West ← → East</text>'];
  e.parts.forEach(function (p) {
    out.push('<rect class="bp-dg-elev is-' + _e(p.cls) + '" x="' + X(p.x) + '" y="' + Y(p.y + p.h) + '" width="' + p.w * S + '" height="' + p.h * S + '"/>');
  });
  (e.windows || []).forEach(function (w) {
    out.push('<rect class="bp-dg-elev-window" x="' + X(w[0]) + '" y="' + Y(w[1] + 3) + '" width="' + (0.8 * S) + '" height="' + (3 * S) + '"/>');
  });
  if (e.person) {                                  // about 4 cubits (6 feet) tall
    var px = X(e.person), g = Y(0), u = S;
    out.push('<g class="bp-dg-elev-person"><title>A person, about 6 feet tall</title><circle cx="' + px + '" cy="' + (g - 3.55 * u) + '" r="' + (0.45 * u) + '"/>' +
      '<path d="M' + px + ' ' + (g - 3.1 * u) + 'V' + (g - 1.6 * u) + 'M' + px + ' ' + (g - 1.6 * u) + 'L' + (px - 0.6 * u) + ' ' + g +
      'M' + px + ' ' + (g - 1.6 * u) + 'L' + (px + 0.6 * u) + ' ' + g + 'M' + (px - 0.8 * u) + ' ' + (g - 2.6 * u) + 'H' + (px + 0.8 * u) + '"/></g>');
  }
  out.push('<line class="bp-dg-elev-ground" x1="' + M + '" x2="' + (W - M) + '" y1="' + Y(0) + '" y2="' + Y(0) + '"/>');
  e.parts.forEach(function (p) {
    if (p.label) out.push('<text class="bp-dg-elev-label" x="' + X(p.lx) + '" y="' + Y(p.ly) + '">' + _e(p.label) + '</text>');
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--elev" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="' + _e(d.title + ', ' + e.label) + '">' + out.join('') + '</svg>';
}

function _planKey(d) {
  var by = {};
  d.shapes.forEach(function (s) { by[s.k] = s; });
  var un = d.unnumbered || ['court'];
  var ks = (d.order || []).concat(un).filter(function (k) { return by[k]; });
  return '<ol class="bp-diagram__parts">' + ks.map(function (k) {
    return '<li' + (un.indexOf(k) >= 0 ? ' class="is-unnumbered"' : '') + '><button type="button" data-k="' + _e(k) + '">' + _e(by[k].label) + '</button></li>';
  }).join('') + '</ol>';
}

function _planPanel(s) {
  if (!s) return '<p class="bp-diagram__hint">Choose a part of the drawing, or a name in the list, to read about it.</p>';
  return '<h4>' + _e(s.label) + '</h4><p>' + _e(s.note) + '</p><p class="bp-diagram__panel-foot">' + _refSpan(s.ref) +
    (s.a ? ' · <a class="wiki-link" href="' + _e(_href(s.a)) + '">Read the article</a>' : '') + '</p>';
}

function _wirePlan(fig, d) {
  var by = {};
  d.shapes.forEach(function (s) { by[s.k] = s; });
  var panel = fig.querySelector('.bp-diagram__panel');
  var pick = function (k) {
    fig.querySelectorAll('[data-k]').forEach(function (el) { el.classList.toggle('is-picked', el.getAttribute('data-k') === k); });
    panel.innerHTML = _planPanel(by[k]);
    wireRefLinks(panel);
  };
  fig.querySelectorAll('.bp-dg-spot, .bp-diagram__parts button').forEach(function (el) {
    el.addEventListener('click', function (ev) { ev.stopPropagation(); pick(el.getAttribute('data-k')); });
    el.addEventListener('keydown', function (ev) {
      if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); pick(el.getAttribute('data-k')); }
    });
  });
  var cur = fig.querySelector('.bp-dg-spot.is-current');
  if (cur) pick(cur.getAttribute('data-k'));
}

// ── Table (under a tree) ────────────────────────────────────────────────────────────────────
// d.table {caption, head[2], rows[{land, a, steps[{label, a, years, ref}]}]}: who held each land in turn.
function _tableHtml(t, slug) {
  if (!t) return '';
  var link = function (a, text) {
    return a ? '<a class="wiki-link' + (a === slug ? ' is-current' : '') + '" href="' + _e(_href(a)) + '">' + _e(text) + '</a>' : _e(text);
  };
  return '<div class="bp-diagram__table-wrap"><table class="bp-diagram__table"><caption>' + _e(t.caption) + '</caption>' +
    '<thead><tr><th scope="col">' + _e(t.head[0]) + '</th><th scope="col">' + _e(t.head[1]) + '</th></tr></thead><tbody>' +
    t.rows.map(function (r) {
      return '<tr><th scope="row">' + link(r.a, r.land) + '</th><td><ol class="bp-diagram__steps">' + r.steps.map(function (s) {
        return '<li>' + link(s.a, s.label) + ' <span class="bp-diagram__years">' + _e(s.years) + '</span>' +
          (s.ref ? ' ' + _refSpan(s.ref) : '') + '</li>';
      }).join('') + '</ol></td></tr>';
    }).join('') + '</tbody></table></div>';
}

// ── Parallel (two lists side by side) ───────────────────────────────────────────────────────
// d.top: names before the two lists begin, set in a block; d.segments in time order, each either
// shared (one name spanning both columns, with an alternative spelling in alt) or split (left and
// right lists, the shorter spread over the rows of the longer). left may hold {gap} notes for names
// a list leaves out. fourteen / fourteen_start / fourteen_end draw Matthew's three sets of fourteen.
function _parallelSvg(d, slug) {
  // BRK: room at the left for the brackets of fourteen and for notes beside Matthew's names;
  // NOTE: room at the right for notes beside shared names.
  var RH = 24, BRK = 212, CW = 190, GAPC = 26, BW = 172, SW = 250, NOTE = 150;
  var xL = BRK + CW / 2, xR = BRK + CW + GAPC + CW / 2, xM = (xL + xR) / 2;
  var W = BRK + CW * 2 + GAPC + NOTE, out = [], y = 34;
  var box = function (g, cx, w, cy, cls, noteLeft) {
    var cur = g.a && g.a === slug;
    var label = g.n + (g.alt ? ' · ' + g.alt : '');
    var inner = '<rect x="' + (cx - w / 2) + '" y="' + (cy - 9.5) + '" width="' + w + '" height="19" rx="9.5"/>' +
      '<text class="bp-dg-pname" x="' + cx + '" y="' + (cy + 4.5) + '">' + _e(label) + '</text>';
    var title = g.n + (g.note ? ', ' + g.note : '') + (g.alt ? ' (' + g.alt + ')' : '') + ' — ' + g.ref;
    var note = !g.note ? '' : '<text class="bp-dg-pnote" x="' + (noteLeft ? cx - w / 2 - 6 : cx + w / 2 + 6) + '" y="' + (cy + 4) + '"' +
      (noteLeft ? ' text-anchor="end"' : '') + '>' + _e(g.note) + '</text>';
    return _link(g.a, inner, title, 'bp-dg-pnode ' + (cls || '') + (cur ? ' is-current' : '') + (g.a ? '' : ' is-plain')) + note;
  };
  // column heads
  d.cols.forEach(function (c, i) {
    var cx = i ? xR : xL;
    out.push('<text class="bp-dg-head" x="' + cx + '" y="14">' + _e(c.label) + '</text>');
    out.push('<text class="bp-dg-sub bp-dg-csub" x="' + cx + '" y="28">' + _e(c.sub) + '</text>');
  });
  y += 10;
  // before the lists: a block of names, four to a row, in the Luke column's colour
  if (d.top) {
    var per = 4, cw2 = (CW * 2 + GAPC) / per, rows = Math.ceil(d.top.names.length / per);
    out.push('<text class="bp-dg-plabel" x="' + (BRK + CW + GAPC / 2) + '" y="' + (y + 4) + '">' + _e(d.top.label) + '</text>');
    y += 22;
    var y0 = y - 14;
    out.push('<rect class="bp-dg-pblock" x="' + BRK + '" y="' + y0 + '" width="' + (CW * 2 + GAPC) + '" height="' + (rows * RH + 6) + '" rx="8"/>');
    d.top.names.forEach(function (g, i) {
      var r = Math.floor(i / per), c = i % per;
      out.push(box(g, BRK + cw2 * c + cw2 / 2, cw2 - 12, y + r * RH, 'is-luke'));
    });
    y += rows * RH + 4;
    out.push('<path class="bp-dg-line" d="M' + xM + ' ' + (y0 + rows * RH + 6) + 'V' + (y + 4) + '"/>');
    y += 14;
  }
  var brackets = [], open = null;
  var startBracket = function (label, yy) { open = { label: label, y1: yy }; };
  var endBracket = function (yy) { if (open) { open.y2 = yy; brackets.push(open); open = null; } };
  var prev = null;                                 // where the line(s) from the last segment end: {split, y}
  d.segments.forEach(function (s) {
    if (s.shared) {
      if (prev && prev.split) {                   // the two lines join
        out.push('<path class="bp-dg-line" d="M' + xL + ' ' + prev.y + 'V' + (y - 16) + 'H' + xR + 'V' + prev.y + 'M' + xM + ' ' + (y - 16) + 'V' + (y - 9.5) + '"/>');
      } else if (prev) {
        out.push('<path class="bp-dg-line" d="M' + xM + ' ' + prev.y + 'V' + (y - 9.5) + '"/>');
      }
      if (s.fourteen_start) startBracket(s.fourteen_start, y - 10);
      if (s.fourteen) startBracket(s.fourteen, y - 10);
      s.shared.forEach(function (g, i) {
        if (i) out.push('<path class="bp-dg-line" d="M' + xM + ' ' + (y - RH + 9.5) + 'V' + (y - 9.5) + '"/>');
        out.push(box(g, xM, SW, y, 'is-shared'));
        y += RH;
      });
      if (s.fourteen) endBracket(y - RH + 10);
      if (s.fourteen_end) endBracket(y - RH + 10);
      prev = { split: false, y: y - RH + 9.5 };
      y += 12;
    } else {
      var L = s.left, R = s.right, n = Math.max(L.length, R.length);
      var top = y;
      if (prev) {                                 // the line forks
        out.push('<path class="bp-dg-line" d="M' + xM + ' ' + prev.y + 'V' + (y - 18) + 'M' + xL + ' ' + (y - 9.5) + 'V' + (y - 18) + 'H' + xR + 'V' + (y - 9.5) + '"/>');
      }
      if (s.fourteen) startBracket(s.fourteen, y - 10);
      [[L, xL, 'is-matthew'], [R, xR, 'is-luke']].forEach(function (side) {
        var list = side[0], step = (n - 1) / Math.max(list.length - 1, 1), lastY = null;
        list.forEach(function (g, i) {
          var cy = top + Math.round(i * step * 10) / 10 * RH;
          if (lastY !== null) out.push('<path class="bp-dg-line" d="M' + side[1] + ' ' + (lastY + 9.5) + 'V' + (cy - 9.5) + '"/>');
          if (g.gap) {
            var gl = _wrap(g.gap.replace(/ \(.*\)$/, ''), 24);
            gl.forEach(function (t, j) {
              out.push('<text class="bp-dg-pgap" x="' + side[1] + '" y="' + (cy + 4 + (j - (gl.length - 1) / 2) * 13) + '"><title>' + _e(g.gap) + '</title>' + _e(t) + '</text>');
            });
            lastY = cy - 2;
          } else {
            out.push(box(g, side[1], BW, cy, side[2], side[1] === xL));
            lastY = cy;
          }
        });
      });
      y = top + (n - 1) * RH;
      if (s.fourteen) endBracket(y + 10);
      prev = { split: true, y: y + 9.5 };
      y += RH + 14;
    }
  });
  // Matthew's sets of fourteen, as brackets at the left
  brackets.forEach(function (b) {
    var x = 112;
    out.push('<path class="bp-dg-bracket" d="M' + (x + 6) + ' ' + b.y1 + 'H' + x + 'V' + b.y2 + 'H' + (x + 6) + '"/>');
    _wrap(b.label, 15).forEach(function (line, i, all) {
      out.push('<text class="bp-dg-bracket-text" x="' + (x - 6) + '" y="' + ((b.y1 + b.y2) / 2 - (all.length - 1) * 7 + i * 14 + 4) + '">' + _e(line) + '</text>');
    });
  });
  var H = Math.ceil(y);
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--parallel" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="' + _e(d.title) + '">' + out.join('') + '</svg>';
}

// A plain list of both genealogies for screen readers and for copying.
function _parallelList(d) {
  var names = function (list) { return list.filter(function (g) { return g.n; }).map(function (g) { return g.n; }); };
  var mt = [], lk = names(d.top ? d.top.names : []);
  d.segments.forEach(function (s) {
    if (s.shared) { mt = mt.concat(names(s.shared)); lk = lk.concat(names(s.shared)); }
    else { mt = mt.concat(names(s.left)); lk = lk.concat(names(s.right)); }
  });
  return '<details class="bp-diagram__list"><summary>Both lists as text</summary>' +
    '<p><strong>' + _e(d.cols[0].label) + ':</strong> ' + _e(mt.join(', ')) + '.</p>' +
    '<p><strong>' + _e(d.cols[1].label) + ', in time order:</strong> ' + _e(lk.join(', ')) + '.</p></details>';
}

// ── Days (a harmony, day by day) ────────────────────────────────────────────────────────────
// d.days [{day, name, events[{t, refs[4], a, where, note, time}]}]; one column per Gospel shows
// whether that Gospel tells the event, and links its passage.
function _daysHtml(d, slug) {
  var G = d.gospels;
  var head = '<div class="bp-days__head" aria-hidden="true"><span></span>' + G.map(function (g) {
    return '<span class="bp-days__g">' + _e(g) + '</span>';
  }).join('') + '</div>';
  return '<div class="bp-days" role="list">' + head + d.days.map(function (day, di) {
    return '<section class="bp-days__day" role="listitem" aria-label="' + _e(day.day + ': ' + day.name) + '">' +
      '<h4 class="bp-days__name"><span class="bp-days__dow">' + _e(day.day) + '</span> ' + _e(day.name) + '</h4>' +
      '<ul class="bp-days__events">' + day.events.map(function (e) {
        var cur = e.a && e.a === slug;
        var title = e.a ? '<a class="wiki-link" href="' + _e(_href(e.a)) + '">' + _e(e.t) + '</a>' : _e(e.t);
        var meta = [e.time, e.where].filter(Boolean).map(_e).join(' · ');
        var cells = e.refs.map(function (r, i) {
          return r ? '<span class="bp-days__cell is-on" data-g="' + _e(G[i]) + '">' + _refSpan(r) + '</span>'
                   : '<span class="bp-days__cell" data-g="' + _e(G[i]) + '"><span class="bp-sr">Not in ' + _e(G[i]) + '</span></span>';
        }).join('');
        return '<li class="bp-days__ev' + (cur ? ' is-current' : '') + '"><div class="bp-days__what">' + title +
          (meta ? '<span class="bp-days__meta">' + meta + '</span>' : '') +
          (e.note ? '<span class="bp-days__note">' + _e(e.note) + '</span>' : '') + '</div>' +
          '<div class="bp-days__refs">' + cells + '</div></li>';
      }).join('') + '</ul></section>';
  }).join('') + '</div>';
}

// ── Chain (the covenants) ───────────────────────────────────────────────────────────────────
// d.cards [{k, name, a, with, promise, pref, sign, sref, christ, cref, note, implied}] as cards in
// order, joined by arrows; d.fulfilment under them all.
function _chainHtml(d, slug) {
  if (d.variant === 'steps') {                     // numbered questions, each opening its Question (d.cards: name, line, ref, slug; /biblepedia/q/<slug>/)
    return '<ol class="bp-chain bp-chain--steps">' + d.cards.map(function (l) {
      return '<li class="bp-chain__card is-step">' +
        '<h4 class="bp-chain__name">' + _e(l.name) + '</h4>' +
        '<p class="bp-chain__line">' + _e(l.line) + (l.ref ? ' ' + _refSpan(l.ref) : '') + '</p>' +
        (l.slug ? '<p class="bp-chain__open"><a href="' + _e(SITE + 'biblepedia/q/' + l.slug + '/') + '">Open the answer →</a></p>' : '') + '</li>';
    }).join('') + '</ol>';
  }
  return '<ol class="bp-chain">' + d.cards.map(function (l) {
    var cur = l.a && l.a === slug;
    var name = l.a ? '<a class="wiki-link" href="' + _e(_href(l.a)) + '">' + _e(l.name) + '</a>' : _e(l.name);
    return '<li class="bp-chain__card' + (l.implied ? ' is-implied' : '') + (cur ? ' is-current' : '') + '">' +
      '<h4 class="bp-chain__name">' + name + '</h4>' +
      '<p class="bp-chain__with">' + _e(l['with']) + '</p>' +
      '<p class="bp-chain__promise"><span class="bp-chain__k">Promise</span> ' + _e(l.promise) + ' ' + _refSpan(l.pref) + '</p>' +
      '<p class="bp-chain__sign"><span class="bp-chain__k">Sign</span> ' + _e(l.sign) + ' ' + _refSpan(l.sref) + '</p>' +
      '<p class="bp-chain__christ"><span class="bp-chain__k">In Christ</span> ' + _e(l.christ) + ' ' + _refSpan(l.cref) + '</p>' +
      (l.note ? '<p class="bp-chain__note">' + _e(l.note) + '</p>' : '') + '</li>';
  }).join('') + '</ol>' +
  (d.fulfilment ? '<p class="bp-chain__all">' + _e(d.fulfilment.text) + ' ' + _refSpan(d.fulfilment.ref) + '</p>' : '');
}

// ── Wheel (the feasts on the year) ──────────────────────────────────────────────────────────
// Twelve months clockwise from the top (d.months), the farming year inside (d.seasons, in months
// from 1), and the feasts as marks (d.shapes: k, label, m, d, d2, kind); choosing a mark fills the
// panel, as on a plan (_wirePlan).
function _wheelSvg(d, slug) {
  var W = 640, C = W / 2, R1 = 300, R2 = 246, R3 = 200, R4 = 150, out = [];
  var ang = function (mo) { return (mo - 1) / 12 * 2 * Math.PI - Math.PI / 2; };   // month 1.0 at the top
  var pt = function (r, a) { return [C + r * Math.cos(a), C + r * Math.sin(a)]; };
  var arc = function (r1, r2, a1, a2) {
    var p1 = pt(r1, a1), p2 = pt(r1, a2), p3 = pt(r2, a2), p4 = pt(r2, a1), big = a2 - a1 > Math.PI ? 1 : 0;
    return 'M' + p1 + 'A' + r1 + ' ' + r1 + ' 0 ' + big + ' 1 ' + p2 + 'L' + p3 + 'A' + r2 + ' ' + r2 + ' 0 ' + big + ' 0 ' + p4 + 'Z';
  };
  var textArc = function (id, r, a1, a2, flip) {      // a path for text along the ring, read left to right
    var p1 = pt(r, flip ? a2 : a1), p2 = pt(r, flip ? a1 : a2);
    return '<path id="' + id + '" d="M' + p1 + 'A' + r + ' ' + r + ' 0 0 ' + (flip ? 0 : 1) + ' ' + p2 + '" fill="none"/>';
  };
  var uid = 'wh' + Math.random().toString(36).slice(2, 7), defs = [];
  d.months.forEach(function (m, i) {
    var a1 = ang(i + 1), a2 = ang(i + 2), mid = (a1 + a2) / 2;
    var flip = Math.sin(mid) > 0.2;                  // lower half: write the other way so it is not upside down
    out.push('<path class="bp-dg-month' + (i % 2 ? ' is-alt' : '') + '" d="' + arc(R1, R2, a1, a2) + '"><title>' +
      _e((m.name || m.later) + (m.name && m.later ? ' (' + m.later + ')' : '') + ', month ' + (i + 1) + ', about ' + m.ours + (m.ref ? ' — ' + m.ref : '')) + '</title></path>');
    defs.push(textArc(uid + 'm' + i, flip ? R2 + 15 : R1 - 21, a1, a2, flip));
    defs.push(textArc(uid + 'o' + i, flip ? R2 + 31 : R1 - 37, a1, a2, flip));
    var nm = m.name ? m.name + (m.later ? ' (' + m.later + ')' : '') : '(' + m.later + ')';
    var label = '<textPath href="#' + uid + 'm' + i + '" startOffset="50%">' + (i + 1) + ' ' + _e(nm) + '</textPath>';
    out.push(m.a ? '<a href="' + _e(_href(m.a)) + '"><text class="bp-dg-month-label">' + label + '</text></a>'
                 : '<text class="bp-dg-month-label' + (m.name ? '' : ' is-later') + '">' + label + '</text>');
    out.push('<text class="bp-dg-month-ours"><textPath href="#' + uid + 'o' + i + '" startOffset="50%">' + _e(m.ours) + '</textPath></text>');
  });
  d.seasons.forEach(function (s, i) {
    var a1 = ang(s.from), a2 = ang(s.to), mid = (a1 + a2) / 2, flip = Math.sin(mid) > 0.2;
    out.push('<path class="bp-dg-season is-s' + i + '" d="' + arc(R2 - 2, R3, a1, a2) + '"><title>' + _e(s.label + (s.ref ? ' — ' + s.ref : '')) + '</title></path>');
    defs.push(textArc(uid + 's' + i, flip ? R3 + 16 : R2 - 26, a1, a2, flip));
    var words = _wrap(s.label, Math.max(10, Math.round((a2 - a1) * (R2 - 22) / 6.6)));
    out.push('<text class="bp-dg-season-label"><textPath href="#' + uid + 's' + i + '" startOffset="50%">' + _e(words[0]) + '</textPath></text>');
    if (words[1]) {
      defs.push(textArc(uid + 't' + i, flip ? R3 + 30 : R2 - 40, a1, a2, flip));
      out.push('<text class="bp-dg-season-label"><textPath href="#' + uid + 't' + i + '" startOffset="50%">' + _e(words.slice(1).join(' ')) + '</textPath></text>');
    }
  });
  // feasts: a mark on the inner edge of the farming ring. Feasts that fall close together form a
  // group; a group's names are stacked inside the ring, each joined to its own mark by a leader.
  var fs = d.shapes.map(function (f) {
    var a1 = ang(f.m + (f.d - 1) / 30), a2 = ang(f.m + ((f.d2 || f.d) - 1) / 30 + 1 / 30);
    return { f: f, a1: a1, a2: a2, at: a1 + Math.min(a2 - a1, 0.05) / 2 };
  }).sort(function (x, y) { return x.at - y.at; });
  var groups = [];
  fs.forEach(function (x) {
    var g = groups[groups.length - 1];
    if (g && x.at - g[g.length - 1].at < 0.3) g.push(x); else groups.push([x]);
  });
  groups.forEach(function (g) {
    var mean = g.reduce(function (t, x) { return t + x.at; }, 0) / g.length;
    var base = pt(R4 - 6, mean), down = Math.sin(mean) < 0.3;   // upper half: stack downwards
    var side = Math.cos(mean), anchor = Math.abs(side) < 0.45 ? 'middle' : side > 0 ? 'end' : 'start';
    g.forEach(function (x, j) {
      var f = x.f, cur = f.a && f.a === slug;
      var dotR = R3 - 7 - (g.length > 1 ? j * 11 : 0);
      var p = pt(dotR, x.at);
      var ly = base[1] + (down ? j : -(g.length - 1 - j)) * 17;
      var lx = base[0];
      var gg = f.d2 ? '<path class="bp-dg-feast-span" d="' + arc(R3 + 1, R3 - 4, x.a1, x.a2) + '"/>' : '';
      gg += '<path class="bp-dg-leader" d="M' + p[0] + ' ' + p[1] + 'L' + lx + ' ' + (ly - 5) + '"/>';
      gg += '<circle class="bp-dg-feast-dot" cx="' + p[0] + '" cy="' + p[1] + '" r="6"/>';
      gg += '<text class="bp-dg-feast-label" x="' + lx + '" y="' + ly + '" text-anchor="' + anchor + '">' + _e(f.label) + '</text>';
      out.push('<g class="bp-dg-spot bp-dg-feast is-' + f.kind + (cur ? ' is-current' : '') + '" data-k="' + _e(f.k) + '" tabindex="0" role="button" aria-label="' +
        _e(f.label) + '"><title>' + _e(f.label) + '</title>' + gg + '</g>');
    });
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--wheel" viewBox="0 0 ' + W + ' ' + W + '" width="' + W + '" height="' + W +
    '" role="group" aria-label="' + _e(d.title) + '"><defs>' + defs.join('') + '</defs>' + out.join('') + '</svg>';
}

// ── Weeks (Daniel 9, one bar per reading) ───────────────────────────────────────────────────
// d.readings [{label, who, start, ends[3] (end of the 7, the 62, and the last week; null if it is
// future), marks[{y, label, ref}], note, future, gap}]; years BC are negative.
function _weeksSvg(d, slug) {
  var L = 44, FUT = 150, W = 960, K = (W - L - FUT - 20) / (d.to - d.from), ROWH = 132, TOP = 34;
  var X = function (yr) { return L + (yr - d.from) * K; };
  var yrText = function (y) { return y < 0 ? Math.round(-y) + ' BC' : 'AD ' + Math.round(y); };
  var H = TOP + d.readings.length * ROWH + 10, out = [];
  for (var yr = -600; yr <= d.to; yr += 100) {
    out.push('<line class="bp-dg-tick" x1="' + X(yr) + '" x2="' + X(yr) + '" y1="' + (TOP - 6) + '" y2="' + (H - 6) + '"/>');
    out.push('<text class="bp-dg-year is-mid" x="' + X(yr) + '" y="' + (TOP - 12) + '">' + (yr === 0 ? 'BC | AD' : yrText(yr)) + '</text>');
  }
  out.push('<text class="bp-dg-year is-mid" x="' + (W - FUT / 2 - 6) + '" y="' + (TOP - 12) + '">Still to come</text>');
  d.readings.forEach(function (r, i) {
    var y0 = TOP + i * ROWH, by = y0 + 40, BH = 22;
    out.push('<text class="bp-dg-wk-title" x="' + (L - 28) + '" y="' + (y0 + 14) + '">' + _e(r.label) + '</text>');
    out.push('<text class="bp-dg-wk-who" x="' + (L - 28) + '" y="' + (y0 + 29) + '">' + _e(r.who) + '</text>');
    var segs = [[r.start, r.ends[0], '7 weeks', 'is-seven'], [r.ends[0], r.ends[1], '62 weeks', 'is-sixtytwo']];
    if (r.ends[2] !== null) segs.push([r.ends[1], r.ends[2], '1', 'is-one']);
    segs.forEach(function (sg) {
      var x1 = X(sg[0]), x2 = Math.max(X(sg[1]), x1 + 4);
      out.push('<rect class="bp-dg-wk ' + sg[3] + '" x="' + x1 + '" y="' + by + '" width="' + (x2 - x1) + '" height="' + BH + '"><title>' +
        _e(sg[2] + (sg[2] === '1' ? ' week' : '') + ': ' + yrText(sg[0]) + ' to ' + yrText(sg[1])) + '</title></rect>');
      if (x2 - x1 > 46) out.push('<text class="bp-dg-wk-label" x="' + ((x1 + x2) / 2) + '" y="' + (by + 15) + '">' + _e(sg[2]) + '</text>');
    });
    if (r.ends[2] !== null) {                         // the middle of the last week
      var xm = X((r.ends[1] + r.ends[2]) / 2);
      out.push('<line class="bp-dg-wk-mid" x1="' + xm + '" x2="' + xm + '" y1="' + (by - 3) + '" y2="' + (by + BH + 3) + '"/>');
    }
    if (r.future) {                                   // a gap, then the last week to come
      var gx1 = X(r.ends[1]) + 2, fx = W - FUT + 6;
      out.push('<path class="bp-dg-wk-gap" d="M' + gx1 + ' ' + (by + BH / 2) + 'H' + (fx - 8) + '"/>');
      out.push('<text class="bp-dg-wk-gap-label" x="' + ((X(d.to) + gx1) / 2 + 30) + '" y="' + (by - 4) + '">' + _e(r.gap || '') + ' …</text>');
      out.push('<rect class="bp-dg-wk is-one is-future" x="' + fx + '" y="' + by + '" width="' + (FUT - 26) + '" height="' + BH + '"><title>' + _e(r.future.label) + '</title></rect>');
      out.push('<text class="bp-dg-wk-label" x="' + (fx + (FUT - 26) / 2) + '" y="' + (by + 15) + '">1 week</text>');
    }
    // marks under the bar, staggered so neighbours do not collide
    var lastX = -1e9, row = 0;
    r.marks.forEach(function (m) {
      var x = X(m.y);
      row = x - lastX < 170 ? Math.min(row + 1, 2) : 0;
      lastX = x;
      var ty = by + BH + 15 + row * 14;
      out.push('<line class="bp-dg-wk-tick" x1="' + x + '" x2="' + x + '" y1="' + (by + BH) + '" y2="' + (ty - 10) + '"/>');
      var anchor = x > W - FUT - 150 ? 'end' : x < L + 130 ? 'start' : 'middle';
      out.push('<text class="bp-dg-wk-mark" x="' + x + '" y="' + ty + '" text-anchor="' + anchor + '"><title>' + _e(m.label + (m.ref ? ' — ' + m.ref : '')) + '</title>' +
        _e(yrText(m.y) + ': ' + m.label) + '</text>');
    });
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--weeks" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="' + _e(d.title) + '">' + out.join('') + '</svg>';
}

function _weeksNotes(d) {
  return '<div class="bp-diagram__views">' + d.readings.map(function (r) {
    return '<div class="bp-diagram__view"><h4>' + _e(r.label) + '</h4><p>' + _e(r.note) + '</p></div>';
  }).join('') + '</div>' + (d.aims ? '<p class="bp-diagram__caption">' + _e(d.aims) + '</p>' : '');
}

// ── Cycle (the judges) ──────────────────────────────────────────────────────────────────────
// d.steps round a circle with arrows between them, d.worse in the middle; then d.bars, one row per
// judge: years under an enemy (opp) and years of rest or rule (rest), to scale.
function _cycleSvg(d) {
  var W = 660, H = 430, C = [W / 2, H / 2], R = 150, BW = 176, BH = 66, out = [];
  var n = d.steps.length;
  var at = function (i) { var a = -Math.PI / 2 + i * 2 * Math.PI / n; return [C[0] + R * 1.25 * Math.cos(a), C[1] + R * Math.sin(a)]; };
  out.push('<defs><marker id="bp-dg-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">' +
    '<path d="M0 0L10 5L0 10z" class="bp-dg-arrowhead"/></marker></defs>');
  d.steps.forEach(function (s, i) {                 // arrows first, so the boxes sit on top
    var a1 = -Math.PI / 2 + (i + 0.3) * 2 * Math.PI / n, a2 = -Math.PI / 2 + (i + 0.7) * 2 * Math.PI / n;
    var p1 = [C[0] + R * 1.25 * Math.cos(a1), C[1] + R * Math.sin(a1)], p2 = [C[0] + R * 1.25 * Math.cos(a2), C[1] + R * Math.sin(a2)];
    out.push('<path class="bp-dg-cycle-arrow" d="M' + p1 + 'A' + (R * 1.25) + ' ' + R + ' 0 0 1 ' + p2 + '" marker-end="url(#bp-dg-arrow)"/>');
  });
  d.steps.forEach(function (s, i) {
    var p = at(i), x = p[0] - BW / 2, y = p[1] - BH / 2;
    var lines = _wrap('"' + s.quote + '"', 30);
    out.push('<g class="bp-dg-cycle-step is-s' + i + '"><title>' + _e(s.label + ': ' + s.quote + ' — ' + s.ref) + '</title>' +
      '<rect x="' + x + '" y="' + y + '" width="' + BW + '" height="' + BH + '" rx="10"/>' +
      '<text class="bp-dg-cycle-label" x="' + p[0] + '" y="' + (y + 18) + '">' + (i + 1) + '. ' + _e(s.label) + '</text>' +
      lines.map(function (l, j) { return '<text class="bp-dg-cycle-quote" x="' + p[0] + '" y="' + (y + 34 + j * 13) + '">' + _e(l) + '</text>'; }).join('') +
      '<text class="bp-dg-cycle-ref" x="' + (x + BW - 6) + '" y="' + (y + BH - 5) + '">' + _e(s.ref) + '</text></g>');
  });
  if (d.worse) {
    _wrap('…and ' + '"' + d.worse.quote + '"', 24).concat([d.worse.ref]).forEach(function (l, j, all) {
      out.push('<text class="bp-dg-cycle-centre' + (j === all.length - 1 ? ' is-ref' : '') + '" x="' + C[0] + '" y="' + (C[1] - (all.length - 1) * 8 + j * 16 + 4) + '">' + _e(l) + '</text>');
    });
  }
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--cycle" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="' + _e(d.title) + ': ' + _e(d.steps.map(function (s) { return s.label; }).join(', ')) + '">' + out.join('') + '</svg>';
}

function _judgeBarsSvg(d, slug) {
  var RH = 34, NAME = 190, K = 3.2, TEXT = NAME + 104 * K + 12, W = TEXT + 470, TOP = 26, out = [];
  var H = TOP + d.bars.length * RH + 8;
  out.push('<text class="bp-dg-head is-start" x="4" y="16">Judge</text>');
  out.push('<text class="bp-dg-head is-start" x="' + NAME + '" y="16">Years, to scale</text>');
  for (var yr = 0; yr <= 100; yr += 20) {
    out.push('<line class="bp-dg-tick" x1="' + (NAME + yr * K) + '" x2="' + (NAME + yr * K) + '" y1="' + (TOP - 4) + '" y2="' + (H - 6) + '"/>');
  }
  d.bars.forEach(function (b, i) {
    var y = TOP + i * RH, cur = b.a && b.a === slug, x = NAME, inner = '';
    inner += '<text class="bp-dg-judge-name" x="4" y="' + (y + 14) + '">' + _e(b.label) + '</text>';
    if (b.tribe) inner += '<text class="bp-dg-judge-tribe" x="4" y="' + (y + 28) + '">' + _e(b.tribe) + '</text>';
    var parts = [];
    if (b.opp) {
      inner += '<rect class="bp-dg-jbar is-opp" x="' + x + '" y="' + (y + 6) + '" width="' + (b.opp * K) + '" height="18"><title>' + _e(b.opp + ' years under ' + b.enemy + ' — ' + b.oref) + '</title></rect>';
      x += b.opp * K;
      parts.push(b.opp + ' years under ' + b.enemy);
    }
    if (b.rest) {
      inner += '<rect class="bp-dg-jbar is-' + b.rkind + '" x="' + x + '" y="' + (y + 6) + '" width="' + (b.rest * K) + '" height="18"><title>' + _e(b.rest + ' years — ' + b.rref) + '</title></rect>';
      parts.push(b.rkind === 'rest' ? 'rest ' + b.rest + ' years' : b.rkind === 'king' ? 'reigned ' + b.rest + ' years' : 'judged ' + b.rest + ' years');
    }
    if (!b.opp && !b.rest && b.enemy) parts.push('against ' + b.enemy);
    var refs = [b.oref, b.rref].filter(Boolean).map(function (r) { return r.replace('Judges ', ''); }).join(', ');
    inner += '<text class="bp-dg-judge-text" x="' + TEXT + '" y="' + (y + 14) + '">' + _e(parts.join(' · ')) + (refs ? ' <tspan class="bp-dg-judge-ref">(' + _e(refs) + ')</tspan>' : '') + '</text>';
    if (b.note) inner += '<text class="bp-dg-judge-note" x="' + TEXT + '" y="' + (y + 28) + '">' + _e(b.note) + '</text>';
    out.push(_link(b.a, inner, b.label + ': ' + parts.join('; '), 'bp-dg-judge' + (cur ? ' is-current' : '') + (b.rkind === 'king' ? ' is-usurper' : '')));
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--judges" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="The judges and their years">' + out.join('') + '</svg>';
}

function _cycleLegend(d) {
  var sw = function (cls, text) { return '<span class="bp-diagram__key"><i class="bp-dg-swatch ' + cls + '"></i>' + _e(text) + '</span>'; };
  return '<p class="bp-diagram__legend">' + sw('is-opp', 'Under an enemy') + sw('is-rest', 'The land had rest') +
    sw('is-judged', 'Judged Israel') + sw('is-king', 'Abimelech reigned') + '</p>' +
    (d.end ? '<p class="bp-diagram__caption"><em>"' + _e(d.end.quote) + '"</em> ' + _refSpan(d.end.ref) + '</p>' : '');
}

// ── Acts (rings of Acts 1:8, then a timeline of the years with Paul's letters) ─────────────────
// d.rings: three {label, chapters, events}; d.phases: [from, to, label, ring, ref]; d.after: the
// years after Acts; d.fixed: dates fixed outside the Bible; d.letters: [year, label, where, a, ref, alt].
function _actsRingsSvg(d) {
  var W = 660, H = 300, C = [150, 150], R = [52, 98, 144], out = [];
  for (var i = 2; i >= 0; i--) out.push('<circle class="bp-dg-ring is-r' + i + '" cx="' + C[0] + '" cy="' + C[1] + '" r="' + R[i] + '"/>');
  d.rings.forEach(function (r, i) {
    var ly = i === 0 ? C[1] - 4 : C[1] - (R[i] + R[i - 1]) / 2 - 4;
    out.push('<text class="bp-dg-ring-label" x="' + C[0] + '" y="' + ly + '">' + _e(r.label) + '</text>');
    out.push('<text class="bp-dg-ring-ch" x="' + C[0] + '" y="' + (ly + 13) + '">' + _e(r.chapters) + '</text>');
    var top = 20 + i * 92;
    out.push('<text class="bp-dg-ring-head is-r' + i + '" x="324" y="' + (top + 8) + '">' + _e(r.label) + ' · ' + _e(r.chapters) + '</text>');
    r.events.forEach(function (ev, j) {
      out.push('<text class="bp-dg-ring-ev" x="334" y="' + (top + 25 + j * 14) + '">· ' + _e(ev) + '</text>');
    });
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--rings" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="Acts 1:8: ' + _e(d.rings.map(function (r) { return r.label + ', ' + r.chapters; }).join('; ')) + '">' + out.join('') + '</svg>';
}

// Spread labels that want to sit at ys so that no two are closer than gap; returns the new ys.
function _spread(ys, gap, min) {
  var out = [], last = -1e9;
  ys.forEach(function (y) { var v = Math.max(y, last + gap, min || -1e9); out.push(v); last = v; });
  return out;
}

function _actsTimelineSvg(d, slug) {
  var K = 22, TOP = 34, AX = 52, BAR = 60, PL = 84, LD = 330, LL = 344, W = 660, out = [];
  var Y = function (yr) { return TOP + (yr - d.from) * K; };
  var H = Y(d.to) + 16;
  out.push('<text class="bp-dg-head is-start" x="' + PL + '" y="16">In Acts</text>');
  out.push('<text class="bp-dg-head is-start" x="' + LL + '" y="16">Paul\'s letters, where he wrote them</text>');
  for (var yr = d.from; yr <= d.to; yr += 2) {
    out.push('<line class="bp-dg-tick" x1="' + (AX - 4) + '" x2="' + AX + '" y1="' + Y(yr) + '" y2="' + Y(yr) + '"/>');
    out.push('<text class="bp-dg-year" x="' + (AX - 8) + '" y="' + (Y(yr) + 4) + '">AD ' + yr + '</text>');
  }
  out.push('<line class="bp-dg-axis" x1="' + AX + '" x2="' + AX + '" y1="' + TOP + '" y2="' + Y(d.to) + '"/>');
  // fixed dates: a dashed rule across both columns
  d.fixed.forEach(function (f) {
    out.push('<line class="bp-dg-fixed" x1="' + (AX - 4) + '" x2="' + (BAR + 18) + '" y1="' + Y(f.y) + '" y2="' + Y(f.y) + '"/>');
    out.push('<line class="bp-dg-fixed" x1="' + (LD - 14) + '" x2="' + (LD + 10) + '" y1="' + Y(f.y) + '" y2="' + Y(f.y) + '"/>');
  });
  // left column: phases and fixed dates share one list of labels
  var left = d.phases.map(function (p) { return {y: Y((p[0] + p[1]) / 2), p: p}; })
    .concat((d.after || []).map(function (p) { return {y: Y((p[0] + p[1]) / 2), p: p, after: true}; }))
    .concat(d.fixed.map(function (f) { return {y: Y(f.y), f: f}; }))
    .sort(function (a, b) { return a.y - b.y; });
  var ly = _spread(left.map(function (l) { return l.y; }), 15, TOP + 4);
  d.phases.forEach(function (p) {
    out.push('<rect class="bp-dg-phase is-r' + p[3] + '" x="' + BAR + '" y="' + Y(p[0]) + '" width="14" height="' + Math.max(3, (p[1] - p[0]) * K - 1) + '" rx="2"><title>' +
      _e(p[2] + ' — ' + p[4]) + '</title></rect>');
  });
  (d.after || []).forEach(function (p) {
    out.push('<rect class="bp-dg-phase is-after" x="' + BAR + '" y="' + Y(p[0]) + '" width="14" height="' + ((p[1] - p[0]) * K) + '" rx="2"/>');
  });
  left.forEach(function (l, i) {
    var y = ly[i];
    if (Math.abs(y - l.y) > 2) out.push('<path class="bp-dg-lead" d="M' + (BAR + 16) + ' ' + l.y + 'L' + (PL - 3) + ' ' + (y - 4) + '"/>');
    if (l.f) out.push('<text class="bp-dg-fixed-label" x="' + PL + '" y="' + y + '">' + _e(l.f.label) + ', AD ' + _e(l.f.when || String(l.f.y)) +
      (l.f.ref ? ' (' + _e(l.f.ref) + ')' : '') + '</text>');
    else out.push('<text class="bp-dg-phase-label' + (l.after ? ' is-after' : '') + '" x="' + PL + '" y="' + y + '">' + _e(l.p[2]) +
      ' <tspan class="bp-dg-phase-ref">' + _e(l.after ? l.p[3] : l.p[4]) + '</tspan></text>');
  });
  // right column: the letters
  var letters = d.letters.slice().sort(function (a, b) { return a[0] - b[0]; });
  var ry = _spread(letters.map(function (L) { return Y(L[0]); }), 28, TOP + 4);
  letters.forEach(function (L, i) {
    var y0 = Y(L[0]), y = ry[i], cur = L[3] && L[3] === slug;
    out.push('<circle class="bp-dg-letter-dot' + (L[5] ? ' is-alt' : '') + '" cx="' + LD + '" cy="' + y0 + '" r="4.5"/>');
    if (Math.abs(y - y0) > 2) out.push('<path class="bp-dg-lead" d="M' + (LD + 5) + ' ' + y0 + 'L' + (LL - 3) + ' ' + (y - 4) + '"/>');
    var inner = '<text class="bp-dg-letter' + (cur ? ' is-current' : '') + '" x="' + LL + '" y="' + y + '">' + _e(L[1]) + '</text>' +
      '<text class="bp-dg-letter-where" x="' + LL + '" y="' + (y + 13) + '">' + _e(L[2]) + ' · about AD ' + Math.floor(L[0]) + '</text>';
    out.push(_link(L[3], inner, L[1] + ', ' + L[2] + ' — ' + L[4], 'bp-dg-letter-g' + (cur ? ' is-current' : '')));
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--acts" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="Timeline of Acts, AD ' + d.from + ' to ' + d.to + ', with Paul\'s letters">' + out.join('') + '</svg>';
}

function _actsLegend() {
  var sw = function (cls, text) { return '<span class="bp-diagram__key"><i class="bp-dg-swatch ' + cls + '"></i>' + _e(text) + '</span>'; };
  return '<p class="bp-diagram__legend">' + sw('is-r0', 'Jerusalem') + sw('is-r1', 'Judea and Samaria') + sw('is-r2', 'To the ends of the earth') +
    sw('is-after', 'After Acts') + '<span class="bp-diagram__key"><i class="bp-dg-swatch is-fixed"></i>Date fixed outside the Bible</span>' +
    '<span class="bp-diagram__key"><i class="bp-dg-swatch is-alt"></i>Other possible date</span></p>';
}

// ── Compare (one set of names in several lists) ─────────────────────────────────────────────
// d.cols: [{label, ref}]; d.groups: [{label, rows: [{who, a, note, cells: [[place, name]]}]}].
function _compareHtml(d, slug) {
  var link = function (a, text) {
    return a ? '<a class="wiki-link' + (a === slug ? ' is-current' : '') + '" href="' + _e(_href(a)) + '">' + _e(text) + '</a>' : _e(text);
  };
  var n = d.cols.length + 1;
  // d.fold: on a phone each row becomes a card, each cell headed by its column (data-col), one row at a time
  return '<div class="bp-diagram__table-wrap"><table class="bp-diagram__table bp-diagram__compare' + (d.fold ? ' is-fold' : '') + '"><thead><tr><th scope="col">' + _e(d.rowhead || 'Apostle') + '</th>' +
    d.cols.map(function (c, i) {
      return '<th scope="col">' + (d.colnote ? '<span class="bp-dg-cmp-col">' + _e(c.label) + '</span>' : '') + (c.ref ? _refSpan(c.ref) : '') +
        (d.colnote ? '<span class="bp-dg-cmp-note">' + _e(d.colnote[i]) + '</span>' : '') + '</th>';
    }).join('') + '</tr></thead>' +
    d.groups.map(function (g, gi) {
      return '<tbody class="is-g' + gi + '"><tr class="bp-dg-cmp-group"><th colspan="' + n + '" scope="rowgroup">' + _e(g.label) + '</th></tr>' +
        g.rows.map(function (r) {
          return '<tr' + (r.a && r.a === slug ? ' class="is-current"' : '') + '><th scope="row">' + link(r.a, r.who) +
            (r.note ? '<span class="bp-dg-cmp-note">' + _e(r.note) + '</span>' : '') + '</th>' +
            r.cells.map(function (c, ci) {
              return '<td' + (d.fold ? ' data-col="' + _e(d.cols[ci].label) + '"' : '') + '>' + (c[0] ? '<b class="bp-dg-cmp-n">' + c[0] + '</b> ' : '') + _e(c[1]) + '</td>';
            }).join('') + '</tr>';
        }).join('') + '</tbody>';
    }).join('') + '</table></div>';
}


// ── Life (phases to scale, with the feasts that date them and the Gospels that tell them) ──
// d.phases: [{label, short, when, before?, from, to, g: [Mt, Mk, Lk, Jn] (1, 0.5 or 0), events, more}];
// d.feasts: [month, label, ref, p|f|m]; d.months: the length of the scale.
function _lifeSvg(d) {
  var LAB = 70, PRE = 76, GAP = 22, K = 17, X0 = LAB + PRE + GAP, W = X0 + d.months * K + 20;
  var SY = 58, SH = 34, GY = SY + SH + 16, GH = 15, out = [];
  var X = function (m) { return X0 + m * K; };
  var GN = ['Matthew', 'Mark', 'Luke', 'John'];
  var H = GY + 4 * (GH + 5) + 6;
  // feasts: a tick down to the strip, labels in two staggered rows
  d.feasts.forEach(function (f, i) {
    var x = X(f[0]), y = 12 + (i % 3) * 14;
    var half = (f[1].length + f[2].length + 1) * 3.3, tx = x, anchor = '';
    if (x + half > W - 4) { tx = x + 4; anchor = ' style="text-anchor:end"'; }
    out.push('<line class="bp-dg-life-tick is-' + f[3] + '" x1="' + x + '" x2="' + x + '" y1="' + (y + 4) + '" y2="' + (GY + 4 * (GH + 5) - 5) + '"/>');
    out.push('<text class="bp-dg-life-feast is-' + f[3] + '" x="' + tx + '" y="' + y + '"' + anchor + '><title>' + _e(f[1] + ' — ' + f[2]) + '</title>' + _e(f[1]) +
      ' <tspan class="bp-dg-life-feast-ref">' + _e(f[2]) + '</tspan></text>');
  });
  var span = function (p) { return p.before ? [LAB, LAB + PRE] : [X(p.from), Math.max(X(p.to), X(p.from) + 10)]; };
  d.phases.forEach(function (p, i) {
    var s = span(p), w = s[1] - s[0];
    var label = (i + 1) + (w > (p.short.length + 3) * 7 ? ' ' + p.short : '');
    out.push('<g class="bp-dg-life-phase is-p' + i + '"><title>' + _e((i + 1) + '. ' + p.label + ' (' + p.when + ')') + '</title>' +
      '<rect x="' + (s[0] + 0.5) + '" y="' + SY + '" width="' + (w - 1) + '" height="' + SH + '" rx="4"/>' +
      '<text class="bp-dg-life-plabel" x="' + (s[0] + w / 2) + '" y="' + (SY + SH / 2 + 4.5) + '">' + _e(label) + '</text></g>');
    p.g.forEach(function (v, j) {
      if (!v) return;
      out.push('<rect class="bp-dg-life-g' + (v < 1 ? ' is-part' : '') + '" x="' + (s[0] + 0.5) + '" y="' + (GY + j * (GH + 5)) + '" width="' + (w - 1) +
        '" height="' + GH + '" rx="3"><title>' + _e(GN[j] + ': ' + p.label + (v < 1 && p.gnote ? ' — ' + p.gnote : '')) + '</title></rect>');
    });
  });
  // the break between the not-to-scale birth block and the scale
  var bx = LAB + PRE + GAP / 2;
  out.push('<path class="bp-dg-life-break" d="M' + (bx - 4) + ' ' + (SY - 4) + 'l8 ' + (SH + 8) + '"/>');
  GN.forEach(function (g, j) {
    out.push('<text class="bp-dg-life-gname" x="' + (LAB - 8) + '" y="' + (GY + j * (GH + 5) + 11.5) + '">' + g + '</text>');
  });
  out.push('<text class="bp-dg-life-gname" x="' + (LAB - 8) + '" y="' + (SY + SH / 2 + 4.5) + '">Part</text>');
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--life" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="' + _e(d.title + ': ' + d.phases.map(function (p) { return p.label; }).join(', ')) + '">' + out.join('') + '</svg>';
}

function _lifeCards(d, slug) {
  var GL = ['Mt', 'Mk', 'Lk', 'Jn'];
  var link = function (a, text) {
    return a ? '<a class="wiki-link' + (a === slug ? ' is-current' : '') + '" href="' + _e(_href(a)) + '">' + _e(text) + '</a>' : _e(text);
  };
  return '<ol class="bp-life">' + d.phases.map(function (p, i) {
    var cur = p.events.some(function (e) { return e.a && e.a === slug; });
    return '<li class="bp-life__card is-p' + i + (cur ? ' is-current' : '') + '">' +
      '<h4><span class="bp-life__n">' + (i + 1) + '</span> ' + _e(p.label) + '</h4>' +
      '<p class="bp-life__when">' + _e(p.when) + ' · told by ' + p.g.map(function (v, j) { return v ? GL[j] + (v < 1 ? '*' : '') : ''; }).filter(Boolean).join(', ') +
      (p.gnote ? '<br>* ' + _e(p.gnote) : '') + '</p>' +
      '<ul>' + p.events.map(function (e) { return '<li>' + link(e.a, e.t) + ' ' + _refSpan(e.ref) + '</li>'; }).join('') + '</ul>' +
      (p.more ? '<p class="bp-life__more"><a href="' + _e(_href(p.more.a)) + '#diagram-passion-week">' + _e(p.more.label) + ' →</a></p>' : '') +
      '</li>';
  }).join('') + '</ol>';
}

function _lifeLegend() {
  return '<p class="bp-diagram__legend"><span class="bp-diagram__key"><i class="bp-dg-swatch is-life-p"></i>Passover</span>' +
    '<span class="bp-diagram__key"><i class="bp-dg-swatch is-life-m"></i>A feast that may be a Passover</span>' +
    '<span class="bp-diagram__key"><i class="bp-dg-swatch is-life-f"></i>Another feast</span>' +
    '<span class="bp-diagram__key"><i class="bp-dg-swatch is-life-g"></i>The Gospel tells this part</span></p>';
}


// ── Ark (Noah's ark to scale, inside, the numbers and the flood year) ──────────────────────
function _arkCompareSvg(d, slug) {
  var LAB = 250, K = 1.15, RH = 30, TOP = 26, W = LAB + 400 * K + 120, out = [];
  var H = TOP + d.compare.length * RH + 6;
  out.push('<text class="bp-dg-head is-start" x="4" y="14">Lengths to scale (heights not to scale)</text>');
  for (var m = 0; m <= 400; m += 100) {
    out.push('<line class="bp-dg-tick" x1="' + (LAB + m * K) + '" x2="' + (LAB + m * K) + '" y1="' + (TOP - 4) + '" y2="' + (H - 4) + '"/>');
    out.push('<text class="bp-dg-year is-mid" x="' + (LAB + m * K) + '" y="' + (TOP - 8) + '">' + m + ' m</text>');
  }
  d.compare.forEach(function (c, i) {
    var y = TOP + i * RH + 6, x = LAB, w = c[1] * K, h = 16, mid = y + h / 2, g = '';
    if (c[2] === 'ark') g = '<rect class="bp-dg-ark-hull" x="' + x + '" y="' + (y - 2) + '" width="' + w + '" height="' + (h + 4) + '" rx="1"/>';
    else if (c[2] === 'ship') g = '<path class="bp-dg-ship" d="M' + x + ' ' + (y + 4) + 'H' + (x + w) + 'L' + (x + w - 10) + ' ' + (y + h) + 'H' + (x + 6) + 'Z"/>' +
      '<rect class="bp-dg-ship" x="' + (x + w * 0.2) + '" y="' + y + '" width="' + (w * 0.55) + '" height="4"/>';
    else if (c[2] === 'sail') g = '<path class="bp-dg-ship" d="M' + x + ' ' + (y + 9) + 'H' + (x + w) + 'L' + (x + w - 4) + ' ' + (y + h) + 'H' + (x + 3) + 'Z"/>' +
      '<path class="bp-dg-sail" d="M' + (x + w * 0.5) + ' ' + (y - 4) + 'V' + (y + 9) + 'M' + (x + w * 0.5) + ' ' + (y - 2) + 'L' + (x + w * 0.85) + ' ' + (y + 7) + 'H' + (x + w * 0.5) + '"/>';
    else if (c[2] === 'plane') g = '<path class="bp-dg-plane" d="M' + x + ' ' + (mid - 2) + 'H' + (x + w - 6) + 'Q' + (x + w) + ' ' + mid + ' ' + (x + w - 6) + ' ' + (mid + 3) + 'H' + x + 'Z' +
      'M' + (x + w * 0.42) + ' ' + mid + 'L' + (x + w * 0.52) + ' ' + (y + h + 2) + 'H' + (x + w * 0.58) + 'L' + (x + w * 0.55) + ' ' + mid + 'Z' +
      'M' + (x + 2) + ' ' + (mid - 2) + 'L' + (x + 4) + ' ' + (y - 2) + 'H' + (x + 9) + 'L' + (x + 12) + ' ' + (mid - 2) + 'Z"/>';
    else if (c[2] === 'field') {
      g = '<rect class="bp-dg-field" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '"/>';
      for (var k = 1; k < 12; k++) g += '<line class="bp-dg-field-line" x1="' + (x + w * k / 12) + '" x2="' + (x + w * k / 12) + '" y1="' + y + '" y2="' + (y + h) + '"/>';
    } else if (c[2] === 'court') g = '<rect class="bp-dg-court-outline" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '"/>';
    var label = '<text class="bp-dg-cmp-label' + (c[2] === 'ark' ? ' is-ark' : '') + '" x="' + (LAB - 10) + '" y="' + (mid + 4.5) + '">' + _e(c[0]) + '</text>';
    out.push((c[4] ? _link(c[4], label, c[0], 'bp-dg-cmp-row') : label) + g +
      '<text class="bp-dg-cmp-len' + (c[2] === 'ark' ? ' is-ark' : '') + '" x="' + (x + w + 8) + '" y="' + (mid + 4.5) + '">' + _e(c[3]) + '</text>');
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--arkcmp" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="' + _e('Lengths compared: ' + d.compare.map(function (c) { return c[0] + ' ' + c[3]; }).join('; ')) + '">' + out.join('') + '</svg>';
}

function _arkInsideSvg() {
  // side view (300 x 30 cubits) and cross-section (50 x 30), to one scale per drawing, a person for scale
  var S = 2.2, M = 30, T = 34, W = M * 2 + 300 * S, out = [];
  var x0 = M, y0 = T, h = 30 * S, w = 300 * S;
  out.push('<text class="bp-dg-head is-start" x="' + M + '" y="16">From the side: 300 cubits long, 30 high</text>');
  out.push('<rect class="bp-dg-ark-hull" x="' + x0 + '" y="' + y0 + '" width="' + w + '" height="' + h + '"/>');
  out.push('<rect class="bp-dg-ark-open" x="' + x0 + '" y="' + y0 + '" width="' + w + '" height="' + (1 * S) + '"/>');
  [10, 20].forEach(function (dk) { out.push('<line class="bp-dg-ark-deck" x1="' + x0 + '" x2="' + (x0 + w) + '" y1="' + (y0 + dk * S) + '" y2="' + (y0 + dk * S) + '"/>'); });
  for (var r = 15; r < 300; r += 15) out.push('<line class="bp-dg-ark-room" x1="' + (x0 + r * S) + '" x2="' + (x0 + r * S) + '" y1="' + (y0 + 1.5 * S) + '" y2="' + (y0 + h) + '"/>');
  var dx = x0 + 120 * S;
  out.push('<rect class="bp-dg-ark-door" x="' + dx + '" y="' + (y0 + 13 * S) + '" width="' + (5 * S) + '" height="' + (7 * S) + '"/>');
  var person = function (px, gy, u) {
    return '<g class="bp-dg-elev-person"><title>A person, about 6 feet tall</title><circle cx="' + px + '" cy="' + (gy - 3.55 * u) + '" r="' + (0.45 * u) + '"/>' +
      '<path d="M' + px + ' ' + (gy - 3.1 * u) + 'V' + (gy - 1.6 * u) + 'L' + (px - 0.6 * u) + ' ' + gy + 'M' + px + ' ' + (gy - 1.6 * u) + 'L' + (px + 0.6 * u) + ' ' + gy +
      'M' + (px - 0.8 * u) + ' ' + (gy - 2.6 * u) + 'H' + (px + 0.8 * u) + '"/></g>';
  };
  out.push(person(x0 + 280 * S, y0 + h, S));
  var lab = function (x, y, t, cls) { return '<text class="bp-dg-elev-label' + (cls ? ' ' + cls : '') + '" x="' + x + '" y="' + y + '">' + _e(t) + '</text>'; };
  out.push(lab(x0 + 60 * S, y0 + 7.6 * S, 'Upper deck'), lab(x0 + 60 * S, y0 + 17.6 * S, 'Middle deck'), lab(x0 + 60 * S, y0 + 27.6 * S, 'Lower deck'));
  out.push(lab(dx + 2.5 * S, y0 + h + 14, 'Door in the side (6:16)'));
  out.push(lab(x0 + 200 * S, y0 - 5, 'Opening a cubit below the roof (6:16)'));
  out.push(lab(x0 + 280 * S, y0 + h + 14, 'A person'));
  out.push(lab(x0 + 200 * S, y0 + 17.6 * S, 'Rooms (6:14): their layout is not told', 'is-faint'));
  // cross-section
  var C = 4, cy = y0 + h + 44, cx = M, cw = 50 * C, ch = 30 * C;
  out.push('<text class="bp-dg-head is-start" x="' + cx + '" y="' + (cy - 8) + '">End on: 50 cubits wide, three decks</text>');
  out.push('<rect class="bp-dg-ark-hull" x="' + cx + '" y="' + cy + '" width="' + cw + '" height="' + ch + '"/>');
  out.push('<rect class="bp-dg-ark-open" x="' + cx + '" y="' + cy + '" width="' + cw + '" height="' + C + '"/>');
  [10, 20].forEach(function (dk) { out.push('<line class="bp-dg-ark-deck" x1="' + cx + '" x2="' + (cx + cw) + '" y1="' + (cy + dk * C) + '" y2="' + (cy + dk * C) + '"/>'); });
  out.push(person(cx + 10 * C, cy + ch, C), person(cx + 10 * C, cy + 20 * C, C), person(cx + 10 * C, cy + 10 * C, C));
  var tx = cx + cw + 30, notes = [
    'Each deck about 10 cubits (15 ft) high, if the three were equal;',
    'Genesis gives only the whole height. A person is about 4 cubits.',
    'Coated with pitch inside and out, and made of gopher wood (6:14),',
    'a timber not certainly identified.'];
  notes.forEach(function (t, i) { out.push('<text class="bp-dg-ark-note" x="' + tx + '" y="' + (cy + 22 + i * 18) + '">' + _e(t) + '</text>'); });
  var H = cy + ch + 16;
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--arkin" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="Noah\'s ark from the side and end on, with its three decks">' + out.join('') + '</svg>';
}

function _arkFacts(d) {
  return '<ul class="bp-ark-facts">' + d.facts.map(function (f) {
    return '<li><b>' + _e(f.big) + '</b><span>' + _e(f.small) + '</span>' + _refSpan(f.ref) + '</li>';
  }).join('') + '</ul>';
}

function _arkYearSvg(d) {
  var M = 30, K = 1.7, W = M * 2 + 370 * K, BY = 40, out = [];
  var X = function (day) { return M + day * K; };
  out.push('<text class="bp-dg-head is-start" x="' + M + '" y="14">The flood year, day by day from the dates in Genesis (months of 30 days)</text>');
  var bands = [[0, 40, 'rain', 'Rain, 40 days'], [40, 150, 'prevail', 'The waters prevail, 150 days in all'], [150, 313, 'recede', 'The waters go down'], [313, 370, 'dry', 'Drying']];
  bands.forEach(function (b) {
    out.push('<rect class="bp-dg-flood is-' + b[2] + '" x="' + X(b[0]) + '" y="' + BY + '" width="' + ((b[1] - b[0]) * K) + '" height="22"><title>' + _e(b[3]) + '</title></rect>');
  });
  out.push('<text class="bp-dg-flood-band" x="' + X(95) + '" y="' + (BY + 15) + '">The waters prevail</text>');
  out.push('<text class="bp-dg-flood-band" x="' + X(231) + '" y="' + (BY + 15) + '">The waters go down</text>');
  d.year.forEach(function (e, i) {
    var x = X(e[0]), row = e[4] || 0, ly = BY + 22 + 18 + row * 34;
    var anchor = e[0] > 330 ? 'end' : e[0] < 20 ? 'start' : 'middle';
    out.push('<line class="bp-dg-flood-tick" x1="' + x + '" x2="' + x + '" y1="' + BY + '" y2="' + (ly - 12) + '"/>');
    out.push('<text class="bp-dg-flood-label" x="' + x + '" y="' + ly + '" style="text-anchor:' + anchor + '"><title>' + _e(e[3]) + '</title>' + _e(e[1]) + '</text>');
    out.push('<text class="bp-dg-flood-date" x="' + x + '" y="' + (ly + 13) + '" style="text-anchor:' + anchor + '">' + _e(e[2] + ' · ' + e[3]) + '</text>');
  });
  var H = BY + 22 + 18 + Math.max.apply(null, d.year.map(function (e) { return e[4] || 0; })) * 34 + 22;
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--flood" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="The flood year: ' + _e(d.year.map(function (e) { return e[1] + ', ' + e[2]; }).join('; ')) + '">' + out.join('') + '</svg>';
}

// ── Timeline (rows of bars and marks on one year scale) ─────────────────────────────────────
// d.from, d.to (years; BC negative), d.tick; d.rows: [{label, bars: [{from, to, label, ref, a, tone}],
// marks: [{y, label, sub, ref, a, tone}]}]. Bars and mark labels are stacked so that none overlap.
function _tw(s, px) { return String(s || '').length * px; }
function _yr(y) { return y < 0 ? -y + ' BC' : 'AD ' + (y || 1); }   // there is no year 0: 1 BC is followed by AD 1
function _timelineSvg(d, slug) {
  var Yr = d.years ? function (y) { return d.years + ' ' + y; } : _yr;   // d.years: a label such as "Year" for counts from an epoch
  var LAB = d.lab || 112, K = d.k || 3.8, R = 16, W = LAB + (d.to - d.from) * K + R, TOP = 34, out = [], rows = [];
  var X = function (y) { return LAB + (y - d.from) * K; };
  var y0 = TOP;
  d.rows.forEach(function (r) {
    var parts = [], ends = [], h = 0;
    (r.bars || []).forEach(function (b) {               // label above a thin bar; stack into lanes
      // b.pre / b.post: years the person was likely alive beyond what the sources show, drawn faint
      var x1 = X(b.pre !== undefined ? b.pre : b.from), x2 = Math.max(X(b.post !== undefined ? b.post : b.to), x1 + 3), wTxt = _tw(b.label, 6.4);
      var end = Math.max(x2, x1 + wTxt) + 8, anchorEnd = x1 + wTxt > W - 4;
      var lane = 0;
      while (ends[lane] !== undefined && ends[lane] > x1) lane++;
      ends[lane] = end;
      parts.push({b: b, x1: x1, x2: x2, lane: lane, endA: anchorEnd});
      h = Math.max(h, (lane + 1) * 30);
    });
    var mends = [], mrows = 0, marks = [];
    (r.marks || []).forEach(function (m) {               // a dot on the row's line, its words below
      var x = X(m.y), w = Math.max(_tw(m.label, 6.4), _tw(m.sub, 5.6)), endA = x + w > W - 4;
      var s = endA ? x - w : x - 4, e = endA ? x + 4 : x + w;
      var row = 0;
      while (mends[row] !== undefined && mends[row] > s - 10) row++;
      mends[row] = e;
      marks.push({m: m, x: x, row: row, endA: endA});
      mrows = Math.max(mrows, row + 1);
    });
    var mtop = d.marks_below ? h : 0;                  // d.marks_below: dots under the bars of their row, so labels never meet
    if (marks.length) h = Math.max(h, mtop + 14 + mrows * 32);
    rows.push({r: r, y: y0, h: h + 10, bars: parts, marks: marks, mtop: mtop});
    y0 += h + 10;
  });
  var H = y0 + 8, under = [];
  for (var t = Math.ceil(d.from / d.tick) * d.tick; t <= d.to; t += d.tick) {
    out.push('<line class="bp-dg-tl-grid" x1="' + X(t) + '" x2="' + X(t) + '" y1="' + (TOP - 6) + '" y2="' + (H - 6) + '"/>');
    if (K * d.tick >= 50 || Math.round(t / d.tick) % 2 === 0) out.push('<text class="bp-dg-tl-year" x="' + X(t) + '" y="' + (TOP - 12) + '">' + (d.years ? t : Yr(t)) + '</text>');
  }
  rows.forEach(function (o, i) {
    if (i) out.push('<line class="bp-dg-tl-rule" x1="0" x2="' + W + '" y1="' + o.y + '" y2="' + o.y + '"/>');
    out.push('<text class="bp-dg-tl-row" x="4" y="' + (o.y + 18) + '">' + _e(o.r.label) + '</text>');
    o.bars.forEach(function (p) {
      var b = p.b, ly = o.y + 6 + p.lane * 30, cur = b.a && b.a === slug;
      var lx = p.endA ? p.x2 : p.x1;
      var sx1 = X(b.from), sx2 = Math.max(X(b.to), sx1 + 3), tone = _e(b.tone || 'plain');
      var faint = function (a, z) { return z > a ? '<rect class="bp-dg-tl-bar is-faint is-' + tone + '" x="' + a + '" y="' + (ly + 17) + '" width="' + (z - a) + '" height="5" rx="2"/>' : ''; };
      var inner = '<text class="bp-dg-tl-label' + (p.endA ? ' is-end' : '') + '" x="' + lx + '" y="' + (ly + 12) + '">' + _e(b.label) + '</text>' +
        faint(p.x1, sx1) + faint(sx2, p.x2) +
        '<rect class="bp-dg-tl-bar is-' + tone + '" x="' + sx1 + '" y="' + (ly + 16) + '" width="' + (sx2 - sx1) + '" height="7" rx="2"/>';
      var span = b.pre !== undefined || b.post !== undefined
        ? 'known alive ' + Yr(b.from) + ' to ' + Yr(b.to) + ', likely ' + Yr(b.pre !== undefined ? b.pre : b.from) + ' to ' + Yr(b.post !== undefined ? b.post : b.to)
        : Yr(b.from) + ' to ' + Yr(b.to);
      out.push(_link(b.a, inner, b.label + ', ' + span + (b.ref ? ' — ' + b.ref : ''), 'bp-dg-tl-item' + (cur ? ' is-current' : '')));
    });
    o.marks.forEach(function (p) {
      var dy = o.y + o.mtop + 10, m = p.m, ly = dy + 16 + p.row * 32, cur = m.a && m.a === slug, cls = p.endA ? ' is-end' : '';
      under.push('<line class="bp-dg-tl-lead" x1="' + p.x + '" x2="' + p.x + '" y1="' + dy + '" y2="' + (ly - 10) + '"/>');
      var inner = '<circle class="bp-dg-tl-dot is-' + _e(m.tone || 'plain') + '" cx="' + p.x + '" cy="' + dy + '" r="5"/>' +
        '<text class="bp-dg-tl-label' + cls + '" x="' + (p.endA ? p.x + 4 : p.x - 4) + '" y="' + ly + '">' + _e(m.label) + '</text>' +
        '<text class="bp-dg-tl-sub' + cls + '" x="' + (p.endA ? p.x + 4 : p.x - 4) + '" y="' + (ly + 13) + '">' + _e(m.sub) + '</text>';
      out.push(_link(m.a, inner, m.label + ' — ' + m.ref, 'bp-dg-tl-item' + (cur ? ' is-current' : '')));
    });
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--timeline" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="' + _e(d.title + ', ' + Yr(d.from) + ' to ' + Yr(d.to)) + '">' + under.join('') + out.join('') + '</svg>';
}

function _timelineLegend(d) {
  var tones = {assyria: 'Assyria', babylon: 'Babylon', egypt: 'Egypt', persia: 'Persia', israel: 'Israel', judah: 'Judah', prophet: 'Prophet', out: 'Taken into exile', home: 'Return and rebuilding', seventy: 'Seventy years',
    greek: 'Greek kings', hasmonean: 'Hasmoneans', rome: 'Rome', herod: 'Herod and his house', governor: 'Roman governors',
    paul: "Paul's letters", gospel: 'The Gospels', outside: 'Writers outside the church', church: 'The churches',
    jesus: 'Jesus and His family', jewish: 'Priests and teachers', apostle: 'Apostles', faint: 'A range of dates, or early tradition'};
  for (var tk in (d.tone_labels || {})) tones[tk] = d.tone_labels[tk];   // a drawing may name a colour for its own use
  var seen = {};
  d.rows.forEach(function (r) { (r.bars || []).concat(r.marks || []).forEach(function (x) { if (x.tone) seen[x.tone] = 1; if (x.pre !== undefined || x.post !== undefined) seen.faint = 1; }); });
  return '<p class="bp-diagram__legend">' + Object.keys(tones).filter(function (k) { return seen[k]; }).map(function (k) {
    return '<span class="bp-diagram__key"><i class="bp-dg-swatch is-tl-' + k + '"></i>' + _e(tones[k]) + '</span>';
  }).join('') + '</p>' +
  ((d.notes || []).length ? '<ul class="bp-dg-tl-notes">' + d.notes.map(function (n) { return '<li>' + _e(n) + '</li>'; }).join('') + '</ul>' : '');
}

// The facts of a drawing in words, folded (d.words: true on a timeline, or a tree with d.facts or node notes).
function _wordsHtml(d) {
  var items = [];
  if (d.kind === 'timeline' && d.words) {
    d.rows.forEach(function (r) {
      var xs = (r.bars || []).map(function (b) { return b.label + (b.sub ? ' (' + b.sub + ')' : ''); })
        .concat((r.marks || []).map(function (m) { return m.label + (m.sub ? ', ' + m.sub : ''); }));
      if (xs.length) items.push('<li><b>' + _e(r.label) + ':</b> ' + xs.map(_e).join('; ') + '</li>');
    });
    (d.notes || []).forEach(function (n) { items.push('<li>' + _e(n) + '</li>'); });
  }
  if (d.kind === 'tree') {
    d.nodes.forEach(function (n) { if (n.note) items.push('<li><b>' + _e(n.label) + ':</b> ' + _e(n.note) + '</li>'); });
    (d.facts || []).forEach(function (f) { items.push('<li>' + _e(f) + '</li>'); });
  }
  if (!items.length) return '';
  return '<details class="bp-dg-words"><summary>' + _e(d.words_title || 'The same, in words') + '</summary><ul>' + items.join('') + '</ul></details>';
}

// ── Shield (the Scutum Fidei) ───────────────────────────────────────────────────────────────
// d.persons [{k: f|s|h|g, label, a}]; d.is, d.isnot [{who, ref, q}]; d.one [{ref, q}].
function _shieldSvg(d, slug) {
  var W = 520, H = 470, P = {f: [118, 92], s: [402, 92], h: [260, 380], g: [260, 205]}, R = 50, out = [];
  out.push('<path class="bp-dg-shield" d="M40 30H480V215Q480 380 260 452Q40 380 40 215Z"/>');
  var mid = function (a, b, t) { return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; };
  var edge = function (a, b, word, cls, dy) {      // a line between two circles with its word in the middle
    var A = P[a], B = P[b], L = Math.hypot(B[0] - A[0], B[1] - A[1]), u = R / L;
    var p = mid(A, B, u), q = mid(A, B, 1 - u), m = mid(A, B, 0.5);
    var ang = Math.atan2(B[1] - A[1], B[0] - A[0]) * 180 / Math.PI;
    if (ang > 90) ang -= 180; else if (ang < -90) ang += 180;
    out.push('<line class="bp-dg-sh-line ' + cls + '" x1="' + p[0] + '" y1="' + p[1] + '" x2="' + q[0] + '" y2="' + q[1] + '"/>');
    out.push('<text class="bp-dg-sh-word ' + cls + '" x="' + m[0] + '" y="' + (m[1] + (dy || 0)) + '" transform="rotate(' + ang.toFixed(1) + ' ' + m[0] + ' ' + m[1] + ')">' + word + '</text>');
  };
  edge('f', 's', 'is not', 'is-not', -6); edge('s', 'h', 'is not', 'is-not', -6); edge('h', 'f', 'is not', 'is-not', -6);
  edge('f', 'g', 'is', 'is-is', -6); edge('s', 'g', 'is', 'is-is', -6); edge('h', 'g', 'is', 'is-is', -6);
  d.persons.forEach(function (p) {
    var c = P[p.k], cur = p.a && p.a === slug, words = p.label.split(' ');
    var lines = words.length > 2 ? [words.slice(0, 2).join(' '), words.slice(2).join(' ')] : [p.label];
    var inner = '<circle class="bp-dg-sh-node' + (p.k === 'g' ? ' is-god' : '') + '" cx="' + c[0] + '" cy="' + c[1] + '" r="' + R + '"/>' +
      lines.map(function (l, i) {
        return '<text class="bp-dg-sh-name' + (p.k === 'g' ? ' is-god' : '') + '" x="' + c[0] + '" y="' + (c[1] + 5 + (i - (lines.length - 1) / 2) * 17) + '">' + _e(l) + '</text>';
      }).join('');
    out.push(_link(p.a, inner, p.label, 'bp-dg-sh-person' + (cur ? ' is-current' : '')));
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--shield" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="The Shield of the Trinity: the Father, the Son and the Holy Spirit each is God; the Father is not the Son, the Son is not the Spirit, the Spirit is not the Father">' +
    out.join('') + '</svg>';
}

function _shieldList(d) {
  var li = function (x, cls) {
    return '<li class="' + cls + '"><b>' + _e(x.who || '') + '</b>' + (x.who ? ' ' : '') + '<q>' + _e(x.q) + '</q> ' + _refSpan(x.ref) + '</li>';
  };
  return '<div class="bp-shield-lists">' +
    '<div><h3>Each is God</h3><ul>' + d.is.map(function (x) { return li(x, 'is-is'); }).join('') + '</ul></div>' +
    '<div><h3>Each is distinct</h3><ul>' + d.isnot.map(function (x) { return li(x, 'is-not'); }).join('') + '</ul></div>' +
    '<div><h3>Yet God is one</h3><ul>' + d.one.map(function (x) { return li(x, 'is-one'); }).join('') + '</ul></div>' +
    '</div><h3 class="bp-shield-why">Why the usual pictures fall short</h3>';
}

// Explanations under a diagram: [{title, text, refs}], e.g. views of a disputed point.
function _viewsHtml(views) {
  if (!views || !views.length) return '';
  return '<div class="bp-diagram__views">' + views.map(function (v) {
    return '<div class="bp-diagram__view"><h4>' + _e(v.title) + '</h4><p>' + _e(v.text) + '</p></div>';
  }).join('') + '</div>';
}

// ── Money (New Testament coins and sums in days' wages, on a log scale) ────────────────────
// d.rows: [{label, days, t: coin|sum, val, ref, a?}] in order; d.ladder: [{unit, size, ref, a?}].
function _moneySvg(d, slug) {
  var LAB = 300, DEC = 64, LO = -3, HI = 8, TOP = 34, RH = 24, out = [];
  var W = LAB + (HI - LO) * DEC + 230, H = TOP + d.rows.length * RH + 8;
  var X = function (v) { return LAB + (Math.log(v) / Math.LN10 - LO) * DEC; };
  var TICK = { '-3': '1/1000', '-2': '1/100', '-1': '1/10', '0': '1 day', '1': '10', '2': '100', '3': '1,000', '4': '10,000', '5': '100,000', '6': '1 million', '7': '10 million', '8': '100 million' };
  out.push('<text class="bp-dg-head is-start" x="4" y="14">Days’ wages, each step ten times the last</text>');
  for (var e = LO; e <= HI; e++) {
    var x = LAB + (e - LO) * DEC;
    out.push('<line class="bp-dg-tick' + (e === 0 ? ' is-strong' : '') + '" x1="' + x + '" x2="' + x + '" y1="' + (TOP - 4) + '" y2="' + (H - 4) + '"/>');
    out.push('<text class="bp-dg-year is-mid" x="' + x + '" y="' + (TOP - 8) + '">' + TICK[e] + '</text>');
  }
  d.rows.forEach(function (r, i) {
    var y = TOP + i * RH + 4, mid = y + 8, x0 = LAB, x1 = X(r.days);
    var label = '<text class="bp-dg-cmp-label' + (r.t === 'coin' ? ' is-coin' : '') + '" x="' + (LAB - 10) + '" y="' + (mid + 4.5) + '">' + _e(r.label) + '</text>';
    var bar = x1 > x0 ? '<rect class="bp-dg-money is-' + r.t + '" x="' + x0 + '" y="' + y + '" width="' + (x1 - x0) + '" height="16" rx="2"/>'
                      : '<rect class="bp-dg-money is-' + r.t + ' is-small" x="' + x1 + '" y="' + y + '" width="' + (x0 - x1) + '" height="16" rx="2"/>';
    out.push((r.a ? _link(r.a, label, r.label, 'bp-dg-cmp-row' + (r.a === slug ? ' is-current' : '')) : label) + bar +
      '<text class="bp-dg-cmp-len" x="' + (Math.max(x0, x1) + 8) + '" y="' + (mid + 4.5) + '">' + _e(r.val) + '</text>');
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--money" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="' + _e('In days’ wages: ' + d.rows.map(function (r) { return r.label + ' ' + r.val; }).join('; ')) + '">' + out.join('') + '</svg>';
}

function _moneyLegend() {
  return '<p class="bp-diagram__legend"><span class="bp-diagram__key"><i class="bp-dg-swatch bp-dg-money is-coin"></i>A coin or unit of money</span>' +
    '<span class="bp-diagram__key"><i class="bp-dg-swatch bp-dg-money is-sum"></i>A sum the Bible names</span></p>';
}

function _moneyLadder(d, slug) {
  return '<ol class="bp-dg-ladder">' + d.ladder.map(function (s) {
    var name = s.a ? '<a class="wiki-link' + (s.a === slug ? ' is-current' : '') + '" href="' + _e(_href(s.a)) + '">' + _e(s.unit) + '</a>' : _e(s.unit);
    return '<li><b>' + name + '</b> <span>' + _e(s.size) + '</span> ' + _refSpan(s.ref) + '</li>';
  }).join('') + '</ol>';
}


// ── Ring (items in a circle, in their order, one or more marked) ───────────────────────────
// d.ring: [{n, label, a?, mark?}]; d.center: [line, line]; d.mark_note: words for the marked items' key.
function _ringSvg(d, slug) {
  var N = d.ring.length, R1 = 112, R2 = 168, RL = 182, C = 200, W = 400, out = [];
  var P = function (r, t) { return [C + r * Math.sin(t), C - r * Math.cos(t)]; };
  // item 1 centred at d.start degrees clockwise from the top (default 0); d.ccw runs the rest anticlockwise
  var T0 = (d.start || 0) * Math.PI / 180, dir = d.ccw ? -1 : 1;
  if (d.compass) out.push('<text class="bp-dg-compass" x="-120" y="4">' + _e(d.compass) + '</text>');
  d.ring.forEach(function (it, i) {
    var ta = T0 + dir * ((i - 0.5) / N) * 2 * Math.PI, tb = T0 + dir * ((i + 0.5) / N) * 2 * Math.PI;
    var t0 = Math.min(ta, tb), t1 = Math.max(ta, tb), tm = (t0 + t1) / 2;
    var a = P(R2, t0), b = P(R2, t1), c = P(R1, t1), e = P(R1, t0), big = 0;
    var seg = '<path class="bp-dg-ring-seg' + (it.mark ? ' is-mark' : '') + '" d="M' + a + 'A' + R2 + ' ' + R2 + ' 0 ' + big + ' 1 ' + b + 'L' + c +
      'A' + R1 + ' ' + R1 + ' 0 ' + big + ' 0 ' + e + 'Z"/>';
    var nm = P((R1 + R2) / 2, tm), lp = P(RL, tm), right = Math.sin(tm) >= 0;
    var num = '<text class="bp-dg-ring-n' + (it.mark ? ' is-mark' : '') + '" x="' + nm[0] + '" y="' + (nm[1] + 4) + '">' + it.n + '</text>';
    var lab = '<text class="bp-dg-ring-label' + (it.mark ? ' is-mark' : '') + '" x="' + lp[0] + '" y="' + (lp[1] + 4 - (Math.cos(tm) > 0.95 ? 4 : Math.cos(tm) < -0.95 ? -8 : 0)) + '" style="text-anchor:' +
      (Math.abs(Math.sin(tm)) < 0.05 ? 'middle' : right ? 'start' : 'end') + '">' + _e(it.label) + '</text>';
    var inner = seg + num + lab;
    out.push(it.a ? _link(it.a, inner, it.n + '. ' + it.label, 'bp-dg-ring-item' + (it.a === slug ? ' is-current' : '')) : '<g class="bp-dg-ring-item">' + inner + '</g>');
  });
  (d.center || []).forEach(function (l, i) {
    out.push('<text class="bp-dg-ring-center' + (i ? '' : ' is-big') + '" x="' + C + '" y="' + (C - 8 + i * 20 - (d.center.length - 2) * 10) + '">' + _e(l) + '</text>');
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--ring" viewBox="-130 -14 ' + (W + 260) + ' ' + (W + 28) + '" width="' + (W + 260) + '" height="' + (W + 28) +
    '" role="img" aria-label="' + _e(d.title + ': ' + d.ring.map(function (it) { return it.n + ' ' + it.label; }).join(', ')) + '">' + out.join('') + '</svg>';
}


// ── Ages (two overlapping ages, e.g. the kingdom already and not yet) ─────────────────────
// d.ages: [{label, ref, from, to, promised?, arrow?, cls}] on a 0-100 scale (no years); d.marks:
// [{at, label, ref}]; d.overlap: {from, to, label}; d.pairs: [{topic, a?, now: [text, ref], then: [text, ref]}].
function _agesSvg(d) {
  var L = 30, R = 30, U = 7, W = L + 100 * U + R, TOP = 64, RH = 54, out = [];
  var X = function (v) { return L + v * U; }, H = TOP + d.ages.length * RH + 46;
  if (d.overlap) {
    out.push('<rect class="bp-dg-ages-overlap" x="' + X(d.overlap.from) + '" y="' + (TOP - 14) + '" width="' + (X(d.overlap.to) - X(d.overlap.from)) + '" height="' + (d.ages.length * RH + 4) + '"/>');
    out.push('<text class="bp-dg-ages-olabel" x="' + (X(d.overlap.from) + X(d.overlap.to)) / 2 + '" y="' + (H - 20) + '">' + _e(d.overlap.label) + '</text>');
  }
  d.marks.forEach(function (m) {
    out.push('<line class="bp-dg-ages-mark" x1="' + X(m.at) + '" x2="' + X(m.at) + '" y1="' + (TOP - 22) + '" y2="' + (TOP + d.ages.length * RH - 6) + '"/>');
    _wrap(m.label, 22).forEach(function (t, i) {
      var anc = m.at <= 5 ? 'start' : m.at >= 95 ? 'end' : 'middle';   // keep edge labels inside the drawing
      out.push('<text class="bp-dg-ages-mlabel" x="' + (X(m.at) + (anc === 'start' ? -4 : 0)) + '" y="' + (16 + i * 14) + '" style="text-anchor:' + anc + '">' + _e(t) + '</text>');
    });
  });
  d.ages.forEach(function (a, i) {
    var y = TOP + i * RH, x1 = X(a.from), x2 = X(a.to);
    if (a.promised != null) {
      out.push('<line class="bp-dg-ages-promised is-' + _e(a.cls) + '" x1="' + X(a.promised) + '" x2="' + x1 + '" y1="' + (y + 9) + '" y2="' + (y + 9) + '"/>');
      if (a.promised_label) out.push('<text class="bp-dg-ages-plabel" x="' + X(a.promised) + '" y="' + (y + 34) + '">' + _e(a.promised_label) + '</text>');
    }
    out.push('<rect class="bp-dg-ages-bar is-' + _e(a.cls) + '" x="' + x1 + '" y="' + y + '" width="' + (x2 - x1) + '" height="18" rx="4"/>');
    if (a.arrow) out.push('<path class="bp-dg-ages-bar is-' + _e(a.cls) + '" d="M' + x2 + ' ' + (y - 4) + 'L' + (x2 + 16) + ' ' + (y + 9) + 'L' + x2 + ' ' + (y + 22) + 'Z"/>');
    out.push('<text class="bp-dg-ages-label" x="' + (a.lx != null ? X(a.lx) : x1 + 8) + '" y="' + (y + 34) + '">' + _e(a.label) + ' <tspan class="bp-dg-ages-ref">' + _e(a.ref) + '</tspan></text>');
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--ages" viewBox="0 0 ' + (W + 16) + ' ' + H + '" width="' + (W + 16) + '" height="' + H +
    '" role="img" aria-label="' + _e(d.title) + '">' + out.join('') + '</svg>';
}
function _agesPairs(d, slug) {
  if (!d.pairs) return '';
  var cell = function (c) { return '<td>' + _e(c[0]) + ' ' + _refSpan(c[1]) + '</td>'; };
  return '<div class="bp-diagram__table-wrap"><table class="bp-diagram__table"><thead><tr><th scope="col"></th><th scope="col">' + _e(d.now_head || 'Already') +
    '</th><th scope="col">' + _e(d.then_head || 'Not yet') + '</th></tr></thead><tbody>' + d.pairs.map(function (p) {
      var t = p.a ? '<a class="wiki-link' + (p.a === slug ? ' is-current' : '') + '" href="' + _e(_href(p.a)) + '">' + _e(p.topic) + '</a>' : _e(p.topic);
      return '<tr><th scope="row">' + t + '</th>' + cell(p.now) + cell(p.then) + '</tr>';
    }).join('') + '</tbody></table></div>';
}

// ── Venn (three sets and what each pair and all three share) ─────────────────────────────────
// d.sets: three [{k, label}] (top, lower left, lower right); d.regions: [{in: [k, ...], label, sub,
// items: [{label, ref, a?}]}], one per region; the examples are listed under the drawing.
function _vennSvg(d) {
  var R = 150, C = [[300, 178], [215, 322], [385, 322]], out = [], W = 600, H = 512;
  var at = { '0': [300, 92], '1': [130, 372], '2': [470, 372], '01': [214, 228], '02': [386, 228], '12': [300, 366], '012': [300, 288] };
  d.sets.forEach(function (st, i) {
    out.push('<circle class="bp-dg-venn-set is-s' + i + '" cx="' + C[i][0] + '" cy="' + C[i][1] + '" r="' + R + '"/>');
    var lx = i === 0 ? 300 : i === 1 ? 80 : 520, ly = i === 0 ? 20 : 500;
    out.push('<text class="bp-dg-venn-name is-s' + i + '" x="' + lx + '" y="' + ly + '">' + _e(st.label) + '</text>');
  });
  d.regions.forEach(function (rg) {
    var key = rg['in'].map(function (k) { return d.sets.map(function (st) { return st.k; }).indexOf(k); }).sort().join('');
    var p = at[key];
    if (!p) return;
    var lines = key.length === 2 ? rg.label.replace(' and ', '\n and ').split('\n') : [rg.label];   // pair labels on two lines
    lines.forEach(function (t, i) {
      out.push('<text class="bp-dg-venn-label" x="' + p[0] + '" y="' + (p[1] + i * 15) + '">' + _e(t.trim()) + '</text>');
    });
    if (rg.sub) _wrap(rg.sub, 16).forEach(function (t, i) {
      out.push('<text class="bp-dg-venn-sub" x="' + p[0] + '" y="' + (p[1] + lines.length * 15 + i * 13) + '">' + _e(t) + '</text>');
    });
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--venn" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="' + _e(d.title) + '">' + out.join('') + '</svg>';
}
function _vennList(d, slug) {
  return '<div class="bp-diagram__table-wrap"><table class="bp-diagram__table"><thead><tr><th scope="col">' + _e(d.list_head || 'Found in') + '</th><th scope="col">' +
    _e(d.list_items || 'For example') + '</th></tr></thead><tbody>' + d.regions.map(function (rg) {
      return '<tr><th scope="row">' + _e(rg.label) + '</th><td><ul class="bp-dg-venn-items">' + rg.items.map(function (it) {
        var t = it.a ? '<a class="wiki-link' + (it.a === slug ? ' is-current' : '') + '" href="' + _e(_href(it.a)) + '">' + _e(it.label) + '</a>' : _e(it.label);
        return '<li>' + t + ' ' + _refSpan(it.ref) + '</li>';
      }).join('') + '</ul></td></tr>';
    }).join('') + '</tbody></table></div>';
}

// ── Shelf (books as spines, coloured by kind, height by length) ─────────────────────────────
// d.shelves: [{label, a, books: [{n, s, a, k, v}]}]; d.kinds: [{k, label}]; d.kind_a: kind → article.
// Spine height grows with the square root of the verse count v, so the shortest books stay readable.
function _shelfSvg(d, slug) {
  var SW = 21, GAP = 3, PAD = 14, HMIN = 58, HMAX = 168, out = [], y0 = 0, W = 0;
  var vmax = 0, label = {};
  d.kinds.forEach(function (k) { label[k.k] = k.label; });
  d.shelves.forEach(function (sh) { sh.books.forEach(function (b) { if (b.v > vmax) vmax = b.v; }); W = Math.max(W, PAD * 2 + sh.books.length * (SW + GAP) - GAP); });
  d.shelves.forEach(function (sh) {
    var top = y0 + 26, base = top + HMAX;
    out.push('<text class="bp-dg-shelf-title" x="' + PAD + '" y="' + (y0 + 16) + '">' + _e(sh.label) + '</text>');
    sh.books.forEach(function (b, i) {
      var h = Math.round(HMIN + (HMAX - HMIN) * Math.sqrt(b.v / vmax)), x = PAD + i * (SW + GAP), cx = x + SW / 2;
      var tip = b.n + ': ' + label[b.k] + ', ' + b.v.toLocaleString('en-US') + ' verses';
      var g = '<rect class="bp-dg-shelf-book is-' + _e(b.k) + '" x="' + x + '" y="' + (base - h) + '" width="' + SW + '" height="' + h + '" rx="2"/>' +
        '<text class="bp-dg-shelf-spine" transform="translate(' + (cx + 4) + ' ' + (base - 7) + ') rotate(-90)">' + _e(b.s) + '</text><title>' + _e(tip) + '</title>';
      out.push(b.a ? '<a class="bp-dg-shelf-link' + (b.a === slug ? ' is-current' : '') + '" href="' + _e(_href(b.a)) + '">' + g + '</a>' : '<g>' + g + '</g>');
    });
    out.push('<rect class="bp-dg-shelf-board" x="' + (PAD - 8) + '" y="' + base + '" width="' + (sh.books.length * (SW + GAP) - GAP + 16) + '" height="6" rx="1"/>');
    // one bracket and label under each run of books of the same kind
    var runs = [], i0 = 0;
    sh.books.forEach(function (b, i) { if (i === sh.books.length - 1 || sh.books[i + 1].k !== b.k) { runs.push([i0, i, b.k]); i0 = i + 1; } });
    var lastEnd = -1e9, row = 0;
    runs.forEach(function (r) {
      var x1 = PAD + r[0] * (SW + GAP), x2 = PAD + r[1] * (SW + GAP) + SW, mid = (x1 + x2) / 2, t = label[r[2]], tw = t.length * 7;
      var by = base + 12;
      out.push('<path class="bp-dg-shelf-bracket is-' + _e(r[2]) + '" d="M' + (x1 + 1) + ' ' + by + 'v4H' + (x2 - 1) + 'v-4"/>');
      var lx = Math.max(PAD + tw / 2, Math.min(W - PAD - tw / 2, mid));
      row = (lx - tw / 2 < lastEnd + 16) ? (row ? 0 : 1) : 0;
      var ly = by + 20 + row * 15;
      if (row) out.push('<path class="bp-dg-shelf-leader" d="M' + mid + ' ' + (by + 5) + 'V' + (ly - 11) + '"/>');
      out.push('<text class="bp-dg-shelf-kind is-' + _e(r[2]) + '" x="' + lx + '" y="' + ly + '">' + _e(t) + '</text>');
      if (!row) lastEnd = lx + tw / 2;
    });
    y0 = base + 62;
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--shelf" viewBox="0 0 ' + W + ' ' + y0 + '" width="' + W + '" height="' + y0 +
    '" role="img" aria-label="' + _e(d.title) + '">' + out.join('') + '</svg>';
}
function _shelfList(d, slug) {
  var link = function (a, t) { return a ? '<a class="wiki-link' + (a === slug ? ' is-current' : '') + '" href="' + _e(_href(a)) + '">' + _e(t) + '</a>' : _e(t); };
  var rows = [];
  d.shelves.forEach(function (sh) {
    var seen = {};
    sh.books.forEach(function (b) { if (!seen[b.k]) { seen[b.k] = []; rows.push([sh, b.k, seen[b.k]]); } seen[b.k].push(b); });
  });
  var label = {}; d.kinds.forEach(function (k) { label[k.k] = k.label; });
  return '<div class="bp-diagram__table-wrap"><table class="bp-diagram__table"><thead><tr><th scope="col">Kind</th><th scope="col">Books</th></tr></thead><tbody>' +
    rows.map(function (r) {
      var ka = (d.kind_a || {})[r[1]];
      return '<tr><th scope="row"><i class="bp-dg-swatch is-shelf-' + _e(r[1]) + '"></i> ' + link(ka, label[r[1]]) + ' <span class="bp-dg-shelf-count">(' + r[2].length + ')</span></th><td>' +
        r[2].map(function (b) { return link(b.a, b.n); }).join(', ') + '</td></tr>';
    }).join('') + '</tbody></table></div>';
}

// ── Barcode (one mark for each verse that holds a word, along the 66 books end to end) ──────
// d.axis: [{n, s, a, k, v}] in canonical order; d.total: verses in all; d.rows: [{code, lemma, translit, verses, hits: [verse index]}].
// A verse's index counts from Genesis 1:1 = 0, so a mark's x is its place in the whole Bible.
var BC_KIND = { law: 'Law', history: 'History', wisdom: 'Poetry', major: 'Major prophets', minor: 'Minor prophets', gospel: 'Gospels',
  paul: 'Paul', general: 'General', prophecy: 'Rev.' };
function _bcBooks(d) {   // [{b, x0, x1, at}] with the verse index each book starts at
  var at = 0;
  return d.axis.map(function (b) { var o = { b: b, at: at }; at += b.v; return o; });
}
function _barcodeSvg(d, slug) {
  var W = 760, X0 = 160, X1 = 754, PW = X1 - X0, RH = 46, TOP = 64, out = [];
  var sx = function (i) { return X0 + PW * i / d.total; };
  var books = _bcBooks(d), H = TOP + d.rows.length * RH + 6;
  books.forEach(function (o) { o.x0 = sx(o.at); o.x1 = sx(o.at + o.b.v); });
  // runs of the same kind, for the labels over the band and the stronger dividers
  var runs = [];
  books.forEach(function (o, i) { if (!i || o.b.k !== books[i - 1].b.k) runs.push({ k: o.b.k, x0: o.x0, x1: o.x1 }); else runs[runs.length - 1].x1 = o.x1; });
  runs.forEach(function (r) {
    var t = BC_KIND[r.k] || r.k;
    if (r.x1 - r.x0 > t.length * 6.2 + 4) out.push('<text class="bp-dg-bc-kind is-' + _e(r.k) + '" x="' + ((r.x0 + r.x1) / 2).toFixed(1) + '" y="14">' + _e(t) + '</text>');
  });
  books.forEach(function (o) {
    var tip = o.b.n + ': ' + o.b.v.toLocaleString('en-US') + ' verses';
    var g = '<rect class="bp-dg-shelf-book is-' + _e(o.b.k) + '" x="' + o.x0.toFixed(2) + '" y="20" width="' + Math.max(0.6, o.x1 - o.x0).toFixed(2) + '" height="12"/><title>' + _e(tip) + '</title>';
    out.push(o.b.a ? '<a class="bp-dg-bc-book' + (o.b.a === slug ? ' is-current' : '') + '" href="' + _e(_href(o.b.a)) + '">' + g + '</a>' : '<g>' + g + '</g>');
  });
  var nt = books.filter(function (o) { return o.b.n === 'Matthew'; })[0];
  out.push('<text class="bp-dg-bc-testament" x="' + ((X0 + nt.x0) / 2).toFixed(1) + '" y="48">Old Testament</text>' +
    '<text class="bp-dg-bc-testament" x="' + ((nt.x0 + X1) / 2).toFixed(1) + '" y="48">New Testament</text>' +
    '<text class="bp-dg-bc-axis" x="' + (X0 - 8) + '" y="30">Books, end to end</text>');
  // dividers: faint at each book, stronger between kinds, strongest between the testaments
  out.push('<path class="bp-dg-bc-div" d="' + books.slice(1).map(function (o) { return 'M' + o.x0.toFixed(2) + ' ' + (TOP - 4) + 'V' + (H - 4); }).join('') + '"/>');
  out.push('<path class="bp-dg-bc-div is-kind" d="' + runs.slice(1).map(function (r) { return 'M' + r.x0.toFixed(2) + ' ' + (TOP - 4) + 'V' + (H - 4); }).join('') + '"/>');
  out.push('<path class="bp-dg-bc-div is-nt" d="M' + nt.x0.toFixed(2) + ' 36V' + (H - 2) + '"/>');
  d.rows.forEach(function (r, ri) {
    var y = TOP + ri * RH, ly = y + 6, lh = RH - 14;
    var label = '<text class="bp-dg-bc-word" x="0" y="' + (y + 20) + '">' + _e(r.translit) + '</text>' +
      '<text class="bp-dg-bc-lemma" x="' + (X0 - 8) + '" y="' + (y + 20) + '" lang="' + (r.lang === 'greek' ? 'grc' : 'he') + '">' + _e(r.lemma) + '</text>' +
      '<text class="bp-dg-bc-sub" x="0" y="' + (y + 36) + '">' + _e(r.code + ' \u00b7 ' + r.verses.toLocaleString('en-US') + ' verses') + '</text>';
    out.push('<a class="bp-dg-bc-label" href="' + _e(SITE + 'ol/word/?s=' + r.code) + '">' + label + '<title>' + _e('Study ' + r.translit + ' (' + r.code + ')') + '</title></a>');
    out.push('<rect class="bp-dg-bc-lane" x="' + X0 + '" y="' + ly + '" width="' + PW + '" height="' + lh + '"/>');
    out.push('<path class="bp-dg-bc-tick is-' + _e(r.lang) + '" d="' + r.hits.map(function (h) { return 'M' + sx(h + 0.5).toFixed(2) + ' ' + ly + 'v' + lh; }).join('') + '"/>');
    // one hover box for each book the word is in, with the count
    var per = {}, bi = 0;
    r.hits.forEach(function (h) { while (bi < books.length - 1 && h >= books[bi + 1].at) bi++; per[bi] = (per[bi] || 0) + 1; });
    Object.keys(per).forEach(function (k) {
      var o = books[k];
      out.push('<rect class="bp-dg-bc-hit" x="' + o.x0.toFixed(2) + '" y="' + ly + '" width="' + Math.max(2, o.x1 - o.x0).toFixed(2) + '" height="' + lh + '"><title>' +
        _e(r.translit + ' in ' + o.b.n + ': ' + per[k] + (per[k] === 1 ? ' verse' : ' verses')) + '</title></rect>');
    });
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--barcode" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="' + _e(d.title) + '">' + out.join('') + '</svg>';
}
function _barcodeList(d) {
  var n = function (x) { return x.toLocaleString('en-US'); };
  return '<p class="bp-diagram__legend"><span class="bp-diagram__key"><i class="bp-dg-swatch is-bc-hebrew"></i>Hebrew or Aramaic word</span>' +
    '<span class="bp-diagram__key"><i class="bp-dg-swatch is-bc-greek"></i>Greek word</span></p>' +
    '<div class="bp-diagram__table-wrap"><table class="bp-diagram__table bp-dg-bc-table is-fold"><thead><tr><th scope="col">Word</th><th scope="col">Verses</th>' +
    '<th scope="col">Most often in</th><th scope="col">The BSB renders it</th></tr></thead><tbody>' +
    d.rows.map(function (r) {
      return '<tr><th scope="row"><a href="' + _e(SITE + 'ol/word/?s=' + r.code) + '">' + _e(r.translit) + '</a> <span lang="' + (r.lang === 'greek' ? 'grc' : 'he') + '">' + _e(r.lemma) + '</span>' +
        ' <span class="bp-dg-bc-code">' + _e(r.code) + ', ' + _e(r.gloss) + '</span>' + (r.mean ? '<span class="bp-dg-bc-mean">' + _e(r.mean).replace(/\*([^*]+)\*/g, '<em>$1</em>') + '</span>' : '') + '</th>' +
        '<td>' + n(r.verses) + (r.count > r.verses ? ' <span class="bp-dg-bc-code">(' + n(r.count) + ' uses)</span>' : '') + '</td>' +
        '<td>' + r.top.map(function (t) { return _e(t[0]) + ' (' + t[1] + ')'; }).join(', ') + '</td>' +
        '<td>' + r.renders.map(function (t) { return '\u201c' + _e(t[0]) + '\u201d (' + t[1] + ')'; }).join(', ') + '</td></tr>';
    }).join('') + '</tbody></table></div>';
}

// ── Fitting a label to its box (the zoom's strip) ────────────────────────────────────────────
function _bdFit(s, w, px) {   // cut a label to the width it has, or drop it
  var n = Math.floor(w / px);
  return n >= s.length ? s : n < 6 ? '' : s.slice(0, n - 1).replace(/[\s,:;]+$/, '') + '\u2026';
}
// ── Shapes (every book as one line, from its zoom, set beside the books built the same way) ──────────
// d.groups: [{title, sub, rows: [{n, a, k, v, ch, z, parts: [{label, short, r, f, t}], dots: [{label, ref, i}]}]}];
// f, t and i are verse indexes in the book. On a book's own article only its group is drawn, the book marked.
function _shapesFor(d, slug) {
  var mine = d.groups.filter(function (g) { return g.rows.some(function (r) { return r.a === slug; }); });
  if (!mine.length) return d;
  var o = Object.assign({}, d, {groups: mine, one: true, caption: d.caption_one || d.caption,
    title: 'Books shaped like ' + mine[0].rows.filter(function (r) { return r.a === slug; }).map(function (r) { return r.n; }).join(' and ')});
  o.links = [{label: 'Every book by its shape', href: 'biblepedia/?cat=diagrams&d=' + encodeURIComponent(d.id)}].concat(d.links || []);
  return o;
}
function _shapesSvg(d, slug) {
  var W = d.one ? 720 : 1000, X0 = d.one ? 132 : 168, X1 = W - 56, PW = X1 - X0, out = [], y = 4;
  var fit = function (s, w) { return s && s.length * 6 + 8 <= w ? s : ''; };
  d.groups.forEach(function (g, gi) {
    y += gi ? 14 : 0;
    out.push('<text class="bp-dg-sh-group" x="0" y="' + (y + 14) + '">' + _e(g.title) + '</text>' +
      '<text class="bp-dg-sh-sub" x="0" y="' + (y + 30) + '">' + _e(g.sub) + '</text>');
    y += 40;
    g.rows.forEach(function (b) {
      var sx = function (i) { return X0 + PW * i / b.v; }, cur = b.a && b.a === slug;
      if (cur) out.push('<rect class="bp-dg-bd-cur" x="-4" y="' + (y - 1) + '" width="' + (W + 8) + '" height="42" rx="4"/>');
      out.push(_link(b.a, '<text class="bp-dg-bd-name" x="0" y="' + (y + 22) + '">' + _e(b.n) + '</text>' +
        '<text class="bp-dg-bd-sub" x="0" y="' + (y + 36) + '">' + _e((b.ch.length > 1 ? b.ch.length + ' chapters, ' : '1 chapter, ') + b.v.toLocaleString('en-US') + ' verses') + '</text>',
        b.n, 'bp-dg-bd-book' + (cur ? ' is-current' : '')));
      // the parts: the zoom's rows, to scale in the line; the longer name where it fits, else the one-word name, else none
      var parts = b.parts.map(function (p, i) {
        var x1 = sx(p.f), x2 = sx(p.t + 1), w = x2 - x1, lab = fit(p.label, w) || fit(p.short, w);
        return '<g class="bp-dg-sh-part is-' + _e(b.k) + (i % 2 ? ' is-odd' : '') + '"><title>' + _e(p.label + ' (' + p.r + ')') + '</title>' +
          '<rect x="' + x1.toFixed(1) + '" y="' + (y + 13) + '" width="' + Math.max(1, w).toFixed(1) + '" height="20"/>' +
          (lab ? '<text x="' + ((x1 + x2) / 2).toFixed(1) + '" y="' + (y + 27) + '">' + _e(lab) + '</text>' : '') + '</g>';
      }).join('');
      var zoom = SITE + 'biblepedia/?cat=diagrams&d=' + encodeURIComponent(b.z);
      out.push('<a class="bp-dg-sh-line" href="' + _e(zoom) + '"><title>' + _e(b.n + ': its zoom') + '</title>' + parts + '</a>' +
        '<a class="bp-dg-sh-zoom" href="' + _e(zoom) + '"><text x="' + (X1 + 8) + '" y="' + (y + 27) + '">zoom \u203a</text></a>');
      // the zoom's turning points, over the line; each opens its verse
      b.dots.forEach(function (p) {
        var x = sx(p.i + 0.5), cy = y + 7;
        out.push('<g class="bp-dg-bd-mk is-' + _e(b.k) + '" data-ref="' + _e(p.ref) + '" tabindex="0" role="button"><title>' + _e(p.label + ': ' + p.ref) + '</title>' +
          '<rect class="bp-dg-hit" x="' + (x - 6).toFixed(1) + '" y="' + (cy - 7) + '" width="12" height="14"/><circle class="bp-dg-sh-dot" cx="' + x.toFixed(1) + '" cy="' + cy + '" r="3.6"/></g>');
      });
      y += 44;
    });
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--shapes' + (d.one ? ' is-one' : '') + '" viewBox="-4 0 ' + (W + 8) + ' ' + y + '" width="' + (W + 8) + '" height="' + y +
    '" role="img" aria-label="' + _e(d.title) + '">' + out.join('') + '</svg>';
}
function _shapesList(d, slug) {
  var link = function (a, t) { return a ? '<a class="wiki-link' + (a === slug ? ' is-current' : '') + '" href="' + _e(_href(a)) + '">' + _e(t) + '</a>' : _e(t); };
  return '<details class="bp-dg-words"><summary>The same, in words</summary>' + d.groups.map(function (g) {
    return '<p><b>' + _e(g.title) + '.</b> ' + _e(g.sub) + '</p><ul>' + g.rows.map(function (b) {
      return '<li>' + link(b.a, b.n) + ' (' + b.v.toLocaleString('en-US') + ' verses): ' + b.parts.map(function (p) { return _e(p.label) + ' (' + _e(p.r) + ')'; }).join('; ') + '. ' +
        '<a href="' + _e(SITE + 'biblepedia/?cat=diagrams&d=' + encodeURIComponent(b.z)) + '">Its zoom</a>.</li>';
    }).join('') + '</ul>';
  }).join('') + '</details>';
}

// ── Zoom (one book's own shape: rows of boxes that start where the text's own words start them) ──
// d.rows: [{label, short, quote, blocks: [{label, r, ref, f, t, tone}], brackets: [{text, i, j, refs}]}]; f and t are verse
// indexes in the book. Each row is drawn to scale in verses within itself; the strip at the foot is the whole book (d.ch).
function _zoomSvg(d) {
  var W = 760, X0 = 176, X1 = 752, PW = X1 - X0, out = [], y = 6;
  var wrap = function (t, max) {
    var lines = [''];
    t.split(' ').forEach(function (w) { var l = lines[lines.length - 1]; if (l && (l + ' ' + w).length > max) lines.push(w); else lines[lines.length - 1] = l ? l + ' ' + w : w; });
    return lines;
  };
  d.rows.forEach(function (r, ri) {
    // widths to scale in verses, except that a box too short for its name is widened to MIN and the rest share what is left
    var need = r.blocks.map(function (b) { return Math.max(_tw(b.label, 6.6), r.bare ? 0 : _tw(b.r, 5.3)) + 12; });
    var n = r.blocks.reduce(function (a, b) { return a + b.t - b.f + 1; }, 0), ws = r.blocks.map(function (b) { return PW * (b.t - b.f + 1) / n; });
    for (var pass = 0; pass < 4; pass++) {
      var small = ws.map(function (w, i) { return w < need[i]; }), fixed = need.reduce(function (a, x, i) { return a + (small[i] ? x : 0); }, 0);
      var rest = ws.reduce(function (a, w, i) { return a + (small[i] ? 0 : w); }, 0);
      if (!rest) break;
      ws = ws.map(function (w, i) { return small[i] ? need[i] : w * (PW - fixed) / rest; });
    }
    var xs = [X0];
    ws.forEach(function (w) { xs.push(xs[xs.length - 1] + w); });
    var q = wrap(r.quote, 29), bh = 38, h = Math.max(bh + 8, 22 + q.length * 13) + (r.brackets || r.see ? 26 : 0) + (r.brackets && r.see ? 16 : 0);
    out.push('<text class="bp-dg-zm-row" x="0" y="' + (y + 15) + '">' + _e(r.label) + '</text>');
    q.forEach(function (l, li) { out.push('<text class="bp-dg-zm-quote" x="0" y="' + (y + 31 + li * 13) + '">' + _e(l) + '</text>'); });
    r.blocks.forEach(function (b, bi) {
      var x1 = xs[bi] + 1, x2 = xs[bi + 1] - 1, w = x2 - x1, cx = x1 + w / 2;
      var lab = _bdFit(b.label, w - 6, 6), rng = r.bare ? '' : _bdFit(b.r, w - 4, 5.4);
      out.push('<g class="bp-dg-zm-block is-' + _e(d.k) + (b.tone ? ' is-' + _e(b.tone) : '') + '" data-ref="' + _e(b.ref) + '" tabindex="0" role="button">' +
        '<title>' + _e((b.title ? b.label + ' ' + b.title : b.label) + ', ' + d.book + ' ' + b.r) + '</title>' +
        '<rect x="' + x1.toFixed(1) + '" y="' + y + '" width="' + Math.max(2, w).toFixed(1) + '" height="' + bh + '" rx="3"/>' +
        (lab ? '<text class="bp-dg-zm-label" x="' + cx.toFixed(1) + '" y="' + (y + (r.bare ? 24 : 17)) + '">' + _e(lab) + '</text>' : '') +
        (rng ? '<text class="bp-dg-zm-range" x="' + cx.toFixed(1) + '" y="' + (y + 31) + '">' + _e(rng) + '</text>' : '') + '</g>');
    });
    (r.brackets || []).forEach(function (k) {
      var x1 = xs[k.i] + 3, x2 = xs[k.j + 1] - 3, by = y + bh + 6;
      out.push('<path class="bp-dg-zm-bracket" d="M' + x1.toFixed(1) + ' ' + by + 'v4H' + x2.toFixed(1) + 'v-4"/>');
      var mid = (x1 + x2) / 2, tw = _tw(k.text, 5.6), lx = Math.max(X0 + tw / 2, Math.min(X1 - tw / 2, mid));
      out.push('<text class="bp-dg-zm-btext" x="' + lx.toFixed(1) + '" y="' + (by + 17) + '"><title>' + _e(k.refs.join('; ')) + '</title>' + _e(k.text) + '</text>');
    });
    (r.see || []).forEach(function (k) {   // a line pointing elsewhere in Scripture, under the row
      out.push('<g class="bp-dg-zm-see" data-ref="' + _e(k.ref) + '" tabindex="0" role="button"><title>' + _e(k.ref) + '</title>' +
        '<text x="' + X0 + '" y="' + (y + bh + 19 + (r.brackets ? 16 : 0)) + '">' + _e(k.text + ': ' + k.ref.replace('-', '\u2013')) + ' \u203a</text></g>');
    });
    y += h + 8;
  });
  // the whole book: chapters, and under them each row's share
  var bx = function (i) { return X0 + PW * i / d.v; }, at = 0;
  out.push('<text class="bp-dg-zm-row" x="0" y="' + (y + 13) + '">The whole book</text>' +
    '<text class="bp-dg-zm-quote" x="0" y="' + (y + 27) + '">' + _e((d.ch.length > 1 ? d.ch.length + ' chapters, ' : '1 chapter, ') + d.v + ' verses') + '</text>');
  d.ch.forEach(function (c, i) {
    var x1 = bx(at), x2 = bx(at + c);
    out.push('<rect class="bp-dg-zm-ch' + (i % 2 ? ' is-odd' : '') + '" x="' + x1.toFixed(1) + '" y="' + y + '" width="' + (x2 - x1).toFixed(1) + '" height="14"/>' +
      (x2 - x1 > 14 ? '<text class="bp-dg-zm-chn" x="' + ((x1 + x2) / 2).toFixed(1) + '" y="' + (y + 11) + '">' + (i + 1) + '</text>' : ''));
    at += c;
  });
  d.rows.forEach(function (r, ri) {
    var x1 = bx(r.blocks[0].f), x2 = bx(r.blocks[r.blocks.length - 1].t + 1), lab = _bdFit(r.short, x2 - x1 - 4, 5.6);
    out.push('<g class="bp-dg-zm-share is-' + _e(d.k) + (ri % 2 ? ' is-odd' : '') + '"><title>' + _e(r.label) + '</title><rect x="' + x1.toFixed(1) + '" y="' + (y + 17) + '" width="' + (x2 - x1).toFixed(1) + '" height="14"/>' +
      (lab ? '<text x="' + ((x1 + x2) / 2).toFixed(1) + '" y="' + (y + 28) + '">' + _e(lab) + '</text>' : '') + '</g>');
  });
  y += 40;
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--zoom" viewBox="0 0 ' + W + ' ' + y + '" width="' + W + '" height="' + y + '" role="img" aria-label="' + _e(d.title) + '">' + out.join('') + '</svg>';
}
function _zoomList(d) {
  return '<details class="bp-dg-words"><summary>The same, in words</summary><ul>' + d.rows.map(function (r) {
    return '<li><b>' + _e(r.label) + '</b> (' + _e(r.quote) + '): ' + r.blocks.map(function (b) { return _e(b.title ? b.label + ' ' + b.title : b.label) + ' ' + _refSpan(b.ref); }).join('; ') + '.' +
      (r.brackets || []).map(function (k) { return ' ' + _e(k.text) + ': ' + k.refs.map(_refSpan).join(', ') + '.'; }).join('') +
      (r.see || []).map(function (k) { return ' ' + _e(k.text) + ': ' + _refSpan(k.ref) + '.'; }).join('') + '</li>';
  }).join('') + '</ul></details>';
}

// ── Figure ──────────────────────────────────────────────────────────────────────────────────
// ── Cards (the teaching drawings: a line drawing, a title, the words of Scripture, a few lines) ──
// d.groups: [{label?, sub?, cards: [{g, title, sub?, q?, ref?, lines?: [{k, t, ref?}], a?, tone?, note?}]}];
// d.legend: {tone: words}; d.numbered: number the cards across the groups. Quotes are checked in scripts/diagrams/cardlib.py.
// GLYPH: small line drawings on a 24-unit square, stroked in the card's tone; cardlib.py reads the names from here.
var GLYPH = {
  bread: 'M4 14c0-4 3.5-7 8-7s8 3 8 7v4H4zM9 10l-1 3M13 9.5l-1 3.5M17 10.5l-1 2.5',
  lamp: 'M3 13c3 4 12 4 15 0l3-2h-5c-3-2-9-2-13 2zM10 9.5V8M18 8c1.2-1.4.3-3 0-4 1.3.9 2.2 2.6 0 4z',
  door: 'M6 21V5a6 6 0 0 1 12 0v16zM3 21h18M15 13h.01',
  staff: 'M10 21V8a4 4 0 1 1 8 0v1',
  sunrise: 'M3 18h18M7 18a5 5 0 0 1 10 0M12 5v3M5.6 9.6l2 2M18.4 9.6l-2 2M3 21h18',
  road: 'M9 21l2-18M15 21l-2-18M12 6v1.5M12 11v2M12 16.5v2.5',
  vine: 'M12 7V4.5c2 0 3-1 4-2.5M7 5.5c1.3-2 3.3-2 5-.8-1.3 2-3.3 2-5 .8zM9 8.4a1.6 1.6 0 1 1 0 3.2 1.6 1.6 0 0 1 0-3.2zM12.2 8.4a1.6 1.6 0 1 1 0 3.2 1.6 1.6 0 0 1 0-3.2zM15.4 8.4a1.6 1.6 0 1 1 0 3.2 1.6 1.6 0 0 1 0-3.2zM10.6 11.6a1.6 1.6 0 1 1 0 3.2 1.6 1.6 0 0 1 0-3.2zM13.8 11.6a1.6 1.6 0 1 1 0 3.2 1.6 1.6 0 0 1 0-3.2zM12.2 14.8a1.6 1.6 0 1 1 0 3.2 1.6 1.6 0 0 1 0-3.2z',
  jar: 'M8 3h8M9.5 3v2.5C6.5 7 5.5 9.5 5.5 13c0 4.5 2.5 7 6.5 7s6.5-2.5 6.5-7c0-3.5-1-6-4-7.5V3',
  hand: 'M7 13V6.5a1.5 1.5 0 0 1 3 0V11M10 11V4.5a1.5 1.5 0 0 1 3 0V11M13 11V5.5a1.5 1.5 0 0 1 3 0V12M16 12V8.5a1.5 1.5 0 0 1 3 0V14c0 4-3 7-7 7-3 0-5-1.5-6-4l-2.2-4a1.5 1.5 0 0 1 2.6-1.4L7 14',
  fish: 'M3 12c4-5 10-5 14 0-4 5-10 5-14 0zM17 12l4-3.5v7zM7.5 11h.01',
  waves: 'M2 9c2-2 4-2 6 0s4 2 6 0 4-2 6 0M2 14c2-2 4-2 6 0s4 2 6 0 4-2 6 0M2 19c2-2 4-2 6 0s4 2 6 0 4-2 6 0',
  eye: 'M2 12s4-6.5 10-6.5S22 12 22 12s-4 6.5-10 6.5S2 12 2 12zM12 9a3 3 0 1 1 0 6 3 3 0 0 1 0-6z',
  tomb: 'M2 20h20M4 20v-7a8 8 0 0 1 16 0v7M9 20v-4a3 3 0 0 1 6 0v4M17.5 20a2.5 2.5 0 1 1 3-2.4',
  heart: 'M12 20s-7.5-4.6-7.5-10.2A4.2 4.2 0 0 1 12 7.4a4.2 4.2 0 0 1 7.5 2.4C19.5 15.4 12 20 12 20z',
  crown: 'M4 17L3 8l5 4 4-6 4 6 5-4-1 9zM4 20h16',
  shield: 'M12 3l7.5 3v6c0 4.6-3.2 7.7-7.5 9.2C7.7 19.7 4.5 16.6 4.5 12V6z',
  sword: 'M20 3l-.6 4.6L9.6 17.4 6.6 14.4 16.4 4.6zM5 13l6 6M7.8 16.2L4 20',
  helmet: 'M4 16a8 8 0 0 1 16 0v3h-5v-3.5H9V19H4zM12 8V4.5M9 4.5h6',
  belt: 'M2 10h20v4H2zM10 8.5h4v7h-4zM12 12h2',
  breastplate: 'M7 4l5 2 5-2 3 4-2 12H6L4 8zM12 6v14M8 11h8',
  sandal: 'M6 19c-.5-4 .5-12 5-14 3-1 5 2 5 6l3 5.5c.8 1.6-.2 2.5-1.8 2.5H7.5C6.8 19 6.1 19.5 6 19zM9.5 10.5h6M8.5 14h8',
  scroll: 'M7 4h10.5A2.5 2.5 0 0 1 20 6.5V18a2 2 0 0 1-2 2H8M7 4a2.5 2.5 0 0 0-2.5 2.5V8H9.5V6.5A2.5 2.5 0 0 0 7 4zM8 20a2 2 0 0 1-2-2v-2h4v2a2 2 0 0 1-2 2zM11 9h6M11 12.5h6',
  key: 'M8 8.5a3.5 3.5 0 1 1 0 7 3.5 3.5 0 0 1 0-7zM11.5 12H21M18 12v3M21 12v2.5',
  seed: 'M12 21v-7M12 14c-3 0-5-2-5-5 3 0 5 2 5 5zM12 12c0-3 2-5 5-5 0 3-2 5-5 5zM5 21h14',
  coin: 'M12 4a8 8 0 1 1 0 16 8 8 0 0 1 0-16zM12 7.5a4.5 4.5 0 1 1 0 9 4.5 4.5 0 0 1 0-9z',
  sheep: 'M5.5 15a3 3 0 0 1 .7-5.6 3 3 0 0 1 5-1.7 3 3 0 0 1 5 1.4 3 3 0 0 1 1.3 5.9zM8 15v4M15 15v4M19 9.5a1.8 1.8 0 1 1 0 3.6',
  house: 'M3 11l9-7 9 7M5 9.5V20h14V9.5M10 20v-5h4v5',
  tree: 'M12 21v-7M12 15l-3-3M12 16.5l3-3M12 3a6 6 0 0 1 6 6c0 3.3-2.7 5-6 5s-6-1.7-6-5a6 6 0 0 1 6-6zM8 21h8',
  fruit: 'M12 8.5a6 6 0 1 1-.01 0zM12 8.5V5.5c1-1.2 3-1.2 4 0M12 6c-1-1.5-3-1.5-4-.5',
  dove: 'M3 12c3 0 5-1.5 6.5-4.5 1 3 3.5 5 7.5 5l4-2-2 4c-3 3.5-9.5 4.2-13.5 2zM14.5 9l1.5-3.5M9 16l-2 3.5',
  cross: 'M12 3v18M7 8h10',
  scales: 'M12 4v16M8 20h8M4 7h16M6 7l-3 6.5a3 3 0 0 0 6 0zM18 7l-3 6.5a3 3 0 0 0 6 0z',
  chain: 'M10 7.5L8.6 6.1a3 3 0 0 0-4.2 0l-.3.3a3 3 0 0 0 0 4.2L6 12.5M14 16.5l1.4 1.4a3 3 0 0 0 4.2 0l.3-.3a3 3 0 0 0 0-4.2L18 11.5M10.5 11l-1.5-2.5M13.5 13l1.5 2.5M8.5 13.5l-2 .5M15.5 10.5l2-.5',
  family: 'M7.5 4.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM16.5 4.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM12 11a2 2 0 1 1 0 4 2 2 0 0 1 0-4zM3 20v-3.5a4.5 4.5 0 0 1 9 0M12 20v-3.5a4.5 4.5 0 0 1 9 0',
  handshake: 'M2 11l4-4 3.5 1.5L13 7l3.5 1L22 11M6 7l-2 8 3 3M18 8l2 7-3 3M8.5 16.5l2 2c.8.8 2 .8 2.8 0l3.7-3.7M9 12.5l3-2.5 4.5 4.5',
  healing: 'M12 3a9 9 0 1 1 0 18 9 9 0 0 1 0-18zM12 8v8M8 12h8',
  link: 'M9 7.5a4.5 4.5 0 1 1 0 9 4.5 4.5 0 0 1 0-9zM15 7.5a4.5 4.5 0 1 1 0 9 4.5 4.5 0 0 1 0-9z',
  cloud: 'M7 18a4 4 0 0 1-.6-8A6 6 0 0 1 18 9.2 4.4 4.4 0 0 1 17.5 18z',
  fire: 'M12 21c-4 0-6.5-2.8-6.5-6.3 0-4 4-6 4-10.7 3.2 2 6.3 5 6.3 9.3 1-1 1.2-2.2 1.2-3.3 1.2 1.8 1.5 3.2 1.5 4.7 0 3.5-2.5 6.3-6.5 6.3z',
  mountain: 'M2 20l7-12 4 6 3-4 6 10zM7.3 11h3.4',
  tablets: 'M3.5 20V8a4 4 0 0 1 8 0v12zM12.5 20V8a4 4 0 0 1 8 0v12zM6 11h3M6 14h3M6 17h3M15 11h3M15 14h3M15 17h3',
  pearl: 'M12 6a6 6 0 1 1 0 12 6 6 0 0 1 0-12zM9.5 10a3 3 0 0 1 2.5-1.5',
  net: 'M4 4h16l-2 16H6zM8.5 4l.8 16M12 4v16M15.5 4l-.8 16M4.6 9h14.8M5.3 14.5h13.4',
  leaven: 'M3.5 13h17L18 20H6zM6 13c0-4 2.7-6 6-6s6 2 6 6M10 9.5c.5-.8 1.2-1.1 2-1.1',
  lampstand: 'M12 7v13M8 20h8M4.5 7c0 5 3 6 7.5 6s7.5-1 7.5-6M8 7c0 3 1.7 4 4 4s4-1 4-4M4.5 4.5v.5M8 4.5v.5M12 4.5v.5M16 4.5v.5M19.5 4.5v.5',
  altar: 'M5 9h14v11H5zM5 9V6.5M19 9V6.5M5 14h14M12 7c-1-1-.4-2.6 0-4 1.2 1.2 1.6 2.8 0 4z',
  basin: 'M3.5 10h17c0 4-3.4 6.5-8.5 6.5S3.5 14 3.5 10zM12 16.5V20M7.5 20h9',
  table: 'M3 10h18M5 10v10M19 10v10M6 10V7.5h4V10M14 10V7.5h4V10',
  incense: 'M7 12h10v8H7zM6 12h12M12 3c-1.8 1.6 1.8 2.6 0 4.5 1.5 1 1 2.2 0 3',
  veil: 'M3 3.5h18M5 3.5V21M19 3.5V21M5 3.5c3 3 3 14.5 7 17.5M19 3.5c-3 3-3 14.5-7 17.5',
  ark: 'M4 13h16v7H4zM4 13l2.5-6 5.5 4 5.5-4L20 13M2 16.5h2M20 16.5h2',
  gate: 'M4 21V9l8-5 8 5v12M8 21v-7a4 4 0 0 1 8 0v7M2 21h20',
  star: 'M12 3l2.6 5.6 6.1.8-4.5 4.2 1.2 6L12 16.6l-5.4 3 1.2-6-4.5-4.2 6.1-.8z',
  water: 'M12 3c-4 5-6.5 8-6.5 11.3a6.5 6.5 0 0 0 13 0C18.5 11 16 8 12 3zM9 15a3 3 0 0 0 3 3',
  salt: 'M8 4h8l1 4H7zM7 8h10v12H7zM10 12h.01M14 12h.01M12 15h.01',
  wheat: 'M12 21V5M12 9c-2 0-3-1.5-3-3 2 0 3 1.5 3 3zM12 9c2 0 3-1.5 3-3-2 0-3 1.5-3 3zM12 13c-2 0-3-1.5-3-3 2 0 3 1.5 3 3zM12 13c2 0 3-1.5 3-3-2 0-3 1.5-3 3zM12 17c-2 0-3-1.5-3-3 2 0 3 1.5 3 3zM12 17c2 0 3-1.5 3-3-2 0-3 1.5-3 3z',
  mustard: 'M12 21v-6M12 16l-2.5-2.5M12 17l2.5-2.5M12 3.5c4 0 7 2.6 7 6s-3 5.5-7 5.5-7-2-7-5.5 3-6 7-6zM15 5.5l1.5-1 1.5 1M4 21h16',
  treasure: 'M3 11h18v9H3zM3 11a9 4.5 0 0 1 18 0M10.5 13h3v3.5h-3z',
  'lost-coin': 'M10 5a5 5 0 1 1 0 10 5 5 0 0 1 0-10zM10 7.8a2.2 2.2 0 1 1 0 4.4 2.2 2.2 0 0 1 0-4.4zM14 14l6 6',
  son: 'M8 3.5a2 2 0 1 1 0 4 2 2 0 0 1 0-4zM16 3.5a2 2 0 1 1 0 4 2 2 0 0 1 0-4zM4.5 20l1.5-8.5 6 3.5 6-3.5 1.5 8.5M9 10.5l3 2 3-2',
  talent: 'M5 9a7 2.5 0 1 0 14 0 7 2.5 0 1 0-14 0zM5 9v8c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5V9M5 13c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5',
  prayer: 'M12 3.5L9 12v5l3 3.5 3-3.5v-5zM12 3.5v17M9 17l-3.5 3M15 17l3.5 3',
  book: 'M3 5c3-1 6-1 9 1v14c-3-2-6-2-9-1zM21 5c-3-1-6-1-9 1v14c3-2 6-2 9-1z',
  mouth: 'M4 5h16v11H9.5L4 20z',
  ear: 'M7.5 9.5a4.5 4.5 0 0 1 9 0c0 3.2-3 4.2-3 7.3a2.7 2.7 0 0 1-5.4 0M10 9.5a2 2 0 0 1 4 0c0 1.2-1 1.8-1.5 2.5',
  feet: 'M8 4a2.5 4 0 1 1-.01 0zM7 13.5h2M16 10a2.5 4 0 1 1-.01 0zM15 19.5h2',
  body: 'M12 2.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM12 8.5v7M6.5 11h11M12 15.5l-4 6M12 15.5l4 6',
  dot: 'M12 9a3 3 0 1 1 0 6 3 3 0 0 1 0-6z'
};
function _glyph(g) {
  return '<svg class="bp-dg-card__g" viewBox="0 0 24 24" width="40" height="40" aria-hidden="true"><path d="' + (GLYPH[g] || GLYPH.dot) + '"/></svg>';
}
// ── Measures (ladders of units: each bar one unit, cut into the next smaller one) ───────────
// d.ladders: [{title, sub?, rows: [{unit, size, ref, src: 'text'|'later', parts?, of?, a?, note?}]}]
// ── Chiasm (a passage whose parts mirror each other: A B C ... C' B' A', set in by depth) ───
// d.figures: [{title, ref, by, note?, lines: [{k: 'A' | "A'" | 'X', t, ref?}]}]; X is the centre.
// ── Arcs (cross-references: the books end to end, an arc for each strong link between two chapters) ──
// d.axis, d.total as for barcodes; d.arcs: flat [x1, x2, weight class 0-3, ...] in verse positions; d.top: [{n, books, pairs}].
var ARC_W = 1000, ARC_X0 = 12, ARC_X1 = 988, ARC_BASE = 500;
function _arcX(d, v) { return ARC_X0 + (ARC_X1 - ARC_X0) * v / d.total; }
function _arcPath(d, i) {
  var a = _arcX(d, d.arcs[i]), b = _arcX(d, d.arcs[i + 1]), r = ((b - a) / 2).toFixed(1);
  return 'M' + a.toFixed(1) + ' ' + ARC_BASE + 'A' + r + ' ' + r + ' 0 0 1 ' + b.toFixed(1) + ' ' + ARC_BASE;
}
function _arcBook(books, v) { for (var i = books.length - 1; i >= 0; i--) if (v >= books[i].at) return i; return 0; }
function _arcRef(d, v) {                    // a verse's place on the axis back to its reference, from d.ch (verses a chapter, book by book)
  var books = _bcBooks(d), k = _arcBook(books, v), r = v - books[k].at, ch = d.ch[k], c = 0;
  while (c < ch.length - 1 && r >= ch[c]) { r -= ch[c]; c++; }
  return books[k].b.n + ' ' + (c + 1) + ':' + (r + 1);
}
function _arcPicked(d, pick) {             // every drawn arc with an end in book pick; with verse pairs (d.vp), each a link to the verse at its far end
  if (pick < 0) return '';
  var books = _bcBooks(d), out = [];
  for (var i = 0; i < d.arcs.length; i += 3) {
    var ia = _arcBook(books, d.arcs[i]) === pick, ib = _arcBook(books, d.arcs[i + 1]) === pick, p;
    if (!ia && !ib) continue;
    p = _arcPath(d, i);
    if (!d.vp) { out.push('<path class="bp-dg-arc-on" d="' + p + '"/>'); continue; }
    var ra = _arcRef(d, d.vp[i / 3 * 2]), rb = _arcRef(d, d.vp[i / 3 * 2 + 1]);
    out.push('<g class="bp-dg-arc-link" data-ref="' + _e(ia && !ib ? rb : ra) + '" aria-label="' + _e(ra + ' and ' + rb) + '">' +
      '<path class="bp-dg-arc-hit" d="' + p + '"/><path class="bp-dg-arc-on" d="' + p + '"/></g>');
  }
  return out.join('');
}
function _arcsSvg(d, pick) {
  var books = _bcBooks(d), paths = ['', '', '', ''], out = [];
  for (var i = 0; i < d.arcs.length; i += 3) paths[d.arcs[i + 2]] += _arcPath(d, i);
  paths.forEach(function (p, w) { out.push('<path class="bp-dg-arc is-w' + w + '" d="' + p + '"/>'); });
  out.push('<g class="bp-dg-arc-picked">' + _arcPicked(d, pick) + '</g>');
  books.forEach(function (o, k) {
    var x0 = _arcX(d, o.at), x1 = _arcX(d, o.at + o.b.v);
    out.push('<rect class="bp-dg-shelf-book is-' + _e(o.b.k) + (k === pick ? ' is-picked' : '') + '" data-book="' + k + '" x="' + x0.toFixed(2) +
      '" y="' + (ARC_BASE + 4) + '" width="' + Math.max(0.6, x1 - x0).toFixed(2) + '" height="14"><title>' + _e(o.b.n) + '</title></rect>');
  });
  var nt = books.filter(function (o) { return o.b.n === 'Matthew'; })[0], xn = _arcX(d, nt.at);
  out.push('<text class="bp-dg-bc-testament" x="' + ((ARC_X0 + xn) / 2).toFixed(1) + '" y="' + (ARC_BASE + 34) + '">Old Testament</text>' +
    '<text class="bp-dg-bc-testament" x="' + ((xn + ARC_X1) / 2).toFixed(1) + '" y="' + (ARC_BASE + 34) + '">New Testament</text>');
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--arcs' + (pick >= 0 ? ' is-picking' : '') + '" viewBox="0 0 ' + ARC_W + ' ' + (ARC_BASE + 42) +
    '" width="' + ARC_W + '" height="' + (ARC_BASE + 42) + '" role="img" aria-label="' +
    _e('Arcs joining chapters that cross-reference each other, ' + d.arcs.length / 3 + ' pairs; the list below gives each book\u2019s strongest links') + '">' + out.join('') + '</svg>';
}
function _arcsHtml(d, slug) {
  var books = _bcBooks(d), pick = -1;
  books.forEach(function (o, k) { if (o.b.a && o.b.a === slug) pick = k; });
  var opts = '<option value="-1">All books</option>' + books.map(function (o, k) {
    return '<option value="' + k + '"' + (k === pick ? ' selected' : '') + '>' + _e(o.b.n) + '</option>';
  }).join('');
  var list = d.top.map(function (t) {
    return '<li><b>' + _e(t.n) + '</b>: most linked with ' + _e(t.books.join(', ')) + (t.pairs.length ? '; strongest: ' + _e(t.pairs.join('; ')) : '') + '</li>';
  }).join('');
  return '<p class="bp-dg-arcs-pick"><label>Show the links of <select class="bp-dg-arcs-select">' + opts + '</select></label></p>' +
    '<div class="bp-diagram__scroll" tabindex="0">' + _arcsSvg(d, pick) + '</div>' +
    '<details class="bp-dg-words"><summary>Each book\u2019s strongest links, in words</summary><ul class="bp-dg-arcs-list">' + list + '</ul></details>';
}
function _wireArcs(fig, d) {
  if (!fig) return;
  var sel = fig.querySelector('.bp-dg-arcs-select'), svg = fig.querySelector('svg.bp-dg--arcs');
  var set = function (k) {
    sel.value = String(k);
    svg.classList.toggle('is-picking', k >= 0);
    var g = svg.querySelector('.bp-dg-arc-picked'); g.innerHTML = _arcPicked(d, k); wireRefLinks(g);
    svg.querySelectorAll('rect[data-book]').forEach(function (r) { r.classList.toggle('is-picked', +r.getAttribute('data-book') === k); });
  };
  sel.addEventListener('change', function () { set(+sel.value); });
  svg.querySelectorAll('rect[data-book]').forEach(function (r) {
    r.addEventListener('click', function () { var k = +r.getAttribute('data-book'); set(+sel.value === k ? -1 : k); });
  });
}

// ── Book posters (one a book: the book in the whole Bible; its inside is on the zoom) ─────────────────
// d.arcs is a small arcs drawing (the book's own strongest links, with verse pairs); d.net a small network (one person and
// those around them); d.words barcode rows with a fact each; d.place, d.story and d.next the book's place in the story.
function _posterCard(cls, head, sub, body) {
  return '<section class="bp-dg-pst-card' + (cls ? ' bp-diagram--' + cls : '') + '"><h4>' + _e(head) + '</h4>' + (sub ? '<p class="bp-dg-pst-sub">' + _e(sub) + '</p>' : '') + body + '</section>';
}
function _posterStep(s) { return /\d+:\d+/.test(s) ? _refSpan(s) : _e(s); }
function _posterHtml(d) {
  var a = d.arcs, cards = [];
  cards.push(_posterCard('arcs', 'Where ' + d.book + ' points',
    'Its ' + (a.arcs.length / 3) + ' strongest links to other books, by readers\u2019 votes (at most 12 to any one book' + (d.gospel ? ', 4 to each other Gospel, so its quotations show beside its parallels' : '') + '). Most linked with ' + d.most.join(', ') + '. Tap an arc to read the verse it points to.',
    '<div class="bp-diagram__scroll" tabindex="0">' + _arcsSvg(a, a.pick) + '</div>' +
    '<p class="bp-dg-pst-fact">Strongest: ' + d.pairs.map(function (p) { return _refSpan(p[0]) + ' and ' + _refSpan(p[1]); }).join('; ') + '.</p>'));
  if (d.net) cards.push(_posterCard('network', 'Who is with whom',
    'From Nave\u2019s Topical Bible: the people who share the most verses of ' + d.book + ' with ' + d.net.people[0][1] + ' (the number is the verses they share).',
    '<div class="bp-dg-net-box">' + _netSvg(d.net, 0, true) + '</div>'));
  d.words.forEach(function (w, k) {
    cards.push(_posterCard('barcode', k ? 'And ' + w.head : 'A word that marks the book: ' + w.head, w.sub,
      '<div class="bp-diagram__scroll" tabindex="0">' + _barcodeSvg({ title: 'Where \u201c' + w.head + '\u201d falls across the Bible', total: a.total, axis: a.axis, rows: [w.row] }, d.slug) + '</div>' +
      '<p class="bp-dg-pst-fact">' + _e(w.fact) + '</p>'));
  });
  cards.push(_posterCard('', 'Its place in the story', d.place,
    '<p class="bp-dg-pst-line">' + d.story.map(function (s) { return '<span>' + _posterStep(s) + '</span>'; }).join('<i aria-hidden="true">\u2192</i>') + '</p>' +
    (d.next.length ? '<p class="bp-dg-pst-fact">Drawings to open next: ' + d.next.map(function (n) {
      return '<a href="' + _e(BIBLEPEDIA_URL + '?cat=diagrams&d=' + encodeURIComponent(n.id)) + '">' + _e(n.title) + '</a>';
    }).join(', ') + '.</p>' : '')));
  return '<div class="bp-dg-poster"><p class="bp-dg-pst-stats"><span><b>' + d.stats[0] + '</b> chapter' + (d.stats[0] > 1 ? 's' : '') + '</span><span><b>' +
    d.stats[1].toLocaleString('en') + '</b> verses</span><span><b>\u2248 ' + _e(d.stats[2]) + '</b> to read aloud</span></p>' +
    '<div class="bp-dg-pst-grid">' + cards.join('') + '</div></div>';
}

// ── Network (one person in the middle, the people who share the most verses with them around) ──
// d.people: [[id, name, verses, link?]]: link, when there, is the article a person without one of their own links to (people-split.json);
// d.ties[i]: [[j, shared], ...] strongest first; d.start: who to show first.
function _netSvg(d, i, link) {
  var C = 290, R = 200, out = [], L = d.ties[i] || [], max = L.length ? L[0][1] : 1, me = d.people[i];
  L.forEach(function (l, k) {
    var t = -Math.PI / 2 + 2 * Math.PI * k / L.length, x = C + R * Math.cos(t), y = C + R * Math.sin(t);
    out.push('<line class="bp-dg-net-line" x1="' + C + '" y1="' + C + '" x2="' + x.toFixed(1) + '" y2="' + y.toFixed(1) +
      '" stroke-width="' + (1 + 6 * l[1] / max).toFixed(1) + '"/>');
  });
  L.forEach(function (l, k) {
    var p = d.people[l[0]], t = -Math.PI / 2 + 2 * Math.PI * k / L.length, x = C + R * Math.cos(t), y = C + R * Math.sin(t);
    var lx = C + (R + 16) * Math.cos(t), ly = C + (R + 16) * Math.sin(t) + 4, anchor = Math.cos(t) > 0.2 ? 'start' : Math.cos(t) < -0.2 ? 'end' : 'middle';
    if (anchor === 'middle') ly += Math.sin(t) > 0 ? 10 : -6;
    var node = '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="9"/><text class="bp-dg-net-label" x="' + lx.toFixed(1) + '" y="' + ly.toFixed(1) +
      '" text-anchor="' + anchor + '">' + _e(p[1]) + ' <tspan class="bp-dg-net-n">' + l[1] + '</tspan></text>';
    out.push(link ? '<a class="bp-dg-net-node" href="' + _e(_href(p[3] || p[0])) + '" aria-label="' + _e(p[1] + ', ' + l[1] + ' shared verses') + '">' + node + '</a>'
      : '<g class="bp-dg-net-node" data-i="' + l[0] + '" tabindex="0" role="button" aria-label="' + _e(p[1] + ', ' + l[1] + ' shared verses; show their links') + '">' + node + '</g>');
  });
  var mw = 9.6 * me[1].length + 30;
  out.push('<rect class="bp-dg-net-me" x="' + (C - mw / 2).toFixed(1) + '" y="' + (C - 20) + '" width="' + mw.toFixed(1) + '" height="40" rx="20"/><text class="bp-dg-net-mename" x="' + C + '" y="' + (C + 5) + '" text-anchor="middle">' + _e(me[1]) + '</text>');
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--net" viewBox="-70 0 720 580" width="720" height="580" role="img" aria-label="' +
    _e(me[1] + ' shares the most verses with ' + L.map(function (l) { return d.people[l[0]][1] + ' (' + l[1] + ')'; }).join(', ')) + '">' + out.join('') + '</svg>';
}
function _netList(d, i) {
  var me = d.people[i];
  return '<p class="bp-dg-net-words"><a class="wiki-link" href="' + _e(_href(me[3] || me[0])) + '">' + _e(me[1]) + '</a> (' + me[2] + ' verses) shares the most with ' +
    (d.ties[i] || []).map(function (l) { var p = d.people[l[0]]; return '<a class="wiki-link" href="' + _e(_href(p[3] || p[0])) + '">' + _e(p[1]) + '</a> (' + l[1] + ')'; }).join(', ') + '.</p>';
}
function _netHtml(d, slug) {
  var at = d.start;
  var own = -1, named = -1;                // the person the page is, else the first split person who links to it (the John page)
  d.people.forEach(function (p, k) { if (p[0] === slug) own = k; else if (named < 0 && p[3] === slug) named = k; });
  if (own >= 0) at = own; else if (named >= 0) at = named;
  var order = d.people.map(function (p, k) { return k; }).sort(function (a, b) { return d.people[a][1].localeCompare(d.people[b][1]); });
  var opts = order.map(function (k) { return '<option value="' + k + '"' + (k === at ? ' selected' : '') + '>' + _e(d.people[k][1]) + '</option>'; }).join('');
  return '<p class="bp-dg-arcs-pick"><label>Person <select class="bp-dg-net-select">' + opts + '</select></label></p>' +
    '<div class="bp-diagram__scroll bp-dg-net-box" tabindex="0">' + _netSvg(d, at) + '</div><div class="bp-dg-net-listbox">' + _netList(d, at) + '</div>';
}
function _wireNet(fig, d) {
  if (!fig) return;
  var sel = fig.querySelector('.bp-dg-net-select'), box = fig.querySelector('.bp-dg-net-box'), list = fig.querySelector('.bp-dg-net-listbox');
  var set = function (i) {
    sel.value = String(i); box.innerHTML = _netSvg(d, i); _svgRoles(box); list.innerHTML = _netList(d, i); wireRefLinks(list);
    box.querySelectorAll('.bp-dg-net-node').forEach(function (g) {
      var go = function () { set(+g.getAttribute('data-i')); };
      g.addEventListener('click', go);
      g.addEventListener('keydown', function (ev) { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); go(); } });
    });
  };
  sel.addEventListener('change', function () { set(+sel.value); });
  set(+sel.value);
}

function _chiasmHtml(d, slug) {
  var ABC = 'ABCDEFGHIJ';
  return '<div class="bp-dg-chiasms">' + d.figures.map(function (f) {
    var lines = f.lines.map(function (l) {
      var mid = l.k === 'X', depth = mid ? f.lines.length : ABC.indexOf(l.k.charAt(0));
      if (mid) depth = Math.max.apply(null, f.lines.filter(function (x) { return x.k !== 'X'; }).map(function (x) { return ABC.indexOf(x.k.charAt(0)); })) + 1;
      return '<li class="bp-dg-chi__line' + (mid ? ' is-mid' : '') + ' is-t' + (depth % 5) + '" style="--d:' + depth + '">' +
        '<b class="bp-dg-chi__k">' + (mid ? '&#9733;' : _e(l.k)) + '</b> <span>' + _e(l.t) + '</span>' + (l.ref ? ' ' + _refSpan(l.ref) : '') + '</li>';
    }).join('');
    return '<section class="bp-dg-chi"><h4 class="bp-dg-chi__title">' + _e(f.title) + ' ' + _refSpan(f.ref) + '</h4>' +
      '<p class="bp-dg-chi__by">' + _e(f.by) + '</p><ol class="bp-dg-chi__lines">' + lines + '</ol>' +
      (f.note ? '<p class="bp-dg-chi__note">' + _e(f.note) + '</p>' : '') + '</section>';
  }).join('') + '</div>';
}

function _measuresHtml(d, slug) {
  var lad = d.ladders.map(function (L) {
    var rows = L.rows.map(function (r) {
      var name = r.a ? '<a class="wiki-link' + (r.a === slug ? ' is-current' : '') + '" href="' + _e(_href(r.a)) + '">' + _e(r.unit) + '</a>' : _e(r.unit);
      var bar = '';
      if (r.parts) {
        var segs = '';
        for (var i = 0; i < r.parts; i++) segs += '<i' + (i === 0 ? ' class="is-first"' : '') + '></i>';
        bar = '<div class="bp-dg-ms__bar' + (r.src === 'later' ? ' is-later' : '') + '" role="img" aria-label="' +
          _e('1 ' + r.unit + ' = ' + r.parts + ' ' + r.of + (r.src === 'later' ? ', from later writings' : ', as the Bible states')) + '">' + segs + '</div>' +
          '<span class="bp-dg-ms__eq">= ' + r.parts + ' ' + _e(r.of) + '</span>';
      }
      return '<li class="bp-dg-ms__row' + (r.parts ? '' : ' is-plain') + '"><div class="bp-dg-ms__name"><b>' + name + '</b> ' +
        '<span class="bp-dg-ms__size">' + _e(r.size) + '</span> ' + _refSpan(r.ref) +
        (r.note ? '<span class="bp-dg-ms__note">' + _e(r.note) + '</span>' : '') + '</div>' +
        (bar ? '<div class="bp-dg-ms__scale">' + bar + '</div>' : '') + '</li>';
    }).join('');
    return '<section class="bp-dg-ms"><h4 class="bp-dg-ms__title">' + _e(L.title) + '</h4>' +
      (L.sub ? '<p class="bp-dg-ms__sub">' + _e(L.sub) + '</p>' : '') + '<ol class="bp-dg-ms__rows">' + rows + '</ol></section>';
  }).join('');
  var legend = '<p class="bp-diagram__legend"><span class="bp-diagram__key"><i class="bp-dg-swatch bp-dg-ms-key"></i>The Bible states this step</span>' +
    '<span class="bp-diagram__key"><i class="bp-dg-swatch bp-dg-ms-key is-later"></i>The step comes from later writings</span>' +
    '<span class="bp-diagram__key"><i class="bp-dg-swatch bp-dg-ms-key is-first"></i>One of the smaller unit</span></p>';
  return '<div class="bp-dg-measures">' + lad + '</div>' + legend;
}

function _cardsHtml(d, slug) {
  var n = 0;
  return (d.groups || []).map(function (g) {
    return (g.label ? '<h4 class="bp-dg-cards__group">' + _e(g.label) + '</h4>' : '') +
      (g.sub ? '<p class="bp-dg-cards__sub">' + _e(g.sub) + '</p>' : '') +
      '<ul class="bp-dg-cards' + (d.cols ? ' is-c' + d.cols : '') + '">' + g.cards.map(function (c) {
        n++;
        var cur = c.a && c.a === slug;
        var title = c.a ? '<a class="wiki-link" href="' + _e(_href(c.a)) + '">' + _e(c.title) + '</a>' : _e(c.title);
        return '<li class="bp-dg-card is-' + _e(c.tone || 'plain') + (cur ? ' is-current' : '') + '">' +
          '<div class="bp-dg-card__head">' + _glyph(c.g) + '<div><h5 class="bp-dg-card__title">' + (d.numbered ? '<span class="bp-dg-card__n">' + n + '</span> ' : '') + title + '</h5>' +
          (c.sub ? '<p class="bp-dg-card__sub">' + _e(c.sub) + '</p>' : '') + '</div></div>' +
          (c.q ? '<blockquote class="bp-dg-card__q">\u201c' + _e(c.q) + '\u201d ' + (c.ref ? _refSpan(c.ref) : '') + '</blockquote>' : (c.ref ? '<p class="bp-dg-card__ref">' + _refSpan(c.ref) + '</p>' : '')) +
          ((c.lines || []).length ? '<dl class="bp-dg-card__lines">' + c.lines.map(function (l) {
            return '<dt>' + _e(l.k) + '</dt><dd>' + _e(l.t) + (l.ref ? ' ' + _refSpan(l.ref) : '') + '</dd>';
          }).join('') + '</dl>' : '') +
          (c.note ? '<p class="bp-dg-card__note">' + _e(c.note) + '</p>' : '') + '</li>';
      }).join('') + '</ul>';
  }).join('') + (d.legend ? '<p class="bp-diagram__legend">' + Object.keys(d.legend).map(function (k) {
    return '<span class="bp-diagram__key"><i class="bp-dg-swatch is-card-' + _e(k) + '"></i>' + _e(d.legend[k]) + '</span>';
  }).join('') + '</p>' : '');
}

// A book's zoom and poster lead to the book's infographic (/biblepedia/books/<book>/), except on that page itself.
function _bookPageLink(d) {
  var path = typeof location !== 'undefined' ? location.pathname : '';
  // the cross-reference drawings lead to the explorer (/biblepedia/crossrefs/), except on its own pages
  var xr = '';
  if (!/\/biblepedia\/crossrefs\//.test(path)) {
    if (d.id === 'cross-reference-arcs') xr = '<a class="bp-dg-bookpage" href="' + _e(BIBLEPEDIA_URL + 'crossrefs/') + '">Explore every cross-reference, down to the verse</a> · ';
    if (d.kind === 'poster' && d.book) xr = '<a class="bp-dg-bookpage" href="' + _e(BIBLEPEDIA_URL + 'crossrefs/' + String(d.book).toLowerCase().replace(/[^a-z0-9]/g, '') + '/') + '">' + _e(d.book) + '\u2019s cross-references, drawn</a> · ';
  }
  if (!d.book || !(d.kind === 'poster' || /^zoom-/.test(d.id))) return xr;
  if (/\/biblepedia\/books\//.test(path)) return xr;
  var id = String(d.book).toLowerCase().replace(/[^a-z0-9]/g, '');
  return '<a class="bp-dg-bookpage" href="' + _e(BIBLEPEDIA_URL + 'books/' + id + '/') + '">' + _e(d.book) + ' on one page (infographic)</a> · ' + xr;
}

function _figureHtml(d, open, slug) {
  if (d.kind === 'shapes') d = _shapesFor(d, slug);
  var svg = d.kind === 'tree' ? _treeSvg(d, slug) : d.kind === 'lanes' ? _lanesSvg(d, slug) : d.kind === 'plan' ? _planSvg(d, slug)
          : d.kind === 'parallel' ? _parallelSvg(d, slug) : d.kind === 'wheel' ? _wheelSvg(d, slug) : d.kind === 'weeks' ? _weeksSvg(d, slug) : '';
  var body = d.kind === 'days' ? _daysHtml(d, slug) : d.kind === 'chain' ? _chainHtml(d, slug)
           : d.kind === 'cycle' ? '<div class="bp-diagram__scroll" tabindex="0">' + _cycleSvg(d) + '</div>' +
             '<div class="bp-diagram__scroll" tabindex="0">' + _judgeBarsSvg(d, slug) + '</div>' + _cycleLegend(d)
           : d.kind === 'acts' ? '<div class="bp-diagram__scroll" tabindex="0">' + _actsRingsSvg(d) + '</div>' +
             '<div class="bp-diagram__scroll" tabindex="0">' + _actsTimelineSvg(d, slug) + '</div>' + _actsLegend()
           : d.kind === 'compare' ? _compareHtml(d, slug)
           : d.kind === 'cards' ? _cardsHtml(d, slug)
           : d.kind === 'measures' ? _measuresHtml(d, slug)
           : d.kind === 'chiasm' ? _chiasmHtml(d, slug)
           : d.kind === 'arcs' ? _arcsHtml(d, slug)
           : d.kind === 'network' ? _netHtml(d, slug)
           : d.kind === 'poster' ? _posterHtml(d)
           : d.kind === 'shelf' ? '<div class="bp-diagram__scroll" tabindex="0">' + _shelfSvg(d, slug) + '</div>' + _shelfList(d, slug)
           : d.kind === 'zoom' ? '<div class="bp-diagram__scroll" tabindex="0">' + _zoomSvg(d) + '</div>' + _zoomList(d)
           : d.kind === 'shapes' ? '<div class="bp-diagram__scroll" tabindex="0">' + _shapesSvg(d, slug) + '</div>' + _shapesList(d, slug)
           : d.kind === 'barcode' ? '<div class="bp-diagram__scroll" tabindex="0">' + _barcodeSvg(d, slug) + '</div>' + _barcodeList(d)
           : d.kind === 'venn' ? '<div class="bp-diagram__scroll" tabindex="0">' + _vennSvg(d) + '</div>' + _vennList(d, slug)
           : d.kind === 'ages' ? '<div class="bp-diagram__scroll" tabindex="0">' + _agesSvg(d) + '</div>' + _agesPairs(d, slug)
           : d.kind === 'ring' ? '<div class="bp-diagram__scroll" tabindex="0">' + _ringSvg(d, slug) + '</div>' + (d.mark_note ? '<p class="bp-diagram__legend"><span class="bp-diagram__key"><i class="bp-dg-swatch is-ring-mark"></i>' + _e(d.mark_note) + '</span></p>' : '')
           : d.kind === 'money' ? '<div class="bp-diagram__scroll" tabindex="0">' + _moneySvg(d, slug) + '</div>' + _moneyLegend() + (d.ladder ? '<h4 class="bp-dg-subhead">' + _e(d.ladder_title) + '</h4>' + _moneyLadder(d, slug) : '')
           : d.kind === 'timeline' ? '<div class="bp-diagram__scroll" tabindex="0">' + _timelineSvg(d, slug) + '</div>' + _timelineLegend(d)
           : d.kind === 'shield' ? '<div class="bp-diagram__scroll" tabindex="0">' + _shieldSvg(d, slug) + '</div>' + _shieldList(d)
           : d.kind === 'ark' ? '<div class="bp-diagram__scroll" tabindex="0">' + _arkCompareSvg(d, slug) + '</div>' + _arkFacts(d) +
             '<div class="bp-diagram__scroll" tabindex="0">' + _arkInsideSvg() + '</div>' +
             '<div class="bp-diagram__scroll" tabindex="0">' + _arkYearSvg(d) + '</div>'
           : d.kind === 'life' ? '<div class="bp-diagram__scroll" tabindex="0">' + _lifeSvg(d) + '</div>' + _lifeLegend() + _lifeCards(d, slug)
           : svg ? '<div class="bp-diagram__scroll" tabindex="0">' + svg + '</div>' +
             (d.elevation ? '<div class="bp-diagram__scroll" tabindex="0">' + _elevationSvg(d) + '</div>' : '') : '';
  if (!body) return '';
  var refs = (d.refs || []).map(_refSpan).join('; ');
  var links = (d.links || []).map(function (l) {
    return '<a href="' + _e(SITE + l.href) + '">' + _e(l.label) + '</a>';
  }).concat((d.further || []).length ? ['Further reading: ' + d.further.map(function (a) {
    return '<a class="wiki-link" href="' + _e(_href(a[0])) + '">' + _e(a[1]) + '</a>';
  }).join(', ')] : []).join(' · ');
  return '<details class="bp-diagram bp-diagram--' + _e(d.kind) + '" id="diagram-' + _e(d.id) + '"' + (open ? ' open' : '') + '>' +
    '<summary><span class="bp-diagram__kicker">Diagram</span> ' + _e(d.title) + '</summary>' +
    (d.kind === 'days' ? '<p class="bp-diagram__caption">' + _e(d.caption) + '</p>' : '') +
    body +
    (d.kind === 'parallel' ? _parallelList(d) : '') +
    _wordsHtml(d) +
    _tableHtml(d.table, slug) +
    _viewsHtml(d.views) +
    (d.kind === 'lanes' ? _lanesLegend(d) : '') +
    (d.kind === 'plan' || d.kind === 'wheel' ? _planKey(d) + '<div class="bp-diagram__panel" aria-live="polite">' + _planPanel(null) + '</div>' : '') +
    (d.kind === 'wheel' && d.also ? '<p class="bp-diagram__caption">' + _e(d.also) + '</p>' : '') +
    (d.kind === 'weeks' ? _weeksNotes(d) : '') +
    (d.kind === 'days' ? '' : '<p class="bp-diagram__caption">' + _e(d.caption) + '</p>') +
    '<p class="bp-diagram__foot">' + _bookPageLink(d) + (refs ? 'Read: ' + refs + ' · ' : '') + (links ? links + ' · ' : '') +
      '<a href="' + _e(BIBLEPEDIA_URL + '?cat=diagrams') + '">All diagrams</a></p>' +
    '</details>';
}

// Draw the diagrams for one article into mount (an empty element after the intro).
export function renderDiagrams(mount, slug) {
  if (!mount || !slug) return Promise.resolve();
  return _loadIndex().then(function (ix) {
    var open = (ix.articles || {})[slug] || [];
    var folded = ((ix.members || {})[slug] || []).filter(function (id) { return open.indexOf(id) < 0; });
    var want = open.map(function (id) { return [id, true]; }).concat(folded.map(function (id) { return [id, false]; }));
    if (!want.length) return;
    return Promise.all(want.map(function (w) {
      return fetch(DIR + w[0] + '.json').then(function (r) { return r.ok ? r.json() : null; })
        .then(function (d) { return d ? [d, w[1]] : null; }).catch(function () { return null; });
    })).then(function (ds) {
      ds = ds.filter(Boolean);
      if (!ds.length) return;
      _mount(mount, ds, slug);
    });
  });
}

// The browse page's whole index: the catalog, the "Book by book" section name and the 66 book doors.
export function loadBrowse() {
  return _loadIndex();
}

// Draw one diagram, open, into mount (the browse page). Resolves false when it cannot be loaded.
// Draw the diagrams an answers page carries (index.json "answers"), all open.
export function renderAnswerDiagrams(mount, slug) {
  if (!mount || !slug) return Promise.resolve();
  return _loadIndex().then(function (ix) {
    var ids = (ix.answers || {})[slug] || [];
    return Promise.all(ids.map(function (id) {
      return fetch(DIR + id + '.json').then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
    })).then(function (ds) {
      ds = ds.filter(Boolean);
      if (ds.length) _mount(mount, ds.map(function (d) { return [d, true]; }), '');
    });
  });
}

export function renderDiagram(mount, id) {
  return fetch(DIR + encodeURIComponent(id) + '.json').then(function (r) { return r.ok ? r.json() : null; })
    .catch(function () { return null; })
    .then(function (d) {
      if (!d || !mount) return false;
      _mount(mount, [[d, true]], '');
      return true;
    });
}

// A drawing with links or buttons inside is a group, not one picture: role="img" hides its children from screen
// readers, so they could not reach the links (axe nested-interactive, UX review 2026-12-24 on /biblepedia/trinity/).
function _svgRoles(root) {
  root.querySelectorAll('svg.bp-dg[role="img"]').forEach(function (s) {
    if (s.querySelector('a, [tabindex], [role="button"], [data-ref]')) s.setAttribute('role', 'group');
  });
}

function _mount(mount, ds, slug) {
      mount.innerHTML = ds.map(function (x) { return _figureHtml(x[0], x[1], slug); }).join('');
      ds.forEach(function (x) {
        if (x[0].kind === 'plan' || x[0].kind === 'wheel') _wirePlan(mount.querySelector('#diagram-' + x[0].id), x[0]);
        if (x[0].kind === 'arcs') _wireArcs(mount.querySelector('#diagram-' + x[0].id), x[0]);
        if (x[0].kind === 'network') _wireNet(mount.querySelector('#diagram-' + x[0].id), x[0]);
      });
      wireRefLinks(mount);
      _svgRoles(mount);
      // a folded diagram opened later: bring the marked member into view inside its scroller
      mount.querySelectorAll('details.bp-diagram').forEach(function (det) {
        var show = function () {
          var c = det.querySelector('.is-current'), sc = det.querySelector('.bp-diagram__scroll');
          if (!c || !sc || !c.getBBox) return;
          try {
            var b = c.getBBox();
            sc.scrollLeft = Math.max(0, b.x + b.width / 2 - sc.clientWidth / 2);
          } catch (e) { /* not rendered yet */ }
        };
        if (det.open) setTimeout(show, 0);
        det.addEventListener('toggle', function () { if (det.open) show(); });
      });
}

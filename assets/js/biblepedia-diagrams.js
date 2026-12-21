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
   Luke side by side (kind 'parallel'), and Passion week as a four-Gospel harmony by day ('days').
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
  var W = Math.ceil(pad * 2 + bw + maxX * ux), H = Math.ceil(pad * 2 + bh + maxY * uy);
  var out = [];

  d.families.forEach(function (f) {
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
    var title = n.label + (subs.length ? ' (' + subs.join(' ') + ')' : '') + ' — ' + n.ref;
    out.push(_link(n.a, inner, title, 'bp-dg-node' + (cur ? ' is-current' : '') + (n.a ? '' : ' is-plain')));
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--tree" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="img" aria-label="' + _e(d.title) + '">' + out.join('') + '</svg>';
}

// ── Lanes ───────────────────────────────────────────────────────────────────────────────────
// Years run down the page (BC, so larger numbers are higher). Kings sit in two columns of bars per
// kingdom so that co-regencies and rivals can overlap; labels are pushed down past their
// neighbours and joined to their bar by a short leader when they had to move.
function _lanesSvg(d, slug) {
  var K = 2.5, TOP = 46, AX = 132, LW = 214, PW = 196;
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
  for (var yr = Math.ceil(d.to / 50) * 50; yr <= d.from; yr += 50) {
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
      var who = b.lane === 'prophets' ? 'prophet' : b.lane === 'united' ? 'king of all Israel' : 'king of ' + (b.lane === 'judah' ? 'Judah' : 'Israel');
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
  var S = 7, M = 26, TOPM = 36;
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
  out.push('<text class="bp-dg-compass" x="' + M + '" y="18">N ↑</text>');
  out.push('<text class="bp-dg-compass" x="' + (W - M) + '" y="18" text-anchor="end">East: the gate →</text>');
  if (ins) {                                       // lines from the region on the plan to its enlargement
    var f0 = frames[0], f1 = frames[1];
    out.push('<path class="bp-dg-zoom" d="M' + f0.X(ins.x) + ' ' + f0.Y(ins.y + ins.h) + 'L' + f1.X(ins.x) + ' ' + f1.Y(ins.y) +
      'M' + f0.X(ins.x + ins.w) + ' ' + f0.Y(ins.y + ins.h) + 'L' + f1.X(ins.x + ins.w) + ' ' + f1.Y(ins.y) + '"/>');
    out.push('<text class="bp-dg-compass" x="' + f1.X(ins.x) + '" y="' + (f1.Y(ins.y) - 8) + '">' + _e(ins.label || '') + '</text>');
  }
  var paint = ['court', 'room', 'gate', 'rect', 'circle', 'lamp', 'veil'];
  frames.forEach(function (F) {
    var ks = F.keys.filter(function (k) { return by[k]; }).sort(function (a, b) {
      return paint.indexOf(by[a].shape) - paint.indexOf(by[b].shape);
    });
    ks.forEach(function (k) {
      var x = by[k], g = '', X = F.X, Y = F.Y, s = F.s;
      if (x.shape === 'court') {
        var gate = by.gate;
        g = '<path d="M' + X(x.x + x.w) + ' ' + Y(gate ? gate.y : 0) + 'V' + Y(x.y) + 'H' + X(x.x) + 'V' + Y(x.y + x.h) + 'H' + X(x.x + x.w) +
            'V' + Y(gate ? gate.y + gate.h : x.h) + '"/>' +
            '<rect class="bp-dg-hit" x="' + X(x.x) + '" y="' + Y(x.y) + '" width="' + (x.w * s) + '" height="' + (4 * s) + '"/>' +
            '<text class="bp-dg-room-label is-start" x="' + (X(x.x) + 8) + '" y="' + (Y(x.y) + 18) + '">' + _e(x.label) + '</text>';
      } else if (x.shape === 'circle') {
        g = '<circle cx="' + X(x.x) + '" cy="' + Y(x.y) + '" r="' + x.r * s + '"/>';
      } else if (x.shape === 'lamp') {
        var cx = X(x.x), cy = Y(x.y), r = x.r * s;
        g = '<path d="M' + cx + ' ' + (cy - r) + 'V' + (cy + r) +
            'M' + (cx - r) + ' ' + (cy - r) + 'Q' + (cx - r) + ' ' + (cy + r * 0.3) + ' ' + cx + ' ' + (cy + r * 0.3) + 'Q' + (cx + r) + ' ' + (cy + r * 0.3) + ' ' + (cx + r) + ' ' + (cy - r) +
            'M' + (cx - r * 0.5) + ' ' + (cy - r) + 'Q' + (cx - r * 0.5) + ' ' + (cy - r * 0.1) + ' ' + cx + ' ' + (cy - r * 0.1) + 'Q' + (cx + r * 0.5) + ' ' + (cy - r * 0.1) + ' ' + (cx + r * 0.5) + ' ' + (cy - r) +
            'M' + (cx - r * 0.5) + ' ' + (cy + r) + 'H' + (cx + r * 0.5) + '"/>' +
            '<circle class="bp-dg-hit" cx="' + cx + '" cy="' + cy + '" r="' + (r + 4) + '"/>';
      } else if (x.shape === 'veil') {
        g = '<line x1="' + X(x.x) + '" x2="' + X(x.x) + '" y1="' + Y(x.y) + '" y2="' + Y(x.y + x.h) + '"/>' +
            '<rect class="bp-dg-hit" x="' + (X(x.x) - 6) + '" y="' + Y(x.y) + '" width="12" height="' + (x.h * s) + '"/>';
      } else {
        g = '<rect x="' + X(x.x) + '" y="' + Y(x.y) + '" width="' + Math.max(x.w * s, 3) + '" height="' + (x.h * s) + '"/>';
      }
      // names: on the whole plan only for parts not drawn again in the enlargement
      var named = x.label_at && (F.big || !ins || ins.keys.indexOf(k) < 0);
      if (named) {
        var n = num[k] ? num[k] + ' ' : '';
        g += '<text class="bp-dg-part-label" x="' + X(x.label_at[0]) + '" y="' + Y(x.label_at[1]) + '" text-anchor="' + x.label_at[2] + '">' + _e(n + x.label) + '</text>';
      }
      var cur = x.a && x.a === slug;
      out.push('<g class="bp-dg-spot is-' + x.shape + (cur ? ' is-current' : '') + '" data-k="' + _e(k) + '" tabindex="' + (F.big || !ins || ins.keys.indexOf(k) < 0 ? 0 : -1) +
        '" role="button" aria-label="' + _e(x.label) + '"><title>' + _e(x.label) + '</title>' + g + '</g>');
    });
  });
  return '<svg xmlns="' + SVGNS + '" class="bp-dg bp-dg--plan" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H +
    '" role="group" aria-label="' + _e(d.title) + '">' + out.join('') + '</svg>';
}

function _planKey(d) {
  var by = {};
  d.shapes.forEach(function (s) { by[s.k] = s; });
  var ks = (d.order || []).concat(['court']).filter(function (k) { return by[k]; });
  return '<ol class="bp-diagram__parts">' + ks.map(function (k) {
    return '<li' + (k === 'court' ? ' class="is-unnumbered"' : '') + '><button type="button" data-k="' + _e(k) + '">' + _e(by[k].label) + '</button></li>';
  }).join('') + '</ol>';
}

function _planPanel(s) {
  if (!s) return '<p class="bp-diagram__hint">Choose a part of the plan, or a name in the list, to read about it.</p>';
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

// Explanations under a diagram: [{title, text, refs}], e.g. views of a disputed point.
function _viewsHtml(views) {
  if (!views || !views.length) return '';
  return '<div class="bp-diagram__views">' + views.map(function (v) {
    return '<div class="bp-diagram__view"><h4>' + _e(v.title) + '</h4><p>' + _e(v.text) + '</p></div>';
  }).join('') + '</div>';
}

// ── Figure ──────────────────────────────────────────────────────────────────────────────────
function _figureHtml(d, open, slug) {
  var svg = d.kind === 'tree' ? _treeSvg(d, slug) : d.kind === 'lanes' ? _lanesSvg(d, slug) : d.kind === 'plan' ? _planSvg(d, slug)
          : d.kind === 'parallel' ? _parallelSvg(d, slug) : '';
  var body = d.kind === 'days' ? _daysHtml(d, slug) : svg ? '<div class="bp-diagram__scroll" tabindex="0">' + svg + '</div>' : '';
  if (!body) return '';
  var refs = (d.refs || []).map(_refSpan).join('; ');
  var links = (d.links || []).map(function (l) {
    return '<a href="' + _e(SITE + l.href) + '">' + _e(l.label) + '</a>';
  }).join(' · ');
  return '<details class="bp-diagram bp-diagram--' + _e(d.kind) + '" id="diagram-' + _e(d.id) + '"' + (open ? ' open' : '') + '>' +
    '<summary><span class="bp-diagram__kicker">Diagram</span> ' + _e(d.title) + '</summary>' +
    (d.kind === 'days' ? '<p class="bp-diagram__caption">' + _e(d.caption) + '</p>' : '') +
    body +
    (d.kind === 'parallel' ? _parallelList(d) : '') +
    _tableHtml(d.table, slug) +
    _viewsHtml(d.views) +
    (d.kind === 'lanes' ? _lanesLegend(d) : '') +
    (d.kind === 'plan' ? _planKey(d) + '<div class="bp-diagram__panel" aria-live="polite">' + _planPanel(null) + '</div>' : '') +
    (d.kind === 'days' ? '' : '<p class="bp-diagram__caption">' + _e(d.caption) + '</p>') +
    (refs || links ? '<p class="bp-diagram__foot">' + (refs ? 'Read: ' + refs : '') + (refs && links ? ' · ' : '') + links + '</p>' : '') +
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
      mount.innerHTML = ds.map(function (x) { return _figureHtml(x[0], x[1], slug); }).join('');
      ds.forEach(function (x) {
        if (x[0].kind === 'plan') _wirePlan(mount.querySelector('#diagram-' + x[0].id), x[0]);
      });
      wireRefLinks(mount);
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
    });
  });
}

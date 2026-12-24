// crossref-explorer.js — the cross-reference explorer on /biblepedia/crossrefs/<book>/.
//
// INTENT: one book's cross-references drawn as lines from the book (top) to the rest of the Bible (bottom). A reader
//   zooms book → chapter → verse along the top, narrows the bottom to one book (two-book view) and then to one of its
//   chapters, sets how strong a link must be (readers' votes), and taps a line to read both verses side by side.
// Speed (David 2026-12-23, "it is quite laggy"): the lines are drawn on a canvas, once a view, in a few batched
//   strokes; the hover highlight is a second, small canvas. Finding the line under the pointer is arithmetic, not
//   hit-testing: every line runs top to bottom with y linear in t, so its x at the pointer's height is
//   x1 + (x2 - x1) * s(t), s = t²(3 - 2t). No SVG with thousands of paths, no per-line DOM.
// CHANGE? The page: src/pages/biblepedia/crossrefs/[book]/index.astro (it holds the axis JSON in #xr-axis and the
//   written-out strongest links for print and no-script). Data: data/crossrefs/<book>.json via loadCrossRefs.
//   Look: assets/css/crossrefs.css (the shelf colours --sh-* are read from .xr at draw time).
// VERIFY: /biblepedia/crossrefs/isaiah/?ch=53&v=5 — Isaiah 53 along the top, verse 5's links bright, 1 Peter 2:24 among
//   them in the list with both verses written out; tap a line and the card shows both verses; the strength slider
//   changes the count in the status line; ?with=romans draws Romans by chapter along the bottom.
// Both sides, and kinds (David 2026-12-23: "both sides of the cross reference available, and ... what type of reference?
//   a prophecy? a fulfillment? a type? a direct callout?"): OpenBible stores three in four links on one side only, so
//   data/crossrefs-ways/<book>.json (scripts/crossrefs/build-ways.py) adds the links other books hold into this one, and
//   the kind of a link from the site's own AI-assisted study notes (OT quotations, echoes, parallels). ?kind=f shows one
//   kind; a kinded pair OpenBible lacks is a link of its own with no votes.
// Both ends named (David 2026-12-23: "when i use the cross reference diagram, i still dont see both verses being
//   connected"): a chosen verse's bright lines carry a label where they land (nameEnds); the line under the pointer or
//   tapped gets a dot and a name at both ends (markLine); a chapter chosen on the bottom book draws its verses, as the
//   top does, and a verse tapped there (?bv=) lights its links back to the top. VERIFY: ?ch=53&v=5 names 1 Pet 2:24
//   at the bottom; ?ch=53&v=5&with=1peter&bch=2 joins top verse 5 to bottom verse 24.
import { loadCrossRefs, loadBook, loadEchoes, loadParallels, CROSSREFS_ROOT } from './core.js';
import { wireRefLinks } from './wire.js';

var STEPS = [0, 1, 2, 3, 5, 8, 12, 20, 30, 50, 80, 120, 200, 400];
var AUTO_MAX = 900;           // the default strength is the lowest that draws at most this many lines
var AUTO_BOOKS = 6;
var REF = /^(.+?) (\d+):(\d+)(?:-(\d+))?$/;
var KINDS = ['law', 'history', 'wisdom', 'major', 'minor', 'gospel', 'paul', 'general', 'prophecy'];
// Kinds of link, in the order they are named: code, the menu's word, the chip's word
var LK = [['q', 'Quotations', 'Quotation'], ['w', 'Same words (five or more in a row)', 'Same words'], ['f', 'Prophecy and fulfilment', 'Prophecy and fulfilment'],
  ['t', 'Types (a person, event or rite that points ahead)', 'Type'], ['a', 'Allusions', 'Allusion'], ['h', 'Shared themes', 'Shared theme'],
  ['p', 'Parallel accounts', 'Parallel account']];
var LKN = {}; LK.forEach(function (k) { LKN[k[0]] = k[2]; });
var WAYS_ROOT = CROSSREFS_ROOT.replace(/crossrefs\/?$/, 'crossrefs-ways');
// How plainly the two texts show each link (scripts/crossrefs/build-strength.py, plan docs/plans/crossref-strength.md):
// 2 strong, 1 clear, absent the rest. A link the BSB holds and OpenBible lacks comes in here as a link of its own.
var STRENGTH_ROOT = CROSSREFS_ROOT.replace(/crossrefs\/?$/, 'crossrefs-strength');
var SHOW = [['', 'the clearer links'], ['strong', 'the strongest only'], ['all', 'every link']];
var START = /^(.+?) (\d+):(\d+)/;

function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
var NF = new Intl.NumberFormat('en');
function num(n) { return NF.format(n); }

export function mountExplorer(root) {
  var axisEl = document.getElementById('xr-axis');
  if (!root || !axisEl) return;
  var AX = JSON.parse(axisEl.textContent);
  var byName = {}, byId = {}, TOTAL = 0;
  AX.forEach(function (b, i) {
    byName[b.n] = i; byId[b.id] = i;
    b.at = TOTAL; b.cs = [0];
    b.ch.forEach(function (n) { b.cs.push(b.cs[b.cs.length - 1] + n); });
    b.v = b.cs[b.cs.length - 1];
    TOTAL += b.v;
  });

  // One Testament at the bottom (David 2026-12-24: "selections for comparing the source to just the old and new
  //   testaments"): ?with=ot or ?with=nt draws only its books along the bottom, across the whole width.
  //   VERIFY: /biblepedia/crossrefs/isaiah/?with=nt — Matthew to Revelation along the bottom, Isaiah 53:5 to 1 Peter 2:24.
  var NT0 = byId.matthew, NTAT = AX[NT0].at, TNAME = { ot: 'the Old Testament', nt: 'the New Testament' };
  function range0() { return S.t === 'nt' ? NTAT : 0; }
  function rangeN() { return S.t === 'ot' ? NTAT : S.t === 'nt' ? TOTAL - NTAT : TOTAL; }
  function inRange(bi) { return !S.t || (S.t === 'ot' ? bi < NT0 : bi >= NT0); }
  var q = new URLSearchParams(location.search);
  var A = byId[root.getAttribute('data-book')];
  var S = {
    ch: +q.get('ch') || (AX[A].ch.length === 1 ? 1 : 0),
    v: +q.get('v') || 0,
    b: q.get('with') && byId[q.get('with')] !== undefined ? byId[q.get('with')] : -1,
    bch: +q.get('bch') || 0,
    t: /^(ot|nt)$/.test(q.get('with') || '') ? q.get('with') : '',   // the bottom is one Testament (with no book chosen)
    bv: +q.get('bv') || 0,      // a verse of the bottom book's chapter: its links bright
    kind: /^[qwftahp*]$/.test(q.get('kind') || '') ? q.get('kind') : '',   // '' every link, '*' any marked kind
    links: /^(strong|all)$/.test(q.get('links') || '') ? q.get('links') : '',  // '' strong and clear, 'strong', 'all'
    step: -1                    // -1: automatic
  };
  if (q.get('min') && STEPS.indexOf(+q.get('min')) >= 0) S.step = STEPS.indexOf(+q.get('min'));
  if (!S.ch) S.v = 0;
  if (S.b < 0) S.bch = 0;
  if (S.b >= 0 && !S.bch && AX[S.b].ch.length === 1) S.bch = 1;
  if (!S.bch) S.bv = 0;
  // A bottom book of one chapter is drawn by its verses at once
  function bookB(bi) { S.t = ''; S.b = bi; S.bch = bi >= 0 && AX[bi].ch.length === 1 ? 1 : 0; S.bv = 0; }

  // ── Markup ──
  var bookOpts = AX.map(function (b, i) { return '<option value="' + i + '">' + esc(b.n) + '</option>'; }).join('');
  root.innerHTML =
    '<div class="xr-controls">' +
      '<label>From <select class="xr-a">' + bookOpts + '</select></label>' +
      '<label><span class="xr-sr">Chapter</span><select class="xr-ch"></select></label>' +
      '<label><span class="xr-sr">Verse</span><select class="xr-v"></select></label>' +
      '<label>to <select class="xr-b"><option value="-1">the whole Bible</option><option value="ot">the Old Testament</option><option value="nt">the New Testament</option>' + bookOpts + '</select></label>' +
      '<label class="xr-bch-wrap"><span class="xr-sr">Its chapter</span><select class="xr-bch"></select></label>' +
      '<button type="button" class="xr-swap">Swap the two</button>' +
      '<label>Show <select class="xr-links-sel">' + SHOW.map(function (o) { return '<option value="' + o[0] + '">' + o[1] + '</option>'; }).join('') + '</select></label>' +
      '<label>Kind <select class="xr-kind-sel"><option value="">Every kind</option><option value="*">Any marked kind</option>' +
        LK.map(function (k) { return '<option value="' + k[0] + '">' + k[1] + '</option>'; }).join('') + '</select></label>' +
      '<label class="xr-strength">Strength <input type="range" class="xr-step" min="0" max="' + (STEPS.length - 1) + '" step="1"></label>' +
    '</div>' +
    '<nav class="xr-crumbs" aria-label="Where you are"></nav>' +
    '<p class="xr-status" aria-live="polite"></p>' +
    '<div class="xr-stage"><canvas class="xr-base" role="img"></canvas><canvas class="xr-over" aria-hidden="true"></canvas>' +
      '<div class="xr-card" hidden></div><div class="xr-tip" hidden></div></div>' +
    '<p class="xr-help">Tap a chapter along the top to zoom in, then a verse to see its links, each named where it lands. Tap a book along the bottom to draw it alone, then a chapter of it to draw its verses, so verse joins verse. Tap a line to mark both ends and read both verses. Below the drawing each verse is written once, its links after it as references: hover one to read it, tap it to open it. Show starts with the clearer links, those whose two texts plainly share a quotation, an event, a name or distinctive words (<a href=\u0022/biblepedia/crossrefs/#strength\u0022>how this is judged</a>); choose every link to see them all. Kind picks quotations, prophecies and their fulfilment, types and more, as the site\u2019s study notes mark them <span class="src-badge src-badge--ai">AI-assisted</span>.</p>' +
    '<div class="xr-list"></div>';
  var $ = function (s) { return root.querySelector(s); };
  var selA = $('.xr-a'), selCh = $('.xr-ch'), selV = $('.xr-v'), selB = $('.xr-b'), selBch = $('.xr-bch'), swap = $('.xr-swap'),
    range = $('.xr-step'), selKind = $('.xr-kind-sel'), selLinks = $('.xr-links-sel'), crumbs = $('.xr-crumbs'), status = $('.xr-status'), stage = $('.xr-stage'),
    cBase = $('.xr-base'), cOver = $('.xr-over'), card = $('.xr-card'), tip = $('.xr-tip'), listEl = $('.xr-list');
  selA.value = String(A);

  // ── Data ──
  var parsed = {};            // book index → its links, both sides, [{ac, av, bi, bc, bv, bv2, votes, k}]
  function waysOf(bi) {
    return fetch(WAYS_ROOT + '/' + AX[bi].id + '.json').then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; });
  }
  function strengthOf(bi) {
    return fetch(STRENGTH_ROOT + '/' + AX[bi].id + '.json').then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; });
  }
  function linksOf(bi) {
    if (parsed[bi]) return parsed[bi];
    parsed[bi] = Promise.all([loadCrossRefs(AX[bi].id), waysOf(bi), strengthOf(bi)]).then(function (r) {
      var out = [], at = {};
      var each = function (data, fn) {
        Object.keys(data || {}).forEach(function (ch) { Object.keys(data[ch]).forEach(function (v) { data[ch][v].forEach(function (x) { fn(+ch, +v, x); }); }); });
      };
      var add = function (ch, v, x, kind, tier) {
        var m = REF.exec(x[0]) || START.exec(x[0]);
        if (!m) return;
        var ti = byName[m[1]];
        if (ti === undefined) return;
        var key = ch + ':' + v + '|' + ti + ':' + m[2] + ':' + m[3], l = at[key];
        if (tier) {
          if (l) l.t = tier;
          else { l = at[key] = { ac: ch, av: v, bi: ti, bc: +m[2], bv: +m[3], bv2: +(m[4] || m[3]), votes: 0, k: '', t: tier, bsb: 1 }; out.push(l); }
          return;
        }
        if (kind) {
          if (l) l.k = kind;
          else { l = at[key] = { ac: ch, av: v, bi: ti, bc: +m[2], bv: +m[3], bv2: +(m[4] || m[3]), votes: 0, k: kind, t: 0 }; out.push(l); }
          return;
        }
        if (l) { if ((+x[1] || 0) > l.votes) l.votes = +x[1] || 0; return; }
        at[key] = l = { ac: ch, av: v, bi: ti, bc: +m[2], bv: +m[3], bv2: +(m[4] || m[3]), votes: +x[1] || 0, k: '', t: 0 };
        out.push(l);
      };
      each(r[0], function (ch, v, x) { add(ch, v, x); });
      each(r[1].in, function (ch, v, x) { add(ch, v, x); });
      each(r[1].kinds, function (ch, v, x) { add(ch, v, [x[0]], x[1]); });
      each(r[2], function (ch, v, x) { add(ch, v, [x[0]], '', x[1]); });
      parsed[bi] = Promise.resolve(out);
      return out;
    });
    return parsed[bi];
  }
  var pairCache = {};         // the two-book view: links both ways, A's side on top
  function linksFor() {     // A's links already hold both sides (its own file and the links in)
    if (S.b < 0) return linksOf(A);
    if (pairCache[S.b]) return Promise.resolve(pairCache[S.b]);
    return linksOf(A).then(function (r) {
      pairCache[S.b] = r.filter(function (l) { return l.bi === S.b; });
      return pairCache[S.b];
    });
  }
  function kindWords(l) { return (l.k || '').split('').map(function (c) { return LKN[c]; }).filter(Boolean); }
  function chips(l) {
    return kindWords(l).map(function (w) { return '<span class="xr-kind">' + esc(w) + '</span>'; }).join(' ');
  }
  function votesWords(l) {
    return l.votes ? num(l.votes) + ' readers\u2019 vote' + (l.votes === 1 ? '' : 's') : l.bsb ? 'in the BSB\u2019s own references, not in OpenBible\u2019s list' : (l.k ? 'marked in the study notes, not in OpenBible\u2019s list' : 'no votes yet');
  }
  function tierWords(l) {
    return l.t === 2 ? '<span class="xr-tier is-2">Strong link</span>' : l.t === 1 ? '<span class="xr-tier">Clear link</span>' : '';
  }
  // The study notes on a kinded pair: the echoes and parallels files of both books, matched by start verse
  function notesFor(l) {
    if (!l.k) return Promise.resolve([]);
    var mine = function (data, ch, v, bi, bc, bv) {
      var out = [];
      Object.keys((data && data[ch]) || {}).forEach(function (vv) {
        var items = data[ch][vv], end;
        items.forEach(function (it) {
          end = +(it.end || vv);
          if (!(+vv === v || (+vv <= v && v <= end))) return;
          (it.target ? [it.target] : (it.refs || []).map(function (r) { return r.passage; })).forEach(function (t) {
            var m = START.exec(t || '');
            if (m && byName[m[1]] === bi && +m[2] === bc && +m[3] === bv) out.push(String(it.note || it.label || '').replace(/<[^>]+>/g, ''));
          });
        });
      });
      return out;
    };
    return Promise.all([loadEchoes(AX[A].id), loadEchoes(AX[l.bi].id), loadParallels(AX[A].id), loadParallels(AX[l.bi].id)].map(function (p) {
      return p.catch(function () { return null; });
    })).then(function (r) {
      var out = mine(r[0], l.ac, l.av, l.bi, l.bc, l.bv).concat(mine(r[1], l.bc, l.bv, A, l.ac, l.av),
        mine(r[2], l.ac, l.av, l.bi, l.bc, l.bv), mine(r[3], l.bc, l.bv, A, l.ac, l.av));
      return out.filter(function (n, i) { return n && out.indexOf(n) === i; });
    });
  }

  var texts = {}, textWait = {};
  function loadText(bi) {
    if (texts[bi]) return Promise.resolve(texts[bi]);
    if (!textWait[bi]) textWait[bi] = loadBook('BSB', AX[bi].id).then(function (c) { texts[bi] = c || {}; return texts[bi]; })
      .catch(function () { texts[bi] = {}; return texts[bi]; });
    return textWait[bi];
  }
  function textOf(bi, ch, v, v2) {
    var c = texts[bi] && texts[bi][ch];
    if (!c) return null;
    var out = [];
    for (var i = v; i <= Math.min(v2 || v, v + 2); i++) if (c[i]) out.push(String(c[i]).replace(/<[^>]+>/g, ''));
    return out.length ? out.join(' ') + ((v2 || v) > v + 2 ? ' …' : '') : null;
  }
  function refOf(bi, ch, v, v2) { return AX[bi].n + ' ' + ch + ':' + v + (v2 && v2 !== v ? '-' + v2 : ''); }

  // ── View ──
  var all = [], view = [], drawn = [], hi = [], X1, X2, HX1, HX2, maxVotes = 1;
  var W = 0, H = 0, dpr = 1, PAD = 10, TY0 = 26, TY1 = 42, YT = 44, YB = 0, BY0 = 0, BY1 = 0;
  var colors = {};

  function readColors() {
    var cs = getComputedStyle(root);
    KINDS.forEach(function (k) { colors[k] = cs.getPropertyValue('--sh-' + k).trim() || '#777'; });
    colors.text = cs.getPropertyValue('--color-text').trim() || '#222';
    colors.muted = cs.getPropertyValue('--color-muted').trim() || '#777';
    colors.band = cs.getPropertyValue('--xr-band').trim() || '#ddd';
    colors.band2 = cs.getPropertyValue('--xr-band2').trim() || '#ccc';
    colors.hi = cs.getPropertyValue('--xr-hi').trim() || '#b7791f';
    colors.surface = getComputedStyle(stage).backgroundColor || '#fff';
    colors.font = getComputedStyle(document.body).fontFamily || 'sans-serif';
  }

  function filterView() {
    view = all.filter(function (l) {
      return (!S.ch || l.ac === S.ch) && (S.b >= 0 || inRange(l.bi)) && (!S.bch || l.bc === S.bch) && (!S.kind || (l.k && (S.kind === '*' || l.k.indexOf(S.kind) >= 0))) &&
        (S.links === 'all' || l.t >= (S.links === 'strong' ? 2 : 1));
    });
    var auto = 0;
    if (S.step < 0) {
      var sorted = view.map(function (l) { return l.votes; }).sort(function (a, b) { return b - a; });
      for (auto = 0; auto < STEPS.length - 1; auto++) {
        // the count with at least STEPS[auto] votes
        var lo = 0, hiI = sorted.length;
        while (lo < hiI) { var mid = (lo + hiI) >> 1; if (sorted[mid] >= STEPS[auto]) lo = mid + 1; else hiI = mid; }
        if (lo <= AUTO_MAX) break;
      }
    }
    var step = S.step < 0 ? auto : S.step, min = STEPS[step];
    range.value = String(step);
    drawn = view.filter(function (l) { return l.votes >= min; }).sort(function (a, b) { return a.votes - b.votes; });
    hi = S.v || S.bv ? view.filter(function (l) {
      return (!S.v || l.av === S.v) && (!S.bv || (l.bv <= S.bv && S.bv <= (l.bv2 || l.bv)));
    }).sort(function (a, b) { return a.votes - b.votes; }) : [];
    maxVotes = 1;
    drawn.forEach(function (l) { if (l.votes > maxVotes) maxVotes = l.votes; });
    hi.forEach(function (l) { if (l.votes > maxVotes) maxVotes = l.votes; });
    return min;
  }

  function xTop(l) {
    var b = AX[A];
    if (S.ch) return PAD + (l.av - 0.5) / b.ch[S.ch - 1] * (W - 2 * PAD);
    return PAD + (b.cs[l.ac - 1] + l.av - 0.5) / b.v * (W - 2 * PAD);
  }
  function xBot(l) {
    var b = AX[l.bi];
    if (S.b < 0) return PAD + (b.at - range0() + b.cs[l.bc - 1] + l.bv - 0.5) / rangeN() * (W - 2 * PAD);
    if (S.bch) return PAD + (l.bv - 0.5) / b.ch[S.bch - 1] * (W - 2 * PAD);
    return PAD + (b.cs[l.bc - 1] + l.bv - 0.5) / b.v * (W - 2 * PAD);
  }
  // Where a line lands, in words short enough to sit on the drawing
  function endTop(l) { return S.ch ? (AX[A].ch.length === 1 ? 'v' + l.av : l.ac + ':' + l.av) : AX[A].s + ' ' + l.ac + ':' + l.av; }
  function endBot(l) {
    var v = l.bv + (l.bv2 && l.bv2 !== l.bv ? '-' + l.bv2 : '');
    return S.b < 0 ? AX[l.bi].s + ' ' + l.bc + ':' + v : AX[l.bi].ch.length === 1 ? 'v' + v : l.bc + ':' + v;
  }
  function units(top) {      // [{x0, x1, label, n}] along the top or bottom band
    var span = W - 2 * PAD, out = [];
    if (top) {
      var b = AX[A];
      if (S.ch) { var n = b.ch[S.ch - 1]; for (var v = 1; v <= n; v++) out.push({ x0: PAD + (v - 1) / n * span, x1: PAD + v / n * span, label: String(v), n: v }); }
      else b.ch.forEach(function (c, i) { out.push({ x0: PAD + b.cs[i] / b.v * span, x1: PAD + b.cs[i + 1] / b.v * span, label: String(i + 1), n: i + 1 }); });
    } else if (S.b < 0) {
      var r0 = range0(), rn = rangeN();
      AX.forEach(function (b, i) { if (inRange(i)) out.push({ x0: PAD + (b.at - r0) / rn * span, x1: PAD + (b.at - r0 + b.v) / rn * span, label: b.s, n: i, k: b.k }); });
    } else if (S.bch) {
      var m = AX[S.b].ch[S.bch - 1];
      for (var w = 1; w <= m; w++) out.push({ x0: PAD + (w - 1) / m * span, x1: PAD + w / m * span, label: String(w), n: w });
    } else {
      var bb = AX[S.b];
      bb.ch.forEach(function (c, i) { out.push({ x0: PAD + bb.cs[i] / bb.v * span, x1: PAD + bb.cs[i + 1] / bb.v * span, label: String(i + 1), n: i + 1 }); });
    }
    return out;
  }

  function size() {
    W = stage.clientWidth; H = stage.clientHeight; dpr = window.devicePixelRatio || 1;
    YB = H - 46; BY0 = H - 44; BY1 = H - 30;
    [cBase, cOver].forEach(function (c) { c.width = Math.round(W * dpr); c.height = Math.round(H * dpr); c.style.width = W + 'px'; c.style.height = H + 'px'; });
  }
  function curve(ctx, a, b) {
    var y1 = YT + (YB - YT) / 3, y2 = YT + 2 * (YB - YT) / 3;
    ctx.moveTo(a, YT); ctx.bezierCurveTo(a, y1, b, y2, b, YB);
  }
  function alphaOf(v) { return 0.12 + 0.6 * Math.log(1 + v) / Math.log(1 + maxVotes); }
  function kindOf(l) { return AX[l.bi].k; }

  function draw() {
    if (!W) return;
    var ctx = cBase.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);
    // lines, batched by colour and five strengths
    X1 = new Float32Array(drawn.length); X2 = new Float32Array(drawn.length);
    var batches = {}, fade = S.v ? 0.3 : 1;
    drawn.forEach(function (l, i) {
      X1[i] = xTop(l); X2[i] = xBot(l);
      var key = kindOf(l) + '|' + Math.max(l.t === 2 ? 3 : l.t ? 1 : 0, Math.min(4, Math.floor(alphaOf(l.votes) / 0.73 * 5)));
      (batches[key] || (batches[key] = [])).push(i);
    });
    ctx.lineWidth = 1;
    Object.keys(batches).forEach(function (key) {
      var p = key.split('|');
      ctx.strokeStyle = colors[p[0]] || colors.muted;
      ctx.globalAlpha = (0.12 + (+p[1] + 0.5) / 5 * 0.6) * fade;
      ctx.beginPath();
      batches[key].forEach(function (i) { curve(ctx, X1[i], X2[i]); });
      ctx.stroke();
    });
    // the chosen verse's links, bright
    HX1 = new Float32Array(hi.length); HX2 = new Float32Array(hi.length);
    if (hi.length) {
      ctx.strokeStyle = colors.hi;
      hi.forEach(function (l, i) {
        HX1[i] = xTop(l); HX2[i] = xBot(l);
        ctx.globalAlpha = 0.35 + 0.65 * Math.log(1 + l.votes) / Math.log(1 + maxVotes);
        ctx.lineWidth = 1 + 1.6 * Math.log(1 + l.votes) / Math.log(1 + maxVotes);
        ctx.beginPath(); curve(ctx, HX1[i], HX2[i]); ctx.stroke();
      });
      ctx.lineWidth = 1;
    }
    ctx.globalAlpha = 1;
    drawBand(ctx, true); drawBand(ctx, false);
    nameEnds(ctx);
    cBase.setAttribute('aria-label', status.textContent + ' The lists below give the links in words.');
    clearOver();
  }
  function drawBand(ctx, top) {
    var us = units(top), y0 = top ? TY0 : BY0, y1 = top ? TY1 : BY1;
    ctx.font = '11px ' + colors.font; ctx.textAlign = 'center'; ctx.textBaseline = top ? 'alphabetic' : 'top';
    var avg = (W - 2 * PAD) / us.length, every = avg < 7 ? 10 : avg < 16 ? 5 : avg < 22 ? 2 : 1;   // numbered units: label every n-th
    us.forEach(function (u, i) {
      ctx.fillStyle = u.k ? colors[u.k] : (i % 2 ? colors.band2 : colors.band);
      if ((top && S.ch && u.n === S.v) || (!top && S.bch && u.n === S.bv)) ctx.fillStyle = colors.hi;
      ctx.fillRect(u.x0, y0, Math.max(0.6, u.x1 - u.x0 - (u.x1 - u.x0 > 3 ? 0.5 : 0)), y1 - y0);
      var w = u.x1 - u.x0;
      ctx.fillStyle = colors.muted;
      if (u.k) { if (ctx.measureText(u.label).width + 4 <= w) ctx.fillText(u.label, (u.x0 + u.x1) / 2, y1 + 4); }
      else if (u.n === 1 || u.n % every === 0) ctx.fillText(u.label, (u.x0 + u.x1) / 2, top ? y0 - 4 : y1 + 4);
    });
    if (!top && S.b < 0) {
      var nt = NTAT / TOTAL * (W - 2 * PAD) + PAD;
      ctx.fillStyle = colors.muted; ctx.font = '600 11px ' + colors.font;
      if (S.t) ctx.fillText(S.t === 'ot' ? 'Old Testament' : 'New Testament', W / 2, y1 + 17);
      else { ctx.fillText('Old Testament', (PAD + nt) / 2, y1 + 17); ctx.fillText('New Testament', (nt + W - PAD) / 2, y1 + 17); }
    }
  }
  // ── Both ends named (David 2026-12-23: "I still don't see both verses being connected") ──
  // A label in a small box, centred on x and kept inside the drawing; down: it hangs below y, else it sits above y.
  function pill(ctx, x, y, text, down) {
    ctx.font = '600 11px ' + colors.font;
    var w = ctx.measureText(text).width + 8, h = 14, x0 = Math.max(2, Math.min(W - w - 2, x - w / 2)), y0 = down ? y : y - h;
    ctx.globalAlpha = 0.94; ctx.fillStyle = colors.surface; ctx.fillRect(x0, y0, w, h);
    ctx.globalAlpha = 1; ctx.strokeStyle = colors.hi; ctx.lineWidth = 1; ctx.strokeRect(x0 + 0.5, y0 + 0.5, w - 1, h - 1);
    ctx.fillStyle = colors.text; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(text, x0 + w / 2, y0 + h / 2 + 0.5);
    return [x0, x0 + w];
  }
  function dot(ctx, x, y) { ctx.fillStyle = colors.hi; ctx.beginPath(); ctx.arc(x, y, 3.2, 0, 2 * Math.PI); ctx.fill(); }
  // With a verse chosen, each of its bright lines is named where it lands: strongest first, in up to four rows,
  // a name left out where there is no room (the list below names every one).
  function nameEnds(ctx) {
    if (!hi.length || (S.v && S.bv)) return;
    var bottom = !!S.v, rows = [[], [], [], []];
    for (var i = hi.length - 1; i >= 0; i--) {
      var l = hi[i], x = bottom ? HX2[i] : HX1[i], text = bottom ? endBot(l) : endTop(l);
      ctx.font = '600 11px ' + colors.font;
      var w = ctx.measureText(text).width + 8, a = Math.max(2, Math.min(W - w - 2, x - w / 2)), b = a + w;
      for (var r = 0; r < rows.length; r++) {
        if (rows[r].every(function (s) { return b + 2 < s[0] || a - 2 > s[1]; })) break;
      }
      if (r === rows.length) continue;
      rows[r].push([a, b]);
      var y = bottom ? YB - 4 - r * 16 : YT + 4 + r * 16;
      if (r) { ctx.strokeStyle = colors.hi; ctx.globalAlpha = 0.6; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, bottom ? YB : YT); ctx.stroke(); ctx.globalAlpha = 1; }
      pill(ctx, x, y, text, !bottom);
      dot(ctx, x, bottom ? YB : YT);
    }
  }
  // A line under the pointer, or the tapped one while its card is open: drawn bold, a dot and a name at both ends.
  var picked = null;
  function markLine(c, l) {
    var x1 = xTop(l), x2 = xBot(l);
    c.strokeStyle = colors.hi; c.lineWidth = 3; c.globalAlpha = 1; c.beginPath(); curve(c, x1, x2); c.stroke();
    dot(c, x1, YT); dot(c, x2, YB);
    pill(c, x1, YT + 4, endTop(l), true);
    pill(c, x2, YB - 4, endBot(l), false);
  }
  function clearOver() {
    var c = cOver.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, W, H);
    if (picked && !card.hidden) markLine(c, picked);
  }

  // ── Finding what is under the pointer ──
  function lineAt(px, py) {
    if (py < YT || py > YB) return null;
    var t = (py - YT) / (YB - YT), s = t * t * (3 - 2 * t), best = null, bd = 7;
    var scan = function (list, x1, x2) {
      for (var i = list.length - 1; i >= 0; i--) {
        var d = Math.abs(x1[i] + (x2[i] - x1[i]) * s - px);
        if (d < bd) { bd = d; best = { l: list[i], x1: x1[i], x2: x2[i] }; }
      }
    };
    if (hi.length) scan(hi, HX1, HX2);
    if (!best) scan(drawn, X1, X2);
    return best;
  }
  function unitAt(px, py) {
    var top = py >= TY0 - 14 && py <= TY1 + 2, bot = py >= BY0 - 2 && py <= BY1 + 14;
    if (!top && !bot) return null;
    var us = units(top);
    for (var i = 0; i < us.length; i++) if (px >= us[i].x0 && px < us[i].x1) return { top: top, u: us[i] };
    return null;
  }
  function pos(e) { var r = cOver.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }

  var pend = null;
  cOver.addEventListener('pointermove', function (e) {
    var p = pos(e);
    if (pend) return;
    pend = requestAnimationFrame(function () { pend = null; hover(p[0], p[1]); });
  });
  cOver.addEventListener('pointerleave', function () { clearOver(); tip.hidden = true; cOver.style.cursor = ''; });
  cOver.addEventListener('click', function (e) {
    var p = pos(e), u = unitAt(p[0], p[1]);
    if (u) { pickUnit(u); return; }
    var hit = lineAt(p[0], p[1]);
    if (hit) showCard(hit.l, p[0], p[1]);
    else { card.hidden = true; clearOver(); }
  });
  function hover(px, py) {
    var c = cOver.getContext('2d');
    clearOver();
    var u = unitAt(px, py);
    if (u) {
      cOver.style.cursor = 'pointer';
      c.fillStyle = colors.hi; c.globalAlpha = 0.5;
      c.fillRect(u.u.x0, u.top ? TY0 : BY0, Math.max(2, u.u.x1 - u.u.x0), (u.top ? TY1 - TY0 : BY1 - BY0));
      c.globalAlpha = 1;
      tipAt(px, py, unitLabel(u));
      return;
    }
    var hit = lineAt(px, py);
    if (!hit) { cOver.style.cursor = ''; tip.hidden = true; return; }
    cOver.style.cursor = 'pointer';
    var l = hit.l;
    markLine(c, l);
    tipAt(px, py, refOf(A, l.ac, l.av) + ' and ' + refOf(l.bi, l.bc, l.bv, l.bv2) + (l.k ? ' · ' + kindWords(l).join(', ') : '') +
      (l.votes ? ' · ' + num(l.votes) + ' votes' : '') + '. Tap to read both.');
  }
  function unitLabel(u) {
    if (u.top) return S.ch ? refOf(A, S.ch, u.u.n) + ': tap to see its links' : AX[A].n + ' ' + u.u.n + ': tap to zoom in';
    if (S.b < 0) return AX[u.u.n].n + ': tap to see only the links to it';
    if (S.bch) return refOf(S.b, S.bch, u.u.n) + ': tap to see its links';
    return AX[S.b].n + ' ' + u.u.n + ': tap to see its verses';
  }
  function tipAt(px, py, text) {
    tip.textContent = text; tip.hidden = false;
    var w = tip.offsetWidth;
    tip.style.left = Math.max(4, Math.min(W - w - 4, px - w / 2)) + 'px';
    tip.style.top = (py > H / 2 ? py - tip.offsetHeight - 12 : py + 16) + 'px';
  }
  function pickUnit(u) {
    card.hidden = true;
    if (u.top) { if (!S.ch) { S.ch = u.u.n; S.v = 0; } else S.v = S.v === u.u.n ? 0 : u.u.n; }
    else if (S.b < 0) bookB(u.u.n);
    else if (!S.bch) { S.bch = u.u.n; S.bv = 0; }
    else S.bv = S.bv === u.u.n ? 0 : u.u.n;
    S.step = -1;
    update();
  }

  // ── The card: both verses of a line ──
  function showCard(l, px, py) {
    var ra = refOf(A, l.ac, l.av), rb = refOf(l.bi, l.bc, l.bv, l.bv2);
    var notes = null;
    var fill = function () {
      var ta = textOf(A, l.ac, l.av), tb = textOf(l.bi, l.bc, l.bv, l.bv2);
      card.innerHTML = '<button type="button" class="xr-card-x" aria-label="Close">×</button>' +
        '<p class="xr-card-v"><a class="ref" data-ref="' + esc(ra) + '">' + esc(ra) + '</a> ' + (ta ? esc(ta) : '<span class="xr-wait">…</span>') + '</p>' +
        '<p class="xr-card-v"><a class="ref" data-ref="' + esc(rb) + '">' + esc(rb) + '</a> ' + (tb ? esc(tb) : '<span class="xr-wait">…</span>') + '</p>' +
        (l.k ? '<p class="xr-card-kind">The study notes read this as ' + chips(l) + ' <span class="src-badge src-badge--ai">AI-assisted</span></p>' +
          (notes && notes.length ? notes.slice(0, 2).map(function (n) { return '<p class="xr-card-note">' + esc(n) + '</p>'; }).join('') : '') : '') +
        '<p class="xr-card-foot">' + (l.t ? tierWords(l) + ' <span class="src-badge src-badge--ai">AI-assisted</span> <a href="/biblepedia/crossrefs/#strength">how this is judged</a> · ' : '') + esc(votesWords(l)) + ' · <a href="/read/?ref=' + encodeURIComponent(ra + '; ' + rb) + '">Read both in the reader</a>' +
        (l.bi !== A ? ' · <a href="/biblepedia/crossrefs/' + AX[l.bi].id + '/?ch=' + l.bc + '&amp;v=' + l.bv + '">Its links</a>' : '') + '</p>';
      wireRefLinks(card);
      card.querySelector('.xr-card-x').addEventListener('click', function () { card.hidden = true; clearOver(); });
    };
    fill();
    card.hidden = false;
    picked = l; clearOver();
    var w = card.offsetWidth;
    card.style.left = Math.max(4, Math.min(W - w - 4, px - w / 2)) + 'px';
    card.style.top = Math.max(4, Math.min(H - card.offsetHeight - 4, py > H / 2 ? py - card.offsetHeight - 14 : py + 14)) + 'px';
    tip.hidden = true;
    Promise.all([loadText(A), loadText(l.bi), notesFor(l).then(function (n) { notes = n; })]).then(function () { if (!card.hidden) { fill(); } });
  }

  // ── Words: the list under the drawing ──
  // Verse by verse (David 2026-12-24: "collapse it per source verse ... like the commentaries, where each cross
  //   referenced verse is expandable, or hoverable"): with no verse chosen, each verse of the top book that has a line
  //   in the view is written once, in Bible order, and its links follow as chips. A chip is a ref link, so the site's
  //   own hover preview and tap-to-open window show the verse (wire.js); hovering a chip also marks its line.
  //   VERIFY: /biblepedia/crossrefs/genesis/?ch=3 — Genesis 3:15 written once, Romans 16:20 a gold chip among its
  //   links; hover it and the line lights; "Draw its links" opens ?ch=3&v=15.
  var GROUP_PAGE = 30, CHIP_MAX = 40, groupsShown = GROUP_PAGE, groupsKey = '', chipLinks = [];
  var KCODE = { q: 'Q', w: 'W', f: 'F', t: 'T', a: 'A', h: 'H', p: 'P' };
  function strongerFirst(a, b) { return (b.t || 0) - (a.t || 0) || b.votes - a.votes; }
  function chipOf(l) {
    var r = l.bc + ':' + l.bv + (l.bv2 && l.bv2 !== l.bv ? '-' + l.bv2 : ''), full = refOf(l.bi, l.bc, l.bv, l.bv2);
    var label = S.b >= 0 ? r : AX[l.bi].s + ' ' + r;
    var said = full + (l.t === 2 ? ', strong link' : l.t === 1 ? ', clear link' : '') + (l.k ? ', ' + kindWords(l).join(', ').toLowerCase() : '');
    chipLinks.push(l);
    return '<a class="ref xr-chip' + (l.t ? ' is-' + l.t : '') + '" data-ref="' + esc(full) + '" data-i="' + (chipLinks.length - 1) + '" aria-label="' + esc(said) + '">' +
      esc(label) + (l.k ? '<sup>' + l.k.split('').map(function (c) { return KCODE[c] || ''; }).join('') + '</sup>' : '') + '</a>';
  }
  function renderGroups() {
    var key = [S.ch, S.b, S.t, S.bch, S.links, S.kind, S.step].join('|');
    if (key !== groupsKey) { groupsKey = key; groupsShown = GROUP_PAGE; }
    var by = {}, order = [], kinds = {};
    drawn.forEach(function (l) {
      var g = l.ac * 1000 + l.av;
      if (!by[g]) { by[g] = []; order.push(g); }
      by[g].push(l);
      (l.k || '').split('').forEach(function (c) { if (c) kinds[c] = 1; });
    });
    order.sort(function (a, b) { return a - b; });
    var where = S.ch && AX[A].ch.length > 1 ? AX[A].n + ' ' + S.ch : AX[A].n;
    var head = '<h3>' + num(order.length) + ' verse' + (order.length === 1 ? '' : 's') + ' of ' + esc(where) + ' with links in this view, in order</h3>' +
      '<p class="xr-legend">Hover a reference to read it, or tap it to open it. <span class="xr-chip is-2">Gold</span> strong links, <span class="xr-chip is-1">ringed</span> clear links' +
      (S.links === 'all' ? ', <span class="xr-chip">dashed</span> the rest' : '') + ', strongest first.' +
      (Object.keys(kinds).length ? ' Letters mark the study notes\u2019 kinds: ' + LK.filter(function (k) { return kinds[k[0]]; }).map(function (k) { return KCODE[k[0]] + ' ' + k[2].toLowerCase(); }).join(', ') + '.' : '') + '</p>';
    if (!order.length) { listEl.innerHTML = head + '<p class="xr-none">No links here at this strength. Move the strength slider to the left.</p>'; return; }
    chipLinks = [];
    listEl.innerHTML = head + '<ol class="xr-groups">' + order.slice(0, groupsShown).map(function (g) {
      var ls = by[g].sort(strongerFirst), ch = Math.floor(g / 1000), v = g % 1000, ra = refOf(A, ch, v);
      return '<li class="xr-g"><div class="xr-g-head"><a class="ref" data-ref="' + esc(ra) + '">' + esc(ra) + '</a> <span class="xr-t" data-t="' + A + '|' + ch + '|' + v + '|' + v + '"></span></div>' +
        '<div class="xr-chips">' + ls.map(function (l, i) { return i < CHIP_MAX ? chipOf(l) : ''; }).join('') +
        (ls.length > CHIP_MAX ? '<button type="button" class="xr-show xr-more-chips" data-g="' + g + '">' + num(ls.length - CHIP_MAX) + ' more</button>' : '') + '</div>' +
        '<button type="button" class="xr-show xr-g-go" data-ch="' + ch + '" data-v="' + v + '">Draw its ' + num(ls.length) + ' link' + (ls.length === 1 ? '' : 's') + '</button></li>';
    }).join('') + '</ol>' +
      (order.length > groupsShown ? '<p><button type="button" class="xr-show xr-more-g">Show the next ' + num(Math.min(GROUP_PAGE, order.length - groupsShown)) + ' of ' + num(order.length - groupsShown) + ' more verses</button></p>' : '');
    listEl._groups = by;
    wireRefLinks(listEl);
    fillTexts();
  }
  listEl.addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (!b || !listEl.contains(b)) return;
    if (b.classList.contains('xr-more-g')) { groupsShown += GROUP_PAGE; renderList(); }
    else if (b.classList.contains('xr-g-go')) {
      S.ch = +b.getAttribute('data-ch'); S.v = +b.getAttribute('data-v'); card.hidden = true; update();
      stage.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    } else if (b.classList.contains('xr-more-chips')) {
      var ls = (listEl._groups || {})[b.getAttribute('data-g')] || [], box = b.parentNode;
      b.remove();
      box.insertAdjacentHTML('beforeend', ls.slice(CHIP_MAX).map(chipOf).join(''));
      wireRefLinks(box);
    }
  });
  var chipOn = function (e) {
    var c = e.target.closest && e.target.closest('.xr-chip[data-i]');
    if (!c) return;
    var l = chipLinks[+c.getAttribute('data-i')];
    if (!l) return;
    clearOver(); var x = cOver.getContext('2d'); x.setTransform(dpr, 0, 0, dpr, 0, 0); markLine(x, l);
  };
  var chipOff = function (e) { if (e.target.closest && e.target.closest('.xr-chip[data-i]')) clearOver(); };
  listEl.addEventListener('mouseover', chipOn); listEl.addEventListener('focusin', chipOn);
  listEl.addEventListener('mouseout', chipOff); listEl.addEventListener('focusout', chipOff);

  function renderList() {
    if (!S.v && !S.bv) { renderGroups(); return; }
    var rows = [], head = '';
    if (S.v) {
      var vt = textOf(A, S.ch, S.v);
      head = '<h3>' + esc(refOf(A, S.ch, S.v)) + '</h3><p class="xr-verse">' + (vt ? esc(vt) : '<span class="xr-t" data-t="' + A + '|' + S.ch + '|' + S.v + '|' + S.v + '"></span>') + '</p>' +
        '<h3>Its ' + num(hi.length) + ' link' + (hi.length === 1 ? '' : 's') + (S.b >= 0 ? ' with ' + esc(AX[S.b].n) : S.t ? ' in ' + TNAME[S.t] : '') + ', strongest first</h3>';
      rows = hi.slice().reverse();
    } else if (S.bv) {
      var bt = textOf(S.b, S.bch, S.bv);
      head = '<h3>' + esc(refOf(S.b, S.bch, S.bv)) + '</h3><p class="xr-verse">' + (bt ? esc(bt) : '<span class="xr-t" data-t="' + S.b + '|' + S.bch + '|' + S.bv + '|' + S.bv + '"></span>') + '</p>' +
        '<h3>Its ' + num(hi.length) + ' link' + (hi.length === 1 ? '' : 's') + ' with ' + esc(S.ch && AX[A].ch.length > 1 ? AX[A].n + ' ' + S.ch : AX[A].n) + ', strongest first</h3>';
      rows = hi.slice().reverse();
    }
    if (!rows.length) { listEl.innerHTML = head + '<p class="xr-none">No links here at this strength. Move the strength slider to the left.</p>'; return; }
    var one = S.v && S.bv ? '' : S.v ? 'b' : S.bv ? 'a' : '';   // a chosen verse is written once, above its list
    var more = (S.v || S.bv) && rows.length > 60;
    if (more) rows = rows.slice(0, 60);
    listEl.innerHTML = head + '<ol class="xr-rows' + (one ? ' is-one' : '') + '">' + rows.map(function (l) {
      var ra = refOf(A, l.ac, l.av), rb = refOf(l.bi, l.bc, l.bv, l.bv2);
      var side = function (bi, ch, v, v2, r) {
        return '<div class="xr-side"><a class="ref" data-ref="' + esc(r) + '">' + esc(r) + '</a> <span class="xr-t" data-t="' + bi + '|' + ch + '|' + v + '|' + v2 + '"></span></div>';
      };
      return '<li>' + (one === 'b' ? '' : side(A, l.ac, l.av, l.av, ra)) + (one === 'a' ? '' : side(l.bi, l.bc, l.bv, l.bv2, rb)) +
        '<span class="xr-votes">' + (l.t ? tierWords(l) + ' ' : '') + (l.k ? chips(l) + ' ' : '') + (l.votes ? num(l.votes) + ' votes' : (l.k ? '' : 'no votes')) + '</span></li>';
    }).join('') + '</ol>' + (more ? '<p class="xr-none">The 60 strongest are listed; the drawing shows them all.</p>' : '');
    wireRefLinks(listEl);
    fillTexts();
  }
  // The verses' text: what is already loaded goes in at once; the first few other books load together, once a list;
  // the rest wait for a "Show the verse" tap, so a list never pulls in dozens of books.
  var listGen = 0;
  function fillFromCache() {
    var missing = [];
    listEl.querySelectorAll('.xr-t:not(.is-on)').forEach(function (s) {
      var p = s.getAttribute('data-t').split('|').map(Number), t = textOf(p[0], p[1], p[2], p[3]);
      if (t) { s.textContent = t; s.classList.add('is-on'); }
      else if (missing.indexOf(p[0]) < 0) missing.push(p[0]);
    });
    return missing;
  }
  function offerButtons(missing) {
    missing.forEach(function (bi) {
      listEl.querySelectorAll('.xr-t[data-t^="' + bi + '|"]:not(.is-on):empty').forEach(function (s) {
        s.innerHTML = '<button type="button" class="xr-show">Show the verse</button>';
        s.firstChild.addEventListener('click', function () {
          s.firstChild.disabled = true;
          loadText(bi).then(function () { listEl.querySelectorAll('.xr-t[data-t^="' + bi + '|"]:not(.is-on)').forEach(function (x) { x.textContent = ''; }); offerButtons(fillFromCache()); });
        });
      });
    });
  }
  function fillTexts() {
    var my = ++listGen, missing = fillFromCache();
    if (!missing.length) return;
    var first = missing.filter(function (bi) { return bi === A || bi === S.b; }).concat(missing.filter(function (bi) { return bi !== A && bi !== S.b; }));
    var auto = first.slice(0, AUTO_BOOKS);
    offerButtons(first.slice(AUTO_BOOKS));
    Promise.all(auto.map(loadText)).then(function () {
      if (my !== listGen) return;
      offerButtons(fillFromCache());
    });
  }

  // ── Controls, crumbs, the address ──
  function chOpts(sel, bi, label, val) {
    var o = '<option value="0">' + label + '</option>';
    for (var i = 1; i <= AX[bi].ch.length; i++) o += '<option value="' + i + '">Chapter ' + i + '</option>';
    sel.innerHTML = o; sel.value = String(val);
  }
  function syncControls(min) {
    chOpts(selCh, A, 'Whole book', S.ch);
    selCh.parentNode.hidden = AX[A].ch.length === 1;
    if (S.ch) {
      var n = AX[A].ch[S.ch - 1], o = '<option value="0">Whole chapter</option>';
      for (var v = 1; v <= n; v++) o += '<option value="' + v + '">Verse ' + v + '</option>';
      selV.innerHTML = o; selV.value = String(S.v);
    }
    selV.parentNode.hidden = !S.ch;
    selB.value = S.b >= 0 ? String(S.b) : (S.t || '-1');
    if (S.b >= 0) chOpts(selBch, S.b, 'All its chapters', S.bch);
    selBch.parentNode.hidden = S.b < 0 || AX[S.b].ch.length === 1;
    swap.hidden = S.b < 0;
    var c = ['<a href="/biblepedia/crossrefs/">Whole Bible</a>'], one = AX[A].ch.length === 1;
    if (one) c.push(S.v ? '<button type="button" data-go="ch">' + esc(AX[A].n) + '</button>' : '<b>' + esc(AX[A].n) + '</b>');
    else c.push(S.ch ? '<button type="button" data-go="book">' + esc(AX[A].n) + '</button>' : '<b>' + esc(AX[A].n) + '</b>');
    if (S.ch && !one) c.push(S.v ? '<button type="button" data-go="ch">' + esc(AX[A].n + ' ' + S.ch) + '</button>' : '<b>' + esc(AX[A].n + ' ' + S.ch) + '</b>');
    if (S.v) c.push('<b>' + esc(refOf(A, S.ch, S.v)) + '</b>');
    if (S.b >= 0) {
      var oneB = AX[S.b].ch.length === 1, bc = [];
      if (oneB) bc.push(S.bv ? '<button type="button" data-go="bch">' + esc(AX[S.b].n) + '</button>' : '<b>' + esc(AX[S.b].n) + '</b>');
      else {
        bc.push(S.bch ? '<button type="button" data-go="bbook">' + esc(AX[S.b].n) + '</button>' : '<b>' + esc(AX[S.b].n) + '</b>');
        if (S.bch) bc.push(S.bv ? '<button type="button" data-go="bch">' + esc(AX[S.b].n + ' ' + S.bch) + '</button>' : '<b>' + esc(AX[S.b].n + ' ' + S.bch) + '</b>');
      }
      if (S.bv) bc.push('<b>' + esc(refOf(S.b, S.bch, S.bv)) + '</b>');
      c.push('<span>with</span> ' + bc.join(' ') + ' <button type="button" data-go="bible" class="xr-x" aria-label="Back to the whole Bible">×</button>');
    } else if (S.t) c.push('<span>with</span> <b>' + TNAME[S.t] + '</b> <button type="button" data-go="bible" class="xr-x" aria-label="Back to the whole Bible">×</button>');
    crumbs.innerHTML = c.join(' <span class="xr-sep">›</span> ');
    var where = S.ch && !one ? AX[A].n + ' ' + S.ch : AX[A].n;
    var to = S.b < 0 ? (TNAME[S.t] || 'the whole Bible') : (S.bch && AX[S.b].ch.length > 1 ? AX[S.b].n + ' ' + S.bch : AX[S.b].n);
    var lit = S.v && S.bv ? refOf(A, S.ch, S.v) + ' and ' + refOf(S.b, S.bch, S.bv) + ' share' : S.v ? refOf(A, S.ch, S.v) + '\u2019s' : S.bv ? refOf(S.b, S.bch, S.bv) + '\u2019s' : '';
    selKind.value = S.kind;
    selLinks.value = S.links;
    var kw = (S.links === 'strong' ? ' strongest' : S.links === 'all' ? '' : ' clearer') +
      (S.kind === '*' ? ' links marked with a kind' : S.kind ? ' links marked \u201c' + LKN[S.kind].toLowerCase() + '\u201d' : ' links');
    status.textContent = 'Showing ' + num(drawn.length) + ' of the ' + num(view.length) + kw + ' between ' + where + ' and ' + to +
      (min > 0 ? ', those with at least ' + num(min) + ' readers\u2019 vote' + (min === 1 ? '' : 's') : '') + '.' +
      (lit ? ' ' + (S.v && S.bv ? lit + ' ' + num(hi.length) + ' link' + (hi.length === 1 ? '' : 's') + ', bright.' : lit + ' ' + num(hi.length) + (hi.length === 1 ? ' is bright, named where it lands.' : ' are bright, each named where it lands.')) : '');
    var p = new URLSearchParams();
    if (S.ch && AX[A].ch.length > 1) p.set('ch', S.ch);
    if (S.ch && AX[A].ch.length === 1 && S.v) p.set('ch', 1);
    if (S.v) p.set('v', S.v);
    if (S.b >= 0) p.set('with', AX[S.b].id); else if (S.t) p.set('with', S.t);
    if (S.bch && AX[S.b].ch.length > 1) p.set('bch', S.bch);
    if (S.bv) { p.set('bch', S.bch); p.set('bv', S.bv); }
    if (S.step >= 0) p.set('min', STEPS[S.step]);
    if (S.kind) p.set('kind', S.kind);
    if (S.links) p.set('links', S.links);
    var qs = p.toString();
    history.replaceState(null, '', location.pathname + (qs ? '?' + qs : '') + location.hash);
  }
  crumbs.addEventListener('click', function (e) {
    var b = e.target.closest('button[data-go]');
    if (!b) return;
    var g = b.getAttribute('data-go');
    if (g === 'book') { S.ch = AX[A].ch.length === 1 ? 1 : 0; S.v = 0; }
    if (g === 'ch') S.v = 0;
    if (g === 'bbook') { S.bch = 0; S.bv = 0; }
    if (g === 'bch') S.bv = 0;
    if (g === 'bible') bookB(-1);
    S.step = -1; card.hidden = true; update();
  });
  selA.addEventListener('change', function () {
    var p = new URLSearchParams();
    if (S.b >= 0) p.set('with', AX[S.b].id); else if (S.t) p.set('with', S.t);
    if (S.kind) p.set('kind', S.kind);
    if (S.links) p.set('links', S.links);
    location.href = '/biblepedia/crossrefs/' + AX[+selA.value].id + '/' + (p.toString() ? '?' + p : '');
  });
  selCh.addEventListener('change', function () { S.ch = +selCh.value; S.v = 0; S.step = -1; card.hidden = true; update(); });
  selV.addEventListener('change', function () { S.v = +selV.value; card.hidden = true; update(); });
  selB.addEventListener('change', function () {
    var v = selB.value, t = v === 'ot' || v === 'nt';
    bookB(t ? -1 : +v); if (t) S.t = v;
    S.step = -1; card.hidden = true; update(); });
  selBch.addEventListener('change', function () { S.bch = +selBch.value; S.bv = 0; S.step = -1; card.hidden = true; update(); });
  selKind.addEventListener('change', function () { S.kind = selKind.value; S.step = -1; card.hidden = true; update(); });
  selLinks.addEventListener('change', function () { S.links = selLinks.value; S.step = -1; card.hidden = true; update(); });
  swap.addEventListener('click', function () {
    var p = new URLSearchParams();
    p.set('with', AX[A].id);
    if (S.bch) p.set('ch', S.bch);
    if (S.bv) p.set('v', S.bv);
    if (S.ch && AX[A].ch.length > 1) p.set('bch', S.ch);
    if (S.v) { p.set('bch', S.ch); p.set('bv', S.v); }
    if (S.kind) p.set('kind', S.kind);
    if (S.links) p.set('links', S.links);
    location.href = '/biblepedia/crossrefs/' + AX[S.b].id + '/?' + p;
  });
  range.addEventListener('input', function () {
    S.step = +range.value;
    var min = filterView(); syncControls(min); draw();
  });
  range.addEventListener('change', function () { renderList(); });

  var gen = 0;
  function update() {
    var my = ++gen;
    status.textContent = 'Loading the links…';
    linksFor().then(function (links) {
      if (my !== gen) return;
      all = links;
      var min = filterView();
      syncControls(min);
      draw();
      renderList();
    }).catch(function () { status.textContent = 'Could not load the cross-references. The strongest links are written out below.'; });
  }

  readColors(); size();
  new ResizeObserver(function () { var w = stage.clientWidth; if (w && w !== W) { size(); draw(); } }).observe(stage);
  new MutationObserver(function () { readColors(); draw(); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  update();
}

/* anchor.js — Find marked words again, even after the text around them, or the words themselves, were corrected.
 *
 * A mark remembers its words (`quote`), a little of the text on both sides (`before`, `after`) and where it
 * began (`start`). The place is only a hint: the words decide. No page elements here, so it runs in Node too.
 *
 * describe(text, start, end)  → { quote, before, after, start }
 * locate(text, mark)          → { start, end, sure } or null when the words are gone
 * VERIFY: node tools/test-anchor.mjs
 */
'use strict';

var AROUND = 40;   // letters kept on each side

// Plain form: lower case, straight quotes, no accents or punctuation, single spaces. `at[i]` is where
// letter i stood in the original, so a place in the plain form can be turned back.
function plain(text) {
  var out = '', at = [], gap = false;
  for (var i = 0; i < text.length; i++) {
    var c = text[i];
    if (/[\s\u00a0\u00ad]/.test(c)) { gap = out.length > 0; continue; }
    var p = c.normalize('NFD').replace(/[\u0300-\u036f\u0591-\u05c7]/g, '').toLowerCase();
    if (!/[\p{L}\p{N}]/u.test(p)) { if (/[-\u2010-\u2015/]/.test(c)) gap = out.length > 0; continue; }
    if (gap) { out += ' '; at.push(i); gap = false; }
    for (var j = 0; j < p.length; j++) { out += p[j]; at.push(i); }
  }
  return { s: out, at: at };
}

export function describe(text, start, end) {
  while (start < end && /\s/.test(text[start])) start++;
  while (end > start && /\s/.test(text[end - 1])) end--;
  return { quote: text.slice(start, end), before: text.slice(Math.max(0, start - AROUND), start), after: text.slice(end, end + AROUND), start: start };
}

function tailMatch(a, b) { var n = 0; while (n < a.length && n < b.length && a[a.length - 1 - n] === b[b.length - 1 - n]) n++; return n; }
function headMatch(a, b) { var n = 0; while (n < a.length && n < b.length && a[n] === b[n]) n++; return n; }

export function locate(text, mark) {
  var t = plain(text), q = plain(mark.quote || '').s;
  if (!q) return null;
  var before = plain(mark.before || '').s, after = plain(mark.after || '').s;
  var give = function (a, b, sure) {
    var end = t.at[b - 1] + 1;
    while (end < text.length && /[.,;:!?'"\u2019\u201d)\]]/.test(text[end]) && (mark.quote || '').trim().slice(-1) === text[end]) end++;
    return { start: t.at[a], end: end, sure: sure };
  };
  // 1. The same words. Where they stand more than once, the neighbours decide, then the nearest to the old place.
  var best = null, i = t.s.indexOf(q);
  for (; i !== -1; i = t.s.indexOf(q, i + 1)) {
    if ((i && t.s[i - 1] !== ' ' && mark.before && /\s$/.test(mark.before)) || (i + q.length < t.s.length && t.s[i + q.length] !== ' ' && mark.after && /^\s/.test(mark.after))) continue;  // inside a longer word
    var score = tailMatch(t.s.slice(0, i).trimEnd(), before) + headMatch(t.s.slice(i + q.length).trimStart(), after);
    var far = Math.abs((t.at[i] || 0) - (mark.start || 0));
    if (!best || score > best.score || (score === best.score && far < best.far)) best = { i: i, score: score, far: far };
  }
  if (best) return give(best.i, best.i + q.length, true);

  // 2. The words changed but both neighbours stand: what lies between them, if it is about as long.
  var b = before.slice(-18), a = after.slice(0, 18);
  if (b.length >= 3 && a.length >= 3 && b.length + a.length >= 20) {
    for (i = t.s.indexOf(b); i !== -1; i = t.s.indexOf(b, i + 1)) {
      var from = i + b.length; while (t.s[from] === ' ') from++;
      var to = t.s.indexOf(a, from), len = to - from;
      while (to > from && t.s[to - 1] === ' ') to--;
      if (to > from && len < q.length * 1.6 + 12 && len > q.length * 0.4 - 6 && shared(t.s.slice(from, to), q) >= 0.3) return give(from, to, false);
    }
  }
  // 3. The stretch that shares the most words; it must share most of them. First among stretches that begin and
  //    end with the words the mark began and ended with, then any stretch of the same length.
  var words = [], re = /\S+/g, m; while ((m = re.exec(t.s))) words.push({ w: m[0], a: m.index, b: m.index + m[0].length });
  var want = q.split(' '), n = want.length, top = null;
  if (n < 4) return null;
  var ends = [], fit = null, k;
  for (k = 0; k < words.length; k++) if (words[k].w === want[n - 1] || words[k].w === want[n - 2]) ends.push(k);
  for (i = 0; i < words.length; i++) if (words[i].w === want[0] || words[i].w === want[1]) ends.forEach(function (z) {
    var size = z - i + 1; if (size < n * 0.6 || size > n * 1.5 + 2) return;
    var sc = shared(t.s.slice(words[i].a, words[z].b), q);
    if (sc >= 0.6 && (!fit || sc > fit.sc)) fit = { sc: sc, a: i, b: z };
  });
  if (fit) return give(words[fit.a].a, words[fit.b].b, false);
  var need = {}; want.forEach(function (w) { need[w] = (need[w] || 0) + 1; });
  var have = {}, hit = 0, w;
  for (i = 0; i < words.length; i++) {
    w = words[i].w; have[w] = (have[w] || 0) + 1; if (have[w] <= (need[w] || 0)) hit++;
    if (i >= n) { var o = words[i - n].w; if (have[o] <= (need[o] || 0)) hit--; have[o]--; }
    if (!top || hit > top.hit) top = { hit: hit, a: Math.max(0, i - n + 1), b: i };
  }
  if (!top || top.hit / n < 0.6) return null;
  while (top.a < top.b && !need[words[top.a].w]) top.a++;
  while (top.b > top.a && !need[words[top.b].w]) top.b--;
  return give(words[top.a].a, words[top.b].b, false);
}
function shared(x, y) {
  var a = x.split(' '), b = y.split(' '), n = 0;
  a.forEach(function (w) { var i = b.indexOf(w); if (i !== -1) { n++; b.splice(i, 1); } });
  return n / Math.max(a.length, y.split(' ').length);
}

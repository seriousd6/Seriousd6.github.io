/* bp-find.js — the titles of the rest of Biblepedia, found by their words: the reference encyclopedias, Nave's and
 * Torrey's topics and the diagrams. Articles and Questions are searched elsewhere (bp-tag.json and the site index).
 *
 * tools/build-assets.mjs calls buildFind() and writes each file to assets/bp-find/<key>.json and the list of split
 * keys to assets/bp-find/split.json. A file holds the entries [kind, title, id] with a word of the title beginning
 * with its key: two letters, or more where a two-letter file was large (split.json). A word shorter than its key is
 * padded with '_' ("be_" holds the word "be" itself). biblepedia.js reads the file of one word of the query and keeps
 * the entries holding every word (findMatches). Both sides use the words and keys below, so they cannot disagree.
 *   kind: 'n' Nave's topic, 't' Torrey's topic, 'd' diagram, 'e<code>' an article of that encyclopedia.
 * Nothing here touches the page, so the build runs it under Node.
 */
'use strict';

// Words a title is not found by: too common to choose a file ("saint" alone would be one of the largest).
export var FIND_STOP = new Set(['the', 'of', 'and', 'in', 'an', 'to', 'on', 'for', 'or', 'at', 'by', 'de', 'la', 'le', 'du',
  'des', 'von', 'van', 'der', 'st', 'saint', 'its', 'his', 'with']);

// Accents dropped and joined letters spelled out, so "nicaea" finds the Catholic Encyclopedia's "Nicæa".
var FIND_SPELL = { 'æ': 'ae', 'œ': 'oe', 'ß': 'ss', 'ø': 'o', 'ł': 'l', 'þ': 'th', 'ð': 'd' };
export function findFold(s) {
  return String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
    .replace(/[æœßøłþð]/g, function (c) { return FIND_SPELL[c]; });
}

// The words of a title or query that it is found by.
export function findWords(s) {
  return (findFold(s).match(/[a-z0-9]+/g) || []).filter(function (w) { return w.length >= 2 && !FIND_STOP.has(w); });
}

// The file a word is in, as buildFind placed it: its first two letters, one more while that key was split, a word
// shorter than its key padded with '_'. With `partial` (a word still being typed) a word that ends where its key
// was split gives null: the words it may become are in several files.
export function findKey(word, split, partial) {
  for (var len = 2; ; len++) {
    var k = word.slice(0, len);
    if (k.length < len) k += '_'.repeat(len - k.length);
    if (!split.has(k)) return k;                 // a padded key is never split
    if (partial && word.length <= len) return null;
  }
}

// Which word of the query to read the file of: the longest whose file is known (the last word is still being typed).
export function findPick(query, split) {
  var qw = findWords(query), best = null;
  qw.forEach(function (w, i) {
    var k = findKey(w, split, i === qw.length - 1);
    if (k && (!best || w.length > best.w.length)) best = { w: w, k: k };
  });
  return best && best.k;
}

// The files and the split keys for these entries. limit: the most characters of JSON a file may hold before it is
// split by one more letter (keys go to five letters).
export function buildFind(entries, limit) {
  limit = limit || 30000;
  var words = entries.map(function (e) { return findWords(e[1]); });
  var files = {}, split = [];
  function place(len, pool, parent) {
    var by = {};
    pool.forEach(function (i) {
      var seen = {};
      words[i].forEach(function (w) {
        if (w.indexOf(parent) !== 0) return;
        var k = w.slice(0, len);
        if (k.length < len) k = k + '_'.repeat(len - k.length);
        if (seen[k]) return;
        seen[k] = 1;
        (by[k] || (by[k] = [])).push(i);
      });
    });
    Object.keys(by).forEach(function (k) {
      var list = by[k], body = list.map(function (i) { return entries[i]; });
      if (len < 5 && k.indexOf('_') < 0 && JSON.stringify(body).length > limit) { split.push(k); place(len + 1, list, k); }
      else files[k] = body;
    });
  }
  place(2, entries.map(function (e, i) { return i; }), '');
  return { files: files, split: split.sort() };
}

// The entries of a file that hold every word of the query, best first: the title is the query, then begins with it,
// then the rest; topics and diagrams before the encyclopedias; then shorter titles. The last word may be part typed.
export function findMatches(entries, query, typing) {
  var qw = findWords(query);
  if (!qw.length) return [];
  var q = qw.join(' '), last = qw.length - 1, rank = { n: 0, t: 0, d: 1 };
  var out = [];
  entries.forEach(function (e) {
    var tw = findWords(e[1]);
    var ok = qw.every(function (w, i) {
      return tw.some(function (t) { return typing && i === last ? t.indexOf(w) === 0 : t === w || t.indexOf(w) === 0; });
    });
    if (!ok) return;
    var t = tw.join(' ');
    out.push({ e: e, s: t === q ? 0 : t.indexOf(q) === 0 ? 1 : 2 });
  });
  out.sort(function (a, b) {
    return a.s - b.s || ((rank[a.e[0]] != null ? rank[a.e[0]] : 2) - (rank[b.e[0]] != null ? rank[b.e[0]] : 2)) ||
      a.e[1].length - b.e[1].length || (a.e[1] < b.e[1] ? -1 : 1);
  });
  return out.map(function (r) { return r.e; });
}

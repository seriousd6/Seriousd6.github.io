/* search-index.js — finds the verses, topics, words and commentary that answer a query.
 *
 * Nothing here touches the page or the reader's settings, so it also runs under Node (tools/ and the build use it).
 * The caller passes `getJson(path)`, where path is relative to the site's assets folder.
 *
 * FILES (tools/build-search-index.mjs):
 *   search-index/BSB/<aa|a_|0>.json token → verse ids, (bookIdx << 16) | (ch << 8) | v, delta-encoded; one file for
 *                                   the first two letters of the word (pieceOf; tools/build-search-index.mjs)
 *   search-index/BSB/spell-<a|0>.json every word beginning with the letter and its count, for the spelling check
 *   search-index/fame.json          how often each verse is cited by the cross-references, one character each (0–z)
 *   search-index/heads/<aa>.json    passage headings and well-known names, by the stems of their words:
 *                                   { r: { n: [title, bookIdx, chapter, from, to, name?] }, s: { stem: [n…] } }
 *   search-index/notes/<xx|xxx>.json stem → commentary sections, by the stem's first two letters (more where words.json's
 *                                   `notes` lists the piece as cut again; `pieces` lists those that exist)
 *   search-index/notes-at.json      where each section number is, packed by book (notePlaces)
 *   search-index/articles/<aa>.json Biblepedia articles: name → title, by the name's first two letters (search.js)
 *   search-index/words.json         { key: the Greek and Hebrew words people search, with their key verses; notes: cut
 *                                   pieces; pieces: the commentary pieces; heads: the heading pieces; articles: the
 *                                   article-name pieces }
 *   search-index/words-all/<a>.json every other transliteration → Strong's numbers, read for a one-word search only
 *
 * HOW A QUERY IS ANSWERED (findAnswers):
 *   1. Words that only shape a question are set aside (search-words.js STOP). Each other word may match through its
 *      stem, its synonyms, or the words the text uses for it (ASKED).
 *   2. Five things then vote for verses: the words of the verse itself, the topic's key verses, the headings of
 *      passages ("prodigal son"), the commentary sections that discuss the words, and how well known the verse is. A verse need not hold every word: before
 *      this, "should christians keep the sabbath" found nothing, because no verse has all five words.
 *   3. A verse that holds the query as a phrase comes first, whatever the votes say.
 */
'use strict';

import { SYNONYMS } from './search-synonyms.js';
import { STOP, WEAK, ASKED, ASKED_TOGETHER } from './search-words.js';

/* ── Words ─────────────────────────────────────────────────── */

// search-index/topics.json → [{ s: slug, t: title, n: verse count, k: the words that ask for it, w: 1 if written }]: a title left out
// is the slug in capitals (tools/build-assets.mjs). Fills the titles in place, once.
// Where a topic is read: its Question in Biblepedia (w), the Verses section of the Biblepedia article that holds its
// verses (b: 1 for the article of the same name, else the article's id), or its own topic page.
export function topicHref(t) {
  return t.w ? '/biblepedia/q/' + t.s + '/' : t.b ? '/biblepedia/' + (t.b === 1 ? t.s : t.b) + '/#verses' : '/answers/' + t.s + '/';
}

export function topicsFrom(d) {
  if (!Array.isArray(d)) return [];
  if (!d.filled) { d.forEach(function (t) { if (!t.t) t.t = t.s.replace(/-/g, ' ').toUpperCase(); }); d.filled = true; }
  return d;
}

// Joins the forms of a word: forgive, forgiven, forgiveness; baptize, baptism; justified, justification.
// Used for the query, the notes index and the topic pages, so all three agree. CHANGE? Rebuild the site.
export function stemWord(w) {
  w = w.replace(/'s?$/, '');
  if (w.length < 4) return w;
  var s = w.replace(/ification$/, 'ify').replace(/(ied|ies)$/, 'y').replace(/(iness|yness)$/, 'y').replace(/eness$/, 'e').replace(/ness$/, '')
    .replace(/(izing|ized|izes|ize|ism|isms)$/, '').replace(/([^s])s$/, '$1');
  s = s.replace(/(sh|ch|ss|x)e$/, '$1');
  if (/ing$/.test(s) && s.length > 5) s = s.slice(0, -3); else if (/(ed|en)$/.test(s) && s.length > 4) s = s.slice(0, -2); else if (/ly$/.test(s) && s.length > 4) s = s.slice(0, -2);
  s = s.replace(/([bdgklmnprt])\1$/, '$1').replace(/e$/, '');
  return s.length < 3 ? w : s;
}

export function wordsOf(text) {
  return String(text).toLowerCase().replace(/[‘’]/g, "'").split(/[^a-z0-9']+/)
    .map(function (w) { return w.replace(/^'+|'+$/g, ''); }).filter(Boolean);
}

export function fold(s) {
  return String(s).normalize('NFD').replace(/[\u0300-\u036f\u02bb-\u02bf'’‘`]/g, '').toLowerCase();
}

// Damerau-style edit distance, capped at 2: enough for a slip of the finger. Also used by site-search.js.
export function editDist(a, b) { return _editDist(a, b); }
function _editDist(a, b) {
  if (Math.abs(a.length - b.length) > 2) return 3;
  var before = null, prev = [], cur;
  for (var j = 0; j <= b.length; j++) prev[j] = j;
  for (var i = 1; i <= a.length; i++) {
    cur = [i];
    var low = i;
    for (var k = 1; k <= b.length; k++) {
      cur[k] = Math.min(prev[k] + 1, cur[k - 1] + 1, prev[k - 1] + (a[i - 1] === b[k - 1] ? 0 : 1));
      if (before && k > 1 && a[i - 1] === b[k - 2] && a[i - 2] === b[k - 1]) cur[k] = Math.min(cur[k], before[k - 2] + 1);
      if (cur[k] < low) low = cur[k];
    }
    if (low > 2) return 3;
    before = prev; prev = cur;
  }
  return prev[b.length];
}

/* ── The search ────────────────────────────────────────────── */

export function decodeVerseId(id) { return { bookIdx: id >> 16, ch: (id >> 8) & 0xff, v: id & 0xff }; }
function _idOf(b, c, v) { return (b << 16) | (c << 8) | v; }
var TOTAL = 31086;

// A failure worth one more try: the connection's (fetch throws a TypeError) or a body cut short (SyntaxError), not
// an answer from the server such as 404 (the pages' readers throw Error("404")). Also used by site-search.js.
export function retryable(e) { return e instanceof TypeError || e instanceof SyntaxError; }

export function createSearch(getJson) {
  var cache = Object.create(null);
  function get(path) {
    // A file the connection failed to bring (not one the server says is missing) is tried once more after a moment: a
    // missing base file sends the page to read every book (8-16 s on a slow phone), and a passing failure should not.
    if (!cache[path]) cache[path] = Promise.resolve(getJson(path))
      .catch(function (e) { if (!retryable(e)) throw e; return new Promise(function (r) { setTimeout(r, 400); }).then(function () { return getJson(path); }); })
      .catch(function () { delete cache[path]; return null; });
    return cache[path];
  }
  function pieceOf(w) { return /^[a-z]{2}/.test(w) ? w.slice(0, 2) : /^[a-z]/.test(w) ? w[0] + '_' : '0'; }
  // notes-at.json → [kind, bookIdx, ch, from, to] by section number, unpacked once per copy of the file.
  var placesOf = null;
  function notePlaces(d) {
    if (placesOf && placesOf.src === d) return placesOf.list;
    var list = [];
    ((d && d.b) || []).forEach(function (row, b) {
      if (!row) return;
      ['s', 'c'].forEach(function (k, ki) {
        if (!row[ki]) return;
        row[ki].split(';').forEach(function (cs) {
          var at = cs.indexOf(':'), ch = +cs.slice(0, at), es = cs.slice(at + 1).split(',');
          es.forEach(function (e, n) { var p = e.split('-'); list.push([k, b, ch, +p[0], p.length > 1 ? +p[1] : +es[n + 1].split('-')[0] - 1]); });
        });
      });
    });
    placesOf = { src: d, list: list };
    return list;
  }
  // The headings holding any of these stems, in their order. `have` is words.json's list of pieces (null: try each).
  function headRows(stems, have) {
    var ps = [];
    stems.forEach(function (s) { var p = pieceOf(s); if ((!have || have.has(p)) && ps.indexOf(p) === -1) ps.push(p); });
    return Promise.all(ps.map(function (p) { return get('search-index/heads/' + p + '.json'); })).then(function (ds) {
      var rows = Object.create(null);
      ds.forEach(function (d) { if (d && d.s) stems.forEach(function (s) { (d.s[s] || []).forEach(function (i) { rows[i] = d.r[i]; }); }); });
      return Object.keys(rows).map(Number).sort(function (a, b) { return a - b; }).map(function (i) { return rows[i]; });
    });
  }
  function chunk(word) { return get('search-index/BSB/' + pieceOf(word) + '.json').then(function (d) { return (d && d.tokens) || null; }); }
  function spellList(word) { return get('search-index/BSB/spell-' + (/^[a-z]/.test(word) ? word[0] : '0') + '.json').then(function (d) { return (d && d.n) || null; }); }
  // Commentary pieces: the stem's first two letters, one more each time words.json's `notes` names the piece as cut
  // again ("_" past the stem's end). A copy of words.json from an older build may name the wrong cut for one search:
  // the two-letter piece is tried then.
  var noteCut = null, notePieces = null;
  function notes(stem) {
    var k = stem.slice(0, 2);
    while (noteCut && noteCut.has(k) && k.length < 5) { var n = k.length + 1; k = stem.slice(0, n); while (k.length < n) k += '_'; }
    if (notePieces && !notePieces.has(k)) return Promise.resolve(null);   // no commentary piece for these letters
    var read = function (p) { return get('search-index/notes/' + p + '.json'); };
    return read(k).then(function (d) { return d || (k.length > 2 ? read(stem.slice(0, 2)) : null); }).then(function (d) { return (d && d[stem]) || null; });
  }
  // Greek and Hebrew words by their spelling, for a one-word search: search-index/words-all/<letter>.json.
  function spelledWord(f) {
    return /^[a-z]/.test(f) ? get('search-index/words-all/' + f[0] + '.json').then(function (d) { return (d && d[f]) || null; }) : Promise.resolve(null);
  }

  // One word → { verse id: 0–1 }. The word itself 1, another form of it 0.9, a longer word that begins with it 0.3.
  function verseHits(word) {
    return chunk(word).then(function (tokens) {
      if (!tokens) return null;
      var st = stemWord(word), out = Object.create(null), n = 0;
      for (var tok in tokens) {
        var w = tok === word ? 1 : stemWord(tok) === st ? 0.9 : (word.length > 3 && tok.indexOf(word) === 0) ? 0.3 : 0;
        if (!w) continue;
        for (var i = 0, id = 0, list = tokens[tok]; i < list.length; i++) { id += list[i]; if (!(out[id] >= w)) out[id] = w; }
      }
      for (var k in out) if (out[k] >= 0.9) n++;
      return { map: out, n: n };
    });
  }

  function closest(word) {
    if (word.length < 4) return Promise.resolve(null);
    return spellList(word).then(function (counts) {
      var best = null, bestD = 3, bestN = 0;
      for (var tok in counts || {}) {
        var d = _editDist(word, tok), n = counts[tok];
        if (d < bestD || (d === bestD && n > bestN)) { best = tok; bestD = d; bestN = n; }
      }
      // A short word two letters away is another word, not a slip ("agape" is not "agate").
      return best && bestD <= (word.length > 6 ? 2 : 1) ? best : null;
    });
  }

  /* Topics: the longest run of words that is a topic's name wins; then single words, by name, stem or ASKED. */
  function findTopics(all, content, list, bookNames) {
    var bySlug = Object.create(null), out = [], used = Object.create(null);
    list.forEach(function (t) { bySlug[t.s] = t; });
    // Only the plain forms of a word: by stem alone "plans" found the topic PLANE, and "spiritual" SPIRITUALISM.
    function form(w) {
      var f = [w, w.replace(/s$/, ''), w.replace(/es$/, ''), w.replace(/ies$/, 'y'), w + 's', w + 'es', w.replace(/y$/, 'ies'), w.replace(/(ing|ed)$/, ''), w.replace(/(ing|ed)$/, 'e'), w.replace(/e$/, '') + 'ing', w + 'ness'];
      return f.map(function (x) { return bySlug[x]; }).filter(Boolean)[0];
    }
    function add(t, weight, sure) { if (t && !out.some(function (o) { return o.slug === t.s; })) out.push({ slug: t.s, title: t.t, n: t.n || 0, w: weight, sure: !!sure, question: t.q, short: t.a, href: topicHref(t) }); }
    // A written answer says for itself which words ask for it. The rule that uses the most of them wins.
    list.map(function (t) {
      return { t: t, n: Math.max.apply(null, [0].concat((t.k || []).map(function (rule) {
        var words = rule.split(' ');
        return words.every(function (w) { return w.split('|').some(function (x) { return all.indexOf(x) !== -1; }); }) ? words.length : 0;
      }))) };
    }).filter(function (x) { return x.n; }).sort(function (a, b) { return b.n - a.n; }).slice(0, 2)
      .forEach(function (x, i, l) { if (x.n === l[0].n) add(x.t, 1.35, true); });
    var whole = bySlug[all.join('-')];
    if (whole && (whole.n || 0) > 0) { add(whole, 1.2, true); all.forEach(function (w) { used[w] = 1; }); }
    ASKED_TOGETHER.forEach(function (rule) {
      var fits = rule.slice(0, -1).every(function (alts) { return alts.split('|').some(function (w) { return all.indexOf(w) !== -1; }); });
      if (fits) add(bySlug[rule[rule.length - 1]], 1.3, true);
    });
    for (var len = Math.min(5, all.length); len > 1; len--) for (var i = 0; i + len <= all.length; i++) {
      var run = all.slice(i, i + len);
      if (run.some(function (w) { return used[w]; }) || run.every(function (w) { return STOP.has(w); }) || STOP.has(run[0]) || STOP.has(run[len - 1])) continue;
      var t = bySlug[run.join('-')] || bySlug[run.map(function (w) { return w.replace(/'?s$/, ''); }).join('-')];
      if (t) { add(t, 1.1, true); run.forEach(function (w) { used[w] = 1; }); }
    }
    content.forEach(function (c) {
      if (used[c.w] || (c.weak && content.some(function (o) { return !o.weak; }))) return;
      var asked = ASKED[c.w] || ASKED[stemWord(c.w)];
      if (asked) asked.t.forEach(function (s, i) { add(bySlug[s], c.idf * (i ? 0.7 : 1), true); });
      if (asked && asked.t.length) return;
      if (bookNames && bookNames.has(c.w) && !bySlug[c.w]) return;   // "Hebrews" is the letter, not the topic HEBREW
      add(form(c.w), c.idf, content.length === 1);
    });
    return out;
  }

  /**
   * query, { allowed: Set of book numbers or null, books: Set of one-word book names in lower case, parse: ref → {b, ch, v, v2} }
   * → { words, set aside, corrections, related, topics, word, verses: [{id, score, key, all}], notes: [{…section, score}] } or null
   *   when the index cannot be read (offline, or a server without the built files).
   */
  function findAnswers(query, opt) {
    var all = wordsOf(query).filter(function (w) { return w.length > 1 || /\d/.test(w); });
    var content = all.filter(function (w, i) { return !STOP.has(w) && all.indexOf(w) === i; });
    if (!content.length) content = all.filter(function (w, i) { return all.indexOf(w) === i; });   // "I am", "from me"
    if (!content.length) return Promise.resolve(null);
    var res = { query: all, corrections: [], related: [], topics: [], word: null, verses: [], notes: [] };

    return Promise.all([get('search-index/words.json'), get('search-index/topics.json'), get('search-index/fame.json'), get('search-index/notes-at.json')]).then(function (base) {
      var words = base[0] || { key: {} }, topicList = topicsFrom(base[1]), fame = base[2] || [], sections = notePlaces(base[3]);
      var askedSet = null;
      function askedWords() {
        if (!askedSet) { askedSet = Object.create(null); topicList.forEach(function (t) { (t.k || []).forEach(function (rule) { rule.split(/[ |]/).forEach(function (x) { if (x) askedSet[x] = 1; }); }); }); }
        return askedSet;
      }
      noteCut = new Set(words.notes || []); notePieces = words.pieces ? new Set(words.pieces) : null;
      // The heading pieces of the words as typed start now, beside the verses' pieces (a corrected word reads its own later).
      content.forEach(function (w) { var p = pieceOf(stemWord(w)); if (!words.heads || words.heads.indexOf(p) !== -1) get('search-index/heads/' + p + '.json'); });
      function fameOf(id) { var d = decodeVerseId(id), c = fame[d.bookIdx] && fame[d.bookIdx][d.ch - 1]; return c ? parseInt(c[d.v - 1] || '0', 36) / 35 : 0; }

      return Promise.all(content.map(function (w) {
        return Promise.all([verseHits(w), notes(stemWord(w))]).then(function (r) {
          if (!r[0]) return null;
          var f = fold(w);
          return (!words.key[f] && content.length === 1 ? spelledWord(f) : Promise.resolve(null)).then(function (spelled) { return [r, spelled]; });
        }).then(function (rs) {
          if (!rs) return null;
          var r = rs[0], c = { w: w, hits: r[0], notes: r[1], weak: WEAK.has(w) }, f = fold(w);
          var codes = words.key[f] ? words.key[f].c : content.length === 1 ? (words.all && words.all[f]) || rs[1] : null;
          if (codes && c.hits.n <= (words.key[f] ? 3 : 0)) { c.translit = true; res.word = { typed: w, codes: [].concat(codes), refs: (words.key[f] && words.key[f].r) || [], mean: words.key[f] && words.key[f].m, lemma: words.key[f] && words.key[f].l }; return c; }
          if (codes && words.key[f]) res.word = { typed: w, codes: [].concat(codes), refs: [], mean: words.key[f].m, lemma: words.key[f].l, also: true };
          var known = c.hits.n || ASKED[w] || SYNONYMS[w] || (r[1] && r[1].length > 6) || topicList.some(function (t) { return t.s === w || stemWord(t.s) === stemWord(w); }) ||
            askedWords()[w];   // a word a written answer says it is asked by is never "corrected" ("bang" is not a misspelt "bag")
          if (known) return c;
          return closest(w).then(function (to) {
            if (!to) return c;
            res.corrections.push({ from: w, to: to });
            all = all.map(function (x) { return x === w ? to : x; });
            return Promise.all([verseHits(to), notes(stemWord(to))]).then(function (r2) { return { w: to, hits: r2[0], notes: r2[1], weak: WEAK.has(to) }; });
          });
        });
      })).then(function (cs) {
        if (cs.some(function (c) { return !c; })) return null;
        // Other words for the same thing, at part weight.
        return Promise.all(cs.map(function (c) {
          if (c.translit) { c.alts = []; return c; }
          var asked = ASKED[c.w] || ASKED[stemWord(c.w)], alts = ((asked && asked.w) || []).concat(SYNONYMS[c.w] || []);
          alts = alts.filter(function (a, i) { return alts.indexOf(a) === i && stemWord(a) !== stemWord(c.w); }).slice(0, 6);
          if (alts.length) res.related.push({ from: c.w, to: alts });
          return Promise.all(alts.map(function (a) { return Promise.all([verseHits(a), notes(stemWord(a))]); })).then(function (rs) {
            c.alts = rs; c.map = Object.assign(Object.create(null), c.hits.map);
            rs.forEach(function (r) { if (r[0]) for (var id in r[0].map) if (r[0].map[id] >= 0.9 && !(c.map[id] >= 0.6)) c.map[id] = 0.6; });
            return c;
          });
        })).then(function (cs2) {
          cs2.forEach(function (c) {
            var n = c.hits.n || 1;
            c.idf = c.translit ? 1 : Math.max(0.12, Math.min(1, Math.log(TOTAL / n) / Math.log(TOTAL / 8))) * (c.weak && cs2.length > 1 ? 0.35 : 1);
          });
          var text = cs2.filter(function (c) { return !c.translit; });
          res.words = text.map(function (c) { return c.w; });
          res.topics = findTopics(all, text, topicList, opt.books).sort(function (a, b) { return b.w - a.w; }).slice(0, 3);

          var heads = headRows(text.map(function (c) { return stemWord(c.w); }), words.heads ? new Set(words.heads) : null);
          // A written answer's question and short answer, beside its key verses.
          var asked = Promise.all(res.topics.map(function (t) {
            // (Two topics may share a slug: "sin". The written answer is the one marked w.)
            return topicList.some(function (x) { return x.s === t.slug && x.w; }) ? get('search-index/asked/' + t.slug + '.json') : null;
          }));
          return Promise.all([Promise.all(res.topics.map(function (t) { return get('../answers/' + t.slug + '/key.json'); })), heads, asked]).then(function (got) {
            var keys = got[0], headings = got[1];
            res.topics.forEach(function (t, i) { var a = got[2][i]; if (a) { t.question = a.q; t.short = a.a; } });
            var score = Object.create(null), keyOf = Object.create(null), full = text.reduce(function (a, c) { return a + c.idf; }, 0) || 1;
            function add(id, x) { score[id] = (score[id] || 0) + x; }

            // 1. The verse's own words.
            var own = Object.create(null);
            text.forEach(function (c) { for (var id in c.map) own[id] = (own[id] || 0) + c.idf * c.map[id]; });
            for (var id in own) add(id, 1.3 * Math.pow(own[id] / full, 1.6));

            // 2. The topics' key verses. A verse that two of the topics share is more likely to be the answer.
            var topW = res.topics.length ? res.topics[0].w : 1;
            res.topics.forEach(function (t, ti) {
              var k = keys[ti]; if (!k || !k.refs) return;
              k.refs.forEach(function (ref, i) {
                var r = opt.parse(ref); if (!r || !r.v) return;
                var x = (t.w / topW) * (k.p && i < k.p ? 1.25 : 1) * (1 - 0.6 * i / 40), end = Math.min(r.v2 || r.v, r.v + 14);
                for (var v = r.v; v <= end; v++) { var vid = _idOf(r.b, r.ch, v); add(vid, x * (v === r.v ? 1 : 0.5)); if (v === r.v && i < 12) keyOf[vid] = 1; }
              });
            });

            // A passage whose heading holds the words. The whole query in the heading is nearly an answer by itself.
            var stems = text.map(function (c) { return stemWord(c.w); }), headOf = Object.create(null);
            if (stems.length) headings.forEach(function (h) {
              if (opt.allowed && !opt.allowed.has(h[1])) return;
              var best = 0;
              [h[0], h[5]].forEach(function (name) {
                if (!name) return;
                var ws = wordsOf(name).filter(function (w) { return !STOP.has(w); }).map(stemWord), got = 0;
                stems.forEach(function (s, i) { if (ws.indexOf(s) !== -1) got += text[i].idf; });
                var share = got / full, fit = ws.length ? stems.filter(function (s) { return ws.indexOf(s) !== -1; }).length / ws.length : 0;
                if (share > best && share >= 0.6) { best = share; h.fit = fit; }
              });
              if (!best) return;
              var vid = _idOf(h[1], h[2], h[3]), x = (best > 0.98 ? 1.4 : 0.6 * best) * (0.45 + 0.55 * h.fit) * (text.length > 1 || h.fit === 1 ? 1 : 0.35);
              if (!headOf[vid] || headOf[vid].x < x) { headOf[vid] = { title: h[0], to: h[4], x: x }; }
            });
            // Two or more words that are exactly a passage's name ("ten commandments") mean that passage.
            for (var hv in headOf) add(hv, headOf[hv].x * (text.length > 1 && headOf[hv].x > 1.39 ? 3.6 : 1.3));

            // 3. Commentary sections that discuss the words, shared among their verses by how well known each is.
            var sec = Object.create(null);
            text.forEach(function (c) {
              var here = Object.create(null);
              function take(list, w) { for (var i = 0, n = 0; list && i < list.length; i += 1) { n += Math.floor(list[i] / 10); var x = (list[i] % 10) / 9 * w; if (!(here[n] >= x)) here[n] = x; } }
              take(c.notes, 1); c.alts.forEach(function (r) { take(r[1], 0.5); });
              for (var s in here) sec[s] = (sec[s] || 0) + c.idf * here[s];
            });
            var ranked = Object.keys(sec).map(function (s) { return { i: +s, score: sec[s] / full }; }).filter(function (s) { var x = sections[s.i]; return x && (!opt.allowed || opt.allowed.has(x[1])); })
              .sort(function (a, b) { return b.score - a.score; });
            ranked.slice(0, 60).forEach(function (s) {
              var x = sections[s.i], best = 0, vs = [];
              for (var v = x[3]; v <= Math.min(x[4], x[3] + 40); v++) { var vid = _idOf(x[1], x[2], v), f = fameOf(vid) + (own[vid] || 0) / full; vs.push([vid, f]); if (f > best) best = f; }
              vs.forEach(function (p) { add(p[0], 0.55 * s.score * s.score * Math.pow(best ? p[1] / best : 1, 2)); });
            });
            res.notes = ranked.slice(0, 40).map(function (s) { var x = sections[s.i]; return { kind: x[0], bookIdx: x[1], ch: x[2], from: x[3], to: x[4], label: x[5] || '', score: s.score }; });

            // A Greek or Hebrew word: its chosen verses, in their order.
            if (res.word) res.word.refs.forEach(function (ref, i) { var r = opt.parse(ref); if (r) { var vid = _idOf(r.b, r.ch, r.v); add(vid, 3 - i * 0.1); keyOf[vid] = 1; } });

            // A question about Christians or the church is answered first from the New Testament.
            var nt = all.some(function (w) { return /^(christian|christians|church|churches|christianity)$/.test(w); });
            var out = [];
            for (var k2 in score) {
              var n = +k2; if (opt.allowed && !opt.allowed.has(n >> 16)) continue;
              out.push({ id: n, score: score[k2] * (0.6 + 0.8 * fameOf(n)) * (nt && (n >> 16) < 39 ? 0.7 : 1), key: !!keyOf[n], head: headOf[n] && headOf[n].x > 0.5 ? headOf[n] : null, all: text.length > 0 && text.every(function (c) { return c.hits.map[n] >= 0.9; }) });
            }
            out.sort(function (a, b) { return b.score - a.score || a.id - b.id; });
            res.total = Object.keys(own).length;
            // Verses holding every word must reach the phrase check even when their score is low.
            res.verses = out.slice(0, 120).concat(out.slice(120).filter(function (v) { return v.all; }).slice(0, 200));
            res.query = all;
            return res;
          });
        });
      });
    });
  }

  return { findAnswers: findAnswers, get: get };
}

/** How closely a verse's text holds the query: 1 as typed, 0.5 with its words close together in order, else 0. */
export function phraseScore(text, query, content) {
  var t = ' ' + wordsOf(text).join(' ') + ' ', q = ' ' + query.join(' ') + ' ';
  if (query.length > 1 && t.indexOf(q) !== -1) return 1;
  if (content.length < 2) return 0;
  var toks = wordsOf(text).map(stemWord), want = content.map(stemWord), at = -1, first = -1;
  for (var i = 0; i < want.length; i++) { at = toks.indexOf(want[i], at + 1); if (at < 0) return 0; if (!i) first = at; }
  return at - first <= want.length * 3 ? 0.5 : 0;
}

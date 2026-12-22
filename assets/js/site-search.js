/* site-search.js — searches the whole site's documents: answers, topics, Biblepedia, the Library, studies, history,
 * places, lessons and the site's own pages (docs/plans/search-site-wide.md, step 2).
 *
 * Nothing here touches the page, so it also runs under Node (tools/ use it). The caller passes `getJson(path)`, where
 * path is relative to the site's assets folder. The files are written by tools/build-site-index.mjs:
 *   search-index/site/docs.json, split.json, desc/<n>.json, w/<pp>.json (longer prefixes for the pieces split.json names).
 *
 * search(query, { kinds }) → [{ id, k, kind, title, url, work, score }], best first.
 *   kinds: a list of kind codes to keep ('b' Biblepedia …), or null for the whole site.
 *   A document scores by its words' weights times how rare each word is; holding every word of the query counts
 *   most, and a title that holds the query, or begins with it, comes before the rest. The last word may be part
 *   typed ("augus" finds Augustine), so results can show while the reader types.
 * describe(ids) → { id: description } for the documents shown.
 */
'use strict';

import { stemWord, wordsOf, fold } from './search-index.js';
import { STOP } from './search-words.js';

export var KIND_ORDER = ['a', 'b', 's', 'w', 'l', 't', 'e', 'p', 'g', 'x'];

// The site's sections a search can keep to: the Search page's ?in=<key>, and the quick search on a page of the section.
export var SCOPES = {
  biblepedia: { name: 'Biblepedia', kinds: ['b'], paths: ['/biblepedia/'] },
  library: { name: 'the Library', kinds: ['w', 'l'], paths: ['/library/'] },
  answers: { name: 'Answers', kinds: ['a', 't'], paths: ['/answers/'] },
  studies: { name: 'Studies', kinds: ['s'], paths: ['/studies/', '/study-guides/', '/topics/'] },
  history: { name: 'Maps & Timeline', kinds: ['e', 'p'], paths: ['/history/', '/timeline/', '/church-history/', '/maps/'] },
  learn: { name: 'the lessons', kinds: ['g'], paths: ['/learn/'] }
};
export function scopeOf(pathname) {
  for (var k in SCOPES) if (SCOPES[k].paths.some(function (p) { return pathname.indexOf(p) === 0; })) return k;
  return null;
}

export function createSiteSearch(getJson) {
  var cache = Object.create(null), docs = null, split = null, total = 0, stamp = 0, newer = 0;
  function fetchV(p, v) { return Promise.resolve(getJson('search-index/site/' + p + (v ? '?v=' + v : ''))).catch(function () { return null; }); }
  // Every file carries its build's stamp (_v). One that differs from the document list's was cached from another build
  // (the service worker answers from its cache first): it is fetched again under the stamp, which the cache has not
  // seen. A file newer than the list means the list itself is old; search() then reads the list again.
  function get(p) {
    if (!cache[p]) cache[p] = fetchV(p).then(function (d) {
      if (!d || !stamp || d._v === stamp) return d;
      return fetchV(p, stamp).then(function (d2) {
        if (d2 && d2._v > stamp) newer = Math.max(newer, d2._v);
        return d2 && d2._v === stamp ? d2 : d2 || d;
      });
    }).then(function (d) { if (!d) delete cache[p]; return d; });
    return cache[p];
  }
  function take(d) {
    docs = d; stamp = d._v || 0; total = d.d.length;
    docs.low = d.d.map(function (x) { return fold(x[1]); });
  }
  function base() {
    if (docs) return Promise.resolve(docs);
    return get('docs.json').then(function (d) {
      if (!d) return null;
      if (!docs) take(d);
      return get('split.json').then(function (sp) { split = new Set((sp && sp.split) || []); return docs; });
    });
  }
  function piece(stem) {
    var n = 2; while (split.has(stem.slice(0, n).padEnd(n, '_')) && n < 6) n++;
    return get('w/' + stem.slice(0, n).padEnd(n, '_') + '.json');
  }
  // stem → { df, map: {id: weight 0–1} }; a part-typed last word takes the commonest words it begins.
  function postings(stem, partial) {
    return piece(stem).then(function (p) {
      if (!p) return null;
      var keys = p[stem] ? [stem] : [];
      if (partial) keys = keys.concat(Object.keys(p).filter(function (k) { return k !== stem && k.indexOf(stem) === 0; })
        .sort(function (a, b) { return p[b][0] - p[a][0]; }).slice(0, 6));
      if (!keys.length) return null;
      var map = Object.create(null), df = 0;
      keys.forEach(function (k, ki) {
        var l = p[k], id = 0; df = Math.max(df, l[0]);
        for (var i = 1; i < l.length; i += 2) { id += l[i]; var w = l[i + 1] / 99 * (ki ? 0.8 : 1); if (!(map[id] >= w)) map[id] = w; }
      });
      return { df: df, map: map };
    });
  }

  function search(query, opt) {
    opt = opt || {};
    var raw = String(query || '').trim(), partial = !!opt.typing && !/\s$/.test(raw);
    var words = wordsOf(raw).filter(function (w) { return w.length > 1 || /\d/.test(w); });
    var content = words.filter(function (w, i) { return !STOP.has(w) && words.indexOf(w) === i; });
    if (!content.length) content = words.filter(function (w, i) { return words.indexOf(w) === i; });
    if (!content.length) return Promise.resolve([]);
    var keep = opt.kinds ? new Set(opt.kinds) : null;
    return base().then(function (d) {
      if (!d) return null;
      var last = content[content.length - 1];
      return Promise.all(content.map(function (w) {
        var part = partial && w === last && words[words.length - 1] === w;
        return postings(stemWord(w), part).then(function (p) { return p || (part ? null : postings(w, false)); });
      })).then(function (ps) {
        var score = Object.create(null), hits = Object.create(null), n = content.length;
        ps.forEach(function (p) {
          if (!p) return;
          var idf = Math.log(1 + total / (p.df + 1));
          for (var id in p.map) { score[id] = (score[id] || 0) + idf * p.map[id]; hits[id] = (hits[id] || 0) + 1; }
        });
        var q = fold(content.join(' ')), qAll = fold(raw.replace(/["“”]/g, ''));
        // A title holding every word of the query, by its letters: each word begins a word of the title, and only a
        // part-typed last word may stop short ("nicene cr" holds in "Nicene Creed", whose "creed" the index's few
        // commonest "cr" words left out).
        var esc = function (s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); };
        var wordRes = content.map(function (w) { return new RegExp('(^|[^a-z0-9])' + esc(fold(w))); });
        function titleWeight(t) {
          if (t === qAll || t === q) return 3;
          if (t.indexOf(qAll) === 0 || t.indexOf(q) === 0) return 2;
          if (t.indexOf(q) !== -1 || wordRes.every(function (re) { return re.test(t); })) return 1.5;
          return 1;
        }
        function row(i, s, all) {
          var doc = d.d[i];
          return { id: +i, k: doc[0], kind: d.kinds[doc[0]][0], title: doc[1], url: doc[2], work: doc[3] != null ? d.works[doc[3]] : '', score: s, all: all };
        }
        var out = [];
        for (var id in score) {
          var doc = d.d[id]; if (!doc || (keep && !keep.has(doc[0]))) continue;
          var tw = titleWeight(d.low[id]), s = score[id] * (0.35 + 0.65 * Math.pow(hits[id] / n, 2)) * tw;
          out.push(row(id, tw > 1 ? 2 * tw + s : s, hits[id] === n || tw > 1));   // a title match first, then by its words
        }
        // Titles that hold what is typed but whose words the index cut differently, found by their letters.
        if (qAll.length >= 2) {
          for (var i = 0; i < d.low.length; i++) {
            if (score[i] != null || (keep && !keep.has(d.d[i][0]))) continue;
            var w2 = titleWeight(d.low[i]);
            if (w2 > 1) out.push(row(i, 2 * w2, true));
          }
        }
        out.sort(function (a, b) { return (b.all - a.all) || b.score - a.score || a.title.length - b.title.length; });
        if (newer > stamp && !opt.again) {
          // The document list was older than the words: read the current list and search again, once.
          return fetchV('docs.json', newer).then(function (d) {
            if (!d || d._v !== newer) return out;
            cache = Object.create(null); take(d); cache['docs.json'] = Promise.resolve(d); split = null; newer = 0;
            return get('split.json').then(function (sp) { split = new Set((sp && sp.split) || []); return search(query, Object.assign({}, opt, { again: true })); });
          });
        }
        return out;
      });
    });
  }

  function describe(ids) {
    var need = {};
    ids.forEach(function (id) { need[Math.floor(id / 1000)] = 1; });
    return Promise.all(Object.keys(need).map(function (n) { return get('desc/' + n + '.json').then(function (l) { need[n] = l; }); })).then(function () {
      var out = {};
      ids.forEach(function (id) { var l = need[Math.floor(id / 1000)]; out[id] = (l && l.d && l.d[id % 1000]) || ''; });
      return out;
    });
  }

  return { search: search, describe: describe, kinds: function () { return base().then(function (d) { return d && d.kinds; }); } };
}

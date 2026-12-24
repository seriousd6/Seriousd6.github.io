/* site-search.js — searches the whole site's documents: answers, topics, Biblepedia, the Library, studies, history,
 * places, lessons and the site's own pages (docs/plans/search-site-wide.md, step 2).
 *
 * Nothing here touches the page, so it also runs under Node (tools/ use it). The caller passes `getJson(path)`, where
 * path is relative to the site's assets folder. The files are written by tools/build-site-index.mjs:
 *   search-index/site/head.json (kinds, works, each kind's ids, the cut word pieces), d/<kind>.json (one kind's
 *   documents), ds/<n>.json (descriptions, 100 a file), w/<pp>.json (longer prefixes for the pieces head.json names).
 *
 * paths(query, kinds?) → the files a search will read, for a page to fetch early.
 * search(query, { kinds }) → [{ id, k, kind, title, url, work, score }], best first.
 *   kinds: a list of kind codes to keep ('b' Biblepedia …), or null for the whole site.
 *   A document scores by its words' weights times how rare each word is; holding every word of the query counts
 *   most, and a title that holds the query, or begins with it, comes before the rest. The last word may be part
 *   typed ("augus" finds Augustine), so results can show while the reader types.
 * describe(ids) → { id: description } for the documents shown.
 * warm(kinds) starts reading what a search of those kinds (null: all) will need; the search window calls it on opening.
 */
'use strict';

import { stemWord, wordsOf, fold, editDist, retryable } from './search-index.js';
import { STOP } from './search-words.js';

export var KIND_ORDER = ['a', 'b', 's', 'w', 'l', 't', 'e', 'p', 'g', 'x'];

// The site's sections a search can keep to: the Search page's ?in=<key>, and the quick search on a page of the section.
export var SCOPES = {
  biblepedia: { name: 'Biblepedia', kinds: ['a', 'b'], paths: ['/biblepedia/'] },
  library: { name: 'the Library', kinds: ['w', 'l'], paths: ['/library/'] },
  answers: { name: 'Topics', kinds: ['t'], paths: ['/answers/'] },
  studies: { name: 'Studies', kinds: ['s'], paths: ['/studies/', '/study-guides/', '/topics/'] },
  history: { name: 'Maps & Timeline', kinds: ['e', 'p'], paths: ['/history/', '/timeline/', '/church-history/', '/maps/'] },
  learn: { name: 'the lessons', kinds: ['g'], paths: ['/learn/'] }
};
export function scopeOf(pathname) {
  for (var k in SCOPES) if (SCOPES[k].paths.some(function (p) { return pathname.indexOf(p) === 0; })) return k;
  return null;
}

export function createSiteSearch(getJson) {
  var cache = Object.create(null), head = null, headP = null, split = null, total = 0, stamp = 0, newer = 0, forceV = 0, kd = Object.create(null);
  // A file the connection failed to bring is tried once more after a moment, as search-index.js does.
  function fetchV(p, v) {
    var at = 'search-index/site/' + p + (v ? '?v=' + v : '');
    return Promise.resolve(getJson(at)).catch(function (e) { if (!retryable(e)) throw e; return new Promise(function (r) { setTimeout(r, 400); }).then(function () { return getJson(at); }); })
      .catch(function () { return null; });
  }
  // Every file carries its build's stamp (_v). One that differs from head.json's was cached from another build (the
  // service worker answers from its cache first): it is fetched again under the stamp, which the cache has not seen. A
  // file newer than head.json means head.json itself is old; search() then starts again from a fresh head.json.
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
  // head.json: the kinds, the works, each kind's range of ids and the word pieces that were cut again. Small, and read
  // first; the documents of each kind (d/<code>.json) and the word pieces are then read side by side.
  function base() {
    if (head) return Promise.resolve(head);
    if (!headP) headP = fetchV('head.json', forceV).then(function (h) {
      headP = null;
      if (!h || !h.ranges) return null;
      head = h; stamp = h._v || 0; split = new Set(h.split || []); total = 0;
      for (var k in h.ranges) total += h.ranges[k][1];
      return head;
    });
    return headP;
  }
  // The documents of the kinds asked for (all, for the whole site), each with its titles folded for matching.
  function kinds(list) {
    return Promise.all(list.map(function (k) {
      if (kd[k]) return kd[k];
      return get('d/' + k + '.json').then(function (f) {
        // The Library's sections come by work ({ l: [[work id, work, [titles]]] }): each row's address is made here.
        if (f && f.l && !f.d) {
          var rows = [];
          f.l.forEach(function (w) { w[2].forEach(function (t, i) { rows.push([t, '/library/read/?doc=' + w[0] + '&section=' + i, w[1]]); }); });
          f = { d: rows };
        }
        if (!f || !f.d) return null;
        if (!kd[k]) kd[k] = { k: k, first: head.ranges[k][0], d: f.d, low: f.d.map(function (x) { return fold(x[0]); }) };
        return kd[k];
      });
    }));
  }
  function kindOf(id) {
    for (var k in head.ranges) { var r = head.ranges[k]; if (id >= r[0] && id < r[0] + r[1]) return k; }
    return null;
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
  // A word the index does not have, taken as a slip of the finger: the nearest word of its piece (one change, two for
  // a word of seven letters or more), the commonest of the nearest. Two letters swapped near the start would put it in
  // another piece; those pieces are read too. Its documents count a little lower, and it stands for the word in titles.
  // A slip of a little word ("vesre", "bilbe": verse, bible) is dropped like the word itself.
  function near(stem, word) {
    if (stem.length < 4 || /\d/.test(stem)) return Promise.resolve(null);
    if (word.length >= 5) for (var sw of STOP) if (sw.length >= 5 && Math.abs(sw.length - word.length) <= 1 && editDist(word, sw) <= 1) return Promise.resolve({ drop: true, word: sw });
    // The word with two letters swapped, by its stem: "moess" → "moses" → "mos", which the index holds.
    var lw0 = fold(word), swaps = [];
    for (var i = 0; i < lw0.length - 1; i++) if (lw0[i] !== lw0[i + 1]) swaps.push(stemWord(lw0.slice(0, i) + lw0[i + 1] + lw0[i] + lw0.slice(i + 2)));
    var tries = [stem].concat(swaps.slice(0, 5));
    return Promise.all(tries.map(piece)).then(function (ps) {
      // Nearest first; then a word of the same letters (two swapped: "jeus" is "jesu", not "jews"); then the commonest.
      var best = null, bd = 9, bsame = false, bdf = 0, limit = stem.length >= 7 ? 2 : 1, seen = new Set();
      var lw = fold(word), sorted = stem.split('').sort().join(''), sortedW = lw.split('').sort().join('');
      swaps.forEach(function (sw, i) {
        var p = ps[i + 1]; if (i >= 5 || !p || !p[sw] || sw === stem) return;
        if (bd > 1 || (bd === 1 && (!bsame || p[sw][0] > bdf))) { best = sw; bd = 1; bsame = true; bdf = p[sw][0]; }
      });
      ps.forEach(function (p) {
        if (!p || seen.has(p)) return; seen.add(p);
        for (var k in p) {
          // Held against the stem and the word as typed ("moess" is "moses" with two letters swapped).
          if (k === '_v' || Math.abs(k.length - stem.length) > limit && Math.abs(k.length - lw.length) > limit) continue;
          var d = Math.min(editDist(stem, k), editDist(lw, k)); if (d > limit) continue;
          var ks = k.split('').sort().join(''), same = ks === sorted || ks === sortedW;
          if (d < bd || (d === bd && (same && !bsame || same === bsame && p[k][0] > bdf))) { best = k; bd = d; bsame = same; bdf = p[k][0]; }
        }
      });
      if (!best) return null;
      return postings(best, false).then(function (r) {
        if (!r) return null;
        for (var id in r.map) r.map[id] *= 0.9;
        r.fixed = best; return r;
      });
    });
  }
  // Starts reading what a search will need (head.json and the kinds' documents), e.g. when the search window opens,
  // so the files arrive while the reader types.
  function warm(list) {
    return base().then(function (h) { return h && kinds(list ? list.filter(function (k) { return h.ranges[k]; }) : Object.keys(h.ranges)); });
  }

  // The files a search of `query` will read (after head.json, which this reads): every kind's list and its words'
  // pieces, as paths under search-index/site/. A page can start fetching them early and parse them later
  // (search.js does, so the work of reading them does not slow the verses drawn meanwhile).
  function paths(query, kindsWanted) {
    return base().then(function (h) {
      if (!h) return [];
      var ws = wordsOf(String(query || '')).filter(function (w) { return (w.length > 1 || /\d/.test(w)) && !STOP.has(w); });
      var out = Object.keys(h.ranges).filter(function (k) { return !kindsWanted || kindsWanted.indexOf(k) !== -1; }).map(function (k) { return 'd/' + k + '.json'; });
      ws.forEach(function (w) {
        var st = stemWord(w), n = 2; while (split.has(st.slice(0, n).padEnd(n, '_')) && n < 6) n++;
        var pp = 'w/' + st.slice(0, n).padEnd(n, '_') + '.json'; if (out.indexOf(pp) === -1) out.push(pp);
      });
      return out;
    });
  }

  // Forms a stem cannot join to the word the pages use: "when was jesus born" asks for the Birth of Jesus.
  var FORMS = { born: ['birth'], die: ['death', 'martyrdom'], died: ['death', 'martyrdom'], dies: ['death', 'martyrdom'],
    ladder: ['stairway'], weed: ['marijuana'], cannabis: ['marijuana'],
    grieve: ['grief'], grieves: ['grief'], grieved: ['grief'], grieving: ['grief'] };
  // Words that name a kind of page: "ephesians study guide", "greek alphabet lesson". With other words beside
  // them, they are not searched for; that kind's rows holding the other words come first.
  var KIND_WORDS = { study: 's', studies: 's', guide: 's', guides: 's', lesson: 'g', lessons: 'g' };

  function search(query, opt) {
    opt = opt || {};
    var raw = String(query || '').trim(), partial = !!opt.typing && !/\s$/.test(raw);
    var words = wordsOf(raw).filter(function (w) { return w.length > 1 || /\d/.test(w); });
    var content = words.filter(function (w, i) { return !STOP.has(w) && words.indexOf(w) === i; });
    if (!content.length) content = words.filter(function (w, i) { return words.indexOf(w) === i; });
    if (!content.length) return Promise.resolve([]);
    // A last word still being typed: the start of a kind word counts as it ("ephesians study gui"); the start of a
    // little word ("memorize script", "read the bib") is searched but not needed.
    var typed = partial ? content[content.length - 1] : null, optional = null;
    if (typed && typed === words[words.length - 1] && typed.length >= 3 && content.length > 1) {
      var kw = Object.keys(KIND_WORDS).filter(function (k) { return k.indexOf(typed) === 0; })[0];
      if (kw) content[content.length - 1] = kw;
      else for (var sw of STOP) if (sw.length >= 5 && sw.indexOf(typed) === 0) { optional = typed; break; }
    }
    var named = content.filter(function (w) { return KIND_WORDS[w]; }), wanted = null;
    if (named.length && named.length < content.length) {
      wanted = new Set(named.map(function (w) { return KIND_WORDS[w]; }));
      content = content.filter(function (w) { return !KIND_WORDS[w]; });
    }
    // "When did Jerusalem fall", "when was Jesus born": a question about a past date is answered by the History
    // rows that hold its words, before a study of the same passage (2 Kings' "Jerusalem Falls", 2026-12-23).
    var dated = !wanted && /^when (did|was|were)\b/i.test(raw);
    var keep = opt.kinds ? new Set(opt.kinds) : null;
    return base().then(function (h) {
      if (!h) return null;
      var last = content[content.length - 1], ks = Object.keys(h.ranges).filter(function (k) { return !keep || keep.has(k); });
      return Promise.all([kinds(ks), Promise.all(content.map(function (w) {
        var part = partial && w === last && words[words.length - 1] === w;
        var p1 = postings(stemWord(w), part).then(function (p) { return p || (part ? null : postings(w, false)); })
          .then(function (p) { return p || (part ? null : near(stemWord(w), w)); });
        if (!FORMS[w]) return p1;
        // The form's documents join the word's, a little lower: one word of the query, found by either.
        return Promise.all([p1].concat(FORMS[w].map(function (f) { return postings(stemWord(f), false); }))).then(function (all) {
          var a = all[0] || { df: 0, map: {} }, map = Object.assign({}, a.map), df = a.df;
          all.slice(1).forEach(function (b) {
            if (!b) return;
            for (var id in b.map) map[id] = Math.max(map[id] || 0, 0.9 * b.map[id]);
            df = Math.max(df, b.df);
          });
          return df ? { df: df, map: map } : null;
        });
      }))]).then(function (got) {
        var have = got[0].filter(Boolean), ps = got[1], byK = Object.create(null);
        if (ps.some(function (p) { return p && p.drop; })) {
          ps.forEach(function (p, i) { if (p && p.drop) raw = raw.replace(new RegExp('\\b' + content[i] + '\\b', 'i'), p.word); });
          content = content.filter(function (w, i) { return !(ps[i] && ps[i].drop); });
          ps = ps.filter(function (p) { return !(p && p.drop); });
          if (!content.length) return [];
        }
        have.forEach(function (x) { byK[x.k] = x; });
        var optI = optional && content[content.length - 1] === optional ? content.length - 1 : -1;
        var score = Object.create(null), hits = Object.create(null), n = content.length - (optI >= 0 ? 1 : 0);
        ps.forEach(function (p, i) {
          if (!p) return;
          var idf = Math.log(1 + total / (p.df + 1));
          for (var id in p.map) { score[id] = (score[id] || 0) + idf * p.map[id]; if (i !== optI) hits[id] = (hits[id] || 0) + 1; }
        });
        if (optI >= 0) { content = content.slice(0, optI); ps = ps.slice(0, optI); }
        // Words taken as slips stand corrected in the query the titles are held against.
        var fixedAny = ps.some(function (p) { return p && p.fixed; });
        var q = fold(content.map(function (w, i) { return ps[i] && ps[i].fixed || w; }).join(' ')), qAll = wanted || fixedAny ? q : fold(raw.replace(/["“”]/g, ''));
        // A title holding every word of the query, by its letters: each word begins a word of the title, and only a
        // part-typed last word may stop short ("nicene cr" holds in "Nicene Creed", whose "creed" the index's few
        // commonest "cr" words left out).
        var esc = function (s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); };
        // A word of the title begins with the typed word, or is its stem (four letters or more) with a plain ending
        // ("griev" of "grieving" in "grieve", not "memor" of "memorize" in "memorial"), or one of its forms.
        var wordRes = content.map(function (w, i) {
          var fx = ps[i] && ps[i].fixed, st = fold(fx || stemWord(w));
          var alts = [esc(fold(fx || w))].concat(st.length >= 4 && st !== fold(w) ? [esc(st) + '(?:e|es|ed|ing|s|er|ers)?(?![a-z0-9])'] : [], FORMS[w] || []);
          return new RegExp('(^|[^a-z0-9])(' + alts.join('|') + ')');
        });
        // A Library work's author, shown beneath its title, counts with it for holding every word: "calvin institutes".
        // Only a work's: a passage's work ("The Life and Times of Jesus the Messiah") would lift its every passage that
        // holds one more word of the query.
        var worksLow = Object.create(null);
        function under(x, j) { var w = x.k === 'w' ? x.d[j][2] : null; return w == null ? '' : (worksLow[w] != null ? worksLow[w] : (worksLow[w] = fold(h.works[w]))); }
        // A site page named by what is typed ("verse of the day"), or by its start when three words or more are typed
        // ("read the bible"): as if its title.
        // Not when a page's title begins with what was typed: "church history" is the Church History Timeline's, not the
        // History page's, whose description lists it among its tabs.
        var many = qAll.split(' ').length, titled = null;
        function named(x, j) {
          var ns = x.d[j][3]; if (!ns || many < 2) return false;
          if (titled == null) titled = have.some(function (y) { return y.low.some(function (t) { return t.indexOf(qAll) === 0; }); });
          if (titled) return false;
          for (var i = 0; i < ns.length; i++) if (ns[i] === qAll || (many >= 3 && ns[i].indexOf(partial ? qAll : qAll + ' ') === 0)) return true;
          return false;
        }
        // A title that is, or begins, what was typed less its little words ("day" of "verse of the day") is one step
        // short of one that is all of it.
        var cut = q !== qAll;
        // With a word corrected, titles are held against the query by their stems ("apostl creed" is "Apostles' Creed").
        var stemQ = fixedAny ? content.map(function (w, i) { return ps[i] && ps[i].fixed || stemWord(w); }).join(' ') : null;
        function stemsOf(t) { return wordsOf(t).filter(function (w) { return !STOP.has(w); }).map(stemWord).join(' '); }
        function titleWeight(t, u) {
          if (stemQ) { var ts = stemsOf(t); if (ts === stemQ) return 3; if (ts.indexOf(stemQ + ' ') === 0) return 2; }
          if (t === qAll) return 3;
          if (t === q) return cut ? 2 : 3;
          if (t.indexOf(qAll) === 0) return 2;
          if (t.indexOf(q) === 0) return cut ? 1.5 : 2;
          var tu = u ? t + ' ' + u : t;   // the title itself holds one word at least: "confessions" alone lifts no passage of it
          if (t.indexOf(q) !== -1 || (wordRes.every(function (re) { return re.test(tu); }) && wordRes.some(function (re) { return re.test(t); }))) return 1.5;
          return 1;
        }
        function row(x, j, s, all) {
          var doc = x.d[j];
          return { id: x.first + j, k: x.k, kind: h.kinds[x.k][0], title: doc[0], url: doc[1], work: doc[2] != null ? h.works[doc[2]] : '', score: s, all: all,
            asked: !!(all && (wanted ? wanted.has(x.k) : dated && x.k === 'e')) };
        }
        var out = [];
        for (var id in score) {
          var x = byK[kindOf(+id)]; if (!x) continue;   // a kind not kept, or not read
          var j = id - x.first, tw = named(x, j) ? 3 : titleWeight(x.low[j], under(x, j)), s = score[id] * (0.35 + 0.65 * Math.pow(hits[id] / n, 2)) * tw;
          // A title short of the whole query still counts for the words it holds: "Jerusalem Falls" for "when did
          // jerusalem fall to babylon" before the article on Babylon.
          // Not a heading the length of a paragraph, which holds some word of nearly anything.
          if (tw === 1 && n > 1 && x.low[j].length <= 80) { var inT = wordRes.filter(function (re) { return re.test(x.low[j]); }).length; s *= 1 + inT / n; }
          // A History row whose title holds a word of a past-date question counts as holding all of it: an event's short
          // description often lacks a word that a long study page holds ("babylon" of "when did jerusalem fall").
          var dateRow = dated && x.k === 'e' && wordRes.some(function (re) { return re.test(x.low[j]); });
          out.push(row(x, j, tw > 1 ? 2 * tw + s : s, hits[id] === n || tw > 1 || dateRow));   // a title match first, then by its words
        }
        // Titles that hold what is typed but whose words the index cut differently, found by their letters.
        if (qAll.length >= 2) {
          have.forEach(function (x) {
            for (var j = 0; j < x.low.length; j++) {
              if (score[x.first + j] != null) continue;
              var w2 = named(x, j) ? 3 : titleWeight(x.low[j], under(x, j));
              if (w2 > 1) out.push(row(x, j, 2 * w2, true));
            }
          });
        }
        out.sort(function (a, b) { return (b.asked - a.asked) || (b.all - a.all) || b.score - a.score || a.title.length - b.title.length; });
        // Over the whole site, one row for each study guide, its best: a guide's front page, a session and its leader's
        // page all hold its title, and filled the window ("grieving the death of a loved one", Song of Songs, 2026-12-23).
        if (!keep) {
          var guideSeen = Object.create(null);
          out = out.filter(function (r) { var g = /^\/study-guides\/([^/]+)\//.exec(r.url); if (!g) return true; if (guideSeen[g[1]]) return false; guideSeen[g[1]] = 1; return true; });
        }
        if (newer > stamp && !opt.again) {
          // head.json was older than the files it led to: start again from the current one, once.
          forceV = newer; newer = 0; cache = Object.create(null); head = null; kd = Object.create(null);
          return search(query, Object.assign({}, opt, { again: true }));
        }
        return out;
      });
    });
  }

  // Descriptions come in blocks of 100 (ds/<n>.json), so a window of results reads a few small files.
  function describe(ids) {
    var need = {};
    ids.forEach(function (id) { need[Math.floor(id / 100)] = 1; });
    return base().then(function () {
      return Promise.all(Object.keys(need).map(function (n) { return get('ds/' + n + '.json').then(function (l) { need[n] = l; }); }));
    }).then(function () {
      var out = {};
      ids.forEach(function (id) { var l = need[Math.floor(id / 100)]; out[id] = (l && l.d && l.d[id % 100]) || ''; });
      return out;
    });
  }

  return { search: search, describe: describe, warm: warm, paths: paths, kinds: function () { return base().then(function (d) { return d && d.kinds; }); } };
}

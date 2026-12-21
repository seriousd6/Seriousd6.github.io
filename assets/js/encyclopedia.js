/* encyclopedia.js — the reference encyclopedias inside Biblepedia (library plan §5, wave 5) */
'use strict';

// INTENT: Encyclopedias are large (tens of thousands of articles), so each ships as a term
//   index plus gzip shards of ~60 articles (scripts/import-encyclopedias.py writes them and
//   its `check` verifies them). data/encyclopedia/index.json lists the works. Nothing here
//   loads until someone asks: a ?enc= view, a search, or the lookup button on an article.
// CHANGE? Views are plain links (?enc=CODE[&e=ID]) so each article has its own address and
//   works offline from the service worker's per-dataset cache (sw.js `encyclopedia`).
// VERIFY: /biblepedia/?enc=dcb&e=abercius-bp-of-hierapolis opens Wace's article; its
//   cross-references open the named article; /biblepedia/?q=origen lists Wace's "Origenes".

import { escHtml, _resolve, readGzJson } from './core.js';
import { BIBLEPEDIA_URL } from './library.js';
import { wireRefLinks } from './wire.js';

var ENC_URL = _resolve('../../data/encyclopedia/');
var _registry = null;
var _state = {};

export function encLoadRegistry() {
  if (!_registry) {
    _registry = fetch(ENC_URL + 'index.json')
      .then(function (r) { return r.ok ? r.json() : []; })
      .catch(function () { return []; });
  }
  return _registry;
}

function _st(code) {
  if (!_state[code]) _state[code] = { data: null, map: null, loading: null, shards: {} };
  return _state[code];
}

function _work(code) {
  return encLoadRegistry().then(function (reg) {
    for (var i = 0; i < reg.length; i++) if (reg[i].code === code) return reg[i];
    return null;
  });
}

export function encLoad(code) {
  var st = _st(code);
  if (!st.loading) {
    st.loading = fetch(ENC_URL + code + '/index.json')
      .then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
      .then(function (data) {
        st.data = data; st.map = {};
        data.forEach(function (e) { st.map[e.id] = e; e._n = _norm(e.term); });
        return st;
      })
      .catch(function (err) { st.loading = null; return Promise.reject(err); });
  }
  return st.loading;
}

export function encLoadEntry(code, id) {
  return encLoad(code).then(function (st) {
    var e = st.map[id];
    if (!e) return null;
    if (!st.shards[e.s]) {
      st.shards[e.s] = fetch(ENC_URL + code + '/s/' + e.s + '.json.gz')
        .then(function (r) { return r.ok ? readGzJson(r) : Promise.reject(r.status); })
        .catch(function (err) { delete st.shards[e.s]; return Promise.reject(err); });
    }
    return st.shards[e.s].then(function (sh) { return { id: id, term: e.term, html: sh[id] || '' }; });
  });
}

function _norm(s) {
  return (s || '').normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase()
    .replace(/[^a-z0-9]+/g, ' ').trim();
}

export function encHref(code, id) {
  return BIBLEPEDIA_URL + '?enc=' + encodeURIComponent(code) + (id ? '&e=' + encodeURIComponent(id) : '');
}

function _badge(w) {
  return '<span class="bp-enc-badge" style="background:' + escHtml(w.color || '#555') + '">' + escHtml(w.badge) + '</span>';
}

function _crumb(w, term) {
  return '<nav class="bp-breadcrumb">' +
    '<a href="' + escHtml(BIBLEPEDIA_URL) + '">Biblepedia</a>' +
    '<span class="bp-breadcrumb__sep">›</span>' +
    (term
      ? '<a href="' + escHtml(encHref(w.code)) + '">' + escHtml(w.meta) + '</a>' +
        '<span class="bp-breadcrumb__sep">›</span><span>' + escHtml(term) + '</span>'
      : '<span>' + escHtml(w.meta) + '</span>') +
    '</nav>';
}

function _aboutHtml(w) {
  return '<p class="bp-enc-about">' + escHtml(w.perspective) +
    ' <span class="bp-enc-credit">' + escHtml(w.credit) + '</span></p>';
}

// ── Back to our own article ──────────────────────────────────────────────────
// data/encyclopedia/<code>/bp.json (scripts/build-biblepedia-subjects.py) maps an entry to our
// article on the same subject: [id or id#anchor, title]. Our ids are path-safe static pages.
var _bpMaps = {};
function _ourArticle(code, id) {
  if (!_bpMaps[code]) {
    _bpMaps[code] = fetch(ENC_URL + code + '/bp.json')
      .then(function (r) { return r.ok ? r.json() : {}; })
      .catch(function () { return {}; });
  }
  return _bpMaps[code].then(function (m) { return m[id] || null; });
}
function _ourHref(t) {
  var i = t.indexOf('#'), slug = i < 0 ? t : t.slice(0, i), hash = i < 0 ? '' : t.slice(i);
  return (/^[a-z0-9.-]+$/.test(slug) ? BIBLEPEDIA_URL + slug + '/' : BIBLEPEDIA_URL + '?a=' + encodeURIComponent(slug)) + hash;
}

// ── One article ───────────────────────────────────────────────────────────────
export function showEncycArticle(container, code, id) {
  container.innerHTML = '<p class="bp-loading-init">Loading article…</p>';
  _work(code).then(function (w) {
    if (!w) { container.innerHTML = '<p class="bp-loading-init">No such encyclopedia.</p>'; return; }
    return encLoadEntry(code, id).then(function (full) {
      if (!full) { showEncycBrowse(container, code, 'No article "' + id + '" in this work.'); return; }
      document.title = full.term + ' — ' + w.meta + ' — Biblepedia';
      container.innerHTML = _crumb(w, full.term) +
        '<header class="bp-article__header">' +
          '<div class="bp-article__title-row">' +
            '<h1 class="bp-article__title">' + escHtml(full.term) + '</h1>' +
            '<div class="bp-article__badges">' + _badge(w) + '</div>' +
          '</div>' + _aboutHtml(w) +
        '</header>' +
        '<p class="bp-enc-ours" id="bp-enc-ours" hidden></p>' +
        '<div class="bp-enc-body">' + full.html + '</div>' +
        '<div class="bp-enc-also" id="bp-enc-also"></div>';
      wireRefLinks(container.querySelector('.bp-enc-body'));
      container.querySelectorAll('a.enc-xref').forEach(function (a) {
        a.setAttribute('href', encHref(code, a.dataset.id));
      });
      encycLookup(container.querySelector('#bp-enc-also'), full.term, code);
      _ourArticle(code, id).then(function (t) {
        var p = container.querySelector('#bp-enc-ours');
        if (!t || !p) return;
        p.innerHTML = 'Our Biblepedia article: <a href="' + escHtml(_ourHref(t[0])) + '">' + escHtml(t[1]) + '</a>';
        p.hidden = false;
      });
    });
  }).catch(function () {
    container.innerHTML = '<p class="bp-loading-init">Could not load this article.</p>';
  });
}

// ── Browse one work: letter strip + title filter ──────────────────────────────
export function showEncycBrowse(container, code, notice) {
  container.innerHTML = '<p class="bp-loading-init">Loading index…</p>';
  Promise.all([_work(code), encLoad(code)]).then(function (res) {
    var w = res[0], st = res[1];
    if (!w) { container.innerHTML = '<p class="bp-loading-init">No such encyclopedia.</p>'; return; }
    document.title = w.meta + ' — Biblepedia';
    var letters = {};
    st.data.forEach(function (e) {
      var l = _norm(e.term).charAt(0).toUpperCase() || '#';
      (letters[l] = letters[l] || []).push(e);
    });
    var keys = Object.keys(letters).sort();
    container.innerHTML = _crumb(w) +
      '<header class="bp-article__header">' +
        '<div class="bp-article__title-row">' +
          '<h1 class="bp-article__title">' + escHtml(w.title) + '</h1>' +
          '<div class="bp-article__badges">' + _badge(w) + '</div>' +
        '</div>' + _aboutHtml(w) +
        '<p class="bp-enc-count">' + w.count.toLocaleString() + ' articles · ' +
          Math.round(w.words / 1e5) / 10 + ' million words</p>' +
      '</header>' +
      (notice ? '<p class="bp-enc-notice">' + escHtml(notice) + '</p>' : '') +
      '<div class="bp-results-search-row">' +
        '<span class="bp-home__search-icon">🔍</span>' +
        '<input id="bp-enc-filter" type="search" class="bp-home__search" placeholder="Find a title in this work…" autocomplete="off" spellcheck="false" />' +
      '</div>' +
      '<div class="bp-enc-letters">' + keys.map(function (l) {
        return '<button type="button" class="bp-enc-letter" data-l="' + escHtml(l) + '">' + escHtml(l) + '</button>';
      }).join('') + '</div>' +
      '<ul class="bp-enc-list" id="bp-enc-list"></ul>';
    var listEl = container.querySelector('#bp-enc-list');
    function show(items, more) {
      listEl.innerHTML = items.map(function (e) {
        return '<li><a href="' + escHtml(encHref(code, e.id)) + '">' + escHtml(e.term) + '</a></li>';
      }).join('') + (more ? '<li class="bp-enc-more">' + more + ' more — narrow the search</li>' : '');
    }
    function pick(l) {
      container.querySelectorAll('.bp-enc-letter').forEach(function (b) {
        b.classList.toggle('bp-enc-letter--on', b.dataset.l === l);
      });
      show(letters[l] || []);
    }
    container.querySelectorAll('.bp-enc-letter').forEach(function (b) {
      b.addEventListener('click', function () { pick(b.dataset.l); });
    });
    var filt = container.querySelector('#bp-enc-filter'), timer;
    filt.addEventListener('input', function () {
      clearTimeout(timer);
      timer = setTimeout(function () {
        var q = _norm(filt.value);
        if (q.length < 2) { pick(keys[0]); return; }
        var hits = _match(st.data, q);
        show(hits.slice(0, 300), Math.max(0, hits.length - 300));
      }, 150);
    });
    pick(keys[0]);
  }).catch(function () {
    container.innerHTML = '<p class="bp-loading-init">Could not load this encyclopedia.</p>';
  });
}

// Titles containing q, those starting with it first.
function _match(data, q) {
  var a = [], b = [];
  data.forEach(function (e) {
    var i = e._n.indexOf(q);
    if (i === 0) a.push(e); else if (i > 0) b.push(e);
  });
  return a.concat(b);
}

// ── Biblepedia home: the list of works ────────────────────────────────────────
export function fillEncycHome(el) {
  if (!el) return;
  encLoadRegistry().then(function (reg) {
    if (!reg.length) return;
    el.innerHTML = '<section class="bp-enc-home">' +
      '<h2 class="bp-enc-home__title">Reference encyclopedias</h2>' +
      '<p class="bp-enc-home__sub">Church history, theology and biography, beyond the Bible dictionaries.</p>' +
      '<div class="bp-enc-home__list">' + reg.map(function (w) {
        return '<a class="bp-enc-home__item" href="' + escHtml(encHref(w.code)) + '">' + _badge(w) +
          '<span class="bp-enc-home__name">' + escHtml(w.meta) + '</span>' +
          '<span class="bp-enc-home__count">' + w.count.toLocaleString() + ' articles</span></a>';
      }).join('') + '</div></section>';
  });
}

// ── Biblepedia search: titles from every encyclopedia ─────────────────────────
export function encycSearchHtml(query) {
  var q = _norm(query);
  if (q.length < 2) return Promise.resolve('');
  return encLoadRegistry().then(function (reg) {
    return Promise.all(reg.map(function (w) {
      return encLoad(w.code).then(function (st) { return { w: w, hits: _match(st.data, q) }; },
                                  function () { return { w: w, hits: [] }; });
    }));
  }).then(function (groups) {
    groups = groups.filter(function (g) { return g.hits.length; });
    if (!groups.length) return '';
    var n = groups.reduce(function (t, g) { return t + g.hits.length; }, 0);
    return '<div class="bp-enc-results">' +
      '<h3 class="bp-results-group-head">In the reference encyclopedias ' +
        '<span class="bp-results-group-count">(' + n + ')</span></h3>' +
      groups.map(function (g) {
        return '<div class="bp-enc-results__work">' + _badge(g.w) +
          '<span class="bp-enc-results__name">' + escHtml(g.w.meta) + '</span></div>' +
          '<ul class="bp-enc-list">' + g.hits.slice(0, 25).map(function (e) {
            return '<li><a href="' + escHtml(encHref(g.w.code, e.id)) + '">' + escHtml(e.term) + '</a></li>';
          }).join('') +
          (g.hits.length > 25 ? '<li class="bp-enc-more"><a href="' + escHtml(encHref(g.w.code)) + '">' +
            (g.hits.length - 25) + ' more in this work</a></li>' : '') + '</ul>';
      }).join('') + '</div>';
  });
}

// ── On an article: the same subject in the encyclopedias, on request ──────────
// Matches the whole title, or the name before a comma or bracket ("Origenes, known as Origen").
export function encycLookup(el, term, exceptCode) {
  if (!el) return;
  encLoadRegistry().then(function (reg) {
    reg = reg.filter(function (w) { return w.code !== exceptCode; });
    if (!reg.length) return;
    el.innerHTML = '<button type="button" class="bp-enc-lookup">Look up “' + escHtml(term) +
      '” in the reference encyclopedias</button><div class="bp-enc-lookup__out"></div>';
    var out = el.querySelector('.bp-enc-lookup__out');
    el.querySelector('.bp-enc-lookup').addEventListener('click', function (ev) {
      ev.target.disabled = true;
      out.innerHTML = '<p class="bp-loading-init">Looking…</p>';
      var key = _norm(term), head = _norm(term.split(/[,(]/)[0]);
      Promise.all(reg.map(function (w) {
        return encLoad(w.code).then(function (st) {
          return { w: w, hits: st.data.filter(function (e) {
            return e._n === key || _norm(e.term.split(/[,(]/)[0]) === head;
          }) };
        }, function () { return { w: w, hits: [] }; });
      })).then(function (groups) {
        groups = groups.filter(function (g) { return g.hits.length; });
        out.innerHTML = groups.length ? groups.map(function (g) {
          return '<div class="bp-enc-results__work">' + _badge(g.w) +
            '<span class="bp-enc-results__name">' + escHtml(g.w.meta) + '</span></div><ul class="bp-enc-list">' +
            g.hits.slice(0, 20).map(function (e) {
              return '<li><a href="' + escHtml(encHref(g.w.code, e.id)) + '">' + escHtml(e.term) + '</a></li>';
            }).join('') + '</ul>';
        }).join('') : '<p class="bp-enc-notice">No article of that title. Try Biblepedia\'s search for partial matches.</p>';
      });
    });
  });
}

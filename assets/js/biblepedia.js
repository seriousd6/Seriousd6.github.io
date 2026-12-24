/* biblepedia.js — Wiki-type Bible reference page */
'use strict';

import {
  escHtml,
  _smithLoad, _smithData, _smithMap, _smithLoadEntry,
  _isbeLoad, _isbeData, _isbeMap, _isbeLoadEntry,
  _hitchLoad, _hitchData, _hitchMap,
  _torreyLoad, _torreyMap,
  _resolve, READER_URL, MAPS_URL
} from './core.js';
import {
  _dictLoad, _dictData, _dictMap,
  _dictLoadEntry,
  _naveLoad, _naveData, _naveMap,
  BIBLEPEDIA_URL
} from './library.js';
import { wireRefLinks } from './wire.js';
import { loadBPTag } from './bp-lite.js';
import { createSiteSearch } from './site-search.js';
import { versesHtml, wireVerses } from './bp-verses.js';
import { showEncycArticle, showEncycBrowse, fillEncycHome, encycLookup, encLoadRegistry, encHref } from './encyclopedia.js';
import { findPick, findMatches } from './bp-find.js';
import { KL as L } from './kbs-map.js';
import { addBaseMap } from './base-map.js';

// ── Constants ─────────────────────────────────────────────────────────────────

var DICT_VIDX_URL     = _resolve('../../data/dictionary/verse-index/');
var BP_ARTICLES_URL   = _resolve('../../data/biblepedia/articles/');
var BP_IDX_URL        = _resolve('../../data/biblepedia/index.json');
var BP_DG_THUMBS     = _resolve('../../data/biblepedia/diagrams/thumbs/');   // the browse page's pictures (scripts/diagrams/thumbs.mjs)
var BP_STRONGS_URL    = _resolve('../../data/biblepedia/strongs/');
var BP_LINKS_URL      = _resolve('../../data/biblepedia/links.json');
// Reader page for full library texts; article JSONs carry library_refs:[{id,title,author,type}]
// for works/authors that exist in the Library (creeds, councils, church-father writings).
var BP_ANSWERS_URL    = _resolve('../bp-answers.json');
var LIBRARY_READ_URL  = _resolve('../../library/read/');
// Group registry: {groups:[{id,name,members:[articleId…]}]}. One source of truth for the
// bidirectional group↔member relationship — the group article authors a link_table, while each
// member article shows a "Member of" backlink computed from here (e.g. jesus-christ → The Trinity).
var BP_GROUPS_URL     = _resolve('../../data/biblepedia/groups.json');
var _bpGroupsCache    = null;
function _bpGroupsLoad() {
  if (!_bpGroupsCache) {
    _bpGroupsCache = fetch(BP_GROUPS_URL)
      .then(function (r) { return r.ok ? r.json() : { groups: [] }; })
      .catch(function () { return { groups: [] }; });
  }
  return _bpGroupsCache;
}

// Motif registry: a CROSS-CUTTING imagery/typology overlay keyed by EXISTING article id. It never
// recategorizes an article (Adam stays a Person, Exodus an Event) — it adds a secondary "Motif ·
// <Family>" badge, a Quick Info row, and (for types) a "Fulfilled in" panel. Shape: { families:{id:
// {name,order,blurb}}, modes:{id:label}, motifs:{ articleId:{ family, modes[], gloss,
// typology?:{shadow,fulfillment,fulfilled_in,refs[]} } } }. Built by /tmp/build_motifs.py; see
// working/MOTIFS_DESIGN.md. The build versions its cache by itself.
var BP_MOTIFS_URL   = _resolve('../../data/biblepedia/motifs.json');
var _bpMotifsCache  = null;
function _bpMotifsLoad() {
  if (!_bpMotifsCache) {
    _bpMotifsCache = fetch(BP_MOTIFS_URL)
      .then(function (r) { return r.ok ? r.json() : { motifs: {}, families: {}, modes: {} }; })
      .catch(function () { return { motifs: {}, families: {}, modes: {} }; });
  }
  return _bpMotifsCache;
}

// Region registry: anchor-region aggregation keyed by an article id (category=regions). Shape:
// { regions: { <id>: { name, kind:power|land|sub-region, blurb, map_region|null, focus:[lat,lon,zoom],
// powers[], places[], events:[{id, at|coords}], people[] } } }. Drives the Regions browse, the hero
// map (place + event markers), and the reverse "In the region" backlink on member articles. Source of
// truth: data/biblepedia/regions.json. The build versions its cache by itself.
var BP_REGIONS_URL  = _resolve('../../data/biblepedia/regions.json');
var _bpRegionsCache = null;
function _bpRegionsLoad() {
  if (!_bpRegionsCache) {
    _bpRegionsCache = fetch(BP_REGIONS_URL)
      .then(function (r) { return r.ok ? r.json() : { regions: {} }; })
      .catch(function () { return { regions: {} }; });
  }
  return _bpRegionsCache;
}

// INTENT: Reverse index { memberArticleId → [{id,name,role}] } so a member article (a place/event/
//   person) can show which region(s) it belongs to. Built once from the registry; role lets the
//   backlink read naturally ("place in", "event in", "figure of").
// CHANGE? Roles come from which list (places/events/people) the id appears in; if you add a member
//   list to the registry schema, extend the three forEach blocks here.
function _bpRegionsByMember(data) {
  var idx = {};
  var regions = (data && data.regions) || {};
  var add = function (mid, rid, name, role) {
    if (!mid) return;
    (idx[mid] = idx[mid] || []).push({ id: rid, name: name, role: role });
  };
  Object.keys(regions).forEach(function (rid) {
    var r = regions[rid];
    (r.places || []).forEach(function (p) { add(p, rid, r.name, 'place'); });
    (r.events || []).forEach(function (e) { add(e && e.id, rid, r.name, 'event'); });
    (r.people || []).forEach(function (p) { add(p, rid, r.name, 'person'); });
  });
  return idx;
}

// Place coordinates for the "Location" mini-map on place articles. Built by
// scripts/build-place-coords.py from OpenBible.info data: { places: { slug: {lat,lon,conf,
// name,source,alts?,region?} } }. conf = identified | disputed | region; an absent slug means
// the place has no known location (no map shown).
var BP_PLACECOORDS_URL = _resolve('../../data/maps/place-coords.json');
// INTENT: One lazy session-cached fetch of the place→coordinate map; only requested when a
//   place article actually renders (most articles aren't places), keeping other pages lean.
// CHANGE? Shape is { places: {…} } produced by scripts/build-place-coords.py — re-run that and
//   the build versions its cache by itself. Resolves to the inner `places` object.
// VERIFY: Open ?a=jerusalem → Network shows one place-coords.json fetch; ?a=jesus-christ (a
//   concept) triggers NO such fetch.
var _placeCoords = null;
function _placeCoordsLoad() {
  if (!_placeCoords) {
    _placeCoords = fetch(BP_PLACECOORDS_URL)
      .then(function (r) { return r.ok ? r.json() : { places: {} }; })
      .then(function (d) { return (d && d.places) || {}; })
      .catch(function () { return {}; });
  }
  return _placeCoords;
}

// The location maps draw with our own map engine (kbs-map.js), imported above as L.

var VIDX_CACHE = {};

// ── Link graph (precomputed connections, built by scripts/build-biblepedia-links.py) ──
// INTENT: One lazy fetch of the whole link graph; powers the Connections sidebar with typed,
//   weighted neighbours + a backlink ("Referenced by N") count, replacing the old verse-only
//   "Related Articles". Cached for the session; degrades to {} so callers can fall back.
// CHANGE? links.json shape: { links: { id: { indeg, conn:[[neighborId, weight, basis]] } } }.
//   Rebuild it (build-biblepedia-links.py) whenever article intros/key_refs change.
// VERIFY: Open an article → Network shows one links.json fetch; the Connections panel lists
//   neighbours grouped by category. Block links.json → panel falls back to verse-based related.
var _bpLinks = null, _bpLinksLoading = null;
function _bpLinksLoad() {
  if (_bpLinks) return Promise.resolve(_bpLinks);
  if (_bpLinksLoading) return _bpLinksLoading;
  _bpLinksLoading = fetch(BP_LINKS_URL)
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (d) { _bpLinks = (d && d.links) ? d : { links: {} }; return _bpLinks; })
    .catch(function () { _bpLinks = { links: {} }; return _bpLinks; });
  return _bpLinksLoading;
}

// ── Search dropdown state ─────────────────────────────────────────────────────

var _srDrop        = null;   // currently-open dropdown element
var _docListenOnce = false;  // whether the global mousedown handler is registered
var _searchToken   = 0;      // incremented on every _showSearchResults call to cancel stale renders

var CATEGORY_TILES = [
  { id: 'people',   label: 'People',   icon: '<svg class="bp-cat-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx=\"12\" cy=\"8\" r=\"3.5\"/><path d=\"M5 20a7 7 0 0 1 14 0\"/></svg>', desc: 'Biblical figures & patriarchs' },
  { id: 'places',   label: 'Places',   icon: '<svg class="bp-cat-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d=\"M12 21s-6-5.3-6-10a6 6 0 0 1 12 0c0 4.7-6 10-6 10z\"/><circle cx=\"12\" cy=\"11\" r=\"2\"/></svg>', desc: 'Cities, lands & geography' },
  { id: 'regions',  label: 'Regions',  icon: '<svg class="bp-cat-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d=\"M3 7l6-3 6 3 6-3v13l-6 3-6-3-6 3zM9 4v13M15 7v13\"/></svg>', desc: 'Lands & powers, with maps' },
  { id: 'concepts', label: 'Concepts', icon: '<svg class="bp-cat-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d=\"M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15.5H6.5A2.5 2.5 0 0 0 4 21z\"/><path d=\"M4 18.5A2.5 2.5 0 0 1 6.5 16H20\"/></svg>', desc: 'Doctrine, themes & objects' },
  { id: 'names',    label: 'Names',    icon: '<svg class="bp-cat-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d=\"M4 20l1-4L16.5 4.5a2.1 2.1 0 0 1 3 3L8 19z\"/><path d=\"M13 8l3 3\"/></svg>',  desc: 'Etymology of Biblical names' },
  { id: 'events',   label: 'Events',   icon: '<svg class="bp-cat-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d=\"M13 3L5 13h5l-1 8 8-10h-5z\"/></svg>', desc: 'Key events & episodes' },
  { id: 'father',   label: 'Church Fathers', icon: '<svg class="bp-cat-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d=\"M12 3v4M10 5h4M6 21v-8l6-4 6 4v8M6 21h12M10 21v-4h4v4\"/></svg>', desc: 'Voices of the historic church' },
  { id: 'commentator', label: 'Commentators', icon: '<svg class="bp-cat-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d=\"M4 20l1-4L16.5 4.5a2.1 2.1 0 0 1 3 3L8 19z\"/><path d=\"M13 8l3 3\"/></svg>', desc: 'Classic Bible commentators' }
];

// Special browse views (not real categories): curated cross-cuts surfaced as home tiles and
// routed through _showCategory → _showAnchors / _showGroups.
var SPECIAL_TILES = [
  { id: 'anchors', label: 'Anchors', icon: '<svg class="bp-cat-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx=\"12\" cy=\"5\" r=\"2\"/><path d=\"M12 7v14M5 12H3a9 9 0 0 0 18 0h-2M12 21a9 9 0 0 1-9-9M12 21a9 9 0 0 0 9-9\"/></svg>', desc: 'The major people, places & concepts', special: true },
  { id: 'groups',  label: 'Groups',  icon: '<svg class="bp-cat-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d=\"M3 6a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z\"/><path d=\"M3 10h18\"/></svg>', desc: 'The Twelve, the kings, the tribes…',  special: true },
  { id: 'motifs',  label: 'Motifs',  icon: '<svg class="bp-cat-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d=\"M20 6c-5 0-8 3-9 7l-5-2-3 2 5 4c1 3 4 4 7 4 5 0 7-6 7-11z\"/><path d=\"M16 9h.01\"/></svg>', desc: 'Imagery, metaphor & types of Christ', special: true },
  { id: 'diagrams', label: 'Diagrams', icon: '<svg class="bp-cat-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><rect x=\"9\" y=\"3\" width=\"6\" height=\"4\" rx=\"1\"/><rect x=\"3\" y=\"17\" width=\"6\" height=\"4\" rx=\"1\"/><rect x=\"15\" y=\"17\" width=\"6\" height=\"4\" rx=\"1\"/><path d=\"M12 7v5M6 17v-5h12v5\"/></svg>', desc: 'Family trees, plans & timelines', special: true }
];

// Questions (the written answers, plan Step 14) are pages of their own under /biblepedia/q/, not a category of
// index.json: the home shows their tile first, and ?cat=questions goes to the list.
var QUESTIONS_URL = _resolve('../../biblepedia/q/');
var QUESTIONS_TILE = { id: 'questions', label: 'Questions', href: QUESTIONS_URL, special: true, desc: 'Answers to what people ask, from Scripture',
  icon: '<svg class="bp-cat-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M9.5 9.2a2.6 2.6 0 0 1 5 .9c0 1.8-2.5 2.3-2.5 3.9M12 17.3h.01\"/></svg>' };

var FEATURED_SLUGS = ['jerusalem', 'covenant', 'atonement', 'faith', 'prayer', 'grace', 'messiah'];

var RECENT_KEY = 'bsw_bp_recent';
var RECENT_MAX = 8;

// ── BP index (powers home, browse, search, and quick-info) ───────────────────

var _bpIdxData    = null;
var _bpIdxMap     = null;    // id → entry
var _bpIdxLoading = null;

// ── What an article page brings with it ─────────────────────────────────────────
// INTENT: A pre-rendered /biblepedia/<id>/ page carries its own index entry, its row of the link
//   graph and its Nave's topics (#bp-page-data, written by src/pages/biblepedia/[slug]). With
//   the tag index (/assets/bp-tag.json: every id, term, category, redirect, alias; the term
//   layer loads it anyway) that is all the article view needs. Before, every article fetched
//   index.json, links.json and nave.json: 1.1 MB compressed for a 4 KB page.
// CHANGE? The full index is still what _bpIdxLoad() gives: only the slow article path and the Nave's
//   topic view call it now (home, lists, search and in-page moves use _bpTagIdx / _bpIdxLoadFor), and
//   it replaces the light data when it arrives. A field read here
//   from ANOTHER entry must be in bp-tag.json (tools/build-assets.mjs).
// VERIFY: open /biblepedia/jerusalem/ with the cache empty: no index.json, links.json or
//   nave.json request; Connections and the Nave's section are there. Type in the search, open a
//   list, move to another article: still no index.json (a move fetches <id>/data.json).
var _bpPage;   // undefined: not read yet; null: none on this page
function _bpPageData(slug) {
  if (_bpPage === undefined) {
    _bpPage = null;
    var el = document.getElementById('bp-page-data');
    if (el) { try { _bpPage = JSON.parse(el.textContent); } catch (e) { _bpPage = null; } }
  }
  if (_bpPage && _bpPage.entry && _bpPage.entry.id === slug) return _bpPage;
  return _bpPages[slug] || null;
}

// Another article's page data, for a move to it inside the open page: /biblepedia/<id>/data.json
// (src/pages/biblepedia/[slug]/data.json.js, the same data its page carries inline; about 1 KB compressed).
var _bpPages = {};
function _bpPageFetch(slug) {
  var have = _bpPageData(slug);
  if (have) return Promise.resolve(have);
  return fetch(_resolve('../../biblepedia/' + encodeURIComponent(slug) + '/data.json'))
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (d) { if (d && d.entry && d.entry.id === slug) _bpPages[slug] = d; return _bpPages[slug] || null; })
    .catch(function () { return null; });
}

// The light index: bp-tag.json (every id, term, category, redirect, alias and name-meaning flag, no
// descriptions; 52 KB compressed, and most pages have it already). Home, lists and title search need no
// more. A description comes from _bpBriefs, an article's own entry from its page data.
var _bpTagIdxLoading = null;
// Whether the index in memory carries the w (word data) marks: the light files do; the full index does not.
var _bpWordsSrc = null, _bpWordsFlag = false;
function _bpIntroHeadings(html) {   // as src/pages/biblepedia/[slug]/index.astro introHeadings: h3 under h1 → h2 that looks like h3
  if (!html || /<h2[\s>]/.test(html)) return html;
  return html.replace(/<h3(\s[^>]*)?>/g, function (m, a) { return '<h2 class="bp-intro-h"' + (a || '') + '>'; }).replace(/<\/h3>/g, '</h2>');
}
function _bpIdxFlagsWords() {
  if (_bpWordsSrc !== _bpIdxData) { _bpWordsSrc = _bpIdxData; _bpWordsFlag = !!(_bpIdxData && _bpIdxData.some(function (e) { return e.w; })); }
  return _bpWordsFlag;
}

function _bpTagIdx() {
  if (_bpIdxLoading) return _bpIdxLoading;
  if (_bpTagIdxLoading) return _bpTagIdxLoading;
  _bpTagIdxLoading = loadBPTag().then(function (tag) {
    if (_bpIdxLoading) return _bpIdxLoading;          // the full index was asked for meanwhile
    if (!tag || !tag.length) return _bpIdxLoad();
    _bpIdxData = tag.slice();
    _bpIdxMap  = {};
    _bpIdxData.forEach(function (e) { _bpIdxMap[e.id] = e; });
  }, function () { return _bpIdxLoad(); });
  return _bpTagIdxLoading;
}

// The index an article needs: the light index with the article's own full entry in it (from its page
// data). Falls back to the full index when the article has no page data (no article file, or an id that
// gets no page) or it cannot be fetched.
function _bpIdxLoadFor(slug) {
  if (_bpIdxLoading) return _bpIdxLoading;
  return _bpTagIdx().then(function () {
    if (_bpIdxLoading) return _bpIdxLoading;
    var s = slug;
    for (var hop = 0; hop < 6 && _bpIdxMap[s] && _bpIdxMap[s].redirect && _bpIdxMap[_bpIdxMap[s].redirect]; hop++) s = _bpIdxMap[s].redirect;
    var e = _bpIdxMap[s];
    if (!e || !e.has_article) return _bpIdxLoad();
    if ('brief' in e || 'key_refs' in e) return;     // already the full entry
    return _bpPageFetch(s).then(function (page) {
      if (_bpIdxLoading) return _bpIdxLoading;
      if (!page) return _bpIdxLoad();
      var i = _bpIdxData.indexOf(_bpIdxMap[s]);
      if (_bpIdxMap[s].w) page.entry.w = 1;   // the light entry's word-data mark carries over
      if (i >= 0) _bpIdxData[i] = page.entry;
      _bpIdxMap[s] = page.entry;
    });
  });
}

// Descriptions of the entries in view: { id: brief }. From the entry when the full index is loaded,
// else from assets/bp-brief/<first two letters of the id>.json (tools/build-assets.mjs), about 1 KB each.
var _bpBriefFiles = {};
function _bpBriefKey(id) { return String(id).slice(0, 2).padEnd(2, '_'); }
function _bpBriefs(ids) {
  var files = {};
  ids.forEach(function (id) {
    var e = _bpIdxMap && _bpIdxMap[id], k = _bpBriefKey(id);
    if (e && e.brief || files[k]) return;
    if (!_bpBriefFiles[k]) {
      _bpBriefFiles[k] = fetch(_resolve('../bp-brief/' + k + '.json'))
        .then(function (r) { return r.ok ? r.json() : null; })
        .catch(function () { return null; })
        .then(function (d) { if (!d) delete _bpBriefFiles[k]; return d || {}; });
    }
    files[k] = _bpBriefFiles[k];
  });
  var ks = Object.keys(files);
  return Promise.all(ks.map(function (k) { return files[k]; })).then(function (got) {
    var byKey = {};
    ks.forEach(function (k, i) { byKey[k] = got[i]; });
    var out = {};
    ids.forEach(function (id) {
      var e = _bpIdxMap && _bpIdxMap[id];
      out[id] = (e && e.brief) || (byKey[_bpBriefKey(id)] || {})[id] || '';
    });
    return out;
  });
}

function _bpIdxLoad() {
  if (_bpIdxLoading) return _bpIdxLoading;
  _bpIdxLoading = fetch(BP_IDX_URL)
    .then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
    .then(function (data) {
      _bpIdxData = data;
      _bpIdxMap  = {};
      data.forEach(function (e) { _bpIdxMap[e.id] = e; });
    })
    .catch(function () { _bpIdxData = []; _bpIdxMap = {}; });
  return _bpIdxLoading;
}

// ── Entry point ───────────────────────────────────────────────────────────────

export function initBiblepediaPage() {
  var container = document.getElementById('bp-container');
  if (!container) return;
  // Moving between articles, lists and searches inside the page pushes the address (_bpGo), so
  // Back/Forward, reload, sharing and the tab title follow what is on screen. Back re-renders
  // from the address, exactly as a first load would.
  if (!_bpPopBound) {
    _bpPopBound = true;
    window.addEventListener('popstate', function () {
      // A change of #hash alone (an in-page link) is not a new view.
      if (window.location.pathname + window.location.search === _bpRouted) return;
      _bpRoute(container); window.scrollTo(0, 0);
    });
  }
  _wireSearchBar(container);
  _bpRoute(container);
}

// The same search bar on a page that is not the Biblepedia view (the Question pages, which load
// entries/generic.js and import this on the bar's first focus or keystroke): the dropdown works
// as on Biblepedia, and choosing a result or pressing Enter opens its address.
export function wireBpBar() {
  var bar = document.getElementById('bp-bar-q');
  if (!bar) return;
  if (!document.querySelector('link[href="/assets/css/biblepedia.css"]')) {
    var l = document.createElement('link');
    l.rel = 'stylesheet'; l.href = '/assets/css/biblepedia.css';
    document.head.appendChild(l);
  }
  _wireSearchBar(null);
  if (document.activeElement === bar) bar.dispatchEvent(new Event('focus'));   // it loaded on that focus
  if (bar.value.trim().length >= 2) bar.dispatchEvent(new Event('input'));
}

// The search bar at the top of every Biblepedia page (src/components/BpSearchBar.astro): typing shows
// the dropdown, Enter opens the results in place, Escape closes the dropdown. Its value is the query
// on the results page and empty elsewhere (_bpRoute).
function _wireSearchBar(container) {
  var bar = document.getElementById('bp-bar-q');
  if (!bar || bar._bpWired) return;
  bar._bpWired = true;
  _ensureDocListener();
  var timer;
  bar.addEventListener('input', function () {
    clearTimeout(timer);
    var q = bar.value.trim().toLowerCase();
    if (q.length < 2) { _closeDrop(); return; }
    timer = setTimeout(function () {
      _bpTagIdx().then(function () { if (bar.value.trim().toLowerCase() === q) _showSearchDropdown(bar, container, q); });
    }, 150);
  });
  bar.addEventListener('keydown', function (e) { if (e.key === 'Escape') _closeDrop(); });
  // On the first focus, start reading what the dropdown will need, so it arrives while the reader types.
  bar.addEventListener('focus', function () {
    _bpTagIdx();
    try { _bpSiteSearch().warm(['a', 'b']); } catch (err) { /* the search reads them itself */ }
  }, { once: true });
  // Enter opens the article whose title is exactly what was typed ("trinity" → Trinity), as the
  // dropdown shows it first; any other query opens the results (UX review mockup F).
  bar.form.addEventListener('submit', function (e) {
    var q = bar.value.trim();
    e.preventDefault();
    _closeDrop();
    if (q.length < 2) return;
    _bpTagIdx().then(function () {
      var m = _bpExact(q);
      _bpGo(container, m ? _bpArticleUrl(m.redirect || m.id) : BIBLEPEDIA_URL + '?q=' + encodeURIComponent(q));
    }, function () { _bpGo(container, BIBLEPEDIA_URL + '?q=' + encodeURIComponent(q)); });
  });
}

// The title match that is exactly the query (folded: case and accents ignored), else null.
function _bpExact(q) {
  var m = _searchTitleMatches(q)[0];
  return m && _bpFold(m.term) === _bpFold(q) ? m : null;
}

var _bpPopBound = false, _bpRouted = '';

// The address of an article: the static page /biblepedia/<id>/ for a canonical article whose id
// is path-safe, else ?a=<id>. An alias goes to its canonical article (and umbrella section).
function _bpArticleUrl(slug) {
  var anchor = '', e = _bpIdxMap && _bpIdxMap[slug];
  for (var hop = 0; hop < 6 && e && e.redirect && _bpIdxMap[e.redirect]; hop++) {
    if (e.anchor) anchor = e.anchor;
    slug = e.redirect; e = _bpIdxMap[slug];
  }
  var path = (e && e.has_article !== false && /^[a-z0-9.-]+$/.test(slug))
    ? BIBLEPEDIA_URL + slug + '/'
    : BIBLEPEDIA_URL + '?a=' + encodeURIComponent(slug);
  return path + (anchor ? '#' + anchor : '');
}

// Navigate inside Biblepedia: set the address (push, or replace while typing), then render it.
function _bpGo(container, url, replace) {
  // A page outside the Biblepedia view (a Question page, wireBpBar) has no container: open the address.
  if (!container) { window.location.href = url; return; }
  try {
    if (url !== window.location.href) history[replace ? 'replaceState' : 'pushState'](null, '', url);
  } catch (err) { window.location.href = url; return; }
  _bpRoute(container);
  if (!replace) window.scrollTo(0, 0);
}

// A link that navigates in place, but still opens in a new tab on Ctrl/Cmd/Shift/middle click.
function _bpWireLinks(root, selector, container) {
  root.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest(selector);
    if (!a || !root.contains(a) || ev.defaultPrevented || ev.button !== 0 ||
        ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
    ev.preventDefault();
    _bpGo(container, a.href);
  });
}

function _bpSetTitle(text) {
  document.title = (text ? text + ' — ' : '') + 'Biblepedia — Kingdom Bible Study';
}

function _bpRoute(container) {
  _bpRouted = window.location.pathname + window.location.search;
  var params   = new URLSearchParams(window.location.search);
  // The search bar holds the query on the results page and is empty on every other view.
  var barEl = document.getElementById('bp-bar-q');
  if (barEl && document.activeElement !== barEl) barEl.value = params.get('q') || '';
  // Reference encyclopedias (encyclopedia.js): ?enc=CODE browses a work, &e=ID opens an article.
  var encCode  = params.get('enc');
  if (encCode) {
    if (params.get('e')) showEncycArticle(container, encCode, params.get('e'));
    else showEncycBrowse(container, encCode);
    return;
  }
  // A topic of Nave's or Torrey's topical Bible: ?nave=SLUG / ?torrey=SLUG (old /dictionary/ links land here).
  if (params.get('nave') || params.get('torrey')) {
    _showTopic(container, params.get('nave') ? 'nave' : 'torrey', params.get('nave') || params.get('torrey'));
    return;
  }
  var slug     = (params.get('a') || params.get('entry') || '').toLowerCase().replace(/\s+/g, '-');
  // Static article pages (Phase 4): /biblepedia/<slug>/ is pre-rendered at build
  // time; detect the path and enhance it exactly like the ?a= flow (the client
  // render replaces the static DOM with the enriched view).
  if (!slug) {
    var cleanPath = window.location.pathname.replace(/\/index\.html$/, '/');
    var pathMatch = cleanPath.match(/\/biblepedia\/([a-z0-9.-]+)\/$/);
    if (pathMatch) slug = pathMatch[1];
  }
  var query    = params.get('q') || '';
  var category = params.get('cat') || '';

  if (slug) {
    _showArticle(container, slug);
  } else if (query) {
    _bpSetTitle('Search: ' + query);
    _showSearchResults(container, query);
  } else if (category) {
    var tile = CATEGORY_TILES.find(function (c) { return c.id === category; });
    _bpSetTitle(tile ? tile.label : '');
    _showCategory(container, category);
  } else {
    _bpSetTitle('');
    _showHome(container);
  }
}

// ── Home view ─────────────────────────────────────────────────────────────────

function _showHome(container) {
  var recent   = _getRecent();
  var featured = FEATURED_SLUGS[new Date().getDay() % FEATURED_SLUGS.length];

  container.innerHTML =
    '<div class="bp-home">' +
      '<div class="bp-home__header">' +
        '<h1 class="bp-home__title">Biblepedia</h1>' +
        '<p class="bp-home__sub" id="bp-home-count">Articles on Biblical people, places, concepts, and topics</p>' +
      '</div>' +
      (recent.length ? _recentHtml(recent) : '') +
      '<div class="bp-category-tiles" id="bp-cat-tiles">' +
        [QUESTIONS_TILE].concat(CATEGORY_TILES, SPECIAL_TILES).map(function (c) {
          return '<a class="bp-category-tile' + (c.special ? ' bp-category-tile--special' : '') +
              '" href="' + escHtml(c.href || BIBLEPEDIA_URL + '?cat=' + c.id) + '">' +
            '<span class="bp-category-tile__icon">' + c.icon + '</span>' +
            '<span class="bp-category-tile__label">' + escHtml(c.label) + '</span>' +
            '<span class="bp-category-tile__count">' + escHtml(c.desc) + '</span>' +
          '</a>';
        }).join('') +
      '</div>' +
      // Drawn with the page, its description's two lines kept: arriving later it pushed the A–Z list down.
      '<div id="bp-featured-wrap">' +
        '<div class="bp-featured">' +
          '<p class="bp-featured__label">Featured Article</p>' +
          '<p class="bp-featured__title">' + escHtml(featured.charAt(0).toUpperCase() + featured.slice(1).replace(/-/g, ' ')) + '</p>' +
          '<p class="bp-featured__excerpt"></p>' +
          '<a class="bp-featured__link" href="' + escHtml(BIBLEPEDIA_URL + '?a=' + encodeURIComponent(featured)) + '">Read article →</a>' +
        '</div>' +
      '</div>' +
      '<div id="bp-enc-home"></div>' +
      '<div id="bp-alpha-wrap">' +
        '<p class="bp-loading-init">Loading A–Z index…</p>' +
      '</div>' +
    '</div>';

  fillEncycHome(container.querySelector('#bp-enc-home'));

  _bpTagIdx().then(function () {
    // AUD-23: report the real article count (rounded down to the nearest 100) instead of
    // a hardcoded, inflated figure that disagreed with the index and the page meta tag.
    var countEl = container.querySelector('#bp-home-count');
    if (countEl && _bpIdxData && _bpIdxData.length) {
      // Articles only: another name that points to an article is not an article of its own.
      var real = _bpIdxData.filter(function (e) { return e.has_article && !e.redirect; }).length;
      var rounded = Math.floor(real / 100) * 100;
      countEl.textContent = rounded.toLocaleString() + '+ articles on Biblical people, places, concepts, and topics';
    }
    var featuredWrap = container.querySelector('#bp-featured-wrap');
    if (featuredWrap) {
      var entry = _bpIdxMap && _bpIdxMap[featured];
      if (entry) featuredWrap.querySelector('.bp-featured__title').textContent = entry.term;
      _bpBriefs([featured]).then(function (b) { featuredWrap.querySelector('.bp-featured__excerpt').textContent = b[featured] || ''; });
    }
    _renderAlphaStrip(container.querySelector('#bp-alpha-wrap'), container);
  });
}

function _recentHtml(recent) {
  return '<div class="bp-recent">' +
    '<p class="bp-recent__label">Recently viewed</p>' +
    '<div class="bp-recent__chips">' +
    recent.map(function (r) {
      return '<a class="bp-recent__chip" href="' +
        escHtml(_bpArticleUrl(r.slug)) + '">' +
        escHtml(r.term) + '</a>';
    }).join('') +
    '</div></div>';
}

function _renderAlphaStrip(wrapper, container) {
  if (!wrapper) return;
  // UX-18: _bpIdxLoad resolves to [] on fetch failure; show an explicit message instead of
  // an empty A–Z grid (which looked like the page silently broke).
  if (!_bpIdxData || !_bpIdxData.length) {
    wrapper.innerHTML = '<p class="bp-loading-init">Couldn’t load the Biblepedia index. ' +
      'Check your connection and reload the page.</p>';
    return;
  }
  var byl     = _buildOmniByLetter();
  var letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('');

  var html =
    '<div class="bp-alpha" id="bp-alpha">' +
    letters.map(function (l) {
      var has = byl[l] && byl[l].length > 0;
      return '<button type="button" class="bp-alpha-btn' + (!has ? ' bp-alpha-btn--empty" disabled aria-disabled="true' : '') +
        '" data-letter="' + l + '">' + l + '</button>';
    }).join('') +
    '</div>' +
    '<div id="bp-alpha-results"></div>';

  wrapper.innerHTML = html;

  wrapper.querySelectorAll('.bp-alpha-btn:not(.bp-alpha-btn--empty)').forEach(function (btn) {
    btn.addEventListener('click', function () {
      wrapper.querySelectorAll('.bp-alpha-btn').forEach(function (b) {
        b.classList.toggle('bp-alpha-btn--active', b === btn);
      });
      var items = byl[btn.dataset.letter] || [];
      _renderBrowseList(wrapper.querySelector('#bp-alpha-results'), items, container);
    });
  });

  var firstBtn = wrapper.querySelector('.bp-alpha-btn:not(.bp-alpha-btn--empty)');
  if (firstBtn) firstBtn.click();
}

// ── Category view ─────────────────────────────────────────────────────────────

function _showCategory(container, cat) {
  if (cat === 'groups')  { _showGroups(container);  return; }
  if (cat === 'anchors') { _showAnchors(container); return; }
  if (cat === 'motifs')  { _showMotifs(container);  return; }
  if (cat === 'diagrams') { _showDiagrams(container); return; }
  if (cat === 'questions') { window.location.replace(QUESTIONS_URL); return; }
  // 'regions' IS a real category (articles carry category=regions), but it gets a custom
  // registry-driven browse (grouped by kind, with member counts) instead of the generic A–Z list.
  if (cat === 'regions') { _showRegions(container); return; }
  var info = CATEGORY_TILES.find(function (c) { return c.id === cat; });
  if (!info) { _bpGo(container, BIBLEPEDIA_URL, true); return; }

  container.innerHTML =
    '<nav class="bp-breadcrumb">' +
      '<a href="' + escHtml(BIBLEPEDIA_URL) + '">Biblepedia</a>' +
      '<span class="bp-breadcrumb__sep">›</span>' +
      '<span>' + escHtml(info.label) + '</span>' +
    '</nav>' +
    '<div class="bp-browse-header">' +
      '<h1>' + info.icon + ' ' + escHtml(info.label) + '</h1>' +
    '</div>' +
    // The list draws into its own box: given the container, it replaced the breadcrumb and title too.
    '<div id="bp-alpha-results"><p class="bp-loading-init">Loading…</p></div>';

  _bpTagIdx().then(function () {
    var items = _getItemsByCategory(cat);
    var loadingEl = container.querySelector('.bp-loading-init');
    if (loadingEl) loadingEl.remove();
    _renderBrowseList(container, items, container, true);
  });
}

// ── Groups view (browse all curated groups) ───────────────────────────────────
// INTENT: A home "Groups" tile lands here — every group from groups.json as a card linking to its
//   hub article, with each member linked directly so the reader can dive in from the overview.
function _showGroups(container) {
  container.innerHTML =
    '<nav class="bp-breadcrumb">' +
      '<a href="' + escHtml(BIBLEPEDIA_URL) + '">Biblepedia</a>' +
      '<span class="bp-breadcrumb__sep">›</span><span>Groups</span>' +
    '</nav>' +
    '<div class="bp-browse-header"><h1>🗂 Groups</h1></div>' +
    '<p class="bp-browse-sub">Sets of related articles — the Twelve Apostles, the kings, the tribes, ' +
      'and more. Open a group, or jump straight to a member.</p>' +
    '<p class="bp-loading-init">Loading…</p>';

  Promise.all([_bpGroupsLoad(), _bpTagIdx()]).then(function (res) {
    var groups = ((res[0] && res[0].groups) || []).slice().sort(function (a, b) {
      return (b.members || []).length - (a.members || []).length;
    });
    var loadingEl = container.querySelector('.bp-loading-init');
    if (loadingEl) loadingEl.remove();

    var html = '<div class="bp-groups-grid">';
    groups.forEach(function (g) {
      var members = (g.members || []).map(function (mid) {
        var e = _bpIdxMap && _bpIdxMap[mid];
        var name = (e && e.term) || mid.replace(/-/g, ' ');
        return '<a class="wiki-link" href="' + escHtml(BIBLEPEDIA_URL + '?a=' +
          encodeURIComponent(mid)) + '">' + escHtml(name) + '</a>';
      }).join('');
      html += '<div class="bp-group-card">' +
        '<a class="bp-group-card__title" href="' + escHtml(BIBLEPEDIA_URL + '?a=' +
          encodeURIComponent(g.id)) + '">' + escHtml(g.name) + '</a>' +
        '<span class="bp-group-card__count">' + (g.members || []).length + ' members</span>' +
        '<div class="bp-group-card__members">' + members + '</div>' +
      '</div>';
    });
    html += '</div>';
    container.insertAdjacentHTML('beforeend', html);
  });
}

// ── Diagrams view (browse every diagram) ──────────────────────────────────────
// INTENT: A home "Diagrams" tile lands here. Three doors, chosen in the address as dv (David approved, 2026-12-23):
//   "By book" (dv=books): the 66 books in Bible order, each opening its page /biblepedia/books/<book>/, which draws the
//   book's shape and poster and lists every other drawing of it. "By subject" (the default): the hand-made diagrams in
//   diagrams/index.json "catalog" by section and period (the Bible story, Teaching, Words and passages), narrowed by a
//   search box (titles, blurbs, the articles each opens in, Bible books), six type chips and a Bible-book filter.
//   "Explorers" (dv=explore): the interactive tools. The books' own shapes and posters ("Book by book") stay out of the
//   subject list unless the reader searches, picks a book or the "Book shapes and posters" chip. Choosing one opens the
//   viewer, ?cat=diagrams&d=ID, drawn with the same renderer the articles use, with previous and next inside the current
//   filter. The filters ride in the address (dq, df, db), so Back, reload and sharing keep them. Old links,
//   ?cat=diagrams#diagram-ID, open the viewer. The sections, periods and families are set in
//   scripts/build-biblepedia-diagrams.py (PERIODS, FAMILY).
var DG_FAMILIES = [
  { id: 'tree',    label: 'Family trees',            icon: '<rect x="9" y="3" width="6" height="4" rx="1"/><rect x="3" y="17" width="6" height="4" rx="1"/><rect x="15" y="17" width="6" height="4" rx="1"/><path d="M12 7v5M6 17v-5h12v5"/>' },
  { id: 'time',    label: 'Timelines',               icon: '<path d="M3 4v16"/><rect x="5" y="5" width="10" height="3" rx="1"/><rect x="8" y="10.5" width="12" height="3" rx="1"/><rect x="5" y="16" width="7" height="3" rx="1"/>' },
  { id: 'place',   label: 'Maps and buildings',      icon: '<rect x="3.5" y="3.5" width="17" height="17" rx="1"/><path d="M3.5 12h9v8.5M12.5 3.5V8"/>' },
  { id: 'compare', label: 'Comparisons and tables',  icon: '<rect x="3" y="4" width="7.5" height="16" rx="1"/><rect x="13.5" y="4" width="7.5" height="16" rx="1"/><path d="M5.5 9h2.5M5.5 13h2.5M16 9h2.5M16 13h2.5"/>' },
  { id: 'teach',   label: 'Teaching pictures',       icon: '<rect x="3" y="4" width="8" height="7" rx="1"/><rect x="13" y="4" width="8" height="7" rx="1"/><rect x="3" y="13" width="8" height="7" rx="1"/><rect x="13" y="13" width="8" height="7" rx="1"/>' },
  { id: 'book',    label: 'Book shapes and posters', icon: '<path d="M3 5.5c3-1.2 6-1 9 1 3-2 6-2.2 9-1v13c-3-1.2-6-1-9 1-3-2-6-2.2-9-1z"/><path d="M12 6.5v13"/>' }
];
var DG_OLD_FAMILY = { plan: 'place', wheel: '' };          // the five chips before 2026-12-23, for old ?df= links
var DG_DOORS = [['books', 'By book'], ['', 'By subject'], ['explore', 'Explorers']];
function _dgIcon(fam) {
  var f = DG_FAMILIES.find(function (x) { return x.id === fam; }) || DG_FAMILIES[3];
  return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + f.icon + '</svg>';
}
function _dgState() {
  var p = new URLSearchParams(window.location.search);
  var f = p.get('df') || '';
  if (f in DG_OLD_FAMILY) f = DG_OLD_FAMILY[f];
  var v = p.get('dv') || '';
  return { q: p.get('dq') || '', f: f, b: p.get('db') || '', d: p.get('d') || '', v: v === 'books' || v === 'explore' ? v : '' };
}
function _dgUrl(st, id) {
  return BIBLEPEDIA_URL + '?cat=diagrams' + (st.v && !id ? '&dv=' + st.v : '') + (st.q ? '&dq=' + encodeURIComponent(st.q) : '') + (st.f ? '&df=' + encodeURIComponent(st.f) : '') +
    (st.b ? '&db=' + encodeURIComponent(st.b) : '') + (id ? '&d=' + encodeURIComponent(id) : '');
}
function _dgFold(t) { return String(t || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); }
function _dgArticleName(a) { var e = _bpIdxMap && _bpIdxMap[a]; return (e && e.term) || a.replace(/-/g, ' '); }
// The subject list leaves the books' own shapes and posters out until the reader asks for them.
function _dgPool(catalog, st) {
  var bookSec = catalog.bookSection;
  return (st.q || st.b || st.f === 'book') ? catalog : catalog.filter(function (c) { return c.section !== bookSec; });
}
function _dgFilter(catalog, st) {
  var words = _dgFold(st.q).split(/\s+/).filter(Boolean);
  return _dgPool(catalog, st).filter(function (c) {
    if (st.f && c.family !== st.f) return false;
    if (st.b && (c.books || []).indexOf(st.b) < 0) return false;
    if (!words.length) return true;
    if (!c._text) c._text = _dgFold([c.title, c.blurb, c.kind, c.period, (c.books || []).join(' '), (c.articles || []).map(_dgArticleName).join(' ')].join(' '));
    return words.every(function (w) { return c._text.indexOf(w) >= 0; });
  });
}
function _dgSlug(t) { return 'dgp-' + _dgFold(t).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }
function _dgThumb(id, fam) {
  return '<span class="bp-dgx-thumb" aria-hidden="true"><img class="is-light" src="' + BP_DG_THUMBS + escHtml(id) + '.webp" alt="" loading="lazy" width="320" height="200">' +
    '<img class="is-dark" src="' + BP_DG_THUMBS + escHtml(id) + '-dark.webp" alt="" loading="lazy" width="320" height="200">' +
    (fam ? '<span class="bp-dgx-icon">' + _dgIcon(fam) + '</span>' : '') + '</span>';
}

function _showDiagrams(container) {
  _bpSetTitle('Diagrams');
  container.innerHTML =
    '<nav class="bp-breadcrumb">' +
      '<a href="' + escHtml(BIBLEPEDIA_URL) + '">Biblepedia</a>' +
      '<span class="bp-breadcrumb__sep">›</span><span>Diagrams</span>' +
    '</nav>' +
    '<p class="bp-loading-init">Loading…</p>';

  Promise.all([import('./biblepedia-diagrams.js'), _bpTagIdx()]).then(function (res) {
    var dg = res[0];
    return dg.loadBrowse().then(function (ix) {
      var catalog = (ix && ix.catalog) || [];
      if (!catalog.length) {
        container.querySelector('.bp-loading-init').textContent = 'No diagrams could be loaded.';
        return;
      }
      catalog.bookSection = ix.bookSection || '';
      catalog.bookDoors = ix.books || [];
      var st = _dgState();
      var m = /^#diagram-(.+)$/.exec(window.location.hash || '');
      if (m && !st.d) {                                      // an old link: open that diagram in the viewer
        st.d = decodeURIComponent(m[1]);
        try { history.replaceState(null, '', _dgUrl(st, st.d)); _bpRouted = window.location.pathname + window.location.search; } catch (err) { /* keep going */ }
      }
      if (st.d) _dgViewer(container, dg, catalog, st);
      else _dgList(container, catalog, st);
    });
  }).catch(function () {
    var loadingEl = container.querySelector('.bp-loading-init');
    if (loadingEl) loadingEl.textContent = 'The diagrams could not be loaded.';
  });
}

// The "By book" door: Old and New Testament shelves of book tiles, each its shape in small.
function _dgBooksHtml(catalog) {
  var doors = catalog.bookDoors, books = BIBLEPEDIA_URL + 'books/';
  var shelf = function (t, name) {
    return '<h3 class="bp-dgx-section">' + name + '</h3><ul class="bp-dgx-books">' + doors.filter(function (b) { return b.t === t; }).map(function (b) {
      return '<li><a class="bp-dgx-bookdoor" href="' + escHtml(books + b.id + '/') + '">' + _dgThumb(b.zoom) +
        '<span class="bp-dgx-title">' + escHtml(b.name) + '</span>' +
        '<span class="bp-dgx-bookn">' + (b.n ? b.n + ' more drawing' + (b.n > 1 ? 's' : '') : 'Its shape and poster') + '</span></a></li>';
    }).join('') + '</ul>';
  };
  return '<p class="bp-dgx-lead">Each book on its own page: its shape drawn, its place in the whole Bible, and every other drawing that reads it. ' +
    '<a href="' + escHtml(books) + '">Books on one page</a> has each book’s setting in a line.</p>' +
    shelf('OT', 'Old Testament') + shelf('NT', 'New Testament');
}
// The "Explorers" door: the tools a reader works with, not a picture to look at.
function _dgExploreHtml(st) {
  var tools = [
    { href: BIBLEPEDIA_URL + 'crossrefs/', thumb: 'cross-reference-arcs', title: 'Cross-references, explored',
      text: 'Pick a book, then a verse or another book: every cross-reference both ways, down to the verse, with quotations, prophecies and types marked.' },
    { href: _dgUrl({}, 'people-network'), thumb: 'people-network', title: 'Who appears with whom', wire: true,
      text: 'Pick a person and see who shares the most verses with them; tap a name to move them to the middle and walk the web.' },
    { href: BIBLEPEDIA_URL.replace(/biblepedia\/$/, 'history/'), title: 'Maps and timeline',
      text: 'Bible and church history on a timeline, the Bible’s places on maps, and a map that moves through the centuries.' }
  ];
  return '<p class="bp-dgx-lead">Tools to work with rather than pictures to look at.</p><ul class="bp-dgx-list bp-dgx-tools">' + tools.map(function (t) {
    return '<li><a class="bp-dgx-item' + (t.wire ? ' bp-dgx-wire' : '') + '" href="' + escHtml(t.href) + '">' +
      (t.thumb ? _dgThumb(t.thumb) : '<span class="bp-dgx-icon">' + _dgIcon('place') + '</span>') +
      '<span class="bp-dgx-text"><span class="bp-dgx-title">' + escHtml(t.title) + '</span><span class="bp-dgx-blurb">' + escHtml(t.text) + '</span></span></a></li>';
  }).join('') + '</ul>';
}

function _dgList(container, catalog, st) {
  var books = [];                                            // Bible books in canonical order (the catalog keeps that order per diagram)
  var bookCount = {};
  catalog.forEach(function (c) { (c.books || []).forEach(function (b) { if (!bookCount[b]) { bookCount[b] = 0; books.push(b); } bookCount[b]++; }); });
  books.sort(function (x, y) { return _dgCanon(x) - _dgCanon(y); });
  var famCount = {};
  catalog.forEach(function (c) { famCount[c.family] = (famCount[c.family] || 0) + 1; });
  var subjects = _dgPool(catalog, {}).length;

  var loadingEl = container.querySelector('.bp-loading-init');
  if (loadingEl) loadingEl.remove();
  container.insertAdjacentHTML('beforeend',
    '<div class="bp-browse-header"><h1>' + SPECIAL_TILES.find(function (t) { return t.id === 'diagrams'; }).icon + ' Diagrams</h1></div>' +
    '<p class="bp-browse-sub">Family trees, maps, timelines and teaching pictures drawn from the text of Scripture. Open a book, browse by subject, or use an explorer.</p>' +
    '<input type="search" class="bp-dgx-search" placeholder="Search every drawing: a name, a place, a topic" aria-label="Search the diagrams" value="' + escHtml(st.q) + '">' +
    '<nav class="bp-dgx-doors" aria-label="Ways in">' + DG_DOORS.map(function (d) {
      var n = d[0] === 'books' ? catalog.bookDoors.length + ' books' : d[0] === 'explore' ? '3 tools' : subjects + ' drawings';
      return '<a class="bp-dgx-door" data-v="' + d[0] + '" href="' + escHtml(_dgUrl({ v: d[0] })) + '">' + escHtml(d[1]) + ' <span>' + n + '</span></a>';
    }).join('') + '</nav>' +
    '<div class="bp-dgx-panel" data-v="books" hidden>' + _dgBooksHtml(catalog) + '</div>' +
    '<div class="bp-dgx-panel" data-v="explore" hidden>' + _dgExploreHtml(st) + '</div>' +
    '<div class="bp-dgx-panel" data-v="">' +
    '<div class="bp-dgx-bar">' +
      '<select class="bp-dgx-book" aria-label="Bible book"><option value="">Any book of the Bible</option>' +
        books.map(function (b) { return '<option value="' + escHtml(b) + '"' + (b === st.b ? ' selected' : '') + '>' + escHtml(b) + ' (' + bookCount[b] + ')</option>'; }).join('') +
      '</select>' +
      '<div class="bp-dgx-chips" role="group" aria-label="Kind of diagram">' +
        '<button type="button" class="bp-dgx-chip" data-f="" aria-pressed="' + (!st.f) + '">All <span>' + subjects + '</span></button>' +
        DG_FAMILIES.map(function (f) {
          return '<button type="button" class="bp-dgx-chip" data-f="' + f.id + '" aria-pressed="' + (st.f === f.id) + '">' + _dgIcon(f.id) + escHtml(f.label) + ' <span>' + (famCount[f.id] || 0) + '</span></button>';
        }).join('') +
      '</div>' +
    '</div>' +
    '<p class="bp-dgx-count" aria-live="polite"></p>' +
    '<nav class="bp-dgx-jump" aria-label="Periods"></nav>' +
    '<div class="bp-dgx-results"></div></div>');

  var input = container.querySelector('.bp-dgx-search'), sel = container.querySelector('.bp-dgx-book');
  var out = container.querySelector('.bp-dgx-results'), count = container.querySelector('.bp-dgx-count'), jump = container.querySelector('.bp-dgx-jump');
  var keep = function () {                                    // the filters into the address, without a new history entry
    try { history.replaceState(null, '', _dgUrl(st)); _bpRouted = window.location.pathname + window.location.search; } catch (err) { /* ignore */ }
  };
  var door = function () {
    container.querySelectorAll('.bp-dgx-door').forEach(function (a) {
      if (a.getAttribute('data-v') === st.v) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
    container.querySelectorAll('.bp-dgx-panel').forEach(function (p) { p.hidden = p.getAttribute('data-v') !== st.v; });
  };
  var render = function () {
    var hits = _dgFilter(catalog, st), html = '', jumps = [], section = null, period = null;
    hits.forEach(function (c) {
      if (c.section !== section) {
        html += (period === null ? '' : '</ul>') + '<h3 class="bp-dgx-section">' + escHtml(c.section) + '</h3>';
        section = c.section; period = null;
      }
      if (c.period !== period) {
        html += (period === null ? '' : '</ul>') + '<h4 class="bp-dgx-period" id="' + _dgSlug(c.period) + '">' + escHtml(c.period) + '</h4><ul class="bp-dgx-list">';
        jumps.push(c.period);
        period = c.period;
      }
      html += '<li><a class="bp-dgx-item" data-id="' + escHtml(c.id) + '" href="' + escHtml(_dgUrl(st, c.id)) + '">' +
        (c.thumb ? _dgThumb(c.id, c.family) : '<span class="bp-dgx-icon">' + _dgIcon(c.family) + '</span>') + '<span class="bp-dgx-text">' +
        '<span class="bp-dgx-title">' + escHtml(c.title) + '</span>' +
        '<span class="bp-dgx-blurb">' + escHtml(c.blurb) + '</span>' +
        '<span class="bp-dgx-kind">' + escHtml(c.kind) + '</span></span></a></li>';
    });
    if (period !== null) html += '</ul>';
    out.innerHTML = html || '<p class="bp-dgx-empty">No diagram matches. <button type="button" class="bp-dgx-clear">Clear the search and filters</button></p>';
    var filtered = st.q || st.f || st.b;
    count.innerHTML = (filtered ? hits.length + ' found' : subjects + ' drawings by subject; each book’s shape and poster are under By book') +
      (filtered && hits.length ? ' · <button type="button" class="bp-dgx-clear">Clear</button>' : '');
    jump.innerHTML = jumps.length > 1 ? jumps.map(function (j) { return '<a href="#' + _dgSlug(j) + '">' + escHtml(j) + '</a>'; }).join('') : '';
  };
  var timer = null;
  input.addEventListener('input', function () {
    clearTimeout(timer);
    timer = setTimeout(function () {
      st.q = input.value.trim();
      if (st.q && st.v) { st.v = ''; door(); }                  // a search shows its results, from any door
      keep(); render();
    }, 120);
  });
  sel.addEventListener('change', function () { st.b = sel.value; keep(); render(); });
  container.querySelector('.bp-dgx-chips').addEventListener('click', function (ev) {
    var btn = ev.target.closest('.bp-dgx-chip');
    if (!btn) return;
    st.f = btn.getAttribute('data-f');
    container.querySelectorAll('.bp-dgx-chip').forEach(function (b) { b.setAttribute('aria-pressed', String(b === btn)); });
    keep(); render();
  });
  container.addEventListener('click', function (ev) {
    var d = ev.target.closest('.bp-dgx-door');                // a door: a new history entry, so Back returns to the last door
    if (d) {
      if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.button) return;
      ev.preventDefault();
      st.v = d.getAttribute('data-v');
      try { history.pushState(null, '', _dgUrl(st)); _bpRouted = window.location.pathname + window.location.search; } catch (err) { /* ignore */ }
      door();
      return;
    }
    if (ev.target.closest('.bp-dgx-clear')) {
      st.q = st.f = st.b = ''; input.value = ''; sel.value = '';
      container.querySelectorAll('.bp-dgx-chip').forEach(function (b) { b.setAttribute('aria-pressed', String(!b.getAttribute('data-f'))); });
      keep(); render(); input.focus();
      return;
    }
    var a = ev.target.closest('.bp-dgx-jump a');            // jump without leaving a #hash in the address
    if (a) {
      var t = container.querySelector(a.getAttribute('href'));
      if (t) { ev.preventDefault(); t.scrollIntoView({ block: 'start', behavior: 'smooth' }); }
      return;
    }
    var item = ev.target.closest('.bp-dgx-item');
    if (item) { try { sessionStorage.setItem('bp-dgx-from', item.getAttribute('data-id') || ''); } catch (err) { /* ignore */ } }
  }, true);
  _bpWireLinks(container, '.bp-dgx-results .bp-dgx-item, .bp-dgx-wire', container);
  door();
  render();
  var from = null;                                           // back from the viewer: return to the diagram just seen
  try { from = sessionStorage.getItem('bp-dgx-from'); sessionStorage.removeItem('bp-dgx-from'); } catch (err) { /* ignore */ }
  var back = from && !st.v && out.querySelector('.bp-dgx-item[data-id="' + CSS.escape(from) + '"]');
  if (back) setTimeout(function () { back.scrollIntoView({ block: 'center' }); back.focus({ preventScroll: true }); }, 0);
}

function _dgCanon(book) {
  var i = DG_CANON.indexOf(book);
  return i < 0 ? 999 : i;
}
var DG_CANON = ('Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|1 Samuel|2 Samuel|1 Kings|2 Kings|1 Chronicles|2 Chronicles|Ezra|Nehemiah|Esther|Job|' +
  'Psalms|Proverbs|Ecclesiastes|Song of Songs|Isaiah|Jeremiah|Lamentations|Ezekiel|Daniel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|Haggai|' +
  'Zechariah|Malachi|Matthew|Mark|Luke|John|Acts|Romans|1 Corinthians|2 Corinthians|Galatians|Ephesians|Philippians|Colossians|1 Thessalonians|2 Thessalonians|' +
  '1 Timothy|2 Timothy|Titus|Philemon|Hebrews|James|1 Peter|2 Peter|1 John|2 John|3 John|Jude|Revelation').split('|');

function _dgViewer(container, dg, catalog, st) {
  var c = catalog.find(function (x) { return x.id === st.d; });
  var loadingEl = container.querySelector('.bp-loading-init');
  if (loadingEl) loadingEl.remove();
  var listUrl = _dgUrl(st);
  if (!c) {
    container.insertAdjacentHTML('beforeend', '<p class="bp-browse-sub">This diagram could not be found. <a class="bp-dgx-back" href="' + escHtml(listUrl) + '">See all diagrams</a></p>');
    _bpWireLinks(container, '.bp-dgx-back', container);
    return;
  }
  _bpSetTitle(c.title);
  var crumb = container.querySelector('.bp-breadcrumb span:last-child');
  if (crumb) crumb.outerHTML = '<a href="' + escHtml(listUrl) + '" class="bp-dgx-back">Diagrams</a><span class="bp-breadcrumb__sep">›</span><span>' + escHtml(c.title) + '</span>';
  var list = _dgFilter(catalog, st);
  var filtered = (st.q || st.f || st.b) && list.indexOf(c) >= 0;
  var isBook = c.section === catalog.bookSection;           // unfiltered, previous and next stay among the subject drawings, or among the books' own
  if (!filtered) list = catalog.filter(function (x) { return (x.section === catalog.bookSection) === isBook; });
  var bookPage = isBook && /^(?:zoom|poster)-(.+)$/.exec(c.id);
  var i = list.indexOf(c), prev = list[i - 1], next = list[i + 1];
  var nav = function (where) {
    return '<nav class="bp-dgx-nav bp-dgx-nav--' + where + '" aria-label="Diagrams">' +
      '<a class="bp-dgx-back" href="' + escHtml(listUrl) + '">← All diagrams</a>' +
      '<span class="bp-dgx-pos">' + (i + 1) + ' of ' + list.length + (filtered ? ' found' : '') + '</span>' +
      (prev ? '<a class="bp-dgx-prev" href="' + escHtml(_dgUrl(st, prev.id)) + '" title="' + escHtml(prev.title) + '">‹ Previous</a>' : '<span class="bp-dgx-prev is-off">‹ Previous</span>') +
      (next ? '<a class="bp-dgx-next" href="' + escHtml(_dgUrl(st, next.id)) + '" title="' + escHtml(next.title) + '">Next ›</a>' : '<span class="bp-dgx-next is-off">Next ›</span>') +
    '</nav>';
  };
  var arts = (c.articles || []).map(function (a) {
    return '<a class="wiki-link" href="' + escHtml(_bpArticleUrl(a)) + '">' + escHtml(_dgArticleName(a)) + '</a>';
  }).join(' · ');
  container.insertAdjacentHTML('beforeend',
    '<h1 class="sr-only">' + escHtml(c.title) + '</h1>' +                  // the drawing's own summary shows the title
    nav('top') +
    '<p class="bp-dgx-meta"><span class="bp-dgx-icon">' + _dgIcon(c.family) + '</span>' + escHtml(c.kind) + ' · ' + escHtml(c.section) + ', ' + escHtml(c.period) + '</p>' +
    '<div class="bp-dgx-mount"><p class="bp-loading-init">Loading…</p></div>' +
    (bookPage ? '<p class="bp-dgx-in"><a class="bp-dgx-bookpage" href="' + escHtml(BIBLEPEDIA_URL + 'books/' + bookPage[1] + '/') + '">The whole book on one page</a>: its shape, its poster and every other drawing of it.</p>' : '') +
    (arts ? '<p class="bp-dgx-in">Also in these articles: ' + arts + '</p>' : '') +
    nav('bottom'));
  try { sessionStorage.setItem('bp-dgx-from', c.id); } catch (err) { /* ignore */ }
  _bpWireLinks(container, '.bp-dgx-back, .bp-dgx-prev, .bp-dgx-next, .bp-dgx-in a', container);
  var mount = container.querySelector('.bp-dgx-mount');
  dg.renderDiagram(mount, c.id).then(function (ok) {
    if (!ok) mount.innerHTML = '<p class="bp-browse-sub">This diagram could not be loaded.</p>';
  });
}

// ── Motifs view (browse biblical imagery & typology by family) ────────────────
// INTENT: A home "Motifs" tile lands here — every motif from motifs.json grouped by family
//   (Elemental, Fauna, Cultic…), each linking to its article. Type motifs are flagged so the
//   reader can scan which images are types/shadows fulfilled in Christ. Reverse of the per-article
//   motif badge: this is the cross-cutting index of the overlay.
// VERIFY: Open ?cat=motifs → family sections with linked motifs; "lamb" shows a "type" flag.
function _showMotifs(container) {
  container.innerHTML =
    '<nav class="bp-breadcrumb">' +
      '<a href="' + escHtml(BIBLEPEDIA_URL) + '">Biblepedia</a>' +
      '<span class="bp-breadcrumb__sep">›</span><span>Motifs</span>' +
    '</nav>' +
    '<div class="bp-browse-header"><h1>🕊 Motifs &amp; Types</h1></div>' +
    '<p class="bp-browse-sub">Recurring biblical imagery, metaphors, and types — images that thread ' +
      'through Scripture (water, vine, lamb, temple) and shadows fulfilled in Christ. ' +
      '<span class="bp-motif-flag bp-motif-flag--type">Type</span> marks an Old-Testament pattern ' +
      'fulfilled in the New.</p>' +
    '<p class="bp-loading-init">Loading…</p>';

  Promise.all([_bpMotifsLoad(), _bpTagIdx()]).then(function (res) {
    var data = res[0] || {};
    var motifs = data.motifs || {};
    var families = data.families || {};
    var loadingEl = container.querySelector('.bp-loading-init');
    if (loadingEl) loadingEl.remove();

    // Bucket motif ids by family, then order families by their `order` field.
    var byFam = {};
    Object.keys(motifs).forEach(function (id) {
      var fam = motifs[id].family || 'other';
      (byFam[fam] = byFam[fam] || []).push(id);
    });
    var famIds = Object.keys(byFam).sort(function (a, b) {
      return ((families[a] && families[a].order) || 99) - ((families[b] && families[b].order) || 99);
    });

    var html = '<div class="bp-motif-families">';
    famIds.forEach(function (fam) {
      var info = families[fam] || { name: fam };
      var ids = byFam[fam].sort(function (a, b) {
        var na = (_bpIdxMap && _bpIdxMap[a] && _bpIdxMap[a].term) || a;
        var nb = (_bpIdxMap && _bpIdxMap[b] && _bpIdxMap[b].term) || b;
        return na.localeCompare(nb);
      });
      var chips = ids.map(function (id) {
        var m = motifs[id];
        var name = (_bpIdxMap && _bpIdxMap[id] && _bpIdxMap[id].term) || id.replace(/-/g, ' ');
        var isType = (m.modes || []).indexOf('type') !== -1;
        return '<a class="bp-motif-chip" href="' +
          escHtml(BIBLEPEDIA_URL + '?a=' + encodeURIComponent(id)) + '" title="' +
          escHtml(m.gloss || '') + '">' + escHtml(name) +
          (isType ? '<span class="bp-motif-flag bp-motif-flag--type">type</span>' : '') +
        '</a>';
      }).join('');
      html += '<section class="bp-motif-family">' +
        '<h3 class="bp-motif-family__name">' + escHtml(info.name) +
          '<span class="bp-motif-family__count">' + ids.length + '</span></h3>' +
        (info.blurb ? '<p class="bp-motif-family__blurb">' + escHtml(info.blurb) + '</p>' : '') +
        '<div class="bp-motif-chips">' + chips + '</div>' +
      '</section>';
    });
    html += '</div>';
    container.insertAdjacentHTML('beforeend', html);
  });
}

// ── Regions view (browse anchor regions by kind) ──────────────────────────────
// INTENT: The "Regions" tile lands here — every region from regions.json grouped by kind (Powers,
//   Lands, Sub-regions), each a chip linking to its article, with a count of mapped members so the
//   reader sees at a glance how rich each region's hub is. Reverse of the per-article hero map.
// VERIFY: Open ?cat=regions → three kind sections; "Egypt" chip under Powers, "Galilee" under Lands.
var REGION_KINDS = [
  { id: 'power',      name: 'Regional Powers', blurb: 'Empires and kingdoms that ruled the biblical world.' },
  { id: 'land',       name: 'Lands',           blurb: 'The major lands and districts of the biblical story.' },
  { id: 'sub-region', name: 'Sub-regions',     blurb: 'Smaller territories and neighbouring nations.' }
];
function _showRegions(container) {
  container.innerHTML =
    '<nav class="bp-breadcrumb">' +
      '<a href="' + escHtml(BIBLEPEDIA_URL) + '">Biblepedia</a>' +
      '<span class="bp-breadcrumb__sep">›</span><span>Regions</span>' +
    '</nav>' +
    '<div class="bp-browse-header"><h1>🗺 Regions</h1></div>' +
    '<p class="bp-browse-sub">Anchor regions of Scripture — each gathers its places, the events that ' +
      'happened there, and the people who passed through, around an interactive map.</p>' +
    '<p class="bp-loading-init">Loading…</p>';

  Promise.all([_bpRegionsLoad(), _bpTagIdx()]).then(function (res) {
    var regions = (res[0] && res[0].regions) || {};
    var loadingEl = container.querySelector('.bp-loading-init');
    if (loadingEl) loadingEl.remove();

    // Bucket region ids by kind; unknown kinds fall under Sub-regions so nothing is dropped.
    var byKind = {};
    Object.keys(regions).forEach(function (id) {
      var k = regions[id].kind || 'sub-region';
      (byKind[k] = byKind[k] || []).push(id);
    });

    var html = '<div class="bp-region-kinds">';
    REGION_KINDS.forEach(function (kind) {
      var ids = (byKind[kind.id] || []).sort(function (a, b) {
        return (regions[a].name || a).localeCompare(regions[b].name || b);
      });
      if (!ids.length) return;
      var chips = ids.map(function (id) {
        var r = regions[id];
        var n = (r.places || []).length + (r.events || []).length + (r.people || []).length;
        return '<a class="bp-region-chip" href="' +
          escHtml(BIBLEPEDIA_URL + '?a=' + encodeURIComponent(id)) + '" title="' +
          escHtml(r.blurb || '') + '">' + escHtml(r.name || id.replace(/-/g, ' ')) +
          '<span class="bp-region-chip__count">' + n + '</span></a>';
      }).join('');
      html += '<section class="bp-region-kind">' +
        '<h3 class="bp-region-kind__name">' + escHtml(kind.name) +
          '<span class="bp-region-kind__count">' + ids.length + '</span></h3>' +
        '<p class="bp-region-kind__blurb">' + escHtml(kind.blurb) + '</p>' +
        '<div class="bp-region-chips">' + chips + '</div>' +
      '</section>';
    });
    html += '</div>';
    container.insertAdjacentHTML('beforeend', html);
  });
}

// ── Anchors view (the major people, places & concepts) ────────────────────────
// INTENT: A home "Anchors" tile lands here — the most-connected articles (by link-graph in-degree)
//   grouped into Concepts / People / Places, so the foundational topics of the faith are one click
//   away. A small stoplist drops language/meta terms that rank high but aren't true anchors.
var ANCHOR_STOP = { 'hebrew': 1, 'greek': 1, 'testament': 1, 'new-testament': 1, 'old-testament': 1,
  'scripture': 1, 'book': 1, 'post': 1, 'beyond': 1, 'tradition': 1,
  'quotations-in-the-new-testament': 1 };
function _showAnchors(container) {
  container.innerHTML =
    '<nav class="bp-breadcrumb">' +
      '<a href="' + escHtml(BIBLEPEDIA_URL) + '">Biblepedia</a>' +
      '<span class="bp-breadcrumb__sep">›</span><span>Anchors</span>' +
    '</nav>' +
    '<div class="bp-browse-header"><h1>⚓ Anchors</h1></div>' +
    '<p class="bp-browse-sub">The major people, places, and concepts of the faith — the most ' +
      'connected articles, gathered in one place.</p>' +
    '<p class="bp-loading-init">Loading…</p>';

  Promise.all([_bpLinksLoad(), _bpTagIdx()]).then(function (res) {
    var anchors = (res[0] && res[0].anchors) || [];
    var buckets = { concepts: [], people: [], places: [] };
    anchors.forEach(function (pair) {
      var id = pair[0];
      if (ANCHOR_STOP[id]) return;
      var e = _bpIdxMap && _bpIdxMap[id];
      if (!e || e.redirect || !e.has_article) return;
      var cat = _normCat(e.category);
      if (buckets[cat] && buckets[cat].length < 30) buckets[cat].push(e);
    });
    var loadingEl = container.querySelector('.bp-loading-init');
    if (loadingEl) loadingEl.remove();

    var sections = [['concepts', '📖 Concepts'], ['people', '👤 People'], ['places', '📍 Places']];
    var html = '';
    sections.forEach(function (s) {
      var items = buckets[s[0]];
      if (!items.length) return;
      html += '<div class="bp-anchor-section"><h3 class="bp-anchor-section__head">' + s[1] + '</h3>' +
        '<div class="bp-browse-list">' +
        items.map(function (e) {
          return '<button type="button" class="bp-browse-item" data-slug="' + escHtml(e.id) + '">' +
            _catBadgeHtml(e.category) +
            '<span class="bp-browse-item__term">' + escHtml(e.term) + '</span>' +
          '</button>';
        }).join('') +
        '</div></div>';
    });
    container.insertAdjacentHTML('beforeend', html);
    container.querySelectorAll('.bp-browse-item[data-slug]').forEach(function (btn) {
      btn.addEventListener('click', function () { _bpGo(container, _bpArticleUrl(btn.dataset.slug)); });
    });
  });
}

// ── Search results ────────────────────────────────────────────────────────────

function _showSearchResults(container, query) {
  var q     = query.toLowerCase().trim();
  var token = ++_searchToken;
  _closeDrop();

  container.innerHTML =
    '<nav class="bp-breadcrumb">' +
      '<a href="' + escHtml(BIBLEPEDIA_URL) + '">Biblepedia</a>' +
      '<span class="bp-breadcrumb__sep">›</span>' +
      '<span>Search</span>' +
    '</nav>' +
    '<p class="bp-loading-init">Searching…</p>';

  var titleMatches, titleIds;
  _bpTagIdx().then(function () {
    if (token !== _searchToken) return;
    titleMatches = _searchTitleMatches(q);
    titleIds     = new Set(titleMatches.map(function (e) { return e.id; }));
    return _bpContentMatches(q, titleIds);
  }).then(function (c) {
    if (!c || token !== _searchToken) return;
    // The page is drawn once, with the descriptions of the rows it first shows: drawn before them, the
    // rows grew and moved what was under them (a layout shift of up to 0.2).
    var first = titleMatches.slice(0, 50).concat(c.arts.slice(0, 50)).map(function (e) { return e.id; });
    return Promise.all([_bpBriefs(first), _bpFind(q), encLoadRegistry()]).then(function (r) { return { c: c, b: r[0], more: r[1], reg: r[2] }; });
  }).then(function (got) {
    if (!got || token !== _searchToken) return;
    var c = got.c;
    var bodyMatches  = c.arts, qMatches = c.qs;
    var more = got.more, topics = more.filter(function (e) { return e[0] === 'n' || e[0] === 't'; }),
        diagrams = more.filter(function (e) { return e[0] === 'd'; }), encs = more.filter(function (e) { return e[0].charAt(0) === 'e'; });
    var totalCount   = titleMatches.length + bodyMatches.length + qMatches.length + more.length;

    var loadingEl = container.querySelector('.bp-loading-init');
    if (loadingEl) loadingEl.remove();

    var html =
      '<div class="bp-results-header">' +
        '<h1>Results for "' + escHtml(query) + '"</h1>' +
        '<span class="bp-results-count">' + totalCount +
          ' article' + (totalCount !== 1 ? 's' : '') + '</span>' +
        '<button type="button" class="bp-browse-back" id="bp-search-home">← Home</button>' +
      '</div>';

    if (!totalCount) {
      html +=
        '<div class="bp-results-empty">' +
          '<p>No articles found for "<strong>' + escHtml(query) + '</strong>".</p>' +
          '<p class="bp-results-empty__suggest">Try a different spelling or browse by letter.</p>' +
        '</div>';
    } else {
      // Each group shows its first 50; "Show all" lists the rest (a two-letter search can match
      // thousands). Results are links, so they open in a new tab like any link.
      html += _bpResultGroup('Questions', 'q', qMatches.length);
      html += _bpResultGroup('Title matches', 'title', titleMatches.length);
      html += _bpResultGroup('Content matches', 'body', bodyMatches.length);
      html += _bpResultGroup('Topics', 'topics', topics.length);
      html += _bpResultGroup('Diagrams', 'diagrams', diagrams.length);
      html += _bpEncResultsHtml(encs, got.reg);
    }

    var wrap = document.createElement('div');
    wrap.innerHTML = html;
    container.appendChild(wrap);
    var groups = { q: qMatches, title: titleMatches, body: bodyMatches, topics: topics, diagrams: diagrams }, briefs = got.b;
    function moreItem(e) {
      return '<a class="bp-result-item' + (e[3] ? ' bp-out' : '') + '" href="' + escHtml(_bpFindHref(e)) + '">' +
        '<span class="bp-result-item__head">' + _bpFindBadge(e, got.reg) +
          '<span class="bp-result-item__term">' + _highlightMatch(_bpFindTitle(e), q) + '</span></span>' +
      '</a>';
    }
    function qItem(item) {
      return '<a class="bp-result-item bp-result-item--q" href="' + escHtml(item.url) + '">' +
        '<span class="bp-result-item__head"><span class="bp-result-item__term">' + _highlightMatch(item.term, q) + '</span></span>' +
      '</a>';
    }
    function titleItem(item) {
      var brief = briefs[item.id] || '';
      if (brief.length > 140) brief = brief.slice(0, 137) + '…';
      return '<a class="bp-result-item" href="' + escHtml(_bpArticleUrl(item.id)) + '">' +
        '<span class="bp-result-item__head">' +
          _catBadgeHtml(item.category || 'concepts') +
          '<span class="bp-result-item__term">' + _highlightMatch(item.term, q) + '</span>' +
          _akaHtml(item) +
        '</span>' +
        (brief ? '<span class="bp-result-item__brief">' + escHtml(brief) + '</span>' : '') +
      '</a>';
    }
    function bodyItem(item) {
      return '<a class="bp-result-item" href="' + escHtml(_bpArticleUrl(item.id)) + '">' +
        '<span class="bp-result-item__head">' +
          _catBadgeHtml(item.category || 'concepts') +
          '<span class="bp-result-item__term">' + escHtml(item.term) + '</span>' +
        '</span>' +
        (briefs[item.id] ? '<span class="bp-result-item__brief">' + _excerptMatch(briefs[item.id], q, 70) + '</span>' : '') +
      '</a>';
    }
    function fill(kind, all) {
      var list = wrap.querySelector('.bp-results-list[data-kind="' + kind + '"]');
      if (!list) return;
      var items = all ? groups[kind] : groups[kind].slice(0, 50);
      var draw = function () {
        list.innerHTML = items.map(kind === 'q' ? qItem : kind === 'title' ? titleItem : kind === 'body' ? bodyItem : moreItem).join('');
        var more = wrap.querySelector('.bp-results-more[data-kind="' + kind + '"]');
        if (more) more.hidden = all;
      };
      // With their descriptions: the first rows' are in already; "Show all" fetches the rest first.
      if (kind === 'q' || kind === 'topics' || kind === 'diagrams' || items.every(function (e) { return e.id in briefs; })) { draw(); return; }
      _bpBriefs(items.map(function (e) { return e.id; })).then(function (b) {
        if (token !== _searchToken) return;
        for (var k in b) briefs[k] = b[k];
        draw();
      });
    }
    fill('q'); fill('title'); fill('body'); fill('topics'); fill('diagrams');
    wrap.querySelectorAll('.bp-results-more').forEach(function (btn) {
      btn.addEventListener('click', function () { fill(btn.dataset.kind, true); });
    });
    _bpWireLinks(wrap, 'a.bp-result-item:not(.bp-result-item--q):not(.bp-out), .bp-enc-list a', container);   // a Question, a topic's own page: ordinary links

    var backBtn = wrap.querySelector('#bp-search-home');
    if (backBtn) backBtn.addEventListener('click', function () { _bpGo(container, BIBLEPEDIA_URL); });

  });
}

// The reference encyclopedias' titles on the results page, by work: 25 each, then a link to the rest of the work.
function _bpEncResultsHtml(encs, reg) {
  if (!encs.length) return '';
  var by = {};
  encs.forEach(function (e) { (by[e[0]] || (by[e[0]] = [])).push(e); });
  return '<div class="bp-enc-results">' +
    '<h3 class="bp-results-group-head">In the reference encyclopedias ' +
      '<span class="bp-results-group-count">(' + encs.length.toLocaleString() + ')</span></h3>' +
    (reg || []).filter(function (w) { return by['e' + w.code]; }).map(function (w) {
      var hits = by['e' + w.code];
      return '<div class="bp-enc-results__work">' + _bpFindBadge(hits[0], reg) +
        '<span class="bp-enc-results__name">' + escHtml(w.meta) + '</span></div>' +
        '<ul class="bp-enc-list">' + hits.slice(0, 25).map(function (e) {
          return '<li><a href="' + escHtml(_bpFindHref(e)) + '">' + escHtml(e[1]) + '</a></li>';
        }).join('') +
        (hits.length > 25 ? '<li class="bp-enc-more"><a href="' + escHtml(encHref(w.code)) + '">' +
          (hits.length - 25) + ' more in this work</a></li>' : '') + '</ul>';
    }).join('') + '</div>';
}

function _bpResultGroup(label, kind, n) {
  if (!n) return '';
  return '<h3 class="bp-results-group-head">' + label +
      ' <span class="bp-results-group-count">(' + n.toLocaleString() + ')</span></h3>' +
    '<div class="bp-results-list" data-kind="' + kind + '"></div>' +
    (n > 50 ? '<button type="button" class="bp-results-more" data-kind="' + kind + '">Show all ' +
      n.toLocaleString() + ' ' + label.toLowerCase() + '</button>' : '');
}

// ── Search dropdown ───────────────────────────────────────────────────────────

var _dropToken = 0;     // a dropdown waiting for its content matches draws only while this is unchanged
function _closeDrop() {
  _dropToken++;
  if (_srDrop) { _srDrop.remove(); _srDrop = null; }
}

function _ensureDocListener() {
  if (_docListenOnce) return;
  _docListenOnce = true;
  document.addEventListener('mousedown', function (e) {
    if (!_srDrop) return;
    if (e.target.closest && e.target.closest('.bp-bar')) return;
    if (_srDrop.contains(e.target)) return;
    _closeDrop();
  });
}

// Title matches show at once (the light index); the content matches and Questions follow when the site
// index answers (_bpContentMatches), with the descriptions of those in view (_bpBriefs).
function _showSearchDropdown(searchEl, container, q) {
  var wrap = searchEl.closest('.bp-bar, .bp-home__search-wrap');
  if (!wrap) return;

  var titleMatches = _searchTitleMatches(q);
  var titleIds     = new Set(titleMatches.map(function (e) { return e.id; }));
  // An exact title match leads, above the Questions, with its description and the Enter hint (mockup F).
  var best         = titleMatches[0] && _bpFold(titleMatches[0].term) === _bpFold(q) ? titleMatches[0] : null;
  var bestId       = best ? (best.redirect || best.id) : null;
  var topTitle     = titleMatches.slice(best ? 1 : 0, 20);

  _closeDrop();
  var token = _dropToken;
  draw(null, {});
  Promise.all([_bpContentMatches(q, titleIds), _bpFind(q), encLoadRegistry()]).then(function (r) {
    if (token !== _dropToken) return;
    var c = r[0];
    c.more = r[1]; c.reg = r[2];
    var top = c.arts.slice(0, 20).map(function (e) { return e.id; });
    if (bestId) top.push(bestId);
    return _bpBriefs(top).then(function (b) {
      if (token === _dropToken) draw(c, b);
    });
  });

  function draw(c, briefs) {
    var topBody = c ? c.arts.slice(0, 20) : [], topQs = c ? c.qs.slice(0, 5) : [];
    var html = '';
    if (best) {
      var bb = (briefs[bestId] || ((_bpIdxMap && _bpIdxMap[bestId]) || {}).brief || '');
      html += '<div class="bp-drop-section bp-drop-best">' +
        '<button type="button" class="bp-drop-item bp-drop-item--best" data-slug="' + escHtml(bestId) + '">' +
          _catBadgeHtml(best.category || 'concepts') +
          '<div class="bp-drop-item__body">' +
            '<span class="bp-drop-item__term">' + escHtml(best.term) + '</span>' + _akaHtml(best) +
            (bb ? '<span class="bp-drop-item__brief">' + escHtml(bb.length > 110 ? bb.slice(0, 107).replace(/\s+\S*$/, '') + '…' : bb) + '</span>' : '') +
          '</div>' +
          '<span class="bp-drop-item__enter" aria-hidden="true">Enter ↵</span>' +
        '</button></div>';
    }
    if (topQs.length) {
      html += '<div class="bp-drop-section">';
      html += '<div class="bp-drop-section__head">Questions</div>';
      topQs.forEach(function (r) {
        html += '<a class="bp-drop-item bp-drop-item--q" href="' + escHtml(r.url) + '">' +
          '<span class="bp-drop-item__term">' + _highlightMatch(r.term, q) + '</span>' +
        '</a>';
      });
      html += '</div>';
    }

    if (topTitle.length) {
      html += '<div class="bp-drop-section">';
      html += '<div class="bp-drop-section__head">Top title matches</div>';
      topTitle.forEach(function (e) {
        html += '<button type="button" class="bp-drop-item" data-slug="' + escHtml(e.id) + '">' +
          _catBadgeHtml(e.category || 'concepts') +
          '<span class="bp-drop-item__term">' + _highlightMatch(e.term, q) + '</span>' +
          _akaHtml(e) +
        '</button>';
      });
      html += '</div>';
    }

    if (topBody.length) {
      html += '<div class="bp-drop-section">';
      html += '<div class="bp-drop-section__head">Content matches</div>';
      topBody.forEach(function (e) {
        var brief = briefs[e.id] || '';
        html += '<button type="button" class="bp-drop-item bp-drop-item--body" data-slug="' + escHtml(e.id) + '">' +
          _catBadgeHtml(e.category || 'concepts') +
          '<div class="bp-drop-item__body">' +
            '<span class="bp-drop-item__term">' + escHtml(e.term) + '</span>' +
            (brief ? '<span class="bp-drop-item__brief">' + _excerptMatch(brief, q, 50) + '</span>' : '') +
          '</div>' +
        '</button>';
      });
      html += '</div>';
    }

    var topMore = c ? c.more.slice(0, 8) : [];
    if (topMore.length) {
      html += '<div class="bp-drop-section">';
      html += '<div class="bp-drop-section__head">Topics, diagrams and encyclopedias</div>';
      topMore.forEach(function (e) {
        html += '<a class="bp-drop-item bp-drop-item--more' + (e[3] ? ' bp-out' : '') + '" href="' + escHtml(_bpFindHref(e)) + '">' +
          _bpFindBadge(e, c.reg) + '<span class="bp-drop-item__term">' + _highlightMatch(_bpFindTitle(e), q) + '</span>' +
        '</a>';
      });
      html += '</div>';
    }

    var total = titleMatches.length + (c ? c.arts.length + c.qs.length + c.more.length : 0);
    if (!c) {
      html += '<div class="bp-drop-empty bp-drop-pending">Searching the articles…</div>';
    } else if (!total) {
      html += '<div class="bp-drop-empty">No results for "<strong>' + escHtml(q) + '</strong>"</div>';
    }
    if (total) {
      html += '<button type="button" class="bp-drop-all" data-q="' + escHtml(q) + '">' +
        'See all ' + (c ? total + ' ' : '') + 'results for "<strong>' + escHtml(q) + '</strong>" →' +
      '</button>';
    }

    if (_srDrop) _srDrop.remove();
    var drop = document.createElement('div');
    drop.className = 'bp-search-dropdown';
    drop.innerHTML = html;
    wrap.appendChild(drop);
    _srDrop = drop;

    drop.querySelectorAll('.bp-drop-item[data-slug]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        _closeDrop();
        _bpGo(container, _bpArticleUrl(btn.dataset.slug));
      });
    });
    // Topics, diagrams and encyclopedia articles are Biblepedia views: opened in place. An entry with an address of its
    // own (.bp-out: a Question, an article's Verses, a topic page) is an ordinary link.
    drop.querySelectorAll('a.bp-drop-item--more:not(.bp-out)').forEach(function (a) {
      a.addEventListener('click', function (ev) {
        if (ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
        ev.preventDefault();
        _closeDrop();
        _bpGo(container, a.href);
      });
    });

    var allBtn = drop.querySelector('.bp-drop-all[data-q]');
    if (allBtn) {
      allBtn.addEventListener('click', function () {
        _closeDrop();
        _bpGo(container, BIBLEPEDIA_URL + '?q=' + encodeURIComponent(allBtn.dataset.q));
      });
    }
  }
}

// Returns HTML with the first occurrence of q highlighted via <mark>
function _highlightMatch(text, q) {
  var lower = text.toLowerCase();
  var idx   = lower.indexOf(q);
  if (idx < 0) return escHtml(text);
  return escHtml(text.slice(0, idx)) +
    '<mark class="bp-highlight">' + escHtml(text.slice(idx, idx + q.length)) + '</mark>' +
    escHtml(text.slice(idx + q.length));
}

// Returns an escaped excerpt of brief with the first occurrence of q highlighted
function _excerptMatch(brief, q, ctx) {
  ctx = ctx || 60;
  var lower  = brief.toLowerCase();
  var idx    = lower.indexOf(q);
  if (idx < 0) return escHtml(brief.slice(0, ctx * 2));
  var start  = Math.max(0, idx - ctx);
  var end    = Math.min(brief.length, idx + q.length + ctx);
  return (start > 0 ? '…' : '') +
    escHtml(brief.slice(start, idx)) +
    '<mark class="bp-highlight">' + escHtml(brief.slice(idx, idx + q.length)) + '</mark>' +
    escHtml(brief.slice(idx + q.length, end)) +
    (end < brief.length ? '…' : '');
}

// ── Article view ──────────────────────────────────────────────────────────────

// INTENT: An article needs only Biblepedia's index (redirects, connections) and its own file:
//   the file's source_ids name its Easton, Smith and ISBE entries, which are fetched by id. The
//   three dictionary indexes (~3.5 MB) are loaded only by the slow path below, for a page with
//   no article file or no source_ids. A pre-rendered /biblepedia/<id>/ page stays on screen
//   until the full view is ready instead of flashing "Loading article…".
// VERIFY: /biblepedia/cloak/ shows ISBE "Cloak; Cloke"; the network panel shows no
//   data/dictionary/index.json, smith/index.json or isbe/index.json fetch.
function _showArticle(container, slug) {
  var prerendered = !!container.querySelector('.bp-article__title') &&
    /\/biblepedia\/[^/]+\/(index\.html)?$/.test(window.location.pathname) &&
    window.location.pathname.indexOf('/biblepedia/' + slug + '/') >= 0;
  if (!prerendered) container.innerHTML = '<p class="bp-loading-init">Loading article…</p>';
  _bpIdxLoadFor(slug).then(function () {
    var s = slug, anchor = '';
    for (var hop = 0; hop < 6 && _bpIdxMap && _bpIdxMap[s] && _bpIdxMap[s].redirect && _bpIdxMap[_bpIdxMap[s].redirect]; hop++) {
      if (_bpIdxMap[s].anchor) anchor = _bpIdxMap[s].anchor;
      s = _bpIdxMap[s].redirect;
    }
    if (!anchor && window.location.hash) anchor = window.location.hash.slice(1);
    var bpIdx = _bpIdxMap && _bpIdxMap[s];
    if (!bpIdx || !bpIdx.has_article) { _showArticleSlow(container, slug); return; }
    return fetch(BP_ARTICLES_URL + s + '.json')
      .then(function (r) { return r.ok ? r.json() : null; })
      .catch(function () { return null; })
      .then(function (file) {
        var sid = file && file.source_ids;
        if (!sid || typeof sid !== 'object' || Array.isArray(sid)) { _showArticleSlow(container, slug); return; }
        var term = file.term || bpIdx.term || s;
        var meaning = file.hitchcock_meaning || bpIdx.hitchcock_meaning;
        var hitch = meaning ? { meaning: meaning } : null;
        var get = function (fn, id) { return id ? fn(id).catch(function () { return null; }) : Promise.resolve(null); };
        _addRecent(s, term);
        if (!prerendered) { _renderArticleShell(container, s, term, hitch, null, null, null, bpIdx); _bpHoldSidebar(container); }
        return Promise.all([get(_dictLoadEntry, sid.easton), get(_smithLoadEntry, sid.smith), get(_isbeLoadEntry, sid.isbe)])
          .then(function (b) {
            if (prerendered) {
              var builtSide = container.querySelector('.bp-article__sidebar'), builtCard = container.querySelector('.bp-qcard');
              var builtSynth = container.querySelector('#bp-article-body > .bp-synthesis'), builtVerses = container.querySelector('#bp-article-body > #verses');
              _renderArticleShell(container, s, term, hitch, null, null, null, bpIdx);
              _bpHoldSidebar(container, builtSide);
              // The built page's Question card stays where it is (drawn again later, it pushed the text down).
              var newBody = container.querySelector('#bp-article-body');
              if (builtCard && newBody) newBody.insertBefore(builtCard, newBody.firstChild);
            }
            var tiers = _populateArticleBody(container, s, term, b[0], b[1], b[2], hitch, file, bpIdx);
            // The built intro and verses stay too (tier 1 has just drawn copies; the swap is in the same task,
            // so nothing paints between). A fresh copy of the intro painted again a second or so later and
            // became the page's largest paint (LCP) in place of the first (UX review F6).
            if (prerendered) {
              var fresh = container.querySelector('#bp-article-body');
              [[builtSynth, ':scope > .bp-synthesis'], [builtVerses, ':scope > #verses']].forEach(function (p) {
                var copy = p[0] && fresh && fresh.querySelector(p[1]);
                if (copy) copy.replaceWith(p[0]);
              });
            }
            if (anchor) _openFacet(container, anchor);
            tiers.then(function (still) { if (still) _loadConnections(container, s, [b[0], b[1], b[2], file]); });
          });
      });
  }).catch(function () {
    var bodyEl = container.querySelector('#bp-article-body');
    if (bodyEl) bodyEl.innerHTML = '<p>Could not load article content.</p>';
  });
}

// The slow path: finds the dictionary entries through the three dictionary indexes.
function _showArticleSlow(container, slug) {
  container.innerHTML = '<p class="bp-loading-init">Loading article…</p>';

  Promise.all([
    _dictLoad(), _smithLoad(), _isbeLoad(), _hitchLoad(), _bpIdxLoad()
  ]).then(function () {
    // INTENT: Synonym articles (e.g. Golgotha/Skull → Calvary) are merged into one canonical
    //   article; each alias keeps a lightweight index entry carrying {redirect:<canonicalId>}
    //   but no article JSON file. Follow it here so every pre-existing ?a=<alias> link,
    //   recent-history slug, Connections-graph edge, and term-tag lands on the one canonical page.
    // CHANGE? Redirect targets live in index.json alias entries (has_article:false, redirect:id),
    //   produced by the merge pass recorded in data/biblepedia/merges.json. If you rename a
    //   canonical id you must update its aliases' redirect fields (and merges.json) to match.
    // VERIFY: Open ?a=golgotha — the Calvary article renders and the console shows no 404 for
    //   golgotha.json (the fetch below uses the resolved canonical slug).
    // Follow the redirect CHAIN (merge alias → canonical → umbrella parent), capturing any
    // `anchor` along the way: e.g. atonement-day-of → day-of-atonement → feast#day-of-atonement,
    // or ?a=wrath → god#wrath. Bounded to avoid cycles.
    var _facetAnchor = '';
    for (var _hop = 0; _hop < 6 && _bpIdxMap && _bpIdxMap[slug] && _bpIdxMap[slug].redirect &&
                       _bpIdxMap[_bpIdxMap[slug].redirect]; _hop++) {
      if (_bpIdxMap[slug].anchor) _facetAnchor = _bpIdxMap[slug].anchor;
      slug = _bpIdxMap[slug].redirect;
    }
    // A direct ?a=parent#anchor link (hash) targets a facet section too.
    if (!_facetAnchor && window.location.hash) _facetAnchor = window.location.hash.slice(1);

    var eastonMeta = _dictMap  && (_dictMap[slug]  || _findByTitle(_dictData,  slug));
    var smithMeta  = _smithMap && (_smithMap[slug] || _findByTitle(_smithData, slug));
    var isbeMeta   = _isbeMap  && (_isbeMap[slug]  || _findByTitle(_isbeData,  slug));
    var hitch      = _hitchMap && (_hitchMap[slug] || _findHitchByTitle(slug));
    var bpIdx      = _bpIdxMap && _bpIdxMap[slug];

    // The dictionaries know a merged subject by its other name: Easton has "Prophet", our article is "Prophets".
    var titleMeta = eastonMeta || smithMeta || isbeMeta;
    if (bpIdx) (_bpIdxData || []).forEach(function (e) {
      if (e.redirect !== slug || e.anchor) return;
      eastonMeta = eastonMeta || (_dictMap  && _dictMap[e.id])  || _findByTitle(_dictData,  e.id);
      smithMeta  = smithMeta  || (_smithMap && _smithMap[e.id]) || _findByTitle(_smithData, e.id);
      isbeMeta   = isbeMeta   || (_isbeMap  && _isbeMap[e.id])  || _findByTitle(_isbeData,  e.id);
    });

    // Render if ANY source has the term — including a Biblepedia-only article (bpIdx),
    // e.g. Cloud of Witnesses church fathers, which are absent from the biblical
    // dictionaries Easton/Smith/ISBE. Without the bpIdx check those fall through to
    // search and never open.
    if (!eastonMeta && !smithMeta && !isbeMeta && !bpIdx) {
      _bpGo(container, BIBLEPEDIA_URL + '?q=' + encodeURIComponent(slug.replace(/-/g, ' ')), true);
      return;
    }

    var displayTerm = (titleMeta && titleMeta.term) || (bpIdx && bpIdx.term) || slug;

    _addRecent(slug, displayTerm);
    _renderArticleShell(container, slug, displayTerm, hitch, eastonMeta, smithMeta, isbeMeta, bpIdx);
    _bpHoldSidebar(container);

    var loads = [
      eastonMeta ? _dictLoadEntry(eastonMeta.id || slug)  : Promise.resolve(null),
      smithMeta  ? _smithLoadEntry(smithMeta.id)          : Promise.resolve(null),
      isbeMeta   ? _isbeLoadEntry(isbeMeta.id)            : Promise.resolve(null),
      fetch(BP_ARTICLES_URL + slug + '.json')
        .then(function (r) { return r.ok ? r.json() : null; })
        .catch(function () { return null; })
    ];

    // A dictionary the slug and title lookups missed may still be named in the article file's
    // source_ids (ISBE "Cloak; Cloke" for Cloak; scripts/repair-biblepedia-source-ids.py keeps
    // them true), so fetch those entries before the body is drawn.
    Promise.all(loads).then(function (bodies) {
      var sid = (bodies[3] && bodies[3].source_ids) || {};
      var more = [
        [0, 'easton', _dictMap, _dictLoadEntry], [1, 'smith', _smithMap, _smithLoadEntry], [2, 'isbe', _isbeMap, _isbeLoadEntry]
      ].map(function (d) {
        var id = sid[d[1]];
        if (bodies[d[0]] || !id || !d[2] || !d[2][id]) return null;
        return d[3](id).then(function (full) { bodies[d[0]] = full; }, function () {});
      });
      return Promise.all(more).then(function () { return bodies; });
    }).then(function (bodies) {
      var tiers = _populateArticleBody(
        container, slug, displayTerm,
        bodies[0], bodies[1], bodies[2],
        hitch, bodies[3], bpIdx
      );
      if (_facetAnchor) _openFacet(container, _facetAnchor);
      tiers.then(function (still) { if (still) _loadConnections(container, slug, bodies); });
    }).catch(function () {
      var bodyEl = container.querySelector('#bp-article-body');
      if (bodyEl) bodyEl.innerHTML = '<p>Could not load article content.</p>';
    });
  });
}


function _renderArticleShell(container, slug, term, hitch, eastonMeta, smithMeta, isbeMeta, bpIdx) {
  var cat      = (bpIdx && bpIdx.category) || _detectCategory(slug, term, hitch, eastonMeta || smithMeta || isbeMeta);
  var catBadge = _catBadgeHtml(cat);

  var badgeHtml = catBadge;
  if (hitch && cat !== 'names') {
    badgeHtml += ' <span class="bp-cat-badge bp-cat-badge--name">Name</span>';
  }

  _bpSetTitle(term);
  container.innerHTML =
    '<nav class="bp-breadcrumb">' +
      '<a href="' + escHtml(BIBLEPEDIA_URL) + '">Biblepedia</a>' +
      '<span class="bp-breadcrumb__sep">›</span>' +
      '<a class="bp-cat-badge bp-crumb-cat ' + _catClass(cat) + '" style="font-size:var(--type-min)" href="' +
        escHtml(BIBLEPEDIA_URL + '?cat=' + encodeURIComponent(_crumbCat(cat).id)) + '">' +
        escHtml(_crumbCat(cat).label) + '</a>' +
      '<span class="bp-breadcrumb__sep">›</span>' +
      '<span>' + escHtml(term) + '</span>' +
    '</nav>' +
    '<header class="bp-article__header">' +
      '<div class="bp-article__title-row">' +
        '<h1 class="bp-article__title">' + escHtml(term) + '</h1>' +
        '<div class="bp-article__badges">' + badgeHtml + '</div>' +
      '</div>' +
      (hitch && hitch.meaning ? '<p class="bp-article__meaning">Name meaning: "' + escHtml(hitch.meaning) + '"</p>' : '') +
    '</header>' +
    '<div class="bp-article__layout">' +
      '<div class="bp-article__main">' +
        '<div id="bp-article-body"><p class="bp-loading-init">Loading…</p></div>' +
      '</div>' +
      '<aside class="bp-article__sidebar">' +
        '<div class="bp-sidebar-panel" id="bp-quickinfo-panel">' +
          '<div class="bp-sidebar-panel__head">Quick Info</div>' +
          '<div class="bp-sidebar-panel__body" id="bp-quickinfo-body">' +
            '<p class="bp-sidebar-empty">Loading…</p>' +
          '</div>' +
        '</div>' +
        '<div class="bp-sidebar-panel" id="bp-library-panel" style="display:none">' +
          '<div class="bp-sidebar-panel__head">In the Library</div>' +
          '<div class="bp-sidebar-panel__body" id="bp-library-body"></div>' +
        '</div>' +
        '<div class="bp-sidebar-panel" id="bp-asked-panel" style="display:none">' +
          '<div class="bp-sidebar-panel__head">Questions people ask</div>' +
          '<div class="bp-sidebar-panel__body" id="bp-asked-body"></div>' +
        '</div>' +
        '<div class="bp-sidebar-panel" id="bp-related-panel">' +
          '<div class="bp-sidebar-panel__head">Connections</div>' +
          '<div class="bp-sidebar-panel__body" id="bp-related-body">' +
            '<p class="bp-sidebar-empty">Loading…</p>' +
          '</div>' +
        '</div>' +
      '</aside>' +
    '</div>';
  _bpWireLinks(container.querySelector('.bp-breadcrumb'), 'a', container);
}

// The side column starts as "Loading…" lines; Quick Info, the location panel and Connections then fill in one
// after another, each pushing the next down (a layout shift of up to 0.14). The column stays invisible until
// Connections, the last of them, has changed, then shows whole; never longer than 2.5 s. On a built page
// (`keep`: the simpler column it arrived with) that one stays in view in the same place meanwhile, and the
// two change over in one frame (biblepedia.css .bp-side-old, .bp-side-next).
function _bpHoldSidebar(container, keep) {
  var aside = container.querySelector('.bp-article__sidebar'), rel = container.querySelector('#bp-related-body');
  if (!aside || !rel) { if (keep) keep.remove(); return; }
  aside.classList.add('bp-wait');
  if (keep && keep !== aside) {
    keep.classList.add('bp-side-old');
    aside.classList.add('bp-side-next');
    aside.parentNode.insertBefore(keep, aside);
  } else keep = null;
  var mo = null, timer = null;
  var show = function () {
    if (mo) mo.disconnect();
    clearTimeout(timer);
    requestAnimationFrame(function () {
      if (keep) keep.remove();
      aside.classList.remove('bp-wait', 'bp-side-next');
    });
  };
  if ('MutationObserver' in window) { mo = new MutationObserver(show); mo.observe(rel, { childList: true }); }
  timer = setTimeout(show, 2500);
}

// The breadcrumb's category: its list's id and label (an unknown category falls back to Concepts).
function _crumbCat(cat) {
  var c = _normCat(cat);
  return CATEGORY_TILES.find(function (t) { return t.id === c; }) || CATEGORY_TILES.find(function (t) { return t.id === 'concepts'; });
}

// An article loads in tiers, each in its own task after the browser has drawn the one before: (1) the text,
// (2) links in the text, diagrams and pictures, (3) the Nave's and original-language sections, Quick Info
// and the other side panels, then Connections, (4) the location maps, last, once the page is idle and the
// map is near the view. One long task used to build all of it while the page could not respond.
function _bpNextTier(fn) {
  return new Promise(function (resolve) {
    var go = function () { var r; try { r = fn(); } catch (err) { if (window.console) console.error('[biblepedia]', err); } resolve(r); };
    if (document.hidden) setTimeout(go, 0);   // a hidden tab draws no frames
    else requestAnimationFrame(function () { setTimeout(go, 0); });
  });
}
function _bpWhenNear(el, fn) {
  var idle = window.requestIdleCallback || function (f) { return setTimeout(f, 200); };
  var run = function () { idle(function () { if (el.isConnected) fn(); }, { timeout: 2000 }); };
  // A hidden page (a tab opened behind) reports no views: there it is built on idle, as nobody waits on it.
  if (!('IntersectionObserver' in window) || document.hidden) { run(); return; }
  var io = new IntersectionObserver(function (entries) {
    if (entries.some(function (e) { return e.isIntersecting; })) { io.disconnect(); run(); }
  }, { rootMargin: '400px 0px' });
  io.observe(el);
}
// Links in the text: now for what shows, and for a folded section on its first opening.
function _bpWikifyWhenShown(el, slug) {
  var fold = el.parentElement && el.parentElement.closest('details');
  if (!fold || fold.open) { _wikifyLinks(el, slug); return; }
  var once = function () {
    if (!fold.open) return;
    fold.removeEventListener('toggle', once);
    _wikifyLinks(el, slug);
  };
  fold.addEventListener('toggle', once);
}

// → Promise of true once tier 3 is in, false if the reader has moved on to another view by then.
function _populateArticleBody(container, slug, term, eastonFull, smithFull, isbeFull, hitch, bpArticle, bpIdx) {
  var bodyEl = container.querySelector('#bp-article-body');
  if (!bodyEl) return Promise.resolve(false);
  var live = function () { return bodyEl.isConnected; };

  // Prefer the article FILE's own category over index.json. The index is rebuilt only in the
  // deferred post-loop batch, so a freshly promoted region (egypt: places→regions in its file but
  // still "places" in a stale index) must render from the file or its hero map/badge won't show.
  var cat = (bpArticle && bpArticle.category) || (bpIdx && bpIdx.category) ||
            _detectCategory(slug, term, hitch, eastonFull || smithFull || isbeFull);
  // If the file's category differs from what the shell rendered (built from the stale index before
  // the file loaded), correct the breadcrumb + header badges so the page is internally consistent.
  if (bpArticle && bpArticle.category && (!bpIdx || bpIdx.category !== bpArticle.category)) {
    _syncCatBadges(container, cat);
  }

  // Collect refs (prefer BP key_refs)
  var allRefs  = [];
  var seenRefs = {};
  var addRef = function (r) { if (r && !seenRefs[r]) { seenRefs[r] = true; allRefs.push(r); } };
  ((bpArticle && bpArticle.key_refs) || (bpIdx && bpIdx.key_refs) || []).forEach(addRef);
  [eastonFull, smithFull, isbeFull].forEach(function (full) {
    if (full && full.refs) full.refs.forEach(addRef);
  });

  // Build body HTML: synthesis + link tables + source sections
  var html = '';
  if (bpArticle && bpArticle.intro) {
    html += '<div class="bp-synthesis">' + _bpIntroHeadings(bpArticle.intro) + '</div>';
  }
  // Region hero map: the centerpiece of a region article. A mount point goes here (right after the
  // intro, ABOVE the member tables) and is filled async by _renderRegionMap once Leaflet + coords
  // load. Only region articles get it; for everything else the string stays empty.
  if (cat === 'regions') {
    html += '<div id="bp-region-map" class="bp-region-map-wrap"></div>';
  }
  // Diagrams (family trees, reign lanes, plans): a mount filled by biblepedia-diagrams.js when
  // data/biblepedia/diagrams/index.json lists this article; it stays empty for every other one.
  html += '<div class="bp-diagrams"></div>';
  // Link tables: curated, in-body grids that link to each member article (e.g. the Twelve
  // Apostles). Unlike the graph-based Connections sidebar these are hand-authored and exhaustive,
  // so an enumerable set ("the Twelve", "the judges") is navigable directly from the prose.
  html += _linkTablesHtml(bpArticle);
  // Facet sections: closely-related sub-topics folded in as collapsible, anchored <details> (e.g.
  // the Wrath of God under God). Each was its own article whose ?a= link now redirects here#anchor.
  html += _facetSectionsHtml(bpArticle);
  // Verses: the topic lists whose old pages (/answers/<slug>/) now forward to #verses (page data "verses",
  // src/lib/topic-verses.mjs; Step 14 piece 2).
  var pdv = _bpPageData(slug) && _bpPageData(slug).verses;
  if (pdv) html += '<section id="verses" class="bp-verses">' + versesHtml(pdv, term, READER_URL) + '</section>';

  // Easton's — open by default when no synthesis, else collapsed
  var eastonTag  = bpArticle && bpArticle.intro ? 'details' : 'div';
  var eastonHead = bpArticle && bpArticle.intro
    ? '<summary><span class="vs-dict-src-badge" data-dict-src="easton">E</span>' +
      '<span class="bp-src-section__name">Easton\'s Bible Dictionary</span>' +
      '<span class="bp-src-section__toggle">▸</span></summary>'
    : '<div class="bp-src-section__head"><span class="vs-dict-src-badge" data-dict-src="easton">E</span>' +
      '<span class="bp-src-section__name">Easton\'s Bible Dictionary</span></div>';

  if (eastonFull) {
    html += '<' + eastonTag + ' class="bp-src-section" id="easton">' +
      eastonHead +
      '<div class="bp-src-section__body" data-wikilink-src="easton">' + (eastonFull.html || '') + '</div>' +
      '</' + eastonTag + '>';
  }

  if (smithFull) {
    html += '<details class="bp-src-section" id="smith">' +
      '<summary>' +
        '<span class="vs-dict-src-badge" data-dict-src="smith">S</span>' +
        '<span class="bp-src-section__name">Smith\'s Bible Dictionary</span>' +
        '<span class="bp-src-section__toggle">▸</span>' +
      '</summary>' +
      '<div class="bp-src-section__body" data-wikilink-src="smith">' + (smithFull.html || '') + '</div>' +
    '</details>';
  }

  if (isbeFull) {
    html += '<details class="bp-src-section" id="isbe">' +
      '<summary>' +
        '<span class="vs-dict-src-badge" data-dict-src="isbe">IS</span>' +
        '<span class="bp-src-section__name">Int\'l Standard Bible Encyclopaedia</span>' +
        '<span class="bp-src-section__toggle">▸</span>' +
      '</summary>' +
      '<div class="bp-src-section__body" data-wikilink-src="isbe">' + (isbeFull.html || '') + '</div>' +
    '</details>';
  }

  // Tier 1: the text. A region's map frame sits above the verses, so it is started now, as before (its
  // map is drawn in tier 4), and the #verses jump (wireVerses) lands right. A Question card already in
  // place (the built page's) is kept at the top.
  var keptCard = bodyEl.querySelector(':scope > .bp-qcard'), pageCard = _bpPageData(slug) && _bpPageData(slug).qcard;
  bodyEl.innerHTML = html;
  if (keptCard) bodyEl.insertBefore(keptCard, bodyEl.firstChild);
  else if (pageCard) bodyEl.insertAdjacentHTML('afterbegin', _qcardHtml(pageCard));
  if (cat === 'regions') _renderRegionMap(container, slug, term);

  // Tier 2: verse links and article links in the text, diagrams and pictures.
  var tier2 = _bpNextTier(function () {
    if (!live()) return;
    var dgEl = bodyEl.querySelector('.bp-diagrams');
    var drawDiagrams = function () {
      import('./biblepedia-diagrams.js').then(function (m) {
        if (!live()) return;
        return Promise.resolve(m.renderDiagrams(dgEl, slug)).then(function () {
          // A link to one drawing (#diagram-passion-week): go to it once it is drawn.
          var want = /^#diagram-/.test(location.hash) && document.getElementById(decodeURIComponent(location.hash.slice(1)));
          if (want) want.scrollIntoView();
        });
      }).catch(function () { /* offline without the module: the article reads fine without it */ });
    };
    // Drawn when the reader comes near them (they sit under the text): a long article's diagrams were
    // a large share of its load-time layout (UX review F5, Trinity). The empty mount is display:none,
    // which an IntersectionObserver never sees, so the block after it marks the place.
    var dgNext = dgEl && dgEl.nextElementSibling;
    if (dgNext && !/^#diagram-/.test(location.hash)) _bpWhenNear(dgNext, drawDiagrams); else if (dgEl) drawDiagrams();
    wireRefLinks(bodyEl);
    if (bodyEl.querySelector('#verses')) wireVerses(bodyEl.querySelector('#verses'));
    // Auto-wikify the source dictionary bodies, the synthesis intro and the folded facet sections, so
    // article mentions become links. _wikifyLinks skips text already inside a/.wiki-link/[data-ref], so
    // hand-authored wiki-links and the verse refs wired just above are left untouched. Each block gets
    // its own first-occurrence set, so a folded block linked on opening comes out the same.
    bodyEl.querySelectorAll('[data-wikilink-src], .bp-synthesis, .bp-facet__body').forEach(function (el) {
      _bpWikifyWhenShown(el, slug);
    });
  });

  // Tier 3: the sections and side panels from other sources (tier 4, the maps, wait inside them).
  return tier2.then(function () { return _bpNextTier(function () {
    if (!live()) return;
    // "In the Library" panel — surfaces full-text Library docs for articles that ARE a Library
    // work (e.g. a creed) or are a church father whose writings are in the Library.
    _renderLibraryPanel(container, bpArticle);
    // "Location" panel — interactive mini-map for place articles (coords from place-coords.json).
    var panels = [_renderAskedPanel(container, slug), _renderLocationPanel(container, slug, cat, term)];
    // After the whole article body (Nave's and Original Languages sections are added to it later).
    var encAlso = container.querySelector('.bp-enc-also') || document.createElement('div');
    encAlso.className = 'bp-enc-also';
    bodyEl.parentNode.appendChild(encAlso);
    encycLookup(encAlso, term);

  // Nave's section + Quick Info: load together to avoid double fetch
  var naveSlugs = (bpArticle && bpArticle.nave_slugs) ||
                  (bpIdx && (bpIdx.nave_topics || []).map(function (t) { return t.slug; })) ||
                  [];

  var doWithNave = function (naveTopics) {
    // Append Nave's section to body
    if (naveTopics && naveTopics.length) {
      var naveEl = document.createElement('details');
      naveEl.className = 'bp-src-section';
      naveEl.id = 'nave';
      naveEl.innerHTML =
        '<summary>' +
          '<span class="vs-dict-src-badge" data-dict-src="nave">N</span>' +
          '<span class="bp-src-section__name">Nave\'s Topical Bible</span>' +
          '<span class="bp-src-section__toggle">▸</span>' +
        '</summary>' +
        '<div class="bp-src-section__body">' + _naveBodyHtml(naveTopics) + '</div>';
      bodyEl.appendChild(naveEl);
      wireRefLinks(naveEl);
    }

    // Fetch and append Original Language Connections section. The built article page says whether this
    // article has word data (data-bp-words); then the request is skipped when it has none.
    var _bpMain = document.querySelector('main[data-bp-slug]');
    // Opened in place (no page of its own here): the light index marks the articles with word data (w: 1).
    var _ie = _bpIdxMap && _bpIdxMap[slug];
    var _noWords = _bpMain && _bpMain.getAttribute('data-bp-slug') === slug ? _bpMain.getAttribute('data-bp-words') === '0'
      : !!(_ie && !_ie.w && _bpIdxFlagsWords());
    (_noWords ? Promise.resolve({ ok: false }) : fetch(BP_STRONGS_URL + slug + '.json'))
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (data) {
        if (data && data.connections && data.connections.length) {
          // Group all original-language words into one collapsible section (like the
          // Nave's / Easton sections), each word a collapsed card inside it.
          var nWords = data.connections.length;
          var slEl = document.createElement('details');
          slEl.className = 'bp-src-section';
          slEl.id = 'bp-strongs';
          slEl.innerHTML =
            '<summary class="bp-src-section__head">' +
              '<span class="vs-dict-src-badge" data-dict-src="strongs">OL</span>' +
              '<span class="bp-src-section__name">Original Languages' +
                ' <span class="bp-src-section__count">(' + nWords + ' word' + (nWords !== 1 ? 's' : '') + ')</span>' +
              '</span>' +
              '<span class="bp-src-section__toggle">▸</span>' +
            '</summary>' +
            '<div class="bp-src-section__body">' + _renderStrongsSection(data.connections) + '</div>';
          bodyEl.appendChild(slEl);
        }
      })
      .catch(function () {});

    // Render the Quick Info sidebar, then add the async "Member of" row into it
    _renderQuickInfo(container, cat, hitch, eastonFull, smithFull, isbeFull, bpArticle, bpIdx);
    // Cross-cutting motif overlay: secondary badge + Quick Info row + "Fulfilled in" panel.
    // Called here (after Quick Info is built) so its async row injects into a populated panel,
    // matching _renderMemberOf's timing contract. Their promises say when the rows are in.
    return [_renderMemberOf(container, slug), _renderRegionOf(container, slug),
            _renderGroupMembers(container, slug), _renderMotif(container, slug)];
  };

  var pageNave = _bpPageData(slug) && _bpPageData(slug).nave, rows;
  if (pageNave) {
    rows = Promise.resolve(doWithNave(pageNave));
  } else if (naveSlugs.length) {
    rows = _naveLoad().then(function () {
      var topics = naveSlugs
        .map(function (s) { return _naveMap && _naveMap[s]; })
        .filter(Boolean);
      return live() ? doWithNave(topics) : [];
    }).catch(function () { return live() ? doWithNave([]) : []; });
  } else {
    rows = Promise.resolve(doWithNave([]));
  }
  // Tier 3 is done when its panels and Quick Info rows are in (each settles, found or not).
  var settle = function (p) { return Promise.resolve(p).catch(function () {}); };
  return Promise.all(panels.map(settle).concat([rows.then(function (list) { return Promise.all((list || []).map(settle)); })]));
  }); }).then(live);
}

// ── Facet sections (umbrella folds: sub-topics as collapsible anchored <details>) ──────────────
// INTENT: A major article (God, Offering, Feast, Jesus Christ) absorbs closely-related sub-topics
//   as collapsible sections, each with its own anchor + key verses. The former standalone article
//   redirects to ?a=<parent> with an `anchor`, so every old link/term-tag lands on the right section.
// DATA: bpArticle.sections = [{ anchor, title, body(HTML), key_refs[] }]. Folded by
//   scripts/apply-biblepedia-umbrellas.py (registry: data/biblepedia/umbrellas.json).
// VERIFY: Open ?a=wrath → the God article renders with the "Wrath of God" <details> open and
//   scrolled into view; collapsing/expanding sections lets the reader manage the page.
function _facetSectionsHtml(bpArticle) {
  var secs = bpArticle && bpArticle.sections;
  if (!secs || !secs.length) return '';

  var items = secs.map(function (s) {
    var refs = (s.key_refs || []).map(function (r) {
      return '<a class="dict-ref-chip ref" data-ref="' + escHtml(r) + '">' + escHtml(r) + '</a>';
    }).join('');
    return '<details class="bp-facet" id="' + escHtml(s.anchor) + '">' +
      '<summary class="bp-facet__summary">' +
        '<span class="bp-facet__title">' + escHtml(s.title) + '</span>' +
        '<span class="bp-facet__toggle">▸</span>' +
      '</summary>' +
      '<div class="bp-facet__body">' + (s.body || '') +
        (refs ? '<div class="bp-facet__refs">' + refs + '</div>' : '') +
      '</div>' +
    '</details>';
  }).join('');

  return '<div class="bp-facets"><h2 class="bp-facets__head">Aspects</h2>' + items + '</div>';
}

// Open + scroll to a facet section by anchor (from a redirect's anchor or a #hash).
function _openFacet(container, anchor) {
  var root = container || document;
  var el;
  try { el = root.querySelector('#' + (window.CSS && CSS.escape ? CSS.escape(anchor) : anchor)); }
  catch (e) { el = null; }
  if (!el || el.className.indexOf('bp-facet') === -1) return;
  el.open = true;
  el.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ── "Member of" backlink (group membership) ───────────────────────────────────
// INTENT: An article that belongs to one or more curated groups (the Twelve Apostles, the
//   Trinity, the kings of Judah…) lists those groups as a "Member of" row in the Quick Info
//   sidebar panel — the reverse direction of a group article's link_table. Data: groups.json.
// VERIFY: Open ?a=jesus-christ → Quick Info shows a "Member of" row linking to The Holy Trinity.
//   Open ?a=jerusalem (in no group) → no such row appears.
function _renderMemberOf(container, slug) {
  var panel = container.querySelector('#bp-quickinfo-body');
  if (!panel) return;
  return _bpGroupsLoad().then(function (data) {
    var groups = (data && data.groups) || [];
    var belongs = groups.filter(function (g) {
      return (g.members || []).indexOf(slug) !== -1;
    });
    if (!belongs.length || !panel.isConnected) return;

    var links = belongs.map(function (g) {
      return '<a class="wiki-link" href="' +
        escHtml(BIBLEPEDIA_URL + '?a=' + encodeURIComponent(g.id)) + '">' +
        escHtml(g.name) + '</a>';
    }).join('');

    var row = document.createElement('div');
    row.className = 'bp-qi-row';
    row.innerHTML = '<span class="bp-qi-label">Member of</span>' +
      '<div class="bp-qi-groups">' + links + '</div>';
    // Place it just after the Category row (the first row) for prominence.
    var first = panel.querySelector('.bp-qi-row');
    if (first && first.nextSibling) panel.insertBefore(row, first.nextSibling);
    else panel.appendChild(row);
  });
}

// ── "In the region" Quick Info row (reverse of a region's member tables) ───────────────────────
// INTENT: A place/event/person that belongs to one or more anchor regions lists those regions as an
//   "In the region" row in Quick Info — the reverse of the region article's member tables and hero
//   map. Lets the reader jump from, say, Capernaum up to the Galilee region hub. Data: regions.json.
// VERIFY: Open ?a=capernaum → Quick Info shows "In the region: Galilee". ?a=moses → "Egypt".
//   ?a=covenant (no region) → no such row.
function _renderRegionOf(container, slug) {
  var panel = container.querySelector('#bp-quickinfo-body');
  if (!panel) return;
  return _bpRegionsLoad().then(function (data) {
    if ((data.regions || {})[slug]) return;   // a region article doesn't link to itself
    var hits = _bpRegionsByMember(data)[slug] || [];
    if (!hits.length || !panel.isConnected) return;

    // De-dupe regions (a person can appear in several member lists of one region).
    var seen = {}, links = [];
    hits.forEach(function (h) {
      if (seen[h.id]) return;
      seen[h.id] = 1;
      links.push('<a class="wiki-link" href="' +
        escHtml(BIBLEPEDIA_URL + '?a=' + encodeURIComponent(h.id)) + '">' + escHtml(h.name) + '</a>');
    });

    var row = document.createElement('div');
    row.className = 'bp-qi-row';
    row.innerHTML = '<span class="bp-qi-label">In the region</span>' +
      '<div class="bp-qi-groups">' + links.join('') + '</div>';
    var first = panel.querySelector('.bp-qi-row');
    if (first && first.nextSibling) panel.insertBefore(row, first.nextSibling);
    else panel.appendChild(row);
  });
}

// ── "Group members" Quick Info row (reverse of "Member of": shown on a group hub) ──────────────
// INTENT: A group hub article (apostles, trinity, kings-of-judah…) lists its members as a Quick
//   Info row linking each member's article — the sidebar counterpart to the in-body link table.
// VERIFY: Open ?a=apostles → Quick Info shows a "Group members" row of 13 linked names.
function _renderGroupMembers(container, slug) {
  var panel = container.querySelector('#bp-quickinfo-body');
  if (!panel) return;
  return _bpGroupsLoad().then(function (data) {
    var groups = (data && data.groups) || [];
    var grp = null;
    for (var i = 0; i < groups.length; i++) {
      if (groups[i].id === slug) { grp = groups[i]; break; }
    }
    if (!grp || !grp.members || !grp.members.length || !panel.isConnected) return;

    var links = grp.members.map(function (mid) {
      var e = _bpIdxMap && _bpIdxMap[mid];
      var name = (e && e.term) || mid.replace(/-/g, ' ');
      return '<a class="wiki-link" href="' +
        escHtml(BIBLEPEDIA_URL + '?a=' + encodeURIComponent(mid)) + '">' +
        escHtml(name) + '</a>';
    }).join('');

    var row = document.createElement('div');
    row.className = 'bp-qi-row';
    row.innerHTML = '<span class="bp-qi-label">Group members</span>' +
      '<div class="bp-qi-groups">' + links + '</div>';
    var first = panel.querySelector('.bp-qi-row');
    if (first && first.nextSibling) panel.insertBefore(row, first.nextSibling);
    else panel.appendChild(row);
  });
}

// ── Motif overlay (cross-cutting imagery/typology) ────────────────────────────
// INTENT: When an article is in the motif registry, mark it WITHOUT changing its category — a
//   secondary "Motif · <Family>" badge (and a "Type" badge for typological images) in the header,
//   a "Motif" Quick Info row linking to the family browse, and, for types, a "Fulfilled in" sidebar
//   panel rendering the shadow → fulfillment with its verse refs (wired by wireRefLinks).
// DATA: motifs.json keyed by article id (see _bpMotifsLoad). Adding/editing a motif is a data-only
//   change (re-run /tmp/build_motifs.py) — no code edit needed.
// VERIFY: Open ?a=lamb → header shows "Concept" + "Motif · Fauna" + "Type"; Quick Info has a Motif
//   row; a "Fulfilled in Christ" panel shows the Passover-lamb shadow and John 1:29 etc. as links.
//   Open ?a=heart → "Motif · Body & Garment" badge, Motif row, but NO fulfillment panel (not a type).
function _renderMotif(container, slug) {
  return _bpMotifsLoad().then(function (data) {
    var m = data && data.motifs && data.motifs[slug];
    if (!m) return;
    var families = data.families || {};
    var modeLabels = data.modes || {};
    var famName = (families[m.family] && families[m.family].name) || m.family;
    var isType  = (m.modes || []).indexOf('type') !== -1;

    // 1) Secondary header badge(s) — appended after the category badge, never replacing it.
    var badges = container.querySelector('.bp-article__badges');
    if (badges) {
      var pill = ' <span class="bp-cat-badge bp-cat-badge--motif" title="' +
        escHtml(m.gloss || '') + '">Motif · ' + escHtml(famName) + '</span>';
      if (isType) pill += ' <span class="bp-cat-badge bp-cat-badge--type">Type</span>';
      badges.insertAdjacentHTML('beforeend', pill);
    }

    // 2) Quick Info "Motif" row — family links to the browse view; modes shown as a sub-label.
    var qi = container.querySelector('#bp-quickinfo-body');
    if (qi && qi.isConnected) {
      var modeStr = (m.modes || []).map(function (md) { return escHtml(modeLabels[md] || md); }).join(', ');
      var row = document.createElement('div');
      row.className = 'bp-qi-row';
      row.innerHTML = '<span class="bp-qi-label">Motif</span>' +
        '<div class="bp-qi-motif">' +
          '<a class="wiki-link" href="' + escHtml(BIBLEPEDIA_URL + '?cat=motifs') + '">' +
            escHtml(famName) + '</a>' +
          (modeStr ? '<span class="bp-qi-motif__modes">' + modeStr + '</span>' : '') +
        '</div>';
      var first = qi.querySelector('.bp-qi-row');
      if (first && first.nextSibling) qi.insertBefore(row, first.nextSibling);
      else qi.appendChild(row);
    }

    // 3) "Fulfilled in" panel — only for types. Inserted after the Library panel (or, lacking it,
    //    after Quick Info), so the typology reads high in the sidebar like a key fact.
    if (m.typology) _renderMotifPanel(container, m.typology);
  });
}

// Render the shadow → fulfillment typology as a sidebar panel; refs become wired verse links.
function _renderMotifPanel(container, typ) {
  var anchor = container.querySelector('#bp-library-panel') || container.querySelector('#bp-quickinfo-panel');
  if (!anchor) return;
  var fulfilledIn = { christ: 'Christ', church: 'the Church', spirit: 'the Spirit',
                      'new-creation': 'the New Creation' }[typ.fulfilled_in] || 'Christ';
  var refs = (typ.refs || []).map(function (r) {
    return '<a class="dict-ref-chip ref" data-ref="' + escHtml(r) + '">' + escHtml(r) + '</a>';
  }).join('');

  var panel = document.createElement('div');
  panel.className = 'bp-sidebar-panel bp-motif-panel';
  panel.innerHTML =
    '<div class="bp-sidebar-panel__head">Fulfilled in ' + escHtml(fulfilledIn) + '</div>' +
    '<div class="bp-sidebar-panel__body">' +
      (typ.shadow ? '<div class="bp-motif-typ"><span class="bp-motif-typ__label">Shadow</span>' +
        '<p class="bp-motif-typ__text">' + escHtml(typ.shadow) + '</p></div>' : '') +
      (typ.fulfillment ? '<div class="bp-motif-typ"><span class="bp-motif-typ__label">Fulfillment</span>' +
        '<p class="bp-motif-typ__text">' + escHtml(typ.fulfillment) + '</p></div>' : '') +
      (refs ? '<div class="bp-motif-typ__refs">' + refs + '</div>' : '') +
    '</div>';
  anchor.insertAdjacentElement('afterend', panel);
  wireRefLinks(panel);
}

// ── Link tables (in-body, curated navigation grids) ───────────────────────────
// INTENT: Render hand-authored tables that link to each member of an enumerable group from
//   within the article body (e.g. the Twelve Apostles → each apostle's article). This is the
//   counterpart to the term-graph Connections sidebar: exhaustive and ordered, not inferred.
// DATA: bpArticle.link_tables = [{ title?, note?, columns:[…], rows:[{ id?, cells:[…] }] }].
//   The first cell of a row links to article ?a=<id> when id is present; other cells are plain
//   text. Verse references written as <a class="ref" data-ref> inside a cell are wired by the
//   caller's wireRefLinks(bodyEl); to keep that working, cell text is inserted as-is (callers
//   author trusted content) rather than escaped — matching how intro HTML is handled.
// VERIFY: Open ?a=apostles → a "The Twelve Apostles" table lists each apostle as a link that
//   opens their article; an article without link_tables renders nothing here.
function _linkTablesHtml(bpArticle) {
  var tables = bpArticle && bpArticle.link_tables;
  if (!tables || !tables.length) return '';

  return tables.map(function (t) {
    var cols = (t.columns || []).map(function (c) {
      return '<th>' + escHtml(c) + '</th>';
    }).join('');

    var rows = (t.rows || []).map(function (row) {
      var cells = (row.cells || []).map(function (cell, i) {
        if (i === 0 && row.id) {
          return '<td class="bp-link-table__name"><a class="wiki-link" href="' +
            escHtml(BIBLEPEDIA_URL + '?a=' + encodeURIComponent(row.id)) + '">' +
            escHtml(cell) + '</a></td>';
        }
        return '<td>' + cell + '</td>';
      }).join('');
      return '<tr>' + cells + '</tr>';
    }).join('');

    return '<div class="bp-link-table">' +
      (t.title ? '<h3 class="bp-link-table__title">' + escHtml(t.title) + '</h3>' : '') +
      '<div class="bp-link-table__scroll"><table>' +
        (cols ? '<thead><tr>' + cols + '</tr></thead>' : '') +
        '<tbody>' + rows + '</tbody>' +
      '</table></div>' +
      (t.note ? '<p class="bp-link-table__note">' + t.note + '</p>' : '') +
    '</div>';
  }).join('');
}

// ── "In the Library" sidebar panel ────────────────────────────────────────────
// INTENT: When an article corresponds to full texts in the Library (a creed/council, or a
//   church father whose works are held), link out so the reader can read the primary source.
//   Data lives in the article JSON's library_refs[] (built by the biblepedia→library map);
//   panel stays hidden when absent so ordinary articles are unaffected.
// VERIFY: Open ?a=augustine-of-hippo → "In the Library" lists Confessions, City of God, …, each
//   linking to library/read/?doc=<id>. Open ?a=jerusalem → panel is absent.
function _renderLibraryPanel(container, bpArticle) {
  var refs  = bpArticle && bpArticle.library_refs;
  var panel = container.querySelector('#bp-library-panel');
  var body  = container.querySelector('#bp-library-body');
  if (!panel || !body || !refs || !refs.length) return;

  var html = '<div class="bp-lib-refs">';
  refs.forEach(function (r) {
    html += '<a class="bp-lib-ref" href="' + escHtml(LIBRARY_READ_URL) +
              '?doc=' + encodeURIComponent(r.id) + '">' +
      '<span class="bp-lib-ref__title">' + escHtml(r.title) + '</span>' +
      (r.author ? '<span class="bp-lib-ref__meta">' + escHtml(r.author) + '</span>' : '') +
    '</a>';
  });
  html += '</div>';

  body.innerHTML = html;
  panel.style.display = '';
}

// "Questions people ask": the Questions (written answers, /biblepedia/q/<slug>/) that send the reader to this article,
// and the question card above the article text: one question whose subject this is gets its short answer
// (search-index/asked/<slug>.json), several get a list (the same rule as src/pages/biblepedia/[slug]). Links in the
// article text to a moved /answers/<slug>/ address are pointed at the Question.
function _qUrl(s) { return _resolve('../../biblepedia/q/' + s + '/'); }
// The Question card from the page data (src/lib/biblepedia-pages.mjs qcard); the same markup as the built page's.
function _qcardHtml(q) {
  if (q.one) return '<a class="bp-qcard" href="' + escHtml(_qUrl(q.one.slug)) + '"><span class="bp-qcard__head">' +
    '<span class="bp-cat-badge bp-cat-badge--question">Question</span><span class="bp-qcard__q">' + escHtml(q.one.question) + '</span></span>' +
    '<span class="bp-qcard__a">' + escHtml(q.one.short || '') + '</span><span class="bp-qcard__go">The full answer →</span></a>';
  return '<div class="bp-qcard"><span class="bp-qcard__head"><span class="bp-cat-badge bp-cat-badge--question">Questions</span>' +
    '<span class="bp-qcard__q">Asked about this</span></span><ul class="bp-q-list">' + (q.many || []).map(function (a) {
      return '<li><a href="' + escHtml(_qUrl(a.slug)) + '">' + escHtml(a.question) + '</a></li>';
    }).join('') + '</ul></div>';
}
function _renderAskedPanel(container, slug) {
  return fetch(BP_ANSWERS_URL).then(function (r) { return r.ok ? r.json() : {}; }).then(function (all) {
    var moved = all._moved || [];
    container.querySelectorAll('#bp-article-body a[href*="/answers/"]').forEach(function (a) {
      var m = /\/answers\/([a-z0-9-]+)\/(#.*)?$/.exec(a.getAttribute('href') || '');
      if (m && moved.indexOf(m[1]) !== -1) a.setAttribute('href', _qUrl(m[1]) + (m[2] || ''));
    });
    var list = all[slug], panel = container.querySelector('#bp-asked-panel'), body = container.querySelector('#bp-asked-body');
    if (!list || !panel || !body) return;
    body.innerHTML = '<div class="bp-lib-refs">' + list.map(function (a) {
      return '<a class="bp-lib-ref bp-asked" href="' + escHtml(_qUrl(a[0])) + '"><span class="bp-lib-ref__title">' + escHtml(a[1]) + '</span></a>';
    }).join('') + '</div>';
    panel.style.display = '';
    var about = list.filter(function (a) { return a[2]; });
    var lead = about.filter(function (a) { return a[0] === slug; })[0] || (about.length === 1 ? about[0] : null);
    var bodyEl = container.querySelector('#bp-article-body');
    if (!bodyEl || !about.length || bodyEl.querySelector('.bp-qcard')) return;
    if (!lead) {
      bodyEl.insertAdjacentHTML('afterbegin', '<div class="bp-qcard"><span class="bp-qcard__head">' +
        '<span class="bp-cat-badge bp-cat-badge--question">Questions</span><span class="bp-qcard__q">Asked about this</span></span>' +
        '<ul class="bp-q-list">' + about.map(function (a) { return '<li><a href="' + escHtml(_qUrl(a[0])) + '">' + escHtml(a[1]) + '</a></li>'; }).join('') +
        '</ul></div>');
      return;
    }
    fetch(_resolve('../search-index/asked/' + lead[0] + '.json')).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
      if (!d || bodyEl.querySelector('.bp-qcard') || !bodyEl.isConnected) return;
      bodyEl.insertAdjacentHTML('afterbegin', '<a class="bp-qcard" href="' + escHtml(_qUrl(lead[0])) + '"><span class="bp-qcard__head">' +
        '<span class="bp-cat-badge bp-cat-badge--question">Question</span><span class="bp-qcard__q">' + escHtml(d.q || lead[1]) + '</span></span>' +
        '<span class="bp-qcard__a">' + escHtml(d.a || '') + '</span><span class="bp-qcard__go">The full answer →</span></a>');
    }).catch(function () {});
  }).catch(function () {});
}

// ── Location mini-map panel (place articles only) ─────────────────────────────

function _locNorm(s) { return (s || '').toLowerCase().replace(/[^a-z0-9]+/g, ''); }

// INTENT: For a place-category article, fetch its coordinate and inject a small interactive
//   Leaflet map ("Location" panel) just below Quick Info — close zoom + green pin when the site
//   is identified, wide zoom + amber pin + "Location uncertain" badge when disputed, and a wide
//   regional view + "Approximate region" badge when only a territory is known. Places with no
//   known location (absent from place-coords.json) get no panel at all.
// CHANGE? Coordinates/confidence come from data/maps/place-coords.json (scripts/build-place-coords.py).
//   The panel is inserted via insertAdjacentElement after #bp-quickinfo-panel, so it depends on the
//   sidebar shell built in _renderArticleShell; the "Open in full map" link targets the Maps page's
//   ?focus=lat,lon,zoom handler in assets/js/maps.js — keep that param contract in sync.
// VERIFY: ?a=jerusalem → green pin, close zoom, no badge. ?a=petra → amber pin + "Location
//   uncertain" + faint alt pins. ?a=zabulon → wide view + "Approximate region". ?a=cave → no panel.
function _renderLocationPanel(container, slug, cat, term) {
  if (cat !== 'places') return;
  var qi = container.querySelector('#bp-quickinfo-panel');
  if (!qi) return;
  return _placeCoordsLoad().then(function (coords) {
    var e = coords[slug];
    if (!e) return;  // unknown location → no map panel

    var zoom  = e.conf === 'identified' ? 11 : (e.conf === 'region' ? 7 : 8);
    var badge = '';
    if (e.conf === 'disputed') {
      badge = '<span class="bp-loc-badge bp-loc-badge--disputed">Location uncertain</span>';
    } else if (e.conf === 'region') {
      badge = '<span class="bp-loc-badge bp-loc-badge--region">Approximate region</span>';
    }
    // "Identified with X" only when the source headword differs from the article title (e.g.
    // Petra → Sela), and not for region fallbacks (whose name is just the article term).
    var idNote = (e.name && e.source !== 'region' && _locNorm(e.name) !== _locNorm(term))
      ? '<p class="bp-loc-id">Identified with ' + escHtml(e.name) + '</p>' : '';
    var focusUrl = MAPS_URL + '?focus=' + e.lat + ',' + e.lon + ',' + zoom;

    var panel = document.createElement('div');
    panel.className = 'bp-sidebar-panel bp-location-panel';
    panel.innerHTML =
      '<div class="bp-sidebar-panel__head">Location' + badge + '</div>' +
      '<div class="bp-sidebar-panel__body">' +
        '<div class="bp-loc-map"></div>' +
        idNote +
        '<div class="bp-loc-foot">' +
          '<a class="bp-loc-openmap" href="' + escHtml(focusUrl) + '">Open in full map →</a>' +
          '<span class="bp-loc-attr">Locations: ' +
            '<a href="https://www.openbible.info/geo/" target="_blank" rel="noopener">OpenBible.info</a> (CC BY)' +
          '</span>' +
        '</div>' +
      '</div>';
    qi.insertAdjacentElement('afterend', panel);

    // Tier 4: the map is built once the page is idle and the panel is near the view (its height is fixed).
    new Promise(function (res) { _bpWhenNear(panel.querySelector('.bp-loc-map'), res); }).then(function () {
      var mapEl = panel.querySelector('.bp-loc-map');
      // scrollWheelZoom off so the map doesn't trap page scroll on a long article
      var map = L.map(mapEl, { zoomControl: true, attributionControl: true, scrollWheelZoom: false });
      addBaseMap(map);
      map.setView([e.lat, e.lon], zoom);
      var color = e.conf === 'identified' ? '#2f7d32' : (e.conf === 'region' ? '#c47a2a' : '#c08a2a');
      L.circleMarker([e.lat, e.lon], {
        radius: e.conf === 'region' ? 11 : 8, color: color, weight: 3,
        fillColor: color, fillOpacity: e.conf === 'region' ? 0.15 : 0.4
      }).addTo(map).bindPopup(escHtml(term));
      // Competing identifications for disputed sites, shown faint
      (e.alts || []).forEach(function (a) {
        L.circleMarker([a.lat, a.lon], {
          radius: 5, color: '#7a7a7a', weight: 2, fillColor: '#b8b8b8', fillOpacity: 0.35
        }).addTo(map).bindPopup('Alternative: ' + escHtml(a.name || ''));
      });
      // The panel was just inserted; the map measured a 0-height container mid-insert.
      setTimeout(function () { map.invalidateSize(); }, 60);
    }).catch(function () {
      // The map could not be drawn: a text note; the "Open in full map" link stays.
      var mapEl = panel.querySelector('.bp-loc-map');
      if (mapEl) mapEl.innerHTML = '<p class="bp-loc-id" style="padding:.6rem">Map unavailable offline.</p>';
    });
  });
}

// ── Region hero map (region articles only) ────────────────────────────────────
// Geometry (polygon backdrops) lives in data/maps/regions.json — coordOrder [lat,lon], same as
// Leaflet. One lazy, session-cached fetch shared across region articles in a session.
var _MAPS_REGIONS_URL = _resolve('../../data/maps/regions.json');
var _mapsRegionsCache = null;
function _mapsRegionsLoad() {
  if (!_mapsRegionsCache) {
    _mapsRegionsCache = fetch(_MAPS_REGIONS_URL)
      .then(function (r) { return r.ok ? r.json() : { regions: [] }; })
      .catch(function () { return { regions: [] }; });
  }
  return _mapsRegionsCache;
}

// INTENT: Build the interactive hero map for a region article — every member PLACE (green) and
//   EVENT (amber) as a hoverable circleMarker (tooltip = name) that, when it maps to an article,
//   navigates on click. If the registry names a map_region, its polygon is drawn underneath as
//   context. The view fits the markers' bounds (falling back to the registry `focus`). Place coords
//   come from place-coords.json; events are anchored by {at:<place id>} or explicit {coords:[lat,lon]}.
// CHANGE? Marker/colour contract is shared with the CSS legend (.bp-rmap-legend) and the single-pin
//   _renderLocationPanel palette; event anchoring + member ids come from data/biblepedia/regions.json
//   (validated by scripts/apply-biblepedia-regions.py). Polygon ids must exist in data/maps/regions.json.
// VERIFY: ?a=egypt → map with green place pins + 2 amber event pins inside a faint Egypt polygon;
//   hovering a pin shows its name, clicking "Rameses" opens that article. ?a=galilee → markers only
//   (no polygon), bounds hug the lake towns.
var RMAP_PLACE = '#2f7d32';   // green — matches identified-place pin in _renderLocationPanel
var RMAP_EVENT = '#c2410c';   // amber/rust — events, visually distinct from places
function _renderRegionMap(container, slug, term) {
  var mount = container.querySelector('#bp-region-map');
  if (!mount) return;
  Promise.all([_bpRegionsLoad(), _placeCoordsLoad(), _bpTagIdx()]).then(function (res) {
    var reg = ((res[0] && res[0].regions) || {})[slug];
    if (!reg) { mount.remove(); return; }   // not a registered region → no map
    var coords = res[1] || {};

    // Resolve every marker up front so we can drop the panel entirely if none resolve.
    var markers = [];   // {lat, lon, name, role, href?}
    var artHref = function (id) {
      return (_bpIdxMap && _bpIdxMap[id]) ? (BIBLEPEDIA_URL + '?a=' + encodeURIComponent(id)) : null;
    };
    var nameOf = function (id) {
      return (_bpIdxMap && _bpIdxMap[id] && _bpIdxMap[id].term) || id.replace(/-/g, ' ');
    };
    (reg.places || []).forEach(function (pid) {
      var c = coords[pid];
      if (c) markers.push({ lat: c.lat, lon: c.lon, name: nameOf(pid), role: 'place', href: artHref(pid) });
    });
    (reg.events || []).forEach(function (ev) {
      if (!ev) return;
      var lat, lon;
      if (ev.coords) { lat = ev.coords[0]; lon = ev.coords[1]; }
      else if (ev.at && coords[ev.at]) { lat = coords[ev.at].lat; lon = coords[ev.at].lon; }
      if (lat == null) return;
      markers.push({ lat: lat, lon: lon, name: nameOf(ev.id), role: 'event', href: artHref(ev.id) });
    });

    if (!markers.length && !reg.map_region) { mount.remove(); return; }

    var focus = reg.focus || [];
    var focusUrl = MAPS_URL + '?focus=' + (focus[0] || 0) + ',' + (focus[1] || 0) + ',' + (focus[2] || 7);
    mount.className = 'bp-region-map-wrap bp-sidebar-panel';
    mount.innerHTML =
      '<div class="bp-sidebar-panel__head">Map of ' + escHtml(term) +
        '<span class="bp-rmap-legend">' +
          '<span class="bp-rmap-legend__item"><i class="bp-rmap-dot bp-rmap-dot--place"></i>Places</span>' +
          '<span class="bp-rmap-legend__item"><i class="bp-rmap-dot bp-rmap-dot--event"></i>Events</span>' +
        '</span>' +
      '</div>' +
      '<div class="bp-region-map"></div>' +
      '<div class="bp-loc-foot">' +
        '<a class="bp-loc-openmap" href="' + escHtml(focusUrl) + '">Open in full map →</a>' +
        '<span class="bp-loc-attr">Locations: ' +
          '<a href="https://www.openbible.info/geo/" target="_blank" rel="noopener">OpenBible.info</a> (CC BY)' +
        '</span>' +
      '</div>';

    // Tier 4: the map is built once the page is idle and the map is near the view (its height is fixed).
    var geomP = new Promise(function (res) { _bpWhenNear(mount, res); })
      .then(function () { return reg.map_region ? _mapsRegionsLoad() : null; });
    geomP.then(function (g) { return [null, g]; }).then(function (r2) {
      var mapsDoc = r2[1];
      var mapEl = mount.querySelector('.bp-region-map');
      var map = L.map(mapEl, { zoomControl: true, attributionControl: true, scrollWheelZoom: false });
      addBaseMap(map);

      var bounds = [];

      // Polygon backdrop (context) drawn first so markers sit on top.
      if (reg.map_region && mapsDoc && mapsDoc.regions) {
        var geom = mapsDoc.regions.find(function (g) { return g.id === reg.map_region; });
        var periods = geom && geom.periods;
        if (periods && periods.length) {
          // Prefer the largest-extent period for a teaching backdrop (first is fine if one).
          var poly = (periods[0] && periods[0].coords) || [];
          if (poly.length) {
            L.polygon(poly, { color: '#5c3d1e', weight: 1.5, opacity: 0.5,
              fillColor: '#b8860b', fillOpacity: 0.08 }).addTo(map);
            poly.forEach(function (pt) { bounds.push(pt); });
          }
        }
      }

      markers.forEach(function (m) {
        var color = m.role === 'event' ? RMAP_EVENT : RMAP_PLACE;
        var cm = L.circleMarker([m.lat, m.lon], {
          radius: m.role === 'event' ? 7 : 6, color: color, weight: 2,
          fillColor: color, fillOpacity: m.role === 'event' ? 0.85 : 0.55,
          className: 'bp-rmap-marker'
        }).addTo(map);
        // Hover label (sticky tooltip); click navigates to the article when one exists.
        cm.bindTooltip(escHtml(m.name), { direction: 'top', opacity: 0.95 });
        if (m.href) {
          cm.on('click', function () { window.location.href = m.href; });
          cm.options.interactive = true;
          cm.getElement && cm.getElement() && (cm.getElement().style.cursor = 'pointer');
        }
        bounds.push([m.lat, m.lon]);
      });

      if (bounds.length >= 2) {
        map.fitBounds(bounds, { padding: [28, 28] });
      } else if (bounds.length === 1) {
        map.setView(bounds[0], (focus[2] || 9));
      } else if (focus.length >= 2) {
        map.setView([focus[0], focus[1]], focus[2] || 7);
      }
      // Container was measured mid-insert at 0 height; force a re-measure.
      setTimeout(function () { map.invalidateSize(); }, 60);
    }).catch(function () {
      var mapEl = mount.querySelector('.bp-region-map');
      if (mapEl) mapEl.innerHTML = '<p class="bp-loc-id" style="padding:.6rem">Map unavailable offline.</p>';
    });
  });
}

// ── Quick Info sidebar panel ──────────────────────────────────────────────────

function _renderQuickInfo(container, cat, hitch, eastonFull, smithFull, isbeFull, bpArticle, bpIdx) {
  var panel = container.querySelector('#bp-quickinfo-body');
  if (!panel) return;

  var meaning  = (bpArticle && bpArticle.hitchcock_meaning) ||
                 (bpIdx && bpIdx.hitchcock_meaning) ||
                 (hitch && hitch.meaning);
  var keyRefs  = (bpArticle && bpArticle.key_refs) || (bpIdx && bpIdx.key_refs) || [];

  var html = '';

  // Category
  html += '<div class="bp-qi-row">' +
    '<span class="bp-qi-label">Category</span>' +
    '<div>' + _catBadgeHtml(cat) + '</div>' +
  '</div>';

  // Name meaning (Hitchcock)
  if (meaning) {
    html += '<div class="bp-qi-row">' +
      '<span class="bp-qi-label">Name</span>' +
      '<span class="bp-qi-meaning">"' + escHtml(meaning) + '"</span>' +
    '</div>';
  }

  // Key Verses
  if (keyRefs.length) {
    html += '<div class="bp-qi-row">' +
      '<span class="bp-qi-label">Key Verses</span>' +
      '<div class="bp-qi-refs">' +
      keyRefs.slice(0, 5).map(function (r) {
        return '<a class="dict-ref-chip ref" data-ref="' + escHtml(r) + '">' + escHtml(r) + '</a>';
      }).join('') +
      '</div>' +
    '</div>';
  }

  // Sources
  var srcBadges = [];
  if (eastonFull) srcBadges.push('<span class="vs-dict-src-badge" data-dict-src="easton">E</span>');
  if (smithFull)  srcBadges.push('<span class="vs-dict-src-badge" data-dict-src="smith">S</span>');
  if (isbeFull)   srcBadges.push('<span class="vs-dict-src-badge" data-dict-src="isbe">IS</span>');
  if (meaning && (hitch || (bpArticle && bpArticle.hitchcock_meaning) || (bpIdx && bpIdx.hitchcock_meaning))) {
    srcBadges.push('<span class="vs-dict-src-badge" data-dict-src="hitchcock">H</span>');
  }

  if (srcBadges.length) {
    html += '<div class="bp-qi-row bp-qi-row--last">' +
      '<span class="bp-qi-label">Sources</span>' +
      '<div class="bp-qi-sources">' + srcBadges.join('') + '</div>' +
    '</div>';
  }

  panel.innerHTML = html;
  wireRefLinks(panel);
}

// ── Nave's topic body HTML ────────────────────────────────────────────────────

function _naveBodyHtml(naveTopics) {
  if (!naveTopics || !naveTopics.length) return '';
  var html = '';
  naveTopics.forEach(function (t) {
    var verses = t.verses || [];
    var title  = _topicTitle(t.title);
    html += '<div class="bp-nave-topic">' +
      '<p class="bp-nave-topic__title">' + escHtml(title) +
        ' <span class="bp-nave-topic__count">(' + verses.length + ' verses)</span></p>' +
      '<div class="bp-nave-topic__verses">';
    verses.slice(0, 60).forEach(function (v) {
      html += '<a class="ref" data-ref="' + escHtml(v) + '">' + escHtml(v) + '</a>';
    });
    if (verses.length > 60) {
      html += '<span class="bp-nave-topic__more">… and ' + (verses.length - 60) + ' more</span>';
    }
    html += '</div></div>';
  });
  return html;
}

// ── One topic of Nave's or Torrey's topical Bible ─────────────────────────────
// Every verse the topic lists, and our article on the subject when one carries the topic
// (index.json nave_topics) or has the same title.
// "ACCESS TO GOD" → "Access to God": the topical Bibles print their headings in capitals.
var _TOPIC_SMALL = { of: 1, the: 1, and: 1, 'in': 1, to: 1, 'for': 1, a: 1, an: 1, or: 1, 'with': 1, by: 1, on: 1, at: 1, from: 1 };
function _topicTitle(t) {
  return String(t).toLowerCase().replace(/[^\s(\-]+/g, function (w, i) {
    return i && _TOPIC_SMALL[w] ? w : w.charAt(0).toUpperCase() + w.slice(1);
  });
}
var TOPIC_WORKS = { nave: "Nave's Topical Bible", torrey: "Torrey's New Topical Textbook" };
function _showTopic(container, src, slug) {
  container.innerHTML = '<p class="bp-loading-init">Loading topic…</p>';
  var load = src === 'nave' ? _naveLoad() : _torreyLoad();
  Promise.all([load, _bpIdxLoad()]).then(function () {
    var t = (src === 'nave' ? _naveMap : _torreyMap) || {};
    t = t[slug];
    if (!t) { _bpGo(container, BIBLEPEDIA_URL + '?q=' + encodeURIComponent(slug.replace(/-/g, ' ')), true); return; }
    var title = _topicTitle(t.title);
    var verses = t.verses || [];
    var ours = null, low = t.title.toLowerCase();
    (_bpIdxData || []).forEach(function (e) {
      if (ours || !e.has_article || e.redirect) return;
      if ((src === 'nave' && (e.nave_topics || []).some(function (n) { return n.slug === slug; })) ||
          e.term.toLowerCase() === low) ours = e;
    });
    _bpSetTitle(title + ' — ' + TOPIC_WORKS[src]);
    container.innerHTML =
      '<nav class="bp-breadcrumb">' +
        '<a href="' + escHtml(BIBLEPEDIA_URL) + '">Biblepedia</a>' +
        '<span class="bp-breadcrumb__sep">›</span><span>' + escHtml(TOPIC_WORKS[src]) + '</span>' +
      '</nav>' +
      '<header class="bp-article__header">' +
        '<h1 class="bp-article__title">' + escHtml(title) + '</h1>' +
        '<p class="bp-enc-count">' + verses.length.toLocaleString() + ' verse' + (verses.length === 1 ? '' : 's') +
          ' in ' + escHtml(TOPIC_WORKS[src]) + '</p>' +
      '</header>' +
      (ours ? '<p class="bp-enc-ours">Our Biblepedia article: <a href="' + escHtml(_bpArticleUrl(ours.id)) + '">' +
        escHtml(ours.term) + '</a></p>' : '') +
      '<div class="bp-nave-topic"><div class="bp-nave-topic__verses">' +
        verses.map(function (v) { return '<a class="ref" data-ref="' + escHtml(v) + '">' + escHtml(v) + '</a>'; }).join('') +
      '</div></div>';
    wireRefLinks(container);
    _bpWireLinks(container.querySelector('.bp-breadcrumb'), 'a', container);
  }).catch(function () {
    container.innerHTML = '<p class="bp-loading-init">Could not load this topic.</p>';
  });
}

// ── Original Language Connections ─────────────────────────────────────────────

var _BOOK_ORDER = ['genesis','exodus','leviticus','numbers','deuteronomy','joshua','judges','ruth',
  '1samuel','2samuel','1kings','2kings','1chronicles','2chronicles','ezra','nehemiah','esther',
  'job','psalms','proverbs','ecclesiastes','songofsolomon','isaiah','jeremiah','lamentations',
  'ezekiel','daniel','hosea','joel','amos','obadiah','jonah','micah','nahum','habakkuk',
  'zephaniah','haggai','zechariah','malachi',
  'matthew','mark','luke','john','acts','romans','1corinthians','2corinthians','galatians',
  'ephesians','philippians','colossians','1thessalonians','2thessalonians','1timothy','2timothy',
  'titus','philemon','hebrews','james','1peter','2peter','1john','2john','3john','jude','revelation'];

var _BOOK_ABBREV = {genesis:'Gen',exodus:'Exo',leviticus:'Lev',numbers:'Num',deuteronomy:'Deu',
  joshua:'Jos',judges:'Jdg',ruth:'Rut','1samuel':'1Sa','2samuel':'2Sa','1kings':'1Ki',
  '2kings':'2Ki','1chronicles':'1Ch','2chronicles':'2Ch',ezra:'Ezr',nehemiah:'Neh',
  esther:'Est',job:'Job',psalms:'Ps',proverbs:'Pro',ecclesiastes:'Ecc',
  songofsolomon:'Sng',isaiah:'Isa',jeremiah:'Jer',lamentations:'Lam',ezekiel:'Ezk',
  daniel:'Dan',hosea:'Hos',joel:'Jol',amos:'Amo',obadiah:'Oba',jonah:'Jon',micah:'Mic',
  nahum:'Nah',habakkuk:'Hab',zephaniah:'Zep',haggai:'Hag',zechariah:'Zec',malachi:'Mal',
  matthew:'Mat',mark:'Mrk',luke:'Luk',john:'Jhn',acts:'Act',romans:'Rom',
  '1corinthians':'1Co','2corinthians':'2Co',galatians:'Gal',ephesians:'Eph',
  philippians:'Php',colossians:'Col','1thessalonians':'1Th','2thessalonians':'2Th',
  '1timothy':'1Ti','2timothy':'2Ti',titus:'Tit',philemon:'Phm',hebrews:'Heb',
  james:'Jas','1peter':'1Pe','2peter':'2Pe','1john':'1Jn','2john':'2Jn',
  '3john':'3Jn',jude:'Jud',revelation:'Rev'};

var _NT_START_IDX = 39; // index of 'matthew' in _BOOK_ORDER (0-based)

// INTENT: Each original-language word renders as an individually collapsible card
//   (collapsed by default) inside the one "Original Languages" section, so a word-rich
//   article shows a tidy list of informative title-bars the reader expands one at a time.
// CHANGE? Each word is a <details class="bp-sl-card"> with an informative <summary>
//   (code · lemma · transliteration · gloss · occurrence count); the heat map and stats
//   live in the body, shown only when expanded. The outer "Original Languages" wrapper
//   is built in _renderArticleShell. Heat-map cell logic unchanged.
// VERIFY: Open a Biblepedia article with original-language data (e.g. a person/word like
//   "aaron"); the "Original Languages" group lists collapsed word bars; each bar shows
//   the Strong's code, the Greek/Hebrew word, transliteration, gloss, and count; clicking
//   one expands its distribution heat map.
function _renderStrongsSection(connections) {
  return connections.map(function (c) {
    var isHeb  = c.lang === 'hebrew';
    var pct    = c.total > 0 ? Math.round((c.count / c.total) * 100) : 0;
    var langLabel = isHeb ? 'Hebrew' : 'Greek';
    var glossShort = c.gloss ? c.gloss.replace(/\.\s*$/, '') : '';

    // Build heat map cells
    var maxCount = Math.max.apply(null, _BOOK_ORDER.map(function (b) { return c.books[b] || 0; }));
    var ntIdx = _NT_START_IDX;
    var cells = _BOOK_ORDER.map(function (b, i) {
      var n      = c.books[b] || 0;
      var intens = maxCount > 0 ? Math.round((n / maxCount) * 100) : 0;
      var abbr   = _BOOK_ABBREV[b] || b;
      var isNT   = i >= ntIdx;
      var gap    = i === ntIdx ? '<span class="bp-sl-heatmap-gap"></span>' : '';
      return gap + '<span class="bp-sl-cell' + (n === 0 ? ' bp-sl-cell--zero' : '') +
        (isNT ? ' bp-sl-cell--nt' : '') + '"' +
        ' style="--intens:' + intens + '"' +
        ' title="' + escHtml(abbr) + (n ? ': ' + n : '') + '">' +
        '</span>';
    }).join('');

    // Informative title bar: code · word · transliteration · gloss · count
    var summary =
      '<summary class="bp-sl-card__head">' +
        '<span class="bp-sl-chevron" aria-hidden="true">▸</span>' +
        '<span class="bp-sl-code bp-sl-code--' + c.lang + '">' + escHtml(c.code) + '</span>' +
        '<span class="bp-sl-lemma">' + escHtml(c.lemma) + '</span>' +
        (c.translit ? '<span class="bp-sl-translit">' + escHtml(c.translit) + '</span>' : '') +
        (glossShort ? '<span class="bp-sl-gloss-inline">' + escHtml(glossShort) + '</span>' : '') +
        '<span class="bp-sl-count-chip" title="occurrences as this term">' + c.count + '×</span>' +
      '</summary>';

    var body =
      '<div class="bp-sl-card__body">' +
        '<div class="bp-sl-lang-line">' + langLabel +
          (c.gloss ? ' &middot; ' + escHtml(c.gloss) : '') + '</div>' +
        (c.def ? '<div class="bp-sl-def">' + escHtml(c.def) + '</div>' : '') +
        '<div class="bp-sl-stats">' +
          '<span class="bp-sl-count"><strong>' + c.count + '</strong> occurrence' + (c.count !== 1 ? 's' : '') + ' as this term</span>' +
          '<span class="bp-sl-pct">' + pct + '% of ' + c.total + ' total uses</span>' +
          '<a class="bp-sl-read-btn" href="' + escHtml(READER_URL + '?strongs=' + encodeURIComponent(c.code)) + '">' +
            'Read all in interlinear &#x2192;' +
          '</a>' +
        '</div>' +
        '<div class="bp-sl-heatmap" aria-label="Bible distribution">' + cells + '</div>' +
        '<div class="bp-sl-heatmap-legend">' +
          '<span>OT</span>' +
          '<span class="bp-sl-heatmap-legend__nt">NT</span>' +
        '</div>' +
      '</div>';

    return '<details class="bp-sl-card">' + summary + body + '</details>';
  }).join('');
}

// INTENT: Render the "(aka Calvary)" suffix on a search/dropdown result that is an alias
//   pointer (entry.redirect set). The entry stays visible in search so "Golgotha" still
//   surfaces a hit, but is labelled as routing to its canonical article. Click still uses the
//   alias id as data-slug; _showArticle resolves the redirect.
// CHANGE? Reads _bpIdxMap[redirect].term for the canonical display name; used by both
//   _showSearchResults and _showSearchDropdown.
// VERIFY: Search "Golgotha" — the result reads "Golgotha (aka Calvary)" and opens Calvary.
function _akaHtml(entry) {
  if (!entry || !entry.redirect) return '';
  var canon = _bpIdxMap && _bpIdxMap[entry.redirect];
  if (!canon) return '';
  return ' <span class="bp-result-aka">(aka ' + escHtml(canon.term) + ')</span>';
}

// ── Wiki-link injection ────────────────────────────────────────────────────────

function _wikifyLinks(root, currentSlug) {
  if (!_bpIdxData) return;

  if (!_wikiTitleMap) {
    _wikiTitleMap = {};
    _wikiTitles   = [];
    // INTENT: Build the term→article map for in-prose auto-linking. Besides full articles, an
    //   alias entry (has_article:false but redirect:<canonicalId>) must still tag its own term
    //   to the canonical article, and a canonical's `aliases` (alternate display names like
    //   "the place of a skull") must tag there too — so merging synonym articles never loses a
    //   link name. First registration of a key wins (titles are length-sorted below).
    // CHANGE? Mirrors the redirect/alias contract in _showArticle + data/biblepedia/merges.json.
    //   If you add a new alias term, no JS change is needed — it flows from index.json.
    // VERIFY: On the Calvary article, the word "Golgotha" in prose renders as a .wiki-link whose
    //   href is ?a=calvary (not ?a=golgotha, though that would also redirect).
    var _addWiki = function (label, target) {
      if (!label || label.length < 3 || !target) return;
      var key = label.toLowerCase();
      if (!_wikiTitleMap[key]) { _wikiTitleMap[key] = target; _wikiTitles.push(label); }
    };
    _bpIdxData.forEach(function (e) {
      var target = e.redirect || (e.has_article ? e.id : null);
      if (!target) return;
      _addWiki(e.term, target);
      (e.aliases || []).forEach(function (a) { _addWiki(a, e.id); });
    });
    _wikiTitles.sort(function (a, b) { return b.length - a.length; });
    // INTENT (speed): each title filed under its first word, so a text node tries only the titles whose
    //   first word it contains, not all of them (the Genesis article froze for 3.8 s on a phone-speed
    //   processor). A title can only match at a word boundary, where the node has the same first word, so
    //   the candidates hold every title that can match and the links are unchanged. Titles not starting
    //   with a word character are tried on every node.
    _wikiFirst = new Map();
    _wikiOdd   = [];
    _wikiKeys  = _wikiTitles.map(function (t) { return t.toLowerCase(); });
    _wikiTitles.forEach(function (title, i) {
      var w = /^\w+/.exec(_wikiKeys[i]);
      if (!w) { _wikiOdd.push(i); return; }
      var list = _wikiFirst.get(w[0]);
      if (list) list.push(i); else _wikiFirst.set(w[0], [i]);
    });
  }

  var skipTags = new Set(['script','style','svg','canvas','select','option','textarea','input','button','a']);
  var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
    acceptNode: function (node) {
      var p = node.parentElement;
      if (!p) return NodeFilter.FILTER_REJECT;
      if (skipTags.has(p.tagName.toLowerCase())) return NodeFilter.FILTER_REJECT;
      if (p.closest('a, .wiki-link, [data-ref]')) return NodeFilter.FILTER_REJECT;
      if (!node.textContent.trim()) return NodeFilter.FILTER_REJECT;
      return NodeFilter.FILTER_ACCEPT;
    }
  });

  var nodes = [];
  var n;
  while ((n = walker.nextNode())) nodes.push(n);

  var usedTitles = new Set([currentSlug]);

  nodes.forEach(function (textNode) {
    _wikifyTextNode(textNode, usedTitles);
  });
}

var _wikiTitleMap = null;
var _wikiTitles   = null;
var _wikiFirst    = null;   // first word (lower case) → indexes into _wikiTitles, longest title first
var _wikiOdd      = null;   // indexes of titles that do not start with a word character
var _wikiKeys     = null;   // _wikiTitles in lower case, made once

function _wikifyTextNode(textNode, usedTitles) {
  var text = textNode.textContent;
  if (text.length < 3) return;

  var result   = text;
  var lower    = text.toLowerCase();   // once: the loop stops at the first link it makes

  // Only titles whose first word is a word of this text, tried in the same longest-first order.
  var cand = _wikiOdd.slice(), seen = new Set(), words = lower.match(/\w+/g) || [];
  for (var w = 0; w < words.length; w++) {
    if (seen.has(words[w])) continue;
    seen.add(words[w]);
    var hits = _wikiFirst.get(words[w]);
    if (hits) for (var h = 0; h < hits.length; h++) cand.push(hits[h]);
  }
  cand.sort(function (a, b) { return a - b; });

  for (var c = 0; c < cand.length; c++) {
    var title = _wikiTitles[cand[c]];
    var key   = _wikiKeys[cand[c]];
    var slug  = _wikiTitleMap[key];
    if (!slug || usedTitles.has(slug)) continue;

    var idx = lower.indexOf(key);
    if (idx < 0) continue;

    var before = idx > 0 ? result[idx - 1] : ' ';
    var after  = idx + key.length < result.length ? result[idx + key.length] : ' ';
    if (/\w/.test(before) || /\w/.test(after)) continue;

    // INTENT (speed): cut the text node round the title and put the link in its place, instead of rebuilding
    //   the node as HTML in a new span (no HTML parse, and text holding "<" or "&" stays text).
    var mid = idx > 0 ? textNode.splitText(idx) : textNode;
    if (title.length < mid.length) mid.splitText(title.length);
    var a = document.createElement('a');
    a.className = 'wiki-link';
    a.setAttribute('href', BIBLEPEDIA_URL + '?a=' + encodeURIComponent(slug));
    a.textContent = mid.data;
    mid.parentNode.replaceChild(a, mid);
    usedTitles.add(slug);
    return;
  }
}

// ── Connections (precomputed link graph) ──────────────────────────────────────

// Contextual group labels by the CURRENT article's category, so a place shows "People here /
// Events here / Nearby places" while a person shows "Related people / Places / Events".
function _connLabels(curCat) {
  curCat = _normCat(curCat);
  var base = { people: 'People', places: 'Places', events: 'Events', concepts: 'Concepts',
               father: 'Church Fathers', commentator: 'Commentators', names: 'Names' };
  if (curCat === 'places') { base.people = 'People here'; base.events = 'Events here'; base.places = 'Nearby places'; }
  else if (curCat === 'people') { base.people = 'Related people'; }
  else if (curCat === 'events') { base.events = 'Related events'; }
  return base;
}

// INTENT: Render the typed Connections panel from the precomputed graph (links.json). Neighbours
//   are grouped by category with contextual headers and a backlink count; falls back to the
//   verse-based related list when the graph lacks an entry for this article.
// CHANGE? Reads _bpLinks.links[slug] = {indeg, conn:[[id,weight,basis]]}; neighbour term/category
//   come from _bpIdxMap. If links.json schema changes, update here.
// VERIFY: Open "jerusalem" → Connections shows "People here", "Events here", "Nearby places"
//   groups and "Referenced by N articles".
function _loadConnections(container, slug, bodies) {
  var el = container.querySelector('#bp-related-body');
  if (!el) return;
  var page = _bpPageData(slug);
  (page && 'links' in page ? Promise.resolve(null) : _bpLinksLoad()).then(function () {
    var node = page && 'links' in page ? page.links : (_bpLinks.links && _bpLinks.links[slug]);
    if (!node || !node.conn || !node.conn.length) {
      _loadRelatedArticles(container, bodies[0], bodies[1], bodies[2], slug);  // fallback
      return;
    }
    var labels = _connLabels(_bpIdxMap[slug] && _bpIdxMap[slug].category);
    var groups = {};
    node.conn.forEach(function (c) {
      var meta = _bpIdxMap && _bpIdxMap[c[0]];
      if (!meta) return;
      var cat = _normCat(meta.category);
      (groups[cat] || (groups[cat] = [])).push({ id: c[0], term: meta.term });
    });

    var html = '';
    if (node.indeg) {
      html += '<p class="bp-conn-backlinks">Referenced by <strong>' + node.indeg +
        '</strong> article' + (node.indeg !== 1 ? 's' : '') + '</p>';
    }
    ['people', 'places', 'events', 'concepts', 'father', 'commentator', 'names'].forEach(function (cat) {
      var items = groups[cat];
      if (!items || !items.length) return;
      html += '<div class="bp-conn-group">' +
        '<div class="bp-conn-group__head">' + escHtml(labels[cat] || cat) + '</div>' +
        '<div class="bp-related-list">';
      items.slice(0, 8).forEach(function (it) {
        html += '<button type="button" class="bp-related-item" data-slug="' + escHtml(it.id) + '">' +
          _catBadgeHtml(cat) +
          '<span class="bp-related-item__term">' + escHtml(it.term) + '</span>' +
          '<span class="bp-related-item__arrow">›</span>' +
        '</button>';
      });
      html += '</div></div>';
    });
    if (!html) { _loadRelatedArticles(container, bodies[0], bodies[1], bodies[2], slug); return; }
    el.innerHTML = html;
    el.querySelectorAll('.bp-related-item[data-slug]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        _bpGo(container.closest('#bp-container') || container, _bpArticleUrl(btn.dataset.slug));
      });
    });
  });
}

// ── Related articles (verse-co-occurrence fallback) ───────────────────────────

function _loadRelatedArticles(container, eastonFull, smithFull, isbeFull, currentSlug) {
  var relatedEl = container.querySelector('#bp-related-body');
  if (!relatedEl) return;

  var allRefs = [];
  var seen    = {};
  [eastonFull, smithFull, isbeFull].forEach(function (full) {
    if (!full || !full.refs) return;
    full.refs.forEach(function (r) { if (!seen[r]) { seen[r] = true; allRefs.push(r); } });
  });

  if (!allRefs.length) {
    relatedEl.innerHTML = '<p class="bp-sidebar-empty">No related articles found.</p>';
    return;
  }

  var bookIds = _refsToBookIds(allRefs);
  if (!bookIds.length) {
    relatedEl.innerHTML = '<p class="bp-sidebar-empty">No related articles found.</p>';
    return;
  }

  Promise.all(bookIds.slice(0, 5).map(function (bk) { return _loadVidxDict(bk); }))
    .then(function () {
      var scores = {};
      allRefs.forEach(function (ref) {
        var parsed = _parseRefSimple(ref);
        if (!parsed) return;
        var dictIdx = VIDX_CACHE['dict:' + parsed.bookId];
        if (!dictIdx) return;
        var ch = String(parsed.ch);
        var v  = String(parsed.v);
        if (dictIdx[ch] && dictIdx[ch][v]) {
          dictIdx[ch][v].forEach(function (e) {
            if (e.id !== currentSlug) scores[e.id] = (scores[e.id] || 0) + 1;
          });
        }
      });

      var ranked = Object.keys(scores)
        .map(function (id) { return { id: id, score: scores[id] }; })
        .sort(function (a, b) { return b.score - a.score; })
        .slice(0, 6);

      if (!ranked.length) {
        relatedEl.innerHTML = '<p class="bp-sidebar-empty">No related articles found.</p>';
        return;
      }

      var html = '<div class="bp-related-list">';
      ranked.forEach(function (item) {
        var meta = _bpIdxMap && _bpIdxMap[item.id];
        if (!meta) { meta = _dictMap && _dictMap[item.id]; }
        if (!meta) return;
        var cat  = meta.category || _detectCategory(item.id, meta.term, null, meta);
        html += '<button type="button" class="bp-related-item" data-slug="' + escHtml(item.id) + '">' +
          _catBadgeHtml(cat) +
          '<span class="bp-related-item__term">' + escHtml(meta.term) + '</span>' +
          '<span class="bp-related-item__arrow">›</span>' +
        '</button>';
      });
      html += '</div>';
      relatedEl.innerHTML = html;

      relatedEl.querySelectorAll('.bp-related-item[data-slug]').forEach(function (btn) {
        btn.addEventListener('click', function () {
          _bpGo(container.closest('#bp-container') || container, _bpArticleUrl(btn.dataset.slug));
        });
      });
    })
    .catch(function () {
      relatedEl.innerHTML = '<p class="bp-sidebar-empty">Could not load related articles.</p>';
    });
}

function _loadVidxDict(bookId) {
  var key = 'dict:' + bookId;
  if (VIDX_CACHE[key] !== undefined) return Promise.resolve();
  VIDX_CACHE[key] = null;
  return fetch(DICT_VIDX_URL + bookId + '.json')
    .then(function (r) { return r.ok ? r.json() : {}; })
    .then(function (d) { VIDX_CACHE[key] = d; })
    .catch(function ()  { VIDX_CACHE[key] = {}; });
}

// ── Category detection ────────────────────────────────────────────────────────

var PLACE_SIGNALS  = ['city', 'town', 'village', 'sea of', 'river', 'mount ', 'mountain',
                      'valley', 'region', 'land of', 'wilderness', 'plain of', 'well of', 'gate of'];
var PEOPLE_SIGNALS = ['son of', 'daughter of', 'father of', 'mother of', 'brother of',
                      'wife of', 'king of', 'priest', 'prophet', 'apostle'];

function _detectCategory(slug, term, hitch, meta) {
  if (!meta && !hitch) return 'concepts';
  var brief = ((meta && (meta.brief || '')) + ' ' + term).toLowerCase();
  for (var i = 0; i < PLACE_SIGNALS.length;  i++) { if (brief.indexOf(PLACE_SIGNALS[i])  >= 0) return 'places'; }
  for (var j = 0; j < PEOPLE_SIGNALS.length; j++) { if (brief.indexOf(PEOPLE_SIGNALS[j]) >= 0) return 'people'; }
  if (hitch) return 'names';
  return 'concepts';
}

// INTENT: Canonicalize a raw index category to one of the known plural keys so the UI
//   handles the singular variants the index still emits (concept/event) and the extra
//   categories (events, commentator) uniformly. See DATA-15 for the generator-side fix.
// CHANGE? If a new category is added to data/biblepedia/index.json, add it here AND give it
//   a badge in _catClass/_catBadgeHtml plus (optionally) a CATEGORY_TILES entry, or it falls
//   back to "concepts" and won't be browsable by tile.
// VERIFY: An article whose index category is "event" or "events" shows an "Event" badge
//   (orange), not "Concept".
function _normCat(cat) {
  switch (cat) {
    case 'person':      return 'people';
    case 'place':       return 'places';
    case 'concept':     return 'concepts';
    case 'name':        return 'names';
    case 'event':       return 'events';
    default:            return cat || 'concepts';
  }
}

function _catClass(cat) {
  cat = _normCat(cat);
  var map = { people: 'people', places: 'place', concepts: 'concept', names: 'name',
              events: 'event', father: 'father', commentator: 'commentator', regions: 'region' };
  return 'bp-cat-badge--' + (map[cat] || 'concept');
}

function _catBadgeHtml(cat) {
  cat = _normCat(cat);
  var labels = { people: 'Person', places: 'Place', concepts: 'Concept', names: 'Name',
                 events: 'Event', father: 'Church Father', commentator: 'Commentator', regions: 'Region' };
  return '<span class="bp-cat-badge ' + _catClass(cat) + '">' + escHtml(labels[cat] || 'Concept') + '</span>';
}

// INTENT: Re-point the breadcrumb + header category badges to `cat` after the article file reveals a
//   category the (stale, pre-rebuild) index didn't have — e.g. a promoted region. Keeps the visible
//   badge in sync with the body's behaviour without waiting for build-biblepedia-index.py.
// CHANGE? Targets the badge markup emitted by _renderArticleShell (breadcrumb .bp-cat-badge with the
//   inline font-size, and the first .bp-article__badges .bp-cat-badge). If that markup changes, update here.
function _syncCatBadges(container, cat) {
  var nc = _normCat(cat);
  var crumb = container.querySelector('.bp-breadcrumb .bp-cat-badge');
  if (crumb) {
    var cc = _crumbCat(nc);
    crumb.className = 'bp-cat-badge bp-crumb-cat ' + _catClass(nc);
    crumb.textContent = cc.label;
    if (crumb.tagName === 'A') crumb.setAttribute('href', BIBLEPEDIA_URL + '?cat=' + encodeURIComponent(cc.id));
  }
  var head = container.querySelector('.bp-article__badges .bp-cat-badge');
  if (head) head.outerHTML = _catBadgeHtml(nc);
}

// ── Browse / search helpers ───────────────────────────────────────────────────

// Accents fold away, so "nimes" finds Nîmes and "chatel" Châtel.
function _bpFold(t) { return String(t).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); }

// Returns entries whose term, or another name of the article (its `aliases`: "Calvary" for
// Golgotha), contains q, ranked by match quality. A name matched only through an alias comes back
// as {id: canonical, term: alias, redirect: canonical}, so it shows "Alias (aka Title)" and opens
// the article, like the redirect entries do.
function _searchTitleMatches(q) {
  if (!_bpIdxData) return [];
  q = _bpFold(q);
  var scored = [], terms = {};
  var rank = function (t) { return (t === q) ? 0 : t.startsWith(q) ? 1 : _wordStartsWith(t, q) ? 2 : 3; };
  _bpIdxData.forEach(function (e) {
    var t = _bpFold(e.term);
    if (t.indexOf(q) < 0) return;
    terms[t] = true;
    scored.push({ e: e, score: rank(t) });
  });
  _bpIdxData.forEach(function (e) {
    if (!e.has_article || e.redirect || !e.aliases) return;
    e.aliases.forEach(function (a) {
      var t = _bpFold(a);
      if (t.indexOf(q) < 0 || terms[t]) return;
      terms[t] = true;
      scored.push({ e: { id: e.id, term: a, redirect: e.id, has_article: false, category: e.category }, score: rank(t) });
    });
  });
  scored.sort(function (a, b) {
    if (a.score !== b.score) return a.score - b.score;
    var aP = a.e.has_article ? 0 : 1, bP = b.e.has_article ? 0 : 1;
    if (aP !== bP) return aP - bP;
    return a.e.term.localeCompare(b.e.term);
  });
  return scored.map(function (r) { return r.e; });
}

// Content matches: the site index (site-search.js, tools/build-site-index.mjs) searches the text of every
// Biblepedia article and the Questions, a few small files per word, instead of every description in
// index.json (460 KB compressed). It reads only Biblepedia's part of the index (search-index/site/head.json,
// d/a.json, d/b.json, then w/<prefix>.json per word); of a result, k, title and url. Articles already among the title matches are left out.
// → { arts: [index entries, best first], qs: [{ term: question, url }] }
// The rest of Biblepedia by title: the reference encyclopedias, Nave's and Torrey's topics, the diagrams
// (assets/js/bp-find.js; files from tools/build-assets.mjs). One small file per query: that of its longest word.
// → Promise of entries [kind, title, id, address?], best first; [] when the query's file is not known.
var _bpFindSplit = null, _bpFindFiles = {};
function _bpFind(q) {
  if (!_bpFindSplit) _bpFindSplit = fetch(_resolve('../bp-find/split.json'))
    .then(function (r) { return r.ok ? r.json() : []; }).catch(function () { return []; })
    .then(function (a) { return new Set(a); });
  return _bpFindSplit.then(function (split) {
    var k = findPick(q, split);
    if (!k) return [];
    if (!_bpFindFiles[k]) _bpFindFiles[k] = fetch(_resolve('../bp-find/' + k + '.json'))
      .then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; })
      .then(function (d) { if (!d) delete _bpFindFiles[k]; return d || []; });
    return _bpFindFiles[k].then(function (list) { return findMatches(list, q, true); });
  });
}
// Where an entry opens, and what it is called and marked.
function _bpFindHref(e) {
  if (e[3]) return e[3];
  if (e[0] === 'n') return BIBLEPEDIA_URL + '?nave=' + encodeURIComponent(e[2]);
  if (e[0] === 't') return BIBLEPEDIA_URL + '?torrey=' + encodeURIComponent(e[2]);
  if (e[0] === 'd') return BIBLEPEDIA_URL + '?cat=diagrams&d=' + encodeURIComponent(e[2]);
  return encHref(e[0].slice(1), e[2]);
}
function _bpFindTitle(e) { return e[0] === 'n' || e[0] === 't' ? _topicTitle(e[1]) : e[1]; }
function _bpFindBadge(e, reg) {
  if (e[0] === 'n') return '<span class="bp-find-badge">Nave\'s</span>';
  if (e[0] === 't') return '<span class="bp-find-badge">Torrey\'s</span>';
  if (e[0] === 'd') return '<span class="bp-find-badge">Diagram</span>';
  var w = (reg || []).find(function (x) { return x.code === e[0].slice(1); });
  return '<span class="bp-enc-badge" style="background:' + escHtml((w && w.color) || '#555') + '">' + escHtml((w && w.badge) || e[0].slice(1).toUpperCase()) + '</span>';
}

var _bpSite = null;
function _bpSiteSearch() {
  if (!_bpSite) _bpSite = createSiteSearch(function (p) {
    return fetch(_resolve('../' + p)).then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); });
  });
  return _bpSite;
}
function _bpContentMatches(q, titleIds) {
  return Promise.resolve(_bpSiteSearch().search(q, { kinds: ['a', 'b'], typing: true })).then(function (rows) {
    var arts = [], qs = [];
    (rows || []).forEach(function (r) {
      if (r.k === 'a') { qs.push({ term: r.title, url: r.url }); return; }
      var m = /\/biblepedia\/([^/?#]+)\/?$/.exec(r.url || '');
      var id = m && decodeURIComponent(m[1]);
      if (!id || titleIds.has(id)) return;
      arts.push((_bpIdxMap && _bpIdxMap[id]) || { id: id, term: r.title, category: 'concepts', has_article: true });
    });
    return { arts: arts, qs: qs };
  }, function () { return { arts: [], qs: [] }; });
}

function _wordStartsWith(termLower, q) {
  return termLower.split(/[\s\-]/).some(function (w) {
    return w.length > q.length && w.startsWith(q);
  });
}

function _buildOmniByLetter() {
  if (!_bpIdxData) return {};
  var byl  = {};
  var seen = {};
  // Every article is listed, even two with one title (Ammon the people and Ammon the region:
  // the category badge tells them apart). Another name is listed, marked "aka", unless an
  // article already carries that title.
  _bpIdxData.forEach(function (e) { if (!e.redirect) seen[e.term.toLowerCase()] = true; });
  _bpIdxData.forEach(function (e) {
    if (e.redirect && seen[e.term.toLowerCase()]) return;
    if (e.redirect) seen[e.term.toLowerCase()] = true;
    var letter = _bpFold(e.term.charAt(0)).toUpperCase();
    if (!byl[letter]) byl[letter] = [];
    byl[letter].push(e);
  });
  Object.keys(byl).forEach(function (l) {
    byl[l].sort(function (a, b) { return a.term.localeCompare(b.term); });
  });
  return byl;
}

function _getItemsByCategory(cat) {
  if (!_bpIdxData) return [];
  // AUD-22: compare on normalized categories so singular index variants (concept/event)
  // browse alongside their plural canonical form.
  cat = _normCat(cat);
  return _bpIdxData
    .filter(function (e) { return _normCat(e.category) === cat || (cat === 'names' && (e.hitchcock_meaning || e.hm)); })
    .sort(function (a, b) { return a.term.localeCompare(b.term); });
}

function _renderBrowseList(wrapper, items, container, inAddress) {
  var el = wrapper.querySelector('#bp-alpha-results') || wrapper;
  if (!items.length) {
    el.innerHTML = '<p style="color:var(--color-muted);font-style:italic;padding:.5rem">No entries found.</p>';
    return;
  }
  // Every entry is listed (a long category used to stop silently at 400). A long list gets a
  // letter bar: each letter is a filter that can be combined with others (tap A and B to see
  // only A and B entries). With inAddress the choice rides in the address as &l=ab, so Back
  // from an article, reload and sharing keep it; changing it replaces the address rather than
  // adding a history step per tap.
  function letterOf(item) {
    var c = _bpFold((item.term || item.label || '').charAt(0)).toUpperCase();
    return /[A-Z]/.test(c) ? c : '#';
  }
  var letters = [];
  if (items.length > 150) {
    var seen = {};
    items.forEach(function (item) { var l = letterOf(item); if (!seen[l]) { seen[l] = 1; letters.push(l); } });
    letters.sort(function (x, y) { return x === '#' ? -1 : y === '#' ? 1 : x < y ? -1 : 1; });
    if (letters.length < 2) letters = [];
  }
  var chosen = {};
  if (letters.length && inAddress) {
    (new URLSearchParams(window.location.search).get('l') || '').toUpperCase().split('').forEach(function (l) {
      if (letters.indexOf(l) >= 0) chosen[l] = true;
    });
  }

  var html = '';
  if (letters.length) {
    html += '<p class="bp-browse-count" aria-live="polite"></p>' +
      '<div class="bp-browse-letters" role="group" aria-label="Show only entries starting with these letters">' +
      '<button type="button" class="bp-browse-all" data-all="1">All</button>' +
      letters.map(function (l) {
        return '<button type="button" data-letter="' + escHtml(l) + '" aria-pressed="false"' +
          (l === '#' ? ' aria-label="Numbers and other characters"' : '') + '>' + escHtml(l) + '</button>';
      }).join('') + '</div>';
  }
  html += '<div class="bp-browse-list"></div>';
  el.innerHTML = html;
  var listEl = el.querySelector('.bp-browse-list'), countEl = el.querySelector('.bp-browse-count');

  function draw() {
    var any = Object.keys(chosen).length > 0, shown = 0, out = '';
    items.forEach(function (item) {
      if (any && !chosen[letterOf(item)]) return;
      shown++;
      var id = item.id || item.slug;
      out += '<a class="bp-browse-item" href="' + escHtml(_bpArticleUrl(id)) + '" data-slug="' + escHtml(id) + '">' +
        _catBadgeHtml(item.category || 'concepts') +
        '<span class="bp-browse-item__term">' + escHtml(item.term || item.label || '') + _akaHtml(item) + '</span>' +
      '</a>';
    });
    listEl.innerHTML = out;
    if (!letters.length) return;
    countEl.textContent = any
      ? shown.toLocaleString() + ' of ' + items.length.toLocaleString() + ' entries · starting with ' +
        letters.filter(function (l) { return chosen[l]; }).join(', ')
      : items.length.toLocaleString() + ' entries';
    el.querySelectorAll('.bp-browse-letters button[data-letter]').forEach(function (b) {
      var on = !!chosen[b.dataset.letter];
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.classList.toggle('bp-browse-letter--on', on);
    });
    var allBtn = el.querySelector('.bp-browse-all');
    allBtn.classList.toggle('bp-browse-letter--on', !any);
    allBtn.disabled = !any;
  }
  function save() {
    if (!inAddress) return;
    var u = new URL(window.location.href), v = letters.filter(function (l) { return chosen[l]; }).join('').toLowerCase();
    if (v) u.searchParams.set('l', v); else u.searchParams.delete('l');
    try { history.replaceState(history.state, '', u.toString()); } catch (err) { return; }
    _bpRouted = window.location.pathname + window.location.search;
  }
  if (letters.length) {
    el.querySelector('.bp-browse-letters').addEventListener('click', function (ev) {
      var b = ev.target.closest && ev.target.closest('button');
      if (!b) return;
      if (b.dataset.all) chosen = {};
      else if (chosen[b.dataset.letter]) delete chosen[b.dataset.letter];
      else chosen[b.dataset.letter] = true;
      draw(); save();
    });
  }
  draw();
  if (!el._bpWired) { el._bpWired = true; _bpWireLinks(el, 'a.bp-browse-item', container); }
}

// ── Lookup helpers ────────────────────────────────────────────────────────────

function _findByTitle(data, slug) {
  if (!data) return null;
  var term = slug.replace(/-/g, ' ').toLowerCase();
  for (var i = 0; i < data.length; i++) {
    var e = data[i];
    if ((e.term || e.title || '').toLowerCase() === term) return e;
  }
  return null;
}

function _findHitchByTitle(slug) {
  if (!_hitchData) return null;
  var term = slug.replace(/-/g, ' ').toLowerCase();
  for (var i = 0; i < _hitchData.length; i++) {
    if (_hitchData[i].term.toLowerCase() === term) return _hitchData[i];
  }
  return null;
}

function _refsToBookIds(refs) {
  var books     = [];
  var seenBooks = {};
  var ABBREVS   = _bookAbbrevMap();
  refs.forEach(function (ref) {
    var lower  = ref.toLowerCase().split(/\s+\d/)[0].trim();
    var bookId = ABBREVS[lower];
    if (bookId && !seenBooks[bookId]) { seenBooks[bookId] = true; books.push(bookId); }
  });
  return books;
}

function _parseRefSimple(ref) {
  var m = ref.match(/^([\w\s\.]+?)\s+(\d+)(?::(\d+))?/);
  if (!m) return null;
  var bk = m[1].replace(/\.$/, '').toLowerCase().trim();
  var bookId = _bookAbbrevMap()[bk];
  if (!bookId) return null;
  return { bookId: bookId, ch: parseInt(m[2], 10), v: m[3] ? parseInt(m[3], 10) : 1 };
}

function _bookAbbrevMap() {
  return {
    'genesis': 'genesis', 'exodus': 'exodus', 'leviticus': 'leviticus',
    'numbers': 'numbers', 'deuteronomy': 'deuteronomy', 'joshua': 'joshua',
    'judges': 'judges', 'ruth': 'ruth', '1 samuel': '1samuel', '2 samuel': '2samuel',
    '1 kings': '1kings', '2 kings': '2kings', '1 chronicles': '1chronicles',
    '2 chronicles': '2chronicles', 'ezra': 'ezra', 'nehemiah': 'nehemiah',
    'esther': 'esther', 'job': 'job', 'psalms': 'psalms', 'psalm': 'psalms',
    'proverbs': 'proverbs', 'ecclesiastes': 'ecclesiastes',
    'song of solomon': 'songofsolomon', 'isaiah': 'isaiah', 'jeremiah': 'jeremiah',
    'lamentations': 'lamentations', 'ezekiel': 'ezekiel', 'daniel': 'daniel',
    'hosea': 'hosea', 'joel': 'joel', 'amos': 'amos', 'obadiah': 'obadiah',
    'jonah': 'jonah', 'micah': 'micah', 'nahum': 'nahum', 'habakkuk': 'habakkuk',
    'zephaniah': 'zephaniah', 'haggai': 'haggai', 'zechariah': 'zechariah',
    'malachi': 'malachi',
    'matthew': 'matthew', 'mark': 'mark', 'luke': 'luke', 'john': 'john',
    'acts': 'acts', 'romans': 'romans', '1 corinthians': '1corinthians',
    '2 corinthians': '2corinthians', 'galatians': 'galatians', 'ephesians': 'ephesians',
    'philippians': 'philippians', 'colossians': 'colossians',
    '1 thessalonians': '1thessalonians', '2 thessalonians': '2thessalonians',
    '1 timothy': '1timothy', '2 timothy': '2timothy', 'titus': 'titus',
    'philemon': 'philemon', 'hebrews': 'hebrews', 'james': 'james',
    '1 peter': '1peter', '2 peter': '2peter', '1 john': '1john',
    '2 john': '2john', '3 john': '3john', 'jude': 'jude', 'revelation': 'revelation',
    'gen': 'genesis', 'ex': 'exodus', 'exod': 'exodus', 'lev': 'leviticus',
    'num': 'numbers', 'deut': 'deuteronomy', 'josh': 'joshua', 'judg': 'judges',
    '1 sam': '1samuel', '2 sam': '2samuel', '1 ki': '1kings', '2 ki': '2kings',
    '1 chr': '1chronicles', '2 chr': '2chronicles', 'neh': 'nehemiah',
    'esth': 'esther', 'ps': 'psalms', 'psa': 'psalms', 'prov': 'proverbs',
    'eccl': 'ecclesiastes', 'song': 'songofsolomon', 'isa': 'isaiah',
    'jer': 'jeremiah', 'lam': 'lamentations', 'ezek': 'ezekiel', 'dan': 'daniel',
    'hos': 'hosea', 'obad': 'obadiah', 'mic': 'micah', 'nah': 'nahum',
    'hab': 'habakkuk', 'zeph': 'zephaniah', 'hag': 'haggai', 'zech': 'zechariah',
    'mal': 'malachi', 'matt': 'matthew', 'rom': 'romans',
    '1 cor': '1corinthians', '2 cor': '2corinthians', 'gal': 'galatians',
    'eph': 'ephesians', 'phil': 'philippians', 'col': 'colossians',
    '1 thess': '1thessalonians', '2 thess': '2thessalonians',
    '1 tim': '1timothy', '2 tim': '2timothy', 'tit': 'titus', 'phlm': 'philemon',
    'heb': 'hebrews', 'jas': 'james', '1 pet': '1peter', '2 pet': '2peter',
    'rev': 'revelation'
  };
}

// ── Recent articles ───────────────────────────────────────────────────────────

function _getRecent() {
  try { return JSON.parse(localStorage.getItem(RECENT_KEY) || '[]'); }
  catch (e) { return []; }
}

function _addRecent(slug, term) {
  try {
    var list = _getRecent().filter(function (r) { return r.slug !== slug; });
    list.unshift({ slug: slug, term: term });
    if (list.length > RECENT_MAX) list = list.slice(0, RECENT_MAX);
    localStorage.setItem(RECENT_KEY, JSON.stringify(list));
  } catch (e) {}
}

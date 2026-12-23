/* search.js — Search page init, verse search, Strong's, explore/omni-search, topics search.
 *
 * Entry points:
 *   initSearchPage()  — called by entries/search.js only on search/index.html; wires the
 *                       full search UI. (The global sidebar Search button + hotkeys live
 *                       in core-boot.js buildSearchNav so other pages don't load this file.)
 *
 * The page has two top-level modes toggled by [data-search-tab]:
 *   "verse"   — full-text keyword search across all Bible book JSON files.
 *   "explore" — combined omni-search: verses preview + Nave's topics + Strong's + the rest of the site.
 *   ?in=<section> (site-search.js SCOPES) searches one section of the site only, with a button to widen it.
 *
 * Results are written to #bsw-search-output (verse tab) or #bsw-explore-output (explore tab).
 * Sort state ("relevance" | "canonical") is persisted in localStorage.
 *
 * CSS classes used here come from bible-ui.css; the ones that matter most:
 *   Verse cards:   .bsw-search-result, .bsw-search-result__ref, .bsw-search-result__text
 *   Load more:     .omni-see-all
 *   Explore:       .omni-section, .omni-section__head, .omni-section__title, .omni-section__count
 *   Strong's:      .omni-strongs-card and its BEM children
 *   Topics:        .omni-topic-chip, .omni-topic-chip__count
 *   Dictionary:    .search-dict-result, .sdr-head, .sdr-term, .sdr-source, .sdr-brief
 *   On the site:   .omni-site and its BEM children, .omni-site-kind chips; .search-scope for ?in=
 *   History:       .search-history-dropdown, .search-history-chips, .search-history-chip
 */
'use strict';

import {
  englishVersion, loadBook, parseRef, normalizeBook, metaBooks, bookLookup, bookOrder,
  READER_URL, STRONGS_ROOT, TOPICS_ROOT, TOPICS_INDEX_URL, DATA_ROOT,
  escHtml, computeTextSimilarity, _scoreResult,
  bookCache,
  _resolve,
  _torreyLoad, _torreyData, _hitchLoad, _hitchData
} from './core.js';

import { _naveLoad, _naveData } from './library.js';
import { createSearch, decodeVerseId, phraseScore, stemWord, topicHref, topicsFrom, wordsOf } from './search-index.js';
import { STOP, WEAK } from './search-words.js';
import { createSiteSearch, SCOPES } from './site-search.js';

// Lazy list of built /answers/ pages (emitted by tools/build-assets.mjs) so
// topical queries can surface their answer page without risking a 404.
// The topic list {s: slug, t: title, n: verse count} the search reads too (search-index/topics.json, from
// tools/build-assets.mjs): the chip renderers need those three fields, not the 1.4 MB nave.json. Bare-repo dev
// servers fall back to deriving the same shape from nave.
var _topicsLite = null;
function _loadTopicsLite() {
  if (_topicsLite) return _topicsLite;
  _topicsLite = _search.get('search-index/topics.json')
    .then(function (d) { if (!d) throw new Error('no topic list'); return topicsFrom(d); })
    .catch(function () {
      return _naveLoad().then(function () {
        return _naveData ? _naveData.filter(function (t) { return (t.verses || []).length > 0; })
          .map(function (t) { return { s: t.slug, t: t.title, n: t.verses.length }; }) : null;
      });
    });
  return _topicsLite;
}
// Torrey's topics as [slug, title, verse count] (search-index/torrey-titles.json, 8 KB compressed), not the whole
// book with its verses (126 KB), which the Topics row does not show.
var _torreyTitles = null;
function _loadTorreyTitles() {
  if (_torreyTitles) return _torreyTitles;
  _torreyTitles = _search.get('search-index/torrey-titles.json')
    .then(function (d) { if (!Array.isArray(d)) throw new Error('no Torrey list'); return d; })
    .catch(function () {
      return _torreyLoad().then(function () { return (_torreyData || []).map(function (t) { return [t.slug, t.title, t.verses.length]; }); });
    });
  return _torreyTitles;
}

import { loadSectionData, findInBodies, searchSectionsFull } from './sections.js';
import { wireRefLinks, wireRefEl } from './wire.js';
import { autoTagTermsWhenReady } from './terms.js';

// ── Session state ─────────────────────────────────────────────────────────
var _searchDebounce    = null;
// INTENT: _searchGeneration is incremented at the top of every handleExploreSearch
//   call. Each async section captures the value at start time as a local `gen`
//   and checks `if (gen !== _searchGeneration) return` before writing results.
//   This prevents a slow book-fetch from a previous query overwriting faster
//   results from a newer one. Removing or moving any gen guard causes interleaved
//   results during fast typing.
// CHANGE? Any new async section added to handleExploreSearch MUST capture
//   `var gen = _searchGeneration` at the top and guard result-writing with
//   `if (gen !== _searchGeneration) return`.
// VERIFY: Type "love" quickly followed by "faith"; only "faith" results should
//   appear — no "love" results should flash in or overwrite.
var _searchGeneration  = 0;
// Cached so re-sort and re-filter can re-render without refetching.
var _lastSearchResults = [];
var _lastSearchQuery   = '';
var _lastWords         = [];   // stems to mark in the verses
// "relevance" = score desc; "canonical" = Bible book order (Genesis → Revelation).
var _searchSortMode    = 'relevance';
try { _searchSortMode = localStorage.getItem('bsw_search_sort') || 'relevance'; } catch (e) {}
// "all" | "ot" | "nt" — matches lowercase data-testament attribute values.
var _filterTestament   = 'all';
// Book ID string (e.g. "GEN") or "" for all books.
var _filterBook        = '';
// Which top-level tab is active ("verse" | "explore").
var _searchPageTab     = 'verse';
var _exploreFilter     = 'all';
// A section of the site to search alone (?in=biblepedia …), or null for everything.
var _scope             = null;
// Exposed so external code (e.g. the Explore tab's "Full verse search →" button) can
// programmatically switch tabs.
var _switchSearchTab   = null;
// OS-C: module-level ref so _toggleRecentSearches can call it without knowing the active tab
var _fireSearch        = null;

// (Phase 2.5: buildSearchDOM moved to core-boot.js as buildSearchNav — the
// sidebar Search button and global hotkeys must exist on every page WITHOUT
// loading this whole module. The search page's own entry calls initSearchPage
// directly.)

// ── initSearchPage ────────────────────────────────────────────────────────
// Wires all interactive elements on search/index.html.
export function initSearchPage(input) {
  input.focus();

  var tabBtns      = document.querySelectorAll('[data-search-tab]');
  var verseCtx     = document.getElementById('bsw-verse-ctx');
  var exploreCtx   = document.getElementById('bsw-explore-ctx');
  var filterToggle = document.getElementById('bsw-filter-toggle');
  var filterPanel  = document.getElementById('bsw-filter-panel');
  var sortRow      = document.getElementById('bsw-search-sort-row');

  // Inject the recent-searches dropdown immediately below the input.
  _injectRecentSearchesDropdown(input);

  if (filterToggle && filterPanel) {
    filterToggle.addEventListener('click', function () {
      var open = !filterPanel.hidden;
      filterPanel.hidden = open;
      filterToggle.textContent = open ? 'Filter ▾' : 'Filter ▴';
    });
  }

  // Hub browse tabs — show an iframe panel instead of the search panel.
  var _hubTabs = ['topics', 'guides', 'dictionary', 'wordcloud'];

  function setSearchTab(tab) {
    _searchPageTab = tab;
    tabBtns.forEach(function (btn) {
      var isActive = btn.getAttribute('data-search-tab') === tab;
      btn.classList.toggle('search-tab--active', isActive);
      btn.setAttribute('aria-selected', String(isActive));
    });

    var isHubTab    = _hubTabs.indexOf(tab) !== -1;
    var searchPanel = document.getElementById('search-search-panel');
    if (searchPanel) searchPanel.hidden = isHubTab;

    // Activate the matching hub panel and lazy-load its iframe.
    _hubTabs.forEach(function (ht) {
      var panel = document.getElementById('search-hub-' + ht);
      if (!panel) return;
      var isThis = (ht === tab);
      panel.classList.toggle('explore-hub-panel--active', isThis);
      if (isThis) {
        /* Shared lazy-reveal helper defined in main.js (loaded before this module). */
        window.bswRevealFrame(panel.querySelector('iframe'));
      }
    });

    if (!isHubTab) {
      // P15: one search tool — verse controls and omni sections share the tab.
      if (verseCtx)   verseCtx.hidden   = (tab !== 'verse');
      if (exploreCtx) exploreCtx.hidden = (tab !== 'verse');
    }

    // Persist tab selection.
    history.replaceState(null, '', '?tab=' + tab);
    try { localStorage.setItem('bsw_explore_tab', tab); } catch (e) {}
  }

  _switchSearchTab = setSearchTab;

  tabBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      setSearchTab(btn.getAttribute('data-search-tab'));
    });
  });

  // Sort buttons — changing sort re-renders without refetching.
  var sortBtns = document.querySelectorAll('[data-sort]');
  // OS-A: apply initial active state from persisted sort mode
  sortBtns.forEach(function (b) {
    b.classList.toggle('search-mode-btn--active', b.getAttribute('data-sort') === _searchSortMode);
  });
  sortBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      _searchSortMode = btn.getAttribute('data-sort');
      try { localStorage.setItem('bsw_search_sort', _searchSortMode); } catch (e) {}
      sortBtns.forEach(function (b) {
        b.classList.toggle('search-mode-btn--active', b === btn);
      });
      if (_lastSearchResults.length) renderSearchResults(_lastSearchResults, _lastSearchQuery);
    });
  });

  // Testament filter — re-renders cached results without refetching.
  // OS-A: use search-mode-btn--active (has CSS rules) instead of search-filter--active (no rules)
  var testamentBtns = document.querySelectorAll('[data-testament]');
  // OS-A: apply initial active state
  testamentBtns.forEach(function (b) {
    b.classList.toggle('search-mode-btn--active', b.getAttribute('data-testament') === _filterTestament);
  });
  testamentBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      _filterTestament = btn.getAttribute('data-testament');
      testamentBtns.forEach(function (b) {
        b.classList.toggle('search-mode-btn--active', b === btn);
      });
      _filterBook = ''; if (bookSelect) bookSelect.value = '';
      if (_fireSearch) _fireSearch();
    });
  });

  // Book dropdown — restricts full-text search to a single book.
  var bookSelect = document.getElementById('bsw-book-filter');
  if (bookSelect && metaBooks) {
    metaBooks.forEach(function (b) {
      var opt = document.createElement('option');
      opt.value = b.id;
      opt.textContent = b.name;
      bookSelect.appendChild(opt);
    });
    bookSelect.addEventListener('change', function () {
      _filterBook = bookSelect.value;
      if (_fireSearch) _fireSearch();
    });
  }

  // Explore section filter buttons.
  document.querySelectorAll('[data-explore-filter]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      _applyExploreFilter(btn.getAttribute('data-explore-filter'));
    });
  });

  // Shared trigger: cancels any pending debounce and fires the search immediately.
  // Assigned to the module-level _fireSearch so _toggleRecentSearches can use it (OS-C).
  _fireSearch = function () {
    clearTimeout(_searchDebounce);
    var q = input.value.trim();
    if (!q) { _clearResults(); return; }
    if (_searchPageTab === 'verse') { handleSearchInput(q); }
  };

  // Search button — forces an immediate re-run on click.
  var goBtn = document.getElementById('bsw-search-go');
  if (goBtn) goBtn.addEventListener('click', _fireSearch);

  // Enter key on the input also bypasses the debounce.
  input.addEventListener('keydown', function (e) {
    if (e.key === 'Enter') { e.preventDefault(); _fireSearch(); }
  });

  // Main input: debounced 250 ms, routes to verse or explore handler.
  input.addEventListener('input', function () {
    clearTimeout(_searchDebounce);
    var q = input.value.trim();
    _toggleRecentSearches(input, !q);
    if (!q) { _clearResults(); return; }
    _searchDebounce = setTimeout(function () {
      if (_searchPageTab === 'verse') { handleSearchInput(q); }
    }, 250);
  });

  // Show recent searches on focus when input is empty.
  input.addEventListener('focus', function () {
    _toggleRecentSearches(input, !input.value.trim());
  });
  input.addEventListener('blur', function () {
    // Delay so clicks on history chips register before the dropdown hides.
    setTimeout(function () { _toggleRecentSearches(input, false); }, 200);
  });

  // OS-J: when switching back to verse tab, re-render cached results immediately
  // so the pane isn't blank after visiting Explore.
  tabBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      if (btn.getAttribute('data-search-tab') === 'verse' &&
          _lastSearchResults.length && _lastSearchQuery) {
        renderSearchResults(_lastSearchResults, _lastSearchQuery);
      }
    });
  });

  // Support ?q= and ?tab= URL parameters; also restore from localStorage.
  var params = new URLSearchParams(window.location.search);
  var qParam   = params.get('q');
  // A question in the address always opens Search: the remembered tab is only for a bare /search/.
  var tabParam = params.get('tab') || (qParam ? null : (function () {
    try { return localStorage.getItem('bsw_explore_tab'); } catch (e) { return null; }
  }()));

  if (tabParam === 'explore') tabParam = 'verse';   // merged tab (P15)
  var inParam = params.get('in');
  if (inParam && SCOPES[inParam]) { _scope = inParam; input.placeholder = 'Search ' + SCOPES[inParam].name; }
  if (tabParam && tabParam !== 'verse') {
    setSearchTab(tabParam);
  } else if (qParam) {
    input.value = qParam;
    handleSearchInput(qParam);
  }
}

function _clearResults() {
  _searchGeneration++;
  history.replaceState(null, '', location.pathname + (_scope ? '?in=' + _scope : ''));
  var out = document.getElementById('bsw-search-output');
  if (out) out.innerHTML = '';
  _clearExplore();
}
function _clearExplore() {
  var row = document.getElementById('bsw-explore-filters'); if (row) row.hidden = true;
  var ex = document.getElementById('bsw-explore-output');
  if (ex) ex.innerHTML = '';
}

// ── Recent searches dropdown ──────────────────────────────────────────────
// Injects the dropdown shell (hidden initially) directly below the search input.
// Populated and shown/hidden by _toggleRecentSearches.
//
// We wrap the input in a position:relative div so the dropdown's
// "top: calc(100% + 2px)" anchors to the bottom of the input field, not the
// bottom of the entire .search-page-input-wrap (which includes the tab row).
function _injectRecentSearchesDropdown(input) {
  if (document.getElementById('bsw-history-dropdown')) return;

  var wrapper       = document.createElement('div');
  wrapper.style.cssText = 'position:relative;flex:1;min-width:0;';
  input.parentNode.insertBefore(wrapper, input);
  wrapper.appendChild(input);

  var drop = document.createElement('div');
  drop.id        = 'bsw-history-dropdown';
  drop.className = 'search-history-dropdown';
  drop.hidden    = true;
  wrapper.appendChild(drop);
}

// Shows or hides the recent-searches dropdown.
// When showing, re-renders history chips from localStorage so they're always fresh.
function _toggleRecentSearches(input, show) {
  var drop = document.getElementById('bsw-history-dropdown');
  if (!drop) return;
  if (!show) { drop.hidden = true; return; }

  var hist = _getSearchHistory();
  if (!hist.length) { drop.hidden = true; return; }

  var chipsHtml = hist.map(function (q) {
    return '<button class="search-history-chip" type="button">' + escHtml(q) + '</button>';
  }).join('');

  drop.innerHTML =
    '<div class="search-history-chips">' + chipsHtml + '</div>' +
    '<button class="search-history-clear" type="button">Clear history</button>';

  drop.querySelectorAll('.search-history-chip').forEach(function (chip) {
    chip.addEventListener('click', function () {
      // OS-C: use _fireSearch so only the active tab's handler runs (not both)
      input.value = chip.textContent;
      drop.hidden = true;
      if (_fireSearch) _fireSearch();
    });
  });

  drop.querySelector('.search-history-clear').addEventListener('click', function () {
    try { localStorage.removeItem('bsw_search_history'); } catch (e) {}
    drop.hidden = true;
  });

  drop.hidden = false;
}

// ── handleSearchInput ─────────────────────────────────────────────────────
// One search for everything on the page. search-index.js decides which verses, topics, words and commentary answer the
// query; this part shows them, in this order: where to start, the verses, then the other groups that found something.
// A reference ("John 3:16", "Romans 8") goes straight to the passage. "Quoted words" must stand in the verse as typed.
var _search = createSearch(function (path) {
  return fetch(_resolve('../' + path)).then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); });
});
var WORD_PAGE = '/ol/word/?s=';

function _parseForIndex(ref) {
  var p = parseRef(ref); if (!p || !p.bookId) return null;
  return { b: bookOrder[p.bookId], ch: p.ch, v: p.wholeChapter ? 1 : p.v, v2: p.wholeChapter || p.endCh !== p.ch ? 0 : p.endV };
}
function _allowedBooks() {
  if (_filterBook) return new Set([bookOrder[_filterBook]]);
  if (_filterTestament === 'all') return null;
  return new Set((metaBooks || []).filter(function (b) { return b.testament.toLowerCase() === _filterTestament; }).map(function (b) { return bookOrder[b.id]; }));
}
// Straight quotes and single spaces, so a phrase matches however it was typed or printed.
function _even(t) { return String(t).toLowerCase().replace(/[‘’]/g, "'").replace(/\s+/g, ' '); }

export function handleSearchInput(query) {
  query = String(query || '').replace(/[\s?!.]+$/, '').replace(/[“”]/g, '"').trim();
  if (query.length < 2) return;
  var gen = ++_searchGeneration, version = englishVersion(), books = metaBooks || [];
  var out = document.getElementById('bsw-search-output'), sortRow = document.getElementById('bsw-search-sort-row');
  if (!out) return;
  if (query.length > 2) _saveSearchHistory(query);
  // The address keeps the query, so a search can be shared and the Back button returns to it.
  history.replaceState(null, '', '?q=' + encodeURIComponent(query) + (_scope ? '&in=' + _scope : ''));
  if (sortRow) sortRow.hidden = true;
  if (_scope) { _searchScoped(query, out, gen); return; }

  var parsed = parseRef(query);
  if (parsed) {
    out.innerHTML = '<p class="omni-loading">Looking up ' + escHtml(parsed.display) + '…</p>';
    _clearExplore();
    loadBook(version, parsed.bookId).then(function (chapters) {
      if (gen !== _searchGeneration) return;
      var ch = chapters && chapters[String(parsed.ch)], text = ch && ch[String(parsed.v)];
      if (!text) { out.innerHTML = '<p class="search-page-none">There is no ' + escHtml(parsed.display) + ' in the Bible. Check the chapter and verse.</p>'; return; }
      _lastSearchResults = [{ ref: parsed.display, bookId: parsed.bookId, ch: parsed.ch, v: parsed.v, text: text, whole: !!parsed.wholeChapter || parsed.endV > parsed.v }];
      _lastSearchQuery = query; _lastWords = [];
      renderSearchResults(_lastSearchResults, query);
      _leadPanel(out, [{ kind: 'Passage', title: parsed.display, links: [['Read it', READER_URL + '?ref=' + encodeURIComponent(parsed.display)], ['Study it', '/study/passage/?ref=' + encodeURIComponent(parsed.display)]] }]);
    }).catch(function () {
      if (gen === _searchGeneration) out.innerHTML = '<p class="search-page-none">Could not load “' + escHtml(query) + '”. Check your connection and try again.</p>';
    });
    return;
  }

  out.innerHTML = '<p class="omni-loading">Searching…</p>';
  _loadArticles(_typedNames(query)); _buildTopicsIndex();   // the panel above the verses needs them: read alongside the search, not after it
  var literal = extractLiteral(query), allowed = _allowedBooks();
  _search.findAnswers(literal || query, { allowed: allowed, parse: _parseForIndex, books: new Set(books.map(function (b) { return b.name.toLowerCase(); })) }).then(function (res) {
    if (gen !== _searchGeneration) return;
    if (!res) { _scanAll(query, literal, allowed, version, gen); return; }
    // The verses are found: the site group's files are fetched now, alongside the few verse texts, and read when the
    // group is drawn. Fetched at the start of the search they slowed the verses (slow 4G, +0.2-0.5 s); fetched after
    // the verses are drawn they shared the line with the other groups' 280 KB (the group came 3 s after the verses).
    _sitePrefetch(query);
    return _fillVerses(res, literal, version).then(function (r) { return Promise.all([r, literal ? [] : _leads(query, res, r)]); }).then(function (d) {
      if (gen !== _searchGeneration) return;
      var results = d[0], notes = [];
      _lastSearchResults = results; _lastSearchQuery = query;
      _lastWords = literal ? [] : [].concat.apply(res.words, res.related.map(function (x) { return x.to; })).map(stemWord);
      renderSearchResults(results, query);
      if (res.corrections.length) notes.push('Showing results for ' + res.corrections.map(function (c) { return '“' + c.to + '” (you typed “' + c.from + '”)'; }).join(', ') + '.');
      if (!literal && res.related.length) notes.push('Related words were searched too: ' + res.related.map(function (x) { return x.to.join(', '); }).join('; ') + '.');
      if (notes.length) out.insertAdjacentHTML('afterbegin', '<p class="search-index-note">' + escHtml(notes.join(' ')) + '</p>');
      _leadPanel(out, d[1]);
      handleExploreSearch(query, res);
      // The index holds the BSB's wording. In another version the same words may stand elsewhere, so its own text is read too.
      var phrase = literal || query;
      if (version !== 'BSB' && phrase.indexOf(' ') > 0 && (literal || !results.some(function (r) { return r.phrase; }))) _scanPhrase(phrase, allowed, version, gen, query);
    });
  }).catch(function (e) { console.warn('[search]', e); if (gen === _searchGeneration) _scanAll(query, literal, allowed, version, gen); });
}

// The verse's place in the list: the index's score; the words as a phrase (+3, or +0.8 close and in order); and a long
// verse a little behind a short one with the same words, (LEN_AVG / words) ^ LEN_POW, at most 1.1. A topic's key verse
// is left as it is. Measured 2026-12-22 (verse place 0.835 → 0.849 tuning, 0.767 → 0.777 held back, total unchanged at 97).
// A bonus for the searched words standing close together was tried too and dropped: it lifted verses that only share
// the question's words ("God can raise up children" for "how to raise children") and lowered every score.
var LEN_AVG = 24, LEN_POW = 0.15;
function _rank(m, text, ph, literal) {
  var score = m.score + (ph === 1 ? 3 : ph ? 0.8 : 0);
  if (literal || m.key) return score;
  return score * Math.min(1.1, Math.pow(LEN_AVG / Math.max(6, wordsOf(text).length), LEN_POW));
}

// Puts the verse texts to the index's answers, moves a verse that holds the query as a phrase to the front, and drops the tail.
// The text of the verses found. A book already stored (read before, or saved by the service worker's background download
// of the Bible) is read whole; otherwise the BSB's chapters come one small file each (search-index/text/<book>/<ch>.json,
// tools/build-search-index.mjs), not the whole book: on a first visit that was most of what a search downloaded.
var _CHAPTER_TEXT = 'BSB';
function _verseText(version, bookId, chs, total) {
  // A chapter alone costs about a third more than its share of the whole book (Genesis: 1.7 KB against 1.25 KB
  // compressed), so the book is read whole only when most of its chapters are wanted.
  if (version !== _CHAPTER_TEXT || chs.length > 0.6 * (total || 8 / 0.6) || bookCache[version + ':' + bookId]) return loadBook(version, bookId);
  var stored = typeof caches !== 'undefined' && caches.match
    ? caches.match(DATA_ROOT + '/' + version + '/' + bookId + '.json').then(function (r) { return !!r; }, function () { return false; })
    : Promise.resolve(false);
  return stored.then(function (has) {
    if (has) return loadBook(version, bookId);
    var out = {};
    return Promise.all(chs.map(function (c) {
      return fetch(_resolve('../search-index/text/' + bookId + '/' + c + '.json')).then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); })
        .then(function (d) { out[c] = d; });
    })).then(function () { return out; }, function () { return loadBook(version, bookId); });
  });
}
function _fillVerses(res, literal, version) {
  var books = metaBooks || [], need = {}, chs = {}, taken = [];
  res.verses.forEach(function (m) {
    var d = decodeVerseId(m.id);
    // Each book is a download: past 18 books, only verses from books already wanted are taken.
    if (!need[d.bookIdx] && Object.keys(need).length >= 18) return;
    need[d.bookIdx] = true; (chs[d.bookIdx] = chs[d.bookIdx] || {})[d.ch] = 1; taken.push({ m: m, d: d });
  });
  return Promise.all(Object.keys(need).map(function (bi) {
    return _verseText(version, books[bi].id, Object.keys(chs[bi]), books[bi].chapters).then(function (c) { need[bi] = c; }).catch(function () { need[bi] = null; });
  })).then(function () {
    var want = literal && _even(literal);
    var list = taken.map(function (t) {
      var d = t.d, ch = need[d.bookIdx] && need[d.bookIdx][String(d.ch)], text = ch && ch[String(d.v)];
      if (!text || (literal && _even(text).indexOf(want) === -1)) return null;
      var ph = literal ? 0 : phraseScore(text, res.query, res.words), b = books[d.bookIdx], head = literal ? null : t.m.head;
      var ref = b.name + ' ' + d.ch + ':' + d.v, whole = !!head && head.to > d.v;
      return { ref: whole ? ref + '-' + head.to : ref, bookId: b.id, ch: d.ch, v: d.v, text: text, title: head && head.title, whole: whole,
        _curated: t.m.key && !literal, phrase: ph === 1, all: t.m.all, base: t.m.score, score: _rank(t.m, text, ph, literal) };
    }).filter(Boolean).sort(function (a, b) { return b.score - a.score; });
    if (literal) return list;
    var top = list.reduce(function (a, x) { return Math.max(a, x.base); }, 0), least = 0.2 * Math.min(top, 3);
    return list.filter(function (x) { return x.phrase || x.all || x.base >= least; });
  });
}

// ── Where to start ────────────────────────────────────────────────────────
// Up to three lines above the verses: the Greek or Hebrew word typed, the book, topic or article, and a study.
var _articles = null;
// The article names a search may look up, from the pieces they fall in: { t: {id: title}, n: {name-slug: [target,
// name as written]} }. search-index/articles/<first two letters>.json holds the names beginning so and the titles they
// point to; words.json lists the pieces (tools/build-search-index.mjs). Without names it only reads the list.
function _artPiece(name) { return /^[a-z0-9]{2}/.test(name) ? name.slice(0, 2) : '__'; }
function _loadArticles(names) {
  return _search.get('search-index/words.json').then(function (w) {
    var have = w && w.articles ? new Set(w.articles) : null, ps = [];
    (names || []).forEach(function (n) { var p = _artPiece(n); if ((!have || have.has(p)) && ps.indexOf(p) === -1) ps.push(p); });
    return Promise.all(ps.map(function (p) { return _search.get('search-index/articles/' + p + '.json'); }));
  }).then(function (ds) {
    var a = { t: {}, n: {} };
    ds.forEach(function (d) { if (d) { Object.assign(a.t, d.t || {}); Object.assign(a.n, d.n || {}); } });
    return a;
  }).catch(function () { return { t: {}, n: {} }; });
}
// The words as typed: their pieces hold the names the panel above the verses looks up first (a name is the query's
// words joined, so the first word counts even when it only shapes the question).
function _typedNames(q) { return wordsOf(String(q || '').toLowerCase()).filter(function (w, i) { return !i || !STOP.has(w); }); }
// The article a name answers to: its canonical id (with "#section" for a name inside an umbrella article).
function _articleFor(a, key) {
  if (!key) return null;
  if (a.t[key]) return key;
  return a.n[key] ? a.n[key][0] : null;
}
function _bpHref(target) {
  var h = target.indexOf('#'), id = h < 0 ? target : target.slice(0, h), hash = h < 0 ? '' : target.slice(h);
  return (/^[a-z0-9.-]+$/.test(id) ? '/biblepedia/' + id + '/' : '/biblepedia/?a=' + encodeURIComponent(id)) + hash;
}
function _bpTitle(a, target) { return a.t[target.split('#')[0]] || target; }
var _SMALL = new Set(['of', 'the', 'and', 'in', 'to', 'for', 'a', 'an', 'or', 'with', 'by', 'on']);
function _niceTitle(t) {
  return String(t).toLowerCase().split(/(\s+|-|\()/).map(function (w, i) { return i && _SMALL.has(w) ? w : w.charAt(0).toUpperCase() + w.slice(1); }).join('');
}
function _leads(query, res, results) {
  // Every name the panel may look up below, whichever of them it ends up using.
  var maybe = [res.query.join('-'), res.words.join('-')].concat(res.words.map(function (w) { return w.replace(/s$/, ''); }),
    res.topics.map(function (t) { return t.slug; }), _typedNames(query));
  var maybeBook = normalizeBook(res.query.join(' ')) || res.words.map(function (w) { return w.length > 3 && normalizeBook(w); }).filter(Boolean)[0];
  var mb = maybeBook && (metaBooks || []).filter(function (b) { return b.id === maybeBook; })[0];
  if (mb) maybe.push(mb.id, mb.name.toLowerCase().replace(/\s+/g, '-'));
  return Promise.all([_loadArticles(maybe), _buildTopicsIndex()]).then(function (d) {
    var articles = d[0] || { t: {}, n: {} }, guides = d[1] || [], leads = [], typed = res.query.join(' '), topic = res.topics[0];
    // One word of a phrase is not its subject: "mark of the beast" is not about marks, and the verses already answer it.
    if (topic && !topic.sure && results.slice(0, 3).some(function (v) { return v.phrase || v.title; })) topic = null;
    // A book: its name alone, or its name in a question about a book ("who wrote the book of Hebrews").
    var bookId = normalizeBook(typed), asks = /\b(book|letter|epistle|gospel|wrote|written|author|study|read)\b/i.test(query);
    if (!bookId && asks) bookId = res.words.map(function (w) { return w.length > 3 && normalizeBook(w); }).filter(Boolean)[0];
    var book = bookId && (metaBooks || []).filter(function (b) { return b.id === bookId; })[0];
    if (res.word) leads.push({ kind: res.word.codes[0][0] === 'G' ? 'Greek word' : 'Hebrew word', title: res.word.typed,
      sub: [res.word.lemma, res.word.mean].filter(Boolean).join(' · '), links: [['Study this word', WORD_PAGE + res.word.codes[0]]] });
    // The article: the name typed, then the topic found, then the only word that matters.
    var names = [res.query.join('-'), res.words.join('-')].concat(book ? [bookId, book.name.toLowerCase().replace(/\s+/g, '-')] : [], topic ? [topic.slug] : [],
      res.words.length === 1 ? [res.words[0].replace(/s$/, '')] : []);
    var id = names.map(function (n) { return _articleFor(articles, n); }).filter(Boolean)[0], article = id && ['Article', _bpHref(id)];
    if (book) leads.push({ kind: 'Book', title: book.name, links: [['Read it', READER_URL + '?ref=' + encodeURIComponent(book.name + ' 1')]].concat(article ? [article] : []) });
    else if (topic && topic.question) leads.push({ kind: 'Question', title: topic.question, sub: topic.short, links: [['Read the answer', '/biblepedia/q/' + topic.slug + '/']].concat(article ? [article] : []) });
    else if (topic && !(res.word && topic.n < 5)) leads.push({ kind: 'Topic', title: _niceTitle(topic.title), links: [[topic.n + (topic.n === 1 ? ' verse' : ' verses'), topic.href]].concat(article ? [article] : []) });
    else if (article) leads.push({ kind: 'Article', title: _bpTitle(articles, id), links: [['Read it', article[1]]] });
    // A study, when every word that names it is in the query or its topics.
    var about = new Set([].concat.apply(res.words, res.topics.map(function (t) { return t.slug.split('-'); })).concat(book ? [bookId] : []).map(stemWord));
    var guide = guides.filter(function (g) {
      var ws = g.slug.replace(/-guide$/, '').split('-').filter(function (w) { return !STOP.has(w) && !/^\d+$/.test(w); });
      return ws.length && ws.every(function (w) { return about.has(stemWord(w)); });
    })[0];
    if (guide) leads.push({ kind: 'Study', title: guide.title, links: [['Open the study', _guideHref(guide)]] });
    return leads;
  }).catch(function () { return []; });
}
function _leadPanel(out, leads) {
  if (!leads || !leads.length) return;
  var el = document.createElement('div'), note = out.querySelector('.search-index-note');
  el.className = 'search-leads';
  el.innerHTML = leads.map(function (l) {
    return '<div class="search-lead"><span class="search-lead__kind">' + escHtml(l.kind) + '</span>' +
      '<span class="search-lead__title">' + escHtml(l.title) + (l.sub ? ' <span class="search-lead__sub">' + escHtml(l.sub) + '</span>' : '') + '</span>' +
      '<span class="search-lead__links">' + l.links.map(function (a) { return '<a href="' + escHtml(a[1]) + '">' + escHtml(a[0]) + '</a>'; }).join('') + '</span></div>';
  }).join('');
  out.insertBefore(el, note ? note.nextSibling : out.firstChild);
}

// ── Without the index ─────────────────────────────────────────────────────
// Reads every book of the version in use: when the index is out of reach (offline), and for a phrase in a version whose
// wording differs from the BSB's.
function _scan(fits, allowed, version, gen) {
  var results = [];
  return Promise.all((metaBooks || []).filter(function (b) { return !allowed || allowed.has(bookOrder[b.id]); }).map(function (book) {
    return loadBook(version, book.id).then(function (chapters) {
      if (gen !== _searchGeneration || !chapters) return;
      Object.keys(chapters).forEach(function (c) { Object.keys(chapters[c]).forEach(function (v) {
        var text = chapters[c][v];
        if (text && fits(_even(text))) results.push({ ref: book.name + ' ' + c + ':' + v, bookId: book.id, ch: +c, v: +v, text: text });
      }); });
    }).catch(function () {});
  })).then(function () { return results; });
}
function _scanPhrase(phrase, allowed, version, gen, query) {
  var p = _even(phrase);
  _scan(function (t) { return t.indexOf(p) !== -1; }, allowed, version, gen).then(function (found) {
    if (gen !== _searchGeneration) return;
    var have = new Set(_lastSearchResults.map(function (r) { return r.bookId + r.ch + ':' + r.v; }));
    found = found.filter(function (r) { return !have.has(r.bookId + r.ch + ':' + r.v); });
    if (!found.length) return;
    found.forEach(function (r) { r.score = 20; r.phrase = true; });
    var out = document.getElementById('bsw-search-output'), keep = [].slice.call(out.querySelectorAll('.search-index-note, .search-leads'));
    _lastSearchResults = found.concat(_lastSearchResults);
    renderSearchResults(_lastSearchResults, query);
    keep.reverse().forEach(function (k) { out.insertBefore(k, out.firstChild); });
  });
}
function _scanAll(query, literal, allowed, version, gen) {
  var words = literal ? [_even(literal)] : _even(query).split(' ').filter(function (w) { return !STOP.has(w); });
  if (!words.length) words = [_even(query)];
  var out = document.getElementById('bsw-search-output');
  if (out) out.innerHTML = '<p class="omni-loading">Reading every book. This is slower than usual, because the search index could not be loaded…</p>';
  _scan(function (t) { return words.every(function (w) { return t.indexOf(w) !== -1; }); }, allowed, version, gen).then(function (found) {
    if (gen !== _searchGeneration) return;
    found.forEach(function (r) { r.score = _scoreResult(r.text, literal || query); });
    _lastSearchResults = found; _lastSearchQuery = query; _lastWords = literal ? [] : words.map(stemWord);
    renderSearchResults(found, query);
    handleExploreSearch(query, null);
  });
}

// ── renderSearchResults ───────────────────────────────────────────────────
// Renders verse search results into #bsw-search-output.
// Sort modes: "relevance" (score desc) or "canonical" (Genesis → Revelation).
//
// Pagination: shows the first BATCH (10) results, then appends on "Load more" clicks.
// Each "Load more" call closes over the already-sorted array and the current offset,
// so no module-level pagination state is needed.
export function renderSearchResults(results, query) {
  var out = document.getElementById('bsw-search-output');
  if (!out) return;

  var sortRow = document.getElementById('bsw-search-sort-row');

  if (!results || !results.length) {
    // P15: no dead-end and no tab switch — the omni sections render below
    // this message for every query.
    out.innerHTML = '<p class="search-page-none">No verse was found for “' + escHtml(query) + '”. Try fewer words, or one word that names the subject.</p>';
    if (sortRow) sortRow.hidden = true;
    return;
  }

  if (sortRow) sortRow.hidden = false;

  var sorted = results.slice();
  if (_searchSortMode === 'canonical') {
    sorted.sort(function (a, b) {
      var ao = bookOrder && bookOrder[a.bookId] || 0;
      var bo = bookOrder && bookOrder[b.bookId] || 0;
      if (ao !== bo) return ao - bo;
      if (a.ch !== b.ch) return a.ch - b.ch;
      return a.v - b.v;
    });
  } else {
    sorted.sort(function (a, b) { return (b.score || 0) - (a.score || 0); });
  }

  // OS-B: post-filter by the active testament/book filter so switching filters
  // immediately re-scopes already-loaded results without a new search.
  var bookMetaMap = Object.create(null);
  if (metaBooks) metaBooks.forEach(function (b) { bookMetaMap[b.id] = b; });
  if (_filterBook) {
    sorted = sorted.filter(function (r) { return r.bookId === _filterBook; });
  } else if (_filterTestament !== 'all') {
    sorted = sorted.filter(function (r) {
      var m = bookMetaMap[r.bookId];
      return m && m.testament.toLowerCase() === _filterTestament;
    });
  }

  // AUD-24: count must reflect the post-filter list actually shown (`sorted`), not the
  // pre-filter total (`results`). A testament/book filter shrinks `sorted`; reporting
  // results.length over-counted and, when the filter excluded everything, showed
  // "N results" above an empty list.
  var filterActive = _filterBook || _filterTestament !== 'all';
  if (!sorted.length && filterActive) {
    out.innerHTML = '<p class="search-page-none">No results in the current filter. ' +
      'Clear the filter to see all ' + results.length + '.</p>';
    return;
  }

  out.innerHTML = '<h2 class="search-verses-head">Verses <span>' + sorted.length + '</span></h2>';

  _appendVerseResultBatch(sorted, query, 0, out);
}

// Appends one batch of results to the container, then attaches a "Load more"
// button if there are still results beyond this batch.
var _VERSE_BATCH = 10;   // the other groups follow the verses, so a long list would bury them

function _appendVerseResultBatch(sorted, query, offset, container) {
  var batch     = sorted.slice(offset, offset + (offset ? 40 : _VERSE_BATCH));
  var remaining = sorted.length - offset - batch.length;

  var literal    = extractLiteral(query);
  var effectiveQ = literal || query;
  var ql         = effectiveQ.toLowerCase();
  var html = batch.map(function (r) {
    var text    = r.text || '';
    var display = !literal && _lastWords.length ? _markWords(text, _lastWords) : (function () {
      var idx = text.toLowerCase().indexOf(ql);
      return idx >= 0
        ? escHtml(text.slice(0, idx)) +
          '<mark>' + escHtml(text.slice(idx, idx + ql.length)) + '</mark>' +
          escHtml(text.slice(idx + ql.length))
        : escHtml(text);
    })();
    return '<div class="bsw-search-result' + (r._curated ? ' bsw-search-result--curated' : '') + '">' +
      '<a class="bsw-search-result__ref ref" data-ref="' + escHtml(r.ref) + '">' +
        escHtml(r.ref.replace(/(\d)-(\d)/, '$1–$2')) + '</a>' +
      (r.title ? '<span class="bsw-search-result__title">' + escHtml(r.title) + '</span>' : '') +
      (r._curated && !r.title ? '<span class="bsw-search-result__key">key verse</span>' : '') +
      '<p class="bsw-search-result__text">' + display + (r.whole ? ' …' : '') + '</p>' +
      '</div>';
  }).join('');

  // Remove any existing "Load more" button before inserting the new batch.
  var old = container.querySelector('.search-load-more-btn');
  if (old) old.remove();

  container.insertAdjacentHTML('beforeend', html);
  wireRefLinks(container);
  container.querySelectorAll('.bsw-search-result__text').forEach(autoTagTermsWhenReady);

  if (remaining > 0) {
    var btnLabel = 'More verses (' + remaining + ')';
    var moreBtn = document.createElement('button');
    moreBtn.className   = 'omni-see-all search-load-more-btn';
    moreBtn.textContent = btnLabel;
    moreBtn.addEventListener('click', function () {
      _appendVerseResultBatch(sorted, query, offset + batch.length, container);
    });
    container.appendChild(moreBtn);
  }
}

// ── extractLiteral / fuzzyMatchVerse / highlightMatch ─────────────────────
// Strips surrounding quotes so "grace abounding" is treated as a required phrase.
export function extractLiteral(q) {
  var m = q.match(/^"([^"]+)"$/) || q.match(/^'([^']+)'$/);
  return m ? m[1] : null;
}

export function fuzzyMatchVerse(text, query) {
  var q   = query.toLowerCase();
  var t   = text.toLowerCase();
  var lit = extractLiteral(q);
  if (lit !== null) return t.indexOf(lit) !== -1;
  return t.indexOf(q) !== -1 || computeTextSimilarity(query, text) > 30;
}

export function highlightMatch(text, query) {
  var q   = extractLiteral(query.toLowerCase()) || query.toLowerCase();
  var idx = text.toLowerCase().indexOf(q);
  if (idx < 0) return escHtml(text);
  return escHtml(text.slice(0, idx)) +
    '<mark>' + escHtml(text.slice(idx, idx + q.length)) + '</mark>' +
    escHtml(text.slice(idx + q.length));
}

// Marks each word of the text whose stem is one of `stems` ("forgiven" for "forgive").
function _markWords(text, stems) {
  var has = new Set(stems);
  return String(text).split(/([A-Za-z][A-Za-z'’]*)/).map(function (part, i) {
    return i % 2 && has.has(stemWord(part.toLowerCase().replace(/’/g, "'"))) ? '<mark>' + escHtml(part) + '</mark>' : escHtml(part);
  }).join('');
}

// ── handleExploreSearch ───────────────────────────────────────────────────
// The groups under the verses, inside #bsw-explore-output: the rest of the site first (answers, Biblepedia, studies,
// the Library …), then commentary, passages, topics, Greek and Hebrew words and the meaning of names.
// Each section fills itself asynchronously; the explore filter is re-applied
// after each section updates so the show/hide state is always correct.
export function handleExploreSearch(query, res) {
  var out = document.getElementById('bsw-explore-output');
  if (!out) return;

  var q = query.trim();
  if (!q || q.length < 2) { out.innerHTML = ''; return; }

  // `about`: what each group looks for, best first. The query as typed, then its words without the question, then the
  // topics found, then each word. A group shows what the first of these finds.
  var about = [q.toLowerCase().replace(/^["']+|["']+$/g, '')];
  if (res) {
    var add = function (w) { if (w && w.length > 2 && about.indexOf(w) === -1) about.push(w); };
    add(res.words.join(' '));
    res.topics.forEach(function (t) { add(t.slug.replace(/-/g, ' ')); });
    res.words.filter(function (w) { return !WEAK.has(w) || res.words.length === 1; }).forEach(add);
  }
  var gen = _searchGeneration;
  var SECTIONS = [
    { key: 'site',       title: 'On the site' },
    { key: 'notes',      title: 'Commentary' },
    { key: 'voices',     title: 'Earlier commentators, summarized' },
    { key: 'sections',   title: 'Passages' },
    { key: 'topics',     title: 'Topics' },
    { key: 'words',      title: 'Greek and Hebrew words' },
    { key: 'names',      title: 'Meaning of names' }
  ];

  out.innerHTML = SECTIONS.map(function (s) {
    return '<section class="omni-section" data-explore-section="' + s.key + '" hidden>' +
      '<div class="omni-section__head">' +
        '<h3 class="omni-section__title">' + escHtml(s.title) + '</h3>' +
        '<span class="omni-section__count" data-explore-count="' + s.key + '"></span>' +
      '</div>' +
      '<div class="omni-section__body" data-explore-body="' + s.key + '">' +
        '<p class="omni-loading">Loading…</p>' +
      '</div>' +
    '</section>';
  }).join('');

  _applyExploreFilter('all');

  function body(key) {
    return out.querySelector('[data-explore-body="' + key + '"]');
  }

  var run = { notes: function (b) { _exploreNotes(res, 's', b, gen); }, voices: function (b) { _exploreNotes(res, 'c', b, gen); },
    sections: function (b) { _exploreSections(about, b); }, words: function (b) { _exploreWords(about, b, res); }, topics: function (b) { _exploreTopics(about, b); },
    names: function (b) { _exploreNames(about, b); }, site: function (b) { _exploreSite(q, b, gen); } };
  SECTIONS.forEach(function (s) { run[s.key](body(s.key)); });
}

// The first of `about` that finds something in `list`, and what it finds. `fits(item, re)` tests for the word, whole,
// with or without its plural "s".
function _firstHits(about, list, fits) {
  for (var i = 0; i < about.length; i++) {
    var re = new RegExp('\\b' + about[i].replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/s$/, '') + "s?(?![a-z'’])", 'i');
    var hits = list.filter(function (x) { return fits(x, re); });
    if (hits.length) return { word: about[i], hits: hits, re: re };
  }
  return { word: about[0], hits: [], re: null };
}

// ── Commentary ────────────────────────────────────────────────────────────
// The site's own commentary ('s') and the digest of the historical commentators ('c'): the sections that say most about
// the query, each with the sentences that speak of it. Only the chapters shown are fetched.
var _NOTE_AT = { s: '../../data/synthesis/', c: '../../data/commentary/cow-synthesis/' };
function _exploreNotes(res, kind, container, gen) {
  var key = kind === 's' ? 'notes' : 'voices', books = metaBooks || [];
  var list = res ? res.notes.filter(function (n) { return n.kind === kind && n.score > 0.25; }) : [];
  list = list.filter(function (n) { return n.score >= 0.6 * list[0].score; });   // the tail has one word of several
  if (!list.length) { _setExploreCount(key, 0); return; }
  var main = new Set(res.words.map(stemWord)), also = new Set([].concat.apply([], res.related.map(function (x) { return x.to; })).map(stemWord));
  function card(n) {
    var b = books[n.bookIdx];
    return fetch(_resolve(_NOTE_AT[kind] + b.id + '/' + n.ch + '.json')).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
      var e = d && d[String(n.from)]; if (!e) return '';
      var html = typeof e === 'string' ? e : [e.synthesis, e.theological_application, e.christology, e.historical_context, e.literary_structure].filter(Boolean).join(' ');
      var doc = new DOMParser().parseFromString(html.replace(/<\/p>/g, ' </p>'), 'text/html');
      var said = doc.body.textContent.replace(/\s+/g, ' ').trim().match(/[^.!?]+[.!?]+[”’"']*\s*|[^.!?]+$/g) || [], best = 0, at = 0;
      said.forEach(function (t, i) {
        var got = new Set((t + (said[i + 1] || '')).toLowerCase().split(/[^a-z']+/).map(stemWord)), x = 0;
        got.forEach(function (s) { x += main.has(s) ? 2 : also.has(s) ? 1 : 0; });
        if (x > best) { best = x; at = i; }
      });
      if (!best) return '';
      var part = (said[at] + (said[at].length < 260 ? said[at + 1] || '' : '')).trim();
      if (part.length > 420) part = part.slice(0, 420).replace(/\s\S*$/, '') + '…';
      var place = b.name + ' ' + n.ch + ':' + n.from, label = (typeof e === 'object' && e.pericope_label) || n.label;
      return '<div class="bsw-search-result omni-note"><a class="bsw-search-result__ref" href="/study/passage/?ref=' + encodeURIComponent(place) + '&open=' + (kind === 's' ? 'synthesis' : 'digest') + '&to=' + n.to + '">' + escHtml(place + (n.to > n.from ? '–' + n.to : '')) + '</a>' +
        (label ? '<span class="bsw-search-result__title">' + escHtml(label) + '</span>' : '') +
        '<p class="omni-note__text">' + _markWords(part, Array.from(main).concat(Array.from(also))) + '</p></div>';
    }).catch(function () { return ''; });
  }
  var next = 0;
  function more(count) {
    var part = list.slice(next, next + count); next += part.length;
    Promise.all(part.map(card)).then(function (cards) {
      if (gen !== _searchGeneration) return;
      var btn = container.querySelector('.omni-see-all--btn'), first = !btn;
      if (first) container.innerHTML = ''; else btn.remove();
      container.insertAdjacentHTML('beforeend', cards.join('') + (next < list.length ? '<button type="button" class="omni-see-all omni-see-all--btn">More</button>' : ''));
      btn = container.querySelector('.omni-see-all--btn'); if (btn) btn.addEventListener('click', function () { more(8); });
      if (first) _setExploreCount(key, container.querySelector('.omni-note') ? list.length : 0);
    });
  }
  more(3);
}

// ── Explore: Sections (topical) ───────────────────────────────────────────
// INTENT: Search the editorial section index (sections.js) for the query and render the
//   matches WITH their verse sets inline — i.e. the topical search "outputs verse sets",
//   not just links. Verses come straight from loadBook (cached per book) for each section's
//   book/chapter/startV..endV range; the heading ref is a wired .ref (hover + click-to-read).
// CHANGE? Caps: shows up to SEC_MAX sections, VERSE_MAX verses each, to bound fetches/DOM.
//   If the sections-index schema (book/ch/startV/endV/ref/group) changes, update here.
// VERIFY: Explore-search "parable of the sower" → a Sections group lists Matthew 13 / Mark 4 /
//   Luke 8 each with the passage text shown beneath the heading.
function _exploreSections(about, container) {
  var SEC_MAX = 4, VERSE_MAX = 16;
  Promise.all([loadSectionData(), findInBodies(about[0])]).then(function (got) {
    var res = null, total = 0;
    for (var i = 0; i < about.length && !total; i++) {
      // The text is searched for the whole query only: one word of a question is in too many passages' text.
      res = searchSectionsFull(about[i], i ? null : got[1]);   // { title:[…], body:[…] }
      total = res.title.length + res.body.length;
    }
    _setExploreCount('sections', total);
    if (!total) {
      return;
    }
    var version = englishVersion();
    // Title matches first, then fuzzy body-text matches; tag each so the UI can label body hits.
    var show = res.title.slice(0, SEC_MAX).map(function (s) { return { s: s, via: 'title' }; });
    if (show.length < SEC_MAX) {
      show = show.concat(res.body.slice(0, SEC_MAX - show.length).map(function (s) { return { s: s, via: 'body' }; }));
    }

    // The chapters needed, as the verses above read them (a stored book whole, else a chapter at a time).
    var bookIds = {}, chs = {};
    show.forEach(function (it) { bookIds[it.s.book] = true; (chs[it.s.book] = chs[it.s.book] || {})[it.s.ch] = 1; });
    Promise.all(Object.keys(bookIds).map(function (b) {
      var bk = (metaBooks || []).find(function (x) { return x.id === b; });
      return _verseText(version, b, Object.keys(chs[b]), bk && bk.chapters).then(function (ch) { bookIds[b] = ch; }).catch(function () { bookIds[b] = null; });
    })).then(function () {
      var html = show.map(function (it) {
        var s = it.s;
        var chapters = bookIds[s.book];
        var ch = chapters && chapters[String(s.ch)];
        var versesHtml = '';
        if (ch) {
          var parts = [];
          for (var v = s.startV; v <= s.endV && parts.length < VERSE_MAX; v++) {
            var txt = ch[String(v)];
            if (txt) parts.push('<span class="omni-sec__v"><sup>' + v + '</sup> ' + escHtml(txt) + '</span>');
          }
          if (s.endV - s.startV + 1 > VERSE_MAX) parts.push('<span class="omni-sec__more">…</span>');
          versesHtml = parts.join(' ');
        }
        return '<div class="bsw-search-result omni-sec">' +
          '<div class="omni-sec__head">' +
            '<a class="bsw-search-result__ref ref" data-ref="' + escHtml(s.ref) + '">' +
              escHtml(s.title) + ' · ' + escHtml(s.ref) + '</a>' +
            (it.via === 'body'
              ? '<span class="omni-sec__group omni-sec__group--body">in text</span>'
              : (s.group && s.group !== 'Other Sections'
                  ? '<span class="omni-sec__group">' + escHtml(s.group) + '</span>' : '')) +
          '</div>' +
          (versesHtml ? '<p class="omni-sec__verses">' + versesHtml + '</p>' : '') +
        '</div>';
      }).join('');
      if (total > show.length) {
        html += '<button type="button" class="omni-see-all omni-see-all--btn">' + (total - show.length) + ' more passages</button>';
      }
      container.innerHTML = html;
      var allBtn = container.querySelector('.omni-see-all--btn');
      if (allBtn) allBtn.addEventListener('click', function () {
        allBtn.outerHTML = '<ul class="omni-sec-list">' + res.title.concat(res.body).slice(show.length).map(function (s) {
          return '<li><a class="ref" data-ref="' + escHtml(s.ref) + '">' + escHtml(s.title) + ' · ' + escHtml(s.ref) + '</a></li>'; }).join('') + '</ul>';
        wireRefLinks(container);
      });
      wireRefLinks(container);
      container.querySelectorAll('.omni-sec__verses').forEach(autoTagTermsWhenReady);
    });
  });
}

function _foldDiacritics(s) {
  return s.normalize ? s.normalize('NFD').replace(/[\u0300-\u036f]/g, '') : s;
}

function _strongsCardHtml(r) {
  var e    = r.entry;
  var href = escHtml(WORD_PAGE + encodeURIComponent(r.key));
  return '<div class="omni-strongs-card">' +
    '<span class="omni-strongs-card__code">' + escHtml(r.key) + '</span>' +
    '<span class="omni-strongs-card__lemma">' + escHtml(e.lemma || '') + '</span>' +
    (e.translit
      ? '<span class="omni-strongs-card__translit">(' + escHtml(e.translit) + ')</span>'
      : '') +
    '<span class="omni-strongs-card__gloss">' +
      escHtml((e.short || e.def || '').slice(0, 100)) + '</span>' +
    '<a class="omni-strongs-card__link" href="' + href + '">Study →</a>' +
  '</div>';
}

// ── Explore: Word Studies ─────────────────────────────────────────────────
// If the query is a Strong's number (G/H + digits), link directly to the word study page.
// Otherwise search both Greek and Hebrew Strong's dictionaries for matching
// lemma or transliteration and show up to 4 results as cards.
function _exploreWords(about, container, found) {
  var q = about[0];
  // Direct Strong's number — skip the dictionary scan entirely.
  if (/^[GgHh]\d+$/.test(q.trim())) {
    var id   = q.trim().toUpperCase();
    var href = escHtml(WORD_PAGE + encodeURIComponent(id));
    _setExploreCount('words', 1);
    container.innerHTML =
      '<a class="omni-see-all" href="' + href + '">' +
        'Open word study for ' + escHtml(id) + ' →</a>';
    return;
  }

  container.innerHTML = '<p class="omni-loading">Loading…</p>';

  // The first of `about` that names an entry, or that its meaning holds; the word found by the search first of all.
  var gen = _searchGeneration, known = ((found && found.word && found.word.codes) || []).map(_strongsNum);
  (function next(i) {
    if (i >= about.length) return show([], []);
    _strongsFind(about[i]).then(function (r) {
      if (gen !== _searchGeneration) return;
      var primary = _union(known, r.primary), defn = r.defn.filter(function (n) { return primary.indexOf(n) === -1; });
      if (known.length || r.primary.length || r.defn.length || i === about.length - 1) show(primary, defn); else next(i + 1);
    });
  }(0));

  function show(primary, defn) {
    // Primary matches first, then definition matches; four cards, and the rest on request.
    var results = primary.concat(defn);
    _setExploreCount('words', results.length);
    if (!results.length) { container.innerHTML = "<p class=\"omni-none\">No Strong's entries found.</p>"; return; }
    function cards(n) {
      return _strongsCards(results.slice(0, n)).then(function (list) {
        if (gen !== _searchGeneration) return;
        container.innerHTML = list.map(_strongsCardHtml).join('') +
          (n < results.length ? '<button type="button" class="omni-see-all omni-see-all--btn">Show all ' + results.length + ' matches</button>' : '');
        var more = container.querySelector('.omni-see-all--btn');
        if (more) more.addEventListener('click', function () { cards(results.length); });
      });
    }
    cards(4).catch(function () { container.innerHTML = "<p class=\"omni-none\">Could not load Strong's data.</p>"; });
  }
}

// ── Strong's by meaning (tools/build-search-index.mjs) ────────────────────
// search-index/strongs/<letters>.json holds, for the start of each word, the entries whose spelling or usual meaning is
// that word (p) and those whose meaning or definition holds it, and each pair of words side by side (d); cards/ holds
// what a card shows. An entry's number: G26 → 26, H2617 → 12617. Before, the group read all of Strong's (909 KB).
var _sCache = Object.create(null);
function _sGet(p) {
  if (!_sCache[p]) _sCache[p] = fetch(_resolve('../search-index/strongs/' + p + '.json')).then(function (r) { return r.ok ? r.json() : null; })
    .catch(function () { delete _sCache[p]; return null; });
  return _sCache[p];
}
function _sPiece(k) { return /^[a-z0-9]{2}/.test(k) ? k.slice(0, 2) : /^[a-z0-9]/.test(k) ? k[0] + '_' : '__'; }
function _sList(l) { var out = [], n = 0; (l || []).forEach(function (d) { n += d; out.push(n); }); return out; }
function _strongsNum(code) { return (code[0] === 'H' ? 10000 : 0) + parseInt(code.slice(1), 10); }
function _strongsCode(n) { return n >= 10000 ? 'H' + (n - 10000) : 'G' + n; }
function _union(a, b) { var out = a.slice(); b.forEach(function (x) { if (out.indexOf(x) === -1) out.push(x); }); return out; }
// One phrase → { primary: [n], defn: [n] }, the same rule as when the whole dictionary was read: the phrase is an entry's
// spelling, its word in Greek or Hebrew letters, or its usual meaning; or its meaning or definition holds the phrase
// (here: every word of it, and each pair of them side by side; a word in very many entries is passed over).
function _strongsFind(q) {
  var ql = String(q || '').toLowerCase().trim(), qf = _foldDiacritics(ql);
  var words = ql.split(/[^a-z0-9]+/).filter(Boolean), content = words.filter(function (w) { return !STOP.has(w); });
  var keys = [qf].concat(content), pairs = [];
  words.forEach(function (w, i) { if (i && !STOP.has(w) && !STOP.has(words[i - 1])) pairs.push(words[i - 1] + ' ' + w); });
  var need = {}; keys.concat(pairs).forEach(function (k) { if (k) need[_sPiece(k)] = 1; });
  var nonLatin = /[^\u0000-\u024f]/.test(ql);
  return Promise.all(Object.keys(need).map(function (p) { return _sGet(p).then(function (d) { need[p] = d || { p: {}, d: {}, x: [] }; }); })
    .concat(nonLatin ? [_sGet('lemma')] : [])).then(function (got) {
    var lemma = nonLatin ? got[got.length - 1] || {} : {};
    var primary = _sList((need[_sPiece(qf)] || { p: {} }).p[qf]);
    if (nonLatin && lemma[ql]) primary = _union(primary, lemma[ql]);
    var lists = [], skip = false;
    content.concat(pairs).forEach(function (k) {
      var pc = need[_sPiece(k)]; if (!pc) return;
      if (pc.x.indexOf(k) !== -1) return;          // in very many entries: says nothing
      if (!pc.d[k]) { skip = true; return; }       // in none: the phrase is not there
      lists.push(_sList(pc.d[k]));
    });
    var defn = skip || !lists.length ? [] : lists.reduce(function (a, b) { var s = new Set(b); return a.filter(function (x) { return s.has(x); }); });
    return { primary: primary.sort(function (a, b) { return a - b; }), defn: defn };
  });
}
// The cards for some entries, in their order: { key, entry: { lemma, translit, short } }.
function _strongsCards(ns) {
  var files = {};
  ns.forEach(function (n) { var c = _strongsCode(n); files[c[0] + Math.floor(+c.slice(1) / 250)] = 1; });
  return Promise.all(Object.keys(files).map(function (f) { return _sGet('cards/' + f).then(function (d) { files[f] = d || {}; }); })).then(function () {
    return ns.map(function (n) {
      var c = _strongsCode(n), e = (files[c[0] + Math.floor(+c.slice(1) / 250)] || {})[c];
      return e ? { key: c, entry: { lemma: e[0], translit: e[1], short: e[2] } } : null;
    }).filter(Boolean);
  });
}

// ── Explore: Topics ───────────────────────────────────────────────────────
// Nave's topics (each a Question in Biblepedia, a Biblepedia article's Verses section, or a topic page under /answers/) and
// Torrey's in one row. A subject that both have is shown once.
function _exploreTopics(about, container) {
  Promise.all([_loadTopicsLite(), _loadTorreyTitles()]).then(function (d) {
    var list = (d[0] || []).map(function (t) { return { t: t.t, n: t.n, href: topicHref(t) }; });
    var have = new Set(list.map(function (t) { return t.t.toLowerCase(); })), seen = new Set(), res = [];
    (d[1] || []).forEach(function (t) {
      if (!have.has(t[1].toLowerCase())) list.push({ t: t[1], n: t[2], href: '/biblepedia/?torrey=' + encodeURIComponent(t[0]) });
    });
    about.forEach(function (w) {
      _firstHits([w], list, function (t, re) { return re.test(t.t); }).hits.forEach(function (t) { if (!seen.has(t.href)) { seen.add(t.href); res.push(t); } });
    });
    _setExploreCount('topics', res.length);
    function chips(n) {
      return '<div class="omni-topics-row">' + res.slice(0, n).map(function (t) {
        return '<a class="omni-topic-chip" href="' + escHtml(t.href) + '">' + escHtml(_niceTitle(t.t)) +
          (t.n ? ' <span class="omni-topic-chip__count">(' + t.n + ')</span>' : '') + '</a>';
      }).join('') + '</div>';
    }
    container.innerHTML = chips(12) + (res.length > 12 ? '<button type="button" class="omni-see-all omni-see-all--btn">All ' + res.length + ' topics</button>' : '');
    var btn = container.querySelector('button');
    if (btn) btn.addEventListener('click', function () { container.innerHTML = chips(res.length); });
  }).catch(function () { _setExploreCount('topics', 0); });
}

// ── Explore: Bible Names (Hitchcock) ──────────────────────────────────────
// OS-H: Hitchcock's Bible Names dictionary — useful for proper-noun queries.
function _exploreNames(about, container) {
  _hitchLoad().then(function () {
    if (!_hitchData) { container.innerHTML = '<p class="omni-none">—</p>'; return; }
    var res = _firstHits(about, _hitchData, function (e, re) { return re.test(e.term); }).hits;
    _setExploreCount('names', res.length);
    if (!res.length) { container.innerHTML = '<p class="omni-none">No name entries found.</p>'; return; }
    container.innerHTML = res.slice(0, 10).map(function (e) {
      var href = escHtml(_bpHref(e.id));
      return '<div class="search-dict-result">' +
        '<div class="sdr-head">' +
          '<a class="sdr-term" href="' + href + '">' + escHtml(e.term) + '</a>' +
          '<span class="sdr-source">Hitchcock</span>' +
        '</div>' +
        '<p class="sdr-brief">' + escHtml(e.meaning) + '</p>' +
      '</div>';
    }).join('');
  });
}

// ── On the site ───────────────────────────────────────────────────────────
// Every page of the site that holds the query's words, from the site index (site-search.js, tools/build-site-index.mjs):
// answers, Biblepedia, studies, the Library's works and their sections, history, places, lessons and the site's own
// pages. Topics have their own row. Chips keep one kind; eight show at a time.
// At low priority: these come after the verses. The files a search of the query will read are fetched when the verse
// search starts (_sitePrefetch), so on a slow connection their 230 KB arrive while the verses are found and drawn, not
// after (slow 4G: the group came about 3 s after the verses); they are read (parsed) only when the group is drawn, so
// that work does not slow the verses either.
var _sitePre = Object.create(null);
var _site = createSiteSearch(function (path) {
  var early = _sitePre[path]; delete _sitePre[path];
  return (early || fetch(_resolve('../' + path), { priority: 'low' })).then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); });
});
function _sitePrefetch(query) {
  _site.paths(query).then(function (list) {
    (list || []).forEach(function (p) {
      var path = 'search-index/site/' + p;
      if (!_sitePre[path]) _sitePre[path] = fetch(_resolve('../' + path), { priority: 'low' }).catch(function () { return { ok: false }; });
    });
  }).catch(function () {});
}
function _siteFor(query) { return _site.search(String(query || '').trim()); }
var _SITE_KINDS = [['a', 'Questions'], ['t', 'Topics'], ['b', 'Biblepedia'], ['s', 'Studies'], ['wl', 'Library'], ['e', 'History'], ['p', 'Places'], ['g', 'Lessons'], ['x', 'Site pages']];
// Those that hold every word, when there are a few; else all that hold any.
function _siteKeep(found) {
  var all = found.filter(function (r) { return r.all; });
  return all.length >= 5 ? all : found;
}
function _siteList(list, container, foot) {
  var pick = '', shown = 8;
  function draw() {
    var have = pick ? list.filter(function (r) { return pick.indexOf(r.k) !== -1; }) : list;
    var counts = _SITE_KINDS.map(function (g) { return [g[0], g[1], list.filter(function (r) { return g[0].indexOf(r.k) !== -1; }).length]; })
      .filter(function (g) { return g[2]; });
    var chip = function (k, label) { var on = pick === k; return '<button type="button" class="omni-site-kind' + (on ? ' omni-site-kind--on' : '') + '" data-k="' + k + '" aria-pressed="' + on + '">' + escHtml(label) + '</button>'; };
    container.innerHTML = (counts.length > 1 ? '<div class="omni-site-kinds" role="group" aria-label="Show only">' + chip('', 'All ' + list.length) +
        counts.map(function (g) { return chip(g[0], g[1] + ' ' + g[2]); }).join('') + '</div>' : '') +
      have.slice(0, shown).map(function (r) {
        return '<a class="omni-site" href="' + escHtml(r.url) + '"><span class="omni-site__kind">' + escHtml(r.kind) + '</span>' +
          '<span class="omni-site__main"><span class="omni-site__title">' + escHtml(r.title) + '</span>' +
          (r.work ? '<span class="omni-site__work">' + escHtml(r.work) + '</span>' : '') +
          '<span class="omni-site__desc" data-desc="' + r.id + '"></span></span></a>';
      }).join('') +
      (have.length > shown ? '<button type="button" class="omni-see-all omni-see-all--btn" data-more>Show more (' + (have.length - shown) + ' more)</button>' : '') + (foot || '');
    _site.describe(have.slice(0, shown).map(function (r) { return r.id; })).then(function (d) {
      container.querySelectorAll('[data-desc]').forEach(function (el) { el.textContent = d[el.getAttribute('data-desc')] || ''; });
    }).catch(function () {});
  }
  container.onclick = function (e) {
    var k = e.target.closest('[data-k]');
    if (k) { pick = k.getAttribute('data-k'); shown = 8; draw(); return; }
    if (e.target.closest('[data-more]')) { shown += 16; draw(); }
  };
  draw();
}
function _exploreSite(query, container, gen) {
  _siteFor(query).then(function (found) {
    if (gen !== _searchGeneration) return;
    var list = _siteKeep((found || []).filter(function (r) { return r.k !== 't'; }));
    _setExploreCount('site', list.length);
    if (!list.length) { container.innerHTML = '<p class="omni-none">Nothing else on the site has those words.</p>'; return; }
    _siteList(list, container, list.some(function (r) { return r.k === 'b'; })
      ? '<a class="omni-see-all" href="' + escHtml('/biblepedia/?q=' + encodeURIComponent(query)) + '">Search Biblepedia’s reference encyclopedias too →</a>' : '');
  }).catch(function () { _setExploreCount('site', 0); });
}
// ?in=<section>: that section's pages only, and a button to search everything.
function _searchScoped(query, out, gen) {
  var sc = SCOPES[_scope];
  _clearExplore();
  out.innerHTML = '<p class="omni-loading">Searching ' + escHtml(sc.name) + '…</p>';
  _site.search(query, { kinds: sc.kinds }).then(function (found) {
    if (gen !== _searchGeneration) return;
    var list = _siteKeep(found || []);
    out.innerHTML = '<div class="search-scope"><span>Searching ' + escHtml(sc.name) + ' only.</span> <button type="button" class="search-scope__wide">Search the Bible and the whole site</button></div><div class="search-scope__list"></div>';
    out.querySelector('.search-scope__wide').addEventListener('click', function () {
      _scope = null; var inp = document.getElementById('bsw-search-input');
      if (inp) inp.placeholder = 'Ask a question, or type a word, a verse or a name';
      handleSearchInput(query);
    });
    var box = out.querySelector('.search-scope__list');
    if (!list.length) box.innerHTML = '<p class="search-page-none">Nothing in ' + escHtml(sc.name) + ' has those words.</p>';
    else _siteList(list, box, '');
  }).catch(function () {
    if (gen === _searchGeneration) out.innerHTML = '<p class="search-page-none">Could not search ' + escHtml(sc.name) + '. Check your connection and try again.</p>';
  });
}

// ── _applyExploreFilter ───────────────────────────────────────────────────
// Shows the groups: all of them, or the one chosen. A group that found nothing is never shown, and neither is its button.
function _applyExploreFilter(filter) {
  _exploreFilter = filter;
  var any = 0;
  document.querySelectorAll('[data-explore-filter]').forEach(function (btn) {
    var key = btn.getAttribute('data-explore-filter'), on = key === filter;
    btn.classList.toggle('search-explore-filter--active', on);
    btn.setAttribute('aria-pressed', String(on));   // AUD-25: expose toggle state to assistive tech.
    if (key === 'all') return;
    var sec = document.querySelector('[data-explore-section="' + key + '"]'), n = sec ? +(sec.getAttribute('data-n') || 0) : 0;
    btn.hidden = !n; if (n) any++;
  });
  document.querySelectorAll('[data-explore-section]').forEach(function (sec) {
    var key = sec.getAttribute('data-explore-section');
    sec.hidden = !+(sec.getAttribute('data-n') || 0) || !(filter === 'all' || key === filter);
  });
  var row = document.getElementById('bsw-explore-filters'); if (row) row.hidden = any < 2;
}

// Each group calls this when it knows how much it found.
function _setExploreCount(key, count) {
  var sec = document.querySelector('[data-explore-section="' + key + '"]'), el = document.querySelector('[data-explore-count="' + key + '"]');
  if (sec) sec.setAttribute('data-n', count);
  if (el) el.textContent = count > 0 ? String(count) : '';
  _applyExploreFilter(_exploreFilter);
}

// ── Topics index for search (site-wide topic pages) ───────────────────────
// Fetches data/topics-index.json — a manifest of all site study-guide pages.
var _topicsIndexCache = null;

function _buildTopicsIndex() {
  if (_topicsIndexCache) return Promise.resolve(_topicsIndexCache);
  return fetch(TOPICS_INDEX_URL)
    .then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
    .then(function (d) { _topicsIndexCache = d; return d; })
    .catch(function () { return []; });
}

function _guideHref(g) { return g.href ? _resolve('../../' + g.href) : TOPICS_ROOT + g.slug + '/'; }

// ── Search history ────────────────────────────────────────────────────────
// Persists the 10 most recent search queries in localStorage.
function _saveSearchHistory(query) {
  if (!query || query.length < 2) return;
  try {
    var hist = JSON.parse(localStorage.getItem('bsw_search_history') || '[]');
    hist = hist.filter(function (q) { return q !== query; });
    hist.unshift(query);
    if (hist.length > 10) hist.length = 10;
    localStorage.setItem('bsw_search_history', JSON.stringify(hist));
  } catch (e) {}
}

export function _getSearchHistory() {
  try { return JSON.parse(localStorage.getItem('bsw_search_history') || '[]'); }
  catch (e) { return []; }
}

// A question in the address (a link, or a search from the search window) starts reading the search's base files as soon
// as this script runs, before the page's Bible data has loaded: on a first visit that was a quarter of the wait.
(function () {
  if (typeof location === 'undefined' || !/[?&]q=/.test(location.search) || /[?&]in=/.test(location.search)) return;
  ['search-index/words.json', 'search-index/topics.json', 'search-index/fame.json', 'search-index/notes-at.json'].forEach(function (p) { _search.get(p); });
  _loadArticles(_typedNames(new URLSearchParams(location.search).get('q'))); _buildTopicsIndex();
}());

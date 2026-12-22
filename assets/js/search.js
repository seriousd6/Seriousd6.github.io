/* search.js — Search page init, verse search, Strong's, explore/omni-search, topics search.
 *
 * Entry points:
 *   initSearchPage()  — called by entries/search.js only on search/index.html; wires the
 *                       full search UI. (The global sidebar Search button + hotkeys live
 *                       in core-boot.js buildSearchNav so other pages don't load this file.)
 *
 * The page has two top-level modes toggled by [data-search-tab]:
 *   "verse"   — full-text keyword search across all Bible book JSON files.
 *   "explore" — combined omni-search: verses preview + Nave's topics + Strong's + dict + library.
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
 *   Library:       .omni-lib-card and its BEM children
 *   History:       .search-history-dropdown, .search-history-chips, .search-history-chip
 */
'use strict';

import {
  englishVersion, loadBook, parseRef, normalizeBook, metaBooks, bookLookup, bookOrder,
  READER_URL, STRONGS_ROOT, TOPICS_ROOT, TOPICS_INDEX_URL,
  escHtml, computeTextSimilarity, _scoreResult,
  _loadLibIndex, _loadLibSearch, libIndexCache, bookCache,
  loadStrongs, _resolve,
  _torreyLoad, _torreyData, _hitchLoad, _hitchData
} from './core.js';

var _LIBRARY_ROOT = _resolve('../../library/');
import { _naveLoad, _naveData } from './library.js';
import { createSearch, decodeVerseId, phraseScore, stemWord, wordsOf } from './search-index.js';
import { STOP, WEAK } from './search-words.js';

// Lazy list of built /answers/ pages (emitted by tools/build-assets.mjs) so
// topical queries can surface their answer page without risking a 404.
// Lite topic list {s: slug, t: title, n: verse count} emitted by
// tools/build-assets.mjs — the chip renderers need those three fields, not
// the 1.4 MB nave.json. Bare-repo dev servers fall back to deriving the
// same shape from nave.
var _topicsLite = null;
function _loadTopicsLite() {
  if (_topicsLite) return _topicsLite;
  _topicsLite = fetch(_resolve('../topics-lite.json'))
    .then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); })
    .catch(function () {
      return _naveLoad().then(function () {
        return _naveData ? _naveData.filter(function (t) { return (t.verses || []).length > 0; })
          .map(function (t) { return { s: t.slug, t: t.title, n: t.verses.length }; }) : null;
      });
    });
  return _topicsLite;
}

import { loadSectionBody, searchSectionsFull } from './sections.js';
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
  if (tabParam && tabParam !== 'verse') {
    setSearchTab(tabParam);
  } else if (qParam) {
    input.value = qParam;
    handleSearchInput(qParam);
  }
}

function _clearResults() {
  _searchGeneration++;
  history.replaceState(null, '', location.pathname);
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
  history.replaceState(null, '', '?q=' + encodeURIComponent(query));
  if (sortRow) sortRow.hidden = true;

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
  var literal = extractLiteral(query), allowed = _allowedBooks();
  _search.findAnswers(literal || query, { allowed: allowed, parse: _parseForIndex, books: new Set(books.map(function (b) { return b.name.toLowerCase(); })) }).then(function (res) {
    if (gen !== _searchGeneration) return;
    if (!res) { _scanAll(query, literal, allowed, version, gen); return; }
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
function _fillVerses(res, literal, version) {
  var books = metaBooks || [], need = {}, taken = [];
  res.verses.forEach(function (m) {
    var d = decodeVerseId(m.id);
    // Each book is a download: past 18 books, only verses from books already wanted are taken.
    if (!need[d.bookIdx] && Object.keys(need).length >= 18) return;
    need[d.bookIdx] = true; taken.push({ m: m, d: d });
  });
  return Promise.all(Object.keys(need).map(function (bi) {
    return loadBook(version, books[bi].id).then(function (c) { need[bi] = c; }).catch(function () { need[bi] = null; });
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
// articles.json: { t: {id: title}, n: {name-slug: [target, name as written]} } (tools/build-search-index.mjs).
function _loadArticles() {
  if (!_articles) _articles = fetch(_resolve('../search-index/articles.json')).then(function (r) { return r.ok ? r.json() : {}; })
    .then(function (a) { return { t: (a && a.t) || {}, n: (a && a.n) || {} }; })
    .catch(function () { _articles = null; return { t: {}, n: {} }; });
  return _articles;
}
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
  return Promise.all([_loadArticles(), _buildTopicsIndex()]).then(function (d) {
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
    else if (topic && topic.question) leads.push({ kind: 'Answer', title: topic.question, sub: topic.short, links: [['Read the answer', '/answers/' + topic.slug + '/']].concat(article ? [article] : []) });
    else if (topic && !(res.word && topic.n < 5)) leads.push({ kind: 'Topic', title: _niceTitle(topic.title), links: [[topic.n + (topic.n === 1 ? ' verse' : ' verses'), '/answers/' + topic.slug + '/']].concat(article ? [article] : []) });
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
// Omni-search on the "Explore" tab. Builds five sections inside
// #bsw-explore-output: Verses, Word Studies, Topics (Nave's), Dictionary, Library.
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
    { key: 'notes',      title: 'Commentary' },
    { key: 'voices',     title: 'Earlier commentators, summarized' },
    { key: 'sections',   title: 'Passages' },
    { key: 'topics',     title: 'Topics' },
    { key: 'words',      title: 'Greek and Hebrew words' },
    { key: 'guides',     title: 'Studies' },
    { key: 'dictionary', title: 'Biblepedia' },
    { key: 'names',      title: 'Meaning of names' },
    { key: 'library',    title: 'Library' }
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
    dictionary: function (b) { _exploreDict(about, b); }, names: function (b) { _exploreNames(about, b); }, library: function (b) { _exploreLibrary(about, b); },
    guides: function (b) { _exploreGuides(about, b); } };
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
      var place = b.name + ' ' + n.ch + ':' + n.from;
      return '<div class="bsw-search-result omni-note"><a class="bsw-search-result__ref" href="/study/passage/?ref=' + encodeURIComponent(place) + '&open=' + (kind === 's' ? 'synthesis' : 'digest') + '&to=' + n.to + '">' + escHtml(place + (n.to > n.from ? '–' + n.to : '')) + '</a>' +
        (n.label ? '<span class="bsw-search-result__title">' + escHtml(n.label) + '</span>' : '') +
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
  loadSectionBody().then(function () {
    var res = null, total = 0;
    for (var i = 0; i < about.length && !total; i++) {
      res = searchSectionsFull(about[i]);            // { title:[…], body:[…] }
      if (i) res.body = [];                            // one word of a question is in too many passages' text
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

    // Load each needed book once (loadBook caches), then render verse sets.
    var bookIds = {};
    show.forEach(function (it) { bookIds[it.s.book] = true; });
    Promise.all(Object.keys(bookIds).map(function (b) {
      return loadBook(version, b).then(function (ch) { bookIds[b] = ch; }).catch(function () { bookIds[b] = null; });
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

  Promise.all([loadStrongs('greek'), loadStrongs('hebrew')]).then(function (dicts) {
    var primary = [], byDefn = [], codes = new Set((found && found.word && found.word.codes) || []);
    for (var i = 0; i < about.length && !primary.length && !byDefn.length; i++) {
      var ql = about[i], qf = _foldDiacritics(ql), re = new RegExp('\\b' + ql.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\b', 'i');
      dicts.forEach(function (dict) {
        Object.keys(dict || {}).forEach(function (key) {
          var e = dict[key], hit = { key: key, entry: e };
          // The word itself, or what it usually means; then words whose dictionary entry mentions it.
          if (codes.has(key) || (e.lemma || '').toLowerCase() === ql || _foldDiacritics((e.translit || '').toLowerCase()) === qf ||
              (e.short || '').toLowerCase().split(/,\s*/)[0] === ql) primary.push(hit);
          else if (re.test(e.short || '') || re.test(e.def || '')) byDefn.push(hit);
        });
      });
    }

    // Primary matches first, then definition matches; cap display at 8.
    var results = primary.concat(byDefn);
    if (!results.length) {
      _setExploreCount('words', 0);
      container.innerHTML = "<p class=\"omni-none\">No Strong's entries found.</p>";
      return;
    }

    _setExploreCount('words', results.length);
    container.innerHTML = results.slice(0, 4).map(_strongsCardHtml).join('') +
    (results.length > 4
      ? '<button type="button" class="omni-see-all omni-see-all--btn">Show all ' + results.length + " matches</button>"
      : '');
    var moreBtn = container.querySelector('.omni-see-all--btn');
    if (moreBtn) moreBtn.addEventListener('click', function () {
      container.innerHTML = results.map(_strongsCardHtml).join('');
    });
  }).catch(function () {
    container.innerHTML = "<p class=\"omni-none\">Could not load Strong's data.</p>";
  });
}

// ── Explore: Topics ───────────────────────────────────────────────────────
// Nave's topics (each has an Answers page) and Torrey's in one row. A subject that both have is shown once.
function _exploreTopics(about, container) {
  Promise.all([_loadTopicsLite(), _torreyLoad()]).then(function (d) {
    var list = (d[0] || []).map(function (t) { return { t: t.t, n: t.n, href: '/answers/' + t.s + '/' }; });
    var have = new Set(list.map(function (t) { return t.t.toLowerCase(); })), seen = new Set(), res = [];
    (_torreyData || []).forEach(function (t) {
      if (!have.has(t.title.toLowerCase())) list.push({ t: t.title, n: t.verses.length, href: '/biblepedia/?torrey=' + encodeURIComponent(t.slug) });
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

// ── Explore: Biblepedia ───────────────────────────────────────────────────
// Biblepedia's articles whose title, or another name they answer to (Calvary for Golgotha), holds the
// query's word: up to 8, the exact name first. (This section once listed Smith's titles only; Smith's,
// Easton's and ISBE are all read inside the Biblepedia articles.)
var _bpList = null;
function _bpNames(a) {
  if (_bpList) return _bpList;
  _bpList = Object.keys(a.t).map(function (id) { return { target: id, term: a.t[id] }; });
  Object.keys(a.n).forEach(function (k) {
    var v = a.n[k];
    if (v[1] !== a.t[v[0].split('#')[0]]) _bpList.push({ target: v[0], term: v[1], alias: true });
  });
  return _bpList;
}
function _exploreDict(about, container) {
  _loadArticles().then(function (a) {
    var found = _firstHits(about, _bpNames(a), function (e, re) { return re.test(e.term); });
    var w = String(found.word || '').toLowerCase().replace(/s$/, '');
    var rank = function (e) { var t = e.term.toLowerCase(); return t === w || t === w + 's' ? 0 : t.indexOf(w) === 0 ? 1 : 2; };
    var seen = {}, res = found.hits.slice().sort(function (x, y) {
      return rank(x) - rank(y) || (x.alias ? 1 : 0) - (y.alias ? 1 : 0) || x.term.length - y.term.length || x.term.localeCompare(y.term);
    }).filter(function (e) { var k = e.target.split('#')[0]; if (seen[k]) return false; seen[k] = true; return true; });
    _setExploreCount('dictionary', res.length);
    if (!res.length) {
      container.innerHTML = '<p class="omni-none">No Biblepedia articles found.</p>';
      return;
    }
    container.innerHTML = res.slice(0, 8).map(function (e) {
      return '<div class="search-dict-result">' +
        '<div class="sdr-head">' +
          '<a class="sdr-term" href="' + escHtml(_bpHref(e.target)) + '">' + escHtml(e.alias ? _bpTitle(a, e.target) : e.term) + '</a>' +
          '<span class="sdr-source">Biblepedia</span>' +
        '</div>' +
        (e.alias ? '<p class="sdr-brief">Also called ' + escHtml(e.term) + '</p>' : '') +
      '</div>';
    }).join('') +
    '<a class="omni-see-all" href="' + escHtml('/biblepedia/?q=' + encodeURIComponent(found.word || about[0] || '')) + '">' +
      (res.length > 8 ? 'All ' + res.length + ' in Biblepedia, with the reference encyclopedias →' : 'Search Biblepedia and the reference encyclopedias →') + '</a>';
  }).catch(function () {
    container.innerHTML = '<p class="omni-none">Could not load Biblepedia.</p>';
  });
}

// ── Explore: Library ──────────────────────────────────────────────────────
// Full-text search across all library documents using the passage-level search
// index (data/library/search-index.json). Falls back to title matching via the
// manifest when a doc has no entries in the search index.
function _exploreLibrary(about, container) {
  Promise.all([
    _loadLibIndex().catch(function () { return null; }),
    _loadLibSearch().catch(function () { return null; })
  ]).then(function (both) {
    var index     = both[0];
    var searchIdx = both[1];

    if (!index && !searchIdx) { container.innerHTML = '<p class="omni-none">—</p>'; return; }

    // Build docId → index entry map for title/year/abbrev lookup.
    var indexMap = Object.create(null);
    if (index) index.forEach(function (d) { indexMap[d.id] = d; });

    // The first passage of each work that has the words, with what stands around them.
    var hits = Object.create(null);
    var f = _firstHits(about, searchIdx || [], function (e, re) { return re.test(e.heading || '') || re.test(e.text || ''); }), q = f.word;
    f.hits.forEach(function (entry) {
      if (hits[entry.docId]) return;
      var idx = (entry.text || '').search(f.re), snippet = '';
      if (idx !== -1) {
        var s = Math.max(0, idx - 60), e = Math.min(entry.text.length, idx + q.length + 80);
        snippet = (s > 0 ? '…' : '') + entry.text.slice(s, e).trim() + (e < entry.text.length ? '…' : '');
      }
      hits[entry.docId] = { docId: entry.docId, snippet: snippet, ref: entry.ref };
    });

    // A work named for the subject comes first, also when no passage of it is in the search index.
    var titled = _firstHits(about, index || [], function (d, re) { return re.test(d.title); }).hits, inTitle = new Set(titled.map(function (d) { return d.id; }));
    titled.forEach(function (doc) { if (!hits[doc.id]) hits[doc.id] = { docId: doc.id, snippet: doc.desc || '', ref: null }; });
    var results = Object.keys(hits).map(function (k) { return hits[k]; })
      .sort(function (a, b) { return inTitle.has(b.docId) - inTitle.has(a.docId); });
    _setExploreCount('library', results.length);
    if (!results.length) {
      container.innerHTML = '<p class="omni-none">No library documents found.</p>';
      return;
    }

    container.innerHTML = results.slice(0, 6).map(function (hit) {
      var doc      = indexMap[hit.docId] || {};
      // section param is 0-based; search index ref is 1-based — subtract 1
      var secIdx   = hit.ref ? Math.max(0, parseInt(hit.ref, 10) - 1) : 0;
      var secParam = secIdx > 0 ? '&section=' + secIdx : '';
      var href = escHtml(_LIBRARY_ROOT + '?doc=' + encodeURIComponent(hit.docId) +
                         secParam + '&focus=1');
      return '<a class="omni-lib-card" href="' + href + '">' +
        (doc.abbrev ? '<span class="omni-lib-card__abbrev">' + escHtml(doc.abbrev) + '</span>' : '') +
        '<span class="omni-lib-card__title">' + escHtml(doc.title || hit.docId) + '</span>' +
        (doc.year ? '<span class="omni-lib-card__year">' + doc.year + '</span>' : '') +
        (hit.snippet ? '<span class="omni-lib-card__snippet">' + _markWords(hit.snippet, q.split(' ').map(stemWord)) + '</span>' : '') +
      '</a>';
    }).join('');
  }).catch(function () {
    container.innerHTML = '<p class="omni-none">Could not load library.</p>';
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

// ── Explore: Study Guides ─────────────────────────────────────────────────
// INTENT: Searches site study-guide pages using TOPICS_INDEX_URL (data/topics-index.json).
//   When a guide entry has an explicit `href` field, that path is used directly
//   because study guides live at study-guides/, not the default topics/ path.
//   Falling back to TOPICS_ROOT + slug would produce broken links for study guides.
// CHANGE? If study guides move to a different URL structure, update the href
//   fallback path here and the `href` field generation in topics-index.json.
// VERIFY: Search "hebrews" in Explore; the result link should go to
//   study-guides/hebrews/, not topics/hebrews/.
function _exploreGuides(about, container) {
  _buildTopicsIndex().then(function (guides) {
    if (!guides || !guides.length) {
      container.innerHTML = '<p class="omni-none">No study guides found.</p>';
      return;
    }
    var res = _firstHits(about, guides, function (g, re) { return re.test(g.title) || re.test(g.desc || ''); }).hits;
    _setExploreCount('guides', res.length);
    if (!res.length) {
      container.innerHTML = '<p class="omni-none">No study guides match.</p>';
      return;
    }
    container.innerHTML = res.map(function (g) {
      // Use explicit href when present (e.g. study-guides/), fall back to topics/ path
      var href = escHtml(_guideHref(g));
      return '<a class="omni-lib-card" href="' + href + '">' +
        '<span class="omni-lib-card__title">' + escHtml(g.title) + '</span>' +
        (g.desc ? '<span class="omni-lib-card__snippet">' + escHtml(g.desc) + '</span>' : '') +
      '</a>';
    }).join('');
  }).catch(function () {
    container.innerHTML = '<p class="omni-none">Could not load study guides.</p>';
  });
}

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

/* reader.js — Bible reader page: lookup, browse, keyboard nav, sidebar, compare */
'use strict';

import {
  getVersion, setVersion, loadBook, loadCrossRefs, loadChapters, chapterRange, loadCommentary, parseRef, parseMultiRef,
  normalizeBook, metaBooks, metaVersions, bookOrder, READER_URL, SEARCH_URL, MAPS_URL, WORD_URL, escHtml,
  _compareCanonical, parseCrossRefEntry, resolveVerses,
  ATTRIBUTION, COMMENTARY_SOURCES, getCommentarySource, setCommentarySource, decorateCatena, buildCatenaFilter, addCatenaStart, loadMktAll, decorateMkt,
  onVersionChange, markVersionLang, ORIGINAL, originalMarks, setOriginalMarks, _resolve, BOOKMARKS_URL, NOTES_URL,
  BOOK_MAP_LINKS, MAP_LABELS, commSpan
} from './core.js';
import { addOtherLanguages, showVersion } from './version-languages.js';
import { initReaderLanguage, localizeRef, englishRef } from './reader-language.js';
import { autoTagTerms, autoTagTermsWhenReady } from './terms.js';
import { loadSectionData, resolveAlias, runSectionSearch } from './sections.js';
import {
  getNotes, getNote, saveNote, toggleHighlight, _HL_COLORS,
  _historyPush, _historyGet, _recordReadingDay, getNotesForVerse, getNotesForChapter,
  createNoteV2, deleteNoteV2, updateNoteV2, _noteRelTime
} from './storage.js';
import {
  wireRefLinks, wireRefEl, applyHighlights, applyBookmarks, autoTagRefs,
  autoTagBareRefs, autoTagBareChapters
} from './wire.js';
import { markEchoVerses, loadEchoCounts, placeEchoCounts, isEchoEnabled } from './parallels.js';
import { reserveRail } from './reader-rail.js';
import { localToday } from './plans-state.js';
import { autoMarkAll, chapterReadDate, setChapterRead } from './plan-auto.js';
import { illustratorButton } from './illustrator.js';
import { emitDeskNav } from './desk-frame.js';
import { isParallelsEnabled, setParallelsEnabled, injectParallelPanels } from './synoptic.js';
import {
  getInterlinearEnabled, setInterlinearEnabled, injectAllInterlinearRows, setRiHighlightCode
} from './interlinear.js';

export { initViewToggle, initStudyToolsToggle, initSplitToggle, initFontSizeControls, initWideToggle, initSidebarToggle } from './interlinear.js';

// ── Xref footnote-numbers toggle ──────────────────────────────────────────
var XREF_NOTES_KEY = 'bsw_xref_notes';

export function isXrefNotesEnabled()    { return !!localStorage.getItem(XREF_NOTES_KEY); }
// INTENT: Persist the cross-reference footnote-number toggle so the user's preference
//   survives page reload — presence of the key means on, absence means off.
// CHANGE? XREF_NOTES_KEY is read back by isXrefNotesEnabled and by initXrefNotesToggle
//   on load (line ~47). If the key name changes, update both; also update the VERIFY below.
// VERIFY: Enable † Footnotes in the reader; reload — the button should still appear active
//   and verse footnote numbers should be visible in the text.
export function setXrefNotesEnabled(on) {
  try {
    if (on) localStorage.setItem(XREF_NOTES_KEY, '1');
    else    localStorage.removeItem(XREF_NOTES_KEY);
  } catch (e) {}
  document.body.classList.toggle('bsw-xref-notes-on', !!on);
}

export function initXrefNotesToggle() {
  var browseBar = document.querySelector('.reader-browse-bar');
  if (!browseBar || document.getElementById('reader-xref-notes-btn')) return;

  // Apply persisted state on load (absent key = default off)
  setXrefNotesEnabled(isXrefNotesEnabled());

  var on  = isXrefNotesEnabled();
  var btn = document.createElement('button');
  btn.id        = 'reader-xref-notes-btn';
  btn.className = 'reader-xref-notes-btn' + (on ? ' reader-xref-notes-btn--on' : '');
  btn.setAttribute('aria-pressed', on ? 'true' : 'false');
  btn.title     = 'Show cross-reference footnote numbers inline';
  btn.textContent = '† Footnotes';

  // Prefer the 📖 Study Tools popover (interlinear.js); fall back to inline.
  var stPop = document.getElementById('reader-studytools-popover');
  if (stPop) {
    stPop.appendChild(btn);
  } else {
    var hint = browseBar.querySelector('.reader-browse-hint');
    browseBar.insertBefore(btn, hint || null);
  }

  btn.addEventListener('click', function () {
    on = !on;
    setXrefNotesEnabled(on);
    if (on) injectReaderFootnotes(document.getElementById('reader-results'));   // built only when shown
    btn.classList.toggle('reader-xref-notes-btn--on', on);
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
  });
}

// ── Compare state ─────────────────────────────────────────────────────────
var COMPARE_KEY = 'bsw_compare';
export function isCompareEnabled()    { return !!localStorage.getItem(COMPARE_KEY); }
export function getCompareVersion()   { return localStorage.getItem(COMPARE_KEY) || ''; }
// INTENT: Persist the compare-mode version selection so the reader reopens in the
//   same side-by-side state; empty string means compare is off.
// CHANGE? COMPARE_KEY is read by isCompareEnabled and getCompareVersion on every doLookup.
//   Removing this key (e.g. user clears storage) silently disables compare mode — acceptable.
// VERIFY: Enable ⇅ Compare, choose a version, reload the reader — compare should still be
//   active with the same version selected, and two columns should render.
export function setCompareVersion(id) { try { localStorage.setItem(COMPARE_KEY, id || ''); } catch (e) {} }

export function initCompareToggle() {
  var browseBar = document.querySelector('.reader-browse-bar');
  if (!browseBar || document.getElementById('reader-compare-btn')) return;
  var btn = document.createElement('button');
  btn.id        = 'reader-compare-btn';
  btn.className = 'reader-compare-btn' + (isCompareEnabled() ? ' reader-compare-btn--on' : '');
  btn.setAttribute('aria-pressed', isCompareEnabled() ? 'true' : 'false');
  btn.title     = 'Read a second translation side by side with this one';
  btn.textContent = '2 Versions';
  var hint = browseBar.querySelector('.reader-browse-hint');
  browseBar.insertBefore(btn, hint || null);
  btn.addEventListener('click', function () {
    var on = !isCompareEnabled();
    if (on) {
      var primary = getVersion();
      var def     = null;
      if (metaVersions) {
        for (var i = 0; i < metaVersions.length; i++) {
          var mv = metaVersions[i];
          if (!mv.stub && !mv.lang && mv.id !== primary) { def = mv.id; break; }
        }
      }
      // The original-language text, or a Bible in another language, is set beside English.
      if (primary === ORIGINAL || (metaVersions && metaVersions.some(function (v) { return v.id === primary && v.lang; }))) def = 'BSB';
      setCompareVersion(def || 'KJV');
    } else {
      setCompareVersion('');
    }
    btn.classList.toggle('reader-compare-btn--on', on);
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    if (window._readerLookupFn) window._readerLookupFn();
  });
}

// INTENT: Build a per-verse CSS grid inside each result group, injecting the
//   compare layout into the existing DOM rather than replacing it. Primary cells
//   are filled immediately; secondary (cmpVer) cells start as loading placeholders
//   and are filled when resolveVerses resolves. Because primary text stays in place,
//   _deactivateCompare must remove only the compare grid, not the whole group.
// VERIFY: Toggle compare on/off; primary text should not flash or re-fetch.
//   The Network tab should show only one fetch per cmpVer×book combination.
export function injectComparePanel(groups, cmpVer, resultsEl) {
  var primaryVer = getVersion();
  var domGroups  = resultsEl.querySelectorAll('.reader-result-group');

  domGroups.forEach(function (groupEl, gIdx) {
    var g = groups[gIdx];
    if (!g || !g.verses || !g.verses.length) return;
    var textEl = groupEl.querySelector('.reader-result-group__text');
    var attrEl = groupEl.querySelector('.reader-result-group__attr');

    // Build the per-verse grid: two sticky column headers, then pairs of cells
    var grid = document.createElement('div');
    grid.className = 'reader-compare-grid';

    var hdrA = _buildComparePanelHdr(primaryVer, 'primary');
    hdrA.className = 'reader-compare-col-hdr reader-compare-col-hdr--a';
    var hdrB = _buildComparePanelHdr(cmpVer, 'secondary');
    hdrB.className = 'reader-compare-col-hdr reader-compare-col-hdr--b';
    grid.appendChild(hdrA);
    grid.appendChild(hdrB);

    // Primary cells filled immediately; secondary cells show a loading indicator
    g.verses.forEach(function (vObj) {
      var key = String(vObj.chapter) + ':' + String(vObj.verse);

      var cellA = document.createElement('div');
      cellA.className = 'reader-compare-cell reader-compare-cell--a';
      cellA.dataset.verse = key;
      cellA.dataset.ver = primaryVer;   // bible-notes.js paints and makes marks per column by this
      markVersionLang(cellA, primaryVer, g.ref.bookId);
      cellA.setAttribute('data-book', g.ref.bookName);
      cellA.setAttribute('data-ch', String(vObj.chapter));
      cellA.setAttribute('data-v', String(vObj.verse));
      var supA = document.createElement('sup');
      supA.className = 'reader-verse__num reader-compare-vnum';
      supA.textContent = String(vObj.verse);
      cellA.appendChild(supA);
      cellA.appendChild(document.createTextNode(vObj.text));

      var cellB = document.createElement('div');
      cellB.className = 'reader-compare-cell reader-compare-cell--b reader-compare-cell--loading';
      cellB.dataset.verse = key;
      cellB.dataset.ver = cmpVer;
      markVersionLang(cellB, cmpVer, g.ref.bookId);
      cellB.innerHTML = '<span class="reader-compare-loading">…</span>';

      grid.appendChild(cellA);
      grid.appendChild(cellB);
    });

    // Wire verse-number popups on primary cells (secondary fills asynchronously)
    wireVerseNumberPopup(grid);

    // Insert grid before bottom nav (or append), then remove the old flowing text block
    var bottomNav = groupEl.querySelector('.reader-chapter-nav--bottom');
    if (bottomNav) groupEl.insertBefore(grid, bottomNav);
    else groupEl.appendChild(grid);
    if (textEl && textEl.parentNode) textEl.parentNode.removeChild(textEl);
    if (attrEl && attrEl.parentNode) attrEl.parentNode.removeChild(attrEl);

    // Fill secondary cells once the comparison version loads
    resolveVerses(g.ref, cmpVer).then(function (verses) {
      var byVerse = {};
      if (verses && verses.length) {
        verses.forEach(function (v) { byVerse[v.chapter + ':' + v.verse] = v.text; });
      }
      grid.querySelectorAll('.reader-compare-cell--b').forEach(function (cell) {
        var key2 = cell.dataset.verse;
        var text = byVerse[key2];
        var vNum = key2.split(':')[1];
        cell.classList.remove('reader-compare-cell--loading');
        cell.innerHTML = '';
        if (text) {
          cell.setAttribute('data-book', g.ref.bookName);
          cell.setAttribute('data-ch', key2.split(':')[0]);
          cell.setAttribute('data-v', vNum);
          var supB = document.createElement('sup');
          supB.className = 'reader-verse__num reader-compare-vnum';
          supB.textContent = vNum;
          cell.appendChild(supB);
          cell.appendChild(document.createTextNode(text));
        } else {
          var unavail = document.createElement('span');
          unavail.className = 'reader-compare-unavail';
          unavail.textContent = '—';
          cell.appendChild(unavail);
        }
      });
      applyHighlights(grid);
      wireVerseNumberPopup(grid);
      var attrA = ATTRIBUTION[primaryVer] || '';
      var attrB = ATTRIBUTION[cmpVer] || '';
      if (attrA || attrB) {
        var splitAttr = document.createElement('div');
        splitAttr.className = 'reader-compare-attr';
        var cellAttrA = document.createElement('div');
        cellAttrA.className = 'reader-compare-attr__cell reader-compare-attr__cell--a';
        cellAttrA.innerHTML = attrA;
        var cellAttrB = document.createElement('div');
        cellAttrB.className = 'reader-compare-attr__cell reader-compare-attr__cell--b';
        cellAttrB.innerHTML = attrB;
        splitAttr.appendChild(cellAttrA);
        splitAttr.appendChild(cellAttrB);
        grid.after(splitAttr);
      }
    }).catch(function () {
      grid.querySelectorAll('.reader-compare-cell--b').forEach(function (cell) {
        cell.classList.remove('reader-compare-cell--loading');
        cell.innerHTML = '<span class="reader-compare-unavail">—</span>';
      });
      var attrFallback = ATTRIBUTION[primaryVer] || '';
      if (attrFallback) {
        var attrEl2 = document.createElement('p');
        attrEl2.className = 'reader-result-group__attr';
        attrEl2.innerHTML = attrFallback;
        grid.after(attrEl2);
      }
    });
  });
}

function _buildComparePanelHdr(versionId, role) {
  var hdr = document.createElement('div');
  hdr.className = 'reader-compare-panel__hdr';
  var lbl = document.createElement('span');
  lbl.className  = 'reader-compare-panel__label';
  lbl.textContent = role === 'primary' ? 'A:' : 'B:';
  var sel = document.createElement('select');
  sel.className = 'reader-compare-ver-sel';
  sel.setAttribute('aria-label', role === 'primary' ? 'Primary version' : 'Comparison version');
  if (metaVersions) {
    metaVersions.forEach(function (mv) {
      if (mv.group === 'apocrypha') return;
      if (mv.stub || mv.lang) return;
      var opt = document.createElement('option');
      opt.value = mv.id; opt.textContent = mv.id; opt.title = mv.name;
      if (mv.id === versionId) opt.selected = true;
      sel.appendChild(opt);
    });
    addOtherLanguages(sel, metaVersions, versionId);
  }
  sel.addEventListener('change', function () {
    if (role === 'primary') { setVersion(sel.value); }
    else { setCompareVersion(sel.value); if (window._readerLookupFn) window._readerLookupFn(); }
  });
  hdr.appendChild(lbl); hdr.appendChild(sel);
  return hdr;
}

// ── Reader nav state ──────────────────────────────────────────────────────
window._readerNavState  = null;
window._readerGroups    = [];
// CHANGE? window._readerLookupFn is assigned to doLookup inside initReaderLookup() and
//   called by: _navigateChapter (prev/next chapter), initCompareToggle (compare on/off),
//   onVersionChange callback, and the keyboard nav handler. Removing or renaming the
//   assignment breaks all in-page navigation without any JS error — it just silently noops.
window._readerLookupFn  = null;
var _deskFollowing = false;   // true while a lookup is following a Desk goto

// ── Chapter read tracking ─────────────────────────────────────────────────
// INTENT: Module-level constant so the key is visible in search and easy to update.
// CHANGE? progress/index.html reads this same key to render the chapter progress grid.
//   If this key is renamed, update progress/index.html:getChapterRead() too.
// VERIFY: Mark a chapter as read in the reader; inspect localStorage — bsw_chapter_read
//   should contain { bookId: { ch: "YYYY-MM-DD" } } (plan-auto.js keeps that shape).
// (key: bsw_chapter_read, read and written only through plan-auto.js)

// Step 11: a chapter marks itself read when its end comes into view after the reader has
// been on it for AUTO_READ_MS. The button toggles by hand both ways (undo). Chapters undone
// in this visit are never re-marked automatically. Dates are the reader's local day, so the
// plan and discipline checks (plan-auto.js, keyed on localToday) agree with this mark.
var AUTO_READ_MS = 30000;
var _autoReadUndone = {};
// key is "bookId.ch"; the stored shape is plan-auto.js's { bookId: { ch: date } }.
function _isChapterRead(key) { var i = key.lastIndexOf('.'); return !!chapterReadDate(key.slice(0, i), key.slice(i + 1)); }
function _setChapterRead(key, on) {
  var i = key.lastIndexOf('.');
  setChapterRead(key.slice(0, i), +key.slice(i + 1), on);
  if (on) _autoMarkPlansSoon();
}
var _plansTimer = null;
function _autoMarkPlansSoon() {
  clearTimeout(_plansTimer);
  _plansTimer = setTimeout(function () {
    autoMarkAll(_resolve('../../data/plans')).catch(function () {});
  }, 400);
}
function _wireChapterMark(btn, key, row, note) {
  var shownAt = Date.now(), timer = null, seen = false, io = null;
  function paint(auto) {
    var on = _isChapterRead(key);
    btn.textContent = on ? '✓ Read' : 'Mark chapter as read ✓';
    btn.classList.toggle('reader-mark-btn--done', on);
    btn.setAttribute('aria-pressed', String(on));
    btn.title = on ? 'Read. Click to mark it unread.' : '';
    note.textContent = on && auto ? 'Marked read: you reached the end of the chapter. Click ✓ Read to undo.' : '';
  }
  function tryAuto() {
    if (!seen || _autoReadUndone[key] || !row.isConnected) return;
    if (_isChapterRead(key)) return;
    var wait = AUTO_READ_MS - (Date.now() - shownAt);
    if (wait > 0) { clearTimeout(timer); timer = setTimeout(tryAuto, wait); return; }
    _setChapterRead(key, true);
    paint(true);
    if (io) io.disconnect();
  }
  btn.addEventListener('click', function () {
    var on = _isChapterRead(key);
    if (on) _autoReadUndone[key] = true;
    _setChapterRead(key, !on);
    paint(false);
  });
  paint(false);
  if ('IntersectionObserver' in window) {
    io = new IntersectionObserver(function (entries) {
      seen = entries.some(function (e) { return e.isIntersecting; });
      if (seen) tryAuto(); else clearTimeout(timer);
    });
    io.observe(row);
  }
}

// ── Stripped mode — no side panel (used when navigating from Reading Progress) ──
var _strippedMode = !!new URLSearchParams(location.search).get('stripped');

// ── Study-view deep link (?study=1) ───────────────────────────────────────
// Set when the reader is opened via the verse modal's "Study this verse" link. After the
// passage finishes rendering, _activateStudyView turns on the inline study modes
// (interlinear, echoes/parallels, commentary), opens the study desk, and scrolls to the
// target verse. Consumed once then cleared so chapter navigation doesn't re-trigger it.
var _pendingStudyVerse;   // number | null when a study deep-link is pending; undefined otherwise

var STRONGS_REFS_URL   = _resolve('../../data/strongs/refs/');
var _strongsBanner     = null;  // persists across doLookup re-renders in strongs mode
var _strongsAllRefs    = null;  // full refs array for pagination
var _strongsPage       = 0;     // current page index (0-based)
var _strongsModeCode   = null;  // active strongs code, used to highlight matching tiles
var _strongsPageRefs   = null;  // current page's verse refs — fed to doLookup invisibly
var STRONGS_PAGE_SIZE  = 100;   // range-refs per page

// ── initReaderPage ────────────────────────────────────────────────────────
export function initReaderPage() {
  initReaderLookup();
  initReaderBrowse();
  initReaderLanguage();
  initReaderKeyboard();

  // Desk panel linking: a link-toggled sibling reader navigated — follow it.
  // _deskFollowing suppresses this reader's own emitDeskNav during the
  // lookup (which runs synchronously up to the URL update) so two linked
  // readers don't ping-pong.
  window.addEventListener('bsw:desk-goto', function (e) {
    var input = document.getElementById('reader-lookup-input');
    if (!input || !window._readerLookupFn || !e.detail || !e.detail.ref) return;
    if (englishRef(input.value.trim()) === e.detail.ref) return;   // already there
    _deskFollowing = true;
    input.value = e.detail.ref;
    try { window._readerLookupFn(); } finally { _deskFollowing = false; }
  });
  if (_strippedMode) {
    var panel = document.getElementById('reader-xref-panel');
    if (panel) panel.hidden = true;
  } else {
    _ensureReaderPanelStructure();
  }

  onVersionChange(function () {
    if (window._readerLookupFn) window._readerLookupFn();
  });
}

// ── Strong's occurrences mode ─────────────────────────────────────────────
// Triggered by ?strongs=H7676 or by typing H123/G456 in the search input.
// Fetches all verse refs for that code, enables interlinear, paginates,
// and highlights the matching tile in each interlinear row.

function _clearStrongsMode() {
  if (_strongsModeCode) {
    _strongsModeCode = null;
    _strongsAllRefs  = null;
    _strongsBanner   = null;
    _strongsPageRefs = null;
    setRiHighlightCode(null);
  }
}

function _strongsBuildBanner(data) {
  var totalPages = Math.ceil(_strongsAllRefs.length / STRONGS_PAGE_SIZE);
  var startRef   = _strongsPage * STRONGS_PAGE_SIZE + 1;
  var endRef     = Math.min(startRef + STRONGS_PAGE_SIZE - 1, _strongsAllRefs.length);

  var banner = document.createElement('div');
  banner.className = 'reader-strongs-banner';
  banner.innerHTML =
    '<div class="reader-strongs-banner__info">' +
      '<span class="reader-strongs-banner__code">' + escHtml(data.code) + '</span>' +
      (data.lemma   ? ' <span class="reader-strongs-banner__lemma">'    + escHtml(data.lemma)   + '</span>' : '') +
      (data.translit? ' <span class="reader-strongs-banner__translit">(' + escHtml(data.translit) + ')</span>' : '') +
      (data.gloss   ? ' — <span class="reader-strongs-banner__gloss">'  + escHtml(data.gloss)   + '</span>' : '') +
      ' <a class="reader-strongs-banner__ws" href="' + escHtml(WORD_URL + '?s=' + encodeURIComponent(data.code)) + '" ' +
        'title="Full lexical dossier for this word">Dossier →</a>' +
      '<button class="reader-strongs-clear-btn" aria-label="Clear Strongs search" title="Clear search">&#x2715;</button>' +
    '</div>' +
    '<div class="reader-strongs-banner__nav">' +
      '<button class="reader-strongs-nav-btn" data-strongs-nav="prev"' + (_strongsPage === 0 ? ' disabled' : '') + '>&#x2039; Prev</button>' +
      '<span class="reader-strongs-banner__count">' +
        startRef + '–' + endRef + ' of ' + _strongsAllRefs.length +
        ' passages (' + data.count + ' occurrences)' +
      '</span>' +
      '<button class="reader-strongs-nav-btn" data-strongs-nav="next"' + (_strongsPage >= totalPages - 1 ? ' disabled' : '') + '>Next &#x203a;</button>' +
    '</div>';

  return banner;
}

function _strongsRenderPage(data, input, doLookup) {
  var pageRefs = _strongsAllRefs.slice(
    _strongsPage * STRONGS_PAGE_SIZE,
    (_strongsPage + 1) * STRONGS_PAGE_SIZE
  );

  _strongsBanner = _strongsBuildBanner(data);

  // Wire nav buttons
  _strongsBanner.querySelectorAll('[data-strongs-nav]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var dir = btn.getAttribute('data-strongs-nav');
      if (dir === 'prev' && _strongsPage > 0) _strongsPage--;
      else if (dir === 'next' && _strongsPage < Math.ceil(_strongsAllRefs.length / STRONGS_PAGE_SIZE) - 1) _strongsPage++;
      else return;
      _strongsRenderPage(data, input, doLookup);
    });
  });

  // Wire clear button
  var clearBtn = _strongsBanner.querySelector('.reader-strongs-clear-btn');
  if (clearBtn) {
    clearBtn.addEventListener('click', function () {
      _clearStrongsMode();
      input.value = '';
      var rEl = document.getElementById('reader-results');
      if (rEl) rEl.innerHTML = '';
      var url = new URL(window.location.href);
      url.searchParams.delete('strongs');
      url.searchParams.delete('ref');
      history.replaceState(null, '', url.toString());
    });
  }

  // Store refs invisibly; input keeps showing the code
  _strongsPageRefs = pageRefs;
  doLookup();
}

function _initStrongsMode(code, input, doLookup, resultsEl) {
  if (!resultsEl) return;
  resultsEl.innerHTML = '<p class="reader-hint">Loading occurrences of ' + escHtml(code) + '…</p>';

  fetch(STRONGS_REFS_URL + code.toLowerCase() + '.json')
    .then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
    .then(function (data) {
      if (!data.refs || !data.refs.length) {
        resultsEl.innerHTML = '<p class="reader-hint">No occurrences found for ' + escHtml(code) + '.</p>';
        return;
      }

      _strongsAllRefs  = data.refs;
      _strongsPage     = 0;
      _strongsModeCode = code;

      // Pin the code in the search box and update URL
      input.value = code;
      var _su = new URL(window.location.href);
      _su.searchParams.set('strongs', code);
      _su.searchParams.delete('ref');
      history.replaceState(null, '', _su.toString());

      setInterlinearEnabled(true);
      setRiHighlightCode(code);
      var ilBtn = document.getElementById('reader-interlinear-btn');
      if (ilBtn) ilBtn.classList.add('reader-interlinear-btn--on');

      _strongsRenderPage(data, input, doLookup);
    })
    .catch(function () {
      resultsEl.innerHTML = '<p class="reader-hint">Could not load occurrences for ' + escHtml(code) + '.</p>';
    });
}

// ── initReaderLookup ──────────────────────────────────────────────────────
var _OTHER_BOOK = { jon: 'john', jud: 'judges', ph: 'philippians' };

export function initReaderLookup() {
  var input    = document.getElementById('reader-lookup-input');
  var btn      = document.getElementById('reader-lookup-btn');
  var statusEl = document.getElementById('reader-lookup-status');
  if (!input) return;

  function setStatus(msg) { if (statusEl) statusEl.textContent = msg; }

  // A short name that fits two books opens the one books.json gives it, and offers the other.
  function offerOtherBook(q, ref) {
    var m  = q.match(/^\s*([A-Za-z]+)\.?\s+(\d+)/);
    var id = m && _OTHER_BOOK[m[1].toLowerCase()];
    var bk = id && metaBooks && metaBooks.find(function (b) { return b.id === id; });
    if (!bk || !statusEl || +m[2] > bk.chapters) return;
    var other = q.trim().replace(/^[A-Za-z]+\.?/, bk.name), link = document.createElement('button');
    link.type = 'button';
    link.className = 'reader-lookup-other';
    link.textContent = other;
    link.addEventListener('click', function () { input.value = other; doLookup(); });
    statusEl.textContent = 'This is ' + ref.bookName + '. Did you mean ';
    statusEl.append(link, '?');
  }

  // INTENT: Single entry point for all in-page navigation. Parses the input,
  //   fetches verses, updates history.replaceState, writes bsw_history, and
  //   re-renders all right-panel tabs. Any navigation that bypasses doLookup
  //   leaves URL state, bsw_history, and the right panel out of sync.
  // CHANGE? If you add a new right-panel section, add it to the panel refresh
  //   sequence inside doLookup (after _loadReaderXrefs / _loadReaderNotes calls).
  // VERIFY: Navigate to Romans 8; URL should update to ?ref=Romans+8, history
  //   dropdown should prepend the entry, and all three panel tabs should refresh.
  function doLookup() {
    var q         = englishRef(input.value.trim());   // book names may be typed in the Bible's language
    var resultsEl = document.getElementById('reader-results');
    if (!q) { if (resultsEl) resultsEl.innerHTML = ''; return; }

    // Strong's code (H123 or G456) → occurrence mode (only when not already in Strongs mode)
    if (!_strongsModeCode && /^[HG]\d+$/i.test(q)) {
      _initStrongsMode(q.toUpperCase(), input, doLookup, resultsEl);
      return;
    }

    // In Strongs mode: use the stashed page refs; the input just shows the code
    var effectiveQ = (_strongsModeCode && _strongsPageRefs) ? _strongsPageRefs.join('; ') : q;

    var refs = parseMultiRef(effectiveQ, null);

    // Bare book name → whole book as a single ref; chapter breaks are injected at render time.
    if (!refs.length) {
      var _bid = normalizeBook(effectiveQ);
      var _bkm = _bid && metaBooks && metaBooks.find(function (b) { return b.id === _bid; });
      if (_bkm) {
        refs.push({ bookId: _bkm.id, bookName: _bkm.name, ch: 1, v: 1,
          endCh: (_bkm.chapters || 1), endV: 9999,
          display: _bkm.name, wholeChapter: true, wholeBook: true });
        input.value = _bkm.name;
        q = _bkm.name;
      }
    }

    // Not a reference / Strong's code / book name → treat as a topical/section search
    // (e.g. "parables", "parable of the sower", "beatitudes"). Aliases jump straight to a
    // passage; everything else lists matching sections (or category suggestions) in the panel.
    if (!refs.length) {
      var navigate = function (refStr) { input.value = refStr; doLookup(); };
      if (resultsEl) resultsEl.innerHTML = '<p class="reader-hint">Searching sections…</p>';
      loadSectionData().then(function () {
        var alias = resolveAlias(q);
        if (alias) { setStatus(''); navigate(alias.join('; ')); return; }
        setStatus('');
        runSectionSearch(q, resultsEl, navigate);
      });
      return;
    }
    setStatus('');
    if (!_strongsModeCode) input.value = localizeRef(q);
    if (!_strongsModeCode && refs.length === 1) offerOtherBook(q, refs[0]);
    var plain = isPlainMode();
    document.body.classList.toggle('bsw-reader-mode', plain);

    // URL is already ?strongs=CODE during Strongs mode; skip the ref update
    if (!_strongsModeCode) {
      var url = new URL(window.location.href);
      url.searchParams.set('ref', q);
      history.replaceState(null, '', url.toString());
      // The tab, bookmark and history name the passage, not only "The Holy Bible" (WCAG 2.4.2).
      document.title = localizeRef(q) + ' — The Holy Bible — Kingdom Bible Study';
      // Desk panel linking: tell the surface where this reader landed, so
      // link-toggled sibling readers can follow. Suppressed while THIS
      // lookup is itself following a goto (loop guard).
      if (!_deskFollowing) emitDeskNav(q);
    }

    // Chapter-0 intercept → book introduction page
    if (refs.length === 1 && refs[0].bookId && refs[0].ch === 0) {
      _renderReaderBookIntro(refs[0].bookId, refs[0].bookName);
      return;
    }

    if (resultsEl) resultsEl.innerHTML = '<p class="reader-hint">Loading…</p>';

    var ver = getVersion();

    window._readerGroups = [];
    // Two small files that change how the text sits on the line: red letters (the ✝ after a verse
    // number) and the connections chips. They load beside the chapter and are applied before it is
    // first drawn; added later, they re-flowed the whole chapter (layout shift 0.5 on desktop).
    // Capped, so a slow or missing file never holds the text back for long.
    var _lineReady = Promise.race([
      Promise.all([
        _loadRedLetterFile(_RED_LETTER_URL),
        _RED_PHRASES[ver] ? _loadRedLetterFile(_RED_PHRASES_URL + ver + '.json') : false,
        isEchoEnabled() ? loadEchoCounts() : null
      ]).catch(function () {}),
      new Promise(function (res) { setTimeout(res, 1500); })
    ]);
    Promise.all(refs.map(function (ref) {
      return resolveVerses(ref, ver).then(function (verses) {
        return { ref: ref, verses: verses };
      }).catch(function () { return { ref: ref, verses: null }; });
    })).then(function (groups) {
      return _lineReady.then(function () { return groups; });
    }).then(function (groups) {
      if (!resultsEl) return;
      resultsEl.innerHTML = '';
      var any = false;

      groups.forEach(function (g, idx) {
        if (!g.verses || !g.verses.length) return;
        any = true;
        window._readerGroups.push(g);

        var groupEl = document.createElement('div');
        groupEl.className = 'reader-result-group';

        // Whole-book view: skip per-chapter nav buttons (chapter breaks act as structure).
        if (g.ref.bookId && !g.ref.wholeBook) groupEl.appendChild(_buildNavButtons(g.ref, 'top'));

        var title = document.createElement('h2');
        title.className   = 'reader-result-group__title';
        title.textContent = g.ref.display;
        groupEl.appendChild(title);

        // Use a <div> container for whole-book so chapter-break <div>s are valid children.
        var textEl = document.createElement(g.ref.wholeBook ? 'div' : 'p');
        textEl.className = 'reader-result-group__text';
        markVersionLang(textEl, ver, g.ref.bookId);
        if (ver === ORIGINAL) groupEl.appendChild(_buildOriginalBar(g));
        if (plain && g.ref.bookId && idx === 0) groupEl.insertBefore(_buildPlainBar(g.ref), groupEl.firstChild);
        var _prevCh = null;
        g.verses.forEach(function (vObj) {
          // Insert a chapter-break divider whenever the chapter number advances.
          if (g.ref.wholeBook && vObj.chapter !== _prevCh && _prevCh !== null) {
            var brk = document.createElement('div');
            brk.className = 'reader-chapter-break';
            brk.innerHTML = '<span class="reader-chapter-break__label">' +
              escHtml(g.ref.bookName + ' ' + vObj.chapter) + '</span>';
            textEl.appendChild(brk);
          }
          _prevCh = vObj.chapter;
          var span = document.createElement('span');
          span.className = 'reader-verse';
          span.setAttribute('data-book', g.ref.bookName);
          span.setAttribute('data-ch',   String(vObj.chapter));
          span.setAttribute('data-v',    String(vObj.verse));
          var sup = document.createElement('sup');
          sup.className   = 'reader-verse__num';
          sup.textContent = String(vObj.verse);
          span.appendChild(sup);
          span.appendChild(document.createTextNode(vObj.text + ' '));
          textEl.appendChild(span);
        });
        groupEl.appendChild(textEl);

        var attrEl = document.createElement('p');
        attrEl.className  = 'reader-result-group__attr';
        attrEl.innerHTML = ATTRIBUTION[ver] || '';
        attrEl.hidden = !!(g.ref.v && !g.ref.endV);
        groupEl.appendChild(attrEl);

        if (g.ref.bookId && !g.ref.wholeBook) groupEl.appendChild(_buildNavButtons(g.ref, 'bottom'));

        // D-D: Mark chapter as read button (whole chapter views only, not single verses)
        // parseRef gives a whole chapter v: 1 with wholeChapter: true, so test that, not !v.
        if (g.ref.bookId && g.ref.ch && !g.ref.wholeBook && (g.ref.wholeChapter || !g.ref.v)) {
          var markRow = document.createElement('div');
          markRow.className = 'reader-mark-row';
          var markKey = g.ref.bookId + '.' + g.ref.ch;
          var markBtn2 = document.createElement('button');
          markBtn2.className = 'reader-mark-btn';
          markBtn2.type = 'button';
          markBtn2.dataset.key = markKey;
          var markNote = document.createElement('p');
          markNote.className = 'reader-mark-note';
          markNote.setAttribute('role', 'status');
          _wireChapterMark(markBtn2, markKey, markRow, markNote);
          markRow.appendChild(markBtn2);
          markRow.appendChild(markNote);
          groupEl.appendChild(markRow);
        }

        resultsEl.appendChild(groupEl);

        if (idx === 0 && g.ref.bookId) {
          window._readerNavState = {
            bookId:   g.ref.bookId,
            bookName: g.ref.bookName,
            ch:       g.ref.ch
          };
          syncBrowseSelects(g.ref.bookId, g.ref.ch);
          // loadBook hits the cache (already fetched by resolveVerses above).
          var _navCh = g.ref.ch, _navBookId = g.ref.bookId;
          loadBook(ver, _navBookId).then(function (chapters) {
            if (chapters) renderReaderSidebar(_navBookId, chapters, _navCh);
          }).catch(function () {});
          // Populate the Notes/Commentary/Cross Refs side panel for this passage.
          if (!_strippedMode) loadReaderPanelContent(g.ref);
        }
      });

      if (!any) {
        resultsEl.innerHTML = '<p class="reader-hint">Verse not found in ' + escHtml(ver) + '.</p>';
        return;
      }

      function _finalizeLookup() {
        applyHighlights(resultsEl);
        applyBookmarks(resultsEl);
        applyRedLetter(resultsEl, ver);
        var _echoChipsFromCounts = !plain && placeEchoCounts(resultsEl);
        if (!plain) reserveRail(resultsEl);
        wireVerseNumberPopup(resultsEl);
        wireVerseTextHighlight(resultsEl);

        if (!plain) {
        if (isCompareEnabled()) injectComparePanel(window._readerGroups, getCompareVersion(), resultsEl);
        if (isParallelsEnabled()) injectParallelPanels(window._readerGroups, resultsEl);
        if (getInterlinearEnabled()) {
          resultsEl.classList.add('reader-il-wait');
          var _ilShow = function () { resultsEl.classList.remove('reader-il-wait'); };
          injectAllInterlinearRows(resultsEl).then(_ilShow, _ilShow);
          setTimeout(_ilShow, 2500);
        }

        // P11: crossref + echo markers pull ~700 KB of apparatus data per book;
        // neither blocks reading, so fetch them after first paint settles.
        var _idle = window.requestIdleCallback || function (fn) { return setTimeout(fn, 350); };
        // 2026-12-22: and only when they are used. The footnote numbers are hidden unless
        // "† Footnotes" is on (the toggle builds them when pressed); the connections chips are
        // drawn from echo-counts.json, and the book's echo file (200 KB gz for John) loads on the
        // first press of a chip. Before, every chapter fetched both for nothing shown.
        _idle(function () {
          if (isXrefNotesEnabled()) injectReaderFootnotes(resultsEl);
          if (!_echoChipsFromCounts) markEchoVerses();
        }, { timeout: 2500 });
        }

        if (_strongsBanner && resultsEl) resultsEl.prepend(_strongsBanner);

        if (!_strongsModeCode) _historyPush(q, ver);
        if (!_strongsModeCode) _recordReadingDay();

        if (!plain) resultsEl.querySelectorAll('.reader-result-group__text').forEach(autoTagTermsWhenReady);

        // Last: Commentary / Cross Refs grids consume the text elements above.
        if (!_strippedMode && !plain) _applyInlineGridModes();

        // ?study=1 deep link: now that the passage is on the page, open the full study view.
        // Cleared first (and undefined means "not pending") so chapter nav doesn't re-fire it.
        if (typeof _pendingStudyVerse !== 'undefined') {
          var _sv = _pendingStudyVerse;
          _pendingStudyVerse = undefined;
          setTimeout(function () { _activateStudyView(_sv); }, 80);
        }
      }

      if (isParaViewEnabled() || plain) {
        applyParagraphFormatting(resultsEl, window._readerGroups).then(_finalizeLookup).catch(_finalizeLookup);
      } else {
        _finalizeLookup();
      }
    }).catch(function (err) {
      if (resultsEl) resultsEl.innerHTML = '<p class="reader-hint">Could not load passage.</p>';
      console.error('[BibleUI] reader error:', err);
    });
  }

  // CHANGE? All in-page navigation calls window._readerLookupFn(); callers:
  //   _navigateChapter (prev/next chapter buttons + keyboard), initCompareToggle (⇅ button),
  //   onVersionChange callback, and initXrefNotesToggle (indirectly via reload).
  //   If doLookup is ever renamed or this assignment is removed, all in-page navigation
  //   silently becomes a no-op with no JS error.
  window._readerLookupFn = doLookup;

  if (btn) btn.addEventListener('click', function () { _clearStrongsMode(); doLookup(); });
  input.addEventListener('keydown', function (e) {
    if (e.key === 'Enter') { e.preventDefault(); _clearStrongsMode(); doLookup(); }
  });
  input.addEventListener('input', function () { setStatus(''); });

  // Pre-fill input from URL and trigger lookup
  var params    = new URLSearchParams(window.location.search);
  var resultsEl = document.getElementById('reader-results');
  var refStr    = params.get('ref') || params.get('q') || '';
  var strongsId = params.get('strongs') || '';
  if (strongsId) {
    _initStrongsMode(strongsId, input, doLookup, resultsEl);
  } else if (refStr) {
    input.value = refStr;
    // ?study=1 (from the verse modal's "Study this verse"): turn on the inline study modes
    // BEFORE the first render so a single pass includes them — interlinear and parallels are
    // localStorage-gated at render time, and commentary auto-activates from its toggle's
    // pressed state. Priming here (before the toggle init* calls run) means their browse-bar
    // buttons are created already in the on/pressed state. The parallels toggle is deliberately
    // NOT clicked (its click handler re-renders the reader, which would race the study desk
    // open below). The study desk open + verse scroll happen post-render via _pendingStudyVerse.
    // NOTE: these toggles persist (sticky) like any manual toggle — subsequent chapters stay
    // in study mode until the user turns them off.
    if (params.get('study') === '1') {
      setPlainMode(false);
      setInterlinearEnabled(true);
      setParallelsEnabled(true);
      try { localStorage.setItem('bsw_reader_comm_mode', '1'); } catch (e) {}
      var _sm = refStr.match(/:(\d+)/);
      _pendingStudyVerse = _sm ? parseInt(_sm[1], 10) : null;
    } else if (params.get('panel') === 'study') {
      _pendingStudyVerse = null;   // only the study panel, beside the chapter (links from My Study)
    }
    doLookup();
  } else {
    var hist = _historyGet();
    var lastRef = hist[0];
    var framed = false;
    try { framed = window.self !== window.top; } catch (e) { framed = true; }
    if (lastRef && framed) {
      // A Bible panel on the Desk opens at the last passage read, not at a link to it (Step 4, 2026-12-19).
      input.value = lastRef;
      doLookup();
    } else if (lastRef && !sessionStorage.getItem('bsw_reader_resume_dismissed') && resultsEl) {
      // RD-C: returning user — show dismissable resume banner
      var banner = document.createElement('div');
      banner.className = 'reader-resume-banner';
      banner.innerHTML =
        'Continue where you left off: ' +
        '<a class="reader-resume-link" href="?ref=' + encodeURIComponent(lastRef) + '">' + escHtml(lastRef) + '</a>' +
        '<button class="reader-resume-dismiss" aria-label="Dismiss">✕</button>';
      resultsEl.appendChild(banner);
      banner.querySelector('.reader-resume-dismiss').addEventListener('click', function () {
        banner.remove();
        sessionStorage.setItem('bsw_reader_resume_dismissed', '1');
      });
    } else if (!lastRef && resultsEl) {
      // RD-H: first-time visitor — show empty state with quick-start chips
      resultsEl.innerHTML =
        '<div class="reader-empty-state">' +
          '<p class="reader-hint">Enter a reference above — <em>John 3:16</em>, <em>Romans 8</em>, <em>Gen 1; John 1:1–14</em></p>' +
          '<div class="reader-quick-starts">' +
            '<a class="reader-qs-chip" href="?ref=John+1">John 1</a>' +
            '<a class="reader-qs-chip" href="?ref=Psalms+23">Psalm 23</a>' +
            '<a class="reader-qs-chip" href="?ref=Romans+8">Romans 8</a>' +
            '<a class="reader-qs-chip" href="?ref=Genesis+1">Genesis 1</a>' +
            '<a class="reader-qs-chip" href="?ref=Isaiah+53">Isaiah 53</a>' +
          '</div>' +
        '</div>';
      reserveRail(resultsEl);
    }
  }
}

// INTENT: Finish the ?study=1 study view once the passage has rendered. The inline modes
//   (interlinear, parallels, commentary) were already primed before doLookup, so here we only
//   open the passage study desk — its Connections + Encyclopedia sections satisfy the
//   "connections" part — and scroll/flash the target verse. Echoes/parallel markers are on by
//   default, so nothing extra is needed for them.
// CHANGE? Opening the desk clicks reader-study-btn (created by initStudyDesk). The desk scopes
//   itself to the loaded chapter. If the button id changes, update it here; a missing button is
//   skipped so a stripped/embedded reader degrades gracefully.
// VERIFY: From a verse modal, click "Study this verse" → reader loads the chapter with
//   interlinear rows, the commentary grid, synoptic parallel panels, and the study desk open,
//   scrolled to the verse with a brief highlight.
function _activateStudyView(targetV) {
  var studyBtn = document.getElementById('reader-study-btn');
  if (studyBtn && studyBtn.getAttribute('aria-pressed') !== 'true') studyBtn.click();
  if (targetV != null) _scrollReaderToVerse(targetV);
}

function _scrollReaderToVerse(v) {
  var el = document.querySelector('#reader-results .reader-verse[data-v="' + v + '"]:not(.reader-compare-cell)');
  if (!el) return;
  el.scrollIntoView({ block: 'center', behavior: 'smooth' });
  el.classList.add('reader-verse--study-flash');
  setTimeout(function () { el.classList.remove('reader-verse--study-flash'); }, 1400);
}

function _buildNavButtons(parsedRef, pos) {
  var nav = document.createElement('div');
  nav.className = 'reader-chapter-nav reader-chapter-nav--' + pos;

  var prevBtn = document.createElement('button');
  prevBtn.className  = 'reader-nav-btn reader-nav-btn--prev';
  prevBtn.innerHTML = '← <span class="reader-nav-btn__label">Previous</span>';
  prevBtn.setAttribute('aria-label', 'Previous chapter');
  prevBtn.addEventListener('click', function () { _navigateChapter(parsedRef, -1); });

  var nextBtn = document.createElement('button');
  nextBtn.className  = 'reader-nav-btn reader-nav-btn--next';
  nextBtn.innerHTML = '<span class="reader-nav-btn__label">Next</span> →';
  nextBtn.setAttribute('aria-label', 'Next chapter');
  nextBtn.addEventListener('click', function () { _navigateChapter(parsedRef, 1); });

  nav.appendChild(prevBtn);
  nav.appendChild(nextBtn);
  return nav;
}

// INTENT: Prev/next chapter navigation must use _readerLookupFn (in-page) rather
//   than window.location.href (full reload). A full reload resets the right panel,
//   loses scroll position, and reverts all toggle states (interlinear, compare, etc.).
//   The ch=0 intro-page branch below is the canonical pattern for in-page nav.
// CHANGE? If the lookup input element ID ('reader-lookup-input') changes, update
//   both this function and the sidebar chapter-button wiring.
// VERIFY: Click next-chapter 3 times; the Network tab should show no full-page
//   navigation — only data fetches. Right panel content should remain visible.
function _navigateChapter(parsedRef, delta) {
  var bookIdx = bookOrder && bookOrder[parsedRef.bookId];
  if (bookIdx === undefined) return;
  var nextCh = parsedRef.ch + delta;

  // ch 1 → prev → intro page
  if (nextCh === 0) {
    var introInput = document.getElementById('reader-lookup-input');
    if (introInput) introInput.value = parsedRef.bookName + ' 0';
    if (window._readerLookupFn) { window.scrollTo(0, 0); window._readerLookupFn(); return; }
  }

  loadBook(getVersion(), parsedRef.bookId).then(function (chapters) {
    var maxCh = chapters ? Object.keys(chapters).map(Number).reduce(function (a, b) { return a > b ? a : b; }, 0) : 999;
    var inp = document.getElementById('reader-lookup-input');
    var newRef;
    if (nextCh >= 1 && nextCh <= maxCh) {
      newRef = parsedRef.bookName + ' ' + nextCh;
    } else if (nextCh < 1 && bookIdx > 0) {
      var prevBook = metaBooks && metaBooks[bookIdx - 1];
      if (prevBook) newRef = prevBook.name + ' 1';
    } else if (nextCh > maxCh) {
      var nextBook = metaBooks && metaBooks[bookIdx + 1];
      if (nextBook) newRef = nextBook.name + ' 1';
    }
    if (newRef && inp) {
      inp.value = newRef;
      window.scrollTo(0, 0);
      if (window._readerLookupFn) window._readerLookupFn();
    }
  }).catch(function () {});
}

// The line above a passage in the original languages: how many marks to show, and which verses are Aramaic.
function _buildOriginalBar(g) {
  var bar = document.createElement('div'), ot = bookOrder[g.ref.bookId] < 39;
  bar.className = 'reader-original-bar';
  bar.innerHTML = '<label>' + (ot ? 'Vowels and marks' : 'Accents') + ' <select>' +
    (ot ? '<option value="all">All marks</option><option value="vowels">Vowels</option><option value="none">Letters only</option>'
        : '<option value="vowels">Shown</option><option value="none">Hidden</option>') + '</select></label>' +
    '<span class="reader-original-bar__note"></span><span class="reader-original-bar__hint">Tap a word for its meaning</span>';
  var sel = bar.querySelector('select');
  sel.value = !ot && originalMarks() === 'all' ? 'vowels' : originalMarks();
  sel.addEventListener('change', function () { setOriginalMarks(sel.value); if (window._readerLookupFn) window._readerLookupFn(); });
  loadBook(ORIGINAL, g.ref.bookId).then(function (chapters) {
    var last = g.verses[g.verses.length - 1].chapter, parts = [];
    for (var c = g.verses[0].chapter; c <= last; c++) {
      if (chapters.aramaic[c]) parts.push(c + ':' + chapters.aramaic[c]);
    }
    if (parts.length) bar.querySelector('.reader-original-bar__note').textContent = 'Aramaic: ' + parts.join('; ');
  }).catch(function () {});
  return bar;
}

// ── initReaderBrowse ──────────────────────────────────────────────────────
export function initReaderBrowse() {
  var bookSel = document.getElementById('reader-book-select');
  var chSel   = document.getElementById('reader-ch-select');
  var verSel  = document.getElementById('reader-ver-select');
  if (!bookSel || !chSel || !metaBooks) return;

  // On a phone everything but the passage and the version waits behind "Tools".
  var toolsBtn = document.getElementById('reader-tools-btn');
  function openTools(on) {
    if (!toolsBtn) return;
    toolsBtn.setAttribute('aria-expanded', on ? 'true' : 'false');
    toolsBtn.closest('.reader-controls').classList.toggle('reader-controls--open', on);
  }
  if (toolsBtn) toolsBtn.addEventListener('click', function () { openTools(toolsBtn.getAttribute('aria-expanded') !== 'true'); });

  // ── Translation picker ─────────────────────────────────────────────────────
  if (verSel && metaVersions) {
    var curVer = getVersion();
    var verId  = document.getElementById('reader-ver-id');   // the short name a phone shows
    if (verId) verId.textContent = curVer;
    var tierLabels = { 1: 'Common', 2: 'Literal', 3: 'Other', 4: 'Original languages' };
    var groups = {};
    metaVersions.forEach(function (v) {
      if (v.group === 'apocrypha') return;  // apocrypha-only versions live in the separate reader
      if (v.stub) return;                   // no data files yet
      if (v.lang) return;                   // in the "Other languages…" panel
      var t = v.tier || 3;
      if (!groups[t]) groups[t] = [];
      groups[t].push(v);
    });
    Object.keys(groups).sort().forEach(function (t) {
      var grp = document.createElement('optgroup');
      grp.label = tierLabels[t] || 'Other';
      groups[t].forEach(function (v) {
        var opt = document.createElement('option');
        opt.value       = v.id;
        opt.textContent = v.id + ' — ' + v.name;
        if (v.id === curVer) opt.selected = true;
        grp.appendChild(opt);
      });
      verSel.appendChild(grp);
    });
    addOtherLanguages(verSel, metaVersions, curVer);

    verSel.addEventListener('change', function () {
      setVersion(verSel.value);
      // onVersionChange callback in initReaderPage re-renders automatically
    });

    // Keep in sync if version changes from the global sidebar picker
    onVersionChange(function (newId) {
      showVersion(verSel, metaVersions, newId);
      if (verId) verId.textContent = newId;
    });
  }

  // Bible books optgroup
  var bibleGroup = document.createElement('optgroup');
  bibleGroup.label = 'Bible';
  metaBooks.forEach(function (b) {
    var opt = document.createElement('option');
    opt.value       = b.id;
    opt.textContent = b.name;
    bibleGroup.appendChild(opt);
  });
  bookSel.appendChild(bibleGroup);
  // (Library docs are browsed at /library/ and read at /library/read/ — they are
  // intentionally NOT listed in this Scripture book picker.)

  bookSel.addEventListener('change', function () {
    var val = bookSel.value;

    var bk = metaBooks.find(function (b) { return b.id === val; });
    if (!bk) {
      chSel.innerHTML = '<option value="">Ch…</option>';
      chSel.disabled  = true;
      chSel._bookId   = null;
      return;
    }
    chSel._bookId   = bk.id;
    chSel.innerHTML = '<option value="">Ch…</option>';
    var introOpt = document.createElement('option');
    introOpt.value = '0'; introOpt.textContent = 'Intro';
    chSel.appendChild(introOpt);
    for (var i = 1; i <= (bk.chapters || 150); i++) {
      var opt = document.createElement('option');
      opt.value = String(i); opt.textContent = i;
      chSel.appendChild(opt);
    }
    chSel.disabled = false;
  });

  chSel.addEventListener('change', function () {
    if (!bookSel.value || !chSel.value) return;
    var val = bookSel.value;
    var lookupInput = document.getElementById('reader-lookup-input');

    var bk = metaBooks.find(function (b) { return b.id === val; });
    if (!bk) return;
    var ref = bk.name + ' ' + chSel.value;
    if (lookupInput) lookupInput.value = ref;
    openTools(false);
    if (window._readerLookupFn) window._readerLookupFn();
  });
}

export function syncBrowseSelects(bookId, ch) {
  var bookSel    = document.getElementById('reader-book-select');
  var chapterSel = document.getElementById('reader-ch-select');
  if (bookSel && bookSel.value !== bookId) bookSel.value = bookId;
  if (bookSel && chapterSel && chapterSel._bookId !== bookId) bookSel.dispatchEvent(new Event('change'));  // fills the chapter list
  if (chapterSel) chapterSel.value = String(ch);
}

// ── initReaderKeyboard ────────────────────────────────────────────────────
export function initReaderKeyboard() {
  document.addEventListener('keydown', function (e) {
    var tag = document.activeElement && document.activeElement.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;

    var state = window._readerNavState;
    if (!state) return;

    var parsedRef = {
      bookId:   state.bookId,
      bookName: state.bookName,
      ch:       state.ch,
      v:        1, endCh: state.ch, endV: 9999, display: state.bookName + ' ' + state.ch
    };

    if (e.key === 'ArrowRight' || e.key === 'j') {
      e.preventDefault();
      _navigateChapter(parsedRef, 1);
    } else if (e.key === 'ArrowLeft' || e.key === 'k') {
      e.preventDefault();
      _navigateChapter(parsedRef, -1);
    }
  });
}

// ── injectReaderFootnotes ─────────────────────────────────────────────────
export function injectReaderFootnotes(resultsEl) {
  if (!resultsEl) return;
  resultsEl.querySelectorAll('.reader-verse[data-book][data-ch][data-v]').forEach(function (verseEl) {
    if (verseEl.querySelector('.reader-xref-note')) return;   // already there (the toggle, then a re-render)
    var bookName = verseEl.getAttribute('data-book');
    var ch       = parseInt(verseEl.getAttribute('data-ch'), 10);
    var v        = parseInt(verseEl.getAttribute('data-v'), 10);
    var bk = metaBooks && metaBooks.find(function (b) { return b.name === bookName || b.id === bookName; });
    if (!bk) return;

    loadChapters('crossrefs', bk.id, [ch]).then(function (data) {
      if (!data) return;
      var chData = data[String(ch)];
      if (!chData) return;
      var rawRefs = chData[String(v)];
      if (!rawRefs || !rawRefs.length) return;
      var entries = rawRefs.map(parseCrossRefEntry);
      entries.sort(function (a, b) { return b.votes - a.votes; });
      entries = entries.slice(0, 5);
      entries.sort(_compareCanonical);
      entries.forEach(function (entry, i) {
        var p = parseRef(entry.ref);
        if (!p) return;
        var sup = document.createElement('sup');
        sup.className = 'reader-xref-note';
        sup.setAttribute('data-ref', entry.ref);
        sup.setAttribute('tabindex', '0');
        sup.setAttribute('role', 'button');
        sup.textContent = String(i + 1);
        wireRefEl(sup, p);
        verseEl.appendChild(sup);
      });
    }).catch(function () {});
  });
}

// ── wireVerseNumberPopup ──────────────────────────────────────────────────
var _activeVerseEl = null;

export function wireVerseNumberPopup(resultsEl) {
  if (!resultsEl) return;
  resultsEl.querySelectorAll('.reader-verse__num').forEach(function (numEl) {
    if (numEl._versePopupWired) return;
    numEl._versePopupWired = true;
    numEl.addEventListener('click', function (e) {
      e.preventDefault();
      // Standard verse span or compare grid cell
      var verseEl  = numEl.closest('.reader-verse') || numEl.closest('.reader-compare-cell');
      if (!verseEl) return;
      // RD-E: highlight active verse
      if (_activeVerseEl) _activeVerseEl.classList.remove('reader-verse--active');
      verseEl.classList.add('reader-verse--active');
      _activeVerseEl = verseEl;
      // Remove highlight when modal closes
      var bd = document.querySelector('.bsw-modal-backdrop');
      if (bd && !bd._readerVerseObserver) {
        bd._readerVerseObserver = new MutationObserver(function () {
          if (bd.classList.contains('bsw-modal-backdrop--hidden') && _activeVerseEl) {
            _activeVerseEl.classList.remove('reader-verse--active');
            _activeVerseEl = null;
          }
        });
        bd._readerVerseObserver.observe(bd, { attributes: true, attributeFilter: ['class'] });
      }
      var bookName, ch, v;
      if (verseEl.classList.contains('reader-compare-cell')) {
        bookName = verseEl.getAttribute('data-book');
        var parts = (verseEl.getAttribute('data-verse') || '').split(':');
        ch = parts[0];
        v  = parts[1];
      } else {
        bookName = verseEl.getAttribute('data-book');
        ch       = verseEl.getAttribute('data-ch');
        v        = verseEl.getAttribute('data-v');
      }
      if (!bookName || !ch || !v) return;
      var ref = bookName + ' ' + ch + ':' + v;
      var parsed = parseRef(ref);
      if (parsed) {
        import('./modal.js').then(function (m) { m.openModal(parsed); });
      }
    });
    numEl.style.cursor = 'pointer';
  });
}

// ── Quick verse highlight picker ──────────────────────────────────────────
// Solid swatch colours for the picker buttons (opaque, easy to distinguish).
var _HL_SWATCHES = {
  yellow: '#f5d000', orange: '#f07820', pink:     '#d84080',
  red:    '#cc3030', purple: '#8030b8', lavender: '#9080cc',
  green:  '#30a850', teal:   '#20a898', blue:     '#2878e0', mint: '#38c8b0'
};
var _hlPicker        = null;
var _hlPickerVerseEl = null;
var _hlPickerRef     = null;

function _getHlPicker() {
  if (_hlPicker) return _hlPicker;
  _hlPicker = document.createElement('div');
  _hlPicker.className = 'reader-hl-picker';
  _hlPicker.setAttribute('role', 'toolbar');
  _hlPicker.setAttribute('aria-label', 'Highlight colour');
  _hlPicker.hidden = true;

  _HL_COLORS.forEach(function (color) {
    var btn = document.createElement('button');
    btn.className = 'reader-hl-swatch';
    btn.type = 'button';
    btn.setAttribute('data-hl-color', color);
    btn.title = color.charAt(0).toUpperCase() + color.slice(1);
    btn.style.background = _HL_SWATCHES[color] || color;
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      if (_hlPickerRef && _hlPickerVerseEl) {
        var newHl = toggleHighlight(_hlPickerRef, color);
        _applyHlToVerseEl(_hlPickerVerseEl, newHl);
      }
      _hideHlPicker();
    });
    _hlPicker.appendChild(btn);
  });

  var clearBtn = document.createElement('button');
  clearBtn.className = 'reader-hl-swatch reader-hl-swatch--clear';
  clearBtn.type = 'button';
  clearBtn.title = 'Remove highlight';
  clearBtn.textContent = '×';
  clearBtn.addEventListener('click', function (e) {
    e.stopPropagation();
    if (_hlPickerRef && _hlPickerVerseEl) {
      var n = getNote(_hlPickerRef) || {};
      n.highlight = false;
      saveNote(_hlPickerRef, n);
      _applyHlToVerseEl(_hlPickerVerseEl, false);
    }
    _hideHlPicker();
  });
  _hlPicker.appendChild(clearBtn);

  document.body.appendChild(_hlPicker);

  document.addEventListener('click', function (e) {
    if (_hlPicker && !_hlPicker.hidden && !_hlPicker.contains(e.target)) _hideHlPicker();
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && _hlPicker && !_hlPicker.hidden) _hideHlPicker();
  });

  return _hlPicker;
}

function _showHlPicker(verseEl, ref, clientX, clientY) {
  var picker = _getHlPicker();
  _hlPickerVerseEl = verseEl;
  _hlPickerRef     = ref;

  var note = getNote(ref);
  var activeColor = note && note.highlight;
  picker.querySelectorAll('[data-hl-color]').forEach(function (btn) {
    btn.classList.toggle('reader-hl-swatch--active', btn.getAttribute('data-hl-color') === activeColor);
  });

  picker.hidden = false;
  // Position: show below click, clamp to viewport
  var pw = picker.offsetWidth  || 280;
  var ph = picker.offsetHeight || 36;
  var vw = window.innerWidth,  vh = window.innerHeight;
  var px = Math.max(4, Math.min(clientX - pw / 2, vw - pw - 4));
  var py = clientY + 12;
  if (py + ph > vh) py = clientY - ph - 8;
  picker.style.left = px + 'px';
  picker.style.top  = py + 'px';
}

function _hideHlPicker() {
  if (_hlPicker) _hlPicker.hidden = true;
  _hlPickerVerseEl = null;
  _hlPickerRef     = null;
}

function _applyHlToVerseEl(verseEl, hl) {
  verseEl.className = verseEl.className.replace(/\breader-verse--hl-\S+/g, '').trim();
  if (hl && hl !== false) verseEl.classList.add('reader-verse--hl-' + hl);
}

export function wireVerseTextHighlight(resultsEl) {
  if (!resultsEl) return;
  resultsEl.querySelectorAll('.reader-verse').forEach(function (verseEl) {
    if (verseEl._hlWired) return;
    verseEl._hlWired = true;
    verseEl.addEventListener('click', function (e) {
      if (e.target.closest('.reader-verse__num') ||
          e.target.closest('a') ||
          e.target.closest('[role="button"]')) return;
      var bookName = verseEl.getAttribute('data-book');
      var ch       = verseEl.getAttribute('data-ch');
      var v        = verseEl.getAttribute('data-v');
      if (!bookName || !ch || !v) return;
      e.stopPropagation();
      _showHlPicker(verseEl, bookName + ' ' + ch + ':' + v, e.clientX, e.clientY);
    });
  });
}

// ── Reader side panel (Notes only) ────────────────────────────────────────
var _readerPanelParsed = null;

export function _ensureReaderPanelStructure() {
  var panel = document.getElementById('reader-xref-panel');
  if (!panel) return null;
  if (panel.querySelector('#reader-panel-notes')) return panel;
  panel.innerHTML = '<div class="reader-panel-body" id="reader-panel-notes"></div>';
  return panel;
}

// ── Panel content loading ─────────────────────────────────────────────────

export function loadReaderPanelContent(parsed) {
  _readerPanelParsed = parsed;
  // Inline grid modes are re-activated by _applyInlineGridModes at the end of
  // _finalizeLookup, not here: this runs from inside the render loop, when only
  // the first result group is on the page.
  var notesEl = document.getElementById('reader-panel-notes');
  if (notesEl) _loadReaderNotes(parsed, notesEl);
}

// Re-activate the inline grid modes after a render. Called once every passage is
// on the page and the compare/parallels/interlinear/paragraph passes have run
// against the flowing text — the grids replace .reader-result-group__text, so
// building them earlier both hides that text from those passes and leaves every
// group after the first without a grid.
function _applyInlineGridModes() {
  var commBtn     = document.getElementById('reader-comm-toggle');
  var xrefModeBtn = document.getElementById('reader-xref-mode-toggle');
  if (commBtn     && commBtn.getAttribute('aria-pressed')     === 'true') { _activateCommMode(); }
  if (xrefModeBtn && xrefModeBtn.getAttribute('aria-pressed') === 'true') { _activateXrefMode(); }
}

// ── Notes panel visibility toggle ─────────────────────────────────────────
var _NOTES_PANEL_KEY = 'bsw_reader_notes_panel';

export function initNotesPanelToggle() {
  var browseBar = document.querySelector('.reader-browse-bar');
  if (!browseBar || document.getElementById('reader-notes-panel-btn')) return;

  // Closed until the reader opens it, except on a wide screen, where the reading column leaves room for
  // it beside the text (UX review mockup D); the reader's own choice, once made, holds either way.
  var stored = localStorage.getItem(_NOTES_PANEL_KEY);
  var on = stored === '1' || (stored === null && window.matchMedia('(min-width: 1280px)').matches);
  var layout = document.querySelector('.reader-layout');
  if (layout) layout.classList.toggle('reader-layout--notes-open', on);

  var btn = document.createElement('button');
  btn.id        = 'reader-notes-panel-btn';
  btn.className = 'reader-comm-toggle';
  btn.type      = 'button';
  btn.textContent = 'Notes';
  btn.setAttribute('aria-pressed', on ? 'true' : 'false');

  var hint = browseBar.querySelector('.reader-browse-hint');
  browseBar.insertBefore(btn, hint || null);

  btn.addEventListener('click', function () {
    on = !on;
    try { localStorage.setItem(_NOTES_PANEL_KEY, on ? '1' : '0'); } catch (e) {}
    if (layout) layout.classList.toggle('reader-layout--notes-open', on);
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    // On a phone the panel sits below the text, so go to it.
    var panel = document.getElementById('reader-xref-panel');
    if (on && panel && panel.offsetTop > window.innerHeight) panel.scrollIntoView({ block: 'start' });
  });
}

function _loadReaderBookmarks(container) {
  var KEY = 'bsw_bookmarks';
  var bms;
  try { bms = JSON.parse(localStorage.getItem(KEY) || '[]'); } catch (e) { bms = []; }

  if (!bms.length) {
    container.innerHTML =
      '<p class="reader-hint" style="padding:.75rem">No bookmarks yet. Click a verse number and choose "Bookmark" to save a reference.</p>';
  } else {
    var ul = document.createElement('ul');
    ul.className = 'reader-bookmark-list';
    bms.forEach(function (ref) {
      var li  = document.createElement('li');
      li.className = 'reader-bookmark-item';
      var star = document.createElement('span');
      star.className = 'reader-bookmark-star';
      star.textContent = '★';
      var a = document.createElement('a');
      a.className = 'reader-bookmark-ref';
      a.href = '#';
      a.textContent = ref;
      a.addEventListener('click', function (e) {
        e.preventDefault();
        var input = document.getElementById('reader-lookup-input');
        if (input) input.value = ref;
        if (window._readerLookupFn) window._readerLookupFn();
      });
      li.appendChild(star);
      li.appendChild(a);
      ul.appendChild(li);
    });
    container.innerHTML = '';
    container.appendChild(ul);
  }
  // INTENT: BOOKMARKS_URL is exported from core.js but never surfaced in any UI — this is its
  //   intended hook. Without this link the standalone bookmarks page is unreachable from the UI.
  // CHANGE? If BOOKMARKS_URL path changes in core.js the link href updates automatically.
  // VERIFY: Open reader → Bookmarks tab. "View all bookmarks ↗" link should appear at the bottom.
  //   Clicking it navigates to bookmarks/index.html with the full bookmark list.
  var viewAll = document.createElement('a');
  viewAll.className = 'reader-bm-viewall';
  viewAll.href = BOOKMARKS_URL;
  viewAll.textContent = 'View all bookmarks ↗';
  container.appendChild(viewAll);
}

function _loadReaderNotes(parsed, container) {
  var notes = getNotesForChapter(parsed.bookId, parsed.ch);
  var notesBtn = document.getElementById('reader-notes-panel-btn');
  if (notesBtn) notesBtn.textContent = notes.length ? 'Notes (' + notes.length + ')' : 'Notes';
  var bk    = metaBooks && metaBooks.find(function (b) { return b.id === parsed.bookId; });
  var chLabel = (bk ? bk.name : parsed.bookId) + ' ' + parsed.ch;

  var html = '';
  if (notes.length) {
    html += '<div class="reader-notes-group">';
    html += '<div class="reader-notes-group__heading">' + escHtml(chLabel) + '</div>';
    notes.forEach(function (note) {
      html += '<div class="reader-notes-item" data-note-id="' + escHtml(note.id) + '">' +
        '<div class="reader-notes-item__text">' + escHtml(note.text) + '</div>' +
        '<div class="reader-notes-item__meta">' + escHtml(note.display) + ' · ' + _noteRelTime(note.created) +
          ' <button class="bsw-note-action-btn bsw-note-action-btn--del" style="margin-left:.3rem" data-del-id="' + escHtml(note.id) + '">Delete</button>' +
        '</div>' +
      '</div>';
    });
    html += '</div>';
  } else {
    html = '<p class="reader-hint">No notes for ' + escHtml(chLabel) + '.</p>';
  }
  // Compose form
  html += '<div class="reader-panel-compose">' +
    '<textarea class="bsw-note-textarea" placeholder="Add a chapter note for ' + escHtml(chLabel) + ' (click a verse number to note a specific verse)…" rows="3"></textarea>' +
    '<p class="reader-hint" style="font-size:var(--type-min);margin:.15rem 0 .3rem;">Verse-specific notes: click the verse number ↑</p>' +
    '<div style="margin-top:0.3rem;display:flex;gap:.4rem;justify-content:flex-end;">' +
      '<button class="bsw-note-action-btn reader-panel-note-save">Save</button>' +
    '</div>' +
  '</div>';
  container.innerHTML = html;

  // Wire delete buttons
  container.querySelectorAll('[data-del-id]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      deleteNoteV2(btn.getAttribute('data-del-id'));
      _loadReaderNotes(parsed, container);
    });
  });

  // Wire save button
  var ta      = container.querySelector('.bsw-note-textarea');
  var saveBtn = container.querySelector('.reader-panel-note-save');
  if (ta && saveBtn) {
    saveBtn.addEventListener('click', function () {
      var text = ta.value.trim();
      if (!text) return;
      createNoteV2(parsed, text);
      ta.value = '';
      _loadReaderNotes(parsed, container);
    });
  }

  // INTENT: NOTES_URL was exported from core.js but unused — mirrors the BOOKMARKS_URL "View all"
  //   link pattern in _loadReaderBookmarks so notes are equally discoverable from the reader panel.
  // CHANGE? If NOTES_URL path changes in core.js the link href updates automatically.
  // VERIFY: Open reader → Notes tab. "View all notes ↗" link appears below the compose form.
  var viewAll = document.createElement('a');
  viewAll.className  = 'reader-bm-viewall';
  viewAll.href       = NOTES_URL;
  viewAll.textContent = 'View all notes ↗';
  container.appendChild(viewAll);
}

function _loadReaderCommentary(parsed, container) {
  container._commLoaded = true;
  var src = getCommentarySource();

  var opts = COMMENTARY_SOURCES.map(function (s) {
    return '<option value="' + escHtml(s.id) + '"' + (s.id === src ? ' selected' : '') + '>' + escHtml(s.label) + '</option>';
  }).join('');

  container.innerHTML =
    '<div class="reader-panel-comm-picker">' +
      '<select class="reader-panel-comm-select">' + opts + '</select>' +
    '</div>' +
    '<div class="reader-panel-comm-body"><p class="reader-hint">Loading commentary…</p></div>';

  // The Biblical Illustrator is an anthology, not a source in the list: it has its own button.
  container.querySelector('.reader-panel-comm-picker').appendChild(
    illustratorButton(function () { return parsed; }));

  var sel    = container.querySelector('.reader-panel-comm-select');
  var bodyEl = container.querySelector('.reader-panel-comm-body');

  function _extractPanelHtml(data, startV, endV, sectionKeys) {
    var chData = data && data[String(parsed.ch)];
    if (!chData) return null;
    var foundV = null;
    for (var vi = startV; vi >= 1; vi--) {
      if (chData[String(vi)]) { foundV = vi; break; }
    }
    if (foundV === null) return null;
    // Label a section that covers more than the verse asked for, so a pericope
    // reads as "commentary on vv.12–17" rather than looking like a note on v.12
    // that has turned up under v.15 for no stated reason.
    function _section(key) {
      var span = commSpan(chData, key, null);
      var note = span.end > span.start
        ? '<p class="reader-comm-span-note">▸ commentary on vv.' + span.start + '–' + span.end + '</p>'
        : '';
      return '<div class="reader-panel-comm-section">' + note + chData[String(key)] + '</div>';
    }
    var html = _section(foundV);
    sectionKeys.forEach(function (v) {
      if (v > startV && v <= endV && chData[String(v)]) html += _section(v);
    });
    return html;
  }

  function loadSrc(source) {
    bodyEl.innerHTML = '<p class="reader-hint">Loading commentary…</p>';
    var startV = parsed.v || 1;
    var endV   = parsed.wholeChapter ? 9999 : (parsed.endV || startV);

    if (source === 'mkt') {
      loadMktAll(parsed.bookId, parsed.ch).then(function (datasets) {
        var htmls = datasets.map(function (data) {
          if (!data) return null;
          var chData = data[String(parsed.ch)];
          if (!chData) return null;
          var sectionKeys = Object.keys(chData).map(Number).sort(function (a, b) { return a - b; });
          return _extractPanelHtml(data, startV, endV, sectionKeys);
        });
        var src2 = COMMENTARY_SOURCES.find(function (s) { return s.id === 'mkt'; });
        var attrHtml = '<p class="reader-hint" style="margin-top:1rem;font-style:italic">' + escHtml((src2 && src2.attr) || '') + '</p>';
        bodyEl.innerHTML = decorateMkt(htmls) + attrHtml;
        wireRefLinks(bodyEl);
      }).catch(function () {
        bodyEl.innerHTML = '<p class="reader-hint">Could not load commentary.</p>';
      });
      return;
    }

    loadCommentary(parsed.bookId, source, parsed.ch).then(function (data) {
      if (!data) { bodyEl.innerHTML = '<p class="reader-hint">No commentary available.</p>'; return; }
      var chData = data[String(parsed.ch)];
      if (!chData) { bodyEl.innerHTML = '<p class="reader-hint">No commentary for this chapter.</p>'; return; }
      var sectionKeys = Object.keys(chData).map(Number).sort(function (a, b) { return a - b; });
      var html = _extractPanelHtml(data, startV, endV, sectionKeys);
      if (!html) { bodyEl.innerHTML = '<p class="reader-hint">No commentary found for this passage.</p>'; return; }
      if (source === 'cow') html = decorateCatena(html); // collapsible voices + Father badges
      var src2 = COMMENTARY_SOURCES.find(function (s) { return s.id === source; });
      html += '<p class="reader-hint" style="margin-top:1rem;font-style:italic">' + escHtml((src2 && src2.attr) || '') + '</p>';
      bodyEl.innerHTML = html;
      if (source === 'cow' || source === 'fathers') buildCatenaFilter(bodyEl);
      if (source === 'cow') addCatenaStart(bodyEl, parsed.bookId, parsed.ch, startV, endV);
      wireRefLinks(bodyEl);
    }).catch(function () {
      bodyEl.innerHTML = '<p class="reader-hint">Could not load commentary.</p>';
    });
  }

  sel.addEventListener('change', function () {
    setCommentarySource(sel.value);
    loadSrc(sel.value);
  });
  loadSrc(src);
}

var _BOOK_ABBR = {
  'Song of Solomon':'Song','Song of Songs':'Song',
  '1 Thessalonians':'1 Thess','2 Thessalonians':'2 Thess',
  '1 Corinthians':'1 Cor','2 Corinthians':'2 Cor',
  '1 Chronicles':'1 Chr','2 Chronicles':'2 Chr',
  '1 Samuel':'1 Sam','2 Samuel':'2 Sam',
  '1 Timothy':'1 Tim','2 Timothy':'2 Tim',
  '1 Kings':'1 Kgs','2 Kings':'2 Kgs',
  'Deuteronomy':'Deut','Ecclesiastes':'Eccl',
  'Lamentations':'Lam','Habakkuk':'Hab',
  'Zechariah':'Zech','Zephaniah':'Zeph',
  'Revelation':'Rev','Philippians':'Phil',
  'Colossians':'Col','Galatians':'Gal',
  'Ephesians':'Eph','Proverbs':'Prov',
  'Nehemiah':'Neh','Jeremiah':'Jer',
  'Obadiah':'Obad','Philemon':'Phlm',
  'Matthew':'Matt','Ezekiel':'Ezek',
  'Genesis':'Gen','Exodus':'Exod',
  'Leviticus':'Lev','Numbers':'Num',
  'Psalms':'Ps','Psalm':'Ps',
  'Isaiah':'Isa','Hebrews':'Heb',
  'Romans':'Rom','Daniel':'Dan',
  'Joshua':'Josh','Judges':'Judg',
  'Esther':'Esth','Haggai':'Hag',
  'Micah':'Mic','Nahum':'Nah',
  '1 Peter':'1 Pet','2 Peter':'2 Pet',
  '1 John':'1 Jn','2 John':'2 Jn','3 John':'3 Jn',
  'Hosea':'Hos','Jonah':'Jon','Malachi':'Mal',
  'Ezra':'Ezra','Titus':'Tit','James':'Jas',
  'Jude':'Jude','Acts':'Acts','Mark':'Mark',
  'Luke':'Luke','John':'John','Joel':'Joel',
  'Amos':'Amos','Ruth':'Ruth','Job':'Job'
};
// Keys sorted longest-first so partial matches (e.g. "John" vs "1 John") don't fire early.
var _BOOK_ABBR_KEYS = Object.keys(_BOOK_ABBR).sort(function (a, b) { return b.length - a.length; });

function _abbrevRef(ref) {
  for (var i = 0; i < _BOOK_ABBR_KEYS.length; i++) {
    var k = _BOOK_ABBR_KEYS[i];
    if (ref === k || ref.slice(0, k.length + 1) === k + ' ') {
      return _BOOK_ABBR[k] + ref.slice(k.length);
    }
  }
  return ref;
}

// INTENT (Step 10): a verse's five strongest cross-references come first, each with the
//   words the two passages share; the rest wait behind "+N more". Hovering any link shows its text.
// VERIFY: Ruth 1 → Cross References → v.1 lists Gen 12:10 "· famine, reside" first, then "+17 more".
function _xrefRefsHtml(rawRefs) {
  var ranked = rawRefs.map(parseCrossRefEntry)
    .sort(function (a, b) { return b.votes - a.votes; });
  var top = ranked.slice(0, 5), rest = ranked.slice(5).sort(_compareCanonical);
  var link = function (e) {
    return '<span class="reader-xref-group__link" data-ref="' + escHtml(e.ref) +
      '" role="button" tabindex="0">' + escHtml(_abbrevRef(e.ref)) + '</span>';
  };
  var topHtml = top.map(function (e) {
    return '<span class="reader-xref-top">' + link(e) +
      (e.why ? '<span class="reader-xref-why" title="Words both passages share"> · ' + escHtml(e.why) + '</span>' : '') +
      '</span>';
  }).join('');
  var restHtml = rest.length
    ? '<details class="reader-xref-more"><summary>+' + rest.length + ' more</summary>' +
      rest.map(link).join('<span class="reader-xref-sep">, </span>') + '</details>'
    : '';
  return topHtml + restHtml;
}

function _buildXrefHtml(xdata, parsed) {
  var html = '';
  // Cap to one chapter for whole-chapter views; allow up to 2 for verse ranges
  var maxCh = parsed.wholeChapter
    ? parsed.ch
    : Math.min(parsed.endCh || parsed.ch, parsed.ch + 1);
  for (var c = parsed.ch; c <= maxCh; c++) {
    var chData = xdata[String(c)];
    if (!chData) continue;
    var startV = (c === parsed.ch) ? (parsed.v || 1) : 1;
    var stopV  = (c === (parsed.endCh || c))
      ? (parsed.wholeChapter ? 9999 : (parsed.endV || parsed.v || 9999))
      : 9999;
    Object.keys(chData).map(Number)
      .filter(function (n) { return n >= startV && n <= stopV; })
      .sort(function (a, b) { return a - b; })
      .forEach(function (vNum) {
        var rawRefs = chData[String(vNum)];
        if (!rawRefs || !rawRefs.length) return;
        html += '<div class="reader-xref-row">' +
          '<span class="reader-xref-row__label">v.' + vNum + '</span>' +
          '<span class="reader-xref-row__refs">' + _xrefRefsHtml(rawRefs) + '</span>' +
          '</div>';
      });
  }
  return html;
}

function _loadReaderXrefs(parsed, container) {
  container._xrefsLoaded = true;
  container.innerHTML = '<p class="reader-hint">Loading cross-references…</p>';

  // For multi-passage lookups, show refs for only the first passage and offer chips
  // to switch. The groups array holds all loaded passages.
  var groups   = window._readerGroups || [];
  var multiPassage = groups.length > 1;

  // _buildXrefHtml reads this chapter and, for a range, the next one.
  loadChapters('crossrefs', parsed.bookId, chapterRange(parsed.ch, Math.min(parsed.endCh || parsed.ch, parsed.ch + 1))).then(function (xdata) {
    if (!xdata) { container.innerHTML = '<p class="reader-xref-empty">No cross-references for this book.</p>'; return; }

    var bk     = metaBooks && metaBooks.find(function (b) { return b.id === parsed.bookId; });
    var chName = (bk ? bk.name : parsed.bookId) + ' ' + parsed.ch;

    var noteHtml = multiPassage
      ? '<p class="reader-hint reader-xref-scope-note">Showing cross-refs for <strong>' + escHtml(chName) + '</strong></p>'
      : '';

    // Chip row for switching passages when multiple groups are loaded
    var chipsHtml = '';
    if (multiPassage) {
      chipsHtml = '<div class="reader-xref-chips">';
      groups.forEach(function (g, i) {
        var bkG = metaBooks && metaBooks.find(function (b) { return b.id === g.ref.bookId; });
        var label = (bkG ? bkG.name : (g.ref.bookId || '')) + ' ' + g.ref.ch;
        var active = (g.ref.bookId === parsed.bookId && g.ref.ch === parsed.ch);
        chipsHtml += '<button class="reader-xref-chip' + (active ? ' reader-xref-chip--active' : '') +
          '" data-xref-idx="' + i + '">' + escHtml(label) + '</button>';
      });
      chipsHtml += '</div>';
    }

    var bodyHtml = _buildXrefHtml(xdata, parsed);
    if (!bodyHtml) bodyHtml = '<p class="reader-xref-empty">No cross-references for this passage.</p>';

    container.innerHTML = noteHtml + chipsHtml + '<div class="reader-xref-body">' + bodyHtml + '</div>';
    wireRefLinks(container);

    // Wire chip clicks to reload refs for the selected passage
    if (multiPassage) {
      container.querySelectorAll('.reader-xref-chip').forEach(function (chip) {
        chip.addEventListener('click', function () {
          var idx = parseInt(chip.getAttribute('data-xref-idx'), 10);
          var g2  = groups[idx];
          if (!g2 || !g2.ref.bookId) return;
          // Update active chip
          container.querySelectorAll('.reader-xref-chip').forEach(function (c) {
            c.classList.toggle('reader-xref-chip--active', c === chip);
          });
          // Reload xrefs for selected passage
          loadChapters('crossrefs', g2.ref.bookId, chapterRange(g2.ref.ch, Math.min(g2.ref.endCh || g2.ref.ch, g2.ref.ch + 1))).then(function (xdata2) {
            var bodyEl = container.querySelector('.reader-xref-body');
            if (!bodyEl) return;
            var bkG2  = metaBooks && metaBooks.find(function (b) { return b.id === g2.ref.bookId; });
            var label2 = (bkG2 ? bkG2.name : g2.ref.bookId) + ' ' + g2.ref.ch;
            var note2  = container.querySelector('.reader-xref-scope-note');
            if (note2) note2.innerHTML = 'Showing cross-refs for <strong>' + escHtml(label2) + '</strong>';
            if (!xdata2) { bodyEl.innerHTML = '<p class="reader-xref-empty">No cross-references for this book.</p>'; return; }
            var h2 = _buildXrefHtml(xdata2, g2.ref);
            bodyEl.innerHTML = h2 || '<p class="reader-xref-empty">No cross-references for this passage.</p>';
            wireRefLinks(bodyEl);
          }).catch(function () {});
        });
      });
    }
  }).catch(function () {
    container.innerHTML = '<p class="reader-xref-empty">Could not load cross-references.</p>';
  });
}

export function renderReaderSidebar(bookId, chapters, activeCh) {
  var sidebar = document.getElementById('reader-sidebar');
  if (!sidebar || !chapters) return;
  var chNums   = Object.keys(chapters).map(Number).sort(function (a, b) { return a - b; });
  var bk       = metaBooks && metaBooks.find(function (b) { return b.id === bookId; });
  var bookName = bk ? bk.name : bookId;

  var html = '<div class="reader-sidebar__book">' + escHtml(bookName) + '</div>';
  html += '<div class="reader-sidebar__intro-row">';
  html += '<button class="reader-sidebar__intro' + (activeCh === 0 ? ' reader-sidebar__intro--active' : '') +
    '" data-nav-label="' + escHtml(bookName + ' 0') + '">Intro</button>';
  html += '</div>';
  html += '<div class="reader-sidebar__grid">';
  chNums.forEach(function (n) {
    html += '<button class="reader-sidebar__ch' + (n === activeCh ? ' reader-sidebar__ch--active' : '') +
      '" data-nav-label="' + escHtml(bookName + ' ' + n) + '">' + n + '</button>';
  });
  html += '</div>';
  sidebar.innerHTML = html;

  sidebar.querySelectorAll('[data-nav-label]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var label = btn.getAttribute('data-nav-label');
      var input = document.getElementById('reader-lookup-input');
      if (input) input.value = label;
      if (window._readerLookupFn) window._readerLookupFn();
    });
  });
}

// Expose so interlinear.js can refresh the sidebar on-demand (avoids circular import).
window._renderSidebarFn = renderReaderSidebar;

// ── Book introduction ─────────────────────────────────────────────────────
var _bookInfoCache = {};

function _adjacentBook(bookId, delta, wrap) {
  if (!metaBooks || !bookId) return null;
  var idx = bookOrder && (bookId in bookOrder) ? bookOrder[bookId] : -1;
  if (idx < 0) return null;
  var nextIdx = idx + delta;
  if (wrap) nextIdx = ((nextIdx % metaBooks.length) + metaBooks.length) % metaBooks.length;
  var bk = metaBooks[nextIdx];
  if (!bk) return null;
  return { id: bk.id, name: bk.name, chapters: bk.chapters || 999 };
}

function _outlineNavRef(bookName, chapters) {
  if (!chapters) return null;
  return bookName + ' ' + chapters.replace(/[–—]/g, '-').trim();
}

var _VERSE_CITE_RE = /((?:\d\s?)?[A-Z][a-z]+(?:\s+of\s+[A-Z][a-z]+)?\.?\s+\d+:\d+(?:[–\-]\d+)?)/g;
var _BARE_CH_V_RE  = /\b(\d+:\d+(?:[-–](?!\d+:)\d+)?)\b/g;

function _autoLinkRefs(text, bookName) {
  if (!text) return '';
  var parts = text.split(_VERSE_CITE_RE);
  return parts.map(function (part, i) {
    if (i % 2 === 1) {
      return '<a class="ref" data-ref="' + escHtml(part.trim()) + '">' + escHtml(part) + '</a>';
    }
    if (bookName) {
      var subparts = part.split(_BARE_CH_V_RE);
      return subparts.map(function (sub, j) {
        if (j % 2 === 1) {
          return '<a class="ref" data-ref="' + escHtml(bookName + ' ' + sub) + '">' + escHtml(sub) + '</a>';
        }
        return escHtml(sub);
      }).join('');
    }
    return escHtml(part);
  }).join('');
}

function _riSection(heading, contentHtml) {
  return '<section class="ri-section">' +
    '<h3 class="ri-section__heading">' + escHtml(heading) + '</h3>' +
    contentHtml + '</section>';
}

var _RH_ERAS = [
  { slug: 'creation',         label: 'Creation' },
  { slug: 'patriarchs',       label: 'Patriarchs' },
  { slug: 'moses',            label: 'Moses & Exodus' },
  { slug: 'conquest',         label: 'Conquest & Judges' },
  { slug: 'monarchy',         label: 'The Monarchy' },
  { slug: 'exile',            label: 'Exile' },
  { slug: 'restoration',      label: 'Restoration' },
  { slug: 'intertestamental', label: 'Intertestamental' },
  { slug: 'gospels',          label: 'The Gospels' },
  { slug: 'church',           label: 'The Church' },
  { slug: 'consummation',     label: 'Consummation' }
];

function _renderTimeline(tl, bookTitle) {
  var html = '';

  // Era arc: segmented colour bar + active-era label (replaces the old wrapping chip list)
  if (tl.period) {
    var _activeEra = null;
    for (var _ei = 0; _ei < _RH_ERAS.length; _ei++) {
      if (_RH_ERAS[_ei].slug === tl.period) { _activeEra = _RH_ERAS[_ei]; break; }
    }
    html += '<div class="ri-tl-arc" aria-label="Redemptive-historical era">';
    html += '<div class="ri-tl-arc-track">';
    _RH_ERAS.forEach(function (era) {
      var cls = 'ri-tl-era' + (era.slug === tl.period ? ' ri-tl-era--active' : '');
      html += '<span class="' + cls + '" title="' + escHtml(era.label) + '"></span>';
    });
    html += '</div>';
    if (_activeEra) {
      html += '<div class="ri-tl-arc-lbl">Period: <strong>' + escHtml(_activeEra.label) + '</strong></div>';
    }
    html += '</div>';
  }

  var before = (tl.before || []).slice();
  var after  = (tl.after  || []).slice();
  while (before.length < 3) before.unshift(null);
  while (after.length  < 3) after.push(null);

  html += '<div class="ri-tl-row">';
  before.concat([null], after).forEach(function (item, idx) {
    if (idx === 3) {
      // Centre slot — current book. Dot is first child so the connector line bisects it
      // regardless of whether a date label follows.
      html += '<div class="ri-tl-item">' +
        '<div class="ri-tl-dot ri-tl-dot--current"></div>' +
        '<div class="ri-tl-label ri-tl-label--current">' + escHtml(bookTitle) + '</div>' +
        (tl.date ? '<div class="ri-tl-year ri-tl-year--current">' + escHtml(tl.date) + '</div>' : '') +
      '</div>';
      return;
    }
    if (!item) {
      html += '<div class="ri-tl-item ri-tl-item--empty"><div class="ri-tl-dot ri-tl-dot--empty"></div></div>';
      return;
    }
    var type    = item.type  || 'event';
    var label   = item.label || '';
    var year    = item.year  || '';
    var ref     = item.ref   || '';
    var href    = (type === 'book' && ref) ? (READER_URL + '?ref=' + encodeURIComponent(ref)) : null;
    // book-type: navigate to reader via href. event/world with a ref: hoverable link (tooltip + modal).
    var labelEl = href
      ? '<a class="ri-tl-label ri-tl-label--' + escHtml(type) + '" href="' + escHtml(href) + '">' + escHtml(label) + '</a>'
      : ref
        ? '<a class="ref ri-tl-label ri-tl-label--' + escHtml(type) + '" data-ref="' + escHtml(ref) + '">' + escHtml(label) + '</a>'
        : '<span class="ri-tl-label ri-tl-label--' + escHtml(type) + '">' + escHtml(label) + '</span>';
    // Dot first — keeps it at a fixed vertical position so the connector line always
    // bisects it, even when a year label appears below.
    html += '<div class="ri-tl-item">' +
      '<div class="ri-tl-dot ri-tl-dot--' + escHtml(type) + '"></div>' +
      labelEl +
      (year ? '<div class="ri-tl-year">' + escHtml(year) + '</div>' : '') +
    '</div>';
  });
  html += '</div>';
  return html;
}

function _renderIntroInReader(el, d, bookId, bookName, maxCh) {
  var ch1Lbl = bookName + ' 1';
  var body   = '';
  var _bk    = d.title;

  body += '<div class="ri-meta">' +
    '<span><strong>Author:</strong> ' + escHtml(d.author || '—') + '</span>' +
    '<span><strong>Date:</strong> '   + escHtml(d.date   || '—') + '</span>' +
    '</div>' +
    // The book's infographic: the same book on one page, with its drawings, places and time (/biblepedia/books/<book>/).
    '<p class="ri-infographic"><a class="ri-map-chip" href="' + escHtml(_resolve('../../biblepedia/books/' + bookId + '/')) + '">' +
      escHtml(d.title) + ' on one page: infographic →</a></p>';

  var kvFeat     = (d.key_verses && d.key_verses.length) ? d.key_verses[0] : null;
  var kvFeatRef  = kvFeat ? kvFeat.ref  : (d.key_verse  || null);
  var kvFeatNote = kvFeat ? (kvFeat.note || null) : null;
  if (kvFeatRef) {
    body += '<div class="reader-intro-keyverse">' +
      '<span class="reader-intro-kv-label">Key Verse</span>' +
      '<a class="ref ri-keyverse__ref" data-ref="' + escHtml(kvFeatRef) + '">' + escHtml(kvFeatRef) + '</a>' +
      (kvFeatNote ? '<span class="reader-intro-kv-note">' + escHtml(kvFeatNote) + '</span>' : '') +
      '</div>';
  }

  if (d.purpose || d.setting) {
    body += _riSection('Purpose', '<p class="ri-body">' + _autoLinkRefs(d.purpose || d.setting, _bk) + '</p>');
  }
  if (d.context) {
    body += _riSection('Historical Context', '<p class="ri-body">' + _autoLinkRefs(d.context, _bk) + '</p>');
  }
  if (d.themes_detail && d.themes_detail.length) {
    var tdHtml = d.themes_detail.map(function (t) {
      return '<div class="ri-theme-item">' +
        '<h4 class="ri-theme-title">' + escHtml(t.title) + '</h4>' +
        '<p class="ri-body">' + _autoLinkRefs(t.text, _bk) + '</p>' +
        '</div>';
    }).join('');
    body += _riSection('Key Themes', tdHtml);
  } else if (d.themes && d.themes.length) {
    body += _riSection('Themes', '<div class="reader-bookinfo-themes">' +
      d.themes.map(function (t) {
        return '<span class="reader-bookinfo-theme">' + escHtml(t) + '</span>';
      }).join('') + '</div>');
  }
  if (d.key_people && d.key_people.length) {
    body += _riSection('Key People', '<ul class="ri-people">' +
      d.key_people.map(function (p) {
        return '<li class="ri-person"><strong class="ri-person__name">' +
          escHtml(p.name) + '</strong><span class="ri-person__role"> — ' +
          escHtml(p.role) + '</span></li>';
      }).join('') + '</ul>');
  }
  if (d.outline && d.outline.length) {
    body += _riSection('Outline', '<ol class="reader-bookinfo-outline">' +
      d.outline.map(function (s) {
        var navRef = _outlineNavRef(d.title, s.chapters) || s.ref || null;
        var link = navRef
          ? '<a class="ri-outline-nav" data-nav-label="' + escHtml(navRef) + '">' + escHtml(s.label) + '</a>'
          : escHtml(s.label);
        return '<li>' + link +
          (s.chapters ? ' <span class="reader-bookinfo-ch">ch. ' + escHtml(s.chapters) + '</span>' : '') +
          '</li>';
      }).join('') + '</ol>');
  }
  if (d.key_verses && d.key_verses.length) {
    body += _riSection('Key Verses', '<ul class="ri-keyverses">' +
      d.key_verses.map(function (kv) {
        return '<li class="ri-keyverse">' +
          '<a class="ref ri-keyverse__ref" data-ref="' + escHtml(kv.ref) + '">' + escHtml(kv.ref) + '</a>' +
          (kv.note ? '<span class="ri-keyverse__note"> — ' + escHtml(kv.note) + '</span>' : '') +
          '</li>';
      }).join('') + '</ul>');
  } else if (d.key_verse) {
    body += _riSection('Key Verse',
      '<p class="ri-body"><a class="ref" data-ref="' + escHtml(d.key_verse) + '">' +
      escHtml(d.key_verse) + '</a></p>');
  }
  if (d.christ_connection) {
    body += _riSection('Christ in ' + d.title,
      '<p class="ri-body ri-body--christ">' + _autoLinkRefs(d.christ_connection, _bk) + '</p>');
  }
  if (d.timeline) {
    body += _riSection('Redemptive-Historical Timeline', _renderTimeline(d.timeline, d.title));
  }

  /* Related Maps — link to the maps page pre-selecting each relevant map */
  var mapIds = BOOK_MAP_LINKS[bookId] || [];
  if (mapIds.length) {
    var mapChips = mapIds.map(function (id) {
      var label = MAP_LABELS[id] || id;
      return '<a class="ri-map-chip" href="' + escHtml(MAPS_URL + '#' + id) + '" target="_blank" rel="noopener">' +
        '🗺 ' + escHtml(label) +
      '</a>';
    }).join('');
    body += _riSection('Related Maps', '<div class="ri-map-chips">' + mapChips + '</div>');
  }

  var prevBk    = _adjacentBook(bookId, -1, true);
  var prevBkBtn = prevBk
    ? '<button class="reader-nav-btn" data-nav-label="' + escHtml(prevBk.name + ' ' + prevBk.chapters) + '">← ' + escHtml(prevBk.name) + '</button>'
    : '<span></span>';

  el.innerHTML =
    '<div class="reader-intro-page">' +
      '<div class="reader-chapter-nav">' +
        prevBkBtn +
        '<button class="reader-nav-btn" data-nav-label="' + escHtml(ch1Lbl) + '">' + escHtml(ch1Lbl) + ' →</button>' +
      '</div>' +
      '<div class="reader-intro-inner">' +
        '<h2 class="reader-intro-title">Introduction to ' + escHtml(d.title) + '</h2>' +
        body +
      '</div>' +
      '<div class="reader-chapter-nav reader-chapter-nav--bottom reader-intro-begin">' +
        '<span></span>' +
        '<button class="reader-nav-btn reader-nav-btn--begin" data-nav-label="' + escHtml(ch1Lbl) + '">Begin Reading ' + escHtml(bookName) + ' →</button>' +
      '</div>' +
    '</div>';

  _wireReaderNav(el);
  wireRefLinks(el);
  el.querySelectorAll('.ri-body, .ri-keyverse__note, .ri-person__role, .reader-intro-kv-note').forEach(function (b) {
    b._termsTagged = false;
    autoTagTerms(b);
  });
  /* Tag biblical place names after terms are done so we don't double-wrap */
  var introInner = el.querySelector('.reader-intro-inner');
  if (introInner && window.BibleUI && window.BibleUI.autoTagPlacesIn) {
    window.BibleUI.autoTagPlacesIn(introInner);
  }
}

function _wireReaderNav(el) {
  if (el._navWired) return;
  el._navWired = true;
  el.addEventListener('click', function (e) {
    var btn = e.target.closest('.reader-nav-btn, .ri-outline-nav');
    if (!btn) return;
    var label = btn.getAttribute('data-nav-label');
    if (!label) return;
    var lookupInput = document.getElementById('reader-lookup-input');
    if (lookupInput) lookupInput.value = label;
    if (window._readerLookupFn) window._readerLookupFn();
  });
}

function _renderReaderBookIntro(bookId, bookName) {
  var el = document.getElementById('reader-results');
  if (!el) return;
  var bkMeta = metaBooks && metaBooks.find(function (b) { return b.id === bookId; });
  var maxCh  = bkMeta ? (bkMeta.chapters || 999) : 999;

  window._readerNavState = { bookId: bookId, bookName: bookName, ch: 0, maxCh: maxCh };
  syncBrowseSelects(bookId, 0);

  el.innerHTML = '<p class="reader-hint">Loading…</p>';

  if (_bookInfoCache[bookId]) {
    _renderIntroInReader(el, _bookInfoCache[bookId], bookId, bookName, maxCh);
    return;
  }

  var url = _resolve('../../data/books/introductions/' + bookId + '.json');
  fetch(url)
    .then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
    .then(function (data) {
      _bookInfoCache[bookId] = data;
      if (window._readerNavState && window._readerNavState.bookId === bookId && window._readerNavState.ch === 0) {
        _renderIntroInReader(el, data, bookId, bookName, maxCh);
      }
    })
    .catch(function () {
      el.innerHTML = '<p class="reader-hint">No introduction available for this book yet.</p>';
    });
}

// ── Commentary Mode — RD-M ────────────────────────────────────────────────
// INTENT: Verse-locked split view. Replaces the flowing reader text with a
//   per-verse CSS grid so each verse is horizontally aligned with its commentary.
//   _commModeChData holds { data, pending }, both keyed by "<srcId>|<bookId>:<ch>".
//   A multi-ref query ("John 3; Romans 8"), a chapter range and a whole-book view
//   each put several chapters — and sometimes several books — on the page at once,
//   so every lookup is per book AND per chapter. Two things keep that affordable:
//   only the SELECTED source is fetched, and a chapter's file is only fetched once
//   its verses come near the viewport. Eagerly pulling every source for every
//   chapter would cost 150 files / ~15 MB on a whole-book view of Psalms.
// CHANGE? A new composite source (like 'mkt') needs its track ids in
//   _commSourceIds and its own branch in _rebuildCommCells.
// VERIFY: Load John 3, click Commentary, observe per-verse rows with source
//   picker. Navigate to John 4 — rows update. Look up "John 3; John 4" (or
//   "John 3-4") — each chapter shows its OWN commentary, not chapter 3's twice.
//   Click Commentary again to restore.

var _commModeChData   = null;  // { data: {key→chapterObj|null}, pending: {key→true} }
var _commRefreshTimer = null;
var _commObserver     = null;  // watches one anchor cell per chapter
var _commNearChs      = {};    // "<bookId>:<ch>" → true while near the viewport

function _commKey(srcId, bookId, ch) { return srcId + '|' + bookId + ':' + ch; }

// 'mkt' is a composite with no data file of its own — it loads three tracks.
function _commSourceIds(srcId) {
  return srcId === 'mkt' ? ['mkt-original', 'mkt-context', 'mkt-christ'] : [srcId];
}

// Every (bookId, ch) pair currently on the page, read back off the rendered
// verses so multi-ref, chapter-range and whole-book views are all covered.
function _readerPassages() {
  var resultsEl = document.getElementById('reader-results');
  if (!resultsEl) return [];
  var seen = {}, out = [];
  resultsEl.querySelectorAll('.reader-verse[data-book][data-ch]').forEach(function (span) {
    var bookId = normalizeBook(span.getAttribute('data-book') || '');
    var ch     = parseInt(span.getAttribute('data-ch'), 10);
    if (!bookId || !ch) return;
    var k = bookId + ':' + ch;
    if (seen[k]) return;
    seen[k] = true;
    out.push({ bookId: bookId, ch: ch });
  });
  return out;
}

// Fetch one chapter's file for `srcId` (every track, for a composite) and redraw
// when it lands. Chapters already loaded or in flight are no-ops, so this is safe
// to call repeatedly from the observer and on every source change.
function _loadCommChapter(srcId, bookId, ch) {
  var store = _commModeChData;
  if (!store || !bookId || !ch) return;
  _commSourceIds(srcId).forEach(function (id) {
    var key = _commKey(id, bookId, ch);
    if ((key in store.data) || store.pending[key]) return;
    store.pending[key] = true;
    var settle = function (chData) {
      if (_commModeChData !== store) return;   // navigated away mid-flight
      store.data[key] = chData;
      delete store.pending[key];
      _scheduleCommRefresh();
    };
    loadCommentary(bookId, id, ch)
      .then(function (bookData) { settle((bookData && bookData[String(ch)]) || null); })
      .catch(function () { settle(null); });
  });
}

// Load the selected source for every chapter currently near the viewport. Called
// on activation and whenever the source picker changes — the new source has its
// own files, so what is already in hand doesn't carry over.
function _ensureCommData(srcId) {
  Object.keys(_commNearChs).forEach(function (k) {
    var sep = k.lastIndexOf(':');
    _loadCommChapter(srcId, k.slice(0, sep), k.slice(sep + 1));
  });
}

// Watch one anchor cell per chapter so a chapter's commentary is fetched as the
// reader approaches it. Without this, a whole-book view would request every
// chapter at once. No IntersectionObserver (older Safari) → fetch them all.
function _watchCommChapters() {
  if (_commObserver) { _commObserver.disconnect(); _commObserver = null; }
  _commNearChs = {};

  var anchors = document.querySelectorAll('.reader-comm-cell--verse[data-comm-ch]');
  if (!('IntersectionObserver' in window) || !anchors.length) {
    _readerPassages().forEach(function (p) {
      _commNearChs[p.bookId + ':' + p.ch] = true;
    });
    _ensureCommData(getCommentarySource());
    return;
  }

  _commObserver = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      var k = e.target.dataset.commCh;
      if (!k) return;
      if (!e.isIntersecting) { delete _commNearChs[k]; return; }
      _commNearChs[k] = true;
      var sep = k.lastIndexOf(':');
      // Read the source live: the picker can change between observations.
      _loadCommChapter(getCommentarySource(), k.slice(0, sep), k.slice(sep + 1));
    });
  }, { rootMargin: '800px 0px' });

  anchors.forEach(function (a) { _commObserver.observe(a); });
}

// Chapters resolve in browser-throttled waves; coalesce their refreshes so a
// many-chapter view rebuilds a handful of times, not once per chapter.
function _scheduleCommRefresh() {
  if (_commRefreshTimer) return;
  _commRefreshTimer = setTimeout(function () {
    _commRefreshTimer = null;
    document.querySelectorAll('.reader-comm-grid').forEach(function (g) { _rebuildCommCells(g); });
  }, 120);
}

export function initCommModeToggle() {
  var browseBar = document.querySelector('.reader-browse-bar');
  if (!browseBar || document.getElementById('reader-comm-toggle')) return;

  var btn = document.createElement('button');
  btn.id        = 'reader-comm-toggle';
  btn.className = 'reader-comm-toggle';
  btn.type      = 'button';
  btn.textContent = 'Commentary';

  var savedComm = false;
  try { savedComm = localStorage.getItem('bsw_reader_comm_mode') === '1'; } catch (e) {}
  btn.setAttribute('aria-pressed', savedComm ? 'true' : 'false');

  // Commentary + Cross Refs live in the 📖 Study Tools popover (fall back to inline).
  var hint  = browseBar.querySelector('.reader-browse-hint');
  var stPop = document.getElementById('reader-studytools-popover');
  if (stPop) stPop.appendChild(btn);
  else       browseBar.insertBefore(btn, hint || null);

  btn.addEventListener('click', function () {
    if (btn.getAttribute('aria-pressed') === 'true') {
      _deactivateCommMode();
    } else {
      _activateCommMode();
    }
  });

  // Cross-ref inline mode toggle — same visual style, mutually exclusive with Commentary
  var xrefBtn = document.createElement('button');
  xrefBtn.id        = 'reader-xref-mode-toggle';
  xrefBtn.className = 'reader-comm-toggle';
  xrefBtn.type      = 'button';
  xrefBtn.textContent = 'Cross Refs';

  var savedXref = false;
  try { savedXref = localStorage.getItem('bsw_reader_xref_mode') === '1'; } catch (e) {}
  xrefBtn.setAttribute('aria-pressed', savedXref ? 'true' : 'false');

  if (stPop) stPop.appendChild(xrefBtn);
  else       browseBar.insertBefore(xrefBtn, hint || null);

  var illBtn = illustratorButton(_illustratorPlace, 'reader-comm-toggle');
  illBtn.id = 'reader-illustrator-open';
  if (stPop) stPop.appendChild(illBtn);
  else       browseBar.insertBefore(illBtn, hint || null);

  xrefBtn.addEventListener('click', function () {
    if (xrefBtn.getAttribute('aria-pressed') === 'true') {
      _deactivateXrefMode();
    } else {
      _activateXrefMode();
    }
  });

  window._readerDeactivateComm = _deactivateCommMode;
  window._readerDeactivateXref = _deactivateXrefMode;
}

function _syncCommGridPage(groupEl) {
  var grid = groupEl.querySelector('.reader-comm-grid');
  if (!grid || !grid._verseData) return;
  grid._verseData.forEach(function (vd) {
    if (vd.cell) vd.cell.style.display = vd.span.style.display;
  });
  _rebuildCommCells(grid);
}

function _activateCommMode() {
  var parsed = _readerPanelParsed;
  if (!parsed || !parsed.bookId) return;

  // Mutual exclusion with xref-mode: deactivate first (re-renders clean text)
  // then let _applyInlineGridModes re-enter.
  var xrefModeBtn = document.getElementById('reader-xref-mode-toggle');
  if (xrefModeBtn && xrefModeBtn.getAttribute('aria-pressed') === 'true') {
    var commBtn2 = document.getElementById('reader-comm-toggle');
    if (commBtn2) commBtn2.setAttribute('aria-pressed', 'true');
    try { localStorage.setItem('bsw_reader_comm_mode', '1'); } catch (e) {}
    _deactivateXrefMode(); // triggers re-render; _applyInlineGridModes will re-enter
    return;
  }

  var btn = document.getElementById('reader-comm-toggle');
  if (btn) btn.setAttribute('aria-pressed', 'true');
  try { localStorage.setItem('bsw_reader_comm_mode', '1'); } catch (e) {}

  // Let the pagination system sync commentary grids on page change
  window._readerOnPageChange = _syncCommGridPage;

  var layout = document.querySelector('.reader-layout');
  if (layout) layout.classList.add('reader-layout--comm-mode');

  _commModeChData = { data: {}, pending: {} };

  // Build the split view immediately so the verse column is never blank; each
  // chapter's commentary cells fill in as that chapter comes into view.
  _buildCommGrid();
  _watchCommChapters();
}

function _deactivateCommMode() {
  var btn = document.getElementById('reader-comm-toggle');
  if (btn) btn.setAttribute('aria-pressed', 'false');
  try { localStorage.setItem('bsw_reader_comm_mode', '0'); } catch (e) {}

  window._readerOnPageChange = null;

  var layout = document.querySelector('.reader-layout');
  if (layout) layout.classList.remove('reader-layout--comm-mode');

  _commModeChData = null;
  if (_commRefreshTimer) { clearTimeout(_commRefreshTimer); _commRefreshTimer = null; }
  if (_commObserver) { _commObserver.disconnect(); _commObserver = null; }
  _commNearChs = {};

  // Re-render from scratch to restore the original inline verse flow
  if (window._readerLookupFn) window._readerLookupFn();
}

// ── Cross-ref inline grid mode ────────────────────────────────────────────
var _xrefModeData = null;

function _activateXrefMode() {
  var parsed = _readerPanelParsed;
  if (!parsed || !parsed.bookId) return;

  // If commentary grid is in the DOM, deactivate it first (re-renders clean text)
  // then _applyInlineGridModes will re-enter _activateXrefMode.
  var commBtn = document.getElementById('reader-comm-toggle');
  if (commBtn && commBtn.getAttribute('aria-pressed') === 'true') {
    var xrefBtn2 = document.getElementById('reader-xref-mode-toggle');
    if (xrefBtn2) xrefBtn2.setAttribute('aria-pressed', 'true');
    try { localStorage.setItem('bsw_reader_xref_mode', '1'); } catch (e) {}
    _deactivateCommMode();
    return;
  }

  var btn = document.getElementById('reader-xref-mode-toggle');
  if (btn) btn.setAttribute('aria-pressed', 'true');
  try { localStorage.setItem('bsw_reader_xref_mode', '1'); } catch (e) {}

  window._readerOnPageChange = _syncXrefGridPage;

  var layout = document.querySelector('.reader-layout');
  if (layout) layout.classList.add('reader-layout--comm-mode');

  // Cross refs come in one file per book, so a multi-ref query spanning books
  // needs one load each — keyed by bookId, not flattened onto the first book.
  var books = [];
  _readerPassages().forEach(function (p) {
    if (books.indexOf(p.bookId) === -1) books.push(p.bookId);
  });
  if (!books.length) books.push(parsed.bookId);

  var store = {};
  _xrefModeData = store;
  Promise.all(books.map(function (bid) {
    return loadCrossRefs(bid)
      .then(function (xdata) { store[bid] = xdata || {}; })
      .catch(function () { store[bid] = {}; });
  })).then(function () {
    // Guard: a subsequent navigation may have replaced _xrefModeData already
    if (_xrefModeData === store) _buildXrefGrid();
  });
}

function _deactivateXrefMode() {
  var btn = document.getElementById('reader-xref-mode-toggle');
  if (btn) btn.setAttribute('aria-pressed', 'false');
  try { localStorage.setItem('bsw_reader_xref_mode', '0'); } catch (e) {}

  window._readerOnPageChange = null;

  var layout = document.querySelector('.reader-layout');
  if (layout) layout.classList.remove('reader-layout--comm-mode');

  _xrefModeData = null;

  if (window._readerLookupFn) window._readerLookupFn();
}

function _buildXrefGrid() {
  var byBook = _xrefModeData;   // { bookId: chapter-keyed cross-ref data }
  if (!byBook) return;

  var resultsEl = document.getElementById('reader-results');
  if (!resultsEl) return;

  resultsEl.querySelectorAll('.reader-result-group').forEach(function (groupEl) {
    var textEl = groupEl.querySelector('.reader-result-group__text');
    if (!textEl) return;
    var verseSpans = Array.prototype.slice.call(textEl.querySelectorAll('.reader-verse'));
    if (!verseSpans.length) return;

    var verseData = verseSpans.map(function (span) {
      return {
        span: span,
        book: normalizeBook(span.getAttribute('data-book') || ''),
        ch:   parseInt(span.getAttribute('data-ch'), 10),
        v:    parseInt(span.getAttribute('data-v'),  10)
      };
    });

    var grid = document.createElement('div');
    grid.className  = 'reader-xref-grid';
    grid._verseData = verseData;

    var hdr = document.createElement('div');
    hdr.className   = 'reader-xref-grid__hdr';
    hdr.textContent = 'Cross References';
    // The cross-reference explorer draws this chapter's links (B - Visuals, /biblepedia/crossrefs/<book>/).
    var first = verseData[0];
    if (first && first.book && first.ch) {
      var drawn = document.createElement('a');
      drawn.className = 'reader-xref-drawn';
      drawn.href = _resolve('../../biblepedia/crossrefs/' + first.book + '/') + '?ch=' + first.ch;
      drawn.textContent = 'See them drawn →';
      hdr.appendChild(document.createTextNode(' · '));
      hdr.appendChild(drawn);
    }
    grid.appendChild(hdr);

    verseData.forEach(function (vd, idx) {
      var verseCell = document.createElement('div');
      verseCell.className        = 'reader-comm-cell reader-comm-cell--verse';
      verseCell.style.gridRow    = String(idx + 2);
      verseCell.style.gridColumn = '1';
      verseCell.dataset.commIdx  = String(idx);
      if (vd.span.style.display === 'none') verseCell.style.display = 'none';
      verseCell.appendChild(vd.span);
      grid.appendChild(verseCell);

      var xrefCell = document.createElement('div');
      xrefCell.className        = 'reader-comm-cell reader-comm-cell--xref';
      xrefCell.style.gridRow    = String(idx + 2);
      xrefCell.style.gridColumn = '2';
      xrefCell.dataset.commIdx  = String(idx);
      if (vd.span.style.display === 'none') xrefCell.style.display = 'none';

      var bookXd  = (vd.book && byBook[vd.book]) || null;
      var chData  = bookXd && bookXd[String(vd.ch)];
      var rawRefs = chData && chData[String(vd.v)];
      if (rawRefs && rawRefs.length) {
        xrefCell.innerHTML = _xrefRefsHtml(rawRefs);
        wireRefLinks(xrefCell);
      }
      grid.appendChild(xrefCell);
    });

    textEl.parentNode.replaceChild(grid, textEl);
  });
}

function _syncXrefGridPage(groupEl) {
  var grid = groupEl.querySelector('.reader-xref-grid');
  if (!grid || !grid._verseData) return;
  grid.querySelectorAll('.reader-comm-cell').forEach(function (cell) {
    var idx = parseInt(cell.dataset.commIdx, 10);
    if (!isNaN(idx) && grid._verseData[idx]) {
      cell.style.display = grid._verseData[idx].span.style.display;
    }
  });
}

// Return largest key ≤ v in chd, or null if none exists.
function _commFindKey(chd, v) {
  if (!chd) return null;
  var keys = Object.keys(chd).map(Number).sort(function (a, b) { return a - b; });
  for (var i = keys.length - 1; i >= 0; i--) {
    if (keys[i] <= v) return keys[i];
  }
  return null;
}

function _buildCommGrid() {
  var resultsEl = document.getElementById('reader-results');
  if (!resultsEl) return;

  resultsEl.querySelectorAll('.reader-result-group').forEach(function (groupEl) {
    var textEl = groupEl.querySelector('.reader-result-group__text');
    if (!textEl) return;
    var verseSpans = Array.prototype.slice.call(textEl.querySelectorAll('.reader-verse'));
    if (!verseSpans.length) return;

    var verseData = verseSpans.map(function (span) {
      return {
        span: span,
        // Per verse, not per group: a whole-book view renders every chapter into
        // ONE group, so the chapter a cell belongs to is only known verse by verse.
        book: normalizeBook(span.getAttribute('data-book') || ''),
        ch:   parseInt(span.getAttribute('data-ch'), 10),
        v:    parseInt(span.getAttribute('data-v'),  10),
        cell: null  // filled below; used by _rebuildCommCells and _syncCommGridPage
      };
    });

    var grid = document.createElement('div');
    grid.className   = 'reader-comm-grid';
    grid._verseData  = verseData; // stored so _rebuildCommCells can re-run on source change

    // Row 1: single global source picker spanning both columns
    grid.appendChild(_buildCommGlobalPicker());

    // Rows 2+: one verse cell per verse in column 1, with explicit grid-row
    var anchored = {};
    verseData.forEach(function (vd, idx) {
      var cell = document.createElement('div');
      cell.className      = 'reader-comm-cell reader-comm-cell--verse';
      cell.style.gridRow    = String(idx + 2); // row 1 = picker
      cell.style.gridColumn = '1';
      cell.dataset.commIdx  = String(idx);
      // First cell of each chapter is that chapter's anchor for _watchCommChapters.
      var chKey = vd.book + ':' + vd.ch;
      if (vd.book && vd.ch && !anchored[chKey]) {
        anchored[chKey] = true;
        cell.dataset.commCh = chKey;
      }
      // Hide cell when the verse is currently paginated out so no empty rows appear
      if (vd.span.style.display === 'none') cell.style.display = 'none';
      cell.appendChild(vd.span);
      vd.cell = cell;  // store reference so _rebuildCommCells can find it without DOM query
      grid.appendChild(cell);
    });

    textEl.parentNode.replaceChild(grid, textEl);

    // Commentary cells: one per section, spanning the rows of all verses in the section
    _rebuildCommCells(grid);
  });
}

// Where the Biblical Illustrator opens: the passage looked up, else the first chapter on the page.
function _illustratorPlace() {
  return _readerPanelParsed && _readerPanelParsed.bookId ? _readerPanelParsed : _readerPassages()[0];
}

function _buildCommGlobalPicker() {
  var curSrc = getCommentarySource();
  var wrap   = document.createElement('div');
  wrap.className = 'reader-comm-picker-row';

  var lbl = document.createElement('span');
  lbl.className   = 'reader-comm-picker-label';
  lbl.textContent = 'Source:';
  wrap.appendChild(lbl);

  var sel = document.createElement('select');
  sel.className = 'reader-comm-src-sel';
  sel.setAttribute('aria-label', 'Commentary source');
  COMMENTARY_SOURCES.forEach(function (s) {
    var opt = document.createElement('option');
    opt.value       = s.id;
    opt.textContent = s.label;
    if (s.id === curSrc) opt.selected = true;
    sel.appendChild(opt);
  });
  wrap.appendChild(sel);
  wrap.appendChild(illustratorButton(_illustratorPlace));

  sel.addEventListener('change', function () {
    setCommentarySource(sel.value);
    // Rebuild commentary cells in all grids and keep sibling pickers in sync
    document.querySelectorAll('.reader-comm-grid').forEach(function (g) {
      _rebuildCommCells(g);
      var sib = g.querySelector('.reader-comm-src-sel');
      if (sib && sib !== sel) sib.value = sel.value;
    });
    // The new source has its own files — fetch any chapter it is missing.
    _ensureCommData(sel.value);
  });

  return wrap;
}

function _rebuildCommCells(grid) {
  if (!grid._verseData) return;
  var verseData = grid._verseData;
  var srcId     = getCommentarySource();
  var store     = _commModeChData;
  // For mkt (composite), use mkt-original's chapter data to find section boundaries
  // since 'mkt' has no single data file and the three tracks share the same verse layout.
  var keyId = srcId === 'mkt' ? 'mkt-original' : srcId;

  // Commentary lives in a per-book, per-chapter file, so every lookup is keyed by
  // the verse's OWN book and chapter — reusing one chapter's data for the whole
  // grid made every chapter after the first repeat the first one's notes.
  function chdFor(id, vd) {
    if (!store || !vd || !vd.book || !vd.ch) return null;
    return store.data[_commKey(id, vd.book, vd.ch)] || null;
  }
  // "Not here yet" covers both in flight and not-yet-requested: the observer only
  // asks for a chapter as it nears the viewport, and a cell must not claim there
  // is no commentary before its file has been asked for.
  function isLoaded(vd) {
    if (!store || !vd) return true;
    if (!vd.book || !vd.ch) return true;   // unresolvable ref — nothing to wait for
    return _commSourceIds(srcId).every(function (id) {
      return _commKey(id, vd.book, vd.ch) in store.data;
    });
  }

  // Remove previous commentary cells, keep picker and verse cells
  grid.querySelectorAll('.reader-comm-cell--comm').forEach(function (el) { el.remove(); });

  // Group consecutive verses that share the same foundKey into sections.
  // Each section gets exactly one commentary cell spanning all its rows. A change
  // of book or chapter always starts a new section — its notes come from another file.
  var sections = [];
  verseData.forEach(function (vd, idx) {
    var foundKey = _commFindKey(chdFor(keyId, vd), vd.v);
    var last = sections.length ? sections[sections.length - 1] : null;
    if (last && last.foundKey === foundKey && last.ch === vd.ch && last.book === vd.book) {
      last.endIdx = idx;
    } else {
      sections.push({ foundKey: foundKey, book: vd.book, ch: vd.ch, startIdx: idx, endIdx: idx });
    }
  });

  // Last verse of each chapter actually on the page — the "vv.12–17" label is
  // clamped to it, so a later chapter's verses can't stretch the printed range.
  var lastVByCh = {};
  verseData.forEach(function (vd) {
    var k = vd.book + ':' + vd.ch;
    if (lastVByCh[k] == null || vd.v > lastVByCh[k]) lastVByCh[k] = vd.v;
  });

  // Insert each comm cell immediately after the last verse cell of its section.
  // On desktop, grid-row/grid-column placement overrides DOM order so layout is
  // unaffected. On mobile flex, DOM order determines visual order — inserting here
  // gives verse₀…verseN, comm₀, verse(N+1)…, comm₁, … without any style.order.
  sections.forEach(function (sec) {
    var startRow  = sec.startIdx + 2; // +2: row 1 is the picker
    var spanCount = sec.endIdx - sec.startIdx + 1;

    var cell = document.createElement('div');
    cell.className      = 'reader-comm-cell reader-comm-cell--comm';
    cell.style.gridRow    = startRow + ' / span ' + spanCount;
    cell.style.gridColumn = '2';
    // Hide comm cell when every verse in its range is paginated out
    var allHidden = verseData.slice(sec.startIdx, sec.endIdx + 1).every(function (vd) {
      return vd.span.style.display === 'none';
    });
    if (allHidden) cell.style.display = 'none';

    var anchor = verseData[sec.startIdx];
    var chd    = chdFor(keyId, anchor);

    if (!isLoaded(anchor)) {
      // This chapter's file has not arrived; _scheduleCommRefresh redraws it.
      cell.innerHTML = '<p class="reader-hint">Loading commentary…</p>';
    } else if (srcId === 'mkt') {
      // Composite: pull the matching section from each of the three MKT tracks
      var mktHtmls = ['mkt-original', 'mkt-context', 'mkt-christ'].map(function (tid) {
        var td = chdFor(tid, anchor);
        if (!td || sec.foundKey === null || !td[String(sec.foundKey)]) return null;
        return td[String(sec.foundKey)];
      });
      cell.innerHTML = decorateMkt(mktHtmls);
      wireRefLinks(cell);
    } else if (sec.foundKey !== null && chd && chd[String(sec.foundKey)]) {
      var html = chd[String(sec.foundKey)];
      // Say what the entry covers whenever it covers more than one verse — not
      // only when the reader has scrolled past its start. Landing on the first
      // verse of a pericope used to give no hint that the note ran on.
      // The end comes from the next key, clamped to the last verse actually on
      // the page: a chapter's final entry has no next key, and printing "v.40–…"
      // (the old fallback) told the reader nothing.
      var span = commSpan(chd, sec.foundKey, lastVByCh[sec.book + ':' + sec.ch]);
      if (span.end > span.start) {
        html = '<p class="reader-comm-span-note">▸ commentary on vv.' + span.start +
               '–' + span.end + '</p>' + html;
      }
      if (srcId === 'cow') html = decorateCatena(html); // collapsible voices + Father badges
      cell.innerHTML = html;
      if (srcId === 'cow' || srcId === 'fathers') buildCatenaFilter(cell);
      if (srcId === 'cow') addCatenaStart(cell, sec.book, sec.ch, verseData[sec.startIdx].v, verseData[sec.endIdx].v);
      wireRefLinks(cell);
    } else {
      cell.innerHTML = '<p class="reader-hint">No commentary available.</p>';
    }

    // Insert after the last verse cell of this section (or append if this is the last section)
    var nextVerse = sec.endIdx + 1 < verseData.length ? verseData[sec.endIdx + 1].cell : null;
    if (nextVerse) grid.insertBefore(cell, nextVerse);
    else grid.appendChild(cell);
  });
}

// ── Columns Toggle — RD-COL ───────────────────────────────────────────────
// INTENT: Adds justified 2-column layout to the verse text area, mimicking a
//   printed Bible column style. Independent of all other toggles; suppressed
//   by CSS when commentary mode or compare grid is active.
var _COLUMNS_KEY = 'bsw_reader_columns';
export function initColumnsToggle() {
  var browseBar = document.querySelector('.reader-browse-bar');
  if (!browseBar || document.getElementById('reader-columns-btn')) return;

  var on = localStorage.getItem(_COLUMNS_KEY) === '1';
  var btn = document.createElement('button');
  btn.id        = 'reader-columns-btn';
  btn.className = 'reader-columns-btn' + (on ? ' reader-columns-btn--on' : '');
  btn.type      = 'button';
  btn.textContent = 'Columns';
  btn.setAttribute('aria-pressed', on ? 'true' : 'false');
  btn.title = 'Toggle 2-column justified layout';
  if (on) document.body.classList.add('bsw-columns-on');

  var viewPopover = document.getElementById('reader-view-popover');
  if (viewPopover) {
    viewPopover.appendChild(btn);
  } else {
    var hint = browseBar.querySelector('.reader-browse-hint');
    browseBar.insertBefore(btn, hint || null);
  }

  btn.addEventListener('click', function () {
    on = !on;
    try { localStorage.setItem(_COLUMNS_KEY, on ? '1' : '0'); } catch (e) {}
    btn.classList.toggle('reader-columns-btn--on', on);
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    document.body.classList.toggle('bsw-columns-on', on);
  });
}

// ── Reader Mode Toggle — RD-READ ─────────────────────────────────────────
// INTENT: Removes verse numbers, chapter break dividers, and group title headings
//   for a clean, distraction-free reading experience. Pure CSS via body class.
var _READER_MODE_KEY = 'bsw_reader_mode';
export function initReaderModeToggle() {
  var browseBar = document.querySelector('.reader-browse-bar');
  if (!browseBar || document.getElementById('reader-mode-btn')) return;

  var on = localStorage.getItem(_READER_MODE_KEY) === '1';
  var btn = document.createElement('button');
  btn.id        = 'reader-mode-btn';
  btn.className = 'reader-mode-btn' + (on ? ' reader-mode-btn--on' : '');
  btn.type      = 'button';
  btn.textContent = 'Just read';
  btn.setAttribute('aria-pressed', on ? 'true' : 'false');
  btn.title = 'The text alone, without verse numbers, links or study tools';
  browseBar.insertBefore(btn, browseBar.querySelector('.reader-view-wrap') || browseBar.querySelector('.reader-browse-hint'));

  btn.addEventListener('click', function () {
    setPlainMode(localStorage.getItem(_READER_MODE_KEY) !== '1');
    if (window._readerLookupFn) window._readerLookupFn();
  });
}

// "Just read": the passage is rendered again without the study layers, so nothing has to be taken
// back out of the text. A list of verses for one word (Strong's mode) always keeps its tools.
export function isPlainMode() { return !_strongsModeCode && localStorage.getItem(_READER_MODE_KEY) === '1'; }

export function setPlainMode(on) {
  try { localStorage.setItem(_READER_MODE_KEY, on ? '1' : '0'); } catch (e) {}
  var btn = document.getElementById('reader-mode-btn');
  if (!btn) return;
  btn.classList.toggle('reader-mode-btn--on', on);
  btn.setAttribute('aria-pressed', on ? 'true' : 'false');
}

// The line above a passage in "Just read": one chapter or the whole book, and the way back.
function _buildPlainBar(ref) {
  var bar = document.createElement('div');
  bar.className = 'reader-plain-bar';
  var bk = metaBooks.find(function (b) { return b.id === ref.bookId; });
  function add(label, fn) {
    var b = document.createElement('button');
    b.type = 'button'; b.textContent = label;
    b.addEventListener('click', fn);
    bar.appendChild(b);
  }
  function go(q) {
    document.getElementById('reader-lookup-input').value = q;
    window.scrollTo(0, 0);
    window._readerLookupFn();
  }
  if (ref.wholeBook) add('One chapter at a time', function () { go(bk.name + ' 1'); });
  else if (bk && bk.chapters > 1) add('Whole book', function () { go(bk.name); });
  add('Back to study view', function () { setPlainMode(false); window._readerLookupFn(); });
  return bar;
}

// ── Paragraph View — RD-PARA ─────────────────────────────────────────────
// INTENT: Restructures the flowing verse-span list into real paragraph blocks
//   with section headings, using data/paragraphs/{book}.json. Verse spans are
//   preserved intact so highlights, bookmarks, and click popups keep working.
// CHANGE? The data path uses PARAGRAPHS_ROOT (= _resolve('../../data/paragraphs')).
//   If the JSON directory moves, update both that constant and the doLookup call.
// VERIFY: Load John 1, enable Paragraphs — "The Word in the Beginning" heading
//   should appear; verse spans remain clickable; highlights applied after survive.

var PARAGRAPHS_ROOT = _resolve('../../data/paragraphs');
var _PARA_VIEW_KEY  = 'bsw_para_view';
var _paraDataCache  = {};

export function isParaViewEnabled() {
  return localStorage.getItem(_PARA_VIEW_KEY) === '1';
}

function _loadParaData(bookId) {
  if (_paraDataCache[bookId] !== undefined) return Promise.resolve(_paraDataCache[bookId]);
  return fetch(PARAGRAPHS_ROOT + '/' + bookId + '.json')
    .then(function (r) { if (!r.ok) throw new Error('no para data'); return r.json(); })
    .then(function (data) { _paraDataCache[bookId] = data; return data; })
    .catch(function () { _paraDataCache[bookId] = null; return null; });
}

// INTENT: Returns the paragraph break info (type, speaker, flags) that covers verse v —
//   the last real break entry (break !== false) at or before v.
// CHANGE? If break entry schema changes, update the `b.break !== false` guard here and
//   in _restructureForParagraphs's thought-break detection.
// VERIFY: Load a mid-chapter range (e.g. John 6:30–40); the covering dialogue/speaker
//   should open immediately on the first verse without a section heading.
function _paraInfoAtVerse(breaks, v) {
  var info = { type: 'narrative', speaker: null, flags: [] };
  for (var i = 0; i < breaks.length; i++) {
    var b = breaks[i];
    if (b.v > v) break;
    if (b.break !== false) {
      info.type    = b.type    || 'narrative';
      info.speaker = b.speaker || null;
      info.flags   = b.flags   || [];
    }
  }
  return info;
}

function _formatSpeakerLabel(s) {
  var labels = {
    jesus:'Jesus', god:'God', narrator:'Narrator', crowd:'The Crowd',
    disciples:'Disciples', pharisees:'Pharisees', scribes:'Scribes',
    sadducees:'Sadducees', pilate:'Pilate', herod:'Herod', angels:'Angels',
    questioner:'Questioner', peter:'Peter', paul:'Paul', stephen:'Stephen',
    nicodemus:'Nicodemus', baptist:'John the Baptist', interlocutor:'An Objector', eliphaz:'Eliphaz', bildad:'Bildad',
    zophar:'Zophar', elihu:'Elihu', job:'Job', mary:'Mary', martha:'Martha',
    gabriel:'Gabriel', satan:'Satan', serpent:'The Serpent',
    // Literary/symbolic speakers where the fallback (simple capitalize) is misleading
    wisdom:'Lady Wisdom', folly:'Lady Folly', teacher:'The Teacher',
    psalmist:'The Psalmist', zion:'Daughter Zion',
    bride:'The Bride', beloved:'The Beloved', friends:'The Friends',
    // Title-based names that conventionally take "The"
    rabshakeh:'The Rabshakeh', shunammite:'The Shunammite'
  };
  return labels[s] || (s.charAt(0).toUpperCase() + s.slice(1));
}

function _speakerChipClass(s) {
  if (s === 'jesus') return 'reader-speaker-chip--jesus';
  if (s === 'god')   return 'reader-speaker-chip--god';
  return 'reader-speaker-chip--named';
}

// INTENT: Rebuilds textEl's verse spans into a nested structure of headings, speaker
//   blocks, paragraphs, and thought breaks. Supports three new break-entry fields:
//   speaker (string) — groups consecutive same-speaker paragraphs under a labelled chip;
//   flags (string[]) — adds modifier classes like 'rhythmic' or 'enumerated';
//   break:false — injects a visual gap within the current speaker block without opening a
//   new paragraph section.
// CHANGE? If the break entry schema gains new fields, update _paraInfoAtVerse and the
//   breakEntry/thoughtBreak detection here. applyParagraphFormatting calls this function
//   directly; the DOM replacement at the end must stay or the result container class breaks.
// VERIFY: Load John 6 with paragraph view on — crowd/Jesus speaker chips should alternate
//   from v26. Load John 14 with a thought break — a blank line gap should appear. Load
//   any book without speaker fields (e.g. Psalms) — rendering must be identical to before.
function _restructureForParagraphs(textEl, paraData) {
  var items = [];
  Array.from(textEl.childNodes).forEach(function (node) {
    if (node.nodeType !== 1) return;
    if (node.classList.contains('reader-verse'))
      items.push({ type: 'verse', el: node, ch: +node.dataset.ch || 0, v: +node.dataset.v || 0 });
    else if (node.classList.contains('reader-chapter-break'))
      items.push({ type: 'chbreak', el: node });
  });
  if (!items.length) return;

  var newNodes       = [];
  var currentPara    = null;
  var currentBlock   = null;   // .reader-speaker-block <div>
  var currentSpeaker = null;
  var currentType    = null;
  var currentFlags   = [];
  var currentCh      = null;
  var chData         = null;

  function closePara() {
    if (!currentPara) return;
    (currentBlock || { appendChild: function (n) { newNodes.push(n); } }).appendChild(currentPara);
    currentPara = null;
  }
  function closeBlock() {
    if (!currentBlock) return;
    newNodes.push(currentBlock);
    currentBlock = null;
    currentSpeaker = null;
  }
  function openBlock(speaker) {
    var div  = document.createElement('div');
    div.className = 'reader-speaker-block';
    var chip = document.createElement('span');
    chip.className   = 'reader-speaker-chip ' + _speakerChipClass(speaker);
    chip.textContent = _formatSpeakerLabel(speaker);
    div.appendChild(chip);
    currentBlock   = div;
    currentSpeaker = speaker;
  }
  function openPara(type, flags) {
    var cls = 'reader-para reader-para--' + (type || 'narrative');
    if (flags && flags.length) flags.forEach(function (f) { cls += ' reader-para--flag-' + f; });
    currentPara  = document.createElement('p');
    currentPara.className = cls;
    currentType  = type  || 'narrative';
    currentFlags = flags || [];
  }

  items.forEach(function (item) {
    if (item.type === 'chbreak') {
      closePara(); closeBlock();
      newNodes.push(item.el);
      currentCh = null; chData = null;
      return;
    }

    if (item.ch !== currentCh) {
      currentCh = item.ch;
      chData    = paraData[String(item.ch)] || null;
    }

    var breaks   = (chData && chData.breaks)   || [];
    var headings = (chData && chData.headings)  || [];

    var breakEntry   = null;
    var thoughtBreak = false;
    var headingEntry = null;

    for (var b = 0; b < breaks.length; b++) {
      if (breaks[b].v === item.v) {
        if (breaks[b].break === false) thoughtBreak = true;
        else breakEntry = breaks[b];
      }
    }
    for (var h = 0; h < headings.length; h++) {
      if (headings[h].before === item.v) { headingEntry = headings[h]; break; }
    }

    // Thought break: inject a gap element within the current block, keep speaker context
    if (thoughtBreak && !breakEntry) {
      closePara();
      var tb = document.createElement('div');
      tb.className = 'reader-thought-break';
      (currentBlock || { appendChild: function (n) { newNodes.push(n); } }).appendChild(tb);
      openPara(currentType, currentFlags);
      currentPara.appendChild(item.el);
      return;
    }

    if (breakEntry) {
      var newType    = breakEntry.type    || 'narrative';
      var newSpeaker = breakEntry.speaker || null;
      var newFlags   = breakEntry.flags   || [];

      closePara();

      // Heading always closes the current speaker block
      if (headingEntry) {
        closeBlock();
        var hEl = document.createElement('h3');
        hEl.className   = 'reader-section-heading';
        hEl.textContent = headingEntry.text;
        newNodes.push(hEl);
      }

      if (newSpeaker) {
        // Open a new block only if speaker changed or no block exists
        if (newSpeaker !== currentSpeaker || !currentBlock) {
          if (!headingEntry) closeBlock();  // heading already closed it
          openBlock(newSpeaker);
        }
        // Same speaker continuing: no new block, chip hidden by CSS on non-first paras
      } else {
        if (!headingEntry) closeBlock();
      }

      openPara(newType, newFlags);
    } else if (!currentPara) {
      // Mid-chapter range start: infer covering type/speaker/flags
      var info = _paraInfoAtVerse(breaks, item.v);
      if (info.speaker && !currentBlock) openBlock(info.speaker);
      openPara(info.type, info.flags);
    }

    currentPara.appendChild(item.el);
  });

  closePara();
  closeBlock();

  var newContainer = document.createElement('div');
  newContainer.className = textEl.className + ' reader-result-group__text--para';
  newNodes.forEach(function (n) { newContainer.appendChild(n); });
  if (textEl.parentNode) textEl.parentNode.replaceChild(newContainer, textEl);
}

// Applies paragraph formatting to all result groups. Returns a Promise that
// resolves when all groups are restructured (data may need fetching).
export function applyParagraphFormatting(resultsEl, groups) {
  if (!resultsEl || !groups || !groups.length) return Promise.resolve();
  var domGroups = Array.from(resultsEl.querySelectorAll('.reader-result-group'));
  var tasks = domGroups.map(function (groupEl, gIdx) {
    var g = groups[gIdx];
    if (!g || !g.ref || !g.ref.bookId) return Promise.resolve();
    var textEl = groupEl.querySelector('.reader-result-group__text');
    if (!textEl) return Promise.resolve();
    return _loadParaData(g.ref.bookId).then(function (paraData) {
      if (paraData) _restructureForParagraphs(textEl, paraData);
    });
  });
  return Promise.all(tasks);
}

// ── Red / Purple letter ──────────────────────────────────────────────────────
// INTENT: Colours the words of Jesus red, phrase by phrase, and verses in which God speaks purple.
//   data/red-letter/<VERSION>.json holds { book: { ch: { v: 1 | [[start, end], ...] } } }: 1 = the whole
//   verse, otherwise character offsets into that version's verse text. A version without a file there
//   falls back to the whole-verse ranges in data/red-letter.json, which also hold God's words.
// CHANGE? Both files come from scripts/build-red-letter.py; rerun it when a version's text changes,
//   because the offsets count characters. Add a new version to _RED_PHRASES once its file exists.
//   Anything that adds text inside a verse span must match _NOT_VERSE_TEXT or offsets will slip.
// VERIFY: John 3 — Nicodemus's questions (vv. 4, 9) stay black; in v. 10 "said Jesus" is black between
//   two red phrases. Matt 3 — v17 "This is My beloved Son" is purple. Verse numbers stay gold.

var _RED_LETTER_URL   = _resolve('../../data/red-letter.json');
var _RED_PHRASES      = { BSB: 1, MSB: 1, LSV: 1, WEB: 1, KJV: 1, ASV: 1, 'HEB-GRK': 1 };
var _RED_PHRASES_URL  = _resolve('../../data/red-letter/');
var _NOT_VERSE_TEXT   = 'sup, button, .reader-verse__num, .reader-xref-note, .reader-echo-marker, .reader-interlinear-row';
var _redLetterFiles   = Object.create(null);   // url → Promise of the data, or of false when it failed

function _loadRedLetterFile(url) {
  if (!_redLetterFiles[url]) {
    _redLetterFiles[url] = fetch(url)
      .then(function (r) { if (!r.ok) throw new Error('no red-letter data'); return r.json(); })
      .catch(function () { delete _redLetterFiles[url]; return false; });
  }
  return _redLetterFiles[url];
}

function _inRedRanges(books, bookId, ch, v) {
  var ranges = books && books[bookId] && books[bookId][String(ch)];
  return !!ranges && ranges.some(function (r) { return v >= r[0] && v <= r[1]; });
}

// Wraps characters start–end of a verse's own text in <span class="reader-words--jesus">.
function _markWords(verseEl, spans) {
  var tw = document.createTreeWalker(verseEl, NodeFilter.SHOW_TEXT, null), nodes = [], pos = 0, n;
  while ((n = tw.nextNode())) {
    if (n.parentElement.closest(_NOT_VERSE_TEXT)) continue;
    nodes.push({ node: n, from: pos, to: pos + n.nodeValue.length });
    pos += n.nodeValue.length;
  }
  nodes.forEach(function (x) {
    // right to left, so the offsets of what is still to come stay true after each split
    spans.slice().reverse().forEach(function (s) {
      var a = Math.max(s[0], x.from) - x.from, b = Math.min(s[1], x.to) - x.from;
      if (a >= b) return;
      var part = x.node;
      if (b < part.nodeValue.length) part.splitText(b);
      if (a > 0) part = part.splitText(a);
      var w = document.createElement('span');
      w.className = 'reader-words--jesus';
      w.title = 'Words of Jesus';
      part.parentNode.insertBefore(w, part);
      w.appendChild(part);
    });
  });
}

// Adds reader-verse--jesus / --god to whole verses and marks the phrases of partly red ones.
export function applyRedLetter(resultsEl, version) {
  return Promise.all([
    _loadRedLetterFile(_RED_LETTER_URL),
    _RED_PHRASES[version] ? _loadRedLetterFile(_RED_PHRASES_URL + version + '.json') : false
  ]).then(function (res) {
    var ranges = res[0] || {}, phrases = res[1];
    if (!resultsEl) return;
    resultsEl.querySelectorAll('.reader-verse[data-book]').forEach(function (span) {
      if (span.hasAttribute('data-red')) return;
      span.setAttribute('data-red', '');
      var bookId = span.getAttribute('data-book').toLowerCase().replace(/\s+/g, '');
      var ch = parseInt(span.getAttribute('data-ch'), 10);
      var v  = parseInt(span.getAttribute('data-v'),  10);
      var red = phrases ? (((phrases[bookId] || {})[ch] || {})[v] || 0)
                        : (_inRedRanges(ranges.jesus, bookId, ch, v) ? 1 : 0);
      // AUD-21: the title is a non-colour cue for screen readers / hover (the visual non-colour
      // marker is the verse-number glyph in reader.css).
      if (red === 1) {
        span.classList.add('reader-verse--jesus');
        span.setAttribute('title', 'Words of Jesus');
      } else if (red) {
        span.classList.add('reader-verse--jesus-part');
        _markWords(span, red);
      } else if (_inRedRanges(ranges.god, bookId, ch, v)) {
        span.classList.add('reader-verse--god');
        span.setAttribute('title', 'Words of God');
      }
    });
  });
}

export function initParaViewToggle() {
  var browseBar = document.querySelector('.reader-browse-bar');
  if (!browseBar || document.getElementById('reader-para-btn')) return;

  var on  = isParaViewEnabled();
  var btn = document.createElement('button');
  btn.id        = 'reader-para-btn';
  btn.className = 'reader-para-btn' + (on ? ' reader-para-btn--on' : '');
  btn.type      = 'button';
  btn.textContent = '¶ Paragraphs';
  btn.setAttribute('aria-pressed', on ? 'true' : 'false');
  btn.title = 'Show paragraph breaks and section headings';

  // Paragraph view is a display option → it lives in the ⚙ View popover
  // (interlinear.js), not Study Tools. Fall back to inline if View isn't built.
  var viewPop = document.getElementById('reader-view-popover');
  if (viewPop) {
    viewPop.appendChild(btn);
  } else {
    var hint = browseBar.querySelector('.reader-browse-hint');
    browseBar.insertBefore(btn, hint || null);
  }

  btn.addEventListener('click', function () {
    on = !on;
    try { localStorage.setItem(_PARA_VIEW_KEY, on ? '1' : '0'); } catch (e) {}
    btn.classList.toggle('reader-para-btn--on', on);
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    if (window._readerLookupFn) window._readerLookupFn();
  });
}

/* reader-rail.js — per-chapter apparatus rail (Daylight increment 3).
 *
 * The Daylight direction keeps study markup always-on but pushes "everything
 * countable" toward an aggregate view. This module renders a small chip rail
 * at the head of every rendered chapter summarizing what the apparatus found —
 * cross-reference connections, synoptic parallels, tagged places, and saved
 * notes — with each chip wired to the existing feature control, so the rail is
 * an index onto the chapter, not a new feature surface.
 *
 * Deliberately zero-surgery: reader.js render internals are untouched. A
 * debounced MutationObserver on #reader-results (the same pattern the
 * chapter-completion tracker uses) rebuilds the rail after each render by
 * counting the markers already in the DOM:
 *   .reader-echo-marker  — connection chips injected by parallels.js
 *   .map-place           — place links tagged by places.js (idle/async, so a
 *                          late pass updates the count when tagging lands)
 *   notes                — read from the bsw_notes store for the current book
 *                          + chapter via window._readerNavState
 * Chip clicks .click() the existing toggle buttons (echoes, notes panel);
 * the places chip scrolls to the first tagged place.
 */
'use strict';

import { getNotesForChapter } from './storage.js';
import { emitDeskPlaces } from './desk-frame.js';
import { BOOK_ERA } from './reader-place.js';

var _observer = null;
var _debounce = null;
var _lastPlacesEmit = null;   // tagKey|count — re-emit only when either changes

function _navState() {
  return (typeof window !== 'undefined' && window._readerNavState) || null;
}

function _notesCountFor(nav) {
  if (!nav || !nav.bookId || !nav.ch) return 0;
  try { return getNotesForChapter(nav.bookId, nav.ch).length; } catch (e) { return 0; }
}

function _chip(label, count, title, onClick) {
  var b = document.createElement('button');
  b.className = 'reader-rail__chip';
  b.type = 'button';
  b.title = title;
  b.innerHTML = '<b>' + count + '</b>' + label;
  b.addEventListener('click', onClick);
  return b;
}

function _clickIfPresent(id) {
  var el = document.getElementById(id);
  if (el) el.click();
}

var _lastTagKey = null;

function _buildRail(results) {
  var old = results.querySelector('.reader-rail');
  if (old) old.remove();
  if (document.body.classList.contains('bsw-reader-mode')) { _lastTagKey = null; return; }   // "Just read"
  // A section search ("parables") lists passages, not a chapter: the chapter chips have nothing to act on,
  // and the rail arriving 350 ms after the list pushed it down (layout shift 0.064).
  if (results.querySelector('.reader-sections') && !results.querySelector('.reader-result-group')) return;

  // Heights audit fix G: the place layer never tagged scripture (places.js
  // _TARGETS covers intros/timelines/maps/topics only). Tag each freshly
  // rendered chapter exactly once, keyed on book|chapter — the tag mutations
  // re-trigger this observer, whose rebuild then counts them; the key check
  // stops the loop there. The container persists across chapters, so re-arm
  // autoTagPlacesIn's per-element guard before calling.
  var nav = _navState();
  var tagKey = nav && nav.bookId && nav.ch ? nav.bookId + '|' + nav.ch : null;
  if (tagKey && tagKey !== _lastTagKey && window.BibleUI && window.BibleUI.autoTagPlacesIn) {
    _lastTagKey = tagKey;
    results._placesTagged = false;
    window.BibleUI.autoTagPlacesIn(results);
  }

  var echoes = results.querySelectorAll('.reader-echo-marker').length;
  var places = results.querySelectorAll('.map-place').length;
  var notes  = _notesCountFor(_navState());

  // Desk linking: hand the chapter's tagged places to link-toggled maps
  // panels (no-op outside the Desk). Tag passes land asynchronously, so
  // re-emit whenever the chapter key OR the count changes.
  if (places && tagKey) {
    var emitKey = tagKey + '|' + places;
    if (emitKey !== _lastPlacesEmit) {
      _lastPlacesEmit = emitKey;
      var ids = [];
      var seenIds = {};
      results.querySelectorAll('.map-place[data-place-id]').forEach(function (a) {
        var id = a.getAttribute('data-place-id');
        if (id && !seenIds[id]) { seenIds[id] = 1; ids.push(id); }
      });
      var nav = _navState();
      // P17: linked maps panels auto-snap to the era map that fits the book
      // being read (John → NT Palestine) before drawing the chapter's places.
      emitDeskPlaces(tagKey.replace('|', ' '), ids, (nav && nav.bookId && BOOK_ERA[nav.bookId]) || null);
    }
  }

  // Tool chips render regardless; count chips only when nonzero.

  var rail = document.createElement('div');
  rail.className = 'reader-rail';
  rail.setAttribute('aria-label', 'Chapter apparatus');

  if (echoes) rail.appendChild(_chip('connections', echoes,
    'Verses with cross-reference connections — jump to the first',
    function () {
      var first = results.querySelector('.reader-echo-marker');
      if (first) { first.scrollIntoView({ block: 'center', behavior: 'smooth' }); }
    }));
  if (places) rail.appendChild(_chip('places', places,
    'Tagged places in this chapter — jump to the first',
    function () {
      var first = results.querySelector('.map-place');
      if (first) { first.scrollIntoView({ block: 'center', behavior: 'smooth' }); first.focus && first.focus(); }
    }));
  if (notes) rail.appendChild(_chip('notes', notes,
    'Your notes on this chapter — open the notes panel',
    function () { _clickIfPresent('reader-notes-panel-btn'); }));

  // Feature chips (Heights H2): the depth that used to hide inside the Study
  // Tools popover advertises itself at the chapter head. Each chip mirrors and
  // drives its existing toggle button, so the popover controls stay in sync.
  // INTENT (Step 4): 'study this chapter' leads on phones, where the reader's bar (and its Study this chapter
  //   button) is folded under Tools; reader.css hides this chip on wider screens, which show the button.
  [
    { id: 'reader-study-btn',        label: 'study this chapter', title: 'Passage Study: the outline, key words and your notes on this chapter', cls: 'reader-rail__chip--study' },
    { id: 'reader-comm-toggle',      label: 'commentary',  title: 'Toggle inline commentary (Matthew Henry, Barnes, JFB)' },
    { id: 'reader-interlinear-btn',  label: 'interlinear', title: 'Toggle the Greek/Hebrew interlinear view' },
    { id: 'reader-parallels-btn',    label: 'parallels',   title: 'Toggle synoptic parallel passages' }
  ].forEach(function (f) {
    var target = document.getElementById(f.id);
    if (!target) return;
    var on = target.getAttribute('aria-pressed') === 'true';
    var chip = document.createElement('button');
    chip.className = 'reader-rail__chip reader-rail__chip--tool' + (f.cls ? ' ' + f.cls : '') + (on ? ' reader-rail__chip--on' : '');
    chip.type = 'button';
    chip.title = f.title;
    chip.setAttribute('aria-pressed', on ? 'true' : 'false');
    chip.textContent = f.label;
    chip.addEventListener('click', function () {
      target.click();
      var nowOn = target.getAttribute('aria-pressed') === 'true';
      chip.classList.toggle('reader-rail__chip--on', nowOn);
      chip.setAttribute('aria-pressed', nowOn ? 'true' : 'false');
    });
    if (f.cls) rail.insertBefore(chip, rail.firstChild);   // the way into Passage Study leads the row
    else rail.appendChild(chip);
  });

  _placeRail(results, rail);
}

// Ahead of the chapter heading if we can find it, else prepend.
function _placeRail(results, rail) {
  var heading = results.querySelector('.reader-section-heading, h2');
  if (heading && heading.parentNode === results) {
    results.insertBefore(rail, heading.nextSibling);
  } else {
    results.insertBefore(rail, results.firstChild);
  }
}

// An empty rail of the rail's height, put where the rail will go when the chapter is drawn:
// the rail is built 350 ms after the text settles, and pushed the chapter down 40 px (layout
// shift 0.06). _buildRail removes it and puts the real rail in its place in one step.
export function reserveRail(results) {
  if (!results || results.querySelector('.reader-rail') || document.body.classList.contains('bsw-reader-mode')) return;
  var rail = document.createElement('div');
  rail.className = 'reader-rail reader-rail--pending';
  rail.setAttribute('aria-hidden', 'true');
  _placeRail(results, rail);
}

export function initReaderRail() {
  var results = document.getElementById('reader-results');
  if (!results || _observer) return;

  var observe = function () { _observer.observe(results, { childList: true, subtree: true }); };
  _observer = new MutationObserver(function () {
    clearTimeout(_debounce);
    _debounce = setTimeout(function () {
      // Disconnect while we mutate so our own rail insert never re-triggers.
      _observer.disconnect();
      _buildRail(results);
      observe();
    }, 350);
  });
  observe();
}

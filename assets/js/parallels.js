/* parallels.js — Echo connections inline in reader text */
'use strict';

import {
  READER_URL, getVersion, markVersionLang, loadBook, parseRef, escHtml, loadEchoes, _canonicalKey, _resolve
} from './core.js';
import { wireRefLinks } from './wire.js';
import { autoTagTermsWhenReady } from './terms.js';

// ── Echo toggle ──────────────────────────────────────────────────────────────
var _ECHO_KEY = 'bsw_echoes';
export function isEchoEnabled() { return localStorage.getItem(_ECHO_KEY) !== '0'; }
export function setEchoEnabled(on) {
  try { localStorage.setItem(_ECHO_KEY, on ? '1' : '0'); } catch (e) {}
}

// INTENT: Inject the ◉ Parallels button into the reader browse bar.
//   Toggling on/off re-runs markEchoVerses (which clears markers when disabled).
// CHANGE? The button insertion uses .reader-browse-hint as anchor; if that span
//   is removed from read/index.html, the button appends to end of browseBar instead.
// VERIFY: Load any chapter — button appears; click to toggle off — dots vanish;
//   click again — dots re-appear.
export function initEchoToggle() {
  var browseBar = document.querySelector('.reader-browse-bar');
  if (!browseBar || document.getElementById('reader-echoes-btn')) return;

  var on  = isEchoEnabled();
  var btn = document.createElement('button');
  btn.id        = 'reader-echoes-btn';
  btn.type      = 'button';
  btn.className = 'reader-echoes-btn' + (on ? ' reader-echoes-btn--on' : '');
  btn.setAttribute('aria-pressed', on ? 'true' : 'false');
  btn.title     = 'Show inline echo and connection links next to verses';
  btn.textContent = 'Connections';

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
    setEchoEnabled(on);
    btn.classList.toggle('reader-echoes-btn--on', on);
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    if (on) {
      // Re-run markers for the current passage
      if (typeof window._readerLookupFn === 'function') window._readerLookupFn();
      else markEchoVerses();
    } else {
      // Clear all existing markers without reloading
      var resultsEl = document.getElementById('reader-results');
      if (resultsEl) {
        resultsEl.querySelectorAll('.reader-verse--has-echo')
          .forEach(function (v) { v.classList.remove('reader-verse--has-echo'); });
        resultsEl.querySelectorAll('.reader-echo-marker')
          .forEach(function (m) { m.remove(); });
        resultsEl.querySelectorAll('.reader-echo-inline')
          .forEach(function (b) { b.remove(); });
      }
    }
  });
}

// The six connection types (Step 10). Older type names still map, so a stray entry renders.
// Map echo type → badge CSS modifier (controls colour).
var _ECHO_BADGE_CLASS = {
  'quote': 'quotation', 'allusion': 'allusion', 'fulfillment': 'fulfillment',
  'type': 'type', 'theme': 'theme', 'parallel': 'parallel',
  'citation': 'quotation', 'quotation': 'quotation', 'quotation-source': 'quotation',
  'allusion-source': 'allusion', 'prophecy-source': 'fulfillment',
  'typology': 'type', 'shadow': 'type', 'foreshadow': 'type', 'echo': 'theme', 'contrast': 'theme',
};
// INTENT: The badge names the link from the reader's verse to the target, so it depends on
//   which comes first in the Bible: Matthew 2:15 "Fulfills" Hosea 11:1, while Hosea 11:1 is
//   "Fulfilled in" Matthew 2:15. [label when the target comes earlier, when it comes later].
// VERIFY: Matthew 2 → v.15 chip shows "Fulfills Hosea 11:1"; Hosea 11 → v.1 shows "Fulfilled in".
var _ECHO_BADGE_LABEL = {
  quotation:   ['Quotes', 'Quoted in'],
  allusion:    ['Alludes to', 'Echoed in'],
  fulfillment: ['Fulfills', 'Fulfilled in'],
  type:        ['Foreshadowed in', 'Foreshadows'],
  theme:       ['Shares a theme with', 'Shares a theme with'],
  parallel:    ['Parallel', 'Parallel'],
};
// The chip says what the number counts ("3 links"), not a bare number (UX review mockup E).
function linksText(n) { return n + (n === 1 ? ' link' : ' links'); }

function _echoLabel(bClass, fromRef, target) {
  var pair = _ECHO_BADGE_LABEL[bClass] || _ECHO_BADGE_LABEL.allusion;
  var a = fromRef ? _canonicalKey(fromRef) : null, b = _canonicalKey(target);
  if (!a || a[0] === 999 || b[0] === 999) return pair[1];
  var later = (b[0] - a[0]) || (b[1] - a[1]) || (b[2] - a[2]);
  return later < 0 ? pair[0] : pair[1];
}
// INTENT (Step 10): New Testament quotations of the Old Testament, explained. data/ot-in-nt/
//   quotations.json is loaded once, the first time a quotation or fulfilment card opens, and
//   indexed by the New Testament verse; a card matches when its two passages are that entry's
//   New Testament verse and Old Testament chapter, whichever side the reader is on.
// VERIFY: Matthew 2 → v.6 chip → open the Micah 5:2 card: "How the New Testament uses this",
//   "Prophecy fulfilled", the Greek Old Testament line and the note.
var _QUOTE_KINDS = {
  'direct-predictive': 'Prophecy fulfilled', 'typological': 'Pattern fulfilled',
  'typological-predictive': 'Prophecy and pattern', 'applicational': 'Applied to a new situation',
  'scriptural-proof': 'Cited as Scripture'
};
var _quotes = null;
function _loadQuotes() {
  if (!_quotes) {
    _quotes = fetch(_resolve('../../data/ot-in-nt/quotations.json'))
      .then(function (r) { return r.ok ? r.json() : []; })
      .then(function (arr) {
        var idx = Object.create(null);
        (arr || []).forEach(function (q) {
          var n = parseRef(q.nt_ref), o = parseRef(q.ot_ref);
          if (!n || !o) return;
          var k = n.bookId + ':' + n.ch + ':' + n.v;
          (idx[k] = idx[k] || []).push({ q: q, ot: o.bookId + ':' + o.ch });
        });
        return idx;
      })
      .catch(function () { return Object.create(null); });
  }
  return _quotes;
}
function _findQuote(idx, a, b) {
  var pa = parseRef(a), pb = parseRef(b);
  if (!pa || !pb) return null;
  var pairs = [[pa, pb], [pb, pa]];
  for (var i = 0; i < pairs.length; i++) {
    var nt = pairs[i][0], ot = pairs[i][1];
    var list = idx[nt.bookId + ':' + nt.ch + ':' + nt.v] || [];
    for (var j = 0; j < list.length; j++) if (list[j].ot === ot.bookId + ':' + ot.ch) return list[j].q;
  }
  return null;
}
function _quoteHtml(q) {
  var kind = _QUOTE_KINDS[q.fulfillment_type] || '';
  var h = '<div class="reader-echo-quote"><div class="reader-echo-quote__head">How the New Testament uses this' +
    (kind ? ' <span class="reader-echo-quote__kind">' + escHtml(kind) + '</span>' : '') +
    (q.drafted ? ' <span class="src-badge src-badge--ai" title="Drafted with a local AI model, then checked">AI-assisted</span>' : '') +
    '</div>';
  if (q.lxx_english) {
    h += '<p class="reader-echo-quote__lxx"><span class="reader-echo-quote__label">The Greek Old Testament' +
      (q.lxx_ref ? ' (' + escHtml(q.lxx_ref) + ')' : '') + ', Brenton\u2019s English:</span> ' + escHtml(q.lxx_english) + '</p>';
  }
  if (q.mt_hebrew || q.lxx_greek || q.nt_greek) {
    h += '<dl class="reader-echo-quote__orig">' +
      (q.mt_hebrew ? '<dt>Hebrew</dt><dd lang="he" dir="rtl">' + escHtml(q.mt_hebrew) + '</dd>' : '') +
      (q.lxx_greek ? '<dt>Greek Old Testament</dt><dd lang="grc">' + escHtml(q.lxx_greek) + '</dd>' : '') +
      (q.nt_greek ? '<dt>New Testament Greek</dt><dd lang="grc">' + escHtml(q.nt_greek) + '</dd>' : '') + '</dl>';
  }
  (q.key_differences || []).forEach(function (d) {
    h += '<p class="reader-echo-quote__diff"><span class="reader-echo-quote__word">' + escHtml(d.word || '') + '</span> ' + escHtml(d.note || '') + '</p>';
  });
  if (q.interpretation_note) h += '<p class="reader-echo-quote__note">' + escHtml(q.interpretation_note) + '</p>';
  return h + '</div>';
}

// Notes are our own data and carry <a class="ref" data-ref> and <em>; keep only those tags.
function _noteHtml(note) {
  var keep = [];
  var safe = String(note).replace(/<a class="ref" data-ref="([^"<>]*)">([^<]*)<\/a>|<em>([^<]*)<\/em>/g,
    function (m, ref, text, em) {
      keep.push(ref != null
        ? '<a class="ref" data-ref="' + escHtml(ref) + '">' + escHtml(text) + '</a>'
        : '<em>' + escHtml(em) + '</em>');
      return '\u0000' + (keep.length - 1) + '\u0000';
    });
  safe = escHtml(safe.replace(/<[^>]*>/g, ''));
  return safe.replace(/\u0000(\d+)\u0000/g, function (m, i) { return keep[+i]; });
}

// INTENT: Fetch echoes for the current passage and mark verses with inline dot
//   markers. Called from reader.js doLookup on every navigation. Reads
//   window._readerGroups to know which (bookId, ch) pairs are on screen.
// VERIFY: Navigate to Romans 8 — verses with echoes should show a small dot
//   marker; clicking it expands an inline card with badge, target ref, and
//   verse text. Navigate to another chapter — markers clear and refresh.
// ── Connections chips drawn with the text ───────────────────────────────────
// INTENT: /assets/echo-counts.json (tools/build-assets.mjs) gives each verse's number of echoes,
//   so the chips are in the chapter when it is first drawn. markEchoVerses() later replaces each
//   with the full chip (same size, so nothing moves) once the book's echo file is in.
// VERIFY: open /read/?ref=John+3 with a slow network: the 🔗 chips are there with the first text.
var _echoCounts = null, _echoCountsP = null;
export function loadEchoCounts() {
  if (!_echoCountsP) {
    _echoCountsP = fetch(_resolve('../echo-counts.json'))
      .then(function (r) { return r.ok ? r.json() : null; })
      .catch(function () { return null; })
      .then(function (d) { _echoCounts = d; return d; });
  }
  return _echoCountsP;
}

// Returns true when the chips were drawn from the counts (the full file then waits for a press).
export function placeEchoCounts(resultsEl) {
  if (!resultsEl || !_echoCounts || !isEchoEnabled()) return false;
  var idOf = {};
  (window._readerGroups || []).forEach(function (g) {
    if (g && g.ref && g.ref.bookId) { idOf[g.ref.bookName] = g.ref.bookId; idOf[g.ref.bookId] = g.ref.bookId; }
  });
  resultsEl.querySelectorAll('.reader-verse[data-book][data-ch][data-v]').forEach(function (verse) {
    if (verse.querySelector('.reader-echo-marker')) return;
    var id = idOf[verse.getAttribute('data-book')];
    var n = id && ((_echoCounts[id] || {})[verse.getAttribute('data-ch')] || {})[verse.getAttribute('data-v')];
    if (!n) return;
    verse.classList.add('reader-verse--has-echo');
    var marker = document.createElement('button');
    marker.className = 'reader-echo-marker';
    marker.type = 'button';
    marker.setAttribute('aria-expanded', 'false');
    marker.setAttribute('aria-label', 'Connections: ' + n + ' for ' +
      ((verse.getAttribute('data-book') || '') + ' ' + verse.getAttribute('data-ch') + ':' + verse.getAttribute('data-v')).trim());
    marker.innerHTML = '<span class="reader-echo-marker__icon" aria-hidden="true">🔗</span>' +
      '<span class="reader-echo-marker__count" aria-hidden="true">' + linksText(n) + '</span>';
    // Pressed before the full chip is in: load it now, then open this verse's.
    marker.addEventListener('click', function () {
      var ch = verse.getAttribute('data-ch'), v = verse.getAttribute('data-v');
      markEchoVerses(function () {
        var full = resultsEl.querySelector('.reader-verse[data-ch="' + ch + '"][data-v="' + v + '"] .reader-echo-marker');
        if (full && full !== marker) full.click();
      });
    });
    verse.appendChild(marker);
  });
  return true;
}

var _echoMarked = null;
export function markEchoVerses(after) {
  // One load per chapter: a press on a chip drawn from the counts may come before the idle call.
  var key = JSON.stringify((window._readerGroups || []).map(function (g) { return g && g.ref && [g.ref.bookId, g.ref.ch, g.ref.endCh]; }));
  if (_echoMarked && _echoMarked.key === key && !_echoMarked.done) {   // already loading: share it
    if (after) _echoMarked.p.then(after);
    return;
  }
  var run = { key: key, done: false };
  run.p = new Promise(function (res) { _markEchoAll(function () { run.done = true; res(); }); });
  _echoMarked = run;
  if (after) run.p.then(after);
}

function _markEchoAll(done) {
  if (!isEchoEnabled()) { done(); return; }
  var groups = window._readerGroups;
  if (!groups || !groups.length) { done(); return; }

  var bookChMap = Object.create(null);
  groups.forEach(function (g) {
    var ref = g && g.ref;
    if (!ref || !ref.bookId) return;
    if (!bookChMap[ref.bookId]) bookChMap[ref.bookId] = [];
    var startCh = ref.ch || 1;
    var endCh   = ref.endCh ? Math.min(ref.endCh, startCh + 29) : startCh;
    for (var c = startCh; c <= endCh; c++) {
      if (bookChMap[ref.bookId].indexOf(c) === -1) bookChMap[ref.bookId].push(c);
    }
  });

  var bookIds = Object.keys(bookChMap);
  if (!bookIds.length) { done(); return; }

  Promise.all(bookIds.map(function (bookId) {
    return loadEchoes(bookId).then(function (data) { return { bookId: bookId, data: data }; });
  })).then(function (results) {
    var allEntries = [];
    results.forEach(function (r) {
      var echoData = r.data;
      if (!echoData) return;
      (bookChMap[r.bookId] || []).forEach(function (ch) {
        var chData = echoData[String(ch)];
        if (!chData) return;
        Object.keys(chData).forEach(function (v) {
          var entries = chData[v];
          if (!Array.isArray(entries)) return;
          entries.forEach(function (entry) {
            if (!entry.target) return;
            allEntries.push({ v: parseInt(v, 10), ch: ch, bookId: r.bookId, entry: entry });
          });
        });
      });
    });
    allEntries.sort(function (a, b) { return a.ch !== b.ch ? a.ch - b.ch : a.v - b.v; });
    _markEchoVerses(allEntries);
    done();
  }).catch(function () { done(); });
}

function _markEchoVerses(allEntries) {
  var resultsEl = document.getElementById('reader-results');
  if (!resultsEl) return;

  // Clear previous markers and inline blocks
  resultsEl.querySelectorAll('.reader-verse--has-echo')
    .forEach(function (v) { v.classList.remove('reader-verse--has-echo'); });
  resultsEl.querySelectorAll('.reader-echo-marker')
    .forEach(function (m) { m.remove(); });
  resultsEl.querySelectorAll('.reader-echo-inline')
    .forEach(function (b) { b.remove(); });

  // Group entries by ch:v so each verse gets one marker showing all its echoes
  var byVerse = Object.create(null);
  allEntries.forEach(function (item) {
    var key = item.ch + ':' + item.v;
    if (!byVerse[key]) byVerse[key] = [];
    byVerse[key].push(item);
  });

  Object.keys(byVerse).forEach(function (key) {
    var items = byVerse[key];
    var parts = key.split(':');
    var ch = parts[0], v = parts[1];

    resultsEl.querySelectorAll('.reader-verse[data-v="' + v + '"][data-ch="' + ch + '"]')
      .forEach(function (verse) {
        verse.classList.add('reader-verse--has-echo');

        var verseRef = ((verse.getAttribute('data-book') || '') + ' ' + ch + ':' + v).trim();

        // INTENT: a high-visibility chip (link glyph + count) makes echo/connection
        //   presence obvious at a glance; the active-verse highlight (toggled below)
        //   plus the panel's "Connections for {ref}" header make it unambiguous which
        //   verse a given marker and its open panel belong to.
        // CHANGE? Styling lives in reader.css: .reader-echo-marker (chip),
        //   .reader-verse--echo-active (open-verse highlight), .reader-echo-inline__head.
        // VERIFY: Toggle "◉ Connections" on a chapter with echoes (e.g. Matthew 1) — each
        //   marked verse shows a gold link-count chip; click one and that verse highlights
        //   and the panel header names the verse.
        var marker = document.createElement('button');
        marker.className = 'reader-echo-marker';
        marker.type = 'button';
        marker.setAttribute('aria-expanded', 'false');
        marker.setAttribute('aria-label',
          'Connections: ' + items.length + ' for ' + verseRef);
        marker.innerHTML =
          '<span class="reader-echo-marker__icon" aria-hidden="true">🔗</span>' +
          '<span class="reader-echo-marker__count" aria-hidden="true">' + linksText(items.length) + '</span>';
        verse.appendChild(marker);

        var inlineBlock = document.createElement('div');
        inlineBlock.className = 'reader-echo-inline';
        inlineBlock.hidden = true;
        if (verse.nextSibling) {
          verse.parentNode.insertBefore(inlineBlock, verse.nextSibling);
        } else {
          verse.parentNode.appendChild(inlineBlock);
        }

        var built = false;
        marker.addEventListener('click', function (e) {
          e.stopPropagation();
          var expanded = marker.getAttribute('aria-expanded') === 'true';
          marker.setAttribute('aria-expanded', String(!expanded));
          marker.classList.toggle('reader-echo-marker--open', !expanded);
          verse.classList.toggle('reader-verse--echo-active', !expanded);
          inlineBlock.hidden = expanded;
          if (!expanded && !built) {
            built = true;
            _buildInlineCards(items, inlineBlock, verseRef);
          }
        });
      });
  });
}

// Build compact echo cards inside an inline expansion block.
// Reuses badge/card styles from echo-card without the v. prefix (redundant
// when the block is anchored to a specific verse).
function _buildInlineCards(items, container, verseRef) {
  var frag = document.createDocumentFragment();
  if (verseRef) {
    var head = document.createElement('div');
    head.className = 'reader-echo-inline__head';
    head.innerHTML =
      '<span class="reader-echo-inline__icon" aria-hidden="true">🔗</span>' +
      'Connections for <strong>' + escHtml(verseRef) + '</strong>';
    frag.appendChild(head);
  }
  items.forEach(function (item, idx) {
    var entry  = item.entry;
    var type   = entry.type || 'allusion';
    var bClass = _ECHO_BADGE_CLASS[type] || 'allusion';
    var bLabel = _echoLabel(bClass, verseRef || item.ref || '', entry.target || '');
    var note   = entry.note   || '';
    var target = entry.target || '';
    var bodyId = 'echo-il-' + item.ch + '-' + item.v + '-' + idx;

    var card = document.createElement('div');
    card.className = 'reader-echo-card';
    card.setAttribute('data-echo-v',    String(item.v));
    card.setAttribute('data-echo-ch',   String(item.ch));
    card.setAttribute('data-echo-type', bClass);

    var toggle = document.createElement('button');
    toggle.className = 'reader-echo-card__toggle';
    toggle.setAttribute('aria-expanded', 'false');
    toggle.setAttribute('aria-controls', bodyId);
    toggle.innerHTML =
      '<span class="reader-echo-card__badge reader-echo-card__badge--' + escHtml(bClass) + '">' + escHtml(bLabel) + '</span>' +
      '<span class="reader-echo-card__target" title="' + escHtml(target) + '">' + escHtml(target) + '</span>' +
      '<span class="reader-echo-card__chevron" aria-hidden="true">&#9654;</span>';

    var body = document.createElement('div');
    body.className = 'reader-echo-card__body';
    body.id = bodyId;
    body.hidden = true;

    // INTENT (Step 10): an opened connection shows both passages side by side, this verse
    //   on the left and the linked passage on the right (stacked on a phone).
    // VERIFY: Matthew 2 → v.15 chip → open "Fulfills Hosea 11:1": Matthew 2:15 | Hosea 11:1.
    var pair = document.createElement('div');
    pair.className = 'reader-echo-pair';
    var fromBlock = null;
    if (verseRef) {
      var fromCol = document.createElement('div');
      fromCol.className = 'reader-echo-pair__col';
      fromCol.innerHTML = '<div class="reader-echo-pair__ref">' + escHtml(verseRef) + '</div>';
      fromBlock = document.createElement('div');
      fromBlock.className = 'reader-echo-card__verse';
      fromCol.appendChild(fromBlock);
      pair.appendChild(fromCol);
    }
    var toCol = document.createElement('div');
    toCol.className = 'reader-echo-pair__col';
    toCol.innerHTML = '<div class="reader-echo-pair__ref">' + escHtml(target) + '</div>';
    var verseBlock = document.createElement('div');
    verseBlock.className = 'reader-echo-card__verse';
    toCol.appendChild(verseBlock);
    pair.appendChild(toCol);
    body.appendChild(pair);

    String(note).split(/\n\n+/).forEach(function (para) {
      if (!para.trim()) return;
      var noteEl = document.createElement('p');
      noteEl.className = 'reader-echo-card__note';
      noteEl.lang = 'en'; noteEl.dir = 'ltr';   // the note is English even beside an Arabic verse
      noteEl.innerHTML = _noteHtml(para);
      body.appendChild(noteEl);
    });

    var readLink = document.createElement('a');
    readLink.className = 'reader-echo-card__read';
    readLink.href = READER_URL + '?ref=' + encodeURIComponent(target);
    readLink.textContent = 'Read ' + target + ' →';
    body.appendChild(readLink);

    var textLoaded = false;
    toggle.addEventListener('click', function () {
      var expanded = toggle.getAttribute('aria-expanded') === 'true';
      toggle.setAttribute('aria-expanded', !expanded ? 'true' : 'false');
      body.hidden = expanded;
      card.classList.toggle('reader-echo-card--expanded', !expanded);
      if (!expanded && !textLoaded) {
        textLoaded = true;
        _loadEchoText(target, getVersion(), verseBlock);
        if (fromBlock) _loadEchoText(verseRef, getVersion(), fromBlock);
        if (verseRef && (bClass === 'quotation' || bClass === 'fulfillment')) {
          _loadQuotes().then(function (idx) {
            var q = _findQuote(idx, verseRef, target);
            if (!q || body.querySelector('.reader-echo-quote')) return;
            var wrap = document.createElement('div');
            wrap.innerHTML = _quoteHtml(q);
            body.insertBefore(wrap.firstChild, pair.nextSibling);
          });
        }
      }
    });

    card.appendChild(toggle);
    card.appendChild(body);
    frag.appendChild(card);
  });
  container.appendChild(frag);
  wireRefLinks(container);
}

// INTENT: Render echo "connection" cards grouped by verse into an arbitrary container,
//   reusing the reader's exact inline-card UI (badge + collapsible target + on-demand verse
//   text). The Passage Study Desk calls this so its Connections section is identical to the
//   reader's, except annotated per-verse ("Connections for {book ch:v}") and collapsed.
// CHANGE? entries shape: [{book, ch, v, entry:{type,target,note}}]. Delegates to
//   _buildInlineCards (one head + cards per verse); if that signature changes, update here.
//   Caller owns the container (clear it before re-rendering a new passage).
// VERIFY: Open the study desk on Matthew 1 with echoes present — the Connections section
//   shows a "Connections for Matthew 1:1" head and the same expandable cards as the reader.
export function renderEchoCardsGrouped(entries, container) {
  if (!entries || !entries.length) return false;
  var byVerse = Object.create(null), order = [];
  entries.forEach(function (it) {
    var k = it.ch + ':' + it.v;
    if (!byVerse[k]) { byVerse[k] = []; order.push(k); }
    byVerse[k].push(it);
  });
  order.sort(function (a, b) {
    var pa = a.split(':'), pb = b.split(':');
    return (pa[0] - pb[0]) || (pa[1] - pb[1]);
  });
  order.forEach(function (k) {
    var items = byVerse[k];
    var first = items[0];
    var verseRef = ((first.book || '') + ' ' + first.ch + ':' + first.v).trim();
    _buildInlineCards(items, container, verseRef);
  });
  return true;
}

var _PARALLEL_PAGE_SIZE = 5;

// Fetch verse text for an echo card body and render it. Paginates when the
// verse range exceeds _PARALLEL_PAGE_SIZE; loadBook() caches the full chapter.
function _loadEchoText(ref, version, container, page) {
  page = page || 0;
  var parsed = parseRef(ref);
  if (!parsed) { container.innerHTML = ''; return; }
  loadBook(version, parsed.bookId).then(function (chapters) {
    if (!chapters) {
      container.innerHTML = '<p class="reader-parallel-empty">Not available.</p>';
      return;
    }
    var ch     = chapters[String(parsed.ch)];
    var startV = parseInt(parsed.v, 10);
    var endV   = parsed.endV ? parseInt(parsed.endV, 10) : startV;

    var allVerses = ch
      ? Object.keys(ch).map(Number)
          .filter(function (n) { return n >= startV && n <= endV; })
          .sort(function (a, b) { return a - b; })
      : [];

    var totalPages = Math.max(1, Math.ceil(allVerses.length / _PARALLEL_PAGE_SIZE));
    page = Math.max(0, Math.min(page, totalPages - 1));
    var pageVerses = allVerses.slice(page * _PARALLEL_PAGE_SIZE, (page + 1) * _PARALLEL_PAGE_SIZE);

    var parts = pageVerses.map(function (vNum) {
      return '<sup class="reader-verse__num">' + vNum + '</sup>' + escHtml(ch[String(vNum)]);
    });

    var textHtml = parts.length
      ? '<p class="reader-parallel-text">' + parts.join(' ') + '</p>'
      : '<p class="reader-parallel-empty">Not available in this version.</p>';

    var navHtml = '';
    if (totalPages > 1 && pageVerses.length) {
      var firstV = pageVerses[0];
      var lastV  = pageVerses[pageVerses.length - 1];
      var info   = 'vv. ' + firstV + (lastV !== firstV ? '–' + lastV : '');
      navHtml = '<div class="reader-parallel-pager">' +
        (page > 0
          ? '<button class="reader-parallel-pager__btn" data-page="' + (page - 1) + '">← Prev</button>'
          : '<span class="reader-parallel-pager__spacer"></span>') +
        '<span class="reader-parallel-pager__info">' + info + '</span>' +
        (page < totalPages - 1
          ? '<button class="reader-parallel-pager__btn" data-page="' + (page + 1) + '">Next →</button>'
          : '<span class="reader-parallel-pager__spacer"></span>') +
        '</div>';
    }

    container.innerHTML = textHtml + navHtml;
    markVersionLang(container.querySelector('.reader-parallel-text'), version, parsed.bookId);
    if (parts.length) autoTagTermsWhenReady(container);

    container.querySelectorAll('.reader-parallel-pager__btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        _loadEchoText(ref, version, container, parseInt(btn.getAttribute('data-page'), 10));
      });
    });
  }).catch(function () {
    container.innerHTML = '<p class="reader-parallel-empty">Could not load.</p>';
  });
}

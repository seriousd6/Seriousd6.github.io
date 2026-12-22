/* bible-notes.js — A reader's own marks on words in the Bible reader (markup.js does the work).
 *
 * A mark belongs to a book, chapter, verses and version: the words are painted only where that version is shown.
 * In another version the verse number is underlined instead, because its words are different ones.
 * The two-version table (reader.js injectComparePanel) works the same way: each column's cells carry data-ver,
 * a mark is painted in the column of its version and made in the version of the column the words were chosen in.
 * "Just read" (body.bsw-reader-mode) shows the text alone: nothing is painted there and the menu stays away.
 * CHANGE? This needs .reader-verse or .reader-compare-cell with [data-book][data-ch][data-v] from reader.js, where
 *   data-book is the book's name; a table cell also has data-ver.
 * VERIFY: node tools/check-pages.mjs --notes  ("Marking words in the Bible")
 */
'use strict';

import * as db from './notes-db.js';
import { getVersion, metaBooks } from './core.js';
import { initMarkup, jumpTo } from './markup.js';
import { loadReaderPanelContent } from './reader.js';

var SKIP = 'sup, .reader-echo-marker, .reader-xref-note, [class*="il-"]';
var _root = null, _wanted = '';
var VERSES = '.reader-verse[data-v], .reader-compare-cell[data-v]';

function _plain() { return document.body.classList.contains('bsw-reader-mode'); }
function _ver(v) { return v.dataset.ver || getVersion(); }   // a table cell's own version, else the reader's
function _verses(name, ch) {
  return Array.prototype.filter.call(_root.querySelectorAll(VERSES), function (v) { return v.dataset.book === name && +v.dataset.ch === +ch; });
}
// True when the selection covers some words of the verse, not only its number or the space after it.
function _covers(range, verse) {
  if (!range.intersectsNode(verse)) return false;
  var w = document.createTreeWalker(verse, NodeFilter.SHOW_TEXT), n;
  while ((n = w.nextNode())) {
    if (n.parentElement.closest(SKIP) || !range.intersectsNode(n)) continue;
    if (n.nodeValue.slice(n === range.startContainer ? range.startOffset : 0, n === range.endContainer ? range.endOffset : undefined).trim()) return true;
  }
  return false;
}
function _unitAt(node, range) {
  if (_plain()) return null;
  var all = Array.prototype.filter.call(_root.querySelectorAll(VERSES), function (v) { return _covers(range, v); }), a = all[0];
  if (!a) return null;
  var els = all.filter(function (v) { return v.dataset.book === a.dataset.book && v.dataset.ch === a.dataset.ch && _ver(v) === _ver(a); });   // one chapter and one column at a time
  var book = metaBooks && metaBooks.find(function (b) { return b.name === a.dataset.book; });
  return { els: els, src: { t: 'b', book: book ? book.id : '', name: a.dataset.book, ch: +a.dataset.ch, v: +a.dataset.v, endV: +els[els.length - 1].dataset.v, ver: _ver(a) } };
}
function _units() {
  if (_plain()) return [];
  var out = [];
  _root.querySelectorAll('.nb-elsewhere').forEach(function (n) { n.classList.remove('nb-elsewhere'); n.removeAttribute('title'); });
  db.marks().forEach(function (m) {
    var s = m.src; if (!s || s.t !== 'b') return;
    var els = _verses(s.name, s.ch).filter(function (v) { return +v.dataset.v >= s.v && +v.dataset.v <= (s.endV || s.v); });
    if (!els.length) return;
    var mine = els.filter(function (v) { return _ver(v) === s.ver; });
    if (mine.length) { out.push({ els: mine, marks: [m] }); return; }
    // Not shown here: underline the first verse number in each column instead.
    var seen = {};
    els.forEach(function (v) {
      var k = _ver(v), num = v.querySelector('.reader-verse__num'); if (seen[k] || !num) return; seen[k] = 1;
      num.classList.add('nb-elsewhere'); num.title = 'You marked words of this verse in the ' + s.ver;
    });
  });
  return out;
}

export function initBibleNotes() {
  _root = document.getElementById('reader-results'); if (!_root) return;
  // Keep the notes panel beside the text up to date, but never under a note being written in it.
  db.onChange(function () {
    var st = window._readerNavState, box = document.querySelector('#reader-panel-notes textarea');
    if (st && !(box && box.value.trim())) loadReaderPanelContent({ bookId: st.bookId, bookName: st.bookName, ch: st.ch, v: 1, endCh: st.ch, endV: 9999, display: st.bookName + ' ' + st.ch });
  });
  if (location.hash.slice(0, 3) === '#m_') _wanted = location.hash.slice(1);
  initMarkup({ root: _root, skip: SKIP, unitAt: _unitAt, units: _units,
    painted: function () { if (_wanted && jumpTo(_wanted)) _wanted = ''; } });   // the text comes after the page, so this waits for it
}

/* lib-notes.js — A reader's own marks in a Library work: marking words, saving a place, and the list of both.
 * lib-reader.js puts the work's id, title and author on #lib-reader-content and the section number and heading
 * on every .lr-section; this file needs nothing else from it, apart from showMark() for a long section's pages. */
'use strict';

import * as db from './notes-db.js';
import { initMarkup, jumpTo, linkOf, openEditor, say } from './markup.js';
import { showMark } from './lib-reader.js';

var _root = null;

function _work() { return _root.dataset.doc; }
function _mine() { return db.marks().filter(function (m) { return m.src && m.src.t === 'l' && m.src.work === _work(); }); }
function _src(sec) {
  return { t: 'l', work: _work(), title: _root.dataset.title, author: _root.dataset.author || '', sec: +sec.dataset.sec, heading: sec.dataset.heading || '' };
}
// A work that was divided anew keeps its headings more often than its numbers, so either will do.
function _belongs(m, sec) { return m.src.sec === +sec.dataset.sec || (!!m.src.heading && m.src.heading === sec.dataset.heading); }

function _list() {
  var box = document.getElementById('nb-here'); if (!box) return;
  var all = _mine().sort(function (a, b) { return (a.src.sec - b.src.sec) || ((a.start || 0) - (b.start || 0)); }), ol = box.querySelector('ol');
  box.querySelector('summary').textContent = 'Your notes in this work (' + all.length + ')';
  box.hidden = !all.length; ol.textContent = '';
  all.forEach(function (m) {
    var li = document.createElement('li'), a = document.createElement('a'), words = (m.quote || '').replace(/\s+/g, ' ');
    a.href = linkOf(m); a.className = 'nb-here__a';
    a.textContent = (m.what === 'place' ? 'Saved place: ' : '') + (words.length > 110 ? words.slice(0, 110) + '\u2026' : words);
    var dot = document.createElement('span'); dot.className = 'nb-dot nb-dot--' + (m.color || 'none'); dot.setAttribute('aria-hidden', 'true');
    a.prepend(dot);
    a.addEventListener('click', function (e) { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); _open(m); });
    li.append(a);
    if (m.src.heading) { var h = document.createElement('span'); h.className = 'nb-here__sec'; h.textContent = m.src.heading; li.append(h); }
    if (m.note) { var p = document.createElement('p'); p.className = 'nb-here__note'; p.textContent = m.note; li.append(p); }
    ol.append(li);
  });
}
function _open(m) {
  if (jumpTo(m.id)) return;
  showMark(m);
  setTimeout(function () { if (!jumpTo(m.id)) say('These words are no longer in this work. Your note and the words you marked are kept in My Study.'); }, 350);
}

// Save the place: the first block of text that is in view. Works are not all made of <p>: a confession's articles are <div>s.
function _savePlace() {
  var p = Array.prototype.find.call(_root.querySelectorAll('.lr-section p, .lr-section li, .lr-section blockquote, .lr-section div'), function (x) { return !x.querySelector('p, li, div, blockquote') && !x.closest('.lr-subpager') && x.getBoundingClientRect().bottom > 120 && x.textContent.trim().length > 20; });
  if (!p) return;
  var words = p.textContent.trim().replace(/\s+/g, ' ').split(' ').slice(0, 12).join(' ');
  var m = { id: db.newId('m_'), what: 'place', src: _src(p.closest('.lr-section')), quote: words, before: '', after: '', start: 0, color: '', note: '', tags: [] };
  db.save(m); say('Your place is saved.', 'Add a note', function () { openEditor(m.id, true); });
}

export function initLibNotes() {
  _root = document.getElementById('lib-reader-content'); if (!_root || !_work()) return;
  var header = document.getElementById('lib-reader-header');
  if (header) {
    var bar = document.createElement('div'); bar.className = 'nb-bar';
    bar.innerHTML = '<button type="button" class="nb-menu__btn" id="nb-place">Save my place</button><span class="nb-tip">Select any words to highlight, note or save them.</span>' +
      '<details class="nb-here" id="nb-here" hidden><summary></summary><ol></ol></details>';
    header.append(bar); bar.querySelector('#nb-place').addEventListener('click', _savePlace);
  }
  initMarkup({
    root: _root, skip: 'sup, .lib-fn-ref, .lr-subpager, .lr-pager, .lr-tab-bar, .lib-mark-row',
    unitAt: function (node) { var s = node.closest('.lr-section') ; return s ? { els: [s], src: _src(s) } : null; },
    units: function () { var all = _mine(); return Array.prototype.map.call(_root.querySelectorAll('.lr-section'), function (s) { return { els: [s], marks: all.filter(function (m) { return _belongs(m, s); }) }; }); },
    painted: _list
  }).then(function () {
    var m = location.hash.slice(0, 3) === '#m_' && db.item(location.hash.slice(1));
    if (m) _open(m);
  });
}

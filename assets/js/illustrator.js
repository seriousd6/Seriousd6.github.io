/* illustrator.js — The Biblical Illustrator in its own drawer (opened by its own button) */
'use strict';

// INTENT: Exell's Biblical Illustrator is an anthology: ~71,000 titled extracts, up to 2 MB of
//   text for one chapter. It is not one commentator's voice, so it is NOT a COMMENTARY_SOURCES
//   entry and never joins the Cloud of Witnesses. A button beside each commentary picker opens
//   this drawer: the chapter's extracts as a list of titles with the preacher named, each opening
//   to its text. Nothing is fetched until the button is pressed (data/illustrator/index.json,
//   then one gzip file per chapter: scripts/import-illustrator.py writes and checks them).
// CHANGE? An extract's text enters the page only when it is opened — Romans 8 would otherwise
//   put 2 MB of HTML in the DOM. The drawer sits UNDER the verse modal (z-index 9050 < 9100) so
//   a verse link inside an extract opens on top; _onKey leaves Escape to the modal while it is up.
// VERIFY: /read/ → Romans 8 → Commentary → "Biblical Illustrator": the list opens with a count;
//   "All things work together for good…" under 8:28 opens T. Chalmers's text; typing "spurgeon"
//   narrows the list; Escape closes and focus returns to the button.

import { escHtml, _resolve, metaBooks, readGzJson } from './core.js';
import { wireRefLinks } from './wire.js';

var ILL_URL = _resolve('../../data/illustrator/');
var _index = null;        // promise of index.json
var _chapters = {};       // "book:ch" → promise of rows
var _root = null, _opener = null, _rows = null, _at = null;

function _loadIndex() {
  if (!_index) {
    _index = fetch(ILL_URL + 'index.json')
      .then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
      .catch(function (err) { _index = null; return Promise.reject(err); });
  }
  return _index;
}

function _loadChapter(bookId, ch) {
  var key = bookId + ':' + ch;
  if (!_chapters[key]) {
    _chapters[key] = fetch(ILL_URL + bookId + '/' + ch + '.json.gz')
      .then(function (r) { return r.ok ? readGzJson(r) : Promise.reject(r.status); })
      .catch(function (err) { delete _chapters[key]; return Promise.reject(err); });
  }
  return _chapters[key];
}

// where(): { bookId, ch, v } to open at (v optional), read when the button is pressed.
export function illustratorButton(where, className) {
  var b = document.createElement('button');
  b.type = 'button';
  b.className = className || 'ill-open';
  b.textContent = 'Biblical Illustrator';
  b.title = 'Sermon extracts and illustrations on this chapter, gathered by Joseph S. Exell';
  b.setAttribute('aria-haspopup', 'dialog');
  b.addEventListener('click', function () {
    var w = where();
    if (w && w.bookId) openIllustrator(w, b);
  });
  return b;
}

export function openIllustrator(where, opener) {
  closeIllustrator();
  _opener = opener || document.activeElement;
  _root = document.createElement('div');
  _root.className = 'ill-backdrop';
  _root.innerHTML =
    '<div class="ill" role="dialog" aria-modal="true" aria-labelledby="ill-title">' +
      '<div class="ill__head">' +
        '<h2 class="ill__title" id="ill-title">The Biblical Illustrator</h2>' +
        '<button type="button" class="ill__close" aria-label="Close the Biblical Illustrator">✕</button>' +
      '</div>' +
      '<div class="ill__bar">' +
        '<select class="ill__book" aria-label="Book"></select>' +
        '<select class="ill__ch" aria-label="Chapter"></select>' +
        '<input class="ill__filter" type="search" placeholder="Filter by title or preacher" aria-label="Filter by title or preacher">' +
      '</div>' +
      '<p class="ill__count" role="status"></p>' +
      '<div class="ill__body" tabindex="-1"></div>' +
      '<p class="ill__credit"></p>' +
    '</div>';
  document.body.appendChild(_root);
  document.body.classList.add('ill-lock');
  document.addEventListener('keydown', _onKey, true);
  _root.addEventListener('click', function (e) { if (e.target === _root) closeIllustrator(); });
  _root.querySelector('.ill__close').addEventListener('click', closeIllustrator);
  _root.querySelector('.ill__close').focus();

  var root = _root, timer = null;
  var bookSel = root.querySelector('.ill__book'), chSel = root.querySelector('.ill__ch');
  root.querySelector('.ill__filter').addEventListener('input', function () {
    clearTimeout(timer);
    timer = setTimeout(function () { if (_root === root) _draw(); }, 150);
  });
  // Titles are <details>; "toggle" does not bubble, so listen in the capture phase.
  root.querySelector('.ill__body').addEventListener('toggle', _onToggle, true);
  root.querySelector('.ill__body').innerHTML = '<p class="ill__note">Loading…</p>';

  _loadIndex().then(function (ix) {
    if (_root !== root) return;
    root.querySelector('.ill__credit').textContent = ix.credit;
    var names = {};
    (metaBooks || []).forEach(function (b) { names[b.id] = b.name; });
    var ids = (metaBooks || []).map(function (b) { return b.id; }).filter(function (id) { return ix.books[id]; });
    if (!ids.length) ids = Object.keys(ix.books);
    bookSel.innerHTML = ids.map(function (id) {
      return '<option value="' + escHtml(id) + '">' + escHtml(names[id] || id) + '</option>';
    }).join('');
    function go(bookId, ch, v) {
      var cs = Object.keys(ix.books[bookId] || {}).map(Number).sort(function (a, b) { return a - b; });
      if (ch == null) ch = cs[0] === 0 ? cs[1] : cs[0];
      var listed = cs.indexOf(ch) !== -1;
      bookSel.value = bookId;
      chSel.innerHTML = (listed ? '' : '<option value="' + ch + '">Chapter ' + ch + '</option>') +
        cs.map(function (c) { return '<option value="' + c + '">' + (c ? 'Chapter ' + c : 'Introduction') + '</option>'; }).join('');
      chSel.value = String(ch);
      _at = { bookId: bookId, ch: ch, v: v, name: names[bookId] || bookId };
      _rows = null;
      if (!listed) { _note('The Biblical Illustrator has nothing on this chapter.'); return; }
      _note('Loading…');
      var at = _at;
      _loadChapter(bookId, ch).then(function (rows) {
        if (_root !== root || _at !== at) return;
        _rows = rows;
        _draw();
      }).catch(function () {
        if (_root === root && _at === at) _note('Could not load this chapter. Check the connection and try again.');
      });
    }
    bookSel.addEventListener('change', function () { go(bookSel.value, null); });
    chSel.addEventListener('change', function () { go(bookSel.value, parseInt(chSel.value, 10)); });
    go(where.bookId, parseInt(where.ch, 10) || 1, parseInt(where.v, 10) || null);
  }).catch(function () { if (_root === root) _note('Could not load the Biblical Illustrator. Check the connection and try again.'); });
}

export function closeIllustrator() {
  if (!_root) return;
  _root.remove();
  _root = _rows = _at = null;
  document.body.classList.remove('ill-lock');
  document.removeEventListener('keydown', _onKey, true);
  if (_opener && _opener.isConnected) _opener.focus();
  _opener = null;
}

function _note(text) {
  _root.querySelector('.ill__count').textContent = '';
  _root.querySelector('.ill__body').innerHTML = '<p class="ill__note">' + escHtml(text) + '</p>';
}

function _fold(s) { return s.normalize('NFKD').replace(/[̀-ͯ]/g, '').replace(/[‘’]/g, "'").toLowerCase(); }

function _draw() {
  if (!_rows) return;
  var body = _root.querySelector('.ill__body');
  var words = _fold(_root.querySelector('.ill__filter').value).split(/\s+/).filter(Boolean);
  var shown = 0, total = 0, out = '';
  _rows.forEach(function (r, i) {
    var items = '', heading = '';
    r.x.forEach(function (x, j) {
      if (!x.h) { heading = '<h4 class="ill__sub">' + escHtml(x.t) + '</h4>'; return; }
      total++;
      if (words.length) {
        var hay = _fold(x.t + ' ' + x.a);
        if (!words.every(function (w) { return hay.indexOf(w) !== -1; })) return;
      }
      shown++;
      items += heading + '<details class="ill__x" data-i="' + i + '" data-j="' + j + '"><summary>' +
        '<span class="ill__xt">' + escHtml(x.t) + '</span>' +
        (x.a ? '<span class="ill__xa">' + escHtml(x.a) + '</span>' : '') + '</summary></details>';
      heading = '';
    });
    if (!items) return;
    var from = r.v[0], to = r.v[1];
    out += '<section class="ill__row" data-from="' + from + '" data-to="' + to + '">' +
      (from ? '<h3 class="ill__ref">' + escHtml(_at.name + ' ' + _at.ch + ':' + from + (to > from ? '–' + to : '')) + '</h3>' : '') +
      (r.q ? '<p class="ill__quote">' + escHtml(r.q) + '</p>' : '') + items + '</section>';
  });
  _root.querySelector('.ill__count').textContent = words.length
    ? shown + ' of ' + total + ' extracts'
    : total + ' extract' + (total === 1 ? '' : 's');
  body.innerHTML = out || '<p class="ill__note">No title or preacher here matches that.</p>';
  body.scrollTop = 0;
  if (!words.length && _at.v > 1) {
    // the narrowest passage holding the verse: "8:28" before "8:28–39"
    var best = null, span = 1e9;
    body.querySelectorAll('.ill__row').forEach(function (s) {
      var a = +s.dataset.from, b = +s.dataset.to;
      if (a <= _at.v && _at.v <= b && b - a < span) { best = s; span = b - a; }
    });
    if (best) body.scrollTop = best.offsetTop - body.offsetTop;
  }
}

function _onToggle(e) {
  var d = e.target;
  if (!d.open || !d.dataset.i || d.querySelector('.ill__text') || !_rows) return;
  var div = document.createElement('div');
  div.className = 'ill__text';
  div.innerHTML = _rows[d.dataset.i].x[d.dataset.j].h;
  d.appendChild(div);
  wireRefLinks(div);
}

function _onKey(e) {
  var modal = document.getElementById('bsw-modal-backdrop');
  if (modal && !modal.classList.contains('bsw-modal-backdrop--hidden')) return;
  if (e.key === 'Escape') { e.stopPropagation(); closeIllustrator(); return; }
  if (e.key !== 'Tab') return;
  var f = Array.prototype.filter.call(
    _root.querySelectorAll('button, select, input, summary, details[open] a[href], details[open] [tabindex="0"]'),
    function (el) { return el.offsetParent !== null; });
  var first = f[0], last = f[f.length - 1];
  if (!_root.contains(document.activeElement)) { e.preventDefault(); first.focus(); }
  else if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
  else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
}

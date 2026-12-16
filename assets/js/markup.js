/* markup.js — Mark any words in a text: highlight, note, save, copy with their source.
 *
 * initMarkup(adapter) gives a page the selection menu, paints the reader's marks back into the text, and opens
 * a small editor when a mark is clicked. The adapter tells it what the text is:
 *   root                     the element whose text can be marked
 *   unitAt(node)             the piece of text a selection belongs to: { els: [elements], src: {…} } or null
 *   units()                  every piece on the page now: [{ els, marks: [marks that belong there] }]
 *   skip                     selector for parts that are not text (verse numbers, footnote signs)
 * Marks are kept by notes-db.js and found again by their words (anchor.js), so they survive a corrected text.
 *
 * A mark: { id, what: 'highlight' | 'snippet' | 'place' | 'note' | 'study', src, quote, before, after, start,
 *           color, note, tags[], created, updated }.   src.t is 'l' (Library work) or 'b' (Bible).
 * CHANGE? Painting wraps words in <mark class="nb">. Text that a page draws again is painted again by the
 *   observer, which only looks for marks that are missing, so it cannot run in a circle.
 * VERIFY: node tools/check-pages.mjs  ("Marking words in a Library work")
 */
'use strict';

import * as db from './notes-db.js';
import { describe, locate } from './anchor.js';

export var COLORS = [['yellow', 'Yellow'], ['green', 'Green'], ['blue', 'Blue'], ['pink', 'Pink'], ['orange', 'Orange'], ['purple', 'Purple']];
var BLOCKS = 'p, li, blockquote, h1, h2, h3, h4, h5, h6, td, th, dt, dd, aside, pre, figcaption, section, div';

var _a = null, _menu = null, _ed = null, _edId = null, _watch = null;

function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
function button(cls, text, label, fn) { var b = el('button', cls, text); b.type = 'button'; if (label) { b.setAttribute('aria-label', label); b.title = label; } b.addEventListener('click', fn); return b; }

/* ── Where a mark came from ────────────────────────────────── */
export function sourceOf(m) {
  var s = m.src || {};
  if (s.t === 'b') return s.name + ' ' + s.ch + ':' + s.v + (s.endV && s.endV !== s.v ? '\u2013' + s.endV : '') + (s.ver ? ' (' + s.ver + ')' : '');
  if (s.t === 'l') return [s.author, s.title, s.heading && s.heading !== s.title ? s.heading : ''].filter(Boolean).join(', ');
  return '';
}
export function linkOf(m) {
  var s = m.src || {};
  if (s.t === 'b') return '/read/?ref=' + encodeURIComponent(s.name + ' ' + s.ch + ':' + s.v) + (s.ver ? '&v=' + encodeURIComponent(s.ver) : '') + '#' + m.id;
  if (s.t === 'l') return '/library/read/?doc=' + encodeURIComponent(s.work) + '&section=' + (s.sec || 0) + '#' + m.id;
  return '';
}
export function asText(m) {
  var out = m.quote && m.what !== 'place' ? '\u201c' + m.quote.replace(/\s+/g, ' ') + '\u201d' : '', from = sourceOf(m), link = linkOf(m);
  if (from) out += (out ? '\n\u2014 ' : '') + from;
  if (link) out += '\n' + location.origin + link.replace(/#.*$/, '');
  return out.trim();
}
export function copyText(text) {
  var old = function () { var t = el('textarea'); t.value = text; t.style.cssText = 'position:fixed;opacity:0'; document.body.append(t); t.select(); var ok = false; try { ok = document.execCommand('copy'); } catch (e) {} t.remove(); return ok; };
  return (navigator.clipboard ? navigator.clipboard.writeText(text).then(function () { return true; }, old) : Promise.resolve(old()));
}

/* ── A short message at the foot of the page ───────────────── */
var _toast, _toastT;
export function say(text, action, fn) {
  if (!_toast) { _toast = el('div', 'nb-toast'); _toast.setAttribute('role', 'status'); document.body.append(_toast); }
  _toast.textContent = text;
  if (action) _toast.append(button('nb-toast__btn', action, '', function () { _toast.hidden = true; fn(); }));
  _toast.hidden = false; clearTimeout(_toastT); _toastT = setTimeout(function () { _toast.hidden = true; }, action ? 9000 : 3500);
}
export function removeWithUndo(ids, what) {
  var kept = ids.map(function (id) { return [id, db.item(id)]; }).filter(function (x) { return x[1]; });
  kept.forEach(function (x) { db.remove(x[0]); });
  say(what || 'Removed.', 'Undo', function () { kept.forEach(function (x) { if (x[0].slice(0, 2) === 'v:') db.saveVerse(x[0].slice(2), x[1]); else db.save(x[1]); }); });
}
window.addEventListener('kbs:notes-full', function () { say('This could not be saved: the browser has no room left. Download a backup on the My Study page, then clear some space.', 'Open My Study', function () { location.href = '/notes/'; }); });

/* ── Text and places in it ─────────────────────────────────── */
// The text of some elements as one string, with the place of every text node in it.
function read(els) {
  var text = '', nodes = [], last = null;
  els.forEach(function (root) {
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, { acceptNode: function (n) { return _a.skip && n.parentElement.closest(_a.skip) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT; } }), n;
    while ((n = w.nextNode())) {
      var block = n.parentElement.closest(BLOCKS);
      if (text && block !== last) text += ' ';                // the end of a paragraph parts two words
      last = block;
      nodes.push({ n: n, a: text.length }); text += n.nodeValue;
    }
  });
  return { text: text, nodes: nodes };
}
function pick(els, range) {
  var r = read(els), a = -1, b = -1;
  r.nodes.forEach(function (x) {
    if (!range.intersectsNode(x.n)) return;
    var from = x.n === range.startContainer ? range.startOffset : 0, to = x.n === range.endContainer ? range.endOffset : x.n.nodeValue.length;
    if (to <= from) return;
    if (a === -1) a = x.a + from;
    b = x.a + to;
  });
  if (a === -1 || !r.text.slice(a, b).trim()) return null;
  // Half a word at either end becomes the whole word.
  var letter = /[\p{L}\p{M}\p{N}]/u, t = r.text;
  while (a < b && /\s/.test(t[a])) a++;
  while (b > a && /\s/.test(t[b - 1])) b--;
  while (a > 0 && letter.test(t[a]) && letter.test(t[a - 1])) a--;
  while (b < t.length && letter.test(t[b - 1]) && letter.test(t[b])) b++;
  return describe(t, a, b);
}

/* ── Painting ──────────────────────────────────────────────── */
function unpaint(id) {
  _a.root.querySelectorAll('mark.nb' + (id ? '[data-nb="' + id + '"]' : '')).forEach(function (m) { var p = m.parentNode; while (m.firstChild) p.insertBefore(m.firstChild, m); m.remove(); p.normalize(); });
}
function paintOne(unit, m) {
  if (m.what === 'place' && !m.quote) return false;
  var r = read(unit.els), at = locate(r.text, m);
  if (!at) return false;
  var first = true;
  r.nodes.forEach(function (x) {
    var from = Math.max(at.start - x.a, 0), to = Math.min(at.end - x.a, x.n.nodeValue.length);
    if (to <= from || !x.n.nodeValue.slice(from, to).trim()) return;
    var node = from ? x.n.splitText(from) : x.n; if (to - from < node.nodeValue.length) node.splitText(to - from);
    var mk = el('mark', 'nb nb--' + (m.what === 'place' ? 'place' : m.color || 'saved') + (m.note ? ' nb--noted' : ''));
    mk.dataset.nb = m.id;
    if (first) { mk.tabIndex = 0; mk.setAttribute('role', 'button'); mk.setAttribute('aria-label', (m.note ? 'Your note: ' + m.note.slice(0, 80) : m.what === 'place' ? 'Your saved place' : 'Your highlight') + '. ' + m.quote.slice(0, 80));
      mk.classList.add('nb--first'); first = false; }
    node.parentNode.insertBefore(mk, node); mk.append(node);
  });
  return !first;
}
function paint(all) {
  if (!_a) return;
  if (_watch) _watch.disconnect();
  if (all) unpaint();
  _a.units().forEach(function (u) {
    u.marks.forEach(function (m) { if (all || !_a.root.querySelector('mark.nb[data-nb="' + m.id + '"]')) paintOne(u, m); });
  });
  if (_watch) _watch.observe(_a.root, { childList: true, subtree: true });
  if (_a.painted) _a.painted();
}

/* ── The menu on a selection ───────────────────────────────── */
function hideMenu() { if (_menu) _menu.hidden = true; }
function place(box, rect) {
  if (matchMedia('(pointer: coarse), (max-width: 600px)').matches) { box.classList.add('nb-low'); box.style.left = box.style.top = ''; return; }   // clear of the phone's own menu
  box.classList.remove('nb-low');
  var w = box.offsetWidth, h = box.offsetHeight, top = rect.top - h - 8;
  if (top < 8) top = Math.min(rect.bottom + 8, innerHeight - h - 8);
  box.style.left = Math.max(8, Math.min(rect.left + rect.width / 2 - w / 2, document.documentElement.clientWidth - w - 8)) + 'px';
  box.style.top = Math.max(8, top) + 'px';
}
function chosen() {
  var s = getSelection(); if (!s || s.isCollapsed || !s.rangeCount) return null;
  var r = s.getRangeAt(0), from = r.startContainer;
  if (!_a.root.contains(r.commonAncestorContainer) && !r.intersectsNode(_a.root)) return null;
  var u = _a.unitAt(from.nodeType === 3 ? from.parentElement : from, r); if (!u) return null;
  var q = pick(u.els, r); if (!q) return null;
  return { mark: Object.assign({ id: db.newId('m_'), what: 'highlight', src: u.src, color: '', note: '', tags: [] }, q), rect: r.getBoundingClientRect() };
}
function keep(color, then) {
  var c = chosen(); if (!c) return hideMenu();
  c.mark.color = color; c.mark.what = color ? 'highlight' : 'snippet';
  db.save(c.mark); getSelection().removeAllRanges(); hideMenu();
  if (then) then(c.mark); else say(color ? 'Highlighted. It is in your notebook.' : 'Saved to your notebook.', 'Undo', function () { db.remove(c.mark.id); });
}
function buildMenu() {
  _menu = el('div', 'nb-menu'); _menu.setAttribute('role', 'toolbar'); _menu.setAttribute('aria-label', 'Mark these words'); _menu.hidden = true;
  COLORS.slice(0, 5).forEach(function (c) { _menu.append(button('nb-dot nb-dot--' + c[0], '', 'Highlight: ' + c[1].toLowerCase(), function () { keep(c[0]); })); });
  _menu.append(button('nb-menu__btn', 'Note', 'Highlight and write a note', function () { keep('yellow', function (m) { openEditor(m.id, true); }); }),
    button('nb-menu__btn', 'Save', 'Save these words to your notebook', function () { keep(''); }),
    button('nb-menu__btn', 'Copy', 'Copy these words with their source', function () { var c = chosen(); if (c) copyText(asText(c.mark)).then(function (ok) { say(ok ? 'Copied with its source.' : 'The browser did not allow copying.'); }); hideMenu(); }));
  _menu.addEventListener('mousedown', function (e) { e.preventDefault(); });   // keep the selection
  document.body.append(_menu);
  var t; document.addEventListener('selectionchange', function () { clearTimeout(t); t = setTimeout(function () { if (_down) return; show(); }, 180); });
  var _down = false;
  document.addEventListener('pointerdown', function (e) { if (!_menu.contains(e.target)) { _down = true; hideMenu(); } });
  ['pointerup', 'pointercancel'].forEach(function (k) { document.addEventListener(k, function () { _down = false; clearTimeout(t); t = setTimeout(show, 60); }); });
  document.addEventListener('scroll', hideMenu, { passive: true });
  function show() { if (_ed && !_ed.hidden && _ed.contains(document.activeElement)) return; var c = chosen(); if (!c) return hideMenu(); _menu.hidden = false; place(_menu, c.rect); }
}

/* ── The editor of one mark ────────────────────────────────── */
export function closeEditor() {
  if (!_ed || _ed.hidden) return;
  saveEditor(); _ed.hidden = true; var id = _edId; _edId = null;
  var m = _a && _a.root.querySelector('mark.nb--first[data-nb="' + id + '"]'); if (m && _ed.contains(document.activeElement)) m.focus({ preventScroll: true });
}
function saveEditor() {
  var m = _edId && db.item(_edId); if (!m) return;
  var note = _ed.querySelector('textarea').value.trim(), tags = splitTags(_ed.querySelector('.nb-ed__tags').value);
  if (note === (m.note || '') && tags.join() === (m.tags || []).join()) return;
  db.save(Object.assign({}, m, { note: note, tags: tags }));
}
export function splitTags(s) { return s.split(',').map(function (t) { return t.trim().replace(/^#/, '').toLowerCase(); }).filter(function (t, i, a) { return t && a.indexOf(t) === i; }); }
export function openEditor(id, focus) {
  var m = db.item(id); if (!m) return;
  if (_edId && _edId !== id) saveEditor();
  if (!_ed) {
    _ed = el('div', 'nb-ed'); _ed.setAttribute('role', 'dialog'); _ed.setAttribute('aria-label', 'Your mark'); document.body.append(_ed);
    document.addEventListener('pointerdown', function (e) { if (!_ed.hidden && !_ed.contains(e.target) && !e.target.closest('.nb-toast')) closeEditor(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { hideMenu(); closeEditor(); } });
    window.addEventListener('pagehide', saveEditor);
  }
  _edId = id; _ed.textContent = '';
  var row = el('div', 'nb-ed__row');
  COLORS.concat([['', 'No colour']]).forEach(function (c) {
    var b = button('nb-dot nb-dot--' + (c[0] || 'none'), '', c[1], function () { saveEditor(); var now = db.item(id); db.save(Object.assign({}, now, { color: c[0], what: c[0] ? 'highlight' : 'snippet' }));
      row.querySelectorAll('.nb-dot').forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); }); });
    b.setAttribute('aria-pressed', String((m.color || '') === c[0])); if (m.what !== 'place') row.append(b);
  });
  row.append(button('nb-ed__x', '\u00d7', 'Close', closeEditor));
  var ta = el('textarea', 'nb-ed__note'); ta.value = m.note || ''; ta.rows = 4; ta.placeholder = 'Your note'; ta.setAttribute('aria-label', 'Your note');
  var tags = el('input', 'nb-ed__tags'); tags.value = (m.tags || []).join(', '); tags.placeholder = 'Tags, with commas between'; tags.setAttribute('aria-label', 'Tags, with commas between');
  var t; [ta, tags].forEach(function (x) { x.addEventListener('input', function () { clearTimeout(t); t = setTimeout(saveEditor, 700); }); });
  var foot = el('div', 'nb-ed__row'), book = el('a', 'nb-ed__link', 'My Study'); book.href = '/notes/#' + id;
  foot.append(button('nb-menu__btn', 'Copy', 'Copy with its source', function () { copyText(asText(db.item(id))).then(function (ok) { say(ok ? 'Copied with its source.' : 'The browser did not allow copying.'); }); }),
    button('nb-menu__btn', 'Remove', 'Remove this mark', function () { saveEditor(); _edId = null; _ed.hidden = true; removeWithUndo([id]); }), book);
  _ed.append(row, ta, tags, foot); _ed.hidden = false;
  var at = _a && _a.root.querySelector('mark.nb[data-nb="' + id + '"]');
  place(_ed, at ? at.getBoundingClientRect() : { top: innerHeight / 2, bottom: innerHeight / 2, left: innerWidth / 2, width: 0 });
  // On a phone the editor lies over the foot of the page: bring the words above it.
  if (at && _ed.classList.contains('nb-low') && at.getBoundingClientRect().bottom > innerHeight - _ed.offsetHeight - 16) scrollBy(0, at.getBoundingClientRect().top - 90);
  // A new mark can add a line above the text (a count, a list), which moves the words: place the editor once more.
  setTimeout(function () { var m2 = _edId === id && !_ed.classList.contains('nb-low') && _a && _a.root.querySelector('mark.nb[data-nb="' + id + '"]'); if (m2) place(_ed, m2.getBoundingClientRect()); }, 300);
  if (focus) ta.focus({ preventScroll: true }); else _ed.querySelector('.nb-dot, .nb-ed__x').focus({ preventScroll: true });
}

/* ── Start ─────────────────────────────────────────────────── */
// Bring one mark into view. False when it is not in the text now on the page.
export function jumpTo(id) {
  var m = _a && _a.root.querySelector('mark.nb[data-nb="' + id + '"]'); if (!m) return false;
  m.scrollIntoView({ block: 'center' });
  _a.root.querySelectorAll('mark.nb[data-nb="' + id + '"]').forEach(function (x) { x.classList.add('nb--flash'); setTimeout(function () { x.classList.remove('nb--flash'); }, 2400); });
  return true;
}
export function repaint() { paint(true); }
export function initMarkup(adapter) {
  _a = adapter;
  return db.ready().then(function () {
    buildMenu();
    var t; _watch = new MutationObserver(function () { clearTimeout(t); t = setTimeout(function () { paint(false); }, 60); });
    paint(true);
    db.onChange(function () { paint(true); });
    _a.root.addEventListener('click', function (e) {
      var m = e.target.closest('mark.nb'); if (!m || e.target.closest('a, button')) return;
      var s = getSelection(); if (s && !s.isCollapsed) return;
      if (_a.onMarkClick && _a.onMarkClick(e, m) === false) return;
      openEditor(m.dataset.nb);
    });
    _a.root.addEventListener('keydown', function (e) { if ((e.key === 'Enter' || e.key === ' ') && e.target.matches && e.target.matches('mark.nb')) { e.preventDefault(); openEditor(e.target.dataset.nb); } });
  });
}

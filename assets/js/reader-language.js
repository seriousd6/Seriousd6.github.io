/* reader-language.js — the reader's headings, book names and labels in the chosen Bible's language.
 *
 * INTENT: When the version is a Bible in another language, its book names and the reader's own
 *   labels follow it (data/languages/<lang>.json). The render code stays in English: this module
 *   rewrites known text after it is drawn and puts the English back when the version changes.
 *   Internal references (data-book, parseRef, the URL, saved notes) therefore stay English.
 * CHANGE? A new reader label stays English until scripts/build-reader-languages.py lists it. Only
 *   whole labels and whole references are replaced, never words inside a sentence, and nothing
 *   inside Bible text or commentary (SKIP).
 * VERIFY: Open Psalm 23, choose a Spanish Bible: the heading reads "Salmos 23", the buttons
 *   "Anterior / Siguiente"; typing "Juan 3:16" works. Choose BSB: everything is English again.
 */
'use strict';

import { getVersion, metaVersions, metaBooks, onVersionChange, _resolve } from './core.js';

var SKIP = 'script,style,textarea,.reader-result-group__text,.reader-compare-cell,.reader-synoptic-text,' +
  '.catena-voice,.cv-body,.reader-echo-card__verse,.reader-notes-item,.version-langs,' +
  '#reader-ver-select,.reader-compare-ver-sel';
// Labels that sit inside the verse text: connection cards open between the verses.
var ALLOW = '.reader-echo-card__badge,.reader-echo-card__target,.reader-echo-card__read,.reader-echo-inline__head';
var BLOCK = '.reader-synoptic-label-text,.reader-synoptic-col-ref,.reader-nav-btn,.reader-echo-card__read,.reader-echo-inline__head,.bsw-note-textarea,' +
   '.reader-result-group__title,.reader-sidebar__book,.reader-chapter-break__label,.reader-hint';
var BARE_BOOK = '#reader-book-select,.reader-sidebar__book,.reader-result-group__title';
var REF = /^([1-3]? ?[A-Z][A-Za-z ]*?)(?: (\d+(?::\d+)?(?:[-–]\d+(?::\d+)?)?))?$/;

var _packs = {};      // lang → { books, ui, dir } once loaded
var _pack  = null;    // the language now shown, or null for English
var _done  = new Map();  // text node → { en, now }
var _toEnglish = {};  // lower-case book name in any loaded language → English name
var _obs   = null;

function _version(id) { return (metaVersions || []).filter(function (v) { return v.id === id; })[0] || {}; }
function _bookId(name) {
  var b = (metaBooks || []).filter(function (x) { return x.name === name; })[0];
  return b && b.id;
}

function _ref(s, bare) {
  var m = REF.exec(s), id = m && (m[2] || bare) && _bookId(m[1]);
  return id ? _pack.books[id] + (m[2] ? ' ' + m[2] : '') : null;
}

// localizeRef: "John 3:16; Romans 8" in the shown language; unchanged when any part is not a reference.
export function localizeRef(str) {
  if (!_pack || !str) return str;
  var parts = str.split(/\s*;\s*/).map(function (p) { return _ref(p, true); });
  return parts.every(Boolean) ? parts.join('; ') : str;
}

// englishRef: the reverse, for what a reader types. Unknown text is returned as it was.
export function englishRef(str) {
  return str.split(';').map(function (p) {
    var m = /^\s*(.*?)\s*(\d+(?:\s*[:：]\s*\d+)?(?:\s*[-–]\s*\d+(?::\d+)?)?)?\s*$/.exec(p);
    var en = m && m[1] && _toEnglish[m[1].normalize('NFC').toLowerCase()];
    return en ? (en + ' ' + (m[2] || '').replace(/\s+/g, '').replace('：', ':')).trim() : p.trim();
  }).join('; ');
}

function _label(s) {
  var ui = _pack.ui;
  if (ui[s]) return ui[s];
  if (/^[a-z]/.test(s)) { var up = s[0].toUpperCase() + s.slice(1); if (ui[up]) return ui[up].toLowerCase(); }
  return null;
}

function _translate(s, bare) {
  var out = _label(s) || _ref(s, bare);
  if (out) return out;
  var m = /^No notes for (.+)\.$/.exec(s);
  if (m && (out = _ref(m[1], true))) return _pack.ui['No notes'] + ': ' + out;
  m = /^Read (.+) →$/.exec(s);
  if (m && (out = _ref(m[1], true))) return out + ' →';
  if (/^j \/ → next chapter/.test(s)) return 'j / → ' + _pack.ui.Next + '  ·  k / ← ' + _pack.ui.Previous;
  // A label with an icon or punctuation around it: "← Previous", "Study resources:"
  m = /^([^\p{L}\p{N}]*)(.*?)([^\p{L}\p{N}]*)$/u.exec(s);
  if (m && m[2] && m[2] !== s && (out = _label(m[2]))) return m[1] + out + m[3];
  return null;
}

function _visit(node) {
  var en = node.nodeValue, s = en.trim();
  // A chapter button's arrow is its own text beside the word: in a right-to-left language it points the other way.
  if (_pack.dir === 'rtl' && /^[←→]$/.test(s) && node.parentElement && node.parentElement.closest('.reader-nav-btn')) {
    if (_done.has(node) && _done.get(node).now === en) return;
    var flipped = en.replace(s, s === '←' ? '→' : '←');
    _done.set(node, { en: en, now: flipped });
    node.nodeValue = flipped;
    return;
  }
  if (!s || s.length > 60 || !/[A-Za-z]/.test(s)) return;
  var was = _done.get(node);
  if (was && was.now === en) return;
  var el = node.parentElement;
  if (!el) return;
  if (!el.closest(ALLOW) && (el.closest(SKIP) ||
      (!el.closest('.reader-hint') && el.closest('p,blockquote')))) return;   // prose stays as written
  // Headings over parallel passages have their own list, so "Crucifixion" is never taken for a label.
  var out = el.matches('.reader-synoptic-label-text') ? (_pack.titles || {})[s]
    : _translate(s.replace(/\u00a0/g, ' ').replace(/ +/g, ' '), !!el.closest(BARE_BOOK));
  if (!out) return;
  if (_pack.dir === 'rtl') out = out
    .replace(/\d+:\d+[-–]\d+(?::\d+)?/g, '\u2066$&\u2069')   // keep "22:14–20" in that order
    .replace(/[←→]/g, function (a) { return a === '←' ? '→' : '←'; });
  var now = en.replace(s, function () { return out; });
  _done.set(node, { en: en, now: now });
  node.nodeValue = now;
  el.lang = _pack.lang;
  el.setAttribute('data-label', '');   // a label, not Bible text: keeps the interface font
  if (el.matches(BLOCK)) el.dir = _pack.dir;
}

// The note box's prompt is an attribute, not a text node.
function _prompts(root) {
  root.querySelectorAll('.bsw-note-textarea').forEach(function (t) {
    if (t._enPrompt === undefined) t._enPrompt = t.placeholder;
    t.placeholder = _pack ? _pack.ui['Add a note'] + '…' : t._enPrompt;
    t.dir = _pack ? _pack.dir : '';
  });
}

function _walk(root) {
  if (root.nodeType === 3) return _visit(root);
  if (root.nodeType !== 1) return;
  var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), n;
  while ((n = w.nextNode())) _visit(n);
  _prompts(root);
}

function _restore() {
  _done.forEach(function (d, node) {
    if (node.nodeValue !== d.now) return;
    node.nodeValue = d.en;
    var el = node.parentElement;
    if (el) ['lang', 'dir', 'data-label'].forEach(function (a) { el.removeAttribute(a); });
  });
  _done.clear();
}

function _forgetRemoved() {
  _done.forEach(function (d, node) { if (!node.isConnected) _done.delete(node); });
}

function _show(root, pack) {
  if (pack === _pack) return;
  _restore();
  _pack = pack;
  if (pack) _walk(root); else _prompts(root);
  var input = document.getElementById('reader-lookup-input');
  if (input && input.value && document.activeElement !== input) input.value = localizeRef(englishRef(input.value));
}

function _choose(root, id) {
  var v = _version(id);
  if (!v.lang) return _show(root, null);
  if (_packs[v.lang]) return _show(root, _packs[v.lang]);
  fetch(_resolve('../../data/languages/' + v.lang + '.json')).then(function (r) {
    if (!r.ok) throw new Error('HTTP ' + r.status);
    return r.json();
  }).then(function (p) {
    p.dir = v.dir || 'ltr';
    _packs[v.lang] = p;
    (metaBooks || []).forEach(function (b) { _toEnglish[p.books[b.id].toLowerCase()] = b.name; });
    if (_version(getVersion()).lang === v.lang) _show(root, p);   // still the chosen one
  }).catch(function () { _show(root, null); });                    // labels stay English
}

export function initReaderLanguage() {
  var root = document.querySelector('main');
  if (!root || _obs) return;
  _obs = new MutationObserver(function (muts) {
    if (!_pack) return;
    muts.forEach(function (m) { m.addedNodes.forEach(function (n) { if (n.isConnected) _walk(n); }); });
    if (_done.size > 4000) _forgetRemoved();
  });
  _obs.observe(root, { childList: true, subtree: true });
  onVersionChange(function (id) { _choose(root, id); });
  _choose(root, getVersion());
}

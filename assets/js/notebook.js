/* notebook.js — My Study (/notes/): everything a reader has kept, in one list.
 *
 * Cards are built from the note store (verse highlights, verse notes, marks in the Bible and in Library works,
 * saved places) and, for reading only, from the pages that keep their own notes: the study panel, the
 * Original Language verse page, the maps, and the Discipline page's journals (prayer, reflections, gratitude, sermon
 * notes, fasting log). Each of those cards links to its page; their storage stays where it is.
 * A study is an ordered list of cards with a name; it is itself a mark of the kind 'study'.
 * CHANGE? A card's `keys` are note-store ids; a study keeps those ids, so never renumber them.
 * VERIFY: node tools/check-pages.mjs  ("My Study")
 */
'use strict';

import * as db from './notes-db.js';
import { metaBooks, parseRef } from './core.js';
import { createNoteV2 } from './storage.js';
import { downloadBackup, importAll, readBackupFile, summarise } from './store.js';
import { COLORS, sourceOf, linkOf, copyText, say, removeWithUndo, splitTags } from './markup.js';

var KINDS = [['', 'Everything'], ['mark', 'Highlights'], ['note', 'Notes'], ['snippet', 'Saved passages'], ['place', 'Places'], ['page', 'Journals and other pages']];
var OLD_COLORS = { red: 'Red', lavender: 'Lavender', teal: 'Teal', mint: 'Mint' };
var _f = { q: '', kind: '', where: '', tag: '', color: '', study: '', sort: 'order' };
var _sel = new Set(), _shown = 60, _root = null, _cards = [];

function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
function btn(cls, text, fn, label) { var b = el('button', cls, text); b.type = 'button'; if (label) { b.setAttribute('aria-label', label); b.title = label; } b.addEventListener('click', fn); return b; }
function plain(s) { return String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }
function colorName(c) { var k = COLORS.find(function (x) { return x[0] === c; }); return k ? k[1] : OLD_COLORS[c] || ''; }
function arr(key) { try { var v = JSON.parse(localStorage.getItem(key) || '[]'); return Array.isArray(v) ? v : []; } catch (e) { return []; } }
function studies() { return db.marks().filter(function (m) { return m.what === 'study'; }).sort(function (a, b) { return a.name.localeCompare(b.name); }); }
function bookOf(id) { return metaBooks && metaBooks.find(function (b) { return b.id === id; }); }
function words(s, n) { var w = String(s).replace(/\s+/g, ' ').trim(); return w.length > n ? w.slice(0, n).replace(/\s\S*$/, '') + '…' : w; }

/* ── The cards ─────────────────────────────────────────────── */
// { keys, kinds, title, where, order, quote, color, notes: [{ id, text, earlier }], tags, time, link, linkText, fixed }
function build() {
  var byRef = {}, out = [];
  var at = function (ref) {
    var p = parseRef(ref), b = p && bookOf(p.bookId), key = p ? p.display : ref;
    return byRef[key] || (byRef[key] = { keys: [], kinds: {}, title: key, where: b ? b.name : 'Other', order: b ? b.bookNumber * 1e6 + p.ch * 1e3 + p.v : 9e7, quote: '', color: '', notes: [], tags: [], time: 0,
      link: '/read/?ref=' + encodeURIComponent(key), linkText: 'Open in the Bible' });
  };
  var addTags = function (c, tags) { (tags || []).forEach(function (t) { if (c.tags.indexOf(t) === -1) c.tags.push(t); }); };
  db.notes().forEach(function (n) {
    var b = bookOf(n.bookId), c = at(n.display || (b ? b.name + ' ' + n.ch + ':' + n.v : 'Note'));
    c.keys.push(String(n.id)); c.kinds.note = 1; c.notes.push({ id: String(n.id), text: n.text || '', earlier: n.earlier });
    if (n.passage) { c.link = '/read/?ref=' + encodeURIComponent(c.title) + '&panel=study'; c.linkText = 'Open with the study panel'; }
    c.time = Math.max(c.time, n.updated || n.created || 0); addTags(c, n.tags);
  });
  var vs = db.verses();
  Object.keys(vs).forEach(function (ref) {
    var v = vs[ref], c = at(ref);
    c.keys.unshift('v:' + ref); c.time = Math.max(c.time, v.updated || 0);
    if (v.highlight) { c.color = v.highlight === true ? 'yellow' : v.highlight; c.kinds.mark = 1; }
    // Notes of the first kind were once copied into the newer list: such a note is shown once.
    if (v.note && !c.notes.some(function (n) { return n.text.trim() === v.note.trim(); })) { c.notes.unshift({ id: 'v:' + ref, text: v.note, earlier: v.earlier }); c.kinds.note = 1; }
    addTags(c, v.tags);
  });
  Object.keys(byRef).forEach(function (k) { out.push(byRef[k]); });

  var works = {};
  db.marks().forEach(function (m) {
    if (m.what === 'study') return;
    var s = m.src || {}, b = s.t === 'b' && bookOf(s.book), kinds = {};
    kinds[m.what === 'highlight' ? 'mark' : m.what] = 1; if (m.note) kinds.note = 1;
    if (s.t === 'l' && !works[s.title]) works[s.title] = 1e8 + Object.keys(works).length * 1e6;
    out.push({ keys: [m.id], kinds: kinds, title: s.t ? sourceOf(m) : m.title || 'A note of your own', where: b ? b.name : s.title || 'Notes of your own', quote: m.quote || '', color: m.color || '', tags: (m.tags || []).slice(), time: m.updated || 0,
      order: b ? b.bookNumber * 1e6 + s.ch * 1e3 + s.v + 0.5 : s.t === 'l' ? works[s.title] + (s.sec || 0) * 100 + Math.min(99, (m.start || 0) / 1e4) : 9.5e7,
      notes: m.note ? [{ id: m.id, text: m.note, earlier: m.earlier }] : [], link: linkOf(m), linkText: s.t === 'l' ? 'Open the work here' : 'Open in the Bible' });
  });

  var page = function (id, title, where, text, link, linkText, time, tags, order) {
    if (!String(text || '').trim()) return;
    out.push({ keys: ['p:' + id], kinds: { page: 1, note: 1 }, title: title, where: where, order: order || 9.9e8, quote: '', color: '', notes: [{ text: String(text) }], tags: tags || [], time: time || 0, link: link, linkText: linkText, fixed: true });
  };
  for (var i = 0; i < localStorage.length; i++) {
    var k = localStorage.key(i), m = /^bsw_study_notes_(.+)_(\d+)$/.exec(k);
    if (m) { var bk = bookOf(m[1]), nm = (bk ? bk.name : m[1]) + ' ' + m[2];
      page(k, nm + ' (study panel)', bk ? bk.name : 'Other', localStorage.getItem(k), '/read/?ref=' + encodeURIComponent(nm) + '&panel=study', 'Open the study panel', 0, [], bk && bk.bookNumber * 1e6 + m[2] * 1e3); }
    else if (k.indexOf('bsw_ws_notes_') === 0) page(k, 'Verse page: ' + k.slice(13).replace(/_/g, ' '), 'Original languages', localStorage.getItem(k), '/ol/verse/?ref=' + encodeURIComponent(k.slice(13).replace(/_/g, ' ')), 'Open the verse page');
    else if (k.indexOf('bsw_map_note_') === 0) page(k, 'Map: ' + k.slice(13).replace(/[_-]/g, ' '), 'Maps', localStorage.getItem(k), '/maps/', 'Open the maps');
  }
  arr('bsw_reflections').forEach(function (e, n) { page('r' + (e.id || n), e.title || e.passage || 'Reflection', 'Reflections', e.body, '/discipline/?tab=journal&jtab=reflections', 'Open reflections', Date.parse(e.date), e.tags); });
  arr('bsw_journal').forEach(function (e, n) { page('j' + (e.id || n), e.title || 'Prayer', 'Prayer journal', e.body, '/discipline/?tab=journal&jtab=prayers', 'Open the journal', Date.parse(e.date), e.tags); });
  arr('bsw_gratitude').forEach(function (e, n) { page('g' + (e.id || n), 'Gratitude' + (e.date ? ', ' + e.date : ''), 'Gratitude journal', e.text || e.body, '/discipline/?tab=journal&jtab=gratitude', 'Open the gratitude journal', Date.parse(e.date), e.tags); });
  // Sermon notes: every filled field, so search finds the preacher, the church and the passage too.
  arr('bsw_worship').forEach(function (e, n) {
    var who = [e.preacher, e.church].filter(Boolean).join(', ');
    var text = [who, e.passage, e.notes, e.takeaways ? 'Takeaways: ' + e.takeaways : ''].filter(function (x) { return x && String(x).trim(); }).join('\n\n');
    page('w' + (e.id || n), e.title || ('Sermon' + (e.passage ? ': ' + e.passage : '')), 'Sermon notes', text, '/discipline/?tab=worship&wtab=sermons', 'Open sermon notes', Date.parse(e.date), e.tags);
  });
  arr('bsw_fasting').forEach(function (e, n) {
    var text = [e.hours ? e.hours + ' hours' : '', e.notes].filter(function (x) { return x && String(x).trim(); }).join('. ');
    page('f' + (e.id || n), 'Fast' + (e.type ? ': ' + e.type : '') + (e.date ? ', ' + e.date : ''), 'Fasting log', text, '/discipline/?tab=worship&wtab=fasting', 'Open the fasting log', Date.parse(e.date), e.tags);
  });
  _cards = out;
}

function study() { return _f.study ? db.item(_f.study) : null; }
function inStudy(st, c) { return c.keys.some(function (k) { return st.items.indexOf(k) !== -1; }); }
function visible() {
  var need = plain(_f.q).split(/\s+/).filter(Boolean), st = study();
  var list = _cards.filter(function (c) {
    if (st && !inStudy(st, c)) return false;
    if (_f.kind && !c.kinds[_f.kind]) return false;
    if (_f.where && c.where !== _f.where) return false;
    if (_f.tag && c.tags.indexOf(_f.tag) === -1) return false;
    if (_f.color && c.color !== _f.color) return false;
    if (!need.length) return true;
    var t = plain([c.title, c.where, c.quote, c.tags.join(' '), c.notes.map(function (n) { return n.text; }).join(' ')].join(' '));
    return need.every(function (w) { return t.indexOf(w) !== -1; });
  });
  var place = function (c) { return Math.min.apply(null, c.keys.map(function (k) { var i = st.items.indexOf(k); return i === -1 ? 1e9 : i; })); };
  return list.sort(st ? function (a, b) { return place(a) - place(b); }
    : _f.sort === 'new' ? function (a, b) { return b.time - a.time; }
    : _f.sort === 'tag' ? function (a, b) { return (a.tags[0] || '￿').localeCompare(b.tags[0] || '￿') || a.order - b.order; }
    : _f.sort === 'color' ? function (a, b) { return (a.color || '￿').localeCompare(b.color || '￿') || a.order - b.order; }
    : function (a, b) { return a.order - b.order || a.time - b.time; });
}
function groupOf(c) {
  if (study()) return '';
  if (_f.sort === 'new') return c.time ? new Date(c.time).toLocaleDateString(undefined, { month: 'long', year: 'numeric' }) : 'No date';
  if (_f.sort === 'tag') return c.tags[0] ? '#' + c.tags[0] : 'No tag';
  if (_f.sort === 'color') return colorName(c.color) || 'No colour';
  return c.where;
}

/* ── Changing things ───────────────────────────────────────── */
function setNote(id, text) {
  var d = db.item(id);
  if (id.slice(0, 2) === 'v:') return db.saveVerse(id.slice(2), Object.assign({}, d, { note: text }));
  if (!d) return;
  var next = Object.assign({}, d); next[id.slice(0, 2) === 'm_' ? 'note' : 'text'] = text;
  return db.save(next);
}
// Tags belong to a card's first item; any on the others move there.
function setTags(c, tags) {
  c.keys.slice(1).forEach(function (k) { var d = db.item(k); if (d && d.tags && d.tags.length) db.save(Object.assign({}, d, { tags: [] })); });
  var own = c.keys[0], next = Object.assign({}, db.item(own), { tags: tags });
  if (own.slice(0, 2) === 'v:') db.saveVerse(own.slice(2), next); else db.save(next);
}
function addTo(id, cards) {
  var st = db.item(id), items = st.items.slice();
  cards.forEach(function (c) { if (!c.keys.some(function (k) { return items.indexOf(k) !== -1; })) items.push(c.keys[0]); });
  db.save(Object.assign({}, st, { items: items }));
  say('Added to “' + st.name + '”.', 'Open it', function () { _f.study = id; draw(); });
}
function newStudy(cards) {
  var name = (prompt('Name of the study or lesson:') || '').trim(); if (!name) return;
  var id = db.newId('m_'); db.save({ id: id, what: 'study', name: name, note: '', items: [] });
  if (cards.length) addTo(id, cards); else { _f.study = id; draw(); }
}
function move(c, by) {
  var st = study(), list = visible(), i = list.indexOf(c), j = i + by;
  if (i === -1 || j < 0 || j >= list.length) return;
  list.splice(i, 1); list.splice(j, 0, c);
  var shown = list.map(function (x) { return x.keys.find(function (k) { return st.items.indexOf(k) !== -1; }); });
  db.save(Object.assign({}, st, { items: shown.concat(st.items.filter(function (k) { return shown.indexOf(k) === -1; })) }));
}

/* ── Taking it out: text and print ─────────────────────────── */
function cardText(c) {
  var L = [c.title], end = [c.color ? colorName(c.color).toLowerCase() + ' highlight' : ''].concat(c.tags.map(function (t) { return '#' + t; })).filter(Boolean);
  if (c.quote) L.push('“' + c.quote.replace(/\s+/g, ' ') + '”');
  c.notes.forEach(function (n) { if (n.text) L.push(n.text); });
  if (end.length) L.push('[' + end.join(', ') + ']');
  return L.join('\n');
}
function taken() { var v = visible(); return _sel.size ? v.filter(function (c) { return _sel.has(c.keys[0]); }) : v; }
function heading() { var st = study(); return st ? st.name : 'My Study'; }
function asDocument() { var st = study(); return heading() + '\n\n' + (st && st.note ? st.note + '\n\n' : '') + taken().map(cardText).join('\n\n') + '\n'; }
function download(text, name) {
  var a = el('a'); a.href = URL.createObjectURL(new Blob(['﻿' + text], { type: 'text/plain;charset=utf-8' })); a.download = name;
  document.body.append(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
}
function printOut() {
  var old = document.getElementById('nb-print'); if (old) old.remove();
  var p = el('div'), st = study(), last = ''; p.id = 'nb-print'; p.append(el('h1', '', heading()));
  if (st && st.note) p.append(el('p', 'nb-print__note', st.note));
  taken().forEach(function (c) {
    var g = groupOf(c), d = el('div', 'nb-print__card'); if (g && g !== last) { p.append(el('h2', '', g)); last = g; }
    d.append(el('h3', '', c.title)); if (c.quote) d.append(el('blockquote', '', c.quote));
    c.notes.forEach(function (n) { if (n.text) d.append(el('p', 'nb-print__note', n.text)); });
    if (c.tags.length) d.append(el('p', 'nb-print__tags', c.tags.map(function (t) { return '#' + t; }).join('  ')));
    p.append(d);
  });
  document.body.append(p); document.body.classList.add('nb-printing');
  window.addEventListener('afterprint', function () { document.body.classList.remove('nb-printing'); p.remove(); }, { once: true });
  window.print();
}

/* ── Drawing ───────────────────────────────────────────────── */
function grow(t) { t.style.height = 'auto'; t.style.height = Math.min(t.scrollHeight + 4, 600) + 'px'; }
function noteBox(n) {
  var box = el('div', 'nb-card__note'); box.append(el('p', 'nb-card__text', n.id ? n.text : words(n.text, 700)));
  (n.earlier || []).forEach(function (t) { var d = el('details', 'nb-card__old'); d.append(el('summary', '', 'An earlier wording of this note'), el('p', 'nb-card__text', t)); box.append(d); });
  return box;
}
function edit(c, card) {
  var box = el('div', 'nb-card__edit'), list = c.notes.length ? c.notes : [{ id: c.keys[0], text: '' }];
  var areas = list.map(function (n) { var t = el('textarea', 'nb-ed__note'); t.value = n.text; t.setAttribute('aria-label', 'Note on ' + c.title); t.addEventListener('input', function () { grow(t); }); box.append(t); return [n, t]; });
  var tags = el('input', 'nb-ed__tags'); tags.type = 'text'; tags.value = c.tags.join(', '); tags.placeholder = 'Tags, with commas between'; tags.setAttribute('aria-label', 'Tags, with commas between');
  var row = el('div', 'nb-ed__row');
  row.append(btn('nb-btn nb-btn--go', 'Save', function () {
    box.remove();                                             // before saving: an open editor holds back the redraw
    areas.forEach(function (x) { if (x[1].value.trim() !== x[0].text.trim()) setNote(x[0].id, x[1].value.trim()); });
    var t = splitTags(tags.value); if (t.join() !== c.tags.join()) setTags(c, t);
    draw();
  }), btn('nb-btn', 'Cancel', draw));
  box.append(tags, row);
  card.querySelector('.nb-card__body').replaceChildren(box); areas.forEach(function (x) { grow(x[1]); }); areas[0][1].focus();
}
function card(c) {
  var st = study(), a = el('article', 'nb-card' + (c.color ? ' nb-card--' + c.color : '')); a.dataset.key = c.keys[0];
  var head = el('div', 'nb-card__head'), pick = el('input'); pick.type = 'checkbox'; pick.checked = _sel.has(c.keys[0]); pick.setAttribute('aria-label', 'Choose ' + c.title);
  pick.addEventListener('change', function () { if (pick.checked) _sel.add(c.keys[0]); else _sel.delete(c.keys[0]); drawBar(); });
  var t = el(c.link ? 'a' : 'span', 'nb-card__title', c.title); if (c.link) { t.href = c.link; t.title = c.linkText; }
  head.append(pick, t);
  if (c.color) { var d = el('span', 'nb-dot nb-dot--' + c.color); d.title = colorName(c.color); head.append(d); }
  if (c.kinds.place) head.append(el('span', 'nb-card__kind', 'Saved place'));
  var body = el('div', 'nb-card__body');
  if (c.quote) body.append(el('blockquote', 'nb-card__quote', words(c.quote, 900)));
  c.notes.forEach(function (n) { body.append(noteBox(n)); });
  if (c.tags.length) { var tr = el('div', 'nb-card__tags'); c.tags.forEach(function (x) { tr.append(btn('nb-tag', '#' + x, function () { _f.tag = x; draw(); }, 'Show everything tagged ' + x)); }); body.append(tr); }
  var foot = el('div', 'nb-card__foot');
  if (st) foot.append(btn('nb-link', '↑', function () { move(c, -1); }, 'Move up'), btn('nb-link', '↓', function () { move(c, 1); }, 'Move down'),
    btn('nb-link', 'Take out of this study', function () { var now = study(); db.save(Object.assign({}, now, { items: now.items.filter(function (k) { return c.keys.indexOf(k) === -1; }) })); }));
  if (!c.fixed) foot.append(btn('nb-link', c.notes.length ? 'Edit' : 'Add a note', function () { edit(c, a); }));
  foot.append(btn('nb-link', 'Copy', function () { copyText(cardText(c) + (c.link ? '\n' + location.origin + c.link.replace(/#.*$/, '') : '')).then(function (ok) { say(ok ? 'Copied.' : 'The browser did not allow copying.'); }); }));
  if (!c.fixed) foot.append(btn('nb-link', 'Remove', function () { removeWithUndo(c.keys, 'Removed from your notebook.'); }));
  else { var o = el('a', 'nb-link', c.linkText); o.href = c.link; foot.append(o); }
  a.append(head, body, foot); return a;
}
function options(sel, list, now) {
  sel.replaceChildren.apply(sel, list.map(function (x) { var o = el('option', '', x[1]); o.value = x[0]; o.selected = x[0] === now; return o; })); sel.hidden = list.length < 2;
}
function count(get) { var n = {}; _cards.forEach(function (c) { [].concat(get(c)).forEach(function (k) { if (k) n[k] = (n[k] || 0) + 1; }); }); return n; }
function drawBar() {
  var bar = _root.querySelector('.nb-pick'), here = {}; _cards.forEach(function (c) { here[c.keys[0]] = 1; });
  _sel.forEach(function (k) { if (!here[k]) _sel.delete(k); });
  bar.hidden = !_sel.size; if (!_sel.size) return;
  bar.querySelector('.nb-pick__n').textContent = _sel.size + ' chosen';
  options(bar.querySelector('select'), [['', 'Add to a study…']].concat(studies().map(function (x) { return [x.id, x.name]; }), [['+', 'New study…']]), '');
}
function draw() {
  build();
  var $ = function (q) { return _root.querySelector(q); }, order = {};
  var places = count(function (c) { return c.where; }), tags = count(function (c) { return c.tags; }), colors = count(function (c) { return c.color; });
  _cards.forEach(function (c) { order[c.where] = Math.min(order[c.where] || 1e12, c.order); });
  if (!tags[_f.tag]) _f.tag = ''; if (!places[_f.where]) _f.where = ''; if (!colors[_f.color]) _f.color = ''; if (!study()) _f.study = '';
  var named = function (n, name) { return function (k) { return [k, name(k) + ' (' + n[k] + ')']; }; };
  options($('#nb-where'), [['', 'All books and works']].concat(Object.keys(places).sort(function (a, b) { return order[a] - order[b]; }).map(named(places, String))), _f.where);
  options($('#nb-tag'), [['', 'All tags']].concat(Object.keys(tags).sort().map(named(tags, function (k) { return '#' + k; }))), _f.tag);
  options($('#nb-color'), [['', 'All colours']].concat(Object.keys(colors).map(named(colors, colorName))), _f.color);
  options($('#nb-study'), [['', 'No study chosen']].concat(studies().map(function (x) { return [x.id, 'Study: ' + x.name]; })), _f.study);
  _root.querySelectorAll('.nb-kind').forEach(function (b) {
    var k = b.dataset.k, n = k ? _cards.filter(function (c) { return c.kinds[k]; }).length : _cards.length;
    b.hidden = !n && k !== _f.kind; b.setAttribute('aria-pressed', String(k === _f.kind)); b.querySelector('span').textContent = ' ' + n;
  });
  var st = study(), list = visible(), box = $('#nb-list'), last = ''; box.textContent = '';
  $('.nb-sort').hidden = !!st; $('.nb-tools').hidden = !_cards.length && !st;
  if (st) {
    var h = el('div', 'nb-study'), r = el('div', 'nb-ed__row'), intro = el('textarea', 'nb-ed__note');
    intro.value = st.note || ''; intro.placeholder = 'Opening words for this study or lesson'; intro.setAttribute('aria-label', 'Opening words for this study');
    intro.addEventListener('change', function () { db.save(Object.assign({}, study(), { note: intro.value.trim() })); });
    r.append(btn('nb-link', 'Rename', function () { var n = (prompt('Name of the study or lesson:', st.name) || '').trim(); if (n) db.save(Object.assign({}, study(), { name: n })); }),
      btn('nb-link', 'Remove this study', function () { var id = st.id; _f.study = ''; removeWithUndo([id], 'The study was removed. What was in it is still in your notebook.'); }),
      btn('nb-link', 'Close this study', function () { _f.study = ''; draw(); }));
    h.append(el('h2', '', st.name), intro, r); box.append(h);
  }
  $('#nb-count').textContent = list.length === _cards.length ? list.length + (list.length === 1 ? ' item' : ' items') : list.length + ' of ' + _cards.length + ' items';
  $('#nb-clear').hidden = !(_f.q || _f.kind || _f.where || _f.tag || _f.color);
  if (!list.length) {
    var e = el('div', 'nb-empty');
    if (st && !st.items.length) e.append(el('p', '', 'Nothing is in this study yet. Close it, tick the boxes beside what you want, then choose the study in the bar at the foot of the page.'));
    else if (_cards.length) e.append(el('p', '', 'Nothing here matches.'));
    else {
      var ul = el('ul'); e.append(el('p', '', 'Nothing is saved yet.'), ul);
      [['/read/?ref=John+1', 'In the Bible', 'click a verse to highlight it or write a note.'], ['/library/', 'In a Library work', 'select any words, then choose a colour, Note or Save.']].forEach(function (x) { var li = el('li'), l = el('a', '', x[1]); l.href = x[0]; li.append(l, ', ' + x[2]); ul.append(li); });
    }
    box.append(e);
  }
  list.slice(0, _shown).forEach(function (c) { var g = groupOf(c); if (g && g !== last) { box.append(el('h2', 'nb-group', g)); last = g; } box.append(card(c)); });
  if (list.length > _shown) box.append(btn('nb-btn', 'Show more (' + (list.length - _shown) + ')', function () { _shown += 200; draw(); }));
  drawBar();
}

/* ── Writing a note, restoring a backup ────────────────────── */
function addNote(form) {
  var f = form.elements, refs = f.ref.value.split(/[;,]/).map(function (s) { return s.trim(); }).filter(Boolean), text = f.text.value.trim(), tags = splitTags(f.tags.value);
  if (!text) { f.text.focus(); return; }
  var parsed = refs.map(parseRef), wrong = refs.find(function (r, i) { return !parsed[i]; });
  if (wrong) { say('“' + wrong + '” is not a passage this page knows. Write it like John 3:16, or leave it empty.'); f.ref.focus(); return; }
  if (!refs.length) db.save({ id: db.newId('m_'), what: 'note', title: words(text, 60), quote: '', note: text, tags: tags });
  parsed.forEach(function (p) { var n = createNoteV2(p, text); if (tags.length) db.save(Object.assign({}, n, { tags: tags })); });
  form.reset(); form.closest('details').open = false; say('Your note is saved.');
}
function restore(file) {
  readBackupFile(file).then(function (data) {
    // Files from the old "Export notes" button hold only { "John 3:16": { highlight, note, tags } }.
    if (data && typeof data === 'object' && !data._schema) { var ks = Object.keys(data); if (ks.length && ks.every(function (k) { var v = data[k]; return v && typeof v === 'object' && ('highlight' in v || 'note' in v || 'tags' in v); })) data = { notes: data }; }
    var box = document.getElementById('nb-restore'); box.hidden = false; box.textContent = '';
    var go = function (mode) { return function () {
      (mode === 'replace' ? downloadBackup() : Promise.resolve()).then(function () { return importAll(data, { mode: mode }); })
        .then(function (ok) { if (ok === false) throw new Error('the browser has no room for all of it'); location.reload(); })
        .catch(function (e) { say('The file could not be restored: ' + e.message); }); }; };
    box.append(el('p', 'nb-restore__what', 'This file holds:\n' + summarise(data)), btn('nb-btn nb-btn--go', 'Add it to what is here', go('merge')), btn('nb-btn', 'Replace what is here', go('replace')), btn('nb-btn', 'Cancel', function () { box.hidden = true; }),
      el('p', 'nb-small', 'Adding keeps everything from both sides. Replacing first downloads a backup of what is here now.'));
  }).catch(function (e) { say('That file could not be read: ' + e.message); });
}

export function initNotebook() {
  _root = document.getElementById('nb-page'); if (!_root) return;
  var $ = function (q) { return _root.querySelector(q); }, t;
  var fresh = function () { _shown = 60; draw(); };
  KINDS.forEach(function (k) { var b = btn('nb-kind', k[1], function () { _f.kind = k[0]; fresh(); }); b.dataset.k = k[0]; b.append(el('span', '')); $('.nb-kinds').append(b); });
  $('#nb-q').addEventListener('input', function () { clearTimeout(t); t = setTimeout(function () { _f.q = $('#nb-q').value; fresh(); }, 150); });
  [['#nb-where', 'where'], ['#nb-tag', 'tag'], ['#nb-color', 'color'], ['#nb-study', 'study'], ['#nb-sort', 'sort']].forEach(function (x) { $(x[0]).addEventListener('change', function () { _f[x[1]] = this.value; fresh(); }); });
  $('#nb-clear').addEventListener('click', function () { _f.q = _f.kind = _f.where = _f.tag = _f.color = ''; $('#nb-q').value = ''; fresh(); });
  $('#nb-new').addEventListener('submit', function (e) { e.preventDefault(); addNote(this); });
  $('#nb-newstudy').addEventListener('click', function () { newStudy([]); });
  $('#nb-doprint').addEventListener('click', printOut);
  $('#nb-dotext').addEventListener('click', function () { download(asDocument(), heading().replace(/[^\p{L}\p{N}]+/gu, '-').toLowerCase() + '.txt'); });
  $('#nb-docopy').addEventListener('click', function () { copyText(asDocument()).then(function (ok) { say(ok ? 'Copied.' : 'The browser did not allow copying.'); }); });
  var chosen = function () { return _cards.filter(function (c) { return _sel.has(c.keys[0]); }); };
  $('.nb-pick select').addEventListener('change', function () { var v = this.value, cs = chosen(); _sel.clear(); if (v === '+') newStudy(cs); else if (v) addTo(v, cs); draw(); });
  $('#nb-pick-tag').addEventListener('keydown', function (e) {
    if (e.key !== 'Enter') return;
    var tg = splitTags(this.value), cs = chosen().filter(function (c) { return !c.fixed; }); if (!tg.length) return;
    cs.forEach(function (c) { setTags(c, c.tags.concat(tg.filter(function (x) { return c.tags.indexOf(x) === -1; }))); }); this.value = ''; say('Tagged.');
  });
  $('#nb-pick-none').addEventListener('click', function () { _sel.clear(); draw(); });
  $('#nb-backup').addEventListener('click', function () { downloadBackup(); });
  $('#nb-file').addEventListener('change', function () { if (this.files[0]) restore(this.files[0]); this.value = ''; });
  return db.ready().then(function () {
    draw();
    db.onChange(function () { if (!_root.querySelector('.nb-card__edit')) draw(); });
    var id = decodeURIComponent(location.hash.slice(1)), d = id && db.item(id);
    if (d && d.what === 'study') { _f.study = id; draw(); }
    else if (d) {
      _shown = 1e6; draw();
      var c = Array.prototype.find.call(_root.querySelectorAll('.nb-card'), function (x) { return x.dataset.key === id; });
      if (c) { c.scrollIntoView({ block: 'center' }); c.classList.add('nb-card--here'); }
    }
    _root.dataset.ready = '1';
  });
}

/* notes-db.js — Where a reader's notes, highlights and snippets are kept.
 *
 * Three kinds of item, all with a stable id:
 *   v  a whole verse:  { highlight, note, tags }      id "v:John 3:16"   (the old bsw_notes)
 *   n  a verse note:   { id, bookId, ch, v, text … }  id "n_…"           (the old bsw_notes_v2)
 *   m  a mark: words picked out in the Bible or a Library work, or a saved place   id "m_…"
 *
 * The full store is the browser's database (IndexedDB), which has room for everything. Verse items are
 * also written to their old localStorage keys, so every one has two copies and a page can read them at
 * once, before the database opens. Marks go to localStorage only until the database has them.
 *
 * Rules that keep notes from being lost:
 *   - a localStorage copy is never out of date: when it cannot be written (store full) it is removed;
 *   - so on loading, anything found in either place is kept, and the newer of two copies wins;
 *   - restoring a backup adds and never drops: where two texts differ, the older one stays under `earlier`.
 *
 * CHANGE? This file must import nothing: pages load it from its own address and the bundles point to the
 *   same address (EXTERNAL_STABLE in tools/build-assets.mjs), so there is one copy of the list in memory.
 *   Never renumber DB_V without an upgrade step that keeps the `items` table.
 * VERIFY: node tools/check-pages.mjs --notes
 */
'use strict';

var VERSE_KEY = 'bsw_notes', NOTE_KEY = 'bsw_notes_v2', MARK_KEY = 'bsw_marks';
var DB = 'kbs-notes', DB_V = 1, TABLE = 'items';

var _items = null;          // id → { id, kind, d }
var _db = null;             // the open database, or null
var _ready = null;          // promise: true when the database is in use
var _subs = [];
var _channel = null;
var _count = 0;
var _gone = new Set();     // removed before the database opened; not to be read back from it

/* ── Small helpers ─────────────────────────────────────────── */
function _read(key, fallback) {
  try { var v = JSON.parse(localStorage.getItem(key)); return v && typeof v === 'object' ? v : fallback; }
  catch (e) { return fallback; }
}
function _write(key, val) {
  try { localStorage.setItem(key, JSON.stringify(val)); return true; } catch (e) { return false; }
}
function _hash(s) { var h = 5381; for (var i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) | 0; return (h >>> 0).toString(36); }
function _copy(x) { return JSON.parse(JSON.stringify(x)); }
function _time(d) { return +(d.updated || d.created || 0) || 0; }
function _empty(d) { return !d || (!d.highlight && !d.note && !(d.tags && d.tags.length) && !(d.earlier && d.earlier.length)); }
export function newId(prefix) { return prefix + Date.now().toString(36) + '_' + (_count++).toString(36) + Math.random().toString(36).slice(2, 6); }

// Turn the three stored shapes into one list of items. A note that has no id gets one made from its
// content, so reading it twice gives the same item.
function _itemsFrom(verses, notes, marks) {
  var out = [];
  if (verses && typeof verses === 'object' && !Array.isArray(verses)) Object.keys(verses).forEach(function (ref) {
    if (!_empty(verses[ref])) out.push({ id: 'v:' + ref, kind: 'v', d: verses[ref] });
  });
  (Array.isArray(notes) ? notes : []).forEach(function (n) {
    if (!n || typeof n !== 'object') return;
    if (!n.id) n.id = 'n_' + _hash(JSON.stringify(n));
    out.push({ id: String(n.id), kind: 'n', d: n });
  });
  (Array.isArray(marks) ? marks : []).forEach(function (m) { if (m && m.id) out.push({ id: String(m.id), kind: 'm', d: m }); });
  return out;
}

function _load() {
  if (_items) return _items;
  _items = new Map();
  _itemsFrom(_read(VERSE_KEY, {}), _read(NOTE_KEY, []), _read(MARK_KEY, [])).forEach(function (it) { _items.set(it.id, it); });
  return _items;
}

// Two copies of one item: keep the newer, and lose nothing the older had.
export function mergeItem(a, b) {
  if (!a) return b; if (!b) return a;
  var bNewer = _time(b.d) > _time(a.d), win = _copy(bNewer ? b : a), old = bNewer ? a : b, d = win.d, o = old.d;
  var field = win.kind === 'n' ? 'text' : 'note', earlier = (d.earlier || []).slice();
  (o.earlier || []).concat(o[field] ? [o[field]] : []).forEach(function (t) {
    if (t && !d[field]) d[field] = t;
    else if (t && t !== d[field] && earlier.indexOf(t) === -1) earlier.push(t);
  });
  if (earlier.length) d.earlier = earlier;
  ['tags', 'items'].forEach(function (k) {
    if (!Array.isArray(o[k])) return;
    d[k] = (d[k] || []).concat(o[k].filter(function (t) { return (d[k] || []).indexOf(t) === -1; }));
  });
  Object.keys(o).forEach(function (k) { if (d[k] === undefined || d[k] === null || d[k] === false || d[k] === '') d[k] = o[k]; });
  return win;
}

/* ── The localStorage copies ───────────────────────────────── */
// Write one item's copy, changing nothing else there. False when there was no room: the copy is then taken
// out, so that what is left in localStorage is never older than the database.
function _mirror(id, it) {
  var kind = it ? it.kind : (id.slice(0, 2) === 'v:' ? 'v' : id.slice(0, 2) === 'm_' ? 'm' : 'n');
  var key = kind === 'v' ? VERSE_KEY : kind === 'm' ? MARK_KEY : NOTE_KEY, all = _read(key, kind === 'v' ? {} : []), had;
  if (kind === 'v') {
    had = all[id.slice(2)] !== undefined; delete all[id.slice(2)];
    if (it) { var withIt = Object.assign({}, all); withIt[id.slice(2)] = it.d; if (_write(key, withIt)) return true; }
  } else {
    var at = all.findIndex(function (n) { return n && String(n.id) === id; });
    had = at !== -1;
    if (it) { var next = all.slice(); if (had) next[at] = it.d; else next.push(it.d); if (_write(key, next)) return true; }
    if (had) all.splice(at, 1);
  }
  if (had) {
    if (kind === 'm' && !all.length) { try { localStorage.removeItem(key); } catch (e) {} }
    else _write(key, all);
  }
  return !it;
}

// Many at once (a restore): each list is written once. Returns the ids that have no copy.
function _mirrorMany(ids) {
  var left = [];
  if (ids.length < 20) { ids.forEach(function (id) { if (!_mirror(id, _items.get(id) || null)) left.push(id); }); return left; }
  var all = exportNotes();
  if (!_write(VERSE_KEY, all.notes)) { left = left.concat(Object.keys(all.notes).map(function (r) { return 'v:' + r; })); try { localStorage.removeItem(VERSE_KEY); } catch (e) {} }
  if (!_write(NOTE_KEY, all.notes_v2)) { left = left.concat(all.notes_v2.map(function (n) { return String(n.id); })); try { localStorage.removeItem(NOTE_KEY); } catch (e) {} }
  ids.forEach(function (id) { if (id.slice(0, 2) === 'm_' && !_mirror(id, _items.get(id) || null)) left.push(id); });
  return left;
}

/* ── The database ──────────────────────────────────────────── */
function _open() {
  return new Promise(function (resolve) {
    var done = false, finish = function (db) { if (!done) { done = true; resolve(db); } else if (db) db.close(); };
    try {
      var rq = indexedDB.open(DB, DB_V);
      rq.onupgradeneeded = function () { if (!rq.result.objectStoreNames.contains(TABLE)) rq.result.createObjectStore(TABLE, { keyPath: 'id' }); };
      rq.onsuccess = function () { rq.result.onversionchange = function () { rq.result.close(); _db = null; }; finish(rq.result); };
      rq.onerror = rq.onblocked = function () { finish(null); };
      setTimeout(function () { finish(null); }, 5000);    // some browsers never answer in private mode
    } catch (e) { finish(null); }
  });
}
function _tx(mode, work) {
  return new Promise(function (resolve, reject) {
    var t = _db.transaction(TABLE, mode), rq = work(t.objectStore(TABLE));
    t.oncomplete = function () { resolve(rq && rq.result); };
    t.onerror = t.onabort = function () { reject(t.error || new Error('database')); };
  });
}
function _say(ids) {
  _subs.forEach(function (fn) { try { fn(ids); } catch (e) { console.error(e); } });
  try { if (_channel) _channel.postMessage(ids); } catch (e) {}
}

// Open the database and join it with what localStorage holds. Safe to call often.
export function ready() {
  if (_ready) return _ready;
  _load();
  _ready = _open().then(function (db) {
    if (!db) return false;
    _db = db;
    return _tx('readonly', function (s) { return s.getAll(); }).then(function (rows) {
      var stored = new Map(rows.filter(function (r) { return !_gone.has(r.id); }).map(function (r) { return [r.id, r]; })), put = [], changed = [], heal = [];
      stored.forEach(function (row, id) {
        var mine = _items.get(id);
        if (mine && JSON.stringify(mine.d) === JSON.stringify(row.d)) return;
        // A copy with no date was written by an older version of the site after ours: it is the newer one.
        if (mine && (!_time(mine.d) || _time(mine.d) >= _time(row.d))) { put.push(mine); return; }
        _items.set(id, row); changed.push(id);
        if (row.kind !== 'm') heal.push(id);               // puts back a copy that was cleared away
      });
      if (heal.length) _mirrorMany(heal);
      _items.forEach(function (it, id) { if (!stored.has(id)) put.push(it); });
      var waiting = _read(MARK_KEY, []).map(function (m) { return String(m && m.id); });
      return (put.length ? _tx('readwrite', function (s) { put.forEach(function (it) { s.put(it); }); }) : Promise.resolve()).then(function () {
        waiting.forEach(function (id) { _mirror(id, null); });
        if (changed.length) _say(changed);
        return true;
      });
    });
  }).catch(function (e) { console.error('[notes] the database is not in use:', e); _db = null; return false; });
  // Another tab saved something: take its copy.
  try {
    _channel = new BroadcastChannel(DB);
    _channel.onmessage = function (e) {
      if (!_db || !Array.isArray(e.data)) return;
      Promise.all(e.data.map(function (id) {
        return _tx('readonly', function (s) { return s.get(id); }).then(function (r) { if (r) _items.set(id, r); else _items.delete(id); });
      })).then(function () { _subs.forEach(function (fn) { fn(e.data); }); }, function () {});
    };
  } catch (e) {}
  return _ready;
}

// Save (or, with null, remove) items. The promise gives false when an item could be kept in neither place.
function _save(ids) {
  ids.forEach(function (id) { if (_items.has(id)) _gone.delete(id); else _gone.add(id); });
  var left = _mirrorMany(ids);
  var ok = ready().then(function (on) {
    if (!on || !_db) return !left.length;
    return _tx('readwrite', function (s) {
      ids.forEach(function (id) { var it = _items.get(id); if (it) s.put(it); else s.delete(id); });
    }).then(function () {
      var marks = ids.filter(function (id) { return _items.has(id) && _items.get(id).kind === 'm'; });
      marks.forEach(function (id) { _mirror(id, null); });   // the database has it; free the space
      return true;
    }, function () { return !left.length; });
  });
  ok.then(function (good) {
    _say(ids);
    if (!good) try { window.dispatchEvent(new CustomEvent('kbs:notes-full')); } catch (e) {}
  });
  return ok;
}

/* ── Reading and writing ───────────────────────────────────── */
export function onChange(fn) { _subs.push(fn); }

export function verses() {            // { ref: { highlight, note, tags } }
  var out = {}; _load().forEach(function (it) { if (it.kind === 'v') out[it.id.slice(2)] = it.d; }); return out;
}
export function verse(ref) { var it = _load().get('v:' + ref); return it ? it.d : null; }
export function saveVerse(ref, d) {
  _load();
  if (_empty(d)) _items.delete('v:' + ref);
  else { d = _copy(d); d.updated = Date.now(); if (!d.created) d.created = d.updated; _items.set('v:' + ref, { id: 'v:' + ref, kind: 'v', d: d }); }
  return _save(['v:' + ref]);
}

function _list(kind) { var out = []; _load().forEach(function (it) { if (it.kind === kind) out.push(it.d); }); return out; }
export function notes() { return _list('n'); }
export function marks() { return _list('m'); }
export function item(id) { var it = _load().get(id); return it ? it.d : null; }
// Save one note or mark. `d.id` decides which: an id from newId('m_') is a mark.
export function save(d) {
  _load();
  d = _copy(d); d.updated = Date.now(); if (!d.created) d.created = d.updated;
  _items.set(String(d.id), { id: String(d.id), kind: String(d.id).slice(0, 2) === 'm_' ? 'm' : 'n', d: d });
  return _save([String(d.id)]);
}
export function remove(id) { _load(); _items.delete(String(id)); return _save([String(id)]); }

/* ── Backup and restore ────────────────────────────────────── */
// Everything, as the three lists a backup holds. Call ready() first or marks may be missing.
export function exportNotes() {
  var by = function (a, b) { return a.id < b.id ? -1 : 1; };
  return { notes: verses(), notes_v2: notes(), marks: marks().sort(by) };
}
// The same, as the strings Drive sync keeps under their localStorage names.
export function exportRaw() {
  var all = exportNotes(), out = {};
  if (Object.keys(all.notes).length) out[VERSE_KEY] = JSON.stringify(all.notes);
  if (all.notes_v2.length) out[NOTE_KEY] = JSON.stringify(all.notes_v2);
  if (all.marks.length) out[MARK_KEY] = JSON.stringify(all.marks);
  return out;
}
// Put a backup back. 'merge' keeps everything from both sides; 'replace' makes each list that the backup
// holds exactly the backup's. Lists the backup does not hold are left alone either way.
export function importNotes(data, mode) {
  return ready().then(function () {
    var touched = {};
    var incoming = _itemsFrom(data.notes && _copy(data.notes), data.notes_v2 && _copy(data.notes_v2), data.marks && _copy(data.marks));
    if (mode === 'replace') {
      _items.forEach(function (it, id) {
        if ((it.kind === 'v' && data.notes) || (it.kind === 'n' && data.notes_v2) || (it.kind === 'm' && data.marks)) { touched[id] = 1; _items.delete(id); }
      });
    }
    incoming.forEach(function (it) {
      var had = _items.get(it.id), now = mergeItem(had, it);
      if (had && JSON.stringify(had.d) === JSON.stringify(now.d)) return;
      _items.set(it.id, now); touched[it.id] = 1;
    });
    return Object.keys(touched).length ? _save(Object.keys(touched)) : true;
  });
}

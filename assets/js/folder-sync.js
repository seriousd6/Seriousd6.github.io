/* folder-sync.js — keeps the reader's study data in a file in a folder they choose.

   INTENT: a person who studies on more than one computer picks a folder once (Settings → Sync folder),
   usually one that OneDrive, Dropbox, iCloud Drive or another sync app already copies between their
   computers. The site keeps one file there, kbs-study.json, and the folder's own app carries it to the
   other computers. There is no server and no account: the file goes only where the folder goes.
   It uses the browser's File System Access API (Chrome, Edge and Opera on a computer); other browsers
   are pointed to the backup file in My Study.

   How a sync goes (_syncOnce): read the file; join its notes, highlights and snippets with this browser's
   (notes-db.js keeps both sides of each item); then, key by key, take the file's value only where this
   browser has not changed that key since the last sync, so neither computer overwrites the other's new
   work; then write the joined result back. It runs when a page opens, a few seconds after a note is saved,
   every minute while something has changed, and when the page is hidden.

   CHANGE? The folder handle lives in IndexedDB (kbs-sync), the bookkeeping in localStorage
   (bsw_sync_folder: the folder's name, when it last synced, and a fingerprint of each key as it was
   then). Neither is ever written into the file. tools/check-pages.mjs puts a stand-in folder in
   window.__kbsSyncFolder; nothing else sets it.
   VERIFY: Settings → Choose a folder → "Synced"; kbs-study.json appears there. Save a note, wait a few
   seconds: the file changes. Copy the file to another browser's folder and choose it there: the note
   arrives, and both browsers' own notes are kept. */
'use strict';

import * as db from './notes-db.js';

var FILE = 'kbs-study.json';
var STATE_KEY = 'bsw_sync_folder';
var SKIP = { bsw_sync_folder: 1, bsw_sync_state: 1, bsw_storage_v: 1, bsw_notes_v2_migrated: 1 };
var NOTE_KEYS = { bsw_notes: 'notes', bsw_notes_v2: 'notes_v2', bsw_marks: 'marks' };   // joined by notes-db.js

var _handle = null, _queue = Promise.resolve(), _started = false, _listening = false, _timer = 0, _lastHash = '';

export function supported() { return typeof window.showDirectoryPicker === 'function' || !!window.__kbsSyncFolder; }
export function connected() { return !!_state().name; }

/* ── bookkeeping ─────────────────────────────────────────── */
function _state() { try { return JSON.parse(localStorage.getItem(STATE_KEY) || '{}') || {}; } catch (e) { return {}; } }
function _setState(s) { try { localStorage.setItem(STATE_KEY, JSON.stringify(s)); } catch (e) {} }
function _hash(s) {
  if (s === undefined || s === null) return '';
  var h = 5381; for (var i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) | 0;
  return h.toString(36) + '.' + s.length;
}

/* ── the folder handle, kept between visits ──────────────── */
function _idb(mode, fn) {
  return new Promise(function (resolve, reject) {
    var q = indexedDB.open('kbs-sync', 1);
    q.onupgradeneeded = function () { q.result.createObjectStore('h'); };
    q.onerror = function () { reject(q.error); };
    q.onsuccess = function () {
      var t, r;
      try { t = q.result.transaction('h', mode); r = fn(t.objectStore('h')); }
      catch (e) { q.result.close(); reject(e); return; }        // e.g. a handle the browser cannot keep
      t.oncomplete = function () { q.result.close(); resolve(r && r.result); };
      t.onerror = t.onabort = function () { q.result.close(); reject(t.error); };
    };
  });
}
function _loadHandle() {
  if (_handle) return Promise.resolve(_handle);
  if (window.__kbsSyncFolder) return Promise.resolve(_handle = window.__kbsSyncFolder);
  return _idb('readonly', function (s) { return s.get('dir'); }).then(function (h) { return (_handle = h || null); }, function () { return null; });
}
function _keepHandle(h) {
  _handle = h;
  if (h === window.__kbsSyncFolder) return Promise.resolve();
  return _idb('readwrite', function (s) { s.put(h, 'dir'); }).catch(function () {});
}
// 'granted', 'prompt' (the browser wants a click first) or 'none'.
export function access() {
  return _loadHandle().then(function (h) {
    if (!h) return 'none';
    if (!h.queryPermission) return 'granted';
    return h.queryPermission({ mode: 'readwrite' }).then(function (p) { return p === 'granted' ? 'granted' : p === 'prompt' ? 'prompt' : 'none'; });
  });
}

/* ── what this browser holds ─────────────────────────────── */
function _local() {
  var data = {};
  try {
    for (var i = 0; i < localStorage.length; i++) {
      var k = localStorage.key(i);
      if (k && k.indexOf('bsw_') === 0 && !SKIP[k] && !NOTE_KEYS[k]) data[k] = localStorage.getItem(k);
    }
  } catch (e) {}
  return data;
}
function _snapshot() {
  var data = _local(), raw = db.exportRaw();
  Object.keys(raw).forEach(function (k) { data[k] = raw[k]; });
  return data;
}
function _fingerprint(data) {
  return _hash(Object.keys(data).sort().map(function (k) { return k + '\u0000' + data[k]; }).join('\u0001'));
}

/* ── the file ────────────────────────────────────────────── */
function _read(dir) {
  return dir.getFileHandle(FILE).then(function (f) { return f.getFile(); }).then(function (f) { return f.text(); })
    .then(function (t) { var j = JSON.parse(t); return j && typeof j.data === 'object' ? j : null; },
          function (e) { if (e && e.name === 'NotFoundError') return null; throw e; });
}
function _write(dir, data) {
  var body = JSON.stringify({ app: 'Kingdom Bible Study', savedAt: new Date().toISOString(), data: data }, null, 1);
  return dir.getFileHandle(FILE, { create: true }).then(function (f) { return f.createWritable(); })
    .then(function (w) { return w.write(body).then(function () { return w.close(); }); });
}

// One sync. Resolves to { took: keys taken from the file, wrote: whether the file was written }.
function _syncOnce(dir) {
  var st = _state(), base = st.keys || {}, took = [];
  return db.ready().then(function () { return _read(dir); }).then(function (file) {
    var theirs = (file && file.data) || {};
    var notes = {};
    Object.keys(NOTE_KEYS).forEach(function (k) {
      if (typeof theirs[k] === 'string') try { notes[NOTE_KEYS[k]] = JSON.parse(theirs[k]); } catch (e) {}
    });
    return (Object.keys(notes).length ? db.importNotes(notes, 'merge') : Promise.resolve(true)).then(function () {
      var mine = _local(), keys = {};
      [theirs, mine, base].forEach(function (o) { Object.keys(o).forEach(function (k) { keys[k] = 1; }); });
      Object.keys(keys).forEach(function (k) {
        if (k.indexOf('bsw_') !== 0 || SKIP[k] || NOTE_KEYS[k]) return;
        var t = theirs[k], m = mine[k];
        if (t !== undefined && typeof t !== 'string') return;
        if (_hash(t) === _hash(m) || _hash(m) !== (base[k] || '')) return;   // the same, or changed here: keep ours
        try { if (t === undefined) localStorage.removeItem(k); else localStorage.setItem(k, t); took.push(k); } catch (e) {}
      });
      var now = _snapshot(), kept = {};
      Object.keys(now).forEach(function (k) { kept[k] = _hash(now[k]); });
      var same = file && _fingerprint(theirs) === _fingerprint(now);
      return (same ? Promise.resolve() : _write(dir, now)).then(function () {
        _lastHash = _fingerprint(now);
        _setState({ name: st.name || dir.name, at: new Date().toISOString(), keys: kept });
        return { took: took, wrote: !same };
      });
    });
  });
}

// Runs one sync after any that is under way. Never rejects: the result says what happened.
export function syncNow() {
  var run = _queue.then(function () {
    return access().then(function (a) {
      if (a !== 'granted') return { error: a === 'prompt' ? 'prompt' : 'none' };
      return _syncOnce(_handle).catch(function (e) { console.warn('[sync folder]', e); return { error: (e && e.message) || String(e) }; });
    });
  });
  _queue = run.then(function () {}, function () {});
  return run;
}

/* ── choosing and forgetting the folder ──────────────────── */
export function choose() {
  var pick = window.__kbsSyncFolder ? Promise.resolve(window.__kbsSyncFolder)
    : window.showDirectoryPicker({ id: 'kbs-sync', mode: 'readwrite', startIn: 'documents' });
  return pick.then(function (dir) {
    return _keepHandle(dir).then(function () {
      var st = _state(); _setState({ name: dir.name, keys: st.name === dir.name ? st.keys : {} });
      return syncNow();
    });
  });
}
export function allow() {
  return _loadHandle().then(function (h) {
    if (!h) return { error: 'none' };
    return h.requestPermission({ mode: 'readwrite' }).then(function (p) { return p === 'granted' ? syncNow() : { error: 'prompt' }; });
  });
}
export function forget() {
  _handle = null; clearInterval(_timer); _started = false;
  try { localStorage.removeItem(STATE_KEY); } catch (e) {}
  return _idb('readwrite', function (s) { s.delete('dir'); }).catch(function () {});
}

/* ── on every page, once a folder is chosen ──────────────── */
// A change taken from the file reaches pages that read localStorage only when they load, so when a sync
// at page load takes anything, the page is loaded once more (at most once a minute).
function _reloadOnce(res) {
  if (!res || !res.took || !res.took.length) return res;
  var last = +sessionStorage.getItem('kbs_sync_reload') || 0;
  if (Date.now() - last > 60000) { sessionStorage.setItem('kbs_sync_reload', String(Date.now())); location.reload(); }
  return res;
}
export function startFolderSync() {
  if (_started || !connected() || !supported()) return;
  _started = true;
  try { localStorage.removeItem('bsw_sync_state'); } catch (e) {}       // left by the Google Drive sync, now gone
  syncNow().then(_reloadOnce);
  _timer = setInterval(function () { if (_fingerprint(_snapshot()) !== _lastHash) syncNow(); }, 60000);
  if (_listening) return;
  _listening = true;
  var soon = 0;
  db.onChange(function () { if (!_started) return; clearTimeout(soon); soon = setTimeout(syncNow, 4000); });
  document.addEventListener('visibilitychange', function () {
    if (_started && document.visibilityState === 'hidden' && _fingerprint(_snapshot()) !== _lastHash) syncNow();
  });
}

/* ── Settings → Sync folder ──────────────────────────────── */
function _esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
function _when(iso) { try { return iso ? new Date(iso).toLocaleString() : 'not yet'; } catch (e) { return String(iso); } }

export function initFolderSyncSection() {
  var body = document.getElementById('sync-body');
  if (!body) return;
  try { localStorage.removeItem('bsw_sync_state'); } catch (e) {}
  var say = function (msg) { var el = document.getElementById('sync-status'); if (el) el.textContent = msg || ''; };
  var told = function (res) {
    if (res && res.error === 'prompt') { draw(); return; }
    if (res && res.error) { say('The folder could not be used: ' + res.error); return; }
    draw().then(function () {
      say(res.took.length ? 'Synced. Changes from your other computer were brought in; reloading…' : 'Synced.');
      if (res.took.length) setTimeout(function () { location.reload(); }, 800);
    });
  };
  var how = '<details class="sync-what"><summary>How it works</summary>' +
    '<p>Choose a folder that a sync app such as OneDrive, Dropbox or iCloud Drive already copies to your other computers, ' +
    'then choose the same folder on each of them. This site keeps one file there, <code>' + FILE + '</code>, with your notes, ' +
    'highlights, studies, bookmarks, plans, journal and progress. The file goes nowhere else: this site has no server and never sees it.</p>' +
    '<p>When the same note was changed on two computers, both versions are kept. Other changes made on this computer are never ' +
    'overwritten by the file. <a href="/privacy/">Privacy policy</a></p></details>';

  function draw() {
    if (!supported()) {
      body.innerHTML = '<p class="sync-note">This browser cannot keep a sync folder. Chrome or Edge on a computer can. ' +
        'Here, use <a href="/notes/#nb-keep">Download a backup</a> in My Study, and <em>Restore from a file</em> on your other device.</p>';
      return Promise.resolve();
    }
    return access().then(function (a) {
      var st = _state();
      if (a === 'granted' && st.name) {
        body.innerHTML = '<div class="sync-row"><span class="sync-badge sync-badge--on"><span class="sync-dot" aria-hidden="true"></span>Syncing with the folder <strong>' + _esc(st.name) + '</strong></span>' +
          '<span class="sync-last">Last synced: <strong>' + _esc(_when(st.at)) + '</strong></span></div>' +
          '<div class="sync-row"><button type="button" class="set-btn set-btn--primary" id="fs-now">Sync now</button>' +
          '<button type="button" class="set-btn" id="fs-choose">Choose another folder</button>' +
          '<button type="button" class="set-btn set-btn--danger" id="fs-stop">Stop syncing</button></div>' +
          how + '<div class="sync-status" id="sync-status" role="status" aria-live="polite"></div>';
      } else if (a === 'prompt') {
        body.innerHTML = '<div class="sync-row"><span class="sync-badge sync-badge--off"><span class="sync-dot" aria-hidden="true"></span>Paused: the browser asks again before this site may use <strong>' + _esc(st.name || 'the folder') + '</strong></span></div>' +
          '<div class="sync-row"><button type="button" class="set-btn set-btn--primary" id="fs-allow">Allow and sync</button>' +
          '<button type="button" class="set-btn set-btn--danger" id="fs-stop">Stop syncing</button></div>' +
          '<p class="sync-note">To be asked less often, choose “Allow on every visit” when the browser offers it.</p>' +
          how + '<div class="sync-status" id="sync-status" role="status" aria-live="polite"></div>';
      } else {
        body.innerHTML = '<div class="sync-row"><span class="sync-badge sync-badge--off"><span class="sync-dot" aria-hidden="true"></span>Not syncing</span>' +
          '<button type="button" class="set-btn set-btn--primary" id="fs-choose">Choose a folder</button></div>' +
          how + '<div class="sync-status" id="sync-status" role="status" aria-live="polite"></div>';
      }
      var on = function (id, fn) { var b = document.getElementById(id); if (b) b.addEventListener('click', fn); };
      on('fs-now', function () { say('Syncing…'); syncNow().then(told); });
      on('fs-allow', function () { say('Syncing…'); allow().then(told); });
      on('fs-choose', function () {
        choose().then(function (res) { clearInterval(_timer); _started = false; startFolderSync(); told(res); },
          function (e) { if (!e || e.name !== 'AbortError') say('The folder could not be used: ' + ((e && e.message) || e)); });
      });
      on('fs-stop', function () { forget().then(draw).then(function () { say('Stopped. The file stays in the folder.'); }); });
    });
  }
  db.ready().then(draw);
}

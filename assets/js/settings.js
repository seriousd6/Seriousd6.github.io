/*
 * settings.js — Settings → Offline data manager.
 *
 * The site is lazy/light by default (only what you read is cached). This page lets a
 * user opt in to storing whole features for offline use, and purge them again to
 * reclaim space. Each feature group comes from data/offline-manifest.json (built by
 * scripts/build-offline-manifest.py); downloading/purging is delegated to the service
 * worker (sw.js OFFLINE_DOWNLOAD / OFFLINE_PURGE), which streams OFFLINE_PROGRESS back.
 *
 * INTENT: Keep all heavy fetching in the SW (one cache, survives navigation) and keep
 *   this file to UI + messaging. Per-group "downloaded" state is remembered in
 *   localStorage so the UI can show status without scanning thousands of cache entries.
 * CHANGE? Message contract with sw.js: send {type:'OFFLINE_DOWNLOAD'|'OFFLINE_PURGE',
 *   group, urls}; receive {type:'OFFLINE_PROGRESS', group, done, total, phase}. If the
 *   manifest group shape changes, update renderGroups().
 * VERIFY: Settings → Offline → Download "Maps & timeline" → bar fills to 100%, status
 *   becomes "Downloaded", storage-used figure rises; Remove returns it to "Not stored".
 */
(function () {
  'use strict';

  var MANIFEST_URL = '../data/offline-manifest.json';
  var PAGES_URL = '../assets/offline-pages.json';   // each category's pages, listed by the build (tools/build-offline-pages.mjs)
  var SUMMARY_URL = '../assets/offline-summary.json';   // each category's counts and size only (the same build), for the list
  var LS_PREFIX = 'bsw_offline_';            // bsw_offline_{group} = what was stored ('count:bytes'; '1' from before 2026-12-20)
  var manifest = null;
  var busy = {};                             // group → true while in flight

  function $(id) { return document.getElementById(id); }
  function fmtBytes(b) {
    if (b >= 1073741824) return (b / 1073741824).toFixed(1) + ' GB';
    if (b >= 1048576) return (b / 1048576).toFixed(0) + ' MB';
    if (b >= 1024) return (b / 1024).toFixed(0) + ' KB';
    return b + ' B';
  }
  function stamp(g) { return g.count + ':' + g.bytes; }
  function storedAs(id) { try { return localStorage.getItem(LS_PREFIX + id) || ''; } catch (e) { return ''; } }
  function isStored(id) { return !!storedAs(id); }
  // stored, and nothing added or changed since: otherwise the category offers an update
  function isCurrent(id) { var g = groupById(id); return !!g && storedAs(id) === stamp(g); }
  function setStored(id, v) { try { v ? localStorage.setItem(LS_PREFIX + id, stamp(groupById(id))) : localStorage.removeItem(LS_PREFIX + id); } catch (e) {} }
  function sizeText(g) {
    var n = g.pageCount, f = g.fileCount;
    return fmtBytes(g.bytes) + ' · ' + (n ? n.toLocaleString() + (n === 1 ? ' page' : ' pages') + (f ? ' and ' : '') : '') +
      (f ? f.toLocaleString() + (f === 1 ? ' file' : ' files') : '');
  }

  // ── service worker plumbing ───────────────────────────────────────────────
  function swController() {
    return (navigator.serviceWorker && navigator.serviceWorker.controller) || null;
  }
  function sendSW(msg) {
    var c = swController();
    if (c) { c.postMessage(msg); return Promise.resolve(); }
    // Not yet controlled — fall back to the active registration.
    return navigator.serviceWorker.ready.then(function (reg) {
      if (reg.active) reg.active.postMessage(msg);
    });
  }

  var progressHandlers = {};   // group → fn(done,total,phase)
  if (navigator.serviceWorker) {
    navigator.serviceWorker.addEventListener('message', function (e) {
      var d = e.data || {};
      if (d.type !== 'OFFLINE_PROGRESS') return;
      var h = progressHandlers[d.group];
      if (h) h(d.done, d.total, d.phase);
    });
  }

  function runGroup(action, group, urls, onProgress) {
    return new Promise(function (resolve) {
      progressHandlers[group] = function (done, total, phase) {
        onProgress(done, total, phase);
        if (phase === 'done') { delete progressHandlers[group]; resolve(); }
      };
      sendSW({ type: action, group: group, urls: urls });
    });
  }

  // ── storage estimate ──────────────────────────────────────────────────────
  function refreshStorage() {
    if (!navigator.storage || !navigator.storage.estimate) return;
    navigator.storage.estimate().then(function (est) {
      var used = est.usage || 0, quota = est.quota || 0;
      $('set-storage').textContent = quota
        ? fmtBytes(used) + ' used of ~' + fmtBytes(quota) + ' available'
        : fmtBytes(used) + ' used';
    });
  }

  // ── rendering ─────────────────────────────────────────────────────────────
  function groupById(id) {
    return manifest.groups.filter(function (g) { return g.id === id; })[0];
  }

  function setStatus(id, text, cls) {
    var el = $('grp-status-' + id);
    if (el) { el.textContent = text; el.className = 'set-grp__status ' + (cls || ''); }
  }
  function setBar(id, pct) {
    var bar = $('grp-bar-' + id), wrap = $('grp-barwrap-' + id);
    if (wrap) wrap.style.display = pct == null ? 'none' : 'block';
    if (bar) bar.style.width = (pct || 0) + '%';
  }
  function refreshButtons(id) {
    var dl = $('grp-dl-' + id), rm = $('grp-rm-' + id);
    var b = !!busy[id], stored = isStored(id), current = isCurrent(id);
    if (dl) { dl.disabled = b || current; dl.textContent = current ? 'Stored' : stored ? 'Update' : 'Download'; }
    if (rm) { rm.disabled = b || !stored; }
    // Each button names its category to a screen reader ("Download Biblepedia"), not only "Download" (WCAG 2.4.6).
    var card = (dl || rm) && (dl || rm).closest('.set-grp'), lab = card && card.querySelector('.set-grp__label');
    var name = lab ? lab.textContent.trim() : '';
    if (name && dl) dl.setAttribute('aria-label', dl.textContent + ' ' + name);
    if (name && rm) rm.setAttribute('aria-label', 'Remove ' + name);
  }

  function download(id) {
    var g = groupById(id);
    if (!g || busy[id]) return;
    busy[id] = true; refreshButtons(id);
    setStatus(id, 'Downloading…', 'set-grp__status--working'); setBar(id, 0);
    urlsOf(g).then(function (urls) { return runGroup('OFFLINE_DOWNLOAD', id, urls, function (done, total, phase) {
      setBar(id, total ? Math.round(done / total * 100) : 100);
    }); }).then(function () {
      busy[id] = false; setStored(id, true);
      setStatus(id, 'Downloaded', 'set-grp__status--done'); setBar(id, null);
      refreshButtons(id); refreshStorage();
    });
  }

  function purge(id) {
    var g = groupById(id);
    if (!g || busy[id]) return;
    busy[id] = true; refreshButtons(id);
    setStatus(id, 'Removing…', 'set-grp__status--working'); setBar(id, 0);
    urlsOf(g).then(function (urls) { return runGroup('OFFLINE_PURGE', id, urls, function (done, total, phase) {
      setBar(id, total ? Math.round(done / total * 100) : 100);
    }); }).then(function () {
      busy[id] = false; setStored(id, false);
      setStatus(id, 'Not stored', ''); setBar(id, null);
      refreshButtons(id); refreshStorage();
    });
  }

  function renderGroups() {
    var host = $('set-groups');
    // The page draws a card for each category (src/pages/settings/index.astro) so the list keeps
    // its height while the lists load; each is filled in place here, an empty category removed.
    var built = {};
    Array.prototype.forEach.call(host.querySelectorAll('.set-grp[data-grp]'), function (el) { built[el.dataset.grp] = el; });
    manifest.groups.forEach(function (g) {
      var card = built[g.id];
      delete built[g.id];
      if (!g.count) { if (card) card.remove(); return; }
      var stored = isStored(g.id), current = isCurrent(g.id);
      if (!card) { card = document.createElement('div'); host.appendChild(card); }
      card.className = 'set-grp';
      card.innerHTML =
        '<div class="set-grp__main">' +
          '<div class="set-grp__head">' +
            '<span class="set-grp__label">' + g.label + '</span>' +
            '<span class="set-grp__size">' + sizeText(g) + '</span>' +
          '</div>' +
          '<div class="set-grp__desc">' + g.desc + '</div>' +
          '<div class="set-grp__barwrap" id="grp-barwrap-' + g.id + '" style="display:none">' +
            '<div class="set-grp__bar" id="grp-bar-' + g.id + '"></div>' +
          '</div>' +
        '</div>' +
        '<div class="set-grp__side">' +
          '<span class="set-grp__status ' + (current ? 'set-grp__status--done' : '') + '" id="grp-status-' + g.id + '">' +
            (current ? 'Downloaded' : stored ? 'Update available' : 'Not stored') + '</span>' +
          '<div class="set-grp__btns">' +
            '<button class="set-btn set-btn--dl" id="grp-dl-' + g.id + '" type="button">Download</button>' +
            '<button class="set-btn set-btn--rm" id="grp-rm-' + g.id + '" type="button">Remove</button>' +
          '</div>' +
        '</div>';
      $('grp-dl-' + g.id).addEventListener('click', function () { download(g.id); });
      $('grp-rm-' + g.id).addEventListener('click', function () { purge(g.id); });
      refreshButtons(g.id);
    });
    Object.keys(built).forEach(function (id) { built[id].remove(); });
  }

  function totalBytes() { return manifest.groups.reduce(function (s, g) { return s + g.bytes; }, 0); }

  async function downloadAll() {
    for (var i = 0; i < manifest.groups.length; i++) {
      var g = manifest.groups[i];
      if (g.count && !isCurrent(g.id)) {
        await new Promise(function (res) {
          download(g.id);
          var iv = setInterval(function () { if (!busy[g.id]) { clearInterval(iv); res(); } }, 300);
        });
      }
    }
  }
  async function purgeAll() {
    for (var i = 0; i < manifest.groups.length; i++) {
      var g = manifest.groups[i];
      if (g.count && isStored(g.id)) {
        await new Promise(function (res) {
          purge(g.id);
          var iv = setInterval(function () { if (!busy[g.id]) { clearInterval(iv); res(); } }, 300);
        });
      }
    }
  }

  // ── init ──────────────────────────────────────────────────────────────────
  // The data files come from data/offline-manifest.json, the pages from the build's list; a category is both.
  // The lists of files and pages (337 KB compressed) are read only when a category is downloaded or
  // removed; the list here is drawn from the summary (2 KB). Without the summary, from the lists.
  var _lists = null;
  function loadLists() {
    if (!_lists) {
      _lists = Promise.all([
        fetch(MANIFEST_URL).then(function (r) { return r.json(); }),
        fetch(PAGES_URL).then(function (r) { return r.ok ? r.json() : { groups: {} }; }).catch(function () { return { groups: {} }; })
      ]).then(function (both) {
        var m = both[0], pg = both[1].groups || {};
        m.groups.forEach(function (g) {
          var p = pg[g.id] || { pages: [], bytes: 0 };
          g.urls = (g.files || []).concat(p.pages);
          g.fileCount = (g.files || []).length;
          g.pageCount = p.pages.length;
          g.count = g.urls.length;
          g.bytes = (g.bytes || 0) + (p.bytes || 0);
        });
        return m;
      });
      _lists.catch(function () { _lists = null; });
    }
    return _lists;
  }
  function urlsOf(g) {
    if (g.urls) return Promise.resolve(g.urls);
    return loadLists().then(function (m) {
      var full = m.groups.filter(function (x) { return x.id === g.id; })[0];
      return (g.urls = full ? full.urls : []);
    });
  }
  fetch(SUMMARY_URL).then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); }).then(function (sum) {
    sum.groups.forEach(function (g) { g.fileCount = g.files; g.pageCount = g.pages; delete g.files; delete g.pages; });
    return sum;
  }).catch(function () { return loadLists(); }).then(function (m) {
    manifest = m;
    $('set-total').textContent = fmtBytes(totalBytes());
    renderGroups();
    refreshStorage();
    $('set-dl-all').addEventListener('click', function () {
      if (confirm('Download the whole site for offline use (' + fmtBytes(totalBytes()) + ')? This takes a while and uses a lot of storage.')) downloadAll();
    });
    $('set-purge-all').addEventListener('click', function () {
      if (confirm('Remove all downloaded offline data?')) purgeAll();
    });
  }).catch(function () {
    $('set-groups').innerHTML = '<p class="set-err">Could not load the offline catalogue. Reload and try again.</p>';
  });

  if (!('serviceWorker' in navigator)) {
    var warn = $('set-nosw');
    if (warn) warn.style.display = 'block';
  }
})();

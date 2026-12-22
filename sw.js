/* sw.js — Bible Study PWA service worker
 *
 * ── Cache strategy ─────────────────────────────────────────────────────────
 *   HTML pages       → network-first  (always fresh when online). On a weak connection a
 *                      page kept before is shown after NAV_WAIT_MS; the network answer
 *                      still refreshes the kept copy. Navigation preload starts the
 *                      request while the worker wakes.
 *   CSS / JS / fonts → cache-only once kept (APP_CACHE_V, stamped by the build from these
 *                      very bytes: a changed file always arrives under a new version).
 *   Icons, misc JSON → cache-first, refreshed in the background on each use.
 *   JSON data files  → cache-only once kept, in a PER-DATASET bucket (bsw-data-{seg}-{ver}),
 *                      so each dataset busts independently (see DATA_VERSIONS below). The
 *                      version is git's hash of the dataset, so a kept copy is never stale.
 *
 * ── How to invalidate on deploy ───────────────────────────────────────────
 *   • Changed CSS / JS                  → nothing to do. tools/build-assets.mjs replaces APP_CACHE_V
 *                                         with a hash of the emitted JS/CSS/fonts on every build, so a
 *                                         number typed here never reaches a reader: do NOT hand-bump it
 *                                         (sessions bumping it at once only made merge clashes).
 *                                         An icon or offline.html changed with no JS/CSS change does
 *                                         not change the hash; HTML pages are network-first anyway.
 *   • Changed any data under data/       → nothing to do. tools/stamp-data-versions.mjs sets
 *                                         every DATA_VERSIONS entry from git's hash of that
 *                                         dataset on every build: do NOT hand-bump them.
 *   • Emergency wipe of all data caches → change the 'bsw-data-' prefix in _dataCacheName
 *                                         and in the activate pattern together (e.g. to
 *                                         'bsw-data2-'); the old buckets then fall to the
 *                                         "older bsw-* cache" rule and are deleted.
 *   On activate, the current app shell and every current data bucket are kept. A data
 *   bucket whose version changed is KEPT as an old copy, not deleted: online, a file missing
 *   from the new bucket is fetched fresh and its old copy removed; offline, the old copy is
 *   served, so a reader's offline downloads survive data updates. An old copy is deleted
 *   when it is empty, and any older bsw-* cache is deleted.
 *
 * ── Rollback procedure ────────────────────────────────────────────────────
 *   1. Revert the bad commit and redeploy.
 *   2. Nothing else: the build gives the reverted data and JS/CSS new versions by itself.
 *   3. The F9 SW update toast prompts online users to reload; they get the
 *      reverted files immediately.  Offline users are unaffected until they
 *      come online and accept the update prompt.
 */

'use strict';

var APP_CACHE_V  = 'bsw-app-v234';  // bump when HTML/CSS/JS/icon changes

// ── Per-dataset data caches ────────────────────────────────────────────────
// A SINGLE global data cache meant every JSON tweak (e.g. one red-letter or commentary
// edit) evicted ALL cached data (~800 MB), forcing users to re-download every large book.
// Each top-level dataset under data/ now has its OWN versioned bucket: bsw-data-{seg}-{ver}.
// data/{dir}/… buckets by dir; root files (data/red-letter.json) bucket by filename stem;
// everything else (saved pages, .json outside data/) is 'misc' at DATA_DEFAULT_V.
// The build (tools/stamp-data-versions.mjs) replaces DATA_VERSIONS below in dist/sw.js with
// a version per dataset taken from git's hash of it, so a change to one dataset gives only
// that dataset a new version. The values typed here are only used by an unbuilt copy:
// do NOT hand-bump them. A bucket with an old version is kept as a fallback (see _oldData).
// CHANGE? _dataSeg / _dataCacheForPath drive the fetch routing AND the offline-download /
//   precacheBible funcs — keep them consistent. stamp-data-versions.mjs mirrors _dataSeg.
var DATA_DEFAULT_V = 'v1';
var DATA_VERSIONS = {
  workshop: 'v2',
  bible: 'v3', commentary: 'v13', interlinear: 'v3', strongs: 'v5',
  crossrefs: 'v2', echoes: 'v4', parallels: 'v1', 'red-letter': 'v2', paragraphs: 'v2',
  library: 'v29', biblepedia: 'v73', maps: 'v9', timeline: 'v3', study: 'v1',
  books: 'v2', dictionary: 'v2', smith: 'v2', hitchcock: 'v1', torrey: 'v1',
  grammar: 'v3', idioms: 'v2', 'idioms-index': 'v2', plans: 'v1', devotionals: 'v2', translation: 'v2', synthesis: 'v2',
  encyclopedia: 'v11', versions: 'v2', provenance: 'v2', isbe: 'v2', cultural: 'v2', illustrator: 'v1', lexicons: 'v2', 'ot-in-nt': 'v4', 'bible-apocrypha': 'v3'
};
function _dataSeg(path) {
  var m = path.match(/\/data\/([^\/?#]+)(\/|$)/);
  if (!m) return 'misc';
  return (m[2] === '/') ? m[1] : m[1].replace(/\.json$/, '');  // dir name, or root-file stem
}
function _dataVer(seg) { return DATA_VERSIONS[seg] || DATA_DEFAULT_V; }
function _dataCacheName(seg) { return 'bsw-data-' + seg + '-' + _dataVer(seg); }
function _dataCacheForPath(path) { return _dataCacheName(_dataSeg(path)); }
function _cacheForUrl(url) {
  var p; try { p = new URL(url, self.location.origin).pathname; } catch (e) { p = String(url); }
  return _dataCacheForPath(p);
}

// ── Old copies of a dataset ─────────────────────────────────────────────────
// When a dataset's version changes, its old bucket is kept (activate deletes it only once it
// is empty). Each file then lives in at most one bucket: a fresh fetch stores it in the
// current bucket and removes it from the old ones (_retireOld); offline, a file not yet in the
// current bucket is answered from an old one (_oldMatch).
var _DATA_RE = /^bsw-data-(.+)-(v[0-9a-z]+)$/;
function _oldData(cur) {
  // Names of the old buckets of the dataset whose current bucket is `cur` (none for app caches).
  var m = _DATA_RE.exec(cur);
  if (!m) return Promise.resolve([]);
  return caches.keys().then(function (keys) {
    return keys.filter(function (k) { var o = _DATA_RE.exec(k); return o && o[1] === m[1] && k !== cur; });
  });
}
function _oldMatch(req, cur) {
  return _oldData(cur).then(function (names) {
    return names.reduce(function (p, n) {
      return p.then(function (hit) { return hit || caches.open(n).then(function (c) { return c.match(req); }); });
    }, Promise.resolve(undefined));
  });
}
function _retireOld(req, cur) {
  return _oldData(cur).then(function (names) {
    return Promise.all(names.map(function (n) { return caches.open(n).then(function (c) { return c.delete(req); }); }));
  });
}

// App shell: files cached immediately on install
var SHELL_URLS = [
  './',
  './index.html',
  './read/index.html',
  './search/index.html',
  './notes/index.html',
  './settings/index.html',
  './bookmarks/index.html',
  './compare/index.html',
  './topics/prayer/index.html',
  './topics/revelation/index.html',
  './topics/justification/index.html',
  './topics/holy-spirit/index.html',
  './topics/sermon-on-the-mount/index.html',
  './topics/romans/index.html',
  './topics/covenants/index.html',
  './topics/christology/index.html',
  './topics/psalms/index.html',
  './topics/philemon/commentary.html',
  './library/ignatius/index.html',
  './library/justin-martyr/index.html',
  './library/irenaeus/index.html',
  './library/tertullian/index.html',
  './library/athanasius/index.html',
  './library/chrysostom/index.html',
  './library/augustine/index.html',
  './library/gregory-nazianzus/index.html',
  './data/library/docs/ignatius.json',
  './data/library/docs/justin-martyr.json',
  './data/library/docs/irenaeus.json',
  './data/library/docs/tertullian.json',
  './data/library/docs/athanasius.json',
  './data/library/docs/chrysostom.json',
  './data/library/docs/augustine.json',
  './data/library/docs/gregory-nazianzus.json',
  './library/index.html',
  './library/progress/index.html',
  './data/library/index.json',
  './data/library/docs/apostles-creed.json',
  './data/library/docs/nicene-creed.json',
  './data/library/docs/athanasian-creed.json',
  './data/library/docs/heidelberg-catechism.json',
  './data/library/docs/belgic-confession.json',
  './data/library/docs/canons-of-dort.json',
  './data/library/docs/westminster-confession.json',
  './data/library/docs/westminster-shorter-catechism.json',
  './data/library/docs/westminster-larger-catechism.json',
  './data/library/docs/london-baptist-confession.json',
  './data/library/docs/augsburg-confession.json',
  './data/library/docs/39-articles.json',
  './library/apostles-creed/index.html',
  './library/nicene-creed/index.html',
  './library/athanasian-creed/index.html',
  './library/heidelberg-catechism/index.html',
  './library/read/westminster-confession/index.html',  // was /library/westminster-confession/ (now a redirect)
  './library/westminster-shorter-catechism/index.html',
  './library/read/westminster-larger-catechism/index.html',  // was /library/westminster-larger-catechism/ (now a redirect)
  './library/read/belgic-confession/index.html',  // was /library/belgic-confession/ (now a redirect)
  './library/read/canons-of-dort/index.html',  // was /library/canons-of-dort/ (now a redirect)
  './library/read/london-baptist-confession/index.html',  // was /library/london-baptist-confession/ (now a redirect)
  './library/read/augsburg-confession/index.html',  // was /library/augsburg-confession/ (now a redirect)
  './library/read/39-articles/index.html',  // was /library/39-articles/ (now a redirect)
  './dictionary/index.html',
  './apocrypha/index.html',
  './church-history/index.html',
  './discipline/index.html',
  './history/index.html',
  './maps/timelapse/index.html',
  './progress/index.html',
  './studies/index.html',
  './tracker/index.html',
  './offline.html',
  // forwarding pages for old addresses; the deploy copies them in (deploy.yml), the build does not make them
  './topics/index.html',
  './verse-study/index.html',
  './word/index.html',
  './plans/index.html',
  './devotionals/index.html',
  './journal/index.html',
  './memorize/index.html',
  './reflections/index.html',
  './worship/index.html',
  './study-guides/index.html',
  './study-guides/hebrews/index.html',
  './study-guides/ephesians/index.html',
  './study-guides/romans-1-8/index.html',
  './study-guides/sermon-on-the-mount/index.html',
  './study-guides/psalms/index.html',
  // ── BUILD:ASSETS-START ────────────────────────────────────────────────────
  // JS/CSS precache list. In the committed source this is the literal dev tree;
  // tools/build-assets.mjs REGENERATES everything between these markers at build
  // time (bundled entries, hashed chunks, stable externals, minified CSS) and
  // stamps APP_CACHE_V with a content hash. Do not hand-edit between markers
  // except to keep the dev list in sync with new source files.
  './assets/css/style.css',
  './assets/css/bible-ui.css',
  './assets/css/daily.css',
  './assets/css/memorize.css',
  './assets/css/reader.css',
  './assets/css/book-study.css',
  './assets/css/library.css',
  './assets/css/topic-guide.css',
  './assets/css/topic-shell.css',
  './assets/css/study-guide.css',
  './assets/css/study-nav.css',
  './assets/css/dictionary.css',
  './assets/css/timeline.css',
  './assets/css/maps.css',
  './assets/css/wordcloud.css',
  './assets/css/devotionals.css',
  './assets/css/apocrypha.css',
  './assets/css/discipline.css',
  './assets/css/lib-browser.css',
  './assets/css/lib-progress.css',
  './assets/css/lib-reader.css',
  './assets/css/ol-companion.css',
  './assets/css/timelapse.css',
  './assets/css/topical.css',
  './assets/js/core-boot.js',
  './assets/js/entries/generic.js',
  './assets/js/entries/home.js',
  './assets/js/entries/reader.js',
  './assets/js/entries/memorize.js',
  './assets/js/entries/biblepedia.js',
  './assets/js/entries/timeline.js',
  './assets/js/entries/church-history.js',
  './assets/js/entries/maps.js',
  './assets/js/entries/timelapse.js',
  './assets/js/entries/wordcloud.js',
  './assets/js/entries/lib-reader.js',
  './assets/js/entries/lib-browser.js',
  './assets/js/entries/lib-progress.js',
  './assets/js/entries/apocrypha.js',
  './assets/js/entries/settings.js',
  './assets/js/entries/search.js',
  './assets/js/core.js',
  './assets/js/version-languages.js',
  './assets/js/storage.js',
  './assets/js/mem.js',
  './assets/js/tooltip.js',
  './assets/js/modal.js',
  './assets/js/wire.js',
  './assets/js/pwa.js',
  './assets/js/search.js',
  './assets/js/reader.js',
  './assets/js/reader-language.js',
  './assets/js/reader-audio.js',
  './assets/js/speech.js',
  './assets/js/natural-voice.js',
  './assets/js/study-desk.js',
  './assets/js/parallels.js',
  './assets/js/synoptic.js',
  './assets/js/biblepedia.js',
  './assets/js/biblepedia-diagrams.js',
  './assets/js/interlinear.js',
  './assets/js/daily.js',
  './assets/js/library.js',
  './assets/js/terms.js',
  './assets/js/sections.js',
  './assets/js/timeline.js',
  './assets/js/maps.js',
  './assets/js/wordcloud.js',
  './assets/js/main.js',
  './assets/js/settings.js',
  './assets/js/apocrypha-reader.js',
  './assets/js/lib-browser.js',
  './assets/js/lib-progress.js',
  './assets/js/lib-reader.js',
  './assets/js/places.js',
  './assets/js/sg-progress.js',
  './assets/js/store.js',
  './assets/js/folder-sync.js',
  './assets/js/timelapse-map.js',
  './assets/js/tracker.js',
  './assets/js/plans-state.js',
  './assets/js/discipline-history.js',
  './assets/css/workshop.css',
  './assets/js/workshop.js',
  // ── BUILD:ASSETS-END ──────────────────────────────────────────────────────
  './favicon.svg',
  './favicon.ico',
  './manifest.json',
  './assets/icon-192.png',
  './assets/icon-512.png',
  './data/versions/versions.json',
  './data/apocrypha-books.json',
  './data/apocrypha-canon-orders.json',
  './data/topics.json',
  './data/topics-index.json',
  './data/bible/books.json',
  './data/votd/verses.json',
  './data/plans/bible-in-a-year.json',
  './data/plans/bible-in-a-year-chronological.json',
  './data/plans/mcheyne.json',
  './data/plans/nt-90-days.json',
  './data/plans/psalms-proverbs.json',
  './data/plans/gospels-30-days.json',
  './data/plans/heidelberg-weekly.json',
  './data/plans/wsc-quarterly.json',
  './data/devotionals/spurgeon-morning.json',
  './data/devotionals/spurgeon-evening.json',
  // Extended lexicons
  './data/strongs/hebrew-extra.json',
  './data/strongs/greek-extra.json',
  // Reference dictionaries & topical textbooks
  './data/dictionary/index.json',  // Easton's (parity with smith/index.json below)
  './data/smith/index.json',
  './data/hitchcock/index.json',
  './data/torrey/torrey.json',
  // Generic library full-screen reader (target of every "Open in reader" button)
  './library/read/index.html',
  // Standalone library pages (council/confession docs with inline HTML)
  './library/read/nicaea-i/index.html',  // was /library/nicaea-i/ (now a redirect)
  './library/read/constantinople-i/index.html',  // was /library/constantinople-i/ (now a redirect)
  './library/read/ephesus-431/index.html',  // was /library/ephesus-431/ (now a redirect)
  './library/read/chalcedon-451/index.html',  // was /library/chalcedon-451/ (now a redirect)
  './library/read/orange-529/index.html',  // was /library/orange-529/ (now a redirect)
  './library/read/smalcald-articles/index.html',  // was /library/smalcald-articles/ (now a redirect)
  './timeline/index.html',
  './maps/index.html',
  './wordcloud/index.html',
  './data/timeline/events.json',
  './data/timeline/detail.json',
  './data/maps/places.json',
  './data/maps/timelapse.json',
  './data/maps/regions.json',
  './data/maps/place-coords.json',
  './data/sections-index.json',
  './data/sections-aliases.json',
  './data/sections-body.json',
  './data/wordcloud/frequencies.json',
  // Original Language Study: the word page and the verse page (the old workshop address only forwards here)
  './ol/word/index.html',
  './ol/verse/index.html',
  // Grammar data (SW-B particles, morphSig; SW-C debates; SW-H cognates; SW-I semantic; SW-J author-freq)
  './data/grammar/greek-particles.json',
  './data/grammar/hebrew-particles.json',
  './data/grammar/greek-morphology-significance.json',
  './data/grammar/hebrew-morphology-significance.json',
  './data/grammar/grammar-debates.json',
  './data/grammar/cognate-families-greek.json',
  './data/grammar/cognate-families-hebrew.json',
  './data/grammar/cognate-index-greek.json',
  './data/grammar/cognate-index-hebrew.json',
  './data/grammar/author-freq-greek.json',
  './data/grammar/author-freq-hebrew.json',
  './data/grammar/semantic-fields-greek.json',
  './data/grammar/semantic-fields-hebrew.json',
  // Literary data (SW-D)
  './data/literary/genre.json',
  './data/literary/structures.json',
  './data/literary/devices-glossary.json',
  // Idiom data (SW-E)
  './data/idioms.json',
  './data/idioms-index.json',
  // Cultural background data (SW-F)
  './data/cultural/frameworks.json',
  './data/cultural/book-context.json',
  './data/cultural/symbols.json',
  // Second Temple context (SW-L)
  './data/second-temple/context.json',
  // OT-in-NT quotations (SW-K)
  './data/ot-in-nt/quotations.json',
];

// ── Install ────────────────────────────────────────────────────────────────
self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(APP_CACHE_V).then(function (cache) {
      return Promise.all(
        SHELL_URLS.map(function (url) {
          // cache:'reload' bypasses the HTTP cache so the new SW always
          // gets fresh files from the server, not stale copies from the
          // old SW's cache (which would defeat the version bump).
          return fetch(url, { cache: 'reload' }).then(function (r) {
            if (r.ok) return cache.put(url, r);
          }).catch(function () {});
        })
      );
    }).then(function () {
      return self.skipWaiting();
    })
  );
});

// ── Activate ───────────────────────────────────────────────────────────────
self.addEventListener('activate', function (e) {
  // Keep the current app shell and every per-dataset bucket whose version is still current;
  // keep an old-versioned data bucket as a fallback until it is empty (see _oldData); delete
  // any other old bsw-* cache (incl. the pre-split single global data cache). A foreign
  // cache (not bsw-*) is left untouched.
  e.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (k) {
        if (k === APP_CACHE_V) return null;                       // current app shell → keep
        var m = _DATA_RE.exec(k);
        if (m) {                                                  // data bucket: current → keep;
          if (m[2] === _dataVer(m[1])) return null;               // old copy → keep until empty
          return caches.open(k).then(function (c) { return c.keys(); })
            .then(function (ks) { return ks.length ? null : caches.delete(k); });
        }
        if (k.indexOf('bsw-') === 0) return caches.delete(k);     // old app/global cache → delete
        return null;                                              // foreign cache → leave
      }));
    }).then(function () {
      // Start a page's request while the worker is still waking (phones can take 50-500 ms).
      if (self.registration && self.registration.navigationPreload) {
        return self.registration.navigationPreload.enable().catch(function () {});
      }
    }).then(function () {
      return self.clients.claim();
    })
  );
});

// ── Fetch ──────────────────────────────────────────────────────────────────
self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;

  var url;
  try { url = new URL(req.url); } catch (err) { return; }
  if (url.origin !== self.location.origin) return;

  var path = url.pathname;

  // Navigation (HTML) → network-first, app cache as fallback
  if (req.mode === 'navigate') {
    var preload = e.preloadResponse;
    if (preload && e.waitUntil) e.waitUntil(preload.catch(function () {}));
    e.respondWith(networkFirst(req, APP_CACHE_V, preload));
    return;
  }

  // The natural reading voice (natural-voice.js). Its runtime is kept once and never
  // re-checked: a stale-while-revalidate here would fetch 24 MB again on every use. The
  // model and voices are kept by the libraries' own caches, so the worker leaves them alone.
  if (path.indexOf('/data/tts/runtime/') !== -1) {
    var ttsCache = _dataCacheName('tts');
    e.respondWith(caches.open(ttsCache).then(function (c) {
      return c.match(req).then(function (hit) {
        return hit || fetch(req).then(function (r) {
          if (r.ok) c.put(req, r.clone()).then(function () { return _retireOld(req, ttsCache); }).catch(function () {});
          return r;
        }).catch(function () {
          return _oldMatch(req, ttsCache).then(function (old) { return old || Response.error(); });
        });
      });
    }));
    return;
  }
  if (path.indexOf('/data/tts/') !== -1) return;
  // The recorded reading (recorded-voice.js, box only): chapters play by range requests and
  // are far too large to keep; the network serves them straight.
  if (path.indexOf('/data/audio/') !== -1) return;

  // JSON data files → cache-first in this dataset's own bucket (so a new version of one
  // dataset doesn't touch the others). _dataCacheForPath maps the URL to bsw-data-{seg}-{ver}.
  if (path.includes('/data/') || path.endsWith('.json')) {
    var bucket = _dataCacheForPath(path);
    // A data/ bucket's version is the dataset's own hash: what is kept is current, so the
    // network is not asked again (it was, on every use, for every file). misc is unversioned.
    e.respondWith(cacheFirst(req, bucket, _dataSeg(path) === 'misc'));
    return;
  }

  // App shell assets (CSS, JS, icons) → cache-first in APP_CACHE_V
  if (path.includes('/assets/') || path.endsWith('.css') || path.endsWith('.js') ||
      path.endsWith('.svg') || path.endsWith('.ico') || path.endsWith('.png')) {
    // JS, CSS and fonts are what APP_CACHE_V is hashed from: a kept copy is current.
    e.respondWith(cacheFirst(req, APP_CACHE_V, !/\.(js|css|woff2)$/.test(path)));
    return;
  }
});

// INTENT: Network-first with cache fallback; serves offline.html if both fail.
//   ignoreSearch:true lets a page cached once serve the same page with other query params
//   (/read/?ref=John+3 cached, /read/?ref=John+4 asked). SHELL_URLS keeps pages as
//   /x/index.html but the browser asks for /x/, so a folder address also tries its
//   index.html (without this, no page kept for offline ever opened offline; found 2026-12-20).
// CHANGE? If a page needs distinct caches per query string (not this site's model), remove
//   ignoreSearch and cache the parameterized URL directly in SHELL_URLS instead.
// VERIFY: In DevTools Network → Offline, navigate to /discipline/?tab=journal — the
//   Discipline page should load from cache and show the Journal tab, not offline.html.
var NAV_WAIT_MS = 3500;   // a weak connection: show the kept page after this long
function networkFirst(req, cacheName, preload) {
  function kept() {
    return caches.match(req, { ignoreSearch: true }).then(function (cached) {
      if (cached) return cached;
      var u = new URL(req.url);
      return u.pathname.slice(-1) === '/' ? caches.match(u.origin + u.pathname + 'index.html') : null;
    });
  }
  function offlinePage() {
    return caches.match('./offline.html').then(function (offlinePage) {
      return offlinePage || new Response('<h1>Offline</h1>', {
        headers: { 'Content-Type': 'text/html' }
      });
    });
  }
  var network = Promise.resolve(preload).catch(function () { return null; }).then(function (r) {
    return r || fetch(req);
  }).then(function (response) {
    if (response.ok) {
      var clone = response.clone();
      caches.open(cacheName).then(function (cache) { cache.put(req, clone); });
    }
    return response;
  });
  return new Promise(function (resolve) {
    var done = false;
    function finish(r) { if (!done) { done = true; resolve(r); } }
    network.then(finish, function () {
      kept().then(function (c) { return c || offlinePage(); }).then(finish);
    });
    // Slow, not failed: a kept copy now beats a blank screen; the network still finishes
    // in the background and refreshes the kept copy for next time.
    setTimeout(function () {
      if (!done) kept().then(function (c) { if (c) finish(c); });
    }, NAV_WAIT_MS);
  });
}

// INTENT: Stale-while-revalidate — returns cached copy immediately if available, then
//   fetches a fresh copy in the background to update the cache for next time.
//   First-time requests have no cached copy so the network fetch is awaited directly.
// CHANGE? If a resource should never serve stale (e.g. a version manifest), use
//   networkFirst instead; changing here would affect all CSS/JS/JSON routing.
// VERIFY: Load /assets/js/core-boot.js, go offline in DevTools, reload — the file should
//   still load from cache with no network error in the console.
function cacheFirst(req, cacheName, revalidate) {
  return caches.open(cacheName).then(function (cache) {
    return cache.match(req).then(function (cached) {
      if (cached && revalidate === false) return cached;
      // A first copy for a versioned cache asks the server (no-cache: a 304 when unchanged),
      // never the browser's 10-minute HTTP cache, which may still hold the previous deploy's file.
      var networkFetch = fetch(req, revalidate === false ? { cache: 'no-cache' } : undefined).then(function (response) {
        if (response.ok) {
          var stored = cache.put(req, response.clone());
          // First copy in the current bucket: drop the dataset's old copy of it.
          if (!cached) stored.then(function () { return _retireOld(req, cacheName); }).catch(function () {});
        }
        return response;
      }).catch(function () {
        // Offline: the current copy, else a copy from the dataset's previous version.
        return cached || _oldMatch(req, cacheName).then(function (old) { return old || Response.error(); });
      });

      return cached || networkFetch;
    });
  });
}

// ── Background pre-cache (triggered by page after first load) ──────────────
self.addEventListener('message', function (e) {
  if (!e.data) return;

  if (e.data.type === 'PRECACHE_BIBLE') {
    precacheBible(e.data);
  }

  // Settings → Offline: download or purge a named group's URL list, reporting
  // {group, done, total, phase} progress back to the requesting page.
  if (e.data.type === 'OFFLINE_DOWNLOAD') {
    offlineDownload(e.data, e.source);
  }
  if (e.data.type === 'OFFLINE_PURGE') {
    offlinePurge(e.data, e.source);
  }

  if (e.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  }
});

// INTENT: User-initiated offline store. Fetches/caches (or deletes) an explicit URL
//   list into its per-dataset bucket and streams progress to the Settings page. Unlike the
//   background precacheBible, this is foreground and explicit, so it uses a larger
//   chunk and no inter-chunk delay; failures are skipped (a 404 for a non-existent
//   commentary src×book combo is normal and must not abort the run).
// CHANGE? Message shape: {type:'OFFLINE_DOWNLOAD'|'OFFLINE_PURGE', group:string,
//   urls:string[]}. The Settings page (assets/js/settings.js) sends it and listens for
//   {type:'OFFLINE_PROGRESS', group, done, total, phase:'download'|'purge'|'done'}.
// VERIFY: Settings → Offline → Download "Maps & timeline"; the progress bar fills and
//   DevTools → Cache Storage → bsw-data-maps-* gains data/maps/*.json entries.
function _post(client, msg) {
  if (client && client.postMessage) { client.postMessage(msg); return; }
  // No direct sender (e.g. page sent via reg.active before controlling) — broadcast.
  self.clients.matchAll({ type: 'window' }).then(function (cs) {
    cs.forEach(function (c) { c.postMessage(msg); });
  });
}

function offlineDownload(data, client) {
  var urls = data.urls || [];
  var group = data.group || '';
  var total = urls.length, done = 0;
  // Each URL is stored in its own dataset bucket (_cacheForUrl) so it is served by the
  // cacheFirst routing and survives an unrelated dataset's version bump.
  var CHUNK = 16, i = 0;
  function next() {
    if (i >= urls.length) {
      _post(client, { type: 'OFFLINE_PROGRESS', group: group, done: done, total: total, phase: 'done' });
      return;
    }
    var slice = urls.slice(i, i + CHUNK); i += CHUNK;
    Promise.all(slice.map(function (url) {
      // A page (not under data/ or the versioned search index) is fetched again even when stored, so "Update" on the
      // Settings page refreshes pages that changed; data files sit in versioned buckets and are kept.
      var page = !/(^|\/)data\/|search-index\//.test(url);
      return caches.open(_cacheForUrl(url)).then(function (cache) {
        return (page ? Promise.resolve(null) : cache.match(url)).then(function (hit) {
          if (hit) return;
          return fetch(url, page ? { cache: 'no-cache' } : undefined).then(function (r) {
            if (r.ok) return cache.put(url, r.clone()).then(function () { return _retireOld(url, _cacheForUrl(url)); });
          }).catch(function () {});
        });
      });
    })).then(function () {
      done += slice.length;
      _post(client, { type: 'OFFLINE_PROGRESS', group: group, done: done, total: total, phase: 'download' });
      setTimeout(next, 0);   // yield so foreground navigation stays responsive
    });
  }
  next();
}

function offlinePurge(data, client) {
  var urls = data.urls || [];
  var group = data.group || '';
  var total = urls.length, done = 0;
  var CHUNK = 64, i = 0;
  function next() {
    if (i >= urls.length) {
      _post(client, { type: 'OFFLINE_PROGRESS', group: group, done: done, total: total, phase: 'done' });
      return;
    }
    var slice = urls.slice(i, i + CHUNK); i += CHUNK;
    Promise.all(slice.map(function (url) {
      return caches.open(_cacheForUrl(url)).then(function (cache) { return cache.delete(url); })
        .then(function () { return _retireOld(url, _cacheForUrl(url)); });
    })).then(function () {
      done += slice.length;
      _post(client, { type: 'OFFLINE_PROGRESS', group: group, done: done, total: total, phase: 'purge' });
      setTimeout(next, 0);
    });
  }
  next();
}

// INTENT: Prefetches all Bible book JSON files for the given versions in the background
//   after the first page load, so subsequent offline reads don't require a network connection.
//   Chunks are fetched in groups of 6 (CHUNK) with 150 ms gaps to avoid saturating the
//   browser connection pool and competing with foreground navigation fetches.
// CHANGE? Expected message shape: { type: 'PRECACHE_BIBLE', base: string, books: string[],
//   versions: string[] }. Sent by pwa.js:initPWA after SW registration; if that call site
//   changes the message schema this function breaks silently (books/versions default to []).
// VERIFY: After first load in Chrome, open DevTools → Application → Cache Storage →
//   bsw-data-v3; entries for data/bible/KJV/Gen.json etc. should appear progressively.
function precacheBible(data) {
  var books    = data.books    || [];
  var versions = data.versions || [];
  var base     = (data.base    || './').replace(/\/?$/, '/');

  var urls = [];

  versions.forEach(function (ver) {
    books.forEach(function (bid) {
      urls.push(base + 'data/bible/' + ver + '/' + bid + '.json');
    });
  });

  // Crossrefs, interlinear, echoes, and Torrey verse-index: pre-cache fully.
  // echoes (~1.6 MB) and torrey/verse-index (~788 KB) power core verse-study
  // panels; without precaching they silently fail offline for unvisited books.
  ['crossrefs', 'interlinear', 'echoes', 'torrey/verse-index'].forEach(function (dir) {
    books.forEach(function (bid) {
      urls.push(base + 'data/' + dir + '/' + bid + '.json');
    });
  });

  // Commentary is ~74 MB across 330 files; excluded from auto pre-cache.
  // Each commentary file is cached on first access via the per-dataset cacheFirst
  // strategy, so offline support is preserved for books the user actually reads.

  urls.push(base + 'data/strongs/greek.json');
  urls.push(base + 'data/strongs/hebrew.json');

  books.forEach(function (bid) {
    urls.push(base + 'data/parallels/' + bid + '.json');
  });

  // Each precached file goes into its own dataset bucket (bible/crossrefs/interlinear/…)
  // via _cacheForUrl, matching the cacheFirst routing.
  {
    var CHUNK = 6;
    var i = 0;

    function nextChunk() {
      var slice = urls.slice(i, i + CHUNK);
      if (slice.length === 0) return;
      i += CHUNK;
      Promise.all(slice.map(function (url) {
        return caches.open(_cacheForUrl(url)).then(function (cache) {
          return cache.match(url).then(function (hit) {
            if (hit) return;
            return fetch(url).then(function (r) {
              if (r.ok) return cache.put(url, r.clone()).then(function () { return _retireOld(url, _cacheForUrl(url)); });
            }).catch(function () {});
          });
        });
      })).then(function () {
        setTimeout(nextChunk, 150);
      });
    }

    nextChunk();
  }
}

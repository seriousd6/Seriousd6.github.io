/* pwa.js — Service Worker registration, PWA manifest injection, SW update toast */
'use strict';

import { _resolve, SW_URL, MANIFEST_URL, SITE_ROOT, READER_URL, escHtml, metaBooks, metaVersions } from './core.js';

export function initPWA() {
  if (!document.querySelector('link[rel="manifest"]')) {
    var link = document.createElement('link');
    link.rel  = 'manifest';
    link.href = MANIFEST_URL;
    document.head.appendChild(link);
  }
  if (!document.querySelector('meta[name="theme-color"]')) {
    var meta = document.createElement('meta');
    meta.name    = 'theme-color';
    meta.content = '#5c3d1e';
    document.head.appendChild(meta);
    // INTENT: Inject a second theme-color meta for dark mode so the browser address bar /
    //   PWA title bar reflects the dark palette when the user's OS is in dark mode.
    //   The manifest spec has no media-query support so the splash-screen color remains
    //   the light-mode value; only the browser chrome is corrected here.
    // CHANGE? If the dark background color changes in style.css :root[data-theme="dark"],
    //   update the content value below to match (currently --color-bg: #1a1208).
    // VERIFY: In Chrome DevTools → Application → Manifest, two theme-color entries should
    //   appear (light and dark). On an Android device in dark mode, the PWA title bar
    //   should appear as dark brown rather than warm medium-brown.
    var metaDark = document.createElement('meta');
    metaDark.name    = 'theme-color';
    metaDark.content = '#3a2008';
    metaDark.setAttribute('media', '(prefers-color-scheme: dark)');
    document.head.appendChild(metaDark);
  }
  // INTENT: iOS Safari does not use the manifest for home-screen icons; it requires
  //   an explicit apple-touch-icon link in the document head. Injecting here once
  //   covers all pages via the shared initPWA() call in app.js.
  // CHANGE? If the icon path changes, update ./assets/icon-192.png in sw.js SHELL_URLS too.
  // VERIFY: On iOS Safari, "Add to Home Screen" should show the cross/book icon, not a webpage screenshot.
  if (!document.querySelector('link[rel="apple-touch-icon"]')) {
    var touchIcon = document.createElement('link');
    touchIcon.rel  = 'apple-touch-icon';
    touchIcon.href = _resolve('../../assets/icon-192.png');
    document.head.appendChild(touchIcon);
  }

  if (!('serviceWorker' in navigator)) return;

  navigator.serviceWorker.register(SW_URL).then(function (reg) {
    // INTENT: Send only versions that have actual data/bible/{id}/ files; stubs (stub:true),
    //   apocrypha group, and tier-3 MKT versions have no book JSON files and would each
    //   fire 66 silent 404 requests during background precache.
    // CHANGE? If data files are added for a stub version, remove its "stub":true field in
    //   data/versions/versions.json and it will automatically be included here.
    //   "precache": false keeps a version out of this background download (about 4 MB each);
    //   its books are still cached as they are read.
    // VERIFY: After first page load, open DevTools Application → Cache Storage → bsw-data-bible-*;
    //   no data/bible/DR/, data/bible/MKT-L/, or data/bible/AKJV/ entries should appear.
    function triggerPrecache(sw) {
      if (!sw || !metaBooks || !metaVersions) return;
      sw.postMessage({
        type:     'PRECACHE_BIBLE',
        base:     SITE_ROOT,
        books:    metaBooks.map(function (b) { return b.id; }),
        versions: metaVersions
          .filter(function (v) { return !v.stub && !v.group && v.tier < 3 && v.precache !== false; })
          .map(function (v) { return v.id; })
      });
    }

    if (reg.active) {
      triggerPrecache(reg.active);
    } else {
      navigator.serviceWorker.ready.then(function (r) { triggerPrecache(r.active); });
    }

    reg.addEventListener('updatefound', function () {
      var incoming = reg.installing;
      incoming.addEventListener('statechange', function () {
        if (incoming.state === 'installed' && navigator.serviceWorker.controller) {
          _showSWUpdateToast(reg);
        }
      });
    });
  }).catch(function (err) {
    console.warn('[BibleUI] SW registration failed:', err);
  });
}

function _showSWUpdateToast(reg) {
  var toast = document.getElementById('bsw-sw-toast');
  if (!toast) {
    toast = document.createElement('div');
    toast.id        = 'bsw-sw-toast';
    toast.className = 'bsw-sw-toast';
    toast.innerHTML =
      '<span class="bsw-sw-toast__msg">A new version is available.</span>' +
      '<button class="bsw-sw-toast__btn" id="bsw-sw-reload">Reload</button>' +
      '<button class="bsw-sw-toast__dismiss" aria-label="Dismiss">&#x2715;</button>';
    document.body.appendChild(toast);
    toast.querySelector('.bsw-sw-toast__dismiss').addEventListener('click', function () {
      toast.hidden = true;
    });
  }
  toast.hidden = false;
  toast.querySelector('#bsw-sw-reload').onclick = function () {
    if (reg.waiting) reg.waiting.postMessage({ type: 'SKIP_WAITING' });
    navigator.serviceWorker.addEventListener('controllerchange', function () {
      window.location.reload();
    });
  };
  setTimeout(function () { if (toast) toast.hidden = true; }, 30000);
}

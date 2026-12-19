/* leaflet-loader.js — one lazy load of our Leaflet copy, shared by every surface that
 * renders a map outside /maps/ (biblepedia Location panels, the reader's
 * place popup). Rejects when the file cannot be loaded — callers
 * degrade to a text note and keep their "open in map explorer" links.
 */
'use strict';

var _leafletReady = null;

export function ensureLeaflet() {
  if (window.L) return Promise.resolve();
  if (_leafletReady) return _leafletReady;
  _leafletReady = new Promise(function (resolve, reject) {
    // Self-hosted (P16): unpkg was a single point of failure — blocked CDNs
    // and flaky mobile connections left the maps pages dead. The vendored
    // copy also precaches, and base-map.js draws the background from our own files.
    var css = document.createElement('link');
    css.rel = 'stylesheet';
    css.href = '/assets/vendor/leaflet/leaflet.css';
    document.head.appendChild(css);
    var js = document.createElement('script');
    js.src = '/assets/vendor/leaflet/leaflet.js';
    js.onload = function () { resolve(); };
    js.onerror = function () { _leafletReady = null; reject(new Error('Leaflet failed to load')); };
    document.head.appendChild(js);
  });
  return _leafletReady;
}

/* natural-voice.js — a natural-sounding English reading voice that runs in the browser.
 *
 * Kokoro-82M (Apache-2.0) through kokoro-js / Transformers.js on the processor (WASM).
 * Everything is served by this site from data/tts/, nothing from another server:
 *   data/tts/runtime/  kokoro.web.js and the ONNX runtime (.mjs + .wasm); the service
 *                      worker keeps these once, without re-checking (sw.js).
 *   data/tts/model/    config, tokenizer, the q8 model in two parts (GitHub warns on
 *                      files over 50 MB) and four voices. The libraries keep these in
 *                      their own browser caches (transformers-cache, kokoro-voices).
 * The libraries ask for Hugging Face addresses; _installFetch answers those from
 * data/tts/model/ instead and joins the two model parts into one stream.
 * Licences: data/tts/LICENSES.md.
 *
 * INTENT: Same player interface as speech.js createPlayer, so the reader and Today
 *   switch engines without knowing which is in use.
 */
'use strict';

import { _resolve } from './core.js';
import { getRate } from './speech.js';

var ROOT  = _resolve('../../data/tts/');
var HF    = 'https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/';
var MODEL_ID = 'onnx-community/Kokoro-82M-v1.0-ONNX';
export var NATURAL_VOICES = [
  { id: 'af_heart',   label: 'Natural · Heart (US)' },
  { id: 'am_michael', label: 'Natural · Michael (US)' },
  { id: 'bf_emma',    label: 'Natural · Emma (UK)' },
  { id: 'bm_george',  label: 'Natural · George (UK)' }
];
export var NATURAL_SIZE_MB = 115;
var READY_KEY = 'bsw_tts_natural_ready';

export function naturalSupported() {
  return typeof WebAssembly === 'object' && typeof (window.AudioContext || window.webkitAudioContext) === 'function' &&
    typeof ReadableStream === 'function';
}
export function naturalDownloaded() { return localStorage.getItem(READY_KEY) === '1'; }

var _fetchInstalled = false;
function _installFetch() {
  if (_fetchInstalled) return;
  _fetchInstalled = true;
  var orig = window.fetch.bind(window);
  window.fetch = function (input, init) {
    var u = typeof input === 'string' ? input : (input && input.url) || '';
    if (u.indexOf(HF) !== 0) return orig(input, init);
    var rest = u.slice(HF.length).split('?')[0];
    if (rest === 'onnx/model_quantized.onnx') return _joinedModel(orig);
    return orig(ROOT + 'model/' + rest, init);
  };
}

// One Response streaming both model parts in order, with the full length, so the
// library's download progress works.
function _joinedModel(orig) {
  return orig(ROOT + 'model/onnx/parts.json').then(function (r) { return r.json(); }).then(function (m) {
    var total = m.parts.reduce(function (s, p) { return s + p.size; }, 0);
    var stream = new ReadableStream({
      start: function (ctrl) {
        var i = 0;
        function next() {
          if (i >= m.parts.length) { ctrl.close(); return; }
          return orig(ROOT + 'model/onnx/' + m.parts[i++].file).then(function (r) {
            if (!r.ok) throw new Error('model part ' + r.status);
            var rd = r.body.getReader();
            function pump() {
              return rd.read().then(function (x) {
                if (x.done) return next();
                ctrl.enqueue(x.value);
                return pump();
              });
            }
            return pump();
          });
        }
        return Promise.resolve(next()).catch(function (e) { ctrl.error(e); });
      }
    });
    return new Response(stream, { status: 200, headers: { 'Content-Type': 'application/octet-stream', 'Content-Length': String(total) } });
  });
}

var _ttsPromise = null;
// Load once per page. onProgress(percent) while the model downloads.
export function loadNatural(onProgress) {
  if (_ttsPromise) return _ttsPromise;
  _installFetch();
  _ttsPromise = import(/* @vite-ignore */ ROOT + 'runtime/kokoro.web.js').then(function (mod) {
    mod.env.wasmPaths = ROOT + 'runtime/';
    return mod.KokoroTTS.from_pretrained(MODEL_ID, {
      dtype: 'q8', device: 'wasm',
      progress_callback: function (p) {
        if (p && p.status === 'progress' && /onnx/.test(p.file || '') && onProgress) onProgress(Math.round(p.progress || 0));
      }
    });
  }).then(function (tts) {
    try { localStorage.setItem(READY_KEY, '1'); } catch (e) {}
    return tts;
  }).catch(function (e) { _ttsPromise = null; throw e; });
  return _ttsPromise;
}

// INTENT: A queue player with speech.js createPlayer's interface. English items are
//   spoken by Kokoro, generated one or two items ahead of playback; an item in another
//   language is handed to opts.deviceSpeak (the device voice).
export function createNaturalPlayer(voiceId, opts) {
  opts = opts || {};
  var items = [], idx = -1, state = 'stopped', gen = 0;
  var holding = false, waiting = false;
  var ctx = null, source = null, tts = null;
  var made = {}, chain = Promise.resolve();
  var genMs = 0, audioMs = 0, warned = false;   // to tell the reader when the device is too slow

  function setState(s, msg) { state = s; if (opts.onState) opts.onState(s, msg || ''); }
  function isEnglish(it) { return !it.lang || /^en\b/i.test(it.lang); }

  // Generate item i (serially: one model run at a time) and keep the promise.
  function make(i) {
    if (made[i] || i >= items.length) return made[i];
    var it = items[i], myGen = gen;
    if (!it || !it.text || !isEnglish(it)) { made[i] = Promise.resolve(null); return made[i]; }
    made[i] = chain = chain.then(function () {
      if (myGen !== gen) return null;
      var t0 = performance.now();
      return tts.generate(it.text, { voice: voiceId, speed: getRate() }).then(function (raw) {
        genMs += performance.now() - t0;
        if (raw) audioMs += raw.audio.length / raw.sampling_rate * 1000;
        return raw;
      });
    }).then(function (raw) {
      if (!raw) return null;
      // After a few verses: if making the audio takes longer than playing it, say so once.
      if (!warned && audioMs > 15000 && genMs > audioMs * 1.15 && opts.onProgress) {
        warned = true;
        opts.onProgress('This device makes the natural voice more slowly than it reads, so there will be pauses. A device voice reads without pauses.');
      }
      var buf = ctx.createBuffer(1, raw.audio.length, raw.sampling_rate);
      buf.copyToChannel(raw.audio, 0);
      return buf;
    });
    return made[i];
  }

  function speak(i) {
    if (i >= items.length) {
      if (holding) { idx = i - 1; waiting = true; return; }
      stop(); if (opts.onDone) opts.onDone(); return;
    }
    idx = i;
    var it = items[i], myGen = gen;
    if (!it || !it.text) { speak(i + 1); return; }
    if (opts.onItem) opts.onItem(i);
    if (!isEnglish(it)) {
      if (opts.deviceSpeak) opts.deviceSpeak(it, function () { if (myGen === gen && state === 'playing') speak(idx + 1); },
        function (msg) { if (myGen === gen) stop(msg); });
      else speak(i + 1);
      return;
    }
    make(i);
    make(i + 1);
    made[i].then(function (buf) {
      if (myGen !== gen) return;
      make(i + 2);
      if (!buf) { speak(i + 1); return; }
      source = ctx.createBufferSource();
      source.buffer = buf;
      source.connect(ctx.destination);
      source.onended = function () { if (myGen === gen && state === 'playing') { delete made[i]; speak(idx + 1); } };
      source.start();
    }).catch(function (e) {
      if (myGen === gen) stop('The natural voice failed (' + (e && e.message || e) + '). Choose a device voice.');
    });
  }

  function play(list, start) {
    if (list) items = list;
    if (!items.length) return;
    gen++; made = {};
    var AC = window.AudioContext || window.webkitAudioContext;
    if (!ctx) ctx = new AC();
    ctx.resume();                      // inside the click: unlocks audio on phones
    var from = (start >= 0 && start < items.length) ? start : 0;
    var myGen = gen;
    setState('playing');
    if (tts) { speak(from); return; }
    if (opts.onProgress) opts.onProgress(naturalDownloaded() ? 'Starting the natural voice…' : 'Downloading the natural voice (about ' + NATURAL_SIZE_MB + ' MB, once)…');
    loadNatural(function (pct) { if (opts.onProgress) opts.onProgress('Downloading the natural voice: ' + pct + '%'); })
      .then(function (t) { tts = t; if (opts.onProgress) opts.onProgress(''); if (myGen === gen && state !== 'stopped') speak(from); })
      .catch(function (e) { if (myGen === gen) stop('The natural voice could not load (' + (e && e.message || e) + '). Choose a device voice.'); });
  }
  function jump(i) {
    if (!items.length) return;
    gen++; made = {};
    if (source) { try { source.onended = null; source.stop(); } catch (e) {} source = null; }
    if (ctx && ctx.state === 'suspended') ctx.resume();
    setState('playing');
    if (tts) speak(i); else play(null, i);
  }
  function pause() { if (state === 'playing' && ctx) { ctx.suspend(); setState('paused'); } }
  function resume() { if (state === 'paused' && ctx) { ctx.resume(); setState('playing'); } }
  function stop(msg) {
    gen++; made = {}; holding = false; waiting = false;
    if (source) { try { source.onended = null; source.stop(); } catch (e) {} source = null; }
    if (window.speechSynthesis) window.speechSynthesis.cancel();
    idx = -1;
    setState('stopped', msg);
  }
  function restartItem() { if (state === 'playing' && idx >= 0) jump(idx); }
  function hold() { holding = true; }
  function append(list) {
    items = items.concat(list || []);
    if (waiting && state === 'playing') { waiting = false; speak(idx + 1); }
    else if (state === 'playing' && tts) make(idx + 1);
  }
  function release() {
    holding = false;
    if (waiting) { waiting = false; if (state === 'playing') { stop(); if (opts.onDone) opts.onDone(); } }
  }

  return {
    play: play, jump: jump, pause: pause, resume: resume, stop: stop, restartItem: restartItem,
    hold: hold, append: append, release: release,
    get state() { return state; }, get index() { return idx; }, get items() { return items; }
  };
}

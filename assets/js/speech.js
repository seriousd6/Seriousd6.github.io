/* speech.js — reading aloud with the device's own voices (Web Speech API).
 *
 * One player for every page that reads Scripture aloud (the reader's Listen button,
 * Today's reading). It reads a queue of short items (a verse each), and:
 *   - prefers a voice that lives on the device, so reading works offline; the reader
 *     may choose another voice, kept per language in bsw_tts_voice_<lang>;
 *   - says why when the device cannot speak, instead of skipping silently;
 *   - if a voice that needs the internet fails, tries once more with an on-device one.
 *
 * INTENT: The first speak() must run inside the click that asked for it (iOS and
 *   Chrome require a user gesture), so play() speaks synchronously; voices are
 *   fetched ahead of time by warmVoices().
 */
'use strict';

import { NATURAL_VOICES, NATURAL_SIZE_MB, naturalSupported, naturalDownloaded, createNaturalPlayer } from './natural-voice.js';
import { recordedAvailable, recordedKnown, createRecordedPlayer, RECORDED_ID, RECORDED_LABEL, RECORDED_VERSION } from './recorded-voice.js';

var _synth = (typeof window !== 'undefined') ? window.speechSynthesis : null;
var RATE_KEY = 'bsw_reader_tts_rate';
var LANG_NAMES = { en: 'English', he: 'Hebrew', iw: 'Hebrew', el: 'Greek', es: 'Spanish', fr: 'French',
  de: 'German', pt: 'Portuguese', it: 'Italian', ru: 'Russian', zh: 'Chinese', ar: 'Arabic', ko: 'Korean',
  ja: 'Japanese', hi: 'Hindi', id: 'Indonesian', nl: 'Dutch', sw: 'Swahili', tl: 'Tagalog', vi: 'Vietnamese' };

export function speechSupported() {
  return !!(_synth && typeof SpeechSynthesisUtterance !== 'undefined');
}

// Ask for the voice list early; browsers fill it in asynchronously.
export function warmVoices() {
  recordedAvailable();                     // so a chosen recording is known before Listen
  if (!speechSupported()) return;
  _synth.getVoices();
  if (_synth.addEventListener) _synth.addEventListener('voiceschanged', function () { _synth.getVoices(); });
}

export function getRate() {
  var r = parseFloat(localStorage.getItem(RATE_KEY));
  return (r >= 0.5 && r <= 2) ? r : 1;
}
export function setRate(r) { try { localStorage.setItem(RATE_KEY, String(r)); } catch (e) {} }

// Biblical Hebrew and Greek are read by a modern Hebrew or Greek voice.
function _base(lang) {
  var b = String(lang || 'en').toLowerCase().split(/[-_]/)[0];
  if (b === 'hbo') return 'he';
  if (b === 'grc') return 'el';
  if (b === 'iw') return 'he';
  return b;
}
export function langName(lang) { return LANG_NAMES[_base(lang)] || lang; }

export function voicesFor(lang) {
  if (!speechSupported()) return [];
  var b = _base(lang);
  return _synth.getVoices().filter(function (v) {
    var vb = _base(v.lang);
    return vb === b || (b === 'he' && /^iw/i.test(v.lang));
  });
}

function _score(v) {
  var s = 0;
  if (v.localService) s += 100;                       // works offline
  if (/natural|neural|enhanced|premium/i.test(v.name)) s += 10;
  if (v.default) s += 5;
  if (/en-US|en-GB/i.test(v.lang)) s += 2;
  return s;
}

// The natural (Kokoro) voice chosen for this language, or null. English only.
export function naturalChoice(lang) {
  if (_base(lang) !== 'en' || !naturalSupported()) return null;
  var saved = localStorage.getItem('bsw_tts_voice_en') || '';
  var id = saved.indexOf('natural:') === 0 ? saved.slice(8) : '';
  return NATURAL_VOICES.some(function (v) { return v.id === id; }) ? id : null;
}

// The recorded reading (recorded-voice.js) when it is chosen and this site has it. English
// only; it reads only the version it was recorded from (createPlayer's version option).
export function recordedChoice(lang) {
  if (_base(lang) !== 'en' || !recordedKnown()) return null;
  return localStorage.getItem('bsw_tts_voice_en') === 'recorded:' + RECORDED_ID ? RECORDED_ID : null;
}

// The saved voice for this language if the device still has it, otherwise the best
// on-device voice. null = no voice list yet (let the browser choose); false = the
// device has no voice for this language at all.
export function pickVoice(lang) {
  if (!speechSupported()) return false;
  var all = _synth.getVoices();
  if (!all.length) return null;
  var list = voicesFor(lang);
  if (!list.length) return false;
  var saved = localStorage.getItem('bsw_tts_voice_' + _base(lang));
  var hit = saved && list.find(function (v) { return v.name === saved; });
  if (hit) return hit;
  return list.slice().sort(function (a, b) { return _score(b) - _score(a); })[0];
}
export function setVoice(lang, name) {
  try {
    if (name) localStorage.setItem('bsw_tts_voice_' + _base(lang), name);
    else localStorage.removeItem('bsw_tts_voice_' + _base(lang));
  } catch (e) {}
}

// A <select> of the device's voices for a language; on-device voices first.
export function voiceSelect(lang, onChange) {
  var sel = document.createElement('select');
  sel.className = 'tts-voice-sel';
  sel.setAttribute('aria-label', 'Reading voice');
  function fill() {
    var list = voicesFor(lang).slice().sort(function (a, b) { return _score(b) - _score(a); });
    var cur = pickVoice(lang), nat = naturalChoice(lang), rec = recordedChoice(lang);
    sel.innerHTML = '';
    if (_base(lang) === 'en' && recordedKnown()) {
      var rg = document.createElement('optgroup');
      rg.label = 'Recorded reading (' + RECORDED_VERSION + ' only)';
      var ro = document.createElement('option');
      ro.value = 'recorded:' + RECORDED_ID; ro.textContent = RECORDED_LABEL;
      if (rec) ro.selected = true;
      rg.appendChild(ro);
      sel.appendChild(rg);
      if (!naturalSupported() && list.length) { var dg0 = document.createElement('optgroup'); dg0.label = 'This device\u2019s voices'; sel.appendChild(dg0); }
    }
    if (_base(lang) === 'en' && naturalSupported()) {
      var g = document.createElement('optgroup');
      g.label = naturalDownloaded() ? 'Natural voices (work offline)' : 'Natural voices (download about ' + NATURAL_SIZE_MB + ' MB once)';
      NATURAL_VOICES.forEach(function (v) {
        var o = document.createElement('option');
        o.value = 'natural:' + v.id; o.textContent = v.label;
        if (nat === v.id) o.selected = true;
        g.appendChild(o);
      });
      sel.appendChild(g);
      if (list.length) { var dg = document.createElement('optgroup'); dg.label = 'This device\u2019s voices'; sel.appendChild(dg); }
    }
    var target = sel.lastElementChild && sel.lastElementChild.tagName === 'OPTGROUP' && sel.lastElementChild.label.indexOf('device') !== -1 ? sel.lastElementChild : sel;
    if (!list.length && _base(lang) === 'en' && naturalSupported()) { sel.disabled = false; return; }
    if (!list.length) {
      var none = document.createElement('option');
      none.textContent = 'No ' + langName(lang) + ' voice on this device';
      sel.appendChild(none); sel.disabled = true; return;
    }
    sel.disabled = false;
    list.forEach(function (v) {
      var o = document.createElement('option');
      o.value = v.name;
      o.textContent = v.name.replace(/^Microsoft |^Google /, '') + (v.localService ? '' : ' (needs internet)');
      if (!nat && !rec && cur && cur.name === v.name) o.selected = true;
      target.appendChild(o);
    });
  }
  fill();
  if (_base(lang) === 'en') recordedAvailable().then(function (ok) { if (ok) fill(); });
  if (speechSupported() && _synth.addEventListener) _synth.addEventListener('voiceschanged', fill);
  sel.addEventListener('change', function () { setVoice(lang, sel.value); if (onChange) onChange(); });
  sel.refill = fill;
  return sel;
}

export function describeError(code, lang) {
  switch (code) {
    case 'not-allowed':
      return 'The browser blocked reading aloud. Tap Listen again.';
    case 'network':
      return 'That voice needs the internet. Choose an on-device voice.';
    case 'language-unavailable':
    case 'voice-unavailable':
    case 'no-voice':
      return 'This device has no ' + langName(lang) + ' voice. Add one in the device’s speech settings.';
    case 'audio-busy':
    case 'audio-hardware':
      return 'The device’s sound is busy or unavailable.';
    default:
      return 'This device could not read aloud (' + (code || 'unknown error') + ').';
  }
}

// Speak one item with the device voice (used by the natural player for other languages).
function _deviceSpeak(it, onend, onfail) {
  var voice = pickVoice(it.lang);
  if (voice === false) { onfail(describeError('no-voice', it.lang)); return; }
  var u = new SpeechSynthesisUtterance(it.text);
  u.rate = getRate();
  if (voice) { u.voice = voice; u.lang = voice.lang; } else if (it.lang) u.lang = it.lang;
  u.onend = onend;
  u.onerror = function (e) { var c = e && e.error; if (c === 'interrupted' || c === 'canceled') return; onfail(describeError(c, it.lang)); };
  _synth.speak(u);
}

// INTENT: A queue player. items: [{ text, lang? }]. Callbacks:
//   onItem(i)               — item i is being read
//   onState(state, message) — 'playing' | 'paused' | 'stopped'; message when it stopped on a fault
//   onProgress(message)     — natural voice loading ('' when done)
//   version()               — the Bible version being read (so the recording plays only
//                             for the version it was recorded from)
// Items may carry ref: { book: bookId, ch, v } for the recorded reading.
// The recorded reading (recorded-voice.js) plays when it is chosen and the version
// matches; the natural voice (natural-voice.js) when one is chosen for English;
// otherwise the device's voices. All share this interface; play() picks one.
export function createPlayer(opts) {
  opts = opts || {};
  var quiet = false;
  var wrapped = {
    onItem: function (i) { if (opts.onItem) opts.onItem(i); },
    onState: function (s, m) { if (!quiet && opts.onState) opts.onState(s, m); },
    onProgress: function (m) { if (opts.onProgress) opts.onProgress(m); },
    onDone: function () { if (opts.onDone) opts.onDone(); },
    deviceSpeak: _deviceSpeak
  };
  var dev = _createDevicePlayer(wrapped), nat = null, natId = null, rec = null, cur = dev;
  function want(items) {
    var first = (items && items[0]) || {};
    if (recordedChoice(first.lang || 'en') && opts.version && opts.version() === RECORDED_VERSION) {
      return rec || (rec = createRecordedPlayer(wrapped));
    }
    var id = naturalChoice(first.lang || 'en');
    if (!id) return dev;
    if (!nat || natId !== id) { if (nat) nat.stop(); nat = createNaturalPlayer(id, wrapped); natId = id; }
    return nat;
  }
  function switchTo(items, start) {
    var next = want(items);
    if (next !== cur) { quiet = true; cur.stop(); quiet = false; cur = next; }
    return next;
  }
  return {
    play: function (list, start) { switchTo(list || cur.items).play(list, start); },
    jump: function (i) { cur.jump(i); },
    pause: function () { cur.pause(); },
    resume: function () { cur.resume(); },
    stop: function (m) { cur.stop(m); },
    // After the speed or the voice changed: same place, possibly the other engine.
    restartItem: function () {
      if (cur.state !== 'playing' || cur.index < 0) return;
      var items = cur.items, i = cur.index;
      var next = want(items);
      if (next === cur) { cur.restartItem(); return; }
      quiet = true; cur.stop(); quiet = false; cur = next;
      cur.play(items, i);
    },
    hold: function () { cur.hold(); },
    append: function (l) { cur.append(l); },
    release: function () { cur.release(); },
    get state() { return cur.state; }, get index() { return cur.index; }, get items() { return cur.items; }
  };
}

function _createDevicePlayer(opts) {
  opts = opts || {};
  var items = [], idx = -1, state = 'stopped', gen = 0;
  // hold(): more items are on their way (append); reaching the end then waits, not stops.
  var holding = false, waiting = false;

  function setState(s, msg) { state = s; if (opts.onState) opts.onState(s, msg || ''); }

  function speak(i, forceLocal) {
    if (i >= items.length) {
      if (holding) { idx = i - 1; waiting = true; return; }
      stop(); if (opts.onDone) opts.onDone(); return;
    }
    idx = i;
    var it = items[i];
    if (!it || !it.text) { speak(i + 1); return; }
    if (opts.onItem) opts.onItem(i);
    var voice = pickVoice(it.lang);
    if (voice === false) { stop(describeError('no-voice', it.lang)); return; }
    if (forceLocal && voice && !voice.localService) {
      voice = voicesFor(it.lang).filter(function (v) { return v.localService; })[0] || voice;
    }
    var u = new SpeechSynthesisUtterance(it.text);
    u.rate = getRate();
    if (voice) { u.voice = voice; u.lang = voice.lang; }
    else if (it.lang) u.lang = it.lang;
    var my = gen;
    u.onend = function () { if (my === gen && state === 'playing') speak(idx + 1); };
    u.onerror = function (e) {
      if (my !== gen) return;
      var code = e && e.error;
      if (code === 'interrupted' || code === 'canceled') return;
      if (!forceLocal && voice && !voice.localService) { gen++; speak(idx, true); return; }
      stop(describeError(code, it.lang));
    };
    _synth.speak(u);
  }

  function play(list, start) {
    if (!speechSupported()) { setState('stopped', 'This browser cannot read aloud.'); return; }
    if (list) items = list;
    if (!items.length) return;
    gen++;
    _synth.cancel();
    setState('playing');
    speak(start >= 0 && start < items.length ? start : 0);
  }
  function hold() { holding = true; }
  function append(list) {
    items = items.concat(list || []);
    if (waiting && state === 'playing') { waiting = false; speak(idx + 1); }
  }
  function release() {
    holding = false;
    if (waiting) { waiting = false; if (state === 'playing') { stop(); if (opts.onDone) opts.onDone(); } }
  }
  function jump(i) { if (!items.length) return; gen++; _synth.cancel(); setState('playing'); speak(i); }
  function pause() { if (state === 'playing') { _synth.pause(); setState('paused'); } }
  function resume() { if (state === 'paused') { _synth.resume(); setState('playing'); } }
  function stop(msg) {
    gen++; holding = false; waiting = false;
    if (_synth) _synth.cancel();
    idx = -1;
    setState('stopped', msg);
  }
  // Re-read the current item, e.g. after the speed or the voice changed.
  function restartItem() { if (state === 'playing' && idx >= 0) jump(idx); }

  return {
    play: play, jump: jump, hold: hold, append: append, release: release, pause: pause, resume: resume, stop: stop, restartItem: restartItem,
    get state() { return state; }, get index() { return idx; }, get items() { return items; }
  };
}

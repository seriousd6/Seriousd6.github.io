/* recorded-voice.js — Bob Souer's reading of the Berean Standard Bible, where the site has it.
 *
 * The recording is public domain (berean.bible/terms.htm: every file offered on BereanBible.com,
 * OpenBible.com and the other listed sites, audio included). It is about 600 MB, too large for
 * the public site, so only the household box carries it, beside the site folder:
 *   data/audio/souer/index.json            { narrator, version: "BSB", books: [bookId, …] }
 *   data/audio/souer/times/<bookId>.json   { "<ch>": { d: seconds, v: { "<verse>": start } } }
 *   data/audio/souer/<bookId>/<ch>.webm    one chapter, Opus
 * Verse start times come from aligning the BSB text to the audio (a speech model, offline).
 * data/audio-recordings.json says which recordings a copy carries: an empty list on the public
 * site, ["souer"] on the box (written by the box's apply.sh). Without souer there, nothing here
 * is offered.
 *
 * INTENT: A queue player with speech.js createPlayer's interface. Items that carry a ref
 *   ({ book, ch, v }) are played from the chapter file; items without one (spoken headings)
 *   are skipped, since Souer announces each chapter himself, which is kept when a run starts
 *   at a chapter's first verse.
 */
'use strict';

import { _resolve } from './core.js';
import { getRate } from './speech.js';

var ROOT = _resolve('../../data/audio/souer/');
var LIST = _resolve('../../data/audio-recordings.json');
export var RECORDED_ID = 'souer';
export var RECORDED_LABEL = 'Bob Souer (recorded, BSB)';
export var RECORDED_VERSION = 'BSB';

var _index = null, _probe = null, _times = {};

// Resolves true when this site has the recording and the browser can play it.
export function recordedAvailable() {
  if (_probe) return _probe;
  var a = typeof document !== 'undefined' ? document.createElement('audio') : null;
  if (!a || !a.canPlayType || !a.canPlayType('audio/webm; codecs="opus"')) return (_probe = Promise.resolve(false));
  // data/audio-recordings.json is on every copy of the site (an empty list on the public one),
  // so asking costs no failed request where there is no recording.
  _probe = fetch(LIST).then(function (r) { return r.ok ? r.json() : null; })
    .then(function (l) {
      if (!l || !Array.isArray(l.recordings) || l.recordings.indexOf(RECORDED_ID) === -1) return null;
      return fetch(ROOT + 'index.json').then(function (r) { return r.ok ? r.json() : null; });
    })
    .then(function (j) { _index = j && Array.isArray(j.books) ? j : null; return !!_index; })
    .catch(function () { return false; });
  return _probe;
}
// Known yet, without waiting (false until recordedAvailable() has resolved true).
export function recordedKnown() { return !!_index; }

function _bookTimes(book) {
  if (!_times[book]) {
    _times[book] = fetch(ROOT + 'times/' + book + '.json').then(function (r) { return r.ok ? r.json() : null; })
      .catch(function () { return null; });
  }
  return _times[book];
}

// A tiny silent WAV: played inside the tap so phones let this element play later on its own.
var SILENCE = 'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQAAAAA=';

export function createRecordedPlayer(cb) {
  var audio = new Audio();
  audio.preload = 'auto';
  var items = [], idx = -1, state = 'stopped', holding = false, waiting = false, gen = 0;
  var endAt = Infinity, timer = null, curSrc = '';

  function setState(s, m) { state = s; cb.onState(s, m); }
  function stopTimer() { if (timer) { clearInterval(timer); timer = null; } }
  function fail() { stop('The recording could not be played here.'); }

  function verseKeys(chT) { return Object.keys(chT.v).map(Number).sort(function (a, b) { return a - b; }); }
  function nextStart(chT, v) {
    var ks = verseKeys(chT);
    for (var i = 0; i < ks.length; i++) if (ks[i] > v) return chT.v[String(ks[i])];
    return chT.d;
  }
  function follows(a, b, chT) {      // b is the verse right after a, same chapter
    if (!a || !b || !a.ref || !b.ref || a.ref.book !== b.ref.book || +a.ref.ch !== +b.ref.ch) return false;
    var ks = verseKeys(chT), i = ks.indexOf(+a.ref.v);
    return i >= 0 && ks[i + 1] === +b.ref.v;
  }

  // Start item i (or the next one that has a recording) from its verse's start.
  function playFrom(i, myGen) {
    while (i < items.length && !(items[i].ref && items[i].ref.book)) i++;
    if (i >= items.length) {
      if (holding) { idx = i - 1; waiting = true; audio.pause(); return; }
      finish(); return;
    }
    var it = items[i];
    _bookTimes(it.ref.book).then(function (bt) {
      if (myGen !== gen) return;
      var chT = bt && bt[String(+it.ref.ch)];
      if (!chT || chT.v[String(+it.ref.v)] == null) { playFrom(i + 1, myGen); return; }
      var first = verseKeys(chT)[0] === +it.ref.v && !follows(items[i - 1], it, chT);
      var start = first ? 0 : chT.v[String(+it.ref.v)];
      var src = ROOT + it.ref.book + '/' + (+it.ref.ch) + '.webm';
      idx = i; endAt = nextStart(chT, +it.ref.v);
      cb.onItem(i);
      function go() {
        if (myGen !== gen) return;
        try { audio.currentTime = start; } catch (e) {}
        audio.playbackRate = getRate();
        watch(myGen);
        if (state !== 'playing') return;           // paused while the chapter loaded
        var p = audio.play();
        if (p && p.catch) p.catch(function () { if (myGen === gen) fail(); });
      }
      if (curSrc !== src) {
        curSrc = src; audio.src = src;
        audio.addEventListener('loadedmetadata', go, { once: true });
        audio.load();
      } else go();
    });
  }

  // Follow the verses as they are read; move to the next item at each verse's end.
  function watch(myGen) {
    stopTimer();
    timer = setInterval(function () {
      if (myGen !== gen || state !== 'playing') return;
      if (audio.currentTime < endAt - 0.05 && !audio.ended) return;
      var it = items[idx], nx = items[idx + 1];
      _bookTimes(it.ref.book).then(function (bt) {
        if (myGen !== gen) return;
        var chT = bt && bt[String(+it.ref.ch)];
        if (nx && chT && follows(it, nx, chT) && !audio.ended) {
          idx += 1; endAt = nextStart(chT, +nx.ref.v); cb.onItem(idx);   // keep playing, no seek
        } else {
          stopTimer(); audio.pause();
          playFrom(idx + 1, myGen);
        }
      });
    }, 100);
  }

  function finish() {
    gen++; stopTimer(); audio.pause(); idx = -1; holding = false; waiting = false;
    setState('stopped'); cb.onDone();
  }

  function play(list, start) {
    if (list) items = list.slice();
    if (!items.length) return;
    gen++; stopTimer(); waiting = false;
    // Unlock the element inside the tap (iOS); the chapter replaces this at once.
    if (!curSrc) { audio.src = SILENCE; var p = audio.play(); if (p && p.catch) p.catch(function () {}); }
    setState('playing');
    // A moment later, so a hold() made right after play() (Today plays its spoken heading,
    // which this player skips, then holds for the verses) is seen before the queue ends.
    var my = gen;
    Promise.resolve().then(function () { if (my === gen) playFrom(start >= 0 && start < items.length ? start : 0, my); });
  }
  function stop(m) {
    gen++; stopTimer(); audio.pause(); holding = false; waiting = false; idx = -1;
    if (state !== 'stopped' || m) setState('stopped', m);
  }
  audio.addEventListener('error', function () { if (state === 'playing' && curSrc && curSrc !== SILENCE) fail(); });

  return {
    play: play,
    jump: function (i) { if (!items.length) return; gen++; stopTimer(); audio.pause(); setState('playing'); playFrom(i, gen); },
    hold: function () { holding = true; },
    append: function (list) {
      items = items.concat(list || []);
      if (waiting && state === 'playing') { waiting = false; playFrom(idx + 1, gen); }
    },
    release: function () {
      holding = false;
      if (waiting && state === 'playing') { waiting = false; finish(); }
    },
    pause: function () { if (state !== 'playing') return; audio.pause(); setState('paused'); },
    resume: function () {
      if (state !== 'paused') return;
      setState('playing');
      if (waiting || idx < 0) return;
      audio.playbackRate = getRate();
      var p = audio.play(); if (p && p.catch) p.catch(fail);
    },
    stop: stop,
    restartItem: function () { audio.playbackRate = getRate(); },
    get state() { return state; }, get index() { return idx; }, get items() { return items; }
  };
}

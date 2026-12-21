/*
 * reader-audio.js — read-aloud (TTS) of the open reader passage.
 *
 * Reads the rendered chapter verse-by-verse, highlighting and auto-scrolling to the
 * current verse, with play / pause / stop, speed and voice controls. Speaking is done
 * by speech.js (the device's voices, on-device ones preferred so it works offline);
 * when the device cannot speak, the bar says why instead of skipping verses silently.
 *
 * INTENT: Turn passive reading into a hands-free / accessible study + devotional mode.
 * CHANGE? Reads `.reader-verse[data-v]` elements inside #reader-results (skipping compare
 *   cells); if that verse markup changes, update _collectVerses/_verseText. A
 *   MutationObserver on #reader-results stops playback on any re-render (new lookup /
 *   chapter) so audio never desyncs from the visible text.
 * VERIFY: Open /read/, load a chapter, click "Listen" — it reads aloud, the current
 *   verse highlights and scrolls into view; Pause/Resume/Stop, speed and voice work;
 *   navigating to another chapter stops playback.
 */
import {
  speechSupported, warmVoices, getRate, setRate, createPlayer, voiceSelect, pickVoice, describeError
} from './speech.js';
import { normalizeBook, getVersion } from './core.js';

var _verses   = [];          // ordered .reader-verse elements being read
var _btn      = null;
var _barEl    = null;
var _msgEl    = null;
var _observer = null;
var _player   = null;
var _voiceSel = null;

// Clean spoken text for one verse: drop the verse-number sup, xref notes, echo chips,
// and any injected interlinear row, then collapse whitespace.
function _verseText(verse) {
  var clone = verse.cloneNode(true);
  clone.querySelectorAll(
    '.reader-verse__num, .reader-xref-note, .reader-echo-marker, .reader-interlinear-row, sup'
  ).forEach(function (el) { el.remove(); });
  return (clone.textContent || '').replace(/\s+/g, ' ').trim();
}

function _collectVerses() {
  var results = document.getElementById('reader-results');
  if (!results) return [];
  return Array.prototype.slice.call(results.querySelectorAll('.reader-verse[data-v]'))
    .filter(function (v) { return !v.closest('.reader-compare-cell'); });
}

function _langOf(verse) {
  var el = verse && verse.closest('[lang]');
  return el ? el.lang : 'en';
}

// The first verse not scrolled above the top of the viewport — so "Listen" starts
// reading from where the user is currently looking.
function _firstVisibleIndex() {
  for (var i = 0; i < _verses.length; i++) {
    var r = _verses[i].getBoundingClientRect();
    if (r.bottom > 90) return i;
  }
  return 0;
}

function _highlight(i) {
  _verses.forEach(function (v, j) { v.classList.toggle('reader-verse--reading', j === i); });
  if (_verses[i] && _verses[i].scrollIntoView) {
    _verses[i].scrollIntoView({ block: 'center', behavior: 'smooth' });
  }
}

function _showMessage(msg) {
  if (!_msgEl) return;
  _msgEl.textContent = msg || '';
  _msgEl.hidden = !msg;
}

function _play() {
  _verses = _collectVerses();
  if (!_verses.length) return;
  var lang = _langOf(_verses[0]);
  if (pickVoice(lang) === false) { _showMessage(describeError('no-voice', lang)); return; }
  _showMessage('');
  if (_voiceSel) { var fresh = _makeVoiceSel(lang); _voiceSel.replaceWith(fresh); _voiceSel = fresh; }
  _armObserver();
  var items = _verses.map(function (v) {
    return { text: _verseText(v), lang: _langOf(v),
      ref: { book: normalizeBook(v.getAttribute('data-book') || ''), ch: +v.getAttribute('data-ch'), v: +v.getAttribute('data-v') } };
  });
  var start = (_player.index >= 0 && _player.index < _verses.length) ? _player.index : _firstVisibleIndex();
  _player.play(items, start);
}

// Click a verse while reading is active to jump playback there. Capture phase so it
// runs before the verse-text-highlight / number-popup handlers, which it suppresses.
function _onVerseClick(e) {
  if (!_player || _player.state === 'stopped') return;
  if (e.target.closest('.reader-verse__num, a, button, select, .reader-echo-marker, .reader-xref-note, .reader-audio-bar')) return;
  var verse = e.target.closest('#reader-results .reader-verse[data-v]');
  if (!verse || verse.closest('.reader-compare-cell')) return;
  var i = _verses.indexOf(verse);
  if (i < 0) return;
  e.preventDefault();
  e.stopPropagation();
  _player.jump(i);
}

function _toggle() {
  if (_player.state === 'playing') _player.pause();
  else if (_player.state === 'paused') _player.resume();
  else _play();
}

// Stop playback whenever the passage re-renders, so audio never reads stale/desynced text.
function _armObserver() {
  if (_observer) return;
  var results = document.getElementById('reader-results');
  if (!results) return;
  _observer = new MutationObserver(function () { _player.stop(); });
  _observer.observe(results, { childList: true });
}
function _disarmObserver() { if (_observer) { _observer.disconnect(); _observer = null; } }

function _updateUi(state) {
  // While active, verses show a pointer cursor (they're click-to-jump targets).
  document.body.classList.toggle('bsw-reader-audio-active', state !== 'stopped');
  if (_btn) {
    var active = state !== 'stopped';
    _btn.setAttribute('aria-pressed', active ? 'true' : 'false');
    _btn.classList.toggle('reader-audio-btn--on', active);
    _btn.textContent = state === 'playing' ? 'Pause' : (active ? 'Resume' : 'Listen');
  }
  if (_barEl) {
    var msgShown = _msgEl && !_msgEl.hidden;
    _barEl.hidden = state === 'stopped' && !msgShown;
    var tb = _barEl.querySelector('[data-act="toggle"]');
    if (tb) tb.textContent = state === 'playing' ? '⏸' : '▶';
    var st = _barEl.querySelector('.reader-audio-bar__status');
    var i = _player ? _player.index : -1;
    if (st) st.textContent = (i >= 0 && _verses[i]) ? 'verse ' + (_verses[i].getAttribute('data-v') || '') : '';
  }
}

function _makeVoiceSel(lang) {
  var s = voiceSelect(lang, function () { _player.restartItem(); });
  s.classList.add('reader-audio-bar__voice');
  return s;
}

function _buildBar() {
  var bar = document.createElement('div');
  bar.className = 'reader-audio-bar';
  bar.hidden = true;
  bar.innerHTML =
    '<button class="reader-audio-bar__btn" data-act="toggle" type="button" aria-label="Play or pause">⏸</button>' +
    '<button class="reader-audio-bar__btn" data-act="stop" type="button" aria-label="Stop reading">⏹</button>' +
    '<label class="reader-audio-bar__rate">Speed ' +
      '<select class="reader-audio-bar__rate-sel" aria-label="Reading speed">' +
        '<option value="0.75">0.75×</option><option value="1">1×</option>' +
        '<option value="1.25">1.25×</option><option value="1.5">1.5×</option><option value="2">2×</option>' +
      '</select></label>' +
    '<span class="reader-audio-bar__voice-slot"></span>' +
    '<span class="reader-audio-bar__status"></span>' +
    '<span class="reader-audio-bar__hint">tap a verse to jump</span>' +
    '<span class="reader-audio-bar__msg" role="status" hidden></span>';
  document.body.appendChild(bar);
  _msgEl = bar.querySelector('.reader-audio-bar__msg');
  _voiceSel = _makeVoiceSel('en');
  bar.querySelector('.reader-audio-bar__voice-slot').appendChild(_voiceSel);
  var sel = bar.querySelector('.reader-audio-bar__rate-sel');
  sel.value = String(getRate());
  sel.addEventListener('change', function () {
    setRate(parseFloat(sel.value));
    _player.restartItem();  // apply mid-read
  });
  bar.querySelector('[data-act="toggle"]').addEventListener('click', _toggle);
  bar.querySelector('[data-act="stop"]').addEventListener('click', function () { _showMessage(''); _player.stop(); });
  return bar;
}

export function initReaderAudio() {
  var browseBar = document.querySelector('.reader-browse-bar');
  if (!browseBar || document.getElementById('reader-audio-btn')) return;

  _btn = document.createElement('button');
  _btn.id        = 'reader-audio-btn';
  _btn.className = 'reader-audio-btn';
  _btn.type      = 'button';
  _btn.textContent = 'Listen';
  _btn.title     = 'Read this passage aloud';
  _btn.setAttribute('aria-pressed', 'false');

  // Visible directly in the browse bar (not tucked inside the view popover).
  var hint = browseBar.querySelector('.reader-browse-hint');
  browseBar.insertBefore(_btn, hint || null);

  if (!speechSupported()) {
    // Say so rather than hide the button: the reader may not know why it is missing.
    _btn.addEventListener('click', function () {
      _btn.textContent = 'This browser cannot read aloud';
      setTimeout(function () { _btn.textContent = 'Listen'; }, 4000);
    });
    return;
  }
  warmVoices();
  _player = createPlayer({
    version: getVersion,
    onItem: function (i) { _highlight(i); _updateUi(_player.state); },
    onProgress: function (m) { _showMessage(m); _updateUi(_player.state); },
    onState: function (state, msg) {
      if (state === 'stopped') {
        _verses.forEach(function (v) { v.classList.remove('reader-verse--reading'); });
        _disarmObserver();
        if (msg) _showMessage(msg);
      }
      _updateUi(state);
    }
  });
  _btn.addEventListener('click', _toggle);
  _barEl = _buildBar();
  document.addEventListener('click', _onVerseClick, true);  // click-a-verse-to-jump
  window.addEventListener('beforeunload', function () { _player.stop(); });
  window.speechSynthesis.cancel();   // clear any lingering utterance from a prior page
}

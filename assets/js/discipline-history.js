/* discipline-history.js — the History view: a month calendar of the disciplines done
 * each day, streaks, and a day panel where any day's ticks can be set by hand.
 *
 * Everything comes from tracker.js (getStatus, getManual, toggleManual), so a day
 * shows exactly what Today's checklist showed on that day: auto-detected from the
 * tools, or ticked by hand. Worship and fasting are weekly in the checklist; here
 * they show on the day they were logged, and their streaks count weeks.
 *
 * Shipped at a stable URL (tools/build-assets.mjs EXTERNAL_STABLE): the Discipline
 * page imports it from an inline module.
 */
'use strict';

import { getStatus, getManual, setManual, toggleManual, onUpdate, _todayStr } from './tracker.js';

export var HISTORY_DISCIPLINES = [
  { key: 'reading',    label: 'Reading plan',     color: '#6b8e23' },
  { key: 'devotional', label: 'Devotional',       color: '#e67e22' },
  { key: 'memory',     label: 'Scripture memory', color: '#2980b9' },
  { key: 'prayer',     label: 'Prayer journal',   color: '#8e44ad' },
  { key: 'reflection', label: 'Study reflection', color: '#16a085' },
  { key: 'gratitude',  label: 'Gratitude',        color: '#d4a017' },
  { key: 'worship',    label: 'Worship',          color: '#c0392b', weekly: true },
  { key: 'fasting',    label: 'Fasting',          color: '#7f8c8d', weekly: true }
];
var MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December'];
var LOOKBACK = 400;   // days of streak history; matches tracker.js pruning

function _pad(n) { return (n < 10 ? '0' : '') + n; }
function _fmt(d) { return d.getFullYear() + '-' + _pad(d.getMonth() + 1) + '-' + _pad(d.getDate()); }
function _parse(s) { return new Date(s + 'T00:00:00'); }
function _shift(s, n) { var d = _parse(s); d.setDate(d.getDate() + n); return _fmt(d); }
function _sunday(s) { var d = _parse(s); d.setDate(d.getDate() - d.getDay()); return _fmt(d); }
function _readList(key) {
  try { var v = JSON.parse(localStorage.getItem(key) || '[]'); return Array.isArray(v) ? v : []; }
  catch (e) { return []; }
}
function _esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }

// One pass over the stored data: date -> { key: true } for every discipline done that day.
function _collect(fromStr, toStr) {
  var out = {};
  var logged = { worship: {}, fasting: {} };
  _readList('bsw_worship').forEach(function (e) { if (e && e.date) logged.worship[e.date] = true; });
  _readList('bsw_fasting').forEach(function (e) { if (e && e.date) logged.fasting[e.date] = true; });
  for (var d = fromStr; d <= toStr; d = _shift(d, 1)) {
    var st = getStatus(d), day = {};
    HISTORY_DISCIPLINES.forEach(function (h) {
      var done;
      if (h.weekly) {
        var m = getManual(h.key, d);
        done = m !== undefined ? m : !!logged[h.key][d];
      } else {
        done = !!st[h.key];
      }
      if (done) day[h.key] = true;
    });
    out[d] = day;
  }
  return out;
}

// Daily streak: consecutive days ending today, or yesterday when today is not done yet.
function _dailyStreaks(map, key, today) {
  var cur = 0, d = map[today] && map[today][key] ? today : _shift(today, -1);
  while (map[d] && map[d][key]) { cur++; d = _shift(d, -1); }
  var best = 0, run = 0;
  Object.keys(map).sort().forEach(function (k) {
    if (map[k][key]) { run++; if (run > best) best = run; } else run = 0;
  });
  return { current: cur, best: best, unit: 'day' };
}

// Weekly streak: consecutive Sunday–Saturday weeks with the discipline logged.
function _weeklyStreaks(map, key, today) {
  var weeks = {};
  Object.keys(map).forEach(function (k) { if (map[k][key]) weeks[_sunday(k)] = true; });
  var w = _sunday(today), cur = 0;
  if (!weeks[w]) w = _shift(w, -7);
  while (weeks[w]) { cur++; w = _shift(w, -7); }
  var best = 0, run = 0, first = _sunday(Object.keys(map).sort()[0] || today);
  for (var x = first; x <= _sunday(today); x = _shift(x, 7)) {
    if (weeks[x]) { run++; if (run > best) best = run; } else run = 0;
  }
  return { current: cur, best: best, unit: 'week' };
}

function _anyStreak(map, today) {
  var any = {};
  Object.keys(map).forEach(function (k) { any[k] = { any: Object.keys(map[k]).length > 0 }; });
  return _dailyStreaks(any, 'any', today);
}

// INTENT: Draw the History view into `root`. Re-draws itself on tracker changes in this
//   tab and on storage changes from other tabs.
export function renderHistory(root) {
  if (!root) return;
  var today = _todayStr();
  var view = { y: _parse(today).getFullYear(), m: _parse(today).getMonth(), sel: today };
  var map = {};

  function refreshData() { map = _collect(_shift(today, -(LOOKBACK - 1)), today); }
  function dayMap(ds) {
    if (map[ds]) return map[ds];
    if (ds > today) return {};
    var one = _collect(ds, ds); map[ds] = one[ds]; return map[ds];
  }

  function streakCards() {
    var html = '<div class="hist-streaks">';
    var any = _anyStreak(map, today);
    html += '<div class="hist-streak hist-streak--any"><span class="hist-streak__num">' + any.current + '</span>' +
      '<span class="hist-streak__lbl">day streak, any discipline</span>' +
      '<span class="hist-streak__best">best ' + any.best + '</span></div>';
    HISTORY_DISCIPLINES.forEach(function (h) {
      var s = h.weekly ? _weeklyStreaks(map, h.key, today) : _dailyStreaks(map, h.key, today);
      html += '<div class="hist-streak"><span class="hist-dot" style="background:' + h.color + '"></span>' +
        '<span class="hist-streak__num">' + s.current + '</span>' +
        '<span class="hist-streak__lbl">' + _esc(h.label) + ' · ' + (s.current === 1 ? s.unit : s.unit + 's') + '</span>' +
        '<span class="hist-streak__best">best ' + s.best + '</span></div>';
    });
    return html + '</div>';
  }

  function calendar() {
    var first = new Date(view.y, view.m, 1), days = new Date(view.y, view.m + 1, 0).getDate();
    var monthDays = 0, counts = {};
    var html = '<div class="hist-cal">' +
      '<div class="hist-cal__nav">' +
      '<button type="button" class="hist-cal__btn" data-nav="-1" aria-label="Previous month">‹</button>' +
      '<h3 class="hist-cal__title">' + MONTHS[view.m] + ' ' + view.y + '</h3>' +
      '<button type="button" class="hist-cal__btn" data-nav="1" aria-label="Next month"' +
      (view.y === _parse(today).getFullYear() && view.m === _parse(today).getMonth() ? ' disabled' : '') + '>›</button>' +
      '</div><div class="hist-cal__grid" role="grid">';
    ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].forEach(function (d) { html += '<div class="hist-cal__dow">' + d + '</div>'; });
    for (var i = 0; i < first.getDay(); i++) html += '<div class="hist-cal__pad"></div>';
    for (var dnum = 1; dnum <= days; dnum++) {
      var ds = view.y + '-' + _pad(view.m + 1) + '-' + _pad(dnum);
      var future = ds > today, dm = future ? {} : dayMap(ds), keys = Object.keys(dm);
      if (keys.length) monthDays++;
      keys.forEach(function (k) { counts[k] = (counts[k] || 0) + 1; });
      var label = MONTHS[view.m] + ' ' + dnum + ': ' + (keys.length ? keys.length + ' done' : 'nothing recorded');
      html += '<button type="button" class="hist-cal__day' + (ds === today ? ' hist-cal__day--today' : '') +
        (ds === view.sel ? ' hist-cal__day--sel' : '') + (future ? ' hist-cal__day--future' : '') +
        (keys.length ? ' hist-cal__day--some' : '') + '" data-date="' + ds + '"' + (future ? ' disabled' : '') +
        ' aria-label="' + _esc(label) + '"><span class="hist-cal__num">' + dnum + '</span><span class="hist-cal__dots">';
      HISTORY_DISCIPLINES.forEach(function (h) {
        if (dm[h.key]) html += '<span class="hist-dot" style="background:' + h.color + '"></span>';
      });
      html += '</span></button>';
    }
    html += '</div>';
    html += '<p class="hist-cal__sum">' + monthDays + (monthDays === 1 ? ' day' : ' days') + ' with a discipline this month' +
      (counts.reading ? ' · reading on ' + counts.reading : '') +
      (counts.prayer ? ' · prayer journal on ' + counts.prayer : '') + '.</p>';
    html += '<div class="hist-legend">';
    HISTORY_DISCIPLINES.forEach(function (h) {
      html += '<span class="hist-legend__item"><span class="hist-dot" style="background:' + h.color + '"></span>' + _esc(h.label) + '</span>';
    });
    return html + '</div></div>';
  }

  function dayPanel() {
    var ds = view.sel, dm = dayMap(ds), d = _parse(ds);
    var html = '<div class="hist-day"><h3 class="hist-day__title">' +
      d.toLocaleDateString(undefined, { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' }) + '</h3><ul class="hist-day__list">';
    HISTORY_DISCIPLINES.forEach(function (h) {
      var done = !!dm[h.key], manual = getManual(h.key, ds) !== undefined;
      html += '<li class="hist-day__row"><button type="button" class="hist-day__tick' + (done ? ' hist-day__tick--on' : '') +
        '" data-key="' + h.key + '" aria-pressed="' + done + '" aria-label="' + _esc(h.label) + (done ? ' done' : ' not done') + '">' +
        (done ? '✓' : '') + '</button><span class="hist-dot" style="background:' + h.color + '"></span>' +
        '<span class="hist-day__lbl">' + _esc(h.label) + '</span>' +
        (manual ? '<span class="hist-day__how">set by hand</span>' : done ? '<span class="hist-day__how">from your ' + (h.key === 'reading' ? 'plan' : 'entries') + '</span>' : '') +
        '</li>';
    });
    return html + '</ul><p class="hist-day__hint">Days tick themselves from your plans, journal and notes. Tap a circle to set a day by hand.</p></div>';
  }

  function draw() {
    root.innerHTML = '<div class="hist">' + streakCards() + '<div class="hist-main">' + calendar() + dayPanel() + '</div></div>';
    root.querySelectorAll('[data-nav]').forEach(function (b) {
      b.addEventListener('click', function () {
        view.m += +b.getAttribute('data-nav');
        if (view.m < 0) { view.m = 11; view.y--; } else if (view.m > 11) { view.m = 0; view.y++; }
        draw();
      });
    });
    root.querySelectorAll('.hist-cal__day[data-date]').forEach(function (b) {
      b.addEventListener('click', function () { view.sel = b.getAttribute('data-date'); draw(); });
    });
    root.querySelectorAll('.hist-day__tick').forEach(function (b) {
      b.addEventListener('click', function () {
        var key = b.getAttribute('data-key'), ds = view.sel;
        var h = HISTORY_DISCIPLINES.find(function (x) { return x.key === key; });
        if (h && h.weekly) {
          // Weekly rows show the day they were logged. A hand tick that agrees with the
          // log is cleared rather than kept, as toggleManual does for daily rows.
          var on = !!dayMap(ds)[key];
          var logged = _readList(key === 'worship' ? 'bsw_worship' : 'bsw_fasting')
            .some(function (e) { return e && e.date === ds; });
          var want = !on;
          setManual(key, want === logged ? null : want, ds);
        } else {
          toggleManual(key, ds);
        }
        // onUpdate below redraws.
      });
    });
  }

  refreshData();
  draw();
  onUpdate(function () { refreshData(); draw(); });
  window.addEventListener('storage', function (e) {
    if (!e.key || /^bsw_(tracker|plans|journal|reflections|worship|gratitude|fasting)$/.test(e.key)) { refreshData(); draw(); }
  });
}

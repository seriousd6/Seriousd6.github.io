/* plans-state.js — the one reading-plan state, shared by Today and Discipline.
 *
 * Storage key: bsw_plans
 *   { [planId]: {
 *       startDate: 'YYYY-MM-DD',          // Day 1 — the day the reader pressed Start
 *       completed: { [dayNum]: 'YYYY-MM-DD' },   // the local date each day was marked
 *       catchUp?:  1 | 2                  // extra missed days offered each day
 *   } }
 *
 * A plan is "started" only when it has a startDate. Nothing starts a plan by being
 * viewed: Today shows "Choose a reading plan" until the reader presses Start.
 *
 * Catch-up, when days before today are still unmarked:
 *   - setCatchUp(id, n)       — offer n missed days alongside each day's reading
 *   - restartFromFirstMissed  — move Day 1 so the first unread day falls on today
 *   - markAllMissed           — "I read them elsewhere"
 *
 * Shipped at a stable URL (tools/build-assets.mjs EXTERNAL_STABLE) because the
 * Discipline page imports it from an inline module as well as daily.js.
 */
'use strict';

export var PLANS_KEY = 'bsw_plans';
var MIGRATED_KEY = 'bsw_plans_migrated';
var CALENDAR_PLANS = ['bible-in-a-year', 'bible-in-a-year-chronological'];
var TODAY_PLANS = ['bible-in-a-year', 'bible-in-a-year-chronological', 'mcheyne',
  'nt-90-days', 'psalms-proverbs', 'gospels-30-days'];

function _pad(n) { return (n < 10 ? '0' : '') + n; }
export function fmtDate(d) { return d.getFullYear() + '-' + _pad(d.getMonth() + 1) + '-' + _pad(d.getDate()); }
export function localToday() { return fmtDate(new Date()); }
function _parse(s) { return new Date(s + 'T00:00:00'); }
function _addDays(s, n) { var d = _parse(s); d.setDate(d.getDate() + n); return fmtDate(d); }
function _diffDays(a, b) { return Math.round((_parse(b) - _parse(a)) / 86400000); }

export function getState() {
  try { var s = JSON.parse(localStorage.getItem(PLANS_KEY) || '{}'); return s && typeof s === 'object' ? s : {}; }
  catch (e) { return {}; }
}
export function saveState(s) {
  localStorage.setItem(PLANS_KEY, JSON.stringify(s));
  try { window.dispatchEvent(new CustomEvent('bsw-plans-change')); } catch (e) {}
}

export function isStarted(entry) { return !!(entry && entry.startDate); }
export function startedIds() {
  var s = getState();
  return Object.keys(s).filter(function (id) { return isStarted(s[id]); });
}

// Days between one plan "day" and the next: the catechism plans move a week at a time.
export function stepDays(plan) { return plan && plan.type === 'catechism' ? 7 : 1; }

// Day number for a date (default today); Day 1 is the start date. May be < 1 for a
// plan set to start in the future, or > total_days once the plan's span has passed.
export function dayNum(entry, date, plan) {
  if (!isStarted(entry)) return 1;
  return Math.floor(_diffDays(entry.startDate, date || localToday()) / stepDays(plan)) + 1;
}
export function dateOfDay(entry, dn, plan) {
  return isStarted(entry) ? _addDays(entry.startDate, (dn - 1) * stepDays(plan)) : '';
}

export function isDayDone(entry, dn) { return !!(entry && entry.completed && entry.completed[dn]); }
export function completedCount(entry) { return entry && entry.completed ? Object.keys(entry.completed).length : 0; }

// Days before today (within the plan) that are still unmarked, oldest first.
export function missedDays(plan, entry) {
  var out = [];
  if (!isStarted(entry)) return out;
  var dn = Math.min(dayNum(entry, null, plan), plan.total_days + 1);
  for (var i = 1; i < dn; i++) if (!isDayDone(entry, i)) out.push(i);
  return out;
}

// The missed days to offer today under the catch-up pace: n per day, less any missed
// day already marked today, so finishing today's share leaves tomorrow's for tomorrow.
export function catchUpToday(plan, entry) {
  var n = entry && entry.catchUp ? entry.catchUp : 0;
  if (!n) return [];
  var today = localToday(), dn = dayNum(entry, null, plan), doneToday = 0;
  Object.keys(entry.completed || {}).forEach(function (k) {
    if (+k < dn && entry.completed[k] === today) doneToday++;
  });
  return missedDays(plan, entry).slice(0, Math.max(0, n - doneToday));
}

function _update(id, fn) {
  var s = getState();
  if (!s[id]) s[id] = { completed: {} };
  if (!s[id].completed) s[id].completed = {};
  fn(s[id], s);
  saveState(s);
}

export function startPlan(id, date) {
  var s = getState();
  s[id] = { startDate: date || localToday(), completed: {} };
  saveState(s);
}
export function stopPlan(id) { var s = getState(); delete s[id]; saveState(s); }
export function setStartDate(id, date) { if (date) _update(id, function (e) { e.startDate = date; }); }
export function setDayDone(id, dn, done) {
  _update(id, function (e) {
    if (done) e.completed[dn] = localToday(); else delete e.completed[dn];
  });
}
export function setCatchUp(id, n) {
  _update(id, function (e) { if (n) e.catchUp = n; else delete e.catchUp; });
}
export function restartFromFirstMissed(id, plan) {
  var e = getState()[id];
  var m = missedDays(plan, e);
  if (!m.length) return;
  _update(id, function (en) { en.startDate = _addDays(localToday(), -(m[0] - 1) * stepDays(plan)); delete en.catchUp; });
}
export function markAllMissed(id, plan) {
  var m = missedDays(plan, getState()[id]);
  _update(id, function (e) {
    m.forEach(function (dn) { e.completed[dn] = localToday(); });
    delete e.catchUp;
  });
}

// One-time move from the old two-system storage:
//   - Today used to keep its own start date in bsw_daily_start_<id>, written just by
//     viewing a plan. A plan the reader marked days in keeps that date; one only chosen
//     from the menu starts today.
//   - The two Bible-in-a-Year plans followed the calendar (Day 1 = 1 January) with no
//     start date at all. Anyone who marked days there keeps that place.
export function migrate() {
  try {
    if (localStorage.getItem(MIGRATED_KEY)) return;
    var s = getState(), changed = false;
    var chosen = localStorage.getItem('bsw_daily_plan');
    TODAY_PLANS.forEach(function (id) {
      var e = s[id];
      if (isStarted(e)) return;
      var used = completedCount(e) > 0 || chosen === id;
      if (!used) return;
      // Nothing marked yet: a fresh start today, rather than days of arrears for a plan
      // that was only ever looked at.
      var start = localToday();
      if (completedCount(e) > 0) {
        if (CALENDAR_PLANS.indexOf(id) !== -1) start = new Date().getFullYear() + '-01-01';
        else start = localStorage.getItem('bsw_daily_start_' + id) || start;
      }
      s[id] = { startDate: start, completed: (e && e.completed) || {} };
      changed = true;
    });
    if (changed) saveState(s);
    localStorage.setItem(MIGRATED_KEY, '1');
  } catch (e) {}
}

// ── Catch-up options, shared markup ─────────────────────────────────────────────
// Returns an element offering the three ways back on pace, or null when nothing is
// missed. onChange runs after any choice so the page can re-render.
export function catchUpOptions(plan, entry, onChange) {
  var missed = missedDays(plan, entry);
  if (!missed.length) return null;
  var n = missed.length, pace = entry.catchUp || 0;
  var box = document.createElement('div');
  box.className = 'plan-catchup-opts';
  var head = document.createElement('p');
  head.className = 'plan-catchup-opts__head';
  head.textContent = n + (n === 1 ? ' day' : ' days') + ' behind. ' +
    (pace ? 'Catching up: ' + pace + ' extra ' + (pace === 1 ? 'reading' : 'readings') +
      ' a day, about ' + Math.ceil(n / pace) + (Math.ceil(n / pace) === 1 ? ' day' : ' days') + ' to go.'
          : 'Choose a way back on pace:');
  box.appendChild(head);
  var row = document.createElement('div');
  row.className = 'plan-catchup-opts__row';
  function btn(label, title, fn) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'plan-catchup-opts__btn'; b.textContent = label; b.title = title;
    b.addEventListener('click', function () { fn(); if (onChange) onChange(); });
    row.appendChild(b);
  }
  if (pace !== 1) btn('Add 1 extra a day', 'Read one missed day alongside each day’s reading', function () { setCatchUp(plan.id, 1); });
  if (pace !== 2 && n > 1) btn('Add 2 extra a day', 'Read two missed days alongside each day’s reading', function () { setCatchUp(plan.id, 2); });
  if (pace) btn('Stop catching up', 'Show only each day’s reading', function () { setCatchUp(plan.id, 0); });
  btn('Pick up from Day ' + missed[0] + ' today', 'Move the plan’s dates so the first unread day is today; the finish date moves later',
    function () { restartFromFirstMissed(plan.id, plan); });
  btn('I read them elsewhere', 'Mark every missed day as read',
    function () { if (confirm('Mark all ' + n + ' missed ' + (n === 1 ? 'day' : 'days') + ' as read?')) markAllMissed(plan.id, plan); });
  box.appendChild(row);
  return box;
}

migrate();

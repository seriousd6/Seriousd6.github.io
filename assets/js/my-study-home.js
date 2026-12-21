/* my-study-home.js — the top of My Study (/notes/): one place for everything personal.
 *
 * Sections, each a short summary with its way in:
 *   Today's reading · Today's disciplines · Memory verses · Journal and sermon notes ·
 *   Bookmarks · Reading progress · History. The notes and highlights list follows below
 *   (notebook.js). The pages behind them keep their addresses: /discipline/ (and its tabs),
 *   /bookmarks/, /progress/, /today/.
 * Disciplines tick themselves from what the reader does (tracker.js, plan-auto.js); a tap
 * here sets one by hand for today.
 */
'use strict';

import { _resolve } from './core.js';
import { getState, dayNum, missedDays, isDayDone, localToday } from './plans-state.js';
import { autoMarkAll, chapterReadCount } from './plan-auto.js';
import { getToday, toggleManual, isAuto, onUpdate, getStatus } from './tracker.js';
import { _memGet, _memIsDue } from './mem.js';

var PLANS_ROOT = _resolve('../../data/plans');
var LABELS = { reading: 'Reading plan', devotional: 'Devotional', memory: 'Scripture memory', prayer: 'Prayer journal',
  reflection: 'Study reflection', worship: 'Worship (this week)', gratitude: 'Gratitude', fasting: 'Fasting (this week)' };
var TOTAL_CHAPTERS = 1189;

function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function arr(key) { try { var v = JSON.parse(localStorage.getItem(key) || '[]'); return Array.isArray(v) ? v : []; } catch (e) { return []; } }
function plural(n, one, many) { return n + ' ' + (n === 1 ? one : (many || one + 's')); }
function shift(s, n) { var d = new Date(s + 'T00:00:00'); d.setDate(d.getDate() + n); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }

function tile(id, title, body, links) {
  return '<section class="msh-tile" id="msh-' + id + '"><h2 class="msh-tile__title">' + title + '</h2>' +
    '<div class="msh-tile__body">' + body + '</div>' +
    (links && links.length ? '<p class="msh-tile__links">' + links.map(function (l) {
      return '<a class="msh-link" href="' + esc(l[0]) + '">' + esc(l[1]) + '</a>';
    }).join('') + '</p>' : '') + '</section>';
}

function readingTile(plans) {
  var st = getState();
  var ids = Object.keys(st).filter(function (id) { return st[id] && st[id].startDate; });
  if (!ids.length) return tile('reading', 'Today’s reading', '<p class="msh-muted">No reading plan yet.</p>', [['/today/', 'Choose a plan']]);
  var rows = ids.map(function (id) {
    var e = st[id], plan = plans[id];
    if (!plan) return '';
    var dn = dayNum(e, null, plan), missed = missedDays(plan, e).length;
    var line;
    if (dn < 1) line = 'begins ' + esc(e.startDate);
    else if (dn > plan.total_days) line = missed ? plural(missed, 'day') + ' still unread' : 'finished';
    else line = 'Day ' + dn + ' of ' + plan.total_days + (isDayDone(e, dn) ? ' · <span class="msh-ok">read ✓</span>' : '') +
      (missed ? ' · ' + plural(missed, 'day') + ' behind' : '');
    var passages = dn >= 1 && dn <= plan.total_days ? (plan.days[dn - 1] || {}).passages || [] : [];
    return '<li><strong>' + esc(plan.title) + '</strong>: ' + line +
      (passages.length ? '<br><span class="msh-muted">' + esc(passages.join(', ')) + '</span>' : '') + '</li>';
  }).join('');
  return tile('reading', 'Today’s reading', '<ul class="msh-list">' + rows + '</ul>', [['/today/', 'Open Today'], ['/discipline/?tab=plans', 'All plans']]);
}

function disciplinesTile() {
  var s = getToday(), keys = Object.keys(LABELS), done = keys.filter(function (k) { return s[k]; }).length;
  var html = '<p class="msh-muted">' + done + ' of ' + keys.length + ' done today. They tick themselves as you read, pray and write; tap one to set it by hand.</p><ul class="msh-checks">';
  keys.forEach(function (k) {
    html += '<li><button type="button" class="msh-check' + (s[k] ? ' msh-check--on' : '') + '" data-k="' + k + '" aria-pressed="' + !!s[k] + '">' +
      '<span class="msh-check__box" aria-hidden="true">' + (s[k] ? '✓' : '') + '</span>' + esc(LABELS[k]) +
      (!isAuto(k) ? ' <span class="msh-muted">(by hand)</span>' : '') + '</button></li>';
  });
  return tile('disciplines', 'Today’s disciplines', html + '</ul>', [['/discipline/', 'Discipline page']]);
}

function memoryTile() {
  var m = _memGet(), refs = Object.keys(m), due = refs.filter(function (r) { return _memIsDue(m[r]); }).length;
  var body = refs.length
    ? '<p><strong>' + plural(due, 'verse') + ' due</strong> of ' + refs.length + ' you are learning.</p>'
    : '<p class="msh-muted">No verses yet. Start with the starter groups.</p>';
  return tile('memory', 'Memory verses', body, [['/discipline/?tab=memory', due ? 'Review now' : 'Open memory verses']]);
}

function journalTile() {
  var parts = [
    ['bsw_journal', 'prayer', 'prayers', '/discipline/?tab=journal&jtab=prayers'],
    ['bsw_reflections', 'reflection', 'reflections', '/discipline/?tab=journal&jtab=reflections'],
    ['bsw_gratitude', 'gratitude entry', 'gratitude entries', '/discipline/?tab=journal&jtab=gratitude'],
    ['bsw_worship', 'sermon note', 'sermon notes', '/discipline/?tab=worship&wtab=sermons'],
    ['bsw_fasting', 'fast', 'fasts', '/discipline/?tab=worship&wtab=fasting']
  ];
  var last = '';
  var html = '<ul class="msh-list">' + parts.map(function (p) {
    var list = arr(p[0]);
    list.forEach(function (e) { if (e && e.date && e.date > last) last = e.date; });
    return '<li><a href="' + p[3] + '">' + plural(list.length, p[1], p[2]) + '</a></li>';
  }).join('') + '</ul>';
  if (last) html += '<p class="msh-muted">Last entry ' + esc(last) + '. All of them are also in the list below.</p>';
  return tile('journal', 'Journal and sermon notes', html, [['/discipline/?tab=journal', 'Write in the journal'], ['/discipline/?tab=worship', 'Log a sermon or a fast']]);
}

function bookmarksTile() {
  var b = arr('bsw_bookmarks');
  var html = b.length
    ? '<ul class="msh-list">' + b.slice(0, 4).map(function (x) {
        var ref = typeof x === 'string' ? x : (x && (x.ref || x.display || x.title)) || '';
        return ref ? '<li><a href="/read/?ref=' + encodeURIComponent(ref) + '">' + esc(ref) + '</a></li>' : '';
      }).join('') + '</ul>' + (b.length > 4 ? '<p class="msh-muted">and ' + (b.length - 4) + ' more</p>' : '')
    : '<p class="msh-muted">No bookmarks yet. In the Bible, tap a verse number and choose Bookmark.</p>';
  return tile('bookmarks', 'Bookmarks', html, [['/bookmarks/', 'All bookmarks']]);
}

function progressTile() {
  var n = chapterReadCount();
  var pct = Math.round(n / TOTAL_CHAPTERS * 1000) / 10;
  return tile('progress', 'Reading progress',
    '<div class="msh-bar"><div class="msh-bar__fill" style="width:' + Math.min(100, pct) + '%"></div></div>' +
    '<p>' + plural(n, 'chapter') + ' of ' + TOTAL_CHAPTERS + ' read (' + pct + '%).</p>',
    [['/progress/', 'Chapter by chapter']]);
}

function historyTile() {
  var today = localToday(), d = getStatusAny(today) ? today : shift(today, -1), streak = 0;
  while (streak < 400 && getStatusAny(d)) { streak++; d = shift(d, -1); }
  var week = 0;
  for (var i = 0; i < 7; i++) if (getStatusAny(shift(today, -i))) week++;
  return tile('history', 'History',
    '<p><strong>' + plural(streak, 'day') + '</strong> in a row with a discipline; ' + week + ' of the last 7 days.</p>',
    [['/discipline/?tab=history', 'Calendar and streaks']]);
}
function getStatusAny(date) {
  var s = getStatus(date);
  return Object.keys(s).some(function (k) { return s[k]; });
}

// INTENT: Draw the home into #ms-home. Plans are fetched for the reading tile; any plan day
//   whose chapters were read today is marked first, so the tile and the checks agree.
export function initMyStudyHome() {
  var root = document.getElementById('ms-home');
  if (!root) return;
  var plans = {};
  function draw() {
    root.innerHTML = '<div class="msh-grid">' + readingTile(plans) + disciplinesTile() + memoryTile() + journalTile() +
      bookmarksTile() + progressTile() + historyTile() + '</div>';
    root.querySelectorAll('.msh-check').forEach(function (b) {
      b.addEventListener('click', function () { toggleManual(b.getAttribute('data-k')); });
    });
  }
  draw();
  var st = getState();
  var ids = Object.keys(st).filter(function (id) { return st[id] && st[id].startDate; });
  autoMarkAll(PLANS_ROOT, ids).then(function (res) { plans = res.plans; draw(); }).catch(function () {});
  onUpdate(draw);
  window.addEventListener('storage', function () { draw(); });
}

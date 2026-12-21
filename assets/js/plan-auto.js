/* plan-auto.js — a reading-plan day marks itself done when its chapters were read.
 *
 * Chapters read live in bsw_chapter_read as { bookId: { ch: 'YYYY-MM-DD' } } (the shape the
 * Reading Progress page and store.js use). The reader writes it through setChapterRead, by
 * the Mark button or by itself when the reader reaches the end of a chapter (reader.js).
 * Older copies of the reader wrote flat "bookId.ch": { read, date } entries into the same key;
 * readChapters() folds those into the nested shape once.
 * A plan day whose every chapter was read today, today's day or a missed one, is marked
 * done here, and so the Reading discipline ticks itself (tracker.js).
 */
'use strict';

import { parseRef, loadBooks } from './core.js';
import { getState, dayNum, missedDays, isDayDone, setDayDone, localToday } from './plans-state.js';

export var CHAPTER_READ_KEY = 'bsw_chapter_read';

// The whole map, nested; flat entries from older copies are moved in and saved.
export function readChapters() {
  var data;
  try { data = JSON.parse(localStorage.getItem(CHAPTER_READ_KEY) || '{}') || {}; } catch (e) { data = {}; }
  if (typeof data !== 'object' || Array.isArray(data)) data = {};
  var moved = false;
  Object.keys(data).forEach(function (k) {
    var m = /^(.+)\.(\d+)$/.exec(k), v = data[k];
    if (!m || !v || typeof v !== 'object' || !('read' in v)) return;
    delete data[k]; moved = true;
    if (!v.read) return;
    if (!data[m[1]] || typeof data[m[1]] !== 'object') data[m[1]] = {};
    if (!data[m[1]][m[2]]) data[m[1]][m[2]] = v.date || localToday();
  });
  if (moved) { try { localStorage.setItem(CHAPTER_READ_KEY, JSON.stringify(data)); } catch (e) {} }
  return data;
}

// The date a chapter was read, or '' when it was not.
export function chapterReadDate(bookId, ch) {
  var b = readChapters()[bookId];
  return (b && typeof b === 'object' && b[String(ch)]) || '';
}

// Mark a chapter read today, or unread.
export function setChapterRead(bookId, ch, on) {
  var data = readChapters();
  if (on) {
    if (!data[bookId] || typeof data[bookId] !== 'object') data[bookId] = {};
    data[bookId][String(ch)] = localToday();
  } else if (data[bookId]) {
    delete data[bookId][String(ch)];
    if (!Object.keys(data[bookId]).length) delete data[bookId];
  }
  try { localStorage.setItem(CHAPTER_READ_KEY, JSON.stringify(data)); } catch (e) {}
}

// How many chapters are marked read in all.
export function chapterReadCount() {
  var data = readChapters(), n = 0;
  Object.keys(data).forEach(function (b) { if (data[b] && typeof data[b] === 'object') n += Object.keys(data[b]).length; });
  return n;
}

// The chapters a list of passages covers, as [bookId, ch] pairs; null if one does not parse.
export function chaptersOf(passages) {
  var out = [];
  for (var i = 0; i < (passages || []).length; i++) {
    var p = parseRef(passages[i]);
    if (!p || !p.bookId || !p.ch) return null;
    var last = p.endCh && p.endCh >= p.ch && p.endCh !== p.ch && !p.wholeBook ? p.endCh : p.ch;
    for (var c = p.ch; c <= last; c++) out.push([p.bookId, c]);
  }
  return out.length ? out : null;
}

// Mark done every due day (today's and missed ones) whose chapters were all read today.
// Returns the day numbers it marked. Call after loadBooks().
export function autoMarkPlan(plan, planId) {
  var entry = getState()[planId];
  if (!entry || !entry.startDate || !plan || !plan.days) return [];
  var read = readChapters(), today = localToday(), marked = [];
  var due = missedDays(plan, entry);
  var dn = dayNum(entry, null, plan);
  if (dn >= 1 && dn <= plan.total_days) due.push(dn);
  due.forEach(function (d) {
    if (isDayDone(entry, d)) return;
    var keys = chaptersOf((plan.days[d - 1] || {}).passages);
    if (!keys) return;
    if (keys.every(function (k) { return read[k[0]] && read[k[0]][String(k[1])] === today; })) {
      setDayDone(planId, d, true);
      marked.push(d);
    }
  });
  return marked;
}

// Load books, then check every started plan. Resolves to { marked, plans } where plans
// maps each started plan id to its fetched plan file.
export function autoMarkAll(plansRoot, ids) {
  var st = getState(), plans = {};
  var started = (ids || Object.keys(st)).filter(function (id) { return st[id] && st[id].startDate; });
  if (!started.length) return Promise.resolve({ marked: 0, plans: plans });
  return loadBooks().then(function () {
    return Promise.all(started.map(function (id) {
      return fetch(plansRoot + '/' + id + '.json').then(function (r) { return r.ok ? r.json() : null; })
        .then(function (plan) {
          if (!plan) return 0;
          plans[id] = plan;
          return plan.type !== 'catechism' ? autoMarkPlan(plan, id).length : 0;
        })
        .catch(function () { return 0; });
    }));
  }).then(function (n) { return { marked: n.reduce(function (a, b) { return a + b; }, 0), plans: plans }; });
}

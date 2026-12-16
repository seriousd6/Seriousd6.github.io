/* library-home.js — the Library's opening page: one search over subjects, titles and authors,
   and the folded list of every work.

   INTENT: a newcomer picks a subject or types a word; the four columns (lib-browser.js) stay for
   people who want them, folded under "Browse all works". The list opens by itself when the
   address asks for it (?doc, ?q, ?author, a filter, or #browse), so old links still work.
   CHANGE? Subjects and their search words come from data/library/paths.json, through each card's
   data-words. VERIFY: /library/ → type "prayer" (the subject comes first), "bunyan" (his works),
   then "See all" (the list opens with the same search). */
import { _resolve, escHtml, LIB_INDEX_URL } from './core.js';

var MAX = 8;

// Lower case, no accents, no punctuation: "Bernard's" finds "bernards".
function norm(s) {
  return String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/['’]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
}

// How well `q` (already normalised) fits a work: 0 = not at all. Every word must be found.
export function scoreWork(e, q) {
  var t = ' ' + norm(e.title) + ' ', a = ' ' + norm(e.author) + ' ', d = ' ' + norm(e.desc) + ' ';
  var s = 0, words = q.split(' ');
  for (var i = 0; i < words.length; i++) {
    var w = ' ' + words[i];
    if (a.indexOf(w) >= 0) s += 6;
    else if (t.indexOf(w) >= 0) s += 5;
    else if (words[i].length > 2 && d.indexOf(w) >= 0) s += 1;
    else return 0;
  }
  if (t.indexOf(' ' + q + ' ') === 0) s += 4;
  if (e.textType === 'overview') s -= 1.5;      // the work itself before our summary of it
  if (e.textType === 'modern-spelling') s += .5;
  return s;
}

export function initLibraryHome() {
  var input = document.getElementById('lh-q'), found = document.getElementById('lh-found');
  var browse = document.getElementById('browse'), p = new URLSearchParams(location.search);
  if (browse && (location.hash === '#browse' || ['doc', 'q', 'author', 'tradition', 'era', 'type', 'sort'].some(function (k) { return p.get(k); }))) {
    browse.open = true;
    if (p.get('doc') || location.hash === '#browse') requestAnimationFrame(function () { browse.scrollIntoView(); });
  }
  if (!input || !found) return;

  var works = null, loading = null;
  function load() {
    return loading || (loading = fetch(LIB_INDEX_URL).then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
      .then(function (d) { works = d; }).catch(function () { loading = null; }));
  }
  var cards = Array.prototype.map.call(document.querySelectorAll('.lh-subject'), function (a) {
    return { href: a.getAttribute('href'), title: a.dataset.title, intro: a.dataset.intro, words: ' ' + norm(a.dataset.title + ' ' + a.dataset.words) + ' ' };
  });

  function row(href, title, meta) {
    return '<li><a href="' + escHtml(href) + '"><span class="lh-found__t">' + escHtml(title) + '</span><span class="lh-found__m">' + escHtml(meta) + '</span></a></li>';
  }
  function show() {
    var raw = input.value.trim(), q = norm(raw);
    if (q.length < 2) { found.innerHTML = ''; return; }
    var subs = cards.filter(function (c) { return q.split(' ').every(function (w) { return c.words.indexOf(' ' + w) >= 0; }); });
    var hits = (works || []).map(function (e) { return { e: e, s: scoreWork(e, q) }; }).filter(function (h) { return h.s > 0; })
      .sort(function (a, b) { return b.s - a.s || (a.e.year || 0) - (b.e.year || 0); });
    var html = subs.slice(0, 3).map(function (c) { return row(c.href, c.title, 'Reading path: ' + c.intro); }).join('') +
      hits.slice(0, MAX).map(function (h) {
        var e = h.e;
        return row(_resolve('../../library/read/' + e.id + '/'), e.title, [e.author, e.year < 0 ? 'c. ' + -e.year + ' BC' : e.year, e.textType === 'overview' ? 'summary' : e.readingLevel].filter(Boolean).join(' · '));
      }).join('');
    if (html) {
      found.innerHTML = '<p class="sr-only" role="status">' + (subs.length + hits.length) + ' found</p><ul>' + html + '</ul>' +
        (hits.length > MAX ? '<a class="lh-found__all" href="' + escHtml(_resolve('../../library/') + '?q=' + encodeURIComponent(raw) + '#browse') + '">See all ' + hits.length + ' works</a>' : '');
    } else if (works) {
      found.innerHTML = '<p role="status">Nothing found for “' + escHtml(raw) + '”. Try one word, such as a name or a subject.</p>';
    }
  }
  input.addEventListener('focus', load);
  input.addEventListener('input', function () { show(); if (!works) load().then(show); });
  input.form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var first = found.querySelector('a'); if (first) location.href = first.href;
  });
  if (input.value) load().then(show);           // the browser put the last search back
}

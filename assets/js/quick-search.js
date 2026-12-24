/* quick-search.js — the search window every page opens (docs/plans/search-site-wide.md, step 4).
 *
 * core-boot.js loads this file only when the reader asks for it: the sidebar's search box, the search button in the
 * phone's top bar, Ctrl+K or "/". Results come from site-search.js as the reader types: answers, Biblepedia, the
 * Library, studies, history, places, lessons and the site's pages. A Bible reference opens the passage. The last row
 * always goes to the Search page, which also searches the verses and the commentary.
 *
 * On a page of one section (Biblepedia, the Library …) the window searches that section first; "Whole site" widens it.
 * The choice holds while the window is open; the next page starts in its own section again.
 */
'use strict';

import { escHtml, parseRef, loadBooks, bookOrder } from './core.js';
import { createSearch, decodeVerseId, phraseScore } from './search-index.js';
import { createSiteSearch, SCOPES, scopeOf } from './site-search.js';

var SHOW = 8;
var site = createSiteSearch(function (p) {
  return fetch('/assets/' + p).then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); });
});
// A quoted verse leads ("love is patient" → 1 Corinthians 13:4), and Enter opens it (UX review mockup A, GOV.UK
// "best bets"). The verses come from the Search page's own index (search-index.js findAnswers); a verse leads only when
// it holds the typed words as a phrase. Only for two words or more, and only when the window searches the whole site.
var verses = createSearch(function (p) {
  return fetch('/assets/' + p).then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); });
});
function wantsVerse(q) { return !parseRef(q) && q.split(/\s+/).filter(Boolean).length >= 2; }
function bestVerse(q) {
  return loadBooks().then(function (books) {
    var names = new Set(books.map(function (b) { return b.name.toLowerCase(); }));
    var parse = function (ref) {
      var p = parseRef(ref); if (!p || !p.bookId) return null;
      return { b: bookOrder[p.bookId], ch: p.ch, v: p.wholeChapter ? 1 : p.v, v2: p.wholeChapter || p.endCh !== p.ch ? 0 : p.endV };
    };
    return verses.findAnswers(q, { allowed: null, parse: parse, books: names }).then(function (res) {
      if (!res || !res.verses.length) return null;
      var top = res.verses.slice(0, 6).map(function (m) { var d = decodeVerseId(m.id); return { d: d, b: books[d.bookIdx] }; }).filter(function (t) { return t.b; });
      return Promise.all(top.map(function (t) {
        return fetch('/assets/search-index/text/' + t.b.id + '/' + t.d.ch + '.json').then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
      })).then(function (chs) {
        for (var i = 0; i < top.length; i++) {
          var text = chs[i] && chs[i][String(top[i].d.v)];
          if (text && phraseScore(text, res.query, res.words) === 1)
            return { ref: top[i].b.name + ' ' + top[i].d.ch + ':' + top[i].d.v, text: text, more: res.verses.length - 1 };
        }
        return null;
      });
    });
  }).catch(function () { return null; });
}

var el = null, input = null, list = null, scopeRow = null, rows = [], active = 0, gen = 0, timer = 0, back = null;
var here = null, wide = false;

function build() {
  el = document.createElement('div');
  el.className = 'qs';
  el.hidden = true;
  el.innerHTML =
    '<div class="qs__box" role="dialog" aria-modal="true" aria-label="Search the site">' +
      '<div class="qs__top">' +
        '<svg class="qs__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="6"/><path d="M20 20l-4.5-4.5"/></svg>' +
        '<input class="qs__input" type="search" role="combobox" aria-expanded="true" aria-controls="qs-list" aria-autocomplete="list" autocomplete="off" spellcheck="false" enterkeyhint="go">' +
        '<button class="qs__close" type="button" aria-label="Close search">Esc</button>' +
      '</div>' +
      '<div class="qs__scope" role="group" aria-label="Where to search" hidden>' +
        '<button type="button" class="qs__chip" data-wide="0"></button>' +
        '<button type="button" class="qs__chip" data-wide="1">Whole site</button>' +
      '</div>' +
      '<ul class="qs__list" id="qs-list" role="listbox" aria-label="Results"></ul>' +
      '<p class="qs__keys" aria-hidden="true"><kbd>↑</kbd><kbd>↓</kbd> move · <kbd>Enter</kbd> open · <kbd>Esc</kbd> close</p>' +
    '</div>';
  document.body.appendChild(el);
  input = el.querySelector('.qs__input');
  list = el.querySelector('.qs__list');
  scopeRow = el.querySelector('.qs__scope');
  el.addEventListener('mousedown', function (e) { if (e.target === el) close(); });
  el.querySelector('.qs__close').addEventListener('click', close);
  scopeRow.addEventListener('click', function (e) {
    var b = e.target.closest('[data-wide]'); if (!b) return;
    wide = b.getAttribute('data-wide') === '1'; paintScope(); run(); input.focus();
  });
  input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(run, 70); });
  input.addEventListener('keydown', onKey);
  list.addEventListener('mousemove', function (e) {
    var li = e.target.closest('[data-i]'); if (li && +li.getAttribute('data-i') !== active) mark(+li.getAttribute('data-i'));
  });
}

function paintScope() {
  scopeRow.hidden = !here;
  if (!here) return;
  var chips = scopeRow.querySelectorAll('.qs__chip');
  chips[0].textContent = 'In ' + SCOPES[here].name;
  chips.forEach(function (c) { var on = (c.getAttribute('data-wide') === '1') === wide; c.classList.toggle('qs__chip--on', on); c.setAttribute('aria-pressed', String(on)); });
  input.placeholder = wide ? 'Search the whole site' : 'Search ' + SCOPES[here].name;
}

function onKey(e) {
  if (e.key === 'Escape') { e.preventDefault(); close(); return; }
  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
    e.preventDefault();
    if (rows.length) mark((active + (e.key === 'ArrowDown' ? 1 : rows.length - 1)) % rows.length);
    return;
  }
  if (e.key === 'Enter') {
    e.preventDefault();
    clearTimeout(timer);
    var q = input.value.trim();
    // Enter before the results caught up with the typing goes to the Search page with what was typed.
    if (!rows.length || list.getAttribute('data-q') !== q) { if (q) go(searchHref(q, false), e); return; }
    go(rows[active].href, e);
  }
}

function go(href, e) {
  if (e && (e.ctrlKey || e.metaKey)) { window.open(href, '_blank'); return; }
  location.href = href;
}

function mark(i) {
  active = i;
  list.querySelectorAll('[data-i]').forEach(function (li) {
    var on = +li.getAttribute('data-i') === i; li.classList.toggle('qs__row--on', on); li.setAttribute('aria-selected', String(on));
    if (on) li.scrollIntoView({ block: 'nearest' });
  });
  input.setAttribute('aria-activedescendant', 'qs-o-' + i);
}

function searchHref(q, scoped) {
  return '/search/?q=' + encodeURIComponent(q) + (scoped && here ? '&in=' + here : '');
}

function recent() {
  try { return JSON.parse(localStorage.getItem('bsw_search_history') || '[]').slice(0, 5); } catch (e) { return []; }
}

// verse: the verse that leads, if any; pending: the verses are still being looked for, so Enter goes to the Search
// page (which puts the same verse first) rather than to a result that is about to move down.
function paint(q, found, verse, pending) {
  rows = [];
  var ref = q && parseRef(q);
  if (ref) rows.push({ kind: 'Bible', title: 'Read ' + ref.display, href: '/read/?ref=' + encodeURIComponent(ref.display) });
  if (verse) {
    rows.push({ kind: 'Verse', title: verse.ref, text: '“' + verse.text + '”', href: '/read/?ref=' + encodeURIComponent(verse.ref), best: true });
    if (verse.more > 0) rows.push({ kind: 'Verses', title: verse.more + ' more verse' + (verse.more === 1 ? '' : 's') + ' with these words', href: searchHref(q, false) });
  }
  (found || []).slice(0, SHOW).forEach(function (r) { rows.push({ id: r.id, kind: r.kind, title: r.title, work: r.work, href: r.url }); });
  if (q) {
    if (here && !wide) rows.push({ kind: 'More', title: 'All results in ' + SCOPES[here].name + ' for “' + q + '”', href: searchHref(q, true) });
    rows.push({ kind: 'Search', title: 'Search the Bible and the whole site for “' + q + '”', href: searchHref(q, false) });
  } else {
    recent().forEach(function (h) { rows.push({ kind: 'Recent', title: h, href: searchHref(h, false) }); });
  }
  list.setAttribute('data-q', pending ? '' : q);
  list.innerHTML = (q && found && !found.length ? '<li class="qs__none" role="presentation">Nothing in ' + (here && !wide ? SCOPES[here].name : 'the site’s pages') + ' has those words.</li>' : '') +
    (!q ? '<li class="qs__none" role="presentation">Type a question, a name, a word or a verse.</li>' : '') +
    rows.map(function (r, i) {
      return '<li role="option" id="qs-o-' + i + '" data-i="' + i + '" class="qs__row' + (r.best ? ' qs__row--best' : r.id == null && !r.text ? ' qs__row--go' : '') + '">' +
        '<a href="' + escHtml(r.href) + '" tabindex="-1">' +
          '<span class="qs__kind">' + escHtml(r.kind) + '</span>' +
          '<span class="qs__main"><span class="qs__title">' + escHtml(r.title) + '</span>' +
          (r.work ? '<span class="qs__work">' + escHtml(r.work) + '</span>' : '') +
          (r.id != null ? '<span class="qs__desc" data-desc="' + r.id + '"></span>' : r.text ? '<span class="qs__desc">' + escHtml(r.text) + '</span>' : '') +
          (r.best ? '<span class="qs__enter">Enter opens it in the reader</span>' : '') +
        '</span></a></li>';
    }).join('');
  mark(0);
  var ids = rows.filter(function (r) { return r.id != null; }).map(function (r) { return r.id; });
  if (ids.length) {
    var g = gen;
    site.describe(ids).then(function (d) {
      if (g !== gen) return;
      list.querySelectorAll('[data-desc]').forEach(function (s) { s.textContent = d[s.getAttribute('data-desc')] || ''; });
    }).catch(function () {});
  }
}

function run() {
  var q = input.value.trim(), g = ++gen;
  if (q.length < 2) { paint(q, null); return; }
  var kinds = here && !wide ? SCOPES[here].kinds : null;
  var vp = !kinds && wantsVerse(q) ? bestVerse(q) : null;
  site.search(q, { kinds: kinds, typing: true }).catch(function () { return []; }).then(function (found) {
    if (g !== gen) return;
    found = found || [];
    if (!vp) { paint(q, found); return; }
    // The pages show at once; the verse, when found, comes first a moment later (the rows were drawn as pending).
    var settled = false;
    vp.then(function (v) { settled = true; if (g === gen) paint(q, found, v); });
    Promise.resolve().then(function () { if (!settled && g === gen) paint(q, found, null, true); });
  });
}

function close() {
  if (!el || el.hidden) return;
  el.hidden = true;
  document.documentElement.classList.remove('qs-open');
  gen++;
  if (back && back.focus) try { back.focus({ preventScroll: true }); } catch (e) {}
}

// Opens the window, with `q` already typed if given.
export function openQuickSearch(q) {
  if (!el) build();
  if (!el.hidden) { input.focus(); return; }
  back = document.activeElement;
  here = scopeOf(location.pathname); wide = false;
  site.warm(here ? SCOPES[here].kinds : null);   // the index arrives while the reader types
  paintScope();
  el.hidden = false;
  document.documentElement.classList.add('qs-open');
  input.value = q || '';
  input.focus();
  if (q) input.setSelectionRange(q.length, q.length);
  run();
}

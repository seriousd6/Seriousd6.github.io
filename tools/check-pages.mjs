#!/usr/bin/env node
/**
 * Page check — opens key pages of the built site in a real browser and fails on faults that the
 * data and HTML checks cannot see: a map with no background, an empty word page, black words in red.
 *
 * Run after `npm run build`:   node tools/check-pages.mjs
 * Just serve the built site:   node tools/check-pages.mjs --serve [port]
 * Measure the search:          node tools/check-pages.mjs --search [--all]   (tools/search-questions.json)
 * Only the notes check:        node tools/check-pages.mjs --notes
 * Only the study path and Desk: node tools/check-pages.mjs --study
 * Only some pages:             node tools/check-pages.mjs --only 'Opened'   (the checks whose name matches)
 * The browser is Chrome or Edge from its usual place, or the program named in CHROME_PATH.
 *
 * CHANGE? Each entry in CHECKS is one page: `ready` is polled until true, then `test` must return an
 *   empty list of complaints. `open`, if given, runs first: it opens a menu, dialog or panel to be measured. `phone: true` opens the page at phone size. Both run inside the page. Keep them about what a reader would notice.
 * VERIFY: block data/maps/base/base.json (rename it) and the map checks fail by name.
 */
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { tidyOnExit } from './tidy-on-exit.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIST = path.join(ROOT, 'dist');
const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json',
  svg: 'image/svg+xml', webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', woff2: 'font/woff2', webmanifest: 'application/manifest+json', xml: 'application/xml', txt: 'text/plain' };

if (!fs.existsSync(DIST)) { console.error('dist/ not found — run `npm run build` first.'); process.exit(1); }

// dist/ holds the pages; data/ is deployed beside it and is read straight from the repository here.
let offline = false;   // checkOffline() sets it: the server then drops every request, as a lost connection does
const server = http.createServer((req, res) => {
  if (offline) { req.socket.destroy(); return; }
  let p; try { p = path.posix.normalize(decodeURIComponent(new URL(req.url, 'http://x').pathname)); } catch { res.writeHead(400).end(); return; }
  if (p.includes('..')) { res.writeHead(400).end(); return; }
  for (const base of [DIST, ROOT]) {
    if (base === ROOT && !p.startsWith('/data/')) continue;
    let f = path.join(base, p);
    if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
    if (fs.existsSync(f)) {
      res.writeHead(200, { 'content-type': TYPES[path.extname(f).slice(1)] || 'application/octet-stream', 'cache-control': 'no-store' });
      fs.createReadStream(f).pipe(res); return;
    }
  }
  res.writeHead(404, { 'content-type': TYPES.html }).end(p.endsWith('.json') ? '' : fs.readFileSync(path.join(DIST, '404.html')));   // as GitHub Pages does
});
const serveOnly = process.argv.includes('--serve');
await new Promise((r) => server.listen(serveOnly ? Number(process.argv[process.argv.indexOf('--serve') + 1]) || 4400 : 0, '127.0.0.1', r));
const SITE = `http://127.0.0.1:${server.address().port}`;
if (serveOnly) { console.log(SITE); await new Promise(() => {}); }

/* ── What is checked ───────────────────────────────────────── */
// A map is right when its picture has loaded and its coastline canvas has ink on it.
const MAP_READY = `(() => { const i = document.querySelector('.kbs-base-map .leaflet-kbsPaper-pane img'); return !!(i && i.complete && i.naturalWidth); })()`;
const MAP_TEST = `(() => { const bad = [];
  if ([...document.querySelectorAll('.leaflet-container')].some(m => !m.classList.contains('kbs-base-map'))) bad.push('a map without our background');
  if (!document.querySelector('.kbs-base-map .leaflet-control-attribution')?.textContent.includes('Natural Earth')) bad.push('map credit missing');
  return bad; })()`;

// Types into the search window and waits until its results are for what was typed.
const QS_TYPE = `const type = async (q) => { const i = document.querySelector('.qs__input'); i.value = q; i.dispatchEvent(new Event('input'));
        for (let n = 0; n < 60; n++) { await new Promise(r => setTimeout(r, 100)); if (document.querySelector('.qs__list').dataset.q === q) return true; } return false; };`;
const SEARCH_LEAST = 94;   // raise it when the search improves; never lower it to let a change through
const CHECKS = [
  { name: 'Search, a question', url: '/search/?q=should+christians+keep+the+sabbath', ready: `document.querySelectorAll('[data-explore-section="notes"] .omni-note').length > 0`,
    test: `(() => { const bad = [], open = [...document.querySelectorAll('[data-explore-section]')].filter(s => !s.hidden);
      if (!document.querySelector('.search-lead a[href="/biblepedia/sabbath/#verses"]')) bad.push('the Sabbath topic does not lead to its verses in Biblepedia');
      if (open.some(s => !+s.dataset.n)) bad.push('a group that found nothing is shown');
      if (document.getElementById('bsw-search-input').clientWidth < 400) bad.push('the search box is too narrow for a question');
      return bad; })()` },
  { name: 'Search, a Greek word', url: '/search/?q=agape', ready: `!!document.querySelector('.bsw-search-result')`,
    test: `[...(document.querySelector('.search-lead a[href="/ol/word/?s=G26"]') ? [] : ['agape does not lead with the Greek word']), ...(/Exodus/.test(document.getElementById('bsw-search-output').textContent) ? ['agape was corrected to agate'] : [])]` },
  { name: 'Search, a modern question', url: '/search/?q=can+women+be+pastors', ready: `!!document.querySelector('.search-lead')`,
    test: `document.querySelector('.search-lead a[href="/biblepedia/q/women-pastors/"]') ? [] : ['the written answer does not lead']` },
  { name: 'Search, a question after another tab was used', url: '/search/?q=what+happens+when+we+die',
    ready: `(() => { if (localStorage.getItem('bsw_explore_tab') !== 'topics') { localStorage.setItem('bsw_explore_tab', 'topics'); location.reload(); return false; }
      return !!document.querySelector('.bsw-search-result, .search-lead'); })()`,
    test: `(() => { const bad = [], on = document.querySelector('[data-search-tab][aria-selected="true"]');
      if (!on || on.dataset.searchTab !== 'verse') bad.push('a question in the address opened the ' + (on ? on.dataset.searchTab : 'no') + ' tab');
      if (document.getElementById('bsw-search-input').value !== 'what happens when we die') bad.push('the question is not in the search box');
      localStorage.removeItem('bsw_explore_tab'); return bad; })()` },
  // The search window (quick-search.js): every page opens it; results show as the reader types.
  { name: 'Search window, "/" on any page', url: '/about/', ready: `!!window.BibleUI && !!document.querySelector('.sb-search__input')`,
    open: `document.body.dispatchEvent(new KeyboardEvent('keydown', { key: '/', bubbles: true }))`,
    test: `(async () => { const bad = [], qs = document.querySelector('.qs');
      if (!qs || qs.hidden) return ['"/" does not open the search window'];
      if (!document.activeElement.classList.contains('qs__input')) bad.push('the window does not take the typing');
      ${QS_TYPE}
      if (!await type('augustine')) return [...bad, 'no results for "augustine" in 6 seconds'];
      const rows = [...document.querySelectorAll('.qs__row')], first = rows[0];
      if (!first || first.querySelector('.qs__kind').textContent !== 'Biblepedia' || !/Augustine/.test(first.textContent)) bad.push('"augustine" does not lead with the Biblepedia article: ' + (first ? first.innerText.replace(/\\s+/g, ' ').slice(0, 80) : 'no rows'));
      if (!rows.length || !/\\/search\\/\\?q=augustine$/.test(rows[rows.length - 1].querySelector('a').getAttribute('href'))) bad.push('the last row does not go to the Search page');
      if (!await type('nicene cr')) bad.push('no results while typing "nicene cr"');
      else if (!/Nicene Creed/.test(document.querySelector('.qs__row').textContent)) bad.push('typing "nicene cr" does not show the Nicene Creed first');
      if (!await type('john 3:16') || !/^\\/read\\/\\?ref=John/.test(document.querySelector('.qs__row a').getAttribute('href'))) bad.push('a verse reference does not offer the passage first');
      document.querySelector('.qs__input').dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
      if (!qs.hidden) bad.push('Esc does not close the window');
      return bad; })()` },
  { name: 'Search window keeps to Biblepedia, then the whole site', url: '/biblepedia/paul/', ready: `!!document.querySelector('.bp-article__title') && !!window.BibleUI`,
    open: `document.querySelector('.sb-search__input').click()`,
    test: `(async () => { const bad = [], kinds = () => [...document.querySelectorAll('.qs__row:not(.qs__row--go) .qs__kind')].map(k => k.textContent);
      const qs = document.querySelector('.qs'); if (!qs || qs.hidden) return ['the sidebar search box does not open the search window'];
      const on = document.querySelector('.qs__chip--on'); if (!on || on.textContent !== 'In Biblepedia') bad.push('the window does not start in Biblepedia: ' + (on && on.textContent));
      ${QS_TYPE}
      if (!await type('baptism')) return [...bad, 'no results for "baptism"'];
      const bp = (k) => k === 'Biblepedia' || k === 'Question';   // Questions are Biblepedia pages (plan Step 14)
      const k1 = kinds(); if (!k1.length || !k1.every(bp)) bad.push('in Biblepedia the window shows ' + k1.join(', '));
      if (!/[?&]in=biblepedia/.test([...document.querySelectorAll('.qs__row--go a')].map(a => a.getAttribute('href')).join(' '))) bad.push('no row for all results in Biblepedia');
      document.querySelector('.qs__chip[data-wide="1"]').click();
      for (let n = 0; n < 60 && kinds().every(bp); n++) await new Promise(r => setTimeout(r, 100));
      if (kinds().every(bp)) bad.push('"Whole site" still shows Biblepedia only: ' + kinds().join(', '));
      return bad; })()` },
  { name: 'Search window in Biblepedia reads only Biblepedia\'s part of the index', url: '/biblepedia/paul/', ready: `!!document.querySelector('.bp-article__title') && !!window.BibleUI`,
    open: `performance.clearResourceTimings(); document.querySelector('.sb-search__input').click()`,
    test: `(async () => { const bad = [];
      ${QS_TYPE}
      if (!await type('covenant')) return ['no results for "covenant"'];
      for (let n = 0; n < 40 && !document.querySelector('.qs__row .qs__desc:not(:empty)'); n++) await new Promise(r => setTimeout(r, 100));
      const got = performance.getEntriesByType('resource').map(e => e.name).filter(u => /search-index\\/site\\//.test(u)).map(u => u.split('/site/')[1].replace(/[?].*$/, ''));
      if (!got.includes('head.json') || !got.includes('d/b.json')) bad.push('the window did not read head.json and d/b.json: ' + got.join(' '));
      const other = got.filter(f => /^d\\//.test(f) && !/^d\\/[ab][.]json$/.test(f)); if (other.length) bad.push('a Biblepedia search read other kinds: ' + other.join(' '));
      if (got.some(f => /^(docs|desc\\/)/.test(f))) bad.push('the old whole-site files were read: ' + got.join(' '));
      return bad; })()` },
  { name: 'Search window on a phone', phone: true, url: '/today/', ready: `!!window.BibleUI && !!document.querySelector('.mobile-topbar__search')`,
    open: `document.querySelector('.mobile-topbar__search').click()`,
    test: `(async () => { const bad = [], box = document.querySelector('.qs__box');
      if (!box || document.querySelector('.qs').hidden) return ['the top bar search button does not open the search window'];
      if (box.getBoundingClientRect().width < 380) bad.push('the window is narrower than the phone');
      ${QS_TYPE}
      if (!await type('trinity')) return [...bad, 'no results for "trinity"'];
      const a = document.querySelector('.qs__row a'), r = a.getBoundingClientRect(); if (r.height < 40) bad.push('a result is too small to tap: ' + Math.round(r.height) + 'px');
      return bad; })()` },
  { name: 'Search, the rest of the site under the verses', url: '/search/?q=augustine', ready: `+(document.querySelector('[data-explore-section="site"]')?.dataset.n || 0) > 0 && !!document.querySelector('.omni-site__desc:not(:empty)')`,
    test: `(() => { const bad = [], g = document.querySelector('[data-explore-section="site"]'), first = g.querySelector('.omni-site');
      if (g.hidden) bad.push('the On the site group is hidden');
      if (!first || !/^\\/biblepedia\\//.test(first.getAttribute('href'))) bad.push('the Biblepedia article does not lead the group: ' + (first && first.getAttribute('href')));
      const lib = [...g.querySelectorAll('.omni-site-kind')].find(b => /^Library/.test(b.textContent));
      if (!lib) bad.push('no Library chip'); else { lib.click(); const ks = [...g.querySelectorAll('.omni-site__kind')].map(k => k.textContent); if (!ks.length || ks.some(k => !/^Library/.test(k))) bad.push('the Library chip shows ' + ks.join(', ')); }
      return bad; })()` },
  { name: 'Search, one section only (?in=)', url: '/search/?q=grace&in=biblepedia', ready: `!!document.querySelector('.search-scope') && !!document.querySelector('.omni-site')`,
    test: `(async () => { const bad = [], ks = [...document.querySelectorAll('.omni-site__kind')].map(k => k.textContent);
      if (ks.some(k => k !== 'Biblepedia' && k !== 'Question')) bad.push('?in=biblepedia shows ' + [...new Set(ks)].join(', '));
      if (document.querySelector('.bsw-search-result')) bad.push('verses show in a Biblepedia search');
      document.querySelector('.search-scope__wide').click();
      for (let n = 0; n < 80 && !document.querySelector('.bsw-search-result'); n++) await new Promise(r => setTimeout(r, 100));
      if (!document.querySelector('.bsw-search-result')) bad.push('the whole-site button does not search the verses');
      if (/[?&]in=/.test(location.search)) bad.push('the address still keeps to Biblepedia');
      return bad; })()` },
  { name: 'Site menu: Learn the languages opens on a click', url: '/about/', ready: `!!document.querySelector('#site-sidebar .sb-group-btn[aria-expanded]')`,
    open: `document.querySelector('#site-sidebar .sb-group > .sb-group-btn').click()`,
    test: `(() => { const g = document.querySelector('#site-sidebar .sb-group'), bad = [];
      if (g.querySelector('.sb-group-btn').getAttribute('aria-expanded') !== 'true') bad.push('the button does not open');
      const kids = [...g.querySelectorAll('.sb-child')].filter(a => a.offsetHeight > 0).map(a => a.getAttribute('href'));
      if (kids.join(' ') !== '/learn/greek/ /learn/hebrew/ /learn/aramaic/') bad.push('Greek, Hebrew and Aramaic are not shown: ' + kids.join(' '));
      if (document.querySelector('#site-sidebar a[href="/biblepedia/q/"]')) bad.push('Questions is back in the menu');
      return bad; })()` },
  { name: 'Site menu: a Learn page opens its group', url: '/learn/hebrew/', ready: `!!document.querySelector('#site-sidebar .sb-child[aria-current]')`,
    test: `(() => { const g = document.querySelector('#site-sidebar .sb-group');
      return g.querySelector('.sb-group-items').hidden || g.querySelector('.sb-child[aria-current]').getAttribute('href') !== '/learn/hebrew/' ? ['the Learn group is closed or marks the wrong page'] : []; })()` },
  { name: 'A Question: the crisis line and the subject', url: '/biblepedia/q/suicide/', ready: `document.readyState === 'complete'`,
    test: `[...(/988/.test(document.querySelector('main').textContent) ? [] : ['the crisis line is missing']), ...(document.querySelector('main a[href^="/biblepedia/"]') ? [] : ['no link to Biblepedia'])]` },
  { name: 'Answers: topics by need; names once in the Bible left to Biblepedia', url: '/answers/', ready: `!!document.getElementById('by-need')`,
    test: `(() => { const bad = [], g = document.querySelectorAll('.ansx-need section');
      if (g.length !== 8 || [...g].some((x) => x.querySelectorAll('a').length < 4)) bad.push('the eight groups by need are not all there');
      if (!document.querySelector('.ansx-need a[href="/biblepedia/q/prayer/"]')) bad.push('Prayer is not under a need, as a Question');
      if (!document.querySelector('.ansx-list a[href="/biblepedia/q/trinity/"]')) bad.push('the A to Z does not send Trinity to its Question');
      if (document.querySelector('.ansx-list a[href="/answers/abdi/"]')) bad.push('Abdi, named once, is still in the A to Z');
      if (!document.querySelector('.ansx-list a[href="/biblepedia/zabdi/#verses"]')) bad.push('the A to Z lost a name with more verses, or does not send it to its article');
      if (!document.querySelector('.ansx-list a[href="/answers/actions-at-law/"]')) bad.push('a topic with no article lost its own page');
      return bad; })()` },
  { name: 'An old topic address arrives at its verses in Biblepedia', url: '/answers/abdi/', ready: `location.pathname === '/biblepedia/abdi/' && !!document.querySelector('#verses .bp-q-verse')`,
    test: `[...(location.hash === '#verses' ? [] : ['the address lost #verses']), ...(/2 Chronicles 29:12/.test(document.getElementById('verses').textContent) ? [] : ['the verse is missing'])]` },
  { name: 'An old topic address shows its verses at the top', url: '/answers/sabbath/', ready: `location.pathname === '/biblepedia/sabbath/' && !!document.querySelector('#verses .bp-q-verse')`,
    test: `(async () => { await new Promise(r => setTimeout(r, 2500)); const t = document.getElementById('verses').getBoundingClientRect().top;
      return t >= 0 && t < 160 ? [] : ['the Verses heading is ' + Math.round(t) + ' px from the top, not at the top']; })()` },
  { name: 'An article holds its topic\'s verses', url: '/biblepedia/sabbath/', ready: `!!document.querySelector('#verses .bp-q-verse')`,
    test: `(() => { const bad = [], v = document.getElementById('verses');
      if (v.querySelectorAll('.bp-q-verse').length < 4) bad.push('fewer than four key verses');
      if (!/What the Bible says about/i.test(v.textContent)) bad.push('the section has no heading');
      if (!v.querySelector('details')) bad.push('no list of every reference');
      if (v.compareDocumentPosition(document.querySelector('.bp-synthesis')) & Node.DOCUMENT_POSITION_FOLLOWING) bad.push('the verses come before the article');
      return bad; })()` },
  { name: 'A long Biblepedia article', url: '/biblepedia/atonement/', ready: `document.querySelectorAll('.bp-synthesis :is(h2,h3)').length > 3`,
    test: `[...([...document.querySelectorAll('.bp-synthesis :is(h2,h3)')].some((h) => h.textContent.length > 70) ? ['a heading has swallowed its paragraph'] : []), ...(document.querySelectorAll('.bp-synthesis li').length > 3 ? [] : ['the list is missing'])]` },
  { name: 'Biblepedia points to the answer', url: '/biblepedia/marriage/', ready: `!!document.querySelector('#bp-asked-body a')`,
    test: `document.querySelector('#bp-asked-body a[href$="/biblepedia/q/divorce/"]') ? [] : ['Marriage does not point to the answer']` },
  // Plan Step 14: the written answers are Questions, a Biblepedia article type.
  { name: 'A Question page', url: '/biblepedia/q/trinity/', ready: `document.readyState === 'complete' && !!document.querySelector('h1') && !!window.BibleUI`,
    test: `(() => { const bad = [];
      if (document.querySelector('h1')?.textContent.trim() !== 'What is the Trinity?') bad.push('the question is not the heading');
      if (!document.querySelector('.bp-article__badges .bp-cat-badge--question')) bad.push('no Question label');
      if (!/\\/biblepedia\\/q\\/#g-god$/.test(document.querySelectorAll('.bp-breadcrumb a')[2]?.getAttribute('href') || '')) bad.push('the breadcrumb does not name the group');
      if (!document.querySelector('.bp-q-subject a[href="/biblepedia/trinity/"]')) bad.push('the subject is not the Trinity article');
      if (document.querySelector('main a[href^="/answers/"]')) bad.push('a link still goes to an old /answers/ address');
      const a = document.querySelector('.bp-q-text a[href="/biblepedia/q/jesus-is-god/"]');
      if (!a) bad.push('the link to "Is Jesus God?" is not a Question link'); else { a.focus(); if (!/Question/.test(document.getElementById('bp-peek')?.textContent || '')) bad.push('no preview when a link has the focus'); a.blur(); }
      return bad; })()` },
  { name: 'A Question draws its diagram', url: '/biblepedia/q/jesus-resurrection/', ready: `!!document.querySelector('.bp-q-diagrams .bp-diagram')`, test: '[]' },
  { name: 'An old answer address arrives at its Question', url: '/answers/trinity/', ready: `location.pathname === '/biblepedia/q/trinity/'`, test: '[]' },
  { name: 'An old hub address arrives at its new page', url: '/answers/reasons-for-faith/', ready: `location.pathname === '/biblepedia/q/reasons-for-faith/' && !!document.querySelector('h1')`,
    test: `document.querySelector('main a[href^="/answers/"]') ? ['the hub still links to /answers/'] : []` },
  { name: 'Questions: every group', url: '/biblepedia/q/', ready: `!!document.querySelector('h1')`,
    test: `(() => { const bad = [], n = document.querySelectorAll('.bp-qx h2[id^="g-"]').length, q = document.querySelectorAll('.bp-qx li a[href^="/biblepedia/q/"]').length;
      if (n < 18) bad.push('only ' + n + ' groups'); if (q < 179) bad.push('only ' + q + ' questions');
      return bad; })()` },
  { name: 'Biblepedia home: the Questions tile', url: '/biblepedia/', ready: `!!document.querySelector('.bp-category-tile')`,
    test: `/\\/biblepedia\\/q\\/$/.test(document.querySelector('.bp-category-tile')?.href || '') ? [] : ['Questions is not the first tile']` },
  // Biblepedia without its whole index (index.json, 460 KB compressed) or link graph (links.json): the home, a list, the
  // search box and a move to another article inside the page use bp-tag.json, assets/bp-brief/, the site index and
  // /biblepedia/<id>/data.json (biblepedia.js _bpTagIdx, _bpBriefs, _bpContentMatches, _bpPageFetch).
  { name: 'Biblepedia home and search without the whole index', url: '/biblepedia/', ready: `!!document.querySelector('.bp-featured__excerpt') && !!document.getElementById('bp-bar-q')`,
    test: `(async () => { const bad = [], heavy = () => performance.getEntriesByType('resource').map(r => r.name).filter(n => /\\/data\\/biblepedia\\/(index|links)\\.json/.test(n));
      const i = document.getElementById('bp-bar-q'); i.focus(); i.value = 'covenant'; i.dispatchEvent(new Event('input', { bubbles: true }));
      for (let n = 0; n < 100 && !(document.querySelector('.bp-search-dropdown') && !document.querySelector('.bp-drop-pending')); n++) await new Promise(r => setTimeout(r, 100));
      const d = document.querySelector('.bp-search-dropdown'); if (!d || d.querySelector('.bp-drop-pending')) return ['no search results for "covenant"'];
      if (![...d.querySelectorAll('.bp-drop-item__term')].some(t => t.textContent === 'Covenant')) bad.push('"Covenant" is not among the title matches');
      if (!d.querySelector('.bp-drop-item--body .bp-drop-item__brief')) bad.push('no content matches with a description');
      if (heavy().length) bad.push('loaded ' + heavy().join(', '));
      return bad; })()` },
  { name: 'Biblepedia list, then an article in place, without the whole index', url: '/biblepedia/?cat=people', ready: `!!document.querySelector('a.bp-browse-item[data-slug="aaron"]')`,
    test: `(async () => { const bad = [], heavy = () => performance.getEntriesByType('resource').map(r => r.name).filter(n => /\\/data\\/biblepedia\\/(index|links)\\.json/.test(n));
      if (document.querySelectorAll('a.bp-browse-item').length < 500) bad.push('the People list is short: ' + document.querySelectorAll('a.bp-browse-item').length);
      document.querySelector('a.bp-browse-item[data-slug="aaron"]').click();
      for (let n = 0; n < 100 && !document.querySelector('#bp-related-body .bp-related-item'); n++) await new Promise(r => setTimeout(r, 100));
      if (location.pathname !== '/biblepedia/aaron/') bad.push('the address is ' + location.pathname);
      if (!/Aaron/.test(document.querySelector('.bp-article__title')?.textContent || '')) bad.push('the Aaron article is not shown');
      if (!document.querySelector('#bp-related-body .bp-related-item')) bad.push('Aaron has no Connections');
      if (!performance.getEntriesByType('resource').some(r => /\\/biblepedia\\/aaron\\/data\\.json/.test(r.name))) bad.push('aaron/data.json was not read');
      if (heavy().length) bad.push('loaded ' + heavy().join(', '));
      return bad; })()` },
  // The search bar is on every Biblepedia page (src/components/BpSearchBar.astro): on an article it searches in place;
  // on a Question (no biblepedia.js) it is a plain form to /biblepedia/?q=.
  { name: 'Biblepedia search bar on an article', url: '/biblepedia/aaron/', ready: `!!document.querySelector('#bp-related-body .bp-related-item') && !!document.getElementById('bp-bar-q')`,
    test: `(async () => { const bad = [], i = document.getElementById('bp-bar-q');
      i.focus(); i.value = 'moses'; i.dispatchEvent(new Event('input', { bubbles: true }));
      for (let n = 0; n < 100 && !(document.querySelector('.bp-bar .bp-search-dropdown') && !document.querySelector('.bp-drop-pending')); n++) await new Promise(r => setTimeout(r, 100));
      if (![...document.querySelectorAll('.bp-bar .bp-drop-item__term')].some(t => t.textContent === 'Moses')) bad.push('typing "moses" does not offer the Moses article');
      i.form.requestSubmit();
      for (let n = 0; n < 100 && !document.querySelector('.bp-results-header'); n++) await new Promise(r => setTimeout(r, 100));
      if (location.search !== '?q=moses') bad.push('Enter went to ' + location.pathname + location.search);
      if (!/Results for "moses"/.test(document.querySelector('.bp-results-header')?.textContent || '')) bad.push('no results page for "moses"');
      if (i.value !== 'moses') bad.push('the bar does not hold the query on the results page');
      return bad; })()` },
  { name: 'Biblepedia search bar on a Question', url: '/biblepedia/q/trinity/', ready: `document.readyState === 'complete'`,
    test: `(() => { const f = document.querySelector('form.bp-bar'), i = document.getElementById('bp-bar-q');
      return f && i && i.name === 'q' && /\\/biblepedia\\/$/.test(f.action) && i.getBoundingClientRect().height > 30 ? [] : ['no search bar to /biblepedia/ on the Question page']; })()` },
  // The dropdown on a Question page and a hub (entries/generic.js): its code loads on the bar's first keystroke, not before.
  ...['/biblepedia/q/trinity/', '/biblepedia/q/teachings/'].map(url => ({ name: 'Biblepedia search dropdown on ' + url, url, ready: `document.readyState === 'complete'`,
    test: `(async () => { const bad = [], bp = () => performance.getEntriesByType('resource').some(r => /\\/assets\\/js\\/biblepedia[^/]*\\.js/.test(r.name) && !/diagrams/.test(r.name));
      if (bp()) bad.push('the Biblepedia code loaded before the bar was used');
      const i = document.getElementById('bp-bar-q'); i.focus(); i.value = 'moses'; i.dispatchEvent(new Event('input', { bubbles: true }));
      for (let n = 0; n < 100 && !(document.querySelector('.bp-bar .bp-search-dropdown') && !document.querySelector('.bp-drop-pending')); n++) await new Promise(r => setTimeout(r, 100));
      const dd = document.querySelector('.bp-bar .bp-search-dropdown');
      if (!dd) bad.push('no dropdown');
      else { if (!/Moses/.test(dd.textContent)) bad.push('the dropdown has no Moses');
        if (getComputedStyle(dd).position !== 'absolute') bad.push('the dropdown is not styled (position ' + getComputedStyle(dd).position + ')'); }
      return bad; })()` })),
  // The rest of Biblepedia by title (assets/js/bp-find.js): encyclopedias, Nave's and Torrey's topics, diagrams, from one
  // small file per query; the five encyclopedia indexes (about 560 KB compressed) are not read.
  { name: 'Biblepedia search covers the encyclopedias, topics and diagrams', url: '/biblepedia/?q=athanasius', ready: `!!document.querySelector('.bp-results-header')`,
    test: `(async () => { const bad = [], encIx = () => performance.getEntriesByType('resource').map(r => r.name).filter(n => /\\/data\\/encyclopedia\\/[a-z]+\\/index\\.json/.test(n));
      const enc = [...document.querySelectorAll('.bp-enc-list a')].map(a => a.textContent);
      if (!enc.some(t => /^Athanasius, archbishop of Alexandria/.test(t))) bad.push('no Wace article on Athanasius: ' + enc.slice(0, 4).join('; '));
      const i = document.getElementById('bp-bar-q'); i.focus(); i.value = 'forgiveness'; i.dispatchEvent(new Event('input', { bubbles: true }));
      for (let n = 0; n < 100 && !(document.querySelector('.bp-bar .bp-search-dropdown') && !document.querySelector('.bp-drop-pending')); n++) await new Promise(r => setTimeout(r, 100));
      const more = [...document.querySelectorAll('.bp-drop-item--more')];
      if (!more.some(a => /Nave/.test(a.textContent) && /Forgiveness/.test(a.textContent))) bad.push('the dropdown does not offer Nave\\'s "Forgiveness": ' + more.map(a => a.textContent).slice(0, 4).join('; '));
      i.value = 'synoptic gospels'; i.dispatchEvent(new Event('input', { bubbles: true }));
      for (let n = 0; n < 100 && !(document.querySelector('.bp-drop-item--more') && /ynoptic/.test(document.querySelector('.bp-search-dropdown')?.textContent || '')); n++) await new Promise(r => setTimeout(r, 100));
      const d = [...document.querySelectorAll('.bp-drop-item--more')].find(a => /Diagram/.test(a.textContent));
      if (!d) bad.push('no diagram for "synoptic gospels"');
      else { d.click(); for (let n = 0; n < 100 && !/[?&]d=/.test(location.search); n++) await new Promise(r => setTimeout(r, 100)); if (!/cat=diagrams/.test(location.search)) bad.push('the diagram opened ' + location.search); }
      if (encIx().length) bad.push('read ' + encIx().join(', '));
      return bad; })()` },
  { name: 'An article carries its question', url: '/biblepedia/trinity/', ready: `!!document.querySelector('#bp-article-body .bp-qcard')`,
    test: `document.querySelector('#bp-article-body a.bp-qcard[href$="/biblepedia/q/trinity/"] .bp-qcard__a')?.textContent.length > 40 ? [] : ['the Trinity card has no short answer']` },
  { name: 'An article with several questions lists them', url: '/biblepedia/creation/', ready: `!!document.querySelector('#bp-article-body .bp-qcard')`,
    test: `document.querySelectorAll('#bp-article-body .bp-qcard li a[href*="/biblepedia/q/"]').length >= 2 ? [] : ['Creation does not list its questions']` },
  { name: 'Start here', url: '/start/', ready: `document.readyState === 'complete'`, test: `document.querySelectorAll('.start-form').length === 3 && document.getElementById('start-book').value === 'John 1' ? [] : ['the three doors are not all there']` },
  { name: 'Maps page', url: '/maps/', ready: MAP_READY, test: MAP_TEST },
  { name: 'Jerusalem map', url: '/maps/#jerusalem', ready: MAP_READY, test: MAP_TEST },
  { name: 'Timelapse map', url: '/maps/timelapse/', ready: MAP_READY, test: MAP_TEST },
  { name: 'Red letters, John 3 (BSB)', url: '/read/?ref=John+3&v=BSB', ready: `!!document.querySelector('.reader-words--jesus')`,
    test: `(() => { const bad = [];
      const red = n => { const v = document.querySelector('.reader-verse[data-ch="3"][data-v="' + n + '"]');
        return !v ? 'verse not found' : v.classList.contains('reader-verse--jesus') ? v.textContent : [...v.querySelectorAll('.reader-words--jesus')].map(e => e.textContent).join(' '); };
      for (const n of [4, 9]) if (red(n) !== '') bad.push('John 3:' + n + ' (Nicodemus) has red words: ' + red(n));
      if (!/born again/.test(red(3) || '')) bad.push('John 3:3 is not red');
      if (!red(10) || /Jesus/.test(red(10))) bad.push('John 3:10: the narrator is red');
      return bad; })()` },
  { name: 'Hebrew Bible, Genesis 1', url: '/read/?ref=Genesis+1', ready: `(() => { if (localStorage.getItem('bsw_version') !== 'HEB-GRK') { localStorage.setItem('bsw_version', 'HEB-GRK'); location.reload(); return false; }
      return !!document.querySelector('.reader-original-bar'); })()`,
    test: `(async () => { const bad = [], t = document.querySelector('.reader-result-group__text'), v = t.querySelector('.reader-verse'), n = [...v.childNodes].find(x => x.nodeType === 3 || x.className === 'term-link');
      if (getComputedStyle(t).direction !== 'rtl') bad.push('Hebrew does not run from right to left');
      if (v.textContent.replace(/[^\u05d0-\u05ea ]/g, '').trim().split(' ').length !== 7) bad.push('Genesis 1:1 does not have 7 words: ' + v.textContent);
      v.scrollIntoView({ block: 'center' }); await new Promise(r => setTimeout(r, 300));   // a reader taps a word on screen; the bar may push verse 1 below a short window
      const r = document.createRange(); r.setStart(n, 1); r.setEnd(n, 2); const b = r.getBoundingClientRect();
      n.parentElement.dispatchEvent(new MouseEvent('click', { bubbles: true, clientX: b.x + b.width / 2, clientY: b.y + b.height / 2 }));
      for (let i = 0; i < 20 && !document.querySelector('.bsw-wordtap__parse'); i++) await new Promise(r => setTimeout(r, 200));
      if (!/H7225/.test(document.querySelector('.bsw-wordtap')?.innerText || '')) bad.push('tapping the first word does not explain it');
      localStorage.removeItem('bsw_version'); return bad; })()` },
  { name: 'Greek lessons, 1 John 1', url: '/learn/greek/#read-1john-1', ready: `document.querySelectorAll('.ll-verses li').length === 10`,
    test: `(() => { const bad = []; if (document.querySelectorAll('.ll-verses .ll-w').length !== 207) bad.push('1 John 1 does not have 207 words');
      if (document.querySelectorAll('.ll-verses .ll-w.is-new').length < 6) bad.push('the words not taught are not marked'); return bad; })()` },
  { name: 'Greek lessons, the dog and the bread', url: '/learn/greek/#dog-and-bread', ready: `document.querySelectorAll('.ll-story .ll-pic').length === 7`,
    test: `(async () => { const bad = [], miss = document.querySelector('[data-missing]'); if (miss) bad.push('a picture has a thing it cannot draw: ' + miss.dataset.missing);
      for (let i = 0; i < 20 && !document.querySelector('.ll-tip__form'); i++) { document.querySelector('.ll-w.is-on')?.click(); document.querySelectorAll('.ll-story .ll-w')[1].click(); await new Promise(r => setTimeout(r, 200)); }
      if (!/dog[^]*nominative masculine singular/.test(document.getElementById('ll-tip').innerText)) bad.push('tapping κύων does not explain it');
      if (!document.querySelector('#ll-quiz .ll-q__opts button')) bad.push('no practice'); return bad; })()` },
  { name: 'The word so, John 3:16', url: '/read/?ref=John+3', ready: `!!document.querySelector('.reader-verse[data-ch="3"][data-v="16"]') && performance.now() > 3000`,
    test: `(async () => { const bad = [], tap = async (re) => { const v = document.querySelector('.reader-verse[data-ch="3"][data-v="16"]'), w = document.createTreeWalker(v, NodeFilter.SHOW_TEXT);
      while (w.nextNode()) { const m = re.exec(w.currentNode.data); if (!m) continue; const r = document.createRange(); r.setStart(w.currentNode, m.index); r.setEnd(w.currentNode, m.index + 2); v.scrollIntoView({ block: 'center' });
        await new Promise(d => setTimeout(d, 300)); const b = r.getBoundingClientRect(); document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2).dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, clientX: b.x + b.width / 2, clientY: b.y + b.height / 2 }));
        await new Promise(d => setTimeout(d, 2500)); return document.querySelector('.bsw-wordtap')?.innerHTML || ''; } return ''; };
      const html = await tap(/\\bSo\\b/i); if (!html) bad.push('tapping "so" opens nothing'); if (/biblepedia\\/so\\//.test(html) !== false) bad.push('the ordinary word so opens the article on King So'); return bad; })()` },
  { name: 'King So, 2 Kings 17:4', url: '/read/?ref=2+Kings+17', ready: `!!document.querySelector('.reader-verse[data-ch="17"][data-v="4"]') && performance.now() > 3000`,
    test: `(async () => { const bad = [], tap = async (re) => { const v = document.querySelector('.reader-verse[data-ch="17"][data-v="4"]'), w = document.createTreeWalker(v, NodeFilter.SHOW_TEXT);
      while (w.nextNode()) { const m = re.exec(w.currentNode.data); if (!m) continue; const r = document.createRange(); r.setStart(w.currentNode, m.index); r.setEnd(w.currentNode, m.index + 2); v.scrollIntoView({ block: 'center' });
        await new Promise(d => setTimeout(d, 300)); const b = r.getBoundingClientRect(); document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2).dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, clientX: b.x + b.width / 2, clientY: b.y + b.height / 2 }));
        await new Promise(d => setTimeout(d, 2500)); return document.querySelector('.bsw-wordtap')?.innerHTML || ''; } return ''; };
      const html = await tap(/\\bSo\\b/i); if (!html) bad.push('tapping "so" opens nothing'); if (/biblepedia\\/so\\//.test(html) !== true) bad.push('King So no longer opens his article'); return bad; })()` },
  { name: 'Hebrew lessons, Jonah 1', url: '/learn/hebrew/#read-jonah-1', ready: `document.querySelectorAll('.ll-verses li').length === 17`,
    test: `(() => { const bad = [], a = document.querySelectorAll('.ll-verses li:first-child .ll-w'); if (!/^וַיְהִי/.test(a[0].textContent.normalize('NFC')) || a[0].getBoundingClientRect().left < a[1].getBoundingClientRect().left) bad.push('Jonah 1 does not start at the right');
      if (document.querySelectorAll('.ll-verses .ll-w.is-new').length < 6) bad.push('the words not taught are not marked'); return bad; })()` },
  { name: 'Hebrew lessons, the dog and the bread', url: '/learn/hebrew/#dog-and-bread', ready: `document.querySelectorAll('.ll-story .ll-pic').length === 7`,
    test: `(async () => { const bad = [], miss = document.querySelector('[data-missing]'); if (miss) bad.push('a picture has a thing it cannot draw: ' + miss.dataset.missing);
      for (let i = 0; i < 20 && !document.querySelector('.ll-tip__form'); i++) { document.querySelector('.ll-w.is-on')?.click(); document.querySelectorAll('.ll-story .ll-w')[0].click(); await new Promise(r => setTimeout(r, 200)); }
      if (!/dog[^]*masculine singular/.test(document.getElementById('ll-tip').innerText)) bad.push('tapping the first word does not explain it');
      if (!document.querySelector('#ll-quiz .ll-q__opts button')) bad.push('no practice'); return bad; })()` },
  { name: 'Aramaic lessons, Daniel 2', url: '/learn/aramaic/#read-daniel-2', ready: `document.querySelectorAll('.ll-verses li').length === 46`,
    test: `(() => { const bad = [], a = document.querySelectorAll('.ll-verses li:first-child .ll-w'); if (!/^מַלְכָּא/.test(a[0].textContent.normalize('NFC')) || a[0].getBoundingClientRect().left < a[1].getBoundingClientRect().left) bad.push('Daniel 2 does not start at the right, with the Aramaic of verse 4');
      if (document.querySelectorAll('.ll-verses .ll-w.is-new').length < 6) bad.push('the words not taught are not marked'); return bad; })()` },
  { name: 'Aramaic lessons, the furnace of fire', url: '/learn/aramaic/#answered-and-said', ready: `document.querySelectorAll('.ll-story .ll-pic').length === 7`,
    test: `(async () => { const bad = [], miss = document.querySelector('[data-missing]'); if (miss) bad.push('a picture has a thing it cannot draw: ' + miss.dataset.missing);
      const w = [...document.querySelectorAll('.ll-story .ll-w')].find(b => b.textContent.normalize('NFC').startsWith('סָגְדִין'.normalize('NFC')));
      for (let i = 0; w && i < 20 && !document.querySelector('.ll-tip__form'); i++) { document.querySelector('.ll-w.is-on')?.click(); w.click(); await new Promise(r => setTimeout(r, 200)); }
      if (!/bowing[^]*Peal/.test(document.getElementById('ll-tip').innerText)) bad.push('tapping a verb does not name its Aramaic stem');
      if (!document.querySelector('#ll-quiz .ll-q__opts button')) bad.push('no practice'); return bad; })()` },
  { name: 'Interlinear, John 1', url: '/read/?ref=John+1', ready: `(() => { const v = document.querySelector('.reader-verse[data-ch="1"][data-v="1"]'), b = document.getElementById('reader-interlinear-btn');
      if (document.querySelector('.reader-interlinear-row')?.querySelectorAll('.ri-tile').length > 4) return true;   // the first row is verse 1's; a closed connections panel may stand before it
      if (b && v && !window.__on) { window.__on = 1; if (b.getAttribute('aria-pressed') !== 'true') b.click(); } return false; })()`,
    test: `(async () => { const bad = [], row = document.querySelector('.reader-interlinear-row'), tiles = [...row.querySelectorAll('.ri-tile')];
      const greek = tiles.slice(0, 5).map(t => t.querySelector('.ri-tile__lemma').textContent).join(' ').normalize('NFC');
      if (greek !== 'Ἐν ἀρχῇ ἦν ὁ Λόγος'.normalize('NFC')) bad.push('John 1:1 does not begin as the Greek does: ' + greek);
      let lit;   // the file that matches Greek to English words may arrive just after the row
      for (let i = 0; i < 50 && !lit; i++) { tiles[2].dispatchEvent(new MouseEvent('mouseenter')); lit = document.querySelector('.ri-word-hl')?.textContent; if (!lit) await new Promise(r => setTimeout(r, 200)); }
      if (lit !== 'was') bad.push('ἦν lights up "' + lit + '", not "was"');
      tiles[2].click();
      if (!/imperfect indicative active/.test(document.querySelector('.ri-popover')?.innerText || '')) bad.push('the form of ἦν is not explained');
      return bad; })()` },
  { name: 'Word page, Greek', url: '/ol/word/?s=G26', ready: `!!document.querySelector('.sw-ws-detail')`,
    test: `(() => { const b = document.getElementById('sw-ws-body'), bad = [];
      if (!b.textContent.includes('ἀγάπη')) bad.push('headword missing');
      if (!/gives itself/.test(b.querySelector('.sw-ws-study')?.textContent || '')) bad.push('the word study is missing');
      if (b.querySelectorAll('#sw-ws-refs .ref').length < 40) bad.push('occurrences missing');
      if (!b.querySelector('.sw-author-freq-section')) bad.push('author section missing');
      if (!b.querySelector('.sw-cognate-section')) bad.push('word family missing');
      return bad; })()` },
  { name: 'Word page, Hebrew', url: '/ol/word/?s=H2617', ready: `!!document.querySelector('.sw-ws-detail')`,
    test: `(() => { const b = document.getElementById('sw-ws-body'), bad = [];
      if (!b.textContent.includes('חֶסֶד')) bad.push('headword missing or wrongly pointed');
      if (b.querySelectorAll('#sw-ws-refs .ref').length < 40) bad.push('occurrences missing');
      return bad; })()` },
  { name: 'Verse page, idle', url: '/ol/verse/', ready: `/Enter a verse reference/.test(document.getElementById('sw-verse-empty')?.textContent || '')`,
    test: `/python3|localStorage|git |scripts\\//.test(document.body.innerText) ? ['developer text is showing'] : []` },
  { name: 'Verse page, Genesis 1:1', url: '/ol/verse/?ref=Genesis+1:1', ready: `(() => { if (document.querySelector('#sw-tab-content .sw-ws-study')) return true;
      const t = document.querySelectorAll('.sw-ptile')[1]; if (t && !window.__on) { window.__on = 1; t.click(); } return false; })()`,
    test: `(() => { const bad = [], t = [...document.querySelectorAll('.sw-ptile')];
      if (t.length !== 7) bad.push('Genesis 1:1 has ' + t.length + ' words, not 7');
      if (t[0].getBoundingClientRect().left < t[1].getBoundingClientRect().left) bad.push('Hebrew is not laid out from right to left');
      if (!/feminine singular/.test(t[0].title)) bad.push('the form of the first word is not given');
      return bad; })()` },
  { name: 'Passage Study, John 3', url: '/study/passage/?ref=John+3', ready: `document.querySelectorAll('.study-speaker').length > 1`,
    test: `(() => { const s = [...document.querySelectorAll('.study-speaker')].map(e => e.innerText.replace(/\\s+/g, ' ')).join(' | '), bad = [];
      if (!/John the Baptist/.test(s)) bad.push('John the Baptist is not named as a speaker: ' + s.slice(0, 200));
      if (/Memphis/.test(document.body.innerText)) bad.push('Memphis is listed as a place in John 3');
      return bad; })()` },
  { name: 'Biblepedia, a merged article by its old address', url: '/biblepedia/prophet/', ready: `location.pathname === '/biblepedia/prophets/' && /Easton/.test(document.getElementById('bp-article-body')?.textContent || '')`,
    test: `(() => { const bad = []; if (document.querySelector('.bp-article__title')?.textContent !== 'Prophets') bad.push('the title is ' + document.querySelector('.bp-article__title')?.textContent);
      if (!/whom God has called to speak his word/.test(document.getElementById('bp-article-body').textContent)) bad.push('our own article is missing'); return bad; })()` },
  { name: 'Biblepedia, a subject inside a larger article', url: '/biblepedia/?a=pentecost', ready: `!!document.querySelector('#bp-article-body details[open]')`,
    test: `/Pentecost/.test(document.querySelector('#bp-article-body details[open]').textContent) ? [] : ['the Pentecost section did not open']` },
  // The location map is the last tier of an article: built once the page is idle and the map is near the view.
  { name: 'Biblepedia place', url: '/biblepedia/?a=bethlehem', ready: `document.body.innerText.includes('Bethlehem') && (document.querySelector('.bp-loc-map')?.scrollIntoView({ block: 'center' }), ${MAP_READY})`, test: MAP_TEST },
  { name: 'Apocrypha', url: '/apocrypha/', ready: `!!document.querySelector('.apoc-chapter-title')`,
    test: `(() => { const t = document.querySelector('.apoc-chapter-title').textContent; return t === 'Tobit 1' ? [] : ['opens at ' + t + ', not at Tobit']; })()` },
  { name: 'Compare, John 3:16', url: '/compare/?ref=John+3:16', ready: `document.querySelectorAll('.cmp-row').length > 3`,
    test: `document.getElementById('site-sidebar')?.offsetWidth ? [] : ['the site menu is missing']` },
  { name: 'Reader on a phone', phone: true, url: '/read/?ref=Romans+3', ready: `!!document.querySelector('.reader-verse') && !!document.querySelector('.reader-rail:not(.reader-rail--pending)') && !!document.querySelector('.reader-study-banner')`,
    test: `(() => { const bad = [], top = document.querySelector('.reader-verse').getBoundingClientRect().top;
      if (top > innerHeight / 3) bad.push('the first verse is below the top third of the screen: ' + Math.round(top) + ' of ' + innerHeight);
      if (document.documentElement.scrollWidth > innerWidth) bad.push('the page is wider than the phone: ' + document.documentElement.scrollWidth);
      const bar = document.getElementById('reader-browse-bar'); document.getElementById('reader-tools-btn').click();
      if (!bar.offsetHeight) bad.push('Tools does not open the rest of the controls');
      document.getElementById('reader-notes-panel-btn').click();
      if (!document.getElementById('reader-xref-panel').offsetHeight) bad.push('Notes does not open');
      localStorage.removeItem('bsw_reader_notes_panel'); return bad; })()` },
  { name: 'Reader, two versions beside notes', url: '/read/?ref=Jon+3', ready: `(() => { const b = document.getElementById('reader-compare-btn'); if (!document.querySelector('.reader-verse, .reader-compare-cell') || !b) return false;
      if (!window.__on) { window.__on = 1; b.click(); document.getElementById('reader-notes-panel-btn').click(); } return !!document.querySelector('.reader-compare-cell'); })()`,
    test: `(() => { const bad = [];
      if (document.documentElement.scrollWidth > innerWidth) bad.push('the page is wider than the window');
      if (document.querySelector('.reader-lookup-other')?.textContent !== 'John 3') bad.push('"Jon 3" does not offer John 3');
      document.getElementById('reader-compare-btn').click(); localStorage.removeItem('bsw_reader_notes_panel'); return bad; })()` },
  { name: 'Reader, Just read', url: '/read/?ref=John+3', ready: `(() => { const b = document.getElementById('reader-mode-btn'); if (!b || !document.querySelector('.reader-verse')) return false;
      if (!window.__on) { window.__on = 1; b.click(); } return !!document.querySelector('.reader-plain-bar'); })()`,
    test: `(async () => { const bad = [], n = () => document.querySelectorAll('#reader-results :is(.term-link, .map-place, .reader-echo-marker, .reader-rail, .reader-xref-note)').length;
      await new Promise(r => setTimeout(r, 3000)); if (n()) bad.push(n() + ' study marks are left in the plain text');
      document.querySelector('.reader-plain-bar button').click(); await new Promise(r => setTimeout(r, 3000));
      if (document.querySelectorAll('.reader-chapter-break').length !== 20) bad.push('the whole book of John does not open');
      localStorage.removeItem('bsw_reader_mode'); return bad; })()` },
];

// The standard for every page: nothing smaller than 11px, text dark enough to read (4.5:1, large text 3:1), one main
// heading, and buttons of at least 24px. Ornaments, text over pictures and the chips inside a verse are left out.
const STANDARD = `(() => { const bad = [], seen = (e) => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 1 && r.height > 1 && s.visibility !== 'hidden'; };
  const pen = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  const rgba = (c) => { pen.clearRect(0, 0, 1, 1); pen.fillStyle = c; pen.fillRect(0, 0, 1, 1); const d = pen.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const over = (c, b) => b.map((v, i) => c[i] * c[3] + v * (1 - c[3]));
  const light = (c) => { const a = c.map((v) => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * a[0] + .7152 * a[1] + .0722 * a[2]; };
  const ground = (e) => { const st = []; for (; e; e = e.parentElement) { const s = getComputedStyle(e); if (s.backgroundImage !== 'none') return null; const c = rgba(s.backgroundColor); if (c[3]) st.push(c); if (c[3] > .99) break; }
    return st.reverse().reduce((b, c) => over(c, b), [255, 255, 255]); };
  const name = (e) => (typeof e.className === 'string' && e.className ? '.' + e.className.split(' ')[0] : e.tagName.toLowerCase()), small = new Set(), faint = new Set();
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = walk.nextNode())) { const e = n.parentElement; if (!/[\\p{L}\\p{N}]/u.test(n.data) || e.closest('script, style, noscript, option, svg, [aria-hidden="true"], .leaflet-container, :disabled') || !seen(e)) continue;
    const s = getComputedStyle(e), size = parseFloat(s.fontSize); if (size < 10.9) small.add(name(e) + ' ' + size.toFixed(1) + 'px');
    const b = ground(e); if (!b) continue; const ink = rgba(s.color); for (let p = e; p; p = p.parentElement) ink[3] *= +getComputedStyle(p).opacity; const x = light(over(ink, b)), y = light(b), c = (Math.max(x, y) + .05) / (Math.min(x, y) + .05);
    if (c < (size >= 24 || (size >= 18.6 && +s.fontWeight >= 700) ? 3 : 4.5) - .05) faint.add(name(e) + ' ' + c.toFixed(1) + ':1'); }
  if (small.size) bad.push('type below 11px: ' + [...small].slice(0, 6).join(', '));
  if (faint.size) bad.push('faint text: ' + [...faint].slice(0, 6).join(', '));
  if (!document.querySelector('h1')) bad.push('no main heading'); if (!document.querySelector('main')) bad.push('no main landmark');
  const tiny = [...document.querySelectorAll('button, select, summary')].filter((e) => seen(e) && !e.matches('.reader-echo-marker, .ll-w') && (e.getBoundingClientRect().height < 23.5 || e.getBoundingClientRect().width < 23.5)).map(name);
  if (tiny.length) bad.push('too small to tap: ' + [...new Set(tiny)].slice(0, 6).join(', '));
  return bad; })()`;
// Studies (Step 6): books by kind, topical studies in groups; a group guide has its leader's page and prints; a Full Treatment prints its key verse.
CHECKS.push({ name: 'Studies: books by kind, topical studies in numbered groups', url: '/studies/', ready: `document.querySelectorAll('.stx-group').length > 0`,
  test: `(async () => { const bad = [], g = document.querySelectorAll('.stx-group');
    if (g.length !== 6 || [...g].some((x) => !x.querySelector('p') || x.querySelectorAll('a').length < 2)) bad.push('the six topical groups, each with a line and its studies, are not all there');
    if (document.querySelectorAll('.stx-group a').length !== 18) bad.push(document.querySelectorAll('.stx-group a').length + ' topical studies, not 18');
    if (!document.querySelector('.stx-book a[href="/study-guides/john-13-21/"]')) bad.push('John has no group guide card');
    if (!document.querySelector('.stx-book a[href="/study-guides/mark-8-16/"]')) bad.push('Mark has no group guide card for part 2');
    if (!document.querySelector('.stx-book a[href="/study-guides/genesis-12-50/"]')) bad.push('Genesis has no group guide card for part 2');
    for (const a of document.querySelectorAll('.stx-book a, .stx-group a')) if (!(await fetch(a.getAttribute('href'))).ok) bad.push('dead link ' + a.getAttribute('href'));
    return bad; })()` });
// Isaiah was rebuilt at its own address in the second shape 2026-12-21; the last first-shape guide is gone.
CHECKS.push({ name: 'Group guide, second shape: Isaiah, the map of Galilee and the leader\'s page', url: '/study-guides/isaiah/4/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Capernaum')) bad.push('Capernaum is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="i-light:"]')) bad.push('the chart row for the great light is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 19) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 19');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 13) bad.push('the front page does not list 13 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 18) bad.push('the front page chart does not have 9 rows of 2');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 13 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 13 passages teaches');
    return bad; })()` });
// Ephesians, the first hand-built guide rebuilt in the second shape (2026-12-21), at its own address.
CHECKS.push({ name: 'Group guide, second shape: Ephesians, the map and the leader\'s page', url: '/study-guides/ephesians/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Ephesus')) bad.push('Ephesus is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="e-chosen:"]')) bad.push('the chart row for chosen and adopted is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 14) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 14');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 8) bad.push('the front page does not list 8 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 20) bad.push('the front page chart does not have 10 rows of 2');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 8 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 8 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Rebuilt Ephesians guide: an old session link goes to the new session', url: '/study-guides/ephesians/#s-6', ready: `location.pathname === '/study-guides/ephesians/8/' && document.readyState === 'complete'`,
  test: `document.querySelector('.sg2-title') && /The Armor of God/.test(document.querySelector('.sg2-title').textContent) ? [] : ['the old link did not reach Ephesians, session 8']` });
// An old one-page Isaiah link (#s-9, Isaiah 52:13-53:12) lands on the new session 10.
CHECKS.push({ name: 'Rebuilt Isaiah guide: an old session link goes to the new session', url: '/study-guides/isaiah/#s-9', ready: `location.pathname === '/study-guides/isaiah/10/' && document.readyState === 'complete'`,
  test: `[...(document.querySelector('.sg2-title') && /Pierced for Our Transgressions/.test(document.querySelector('.sg2-title').textContent) ? [] : ['the old link did not reach Isaiah, session 10']), ...(/parts:/.test(document.querySelector('.sg2-read').textContent) ? ['a passage read in one part is said to have parts'] : [])]` });
// The last three hand-built guides, rebuilt in the second shape (2026-12-21), each at its own address.
CHECKS.push({ name: 'Group guide, second shape: Psalms, the map and the leader\'s page', url: '/study-guides/psalms/2/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Mount Hermon')) bad.push('Mount Hermon is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="ps-hope:"]')) bad.push('the chart row for hope in God is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 16) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 16');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 8) bad.push('the front page does not list 8 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 22) bad.push('the front page chart does not have 11 rows of 2');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 8 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 8 passages teaches');
    if (document.querySelector('.sg-questions__list')) bad.push('the old hand-built page is still served');
    return bad; })()` });
CHECKS.push({ name: 'Rebuilt Psalms guide: an old session link goes to the new session', url: '/study-guides/psalms/#s-3', ready: `location.pathname === '/study-guides/psalms/7/' && document.readyState === 'complete'`,
  test: `document.querySelector('.sg2-title') && /The LORD Said to My Lord/.test(document.querySelector('.sg2-title').textContent) ? [] : ['the old link did not reach Psalms, session 7']` });
CHECKS.push({ name: 'Group guide, second shape: Romans 1–8, the map and the leader\'s page', url: '/study-guides/romans-1-8/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Rome')) bad.push('Rome is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="r-power:"]')) bad.push('the chart row for the power of God is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 17) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 17');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 9) bad.push('the front page does not list 9 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 24) bad.push('the front page chart does not have 12 rows of 2');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 9 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 9 passages teaches');
    if (document.querySelector('.sg-questions__list')) bad.push('the old hand-built page is still served');
    return bad; })()` });
CHECKS.push({ name: 'Rebuilt Romans 1–8 guide: an old session link goes to the new session', url: '/study-guides/romans-1-8/#s-3', ready: `location.pathname === '/study-guides/romans-1-8/4/' && document.readyState === 'complete'`,
  test: `document.querySelector('.sg2-title') && /Justified by Faith/.test(document.querySelector('.sg2-title').textContent) ? [] : ['the old link did not reach Romans 1–8, session 4']` });
CHECKS.push({ name: 'Group guide, second shape: the Sermon on the Mount, the map and the leader\'s page', url: '/study-guides/sermon-on-the-mount/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Capernaum')) bad.push('Capernaum is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="m-poor:"]')) bad.push('the chart row for the blessed is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 12) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 12');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 7) bad.push('the front page does not list 7 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 22) bad.push('the front page chart does not have 11 rows of 2');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 7 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 7 passages teaches');
    if (document.querySelector('.sg-questions__list')) bad.push('the old hand-built page is still served');
    return bad; })()` });
CHECKS.push({ name: 'Rebuilt Sermon on the Mount guide: an old session link goes to the new session', url: '/study-guides/sermon-on-the-mount/#s-5', ready: `location.pathname === '/study-guides/sermon-on-the-mount/7/' && document.readyState === 'complete'`,
  test: `document.querySelector('.sg2-title') && /Two Ways, Two Foundations/.test(document.querySelector('.sg2-title').textContent) ? [] : ['the old link did not reach Sermon on the Mount, session 7']` });
// A guide in the second shape (Step 6b, docs/plans/study-guides-teaching.md): a front page with the sessions and the
// chart, one page per session in Look / Think / Live, a map under the question that uses it, and a leader's page that
// says what each passage plainly teaches.
CHECKS.push({ name: 'Group guide, second shape: John 1-12 front page and its chart', url: '/study-guides/john-1-12/', ready: `document.querySelectorAll('.sg2-list a').length > 0`,
  test: `(async () => { const bad = [];
    if (document.querySelectorAll('.sg2-list a').length !== 12) bad.push(document.querySelectorAll('.sg2-list a').length + ' sessions listed, not 12');
    for (const a of document.querySelectorAll('.sg2-list a, .sg2-actions a')) if (!(await fetch(a.getAttribute('href'))).ok) bad.push('dead link ' + a.getAttribute('href'));
    const t = document.querySelector('.sg2-chart textarea[data-cell]');
    if (document.querySelectorAll('.sg2-chart tbody tr:not(.sg2-chart__group)').length !== 13 || !t) bad.push('the chart does not have its 13 rows to fill in');
    else { t.value = 'kept'; t.dispatchEvent(new Event('input')); if (!/kept/.test(localStorage.getItem('bsw_sg_chart_john-1-12') || '')) bad.push('what is written in the chart is not kept'); }
    const all = new DOMParser().parseFromString(await (await fetch('all/')).text(), 'text/html');
    if (all.querySelectorAll('section.sg2-session').length !== 12) bad.push('the page to print does not have all 12 sessions');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: a session with its map, and the leader\'s notes for it', url: '/study-guides/john-1-12/5/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (!['Last time', 'Start here', 'Read', 'Look', 'Think', 'Live', 'Pray', 'This week'].every((h) => [...document.querySelectorAll('.sg2-h')].some((x) => x.textContent.trim().startsWith(h)))) bad.push('a part of the session is missing');
    if (!qs[0].querySelector('.sg2-map')) bad.push('the map is not under the question that uses it');
    const img = document.querySelector('.sg2-map image'), i = new Image(); i.src = img.getAttribute('href');
    if (!(await new Promise((r) => { i.onload = () => r(i.naturalWidth > 0); i.onerror = () => r(false); }))) bad.push('the map picture does not load');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Sychar')) bad.push('Sychar is not on the map');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 42) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 42');
    if (!document.querySelector('a[rel="prev"][href="../4/"]') || !document.querySelector('a[rel="next"][href="../6/"]')) bad.push('no Previous and Next');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html'), ses = ldr.querySelectorAll('.sg2-lsession');
    if (ses.length !== 12) bad.push('the leader\\'s page has ' + ses.length + ' sessions');
    if ([...ses].some((x) => !x.querySelector('.sg2-firm'))) bad.push('a session on the leader\\'s page does not say what the passage teaches');
    if (ses[4] && ses[4].querySelectorAll('.sg2-lq > li:not(.part)').length !== qs.length) bad.push('the leader\\'s notes for session 5 do not match its questions');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: John 13-21, the night map and the chart rows it fills', url: '/study-guides/john-13-21/6/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (!qs[0].querySelector('.sg2-map')) bad.push('the map is not under the question that uses it');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Garden')) bad.push('the garden is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="s-he:"]')) bad.push('the chart row for “I am He” is not under its question');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 11) bad.push('the front page does not list 11 sessions');
    if (!front.querySelector('a[href="/study-guides/john-1-12/"]')) bad.push('no link to part 1');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Mark 1-8, the lake map and the chart rows it fills', url: '/study-guides/mark-1-8/5/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (!qs[0].querySelector('.sg2-map')) bad.push('the map is not under the question that uses it');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Kursi')) bad.push('Kursi is not on the map');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 27) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 27');
    for (const r of ['c-legion', 'c-storm']) if (!document.querySelector('.sg2-chart textarea[data-cell^="' + r + ':"]')) bad.push('the chart row ' + r + ' is not under its question');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 8) bad.push('the front page does not list 8 sessions');
    if (front.querySelectorAll('.sg2-chart tbody tr:not(.sg2-chart__group)').length !== 11) bad.push('the chart does not have its 11 rows');
    if (!front.querySelector('a[href="/study-guides/mark-8-16/"]')) bad.push('no link to part 2');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Mark 8-16, the road north and the first warning', url: '/study-guides/mark-8-16/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [];
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Caesarea Philippi')) bad.push('Caesarea Philippi is not on the map');
    for (const r of ['peter', 'p1']) if (!document.querySelector('.sg2-chart textarea[data-cell^="' + r + ':"]')) bad.push('the chart row ' + r + ' is not under its question');
    if (document.querySelector('a[rel="prev"]') || !document.querySelector('a[rel="next"][href="../2/"]')) bad.push('session 1 should have Next and no Previous');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 10) bad.push('the front page does not list 10 sessions');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 10 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 10 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Genesis 1-11, the map of Abram\'s journey and the chart row it fills', url: '/study-guides/genesis-1-11/7/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Haran')) bad.push('Haran is not on the map');
    const img = document.querySelector('.sg2-map image'), i = new Image(); i.src = img.getAttribute('href');
    if (!(await new Promise((r) => { i.onload = () => r(i.naturalWidth > 0); i.onerror = () => r(false); }))) bad.push('the map picture (from the world sheet) does not load');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="g-babel:"]')) bad.push('the chart row for Babel is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 41) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 41');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 7) bad.push('the front page does not list 7 sessions');
    if (!front.querySelector('a[href="/study-guides/genesis-12-50/"]')) bad.push('no link to part 2');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Genesis 12-50, the Jabbok map and the leader\'s page', url: '/study-guides/genesis-12-50/6/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [];
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Peniel')) bad.push('Peniel is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="pr-israel:"]')) bad.push('the chart row for the name Israel is not under its question');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 10) bad.push('the front page does not list 10 sessions');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 10 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 10 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Luke 1-9, the Nazareth map and the chart row it fills', url: '/study-guides/luke-1-9/5/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Nazareth')) bad.push('Nazareth is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="l-anointed:"]')) bad.push('the chart row for good news to the poor is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 30) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 30');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 10) bad.push('the front page does not list 10 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 22) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 22');
    if (!front.querySelector('a[href="/study-guides/luke-9-24/"]')) bad.push('no link to part 2');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 10 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 10 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Luke 9-24, the Jericho road map and the chart row it fills', url: '/study-guides/luke-9-24/6/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Jericho')) bad.push('Jericho is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="l-seek:"]')) bad.push('the chart row for seeking the lost is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 45) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 45');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 12) bad.push('the front page does not list 12 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 26) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 26');
    if (!front.querySelector('a[href="/study-guides/luke-1-9/"]')) bad.push('no link to part 1');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 12 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 12 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Acts 1-12, the Damascus map and the chart row it fills', url: '/study-guides/acts-1-12/9/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Damascus')) bad.push('Damascus is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="a-chosen:"]')) bad.push('the chart row for the chosen instrument is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 31) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 31');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 11) bad.push('the front page does not list 11 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 22) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 22');
    if (!front.querySelector('a[href="/study-guides/acts-13-28/"]')) bad.push('no link to part 2');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 11 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 11 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Acts 13-28, the Aegean map and the chart row it fills', url: '/study-guides/acts-13-28/4/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Philippi')) bad.push('Philippi is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="b-believe:"]')) bad.push('the chart row for the jailer is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 35) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 35');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 11) bad.push('the front page does not list 11 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 22) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 22');
    if (!front.querySelector('a[href="/study-guides/acts-1-12/"]')) bad.push('no link to part 1');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 11 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 11 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Philippians, the map and the chart row it fills', url: '/study-guides/philippians/7/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Philippi')) bad.push('Philippi is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="p-peace:"]')) bad.push('the chart row for the peace of God is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 22) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 22');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 7) bad.push('the front page does not list 7 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 22) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 22');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 7 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 7 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Galatians, Antioch on the map and the chart row it fills', url: '/study-guides/galatians/2/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Antioch')) bad.push('Antioch is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="g-justified:"]')) bad.push('the chart row for justified by faith is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 21) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 21');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 8) bad.push('the front page does not list 8 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 26) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 26');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 8 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 8 passages teaches');
    return bad; })()` });
// 1 John has no map: the letter names no place. Its front page must not promise maps.
CHECKS.push({ name: 'Group guide, second shape: 1 John, a guide with no map', url: '/study-guides/1-john/6/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="k-love:"]')) bad.push('the chart row for God is love is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 21) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 21');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 7) bad.push('the front page does not list 7 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 24) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 24');
    const desc = front.querySelector('meta[name="description"]');
    if (!desc || /maps/.test(desc.content)) bad.push('the front page description promises maps');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 7 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 7 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Hebrews 1–7, the wilderness map and the chart row it fills', url: '/study-guides/hebrews-1-7/3/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Kadesh Barnea')) bad.push('Kadesh Barnea is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="h-today:"]')) bad.push('the chart row for today is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 19) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 19');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 7) bad.push('the front page does not list 7 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 26) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 26');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 7 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 7 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Hebrews 8–13, Abraham\'s journey and the chart row it fills', url: '/study-guides/hebrews-8-13/6/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Haran')) bad.push('Haran is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="r-faith:"]')) bad.push('the chart row for faith is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 22) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 22');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 10) bad.push('the front page does not list 10 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 28) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 28');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 10 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 10 passages teaches');
    return bad; })()` });
// 1 Peter's map names regions only, no towns.
CHECKS.push({ name: 'Group guide, second shape: 1 Peter, the provinces map and the chart row it fills', url: '/study-guides/1-peter/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="pe-hope:"]')) bad.push('the chart row for a living hope is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 12) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 12');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 7) bad.push('the front page does not list 7 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 28) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 28');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 7 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 7 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Colossians, the Lycus valley map and the chart row it fills', url: '/study-guides/colossians/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Colossae')) bad.push('Colossae is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="c-fruit:"]')) bad.push('the chart row for the gospel bearing fruit is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 14) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 14');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 6) bad.push('the front page does not list 6 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 26) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 26');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 6 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 6 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Matthew 1–13, the towns of the woes and the chart row it fills', url: '/study-guides/matthew-1-13/7/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Chorazin')) bad.push('Chorazin is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="m-rest:"]')) bad.push('the chart row for rest for the weary is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 30) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 30');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 10) bad.push('the front page does not list 10 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 26) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 26');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 10 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 10 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Matthew 14–28, the road to Jerusalem and the chart row it fills', url: '/study-guides/matthew-14-28/4/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Bethphage')) bad.push('Bethphage is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="a-king:"]')) bad.push('the chart row for the King who comes is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 46) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 46');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 12) bad.push('the front page does not list 12 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 28) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 28');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 12 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 12 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Exodus 1–18, the way to the sea and the chart row it fills', url: '/study-guides/exodus-1-18/7/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Pi-hahiroth')) bad.push('Pi-hahiroth is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="e-still:"]')) bad.push('the chart row for the LORD who fights for his people is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 37) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 37');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 10) bad.push('the front page does not list 10 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 28) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 28');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 10 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 10 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Exodus 19–40, the Wilderness of Sinai and the chart row it fills', url: '/study-guides/exodus-19-40/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Mount Sinai')) bad.push('Mount Sinai is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="d-treasure:"]')) bad.push('the chart row for the treasured possession is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 25) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 25');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 10) bad.push('the front page does not list 10 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 28) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 28');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 10 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 10 passages teaches');
    return bad; })()` });
// Proverbs has no map: the sayings name no journey. Its front page must not promise maps.
CHECKS.push({ name: 'Group guide, second shape: Proverbs, Wisdom at creation and the chart row it fills', url: '/study-guides/proverbs/6/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="w-creation:"]')) bad.push('the chart row for Wisdom at creation is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 36) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 36');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 12) bad.push('the front page does not list 12 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 26) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 26');
    const desc = front.querySelector('meta[name="description"]');
    if (!desc || /maps/.test(desc.content)) bad.push('the front page description promises maps');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 12 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 12 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Daniel, the map of the empires and the chart row it fills', url: '/study-guides/daniel/5/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Babylon')) bad.push('Babylon is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="k-weighed:"]')) bad.push('the chart row for weighed on the scales is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 31) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 31');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 10) bad.push('the front page does not list 10 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 22) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 22');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 10 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 10 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Revelation, Patmos and the seven churches and the chart row it fills', url: '/study-guides/revelation/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Patmos')) bad.push('Patmos is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="r-first:"]')) bad.push('the chart row for the First and the Last is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 20) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 20');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 12) bad.push('the front page does not list 12 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 26) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 26');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 12 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 12 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Romans 9–16, the road to Spain and the chart row it fills', url: '/study-guides/romans-9-16/7/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Spain')) bad.push('Spain is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="m-accept:"]')) bad.push('the chart row for accept one another is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 33) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 33');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 8) bad.push('the front page does not list 8 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 28) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 28');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 8 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 8 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Ruth, Bethlehem and Moab and the chart row it fills', url: '/study-guides/ruth/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Bethlehem')) bad.push('Bethlehem is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="u-loyal:"]')) bad.push('the chart row for your God will be my God is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 22) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 22');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 4) bad.push('the front page does not list 4 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 16) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 16');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 4 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 4 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Jonah, the flight toward Tarshish and the chart row it fills', url: '/study-guides/jonah/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Nineveh')) bad.push('Nineveh is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="j-flee:"]')) bad.push('the chart row for running from the LORD is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 17) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 17');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 4) bad.push('the front page does not list 4 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 16) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 16');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 4 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 4 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: 1 Corinthians, Ephesus on the map and the chart row it fills', url: '/study-guides/1-corinthians/12/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Ephesus')) bad.push('Ephesus is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="c-victory:"]')) bad.push('the chart row for victory over death is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 48) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 48');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 12) bad.push('the front page does not list 12 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 24) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 24');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 12 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 12 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: 2 Corinthians, Troas on the map and the chart row it fills', url: '/study-guides/2-corinthians/2/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Troas')) bad.push('Troas is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="k-spirit:"]')) bad.push('the chart row for the Spirit who gives life is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 31) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 31');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 9) bad.push('the front page does not list 9 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 18) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 18');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 9 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 9 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: 1 Thessalonians, Athens on the map and the chart row it fills', url: '/study-guides/1-thessalonians/2/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Athens')) bad.push('Athens is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="t-word:"]')) bad.push('the chart row for the word at work is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 21) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 21');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 4) bad.push('the front page does not list 4 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 8) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 8');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 4 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 4 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: 2 Thessalonians, a guide with no map', url: '/study-guides/2-thessalonians/2/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="u-lawless:"]')) bad.push('the chart row for the lawless one is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 17) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 17');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 3) bad.push('the front page does not list 3 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 6) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 6');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 3 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 3 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: 1 Timothy, Ephesus on the map and the chart row it fills', url: '/study-guides/1-timothy/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Ephesus')) bad.push('Ephesus is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="p-save:"]')) bad.push('the chart row for Christ came to save sinners is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 20) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 20');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 6) bad.push('the front page does not list 6 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 12) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 12');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 6 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 6 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: 2 Timothy, Rome on the map and the chart row it fills', url: '/study-guides/2-timothy/4/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Rome')) bad.push('Rome is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="w-race:"]')) bad.push('the chart row for the finished race is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 22) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 22');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 4) bad.push('the front page does not list 4 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 8) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 8');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 4 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 4 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Titus, Crete on the map and the chart row it fills', url: '/study-guides/titus/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Crete')) bad.push('Crete is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="x-elder:"]')) bad.push('the chart row for the faithful word is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 16) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 16');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 3) bad.push('the front page does not list 3 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 6) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 6');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 3 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 3 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Nehemiah, Susa on the map and the chart row it fills', url: '/study-guides/nehemiah/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Susa')) bad.push('Susa is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="n-prayer:"]')) bad.push('the chart row for weeping and praying is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 11) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 11');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 9) bad.push('the front page does not list 9 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 18) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 18');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 9 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 9 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Esther, Susa on the map and the chart row it fills', url: '/study-guides/esther/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Susa')) bad.push('Susa is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="e-queen:"]')) bad.push('the chart row for an orphan made queen is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 31) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 31');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 6) bad.push('the front page does not list 6 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 12) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 12');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 6 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 6 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Joshua, Jericho on the map and the chart row it fills', url: '/study-guides/joshua/3/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Jericho')) bad.push('Jericho is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="j-memorial:"]')) bad.push('the chart row for the twelve stones is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 24) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 24');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 8) bad.push('the front page does not list 8 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 16) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 16');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 8 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 8 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Philemon, Colossae on the map and the chart row it fills', url: '/study-guides/philemon/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Colossae')) bad.push('Colossae is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="m-brother:"]')) bad.push('the chart row for a beloved brother is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 25) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 25');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 1) bad.push('the front page does not list 1 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 4) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 4');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 1 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 1 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: 1 Samuel, Gath on the map and the chart row it fills', url: '/study-guides/1-samuel/6/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Gath')) bad.push('Gath is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="s-battle:"]')) bad.push('the chart row for the battle is the LORD’s is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 23) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 23');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 10) bad.push('the front page does not list 10 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 20) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 20');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 10 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 10 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: 2 Samuel, Rabbah on the map and the chart row it fills', url: '/study-guides/2-samuel/5/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Rabbah')) bad.push('Rabbah is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="d-sin:"]')) bad.push('the chart row for evil in the sight of the LORD is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 27) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 27');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 10) bad.push('the front page does not list 10 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 20) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 20');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 10 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 10 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Judges, Mount Tabor on the map and the chart row it fills', url: '/study-guides/judges/3/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Mount Tabor')) bad.push('Mount Tabor is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="j-gone:"]')) bad.push('the chart row for the LORD going before Barak is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 24) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 24');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 10) bad.push('the front page does not list 10 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 20) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 20');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 10 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 10 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Ezra, Ecbatana on the map and the chart row it fills', url: '/study-guides/ezra/4/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Ecbatana')) bad.push('Ecbatana is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="e-finished:"]')) bad.push('the chart row for the temple finished is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 22) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 22');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 6) bad.push('the front page does not list 6 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 12) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 12');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 6 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 6 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: 2 Peter, a guide with no map', url: '/study-guides/2-peter/3/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="p-grow:"]')) bad.push('the chart row for growing in grace is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 18) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 18');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 3) bad.push('the front page does not list 3 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 12) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 12');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 3 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 3 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Jude, a guide with no map', url: '/study-guides/jude/1/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="j-mercy:"]')) bad.push('the chart row for mercy to those who doubt is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 25) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 25');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 1) bad.push('the front page does not list 1 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 8) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 8');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 1 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 1 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: 2 John, a guide with no map', url: '/study-guides/2-john/1/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="t-remain:"]')) bad.push('the chart row for remaining in his teaching is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 13) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 13');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 1) bad.push('the front page does not list 1 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 6) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 6');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 1 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 1 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: 3 John, a guide with no map', url: '/study-guides/3-john/1/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="g-fellow:"]')) bad.push('the chart row for fellow workers is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 14) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 14');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 1) bad.push('the front page does not list 1 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 6) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 6');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 1 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 1 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Obadiah, Bozrah on the map and the chart row it fills', url: '/study-guides/obadiah/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Bozrah')) bad.push('Bozrah is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="o-pride:"]')) bad.push('the chart row for the pride of Edom is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 21) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 21');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 1) bad.push('the front page does not list 1 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 8) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 8');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 1 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 1 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Habakkuk, a guide with no map', url: '/study-guides/habakkuk/3/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="h-rejoice:"]')) bad.push('the chart row for rejoicing in the LORD is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 19) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 19');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 3) bad.push('the front page does not list 3 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 16) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 16');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 3 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 3 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Haggai, a guide with no map', url: '/study-guides/haggai/2/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="g-signet:"]')) bad.push('the chart row for the signet ring is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 23) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 23');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 2) bad.push('the front page does not list 2 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 12) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 12');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 2 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 2 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Joel, a guide with no map', url: '/study-guides/joel/2/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="l-spirit:"]')) bad.push('the chart row for the Spirit poured out is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 32) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 32');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 3) bad.push('the front page does not list 3 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 14) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 14');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 3 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 3 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Nahum, Thebes on the map and the chart row it fills', url: '/study-guides/nahum/2/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Thebes')) bad.push('Thebes is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="n-thebes:"]')) bad.push('the chart row for Thebes is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 32) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 32');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 2) bad.push('the front page does not list 2 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 10) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 10');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 2 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 2 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Zephaniah, a guide with no map', url: '/study-guides/zephaniah/3/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="z-sing:"]')) bad.push('the chart row for the LORD rejoicing over his people is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 20) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 20');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 3) bad.push('the front page does not list 3 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 12) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 12');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 3 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 3 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Malachi, a guide with no map', url: '/study-guides/malachi/3/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="m-sun:"]')) bad.push('the chart row for the sun of righteousness is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 12) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 12');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 3) bad.push('the front page does not list 3 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 18) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 18');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 3 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 3 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Lamentations, a guide with no map', url: '/study-guides/lamentations/3/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="k-mercies:"]')) bad.push('the chart row for mercies new every morning is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 42) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 42');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 5) bad.push('the front page does not list 5 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 20) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 20');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 5 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 5 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Amos, Tekoa on the map and the chart row it fills', url: '/study-guides/amos/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Tekoa')) bad.push('Tekoa is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="a-poor:"]')) bad.push('the chart row for the poor is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 31) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 31');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 5) bad.push('the front page does not list 5 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 24) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 24');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 5 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 5 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Micah, Moresheth on the map and the chart row it fills', url: '/study-guides/micah/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Moresheth')) bad.push('Moresheth is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="c-covet:"]')) bad.push('the chart row for coveting fields is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 29) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 29');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 4) bad.push('the front page does not list 4 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 18) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 18');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 4 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 4 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Job, a guide with no map', url: '/study-guides/job/4/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="j-redeemer:"]')) bad.push('the chart row for my Redeemer lives is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 29) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 29');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 8) bad.push('the front page does not list 8 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 24) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 24');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 8 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 8 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Ecclesiastes, a guide with no map', url: '/study-guides/ecclesiastes/2/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="v-eternity:"]')) bad.push('the chart row for eternity in the heart is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 22) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 22');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 6) bad.push('the front page does not list 6 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 24) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 24');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 6 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 6 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Song of Songs, a guide with no map', url: '/study-guides/song-of-songs/5/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="s-seal:"]')) bad.push('the chart row for the seal is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 27) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 27');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 5) bad.push('the front page does not list 5 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 22) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 22');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 5 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 5 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Hosea, a guide with no map', url: '/study-guides/hosea/5/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="o-heart:"]')) bad.push('the chart row for how could I give you up is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 12) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 12');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 6) bad.push('the front page does not list 6 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 28) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 28');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 6 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 6 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Zechariah, a guide with no map', url: '/study-guides/zechariah/4/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="q-king:"]')) bad.push('the chart row for your King comes is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 17) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 17');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 6) bad.push('the front page does not list 6 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 30) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 30');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 6 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 6 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: 1 Kings, a guide with no map', url: '/study-guides/1-kings/5/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="k-fire:"]')) bad.push('the chart row for the LORD, He is God is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 27) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 27');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 8) bad.push('the front page does not list 8 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 32) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 32');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 8 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 8 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: 2 Kings, a guide with no map', url: '/study-guides/2-kings/3/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="l-wash:"]')) bad.push('the chart row for wash and be clean is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 27) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 27');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 8) bad.push('the front page does not list 8 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 32) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 32');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 8 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 8 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Jeremiah, a guide with no map', url: '/study-guides/jeremiah/7/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="r-covenant:"]')) bad.push('the chart row for the new covenant is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 20) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 20');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 8) bad.push('the front page does not list 8 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 32) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 32');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 8 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 8 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Ezekiel, a guide with no map', url: '/study-guides/ezekiel/6/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="e-bones:"]')) bad.push('the chart row for the dry bones is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 28) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 28');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 8) bad.push('the front page does not list 8 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 32) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 32');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 8 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 8 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Deuteronomy, a guide with no map', url: '/study-guides/deuteronomy/3/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="d-love:"]')) bad.push('the chart row for love the LORD with all your heart is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 25) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 25');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 8) bad.push('the front page does not list 8 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 32) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 32');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 8 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 8 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Leviticus, a guide with no map', url: '/study-guides/leviticus/4/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="w-neighbour:"]')) bad.push('the chart row for love your neighbour is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 37) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 37');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 6) bad.push('the front page does not list 6 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 32) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 32');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 6 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 6 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: Numbers, a guide with no map', url: '/study-guides/numbers/5/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="n-serpent:"]')) bad.push('the chart row for the bronze serpent is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 17) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 17');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 6) bad.push('the front page does not list 6 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 32) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 32');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 6 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 6 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: 1 Chronicles, a guide with no map', url: '/study-guides/1-chronicles/5/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="h-nothing:"]')) bad.push('the chart row for offerings that cost me nothing is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 30) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 30');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 6) bad.push('the front page does not list 6 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 24) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 24');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 6 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 6 passages teaches');
    return bad; })()` });
CHECKS.push({ name: 'Group guide, second shape: 2 Chronicles, a guide with no map', url: '/study-guides/2-chronicles/3/', ready: `document.querySelectorAll('.sg2-qs > li').length > 0 && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (document.querySelector('.sg2-map')) bad.push('a map is drawn, but the guide has none');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="y-eyes:"]')) bad.push('the chart row for our eyes are upon You is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 30) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 30');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 6) bad.push('the front page does not list 6 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 26) bad.push(front.querySelectorAll('.sg2-chart textarea').length + ' chart boxes on the front page, not 26');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 6 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 6 passages teaches');
    return bad; })()` });
// The thirteen-session Genesis guide retired 2026-12-21: old session 10 (Genesis 32-33) lands on part 2, session 6.
CHECKS.push({ name: 'Retired Genesis guide: an old session link goes to the new session', url: '/study-guides/genesis/#s-10', ready: `location.pathname === '/study-guides/genesis-12-50/6/' && document.readyState === 'complete'`,
  test: `document.querySelector('.sg2-title') && /Wrestling with God/.test(document.querySelector('.sg2-title').textContent) ? [] : ['the old link did not reach Genesis 12–50, session 6']` });
CHECKS.push({ name: 'Group guide, second shape: James, the map of the Dispersion and the leader\'s page', url: '/study-guides/james/1/', ready: `!!document.querySelector('.sg2-map svg') && performance.now() > 2000`,
  test: `(async () => { const bad = [], qs = document.querySelectorAll('.sg2-qs > li');
    if (qs.length < 8 || qs.length > 10) bad.push(qs.length + ' questions, not 8 to 10');
    if (![...document.querySelectorAll('.sg2-map__place text')].some((x) => x.textContent === 'Jerusalem')) bad.push('Jerusalem is not on the map');
    if (!document.querySelector('.sg2-chart textarea[data-cell^="d-trials:"]')) bad.push('the chart row for trials is not under its question');
    if (document.querySelectorAll('.sg2-passage .sg2-v').length !== 18) bad.push(document.querySelectorAll('.sg2-passage .sg2-v').length + ' verses in the passage, not 18');
    const front = new DOMParser().parseFromString(await (await fetch('../')).text(), 'text/html');
    if (front.querySelectorAll('.sg2-list a').length !== 7) bad.push('the front page does not list 7 sessions');
    if (front.querySelectorAll('.sg2-chart textarea').length !== 20) bad.push('the front page chart does not have 10 rows of 2');
    const ldr = new DOMParser().parseFromString(await (await fetch('../leader/')).text(), 'text/html');
    if (ldr.querySelectorAll('.sg2-lsession').length !== 7 || [...ldr.querySelectorAll('.sg2-lsession')].some((x) => !x.querySelector('.sg2-firm'))) bad.push('the leader\\'s page does not say what each of the 7 passages teaches');
    return bad; })()` });
// James was rebuilt at its own address 2026-12-21: an old one-page link (#s-3, all of chapter 2) lands on session 4.
CHECKS.push({ name: 'Rebuilt James guide: an old session link goes to the new session', url: '/study-guides/james/#s-3', ready: `location.pathname === '/study-guides/james/4/' && document.readyState === 'complete'`,
  test: `document.querySelector('.sg2-title') && /Faith That Works/.test(document.querySelector('.sg2-title').textContent) ? [] : ['the old link did not reach James, session 4']` });
// The whole-book Mark guide retired 2026-12-21 too: old session 6 (8:27-9:50) lands on part 2, session 1.
CHECKS.push({ name: 'Retired Mark guide: an old session link goes to the new session', url: '/study-guides/mark/#s-6', ready: `location.pathname === '/study-guides/mark-8-16/1/' && document.readyState === 'complete'`,
  test: `document.querySelector('.sg2-title') && /Who Do You Say I Am/.test(document.querySelector('.sg2-title').textContent) ? [] : ['the old link did not reach Mark 8–16, session 1']` });
// The whole-book John guide retired 2026-12-21: an old session link lands on the new session that begins its passage.
CHECKS.push({ name: 'Retired John guide: an old session link goes to the new session', url: '/study-guides/john/#s-9', ready: `location.pathname === '/study-guides/john-13-21/1/' && document.readyState === 'complete'`,
  test: `document.querySelector('.sg2-title') && /Love to the End/.test(document.querySelector('.sg2-title').textContent) ? [] : ['the old link did not reach John 13–21, session 1']` });
CHECKS.push({ name: 'Full Treatment: the key verse in full, and a print button', url: '/topics/romans/commentary.html', ready: `!!document.querySelector('.bk-hero__key-verse')`,
  test: `[...(/not ashamed of the gospel/.test(document.querySelector('.bk-hero__key-verse').textContent) ? [] : ['the key verse text is missing']), ...(document.querySelector('button.sg-print') ? [] : ['no print button'])]` });
for (const url of ['/ol/verse/?ref=John+1:1', '/ol/word/?s=G26', '/maps/timelapse/', '/study-guides/', '/study-guides/john-13-21/7/', '/study-guides/ephesians/', '/study-guides/psalms/', '/study-guides/psalms/2/', '/study-guides/romans-1-8/', '/study-guides/romans-1-8/4/', '/study-guides/sermon-on-the-mount/', '/study-guides/sermon-on-the-mount/3/', '/study-guides/john-1-12/', '/study-guides/john-1-12/5/', '/study-guides/john-1-12/leader/', '/study-guides/mark-8-16/', '/study-guides/mark-8-16/7/', '/study-guides/genesis-1-11/', '/study-guides/genesis-12-50/4/', '/study-guides/james/', '/study-guides/james/5/', '/study-guides/isaiah/', '/study-guides/isaiah/10/', '/study-guides/luke-1-9/', '/study-guides/luke-1-9/9/', '/study-guides/luke-9-24/', '/study-guides/luke-9-24/11/', '/study-guides/acts-1-12/', '/study-guides/acts-1-12/8/', '/study-guides/acts-13-28/', '/study-guides/acts-13-28/10/', '/study-guides/philippians/', '/study-guides/philippians/3/', '/study-guides/1-john/', '/study-guides/1-john/4/', '/study-guides/galatians/', '/study-guides/galatians/6/', '/study-guides/hebrews-1-7/', '/study-guides/hebrews-1-7/5/', '/study-guides/hebrews-8-13/', '/study-guides/hebrews-8-13/9/', '/study-guides/1-peter/', '/study-guides/1-peter/5/', '/study-guides/colossians/', '/study-guides/colossians/4/', '/study-guides/matthew-1-13/', '/study-guides/matthew-1-13/2/', '/study-guides/matthew-14-28/', '/study-guides/matthew-14-28/11/', '/study-guides/exodus-1-18/', '/study-guides/exodus-1-18/5/', '/study-guides/exodus-19-40/', '/study-guides/exodus-19-40/6/', '/study-guides/proverbs/', '/study-guides/proverbs/12/', '/study-guides/daniel/', '/study-guides/daniel/7/', '/study-guides/revelation/', '/study-guides/revelation/12/', '/study-guides/romans-9-16/', '/study-guides/romans-9-16/8/', '/study-guides/ruth/', '/study-guides/ruth/4/', '/study-guides/jonah/', '/study-guides/jonah/4/', '/study-guides/1-corinthians/', '/study-guides/1-corinthians/9/', '/study-guides/2-corinthians/', '/study-guides/2-corinthians/6/', '/study-guides/1-thessalonians/', '/study-guides/1-thessalonians/3/', '/study-guides/2-thessalonians/', '/study-guides/2-thessalonians/3/', '/study-guides/1-timothy/', '/study-guides/1-timothy/3/', '/study-guides/2-timothy/', '/study-guides/2-timothy/4/', '/study-guides/titus/', '/study-guides/titus/2/', '/study-guides/nehemiah/', '/study-guides/nehemiah/6/', '/study-guides/esther/', '/study-guides/esther/3/', '/study-guides/joshua/', '/study-guides/joshua/5/', '/study-guides/philemon/', '/study-guides/philemon/1/', '/study-guides/1-samuel/', '/study-guides/1-samuel/6/', '/study-guides/2-samuel/', '/study-guides/2-samuel/5/', '/study-guides/judges/', '/study-guides/judges/3/', '/study-guides/ezra/', '/study-guides/ezra/4/', '/study-guides/2-peter/', '/study-guides/2-peter/3/', '/study-guides/jude/', '/study-guides/jude/1/', '/study-guides/2-john/1/', '/study-guides/3-john/1/', '/study-guides/obadiah/1/', '/study-guides/habakkuk/', '/study-guides/habakkuk/3/', '/study-guides/haggai/', '/study-guides/haggai/2/', '/study-guides/joel/', '/study-guides/joel/2/', '/study-guides/nahum/2/', '/study-guides/zephaniah/3/', '/study-guides/malachi/', '/study-guides/malachi/3/', '/study-guides/lamentations/', '/study-guides/lamentations/3/', '/study-guides/amos/', '/study-guides/amos/1/', '/study-guides/micah/', '/study-guides/micah/1/', '/study-guides/job/', '/study-guides/job/4/', '/study-guides/ecclesiastes/', '/study-guides/ecclesiastes/2/', '/study-guides/song-of-songs/', '/study-guides/song-of-songs/5/', '/study-guides/hosea/', '/study-guides/hosea/5/', '/study-guides/zechariah/', '/study-guides/zechariah/4/', '/study-guides/1-kings/', '/study-guides/1-kings/5/', '/study-guides/2-kings/', '/study-guides/2-kings/3/', '/study-guides/jeremiah/', '/study-guides/jeremiah/7/', '/study-guides/ezekiel/', '/study-guides/ezekiel/6/', '/study-guides/deuteronomy/', '/study-guides/deuteronomy/3/', '/study-guides/leviticus/', '/study-guides/leviticus/4/', '/study-guides/numbers/', '/study-guides/numbers/5/', '/study-guides/1-chronicles/', '/study-guides/1-chronicles/5/', '/study-guides/2-chronicles/', '/study-guides/2-chronicles/3/'])
  CHECKS.push({ name: 'Site menu: ' + url, url, wide: true, ready: `document.readyState === 'complete' && performance.now() > 2500`,
    test: `(() => { const s = document.getElementById('site-sidebar'); return s && s.getBoundingClientRect().width > 100 && s.getBoundingClientRect().left >= 0 && document.documentElement.scrollWidth <= innerWidth ? [] : ['no site menu, or the page is too wide']; })()` });
// Passage Study scrolls up and down only: the closed side panel must not add a sideways scrollbar.
for (const phone of [false, true])
  CHECKS.push({ name: 'Passage Study, no sideways scrollbar' + (phone ? ' (phone)' : ''), url: '/study/passage/?ref=John+3', phone, wide: !phone,
    ready: `!!document.querySelector('.study-desk__main') && document.querySelector('.study-desk__main').scrollHeight > 1000`,
    test: `(() => { const bad = [], m = document.querySelector('.study-desk__main'), p = document.querySelector('.study-panel-main').getBoundingClientRect(), d = document.querySelector('.reader-study-desk').getBoundingClientRect();
      if (m.scrollWidth > m.clientWidth + 1 && !/hidden|clip/.test(getComputedStyle(m).overflowX)) bad.push('the study area scrolls sideways: ' + m.scrollWidth + ' of ' + m.clientWidth);
      if (d.top - p.top > 2 || p.bottom - d.bottom > 2 || Math.abs(p.bottom - innerHeight) > 2) bad.push('empty space around the panel: ' + Math.round(d.top - p.top) + 'px above, ' + Math.round(innerHeight - d.bottom) + 'px below');
      ${phone ? "if (getComputedStyle(document.querySelector('.site-sidebar')).boxShadow !== 'none') bad.push('the closed menu casts a shadow on the page');" : ''}
      return bad; })()` });
// Step 12: the same pages in light at computer size, where some failed only there.
for (const url of ['/compare/', '/history/', '/biblepedia/', '/library/read/acts-of-archelaus/', '/topics/prayer/', '/ol/word/?s=H430'])
  CHECKS.push({ name: 'Standard, light: ' + url, url, wide: true, ready: `document.readyState === 'complete' && !!document.querySelector('main') && performance.now() > 2500`, test: '[]' });
// The old workshop address only forwards (OL-DESK-PLAN Phase 4b, 2026-12-22): a word to the word page, a passage to the verse page.
for (const [from, path, search] of [['/translation/workshop/?s=G3056', '/ol/word/', '?s=G3056'], ['/translation/workshop/?ref=John+1:1', '/ol/verse/', '?ref=John+1:1'], ['/translation/workshop/', '/ol/word/', '']])
  CHECKS.push({ name: 'Old workshop address forwards: ' + from, url: from, ready: `location.pathname === '${path}' && document.readyState === 'complete'`,
    test: `decodeURIComponent(location.search.replace(/\\+/g, ' ')) === decodeURIComponent('${search}'.replace(/\\+/g, ' ')) ? [] : ['forwarded to ' + location.pathname + location.search]` });
// The verse page's Grammar tab sends a beginner to the course for the passage's language.
for (const [ref, course] of [['John+1:1', 'greek'], ['Genesis+1:1', 'hebrew'], ['Daniel+3:1', 'aramaic']])
  CHECKS.push({ name: 'Verse page, Grammar tab links the ' + course + ' course', url: '/ol/verse/?ref=' + ref, ready: `document.querySelectorAll('.sw-ptile[data-strongs]').length > 4`,
    test: `(async () => { document.querySelector('.sw-tab-btn[data-tab="grammar"]').click();
      for (let i = 0; i < 40 && !document.querySelector('.sw-grammar-course'); i++) await new Promise(d => setTimeout(d, 250));
      const a = document.querySelector('.sw-grammar-course a'); return a && a.getAttribute('href') === '/learn/${course}/' ? [] : ['the Grammar tab links ' + (a ? a.getAttribute('href') : 'no course')]; })()` });
// The word tooltip on the verse page: hidden until a word is pointed at, then just above that word.
CHECKS.push({ name: 'Verse page, word tooltip', url: '/ol/verse/?ref=John+1:1', phone: true, ready: `document.querySelectorAll('.sw-ptile[data-strongs]').length > 4`,
  test: `(async () => { const bad = [], tip = () => document.getElementById('sw-tile-tooltip'), shown = () => !!tip() && tip().getBoundingClientRect().width > 0;
    if (shown()) bad.push('an empty word tooltip shows before any word is pointed at');
    const tile = document.querySelectorAll('.sw-ptile[data-strongs]')[2]; tile.dispatchEvent(new MouseEvent('mouseenter')); await new Promise(d => setTimeout(d, 700));
    const t = tip()?.getBoundingClientRect(), w = tile.getBoundingClientRect();
    if (!shown()) bad.push('pointing at a word shows no tooltip'); else if (t.bottom > w.top + 1 || w.top - t.bottom > 30) bad.push('the tooltip is not just above the word: ' + Math.round(t.bottom) + ' / ' + Math.round(w.top));
    tile.dispatchEvent(new MouseEvent('mouseleave')); if (shown()) bad.push('the tooltip stays after the pointer leaves'); return bad; })()` });
// The Library opens by subject: prayer is one tap away and each reading leads to its chapter; the search and the old addresses work.
CHECKS.push({ name: 'Library: subjects and search', url: '/library/', ready: `document.readyState === 'complete' && !!window.BibleUI && performance.now() > 1500`,
  test: `(async () => { const bad = [], wait = (ms) => new Promise((r) => setTimeout(r, ms)), q = document.getElementById('lh-q'), ask = async (w) => { q.value = w; q.dispatchEvent(new Event('input')); for (let i = 0; i < 40 && !document.querySelector('#lh-found li, #lh-found > p:not(.sr-only)'); i++) await wait(100); await wait(400); return [...document.querySelectorAll('#lh-found li')].map((l) => l.textContent); };
    if (document.querySelectorAll('.lh-subject').length < 14) bad.push('fewer than 14 subjects');
    if (document.getElementById('browse').open) bad.push('the full list is open at the start');
    if (!/^Prayer/.test((await ask('prayer'))[0] || '')) bad.push('a search for prayer does not give the subject first');
    if (!(await ask('bunyan')).some((t) => /Pilgrim/.test(t))) bad.push('a search for bunyan does not give the Pilgrim');
    const page = new DOMParser().parseFromString(await (await fetch('/library/subjects/prayer/')).text(), 'text/html'), links = [...page.querySelectorAll('.lh-work__title a')];
    if (links.length < 4) bad.push('the prayer path has fewer than 4 readings');
    for (const a of links) if (!(await fetch(a.getAttribute('href'))).ok) bad.push('dead link ' + a.getAttribute('href'));
    return bad; })()` });
CHECKS.push({ name: 'Library: an old address opens the full list', url: '/library/?author=John+Bunyan', ready: `document.readyState === 'complete' && performance.now() > 2500`,
  test: `document.getElementById('browse').open ? [] : ['the full list stays closed']` });
// Biblepedia > Diagrams (biblepedia.js _dgList): three doors, By book, By subject and Explorers (David, 2026-12-23).
CHECKS.push({ name: 'Diagrams by book: 66 books, each to its page', url: '/biblepedia/?cat=diagrams&dv=books', ready: `document.querySelectorAll('.bp-dgx-bookdoor').length > 0`,
  test: `(() => { const bad = [], a = [...document.querySelectorAll('.bp-dgx-panel[data-v="books"]:not([hidden]) .bp-dgx-bookdoor')];
    if (a.length !== 66) bad.push(a.length + ' books shown');
    if (a[0]?.pathname !== '/biblepedia/books/genesis/' || a[65]?.pathname !== '/biblepedia/books/revelation/') bad.push('not Genesis to Revelation: ' + a[0]?.pathname);
    if (!document.querySelector('.bp-dgx-door[data-v="books"][aria-current="page"]')) bad.push('the By book door is not marked');
    return bad; })()` });
CHECKS.push({ name: 'Diagrams by subject: the hand-made drawings, without the book shapes and posters', url: '/biblepedia/?cat=diagrams', ready: `document.querySelectorAll('.bp-dgx-results .bp-dgx-item').length > 0`,
  test: `(async () => { const bad = [], items = () => [...document.querySelectorAll('.bp-dgx-results .bp-dgx-item')], secs = [...document.querySelectorAll('.bp-dgx-results .bp-dgx-section')].map(h => h.textContent);
    if (secs.join('|') !== 'The Bible story|Teaching|Words and passages') bad.push('sections: ' + secs.join('|'));
    if (items().some(a => /^(zoom|poster)-/.test(a.dataset.id))) bad.push('a book shape or poster is in the subject list');
    if (document.querySelectorAll('.bp-dgx-chip').length !== 7) bad.push(document.querySelectorAll('.bp-dgx-chip').length + ' chips, not All and six');
    const i = document.querySelector('.bp-dgx-search'); i.value = 'ruth'; i.dispatchEvent(new Event('input', { bubbles: true }));
    for (let n = 0; n < 50 && !items().some(a => a.dataset.id === 'zoom-ruth'); n++) await new Promise(r => setTimeout(r, 100));
    if (!items().some(a => a.dataset.id === 'zoom-ruth')) bad.push('a search does not find the shape of Ruth');
    if (!/[?&]dq=ruth/.test(location.search)) bad.push('the search is not in the address');
    return bad; })()` });
CHECKS.push({ name: 'Diagrams explorers: cross-references, people, maps', url: '/biblepedia/?cat=diagrams&dv=explore', ready: `document.querySelectorAll('.bp-dgx-tools a').length > 0`,
  test: `(() => { const h = [...document.querySelectorAll('.bp-dgx-panel:not([hidden]) .bp-dgx-tools a')].map(a => a.getAttribute('href')).join(' ');
    return (h + ' ').includes('/biblepedia/crossrefs/ ') && h.includes('d=people-network') && h.includes('/history/') ? [] : ['the explorers are ' + h]; })()` });
CHECKS.push({ name: 'Diagrams: an old ?cat=diagrams&d= link opens its drawing', url: '/biblepedia/?cat=diagrams&df=plan&d=tabernacle', ready: `!!document.querySelector('.bp-dgx-mount .bp-diagram')`,
  test: `(() => { const bad = [];
    if (!/tabernacle/i.test(document.querySelector('.bp-breadcrumb')?.textContent || '')) bad.push('the breadcrumb does not name the tabernacle');
    if (!document.querySelector('.bp-dgx-next[href*="d="]')) bad.push('no next drawing');
    if (!/df=place/.test(document.querySelector('.bp-dgx-back')?.getAttribute('href') || '')) bad.push('the old "plan" filter is not read as "Maps and buildings"');
    return bad; })()` });
CHECKS.push({ name: 'A book page lists its other drawings', url: '/biblepedia/books/ruth/', ready: `document.readyState === 'complete'`,
  test: `(() => { const a = [...document.querySelectorAll('#drawings .bk-ig-drawings a')];
    return a.length >= 2 && a.every(x => /cat=diagrams&db=Ruth&d=/.test(x.getAttribute('href'))) && !a.some(x => /d=(zoom|poster)-/.test(x.getAttribute('href'))) ? [] : ['Ruth lists ' + a.length + ' drawings: ' + a.slice(0, 2).map(x => x.getAttribute('href')).join(' ')]; })()` });
CHECKS.push({ name: 'Cross-references verse to verse: a verse of the second book lights its links back', url: '/biblepedia/crossrefs/isaiah/?ch=53&with=1peter&bch=2&bv=24',
  ready: `document.querySelectorAll('.xr-rows li').length > 0`,
  test: `(() => { const bad = [], st = document.querySelector('.xr-status').textContent;
    if (!st.includes('1 Peter 2:24')) bad.push('the status does not name 1 Peter 2:24: ' + st);
    if (!(document.querySelector('.xr-list h3')?.textContent || '').includes('1 Peter 2:24')) bad.push('the list does not open with 1 Peter 2:24');
    const refs = [...document.querySelectorAll('.xr-rows .ref')].map(a => a.textContent);
    if (!refs.includes('Isaiah 53:5')) bad.push('Isaiah 53:5 is not among its links: ' + refs.join(', '));
    if (!/[?&]bv=24/.test(location.search)) bad.push('the verse is not in the address');
    return bad; })()` });
CHECKS.push({ name: 'Cross-references: the explorer starts with the clearer links, and every link is one choice away', url: '/biblepedia/crossrefs/isaiah/?ch=53&v=5',
  ready: `document.querySelectorAll('.xr-rows li').length > 0`,
  test: `(async () => { const bad = [], rows = () => document.querySelectorAll('.xr-rows li').length;
    const clear = rows(), st = document.querySelector('.xr-status').textContent;
    if (!st.includes('clearer')) bad.push('the status does not say it shows the clearer links: ' + st);
    if (!document.querySelector('.xr-rows .xr-tier.is-2')) bad.push('no link is named Strong (1 Peter 2:24 should be)');
    const sel = document.querySelector('.xr-links-sel'); sel.value = 'all'; sel.dispatchEvent(new Event('change'));
    for (let n = 0; n < 50 && rows() <= clear; n++) await new Promise(r => setTimeout(r, 100));
    if (rows() <= clear) bad.push('every link shows no more than the clearer ones: ' + clear + ' and ' + rows());
    if (!/[?&]links=all/.test(location.search)) bad.push('the choice is not in the address');
    return bad; })()` });
// David 2026-12-24: with no verse chosen, each verse once, its links as chips that preview on hover (like the commentaries).
CHECKS.push({ name: 'Cross-references verse by verse: each verse once, its links as chips', url: '/biblepedia/crossrefs/genesis/?ch=3',
  ready: `document.querySelectorAll('.xr-g').length > 0`,
  test: `(() => { const bad = [], heads = [...document.querySelectorAll('.xr-g-head .ref')].map(a => a.textContent);
    if (new Set(heads).size !== heads.length) bad.push('a verse is written twice: ' + heads.join(', '));
    const g = [...document.querySelectorAll('.xr-g')].find(li => li.querySelector('.xr-g-head .ref')?.textContent === 'Genesis 3:15');
    if (!g) bad.push('Genesis 3:15 is not listed: ' + heads.join(', '));
    else if (![...g.querySelectorAll('.xr-chip')].some(c => c.dataset.ref === 'Romans 16:20')) bad.push('Romans 16:20 is not among the chips of Genesis 3:15');
    if (!document.querySelector('.xr-chips .xr-chip.is-2')) bad.push('no chip is a strong link');
    const c = document.querySelector('.xr-chips .xr-chip');
    if (c && !c._refWired) bad.push('the chips do not preview their verse');
    if (document.querySelector('.xr-rows')) bad.push('the one-row-per-link list is still shown');
    return bad; })()` });
// David 2026-12-24: the bottom can be just the Old or the New Testament.
CHECKS.push({ name: 'Cross-references to one Testament: only its books at the bottom', url: '/biblepedia/crossrefs/isaiah/?ch=53&with=nt',
  ready: `document.querySelectorAll('.xr-g').length > 0`,
  test: `(() => { const bad = [], st = document.querySelector('.xr-status').textContent;
    if (document.querySelector('.xr-b').value !== 'nt') bad.push('the menu does not show the New Testament');
    if (!st.includes('the New Testament')) bad.push('the status does not name the New Testament: ' + st);
    const refs = [...document.querySelectorAll('.xr-chips .xr-chip')].map(c => c.dataset.ref);
    const ot = refs.filter(r => /^(Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Psalms?|Isaiah|Jeremiah|Ezekiel|Daniel|Zechariah) /.test(r));
    if (ot.length) bad.push('Old Testament links shown: ' + ot.slice(0, 3).join(', '));
    if (!refs.includes('1 Peter 2:24')) bad.push('1 Peter 2:24 is not among the links');
    return bad; })()` });
// UX review 2026-12-24 (via B - Mgr): the shield's lists sit under the article's h2, and a drawing holding links is a group.
// UX review F5: an article's diagrams are drawn when the reader nears them, not while the page loads;
// a link to one drawing still opens at it.
// UX review F6: the built article has the script's #bp-article-body wrapper, so its text is the same size
// before and after the script; a regrown intro was a second, later largest paint (LCP).
CHECKS.push({ name: 'Biblepedia: the built article text keeps its size when the script takes over', url: '/biblepedia/trinity/',
  ready: `!!document.querySelector('#bp-article-body .bp-synthesis p') && !document.querySelector('.bp-loading-init')`,
  test: `fetch(location.pathname).then(r => r.text()).then(h => { const d = new DOMParser().parseFromString(h, 'text/html'), bad = [];
    if (!d.querySelector('.bp-article__main > #bp-article-body > .bp-synthesis')) bad.push('the built page has no #bp-article-body around the intro');
    if (document.querySelectorAll('.bp-synthesis').length !== 1) bad.push(document.querySelectorAll('.bp-synthesis').length + ' intros on the page');
    return bad; })` });
CHECKS.push({ name: 'Biblepedia: diagrams wait until the reader scrolls to them (phone)', phone: true, url: '/biblepedia/trinity/',
  ready: `!!document.querySelector('.bp-link-table') && document.readyState === 'complete'`,
  test: `new Promise((ok) => setTimeout(() => ok(document.querySelector('svg.bp-dg') ? ['a diagram was drawn before the reader scrolled to it'] : []), 2500))` });
CHECKS.push({ name: 'Biblepedia: a #diagram- link opens at its drawing', url: '/biblepedia/passion/#diagram-passion-week',
  ready: `!!document.getElementById('diagram-passion-week')`,
  test: `new Promise((ok) => setTimeout(() => { const t = document.getElementById('diagram-passion-week').getBoundingClientRect().top; ok(Math.abs(t) < 120 ? [] : ['the drawing is ' + Math.round(t) + ' px from the top']); }, 800))` });
CHECKS.push({ name: 'Trinity shield: h3 lists, and its links reachable inside the drawing', url: '/biblepedia/trinity/',
  // Article diagrams are drawn when the reader comes near them, so the check scrolls to them first.
  ready: `(document.querySelector('.bp-diagrams')?.nextElementSibling?.scrollIntoView(), !!document.querySelector('svg.bp-dg--shield'))`,
  test: `(() => { const bad = [];
    if (document.querySelector('.bp-shield-lists h4, h4.bp-shield-why')) bad.push('the shield lists still use h4');
    const s = [...document.querySelectorAll('svg.bp-dg')].filter(x => x.querySelector('a, [tabindex], [role="button"]') && x.getAttribute('role') === 'img');
    if (s.length) bad.push(s.length + ' drawings with links inside are still role=img');
    return bad; })()` });
// UX review 2026-12-23 (F1): Tab onto the sidebar search box must not open the search window, or keyboard users
// loop back to the page top and never reach the menu. A click or a typed key opens it.
CHECKS.push({ name: 'Keyboard: focus on the search box does not open the search window', url: '/biblepedia/paul/', ready: `document.readyState === 'complete' && !!window.BibleUI && performance.now() > 1500`,
  open: `document.querySelector('.sb-search__input').focus()`,
  test: `(() => { const qs = document.querySelector('.qs'); return qs && !qs.hidden ? ['focus alone opened the search window'] : (document.activeElement && document.activeElement.classList.contains('sb-search__input') ? [] : ['the search box lost focus']); })()` });
// (F2): a Library work's section menu is as wide as its longest title; it must not widen the page on a phone.
for (const url of ['/library/read/westminster-confession/', '/library/read/augustine-confessions/'])
  CHECKS.push({ name: 'Library reader fits a phone: ' + url, url, phone: true, ready: `!!document.querySelector('.lr-pager-select') && performance.now() > 2000`,
    test: `document.documentElement.scrollWidth > innerWidth + 1 ? ['the page is ' + document.documentElement.scrollWidth + ' px wide on a ' + innerWidth + ' px screen'] : []` });
// (Mockup B): the opening page says what the site is, offers four top tasks, and folds the disciplines.
CHECKS.push({ name: 'Opening page: what the site is, four top tasks, disciplines in one line', url: '/?classic=1', phone: true, ready: `!!document.querySelector('#daily-votd-content *') && /\\d/.test(document.getElementById('daily-tracker-count')?.textContent || '')`,
  test: `(() => { const bad = [], h1 = document.querySelector('main h1');
    if (!h1 || !/Read the Bible/.test(h1.textContent)) bad.push('the heading is ' + (h1 ? JSON.stringify(h1.textContent) : 'missing'));
    const t = document.querySelectorAll('.daily-tasks .daily-task'); if (t.length !== 4) bad.push(t.length + ' top tasks');
    else if (t[3].getBoundingClientRect().bottom > innerHeight) bad.push('the top tasks end below the first screen: ' + Math.round(t[3].getBoundingClientRect().bottom));
    const f = document.querySelector('details#daily-tracker-card'); if (!f || f.open) bad.push('the disciplines are not folded into one line');
    if (!/\\d+ \\/ 7/.test(document.getElementById('daily-tracker-count').textContent)) bad.push('the folded line does not count the disciplines');
    if (!/ · \\w+day \\d+ \\w+/.test(document.querySelector('#daily-votd-card .daily-card__title').textContent)) bad.push('the verse card does not carry the date');
    return bad; })()` });
// Refs and concepts B3: devotional text is plain and escaped, so daily.js tags its references at runtime (autoTagRefs).
CHECKS.push({ name: 'Devotional: Bible references in the text are links', url: '/?classic=1', ready: `!!document.querySelector('#daily-devot-content .daily-spurgeon-body p') && performance.now() > 2500`,
  test: `(() => { const b = document.querySelector('#daily-devot-content .daily-spurgeon-body');
    const plain = [...b.querySelectorAll('p')].map(p => { const c = p.cloneNode(true); c.querySelectorAll('a').forEach(a => a.remove()); return c.textContent; }).join(' ');
    const m = plain.match(/\\b(?:[1-3] )?(?:Genesis|Exodus|Psalm|Psalms|Isaiah|Jeremiah|Matthew|Mark|Luke|John|Acts|Romans|Hebrews|Revelation|Gen|Ex|Ps|Isa|Jer|Matt|Rom|Heb|Rev)\\.? \\d+:\\d+/);
    return m ? ['a reference left as plain text: ' + m[0]] : []; })()` });
// (Mockup C): on a phone a Library work starts with its text; the reading options open from "Aa".
CHECKS.push({ name: 'Library reader on a phone starts with the text, options under Aa', url: '/library/read/augustine-confessions/', phone: true, ready: `!!document.querySelector('.lr-pager-select') && !!document.querySelector('.nb-bar') && performance.now() > 2000`,
  test: `(() => { const bad = [], seen = (e) => e && e.getClientRects().length > 0;
    const aa = document.querySelector('.lr-aa-btn'), tc = document.querySelector('.lr-text-controls');
    if (!seen(aa)) return ['no Aa button'];
    if (aa.getBoundingClientRect().height < 43.5) bad.push('Aa is ' + Math.round(aa.getBoundingClientRect().height) + ' px tall');
    if (seen(tc) || seen(document.querySelector('.nb-bar'))) bad.push('the text size buttons or Save my place show before Aa is pressed');
    const p = document.querySelector('#lib-reader-content p'), top = p && p.getBoundingClientRect().top + scrollY;
    if (!top || top > 560) bad.push('the text starts ' + Math.round(top) + ' px down');
    aa.click();
    if (!seen(document.querySelector('.lr-text-controls')) || aa.getAttribute('aria-expanded') !== 'true') bad.push('Aa does not open the reading options');
    aa.click();
    return bad; })()` });
// (Mockup A): a quoted verse leads the search window, and Enter opens it in the reader.
CHECKS.push({ name: 'Search window: a quoted verse comes first, Enter opens it', url: '/about/', ready: `!!window.BibleUI && !!document.querySelector('.sb-search__input')`,
  open: `document.body.dispatchEvent(new KeyboardEvent('keydown', { key: '/', bubbles: true }))`,
  test: `(async () => { const bad = [];
    ${QS_TYPE}
    if (!await type('love is patient')) return ['no results for "love is patient" in 6 seconds'];
    const first = document.querySelector('.qs__row');
    if (!first || first.querySelector('.qs__kind').textContent !== 'Verse' || !/1 Corinthians 13:4/.test(first.textContent)) return ['"love is patient" does not lead with 1 Corinthians 13:4: ' + (first ? first.innerText.replace(/\\s+/g, ' ').slice(0, 80) : 'no rows')];
    if (!/^\\/read\\/\\?ref=1%20Corinthians%2013%3A4$/.test(first.querySelector('a').getAttribute('href'))) bad.push('the verse row goes to ' + first.querySelector('a').getAttribute('href'));
    if (document.querySelector('.qs__row--on') !== first) bad.push('the verse is not the row Enter opens');
    if (!await type('augustine') || document.querySelector('.qs__kind').textContent === 'Verse') bad.push('a single word shows a verse first');
    return bad; })()` });
// (Mockup E): the connections chip says "3 links" and is 28 px tall; adding it moves no line.
// The reader waits for red letters and the chips' counts before it first draws the chapter: the page starts those
// files itself (PassagePreload line), and each is fetched once.
// On a wide screen the side panel opens by default (mockup D): set before the first paint, not by the script once the
// chapter comes, which moved the whole reading column aside (layout shift 0.35 on a fresh visit).
CHECKS.push({ name: 'Reader, wide screen: the column does not jump when the chapter comes', url: '/read/?ref=John+3', wide: true, fresh: true,
  ready: `!!document.querySelector('.reader-verse') && document.readyState === 'complete' && performance.now() > 3000`,
  test: `new Promise((ok) => { let cls = 0; new PerformanceObserver((l) => l.getEntries().forEach((e) => { if (!e.hadRecentInput) cls += e.value; })).observe({ type: 'layout-shift', buffered: true });
    setTimeout(() => ok([...(cls > 0.05 ? ['layout shift ' + cls.toFixed(3)] : []), ...(document.querySelector('.reader-layout--notes-open') ? [] : ['the side panel is not open on a wide screen'])]), 300); })` });
CHECKS.push({ name: 'Compare: the rows come in together, without a jump (phone), one fetch per book', url: '/compare/?ref=John+3:16', phone: true, fresh: true,
  ready: `document.querySelectorAll('.cmp-row').length > 3 && !document.querySelector('.cmp-row__text--loading') && document.readyState === 'complete'`,
  test: `new Promise((ok) => { let cls = 0; new PerformanceObserver((l) => l.getEntries().forEach((e) => { if (!e.hadRecentInput) cls += e.value; })).observe({ type: 'layout-shift', buffered: true });
    setTimeout(() => { const n = {}; performance.getEntriesByType('resource').forEach((e) => { if (/\\/[A-Z0-9-]+\\/john\\.json$/.test(e.name)) n[e.name] = (n[e.name] || 0) + 1; });
      const dup = Object.keys(n).filter((k) => n[k] > 1);
      ok([...(cls > 0.05 ? ['layout shift ' + cls.toFixed(3)] : []), ...(Object.keys(n).length ? [] : ['no book file was seen']), ...dup.map((k) => k.replace(location.origin, '') + ' fetched ' + n[k] + ' times')]); }, 300); })` });
CHECKS.push({ name: 'Reader: the page starts the red-letter and chip-count files', url: '/read/?ref=John+3', fresh: true,
  ready: `!!document.querySelector('.reader-verse') && document.readyState === 'complete'`,
  test: `['/data/red-letter.json', '/data/red-letter/BSB.json', '/assets/echo-counts.json'].flatMap((u) => { const e = performance.getEntriesByName(location.origin + u);
    return e.length !== 1 ? [u + ' fetched ' + e.length + ' times'] : e[0].initiatorType !== 'link' ? [u + ' was started by ' + e[0].initiatorType + ', not the page'] : []; })` });
CHECKS.push({ name: 'Reader: connections chips say what they count, at a size to tap', url: '/read/?ref=John+3', phone: true, fresh: true, ready: `document.querySelectorAll('.reader-echo-marker').length > 3`,
  test: `(() => { const bad = [], m = [...document.querySelectorAll('.reader-echo-marker')];
    const txt = (e) => (e.querySelector('.reader-echo-marker__count') || e).textContent.trim(), odd = m.filter(e => !/^\\d+ links?$/.test(txt(e))); if (odd.length) bad.push(odd.length + ' chips do not say "N links": ' + txt(odd[0])); const named = m.filter(e => !(e.getAttribute('aria-label') || '').startsWith(txt(e))); if (named.length) bad.push(named.length + ' chips have a name that does not start with their words (WCAG 2.5.3): ' + named[0].getAttribute('aria-label'));
    const small = m.filter(e => e.getBoundingClientRect().height < 27.5); if (small.length) bad.push(small.length + ' chips under 28 px: ' + Math.round(small[0].getBoundingClientRect().height));
    return bad; })()` });
// (Mockup F): the exact title match leads the Biblepedia dropdown, above the Questions, and Enter opens it.
CHECKS.push({ name: 'Biblepedia search: the exact match first, Enter opens it', url: '/biblepedia/aaron/', ready: `!!document.querySelector('#bp-related-body .bp-related-item') && !!document.getElementById('bp-bar-q')`,
  test: `(async () => { const bad = [], i = document.getElementById('bp-bar-q');
    i.focus(); i.value = 'trinity'; i.dispatchEvent(new Event('input', { bubbles: true }));
    for (let n = 0; n < 100 && !(document.querySelector('.bp-bar .bp-search-dropdown') && !document.querySelector('.bp-drop-pending')); n++) await new Promise(r => setTimeout(r, 100));
    const first = document.querySelector('.bp-bar .bp-search-dropdown .bp-drop-item');
    if (!first || !first.matches('.bp-drop-item--best') || first.querySelector('.bp-drop-item__term').textContent !== 'Trinity') bad.push('the first result for "trinity" is not the Trinity article: ' + (first ? first.textContent.trim().slice(0, 60) : 'none'));
    i.form.requestSubmit();
    for (let n = 0; n < 60 && !/\\/biblepedia\\/trinity\\//.test(location.pathname); n++) await new Promise(r => setTimeout(r, 100));
    if (!/\\/biblepedia\\/trinity\\//.test(location.pathname)) bad.push('Enter on "trinity" went to ' + location.pathname + location.search);
    i.value = 'trin'; i.form.requestSubmit();
    for (let n = 0; n < 60 && !/q=trin/.test(location.search); n++) await new Promise(r => setTimeout(r, 100));
    if (!/q=trin/.test(location.search)) bad.push('Enter on "trin" did not open the results: ' + location.pathname + location.search);
    return bad; })()` });
// (Mockup G): offline has its own menu entry, opening the offline part of Settings; Download is 44 px and named, Remove apart from it.
CHECKS.push({ name: 'Use offline: menu entry opens the offline part of Settings, big named buttons', url: '/settings/#offline', phone: true,
  ready: `!!document.getElementById('grp-dl-lessons') && /page/.test(document.getElementById('grp-dl-lessons').closest('.set-grp').textContent)`,
  test: `(() => { const bad = [], a = document.querySelector('.site-sidebar a[href="/settings/#offline"]');
    if (!a || !/Use offline/.test(a.textContent)) bad.push('no "Use offline" menu entry');
    else if (a.getAttribute('aria-current') !== 'page') bad.push('"Use offline" is not marked as the current entry on /settings/#offline');
    const st = document.querySelector('.site-sidebar a[href="/settings/"]'); if (st && st.getAttribute('aria-current') === 'page') bad.push('Settings and Use offline are both marked current');
    const sec = document.getElementById('offline'); if (!sec) bad.push('no #offline section'); else if (Math.abs(sec.getBoundingClientRect().top) > 120) bad.push('#offline is not scrolled into view: ' + Math.round(sec.getBoundingClientRect().top));
    const dl = document.getElementById('grp-dl-lessons'), rm = document.getElementById('grp-rm-lessons');
    if (dl.getBoundingClientRect().height < 43.5) bad.push('Download is ' + Math.round(dl.getBoundingClientRect().height) + ' px tall');
    if (!/^(Download|Update|Stored) /.test(dl.getAttribute('aria-label') || '')) bad.push('Download has no name: ' + dl.getAttribute('aria-label'));
    if (!rm || rm.parentElement === dl.parentElement) bad.push('Remove sits beside Download');
    return bad; })()` });
// Opened only for the standard, in dark and at phone size; every page above is held to it as well, in light.
// Step 12 added one page of each kind the survey of 2026-12-20 found failing (compare to the light ones just below).
for (const url of ['/compare/?ref=John+3:16', '/history/', '/biblepedia/', '/biblepedia/trinity/', '/library/athanasius/', '/library/read/anna-comnena-alexiad/', '/topics/korahs-rebellion/', '/topics/prayer/', '/ol/word/?s=H430', '/read/?ref=John+3', '/library/', '/library/subjects/prayer/', '/library/subjects/sacraments/', '/library/read/?doc=augustine-confessions', '/study/passage/?ref=John+3', '/ol/verse/?ref=John+3:16', '/desk/', '/today/', '/discipline/', '/notes/', '/progress/', '/settings/',
  '/studies/', '/answers/actions-at-law/', '/biblepedia/sabbath/#verses', '/answers/', '/biblepedia/q/', '/biblepedia/q/trinity/', '/biblepedia/q/suicide/', '/biblepedia/q/women-pastors/', '/timeline/', '/about/', '/tour/', '/topics/romans/', '/topics/christology/', '/biblepedia/?a=capernaum', '/learn/greek/', '/learn/greek/#dog-and-bread', '/learn/hebrew/', '/learn/hebrew/#dog-and-bread', '/learn/aramaic/', '/learn/aramaic/#answered-and-said', '/start/', '/maps/timelapse/', '/study-guides/', '/study-guides/ephesians/', '/study-guides/john-13-21/7/', '/study-guides/mark-1-8/', '/study-guides/mark-1-8/5/', '/study-guides/mark-8-16/9/', '/study-guides/mark-8-16/leader/', '/study-guides/genesis-1-11/1/', '/study-guides/genesis-12-50/', '/study-guides/genesis-12-50/9/', '/study-guides/james/leader/', '/study-guides/john-1-12/', '/study-guides/john-1-12/5/', '/study-guides/john-1-12/11/', '/study-guides/john-1-12/leader/', '/study-guides/john-1-12/all/', '/study-guides/john-13-21/', '/study-guides/john-13-21/6/', '/study-guides/john-13-21/leader/'])
  CHECKS.push({ name: 'Dark, phone: ' + url, url, phone: true, dark: true, ready: `document.readyState === 'complete' && !!document.querySelector('main') && performance.now() > 2500`, test: '[]' });

/* ── Browser ───────────────────────────────────────────────── */
const exe = [process.env.CHROME_PATH, '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
  'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].find((p) => p && fs.existsSync(p));
if (!exe) { console.error('No Chrome found. Set CHROME_PATH.'); process.exit(1); }

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
// The test browser's folder is about 100 MB. Chrome goes on writing for a moment after it is told to stop, so wait for it, then try again.
const tidy = async () => {
  if (chrome.exitCode === null && chrome.signalCode === null) await Promise.race([new Promise((r) => chrome.once('exit', r)), sleep(5000)]);
  for (let i = 0; i < 20; i++) { try { fs.rmSync(profile, { recursive: true, force: true }); return; } catch { await sleep(500); } }
  console.log('The test browser\'s folder could not be removed: ' + profile);
};
// Chrome now and then fails to start on a CI runner (2026-12-22, one run in 200): try three times, each with a fresh folder.
let profile, chrome, port = 0;
tidyOnExit(() => ({ chrome, profile }));   // for the ways out that do not reach tidy()
for (let attempt = 1; attempt <= 3 && !port; attempt++) {
  if (chrome) { chrome.kill(); await tidy(); console.log(`Chrome did not start; trying again (${attempt} of 3).`); }
  profile = fs.mkdtempSync(path.join(os.tmpdir(), 'kbs-pages-'));
  chrome = spawn(exe, ['--headless=new', '--disable-gpu', '--no-sandbox', '--no-first-run', '--disable-extensions', '--disable-component-update', `--user-data-dir=${profile}`, '--remote-debugging-port=0', 'about:blank'], { stdio: 'ignore' });
  const portFile = path.join(profile, 'DevToolsActivePort');
  for (let i = 0; i < 120 && !port; i++) { await sleep(250); try { port = Number(fs.readFileSync(portFile, 'utf8').split('\n')[0]); } catch { /* not started yet */ } }
}
if (!port) { console.error('Chrome did not start.'); chrome.kill(); process.exit(1); }
const page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => { ws.onopen = r; });

let seq = 0, errors = [], outside = [], missing = [];
const waiting = new Map();
ws.onmessage = (e) => {
  const m = JSON.parse(e.data), p = m.params;
  if (m.id) { waiting.get(m.id)?.(m.result || {}); waiting.delete(m.id); return; }
  if (m.method === 'Runtime.exceptionThrown') errors.push(p.exceptionDetails.exception?.description?.split('\n')[0] || p.exceptionDetails.text);
  if (m.method === 'Runtime.consoleAPICalled' && p.type === 'error') errors.push(p.args.map((a) => a.value || a.description || '').join(' '));
  if (m.method === 'Network.requestWillBeSent' && /^https?:/.test(p.request.url) && !p.request.url.startsWith(SITE)) outside.push(new URL(p.request.url).host);
  if (m.method === 'Network.responseReceived' && p.response.status >= 400 && p.response.url.startsWith(SITE)) missing.push(p.response.status + ' ' + p.response.url.slice(SITE.length));
};
// A reply can be lost when the page changes under a question, so each one waits five seconds at most.
const send = (method, params = {}) => new Promise((r) => {
  const id = ++seq, late = setTimeout(() => { waiting.delete(id); r({}); }, 5000);
  waiting.set(id, (v) => { clearTimeout(late); r(v); });
  ws.send(JSON.stringify({ id, method, params }));
});
const run = async (expression) => {
  const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) return ['the check itself failed: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text).split('\n')[0]];
  return r.result?.value;
};
await send('Page.enable'); await send('Runtime.enable'); await send('Network.enable');
await send('Network.setBypassServiceWorker', { bypass: true });
await send('Page.addScriptToEvaluateOnNewDocument', { source: "try { localStorage.setItem('bsw_onboarded', '1'); } catch (e) {}" });
await send('Emulation.setDeviceMetricsOverride', { width: 1360, height: 900, deviceScaleFactor: 1, mobile: false });

// The pages are checked in several tabs at once (CHECK_PAGES_TABS, 4 unless set; 1 checks them one by one as before).
// Each tab is in a browser context of its own, so storage, cookies and the cache are never shared: pages checked side
// by side cannot see each other's settings. One connection to the browser itself makes them.
const TABS = Math.max(1, Number(process.env.CHECK_PAGES_TABS) || 4);
const browserWs = new WebSocket((await (await fetch(`http://127.0.0.1:${port}/json/version`)).json()).webSocketDebuggerUrl);
await new Promise((r) => { browserWs.onopen = r; });
let bseq = 0;
const bwaiting = new Map();
browserWs.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id) { bwaiting.get(m.id)?.(m.result || {}); bwaiting.delete(m.id); } };
const bsend = (method, params = {}) => new Promise((r) => { const id = ++bseq; bwaiting.set(id, r); browserWs.send(JSON.stringify({ id, method, params })); });
const openTab = async () => {
  const { browserContextId } = await bsend('Target.createBrowserContext');
  const { targetId } = await bsend('Target.createTarget', { url: 'about:blank', browserContextId });
  const tws = new WebSocket(`ws://127.0.0.1:${port}/devtools/page/${targetId}`);
  await new Promise((r) => { tws.onopen = r; });
  const st = { errors: [], outside: [], missing: [] }, tw = new Map();
  let n = 0;
  tws.onmessage = (e) => {
    const m = JSON.parse(e.data), p = m.params;
    if (m.id) { tw.get(m.id)?.(m.result || {}); tw.delete(m.id); return; }
    if (m.method === 'Runtime.exceptionThrown') st.errors.push(p.exceptionDetails.exception?.description?.split('\n')[0] || p.exceptionDetails.text);
    if (m.method === 'Runtime.consoleAPICalled' && p.type === 'error') st.errors.push(p.args.map((a) => a.value || a.description || '').join(' '));
    if (m.method === 'Network.requestWillBeSent' && /^https?:/.test(p.request.url) && !p.request.url.startsWith(SITE)) st.outside.push(new URL(p.request.url).host);
    if (m.method === 'Network.responseReceived' && p.response.status >= 400 && p.response.url.startsWith(SITE)) st.missing.push(p.response.status + ' ' + p.response.url.slice(SITE.length));
  };
  const tsend = (method, params = {}) => new Promise((r) => {
    const id = ++n, late = setTimeout(() => { tw.delete(id); r({}); }, 5000);
    tw.set(id, (v) => { clearTimeout(late); r(v); });
    tws.send(JSON.stringify({ id, method, params }));
  });
  const trun = async (expression) => {
    const r = await tsend('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) return ['the check itself failed: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text).split('\n')[0]];
    return r.result?.value;
  };
  await tsend('Page.enable'); await tsend('Runtime.enable'); await tsend('Network.enable');
  await tsend('Network.setBypassServiceWorker', { bypass: true });
  await tsend('Page.addScriptToEvaluateOnNewDocument', { source: "try { localStorage.setItem('bsw_onboarded', '1'); } catch (e) {}" });
  return { send: tsend, run: trun, st, ws: tws };
};

/* ── The search: how many real questions find a right answer in the first three results ──
   Every link in the results counts as one result, from the top. A verse is right when it falls inside a passage
   the list expects. A page is right when the list names it; a topic page (a Question, a topic or an article's Verses
   section, /biblepedia/<id>/#verses) must also show a right verse beside it.
   The "held-back" questions are never used to tune the search, so their score shows whether a change is general. */
const SEARCH_READ = `(() => { const out = document.getElementById('bsw-search-output'), h = []; if (!out) return null;
  const top = out.getBoundingClientRect().top;
  for (const e of out.querySelectorAll('a[data-ref], a[href]')) { if (e.closest('[hidden]') || !e.getClientRects().length || e.closest('.bsw-search-result__text, blockquote, .search-answers-more')) continue;
    if (e.dataset.ref) h.push({ ref: e.dataset.ref }); else { const u = new URL(e.href), q = u.searchParams;
      const id = q.get('entry') || q.get('strongs') || q.get('s') || q.get('doc') || u.pathname.split('/').filter(Boolean).pop();
      h.push({ page: id, topic: /^\\/(answers|biblepedia\\/q)\\//.test(u.pathname) || u.hash === '#verses' }); }
    if (h.length >= 12) break; }
  return { busy: !!out.querySelector('.omni-loading'), hits: h, text: out.innerText.length }; })()`;
async function measureSearch() {
  const qi = process.argv.indexOf('--questions'), qfile = qi > 0 ? process.argv[qi + 1] : 'tools/search-questions.json';
  const questions = JSON.parse(fs.readFileSync(path.join(ROOT, qfile), 'utf8'));
  const span = (r) => { const m = /^(.+) (\d+)(?::(\d+)(?:-(\d+))?)?/.exec(r.replace(/[\u2013\u2014]/g, '-').replace(/^Psalm /, 'Psalms ')); return m && { b: m[1], c: +m[2], a: +(m[3] || 1), z: +(m[4] || m[3] || 999) }; };
  const meets = (x, y) => x && y && x.b === y.b && x.c === y.c && x.a <= y.z && y.a <= x.z;
  await send('Page.navigate', { url: SITE + '/search/' });
  for (let i = 0; i < 40; i++) { await sleep(250); if (await run("document.readyState === 'complete' && !!document.getElementById('bsw-search-go')")) break; }
  await sleep(1000);
  const score = {}, lines = [];
  for (const q of questions) {
    await run(`(() => { document.getElementById('bsw-search-output').innerHTML = '<p class="omni-loading"></p>'; document.getElementById('bsw-search-input').value = ${JSON.stringify(q.q)}; document.getElementById('bsw-search-go').click(); })()`);
    let last = '', still = 0, r = null;
    for (let i = 0; i < 100 && still < 4; i++) { await sleep(150); r = await run(SEARCH_READ); const now = JSON.stringify(r); still = r && !r.busy && now === last ? still + 1 : 0; last = now; }
    const want = q.verses.map(span), hits = r?.hits || [];
    const okVerse = (h) => h.ref && want.some((w) => meets(w, span(h.ref)));
    const good = hits.map((h) => okVerse(h) || (!!h.page && q.pages.includes(h.page) && (!h.topic || hits.slice(0, 6).some(okVerse))));
    const at = good.indexOf(true) + 1;
    const s = (score[q.set] ||= { n: 0, top3: 0, verse5: 0, nothing: 0, rr: 0 });
    const vAt = hits.filter((h) => h.ref).slice(0, 10).findIndex(okVerse) + 1; s.rr += vAt ? 1 / vAt : 0;   // where the first right verse stands among the verses
    s.n++; s.top3 += at > 0 && at <= 3; s.verse5 += hits.slice(0, 8).filter((h) => h.ref).slice(0, 5).some(okVerse); s.nothing += !hits.length;
    if (process.argv.includes('--all') || !(at > 0 && at <= 3)) lines.push(`${at || '-'}\t${q.set}\t${q.q}\t${vAt || '-'}\t${hits.slice(0, 5).map((h) => h.ref || '[' + h.page + ']').join(', ')}`);
  }
  console.log(lines.join('\n'));
  for (const [k, s] of Object.entries(score)) console.log(`${k}: ${s.top3} of ${s.n} right in the first three results; ${s.verse5} show a right verse among the first five verses; ${s.nothing} find nothing; verse place ${(s.rr / s.n).toFixed(3)} (1 = the first verse is right)`);
  return Object.values(score).reduce((a, s) => a + s.top3, 0);
}
if (process.argv.includes('--search')) { console.log(`Total: ${await measureSearch()} right in the first three`); ws.close(); chrome.kill(); server.close(); await tidy(); process.exit(0); }

/* ── The whole site: questions whose answer is a page, not a verse ──
   tools/search-questions-site.json: Library works and passages, history events, map places, lessons, studies, Questions,
   articles found by their text, and the site's tools. Asked in the search window (whole site, as on /about/); right when
   one of the first three rows is a page the list names. A page is named by any of: its ?event= or ?doc=, its address,
   its address with #part, its last address part, or "title:" and its title (map places share one address). */
const SITE_LEAST = 61;   // of 64; 26 of 34 when first measured (2026-12-23); raise it when the search improves, never lower it to let a change through
async function measureSite() {
  const questions = JSON.parse(fs.readFileSync(path.join(ROOT, 'tools/search-questions-site.json'), 'utf8'));
  await send('Page.navigate', { url: SITE + '/about/' });
  for (let i = 0; i < 40; i++) { await sleep(250); if (await run("document.readyState === 'complete' && !!window.BibleUI")) break; }
  await sleep(800);
  const score = {}, lines = [];
  for (const q of questions) {
    const rows = await run(`(async () => {
      let qs = document.querySelector('.qs'); if (!qs || qs.hidden) { document.body.dispatchEvent(new KeyboardEvent('keydown', { key: '/', bubbles: true })); await new Promise(r => setTimeout(r, 400)); }
      const i = document.querySelector('.qs__input'); if (!i) return null;
      i.value = ${JSON.stringify(q.q)}; i.dispatchEvent(new Event('input'));
      for (let n = 0; n < 100; n++) { await new Promise(r => setTimeout(r, 100)); const l = document.querySelector('.qs__list'); if (l && l.dataset.q === ${JSON.stringify(q.q)}) break; }
      return [...document.querySelectorAll('.qs__row:not(.qs__row--go) a')].slice(0, 6).map(a => {
        const u = new URL(a.href), t = a.querySelector('.qs__title').textContent, last = u.pathname.split('/').filter(Boolean).pop() || '/';
        return { t, keys: [u.searchParams.get('event'), u.searchParams.get('doc'), u.pathname, u.pathname + u.hash, last, 'title:' + t.toLowerCase()].filter(Boolean) };
      }); })()`) || [];
    const at = rows.findIndex((r) => r.keys.some((k) => q.pages.includes(k))) + 1;
    const s = (score[q.set] ||= { n: 0, top3: 0 });
    s.n++; s.top3 += at > 0 && at <= 3;
    if (process.argv.includes('--all') || !(at > 0 && at <= 3)) lines.push(`${at || '-'}\t${q.set}\t${q.q}\t${rows.slice(0, 3).map((r) => r.t).join(' | ')}`);
  }
  console.log(lines.join('\n'));
  for (const [k, s] of Object.entries(score)) console.log(`${k}: ${s.top3} of ${s.n} right in the first three rows of the search window`);
  return { found: Object.values(score).reduce((a, s) => a + s.top3, 0), n: questions.length };
}
/* The same questions as a reader types them: cut short while typing (the last word 60% typed), and misspelt (two
   letters of the longest word swapped). Asked of site-search.js under Node against the built index, as the window asks. */
const SLIP_LEAST = { cut: 46, typo: 59 };   // of 52 and 62, 2026-12-23 (misspelt was 28 before slips were taken as such)
async function measureSlips() {
  const { createSiteSearch } = await import('../assets/js/site-search.js');
  const s = createSiteSearch((p) => JSON.parse(fs.readFileSync(path.join(DIST, 'assets', p.replace(/\?.*/, '')), 'utf8')));
  const questions = JSON.parse(fs.readFileSync(path.join(ROOT, 'tools/search-questions-site.json'), 'utf8'));
  const keys = (r) => { const u = new URL(r.url, 'http://x'), last = u.pathname.split('/').filter(Boolean).pop() || '/'; return [u.searchParams.get('event'), u.searchParams.get('doc'), u.pathname, u.pathname + u.hash, last, 'title:' + r.title.toLowerCase()].filter(Boolean); };
  const cut = (q) => { const w = q.split(' '), l = w[w.length - 1]; if (l.length < 5) return null; w[w.length - 1] = l.slice(0, Math.ceil(l.length * 0.6)); return w.join(' '); };
  const typo = (q) => { const w = q.split(' '); let i = 0; w.forEach((x, j) => { if (x.length > w[i].length) i = j; }); const x = w[i]; if (x.length < 5) return null; const k = Math.floor(x.length / 2); w[i] = x.slice(0, k) + x[k + 1] + x[k] + x.slice(k + 2); return w.join(' '); };
  const out = { cut: { n: 0, top3: 0, miss: [] }, typo: { n: 0, top3: 0, miss: [] } };
  for (const q of questions) for (const [k, text, typing] of [['cut', cut(q.q), true], ['typo', typo(q.q), false]]) {
    if (!text) continue;
    const rows = ((await s.search(text, { typing })) || []).slice(0, 6), at = rows.findIndex((r) => keys(r).some((x) => q.pages.includes(x))) + 1;
    out[k].n++; if (at > 0 && at <= 3) out[k].top3++; else out[k].miss.push(`${at || '-'}\t${text}\t${rows.slice(0, 3).map((r) => r.title.slice(0, 40)).join(' | ')}`);
  }
  return out;
}
/* Every row of the site index leads somewhere: its page is built, a ?a= article is in Biblepedia, a ?doc= work is in the
   Library. Search rows are not crawled, so a row could otherwise lead nowhere unseen (four Biblepedia rows did, 2026-12-23). */
async function checkSiteRows() {
  const B = path.join(DIST, 'assets/search-index/site'), head = JSON.parse(fs.readFileSync(path.join(B, 'head.json'), 'utf8'));
  const bp = new Set(JSON.parse(fs.readFileSync(path.join(ROOT, 'data/biblepedia/index.json'), 'utf8')).map((e) => e.id));
  const lib = new Set(JSON.parse(fs.readFileSync(path.join(ROOT, 'data/library/index.json'), 'utf8')).map((w) => w.id));
  const bad = [];
  for (const k of Object.keys(head.ranges)) {
    const f = JSON.parse(fs.readFileSync(path.join(B, 'd', k + '.json'), 'utf8'));
    const rows = f.d || f.l.flatMap((w) => w[2].map((t, i) => [t, '/library/read/?doc=' + w[0] + '&section=' + i]));
    for (const [t, u] of rows) {
      const x = new URL(u, 'http://x'), file = path.join(DIST, decodeURIComponent(x.pathname), x.pathname.endsWith('/') ? 'index.html' : '');
      const a = x.searchParams.get('a'), doc = x.searchParams.get('doc');
      if (!fs.existsSync(file) || (a && !bp.has(a)) || (doc && !lib.has(doc))) bad.push(`${t} → ${u}`);
    }
  }
  return bad;
}
if (process.argv.includes('--slips')) { const dead = await checkSiteRows(); console.log(`dead rows: ${dead.length}`, dead.slice(0, 10)); const r = await measureSlips(); for (const k in r) { console.log(r[k].miss.join('\n')); console.log(`${k}: ${r[k].top3} of ${r[k].n}`); } ws.close(); chrome.kill(); server.close(); await tidy(); process.exit(0); }
if (process.argv.includes('--site')) { const r = await measureSite(); console.log(`Total: ${r.found} of ${r.n}`); ws.close(); chrome.kill(); server.close(); await tidy(); process.exit(0); }

/* ── No note may be lost ──────────────────────────────────────
   Puts old notes in the browser the way earlier versions of the site stored them, then follows them through loading,
   a cleared localStorage, a full one, a backup and restore, a sync folder (a stand-in for it) and a browser with no database. */
async function checkMarks() {
  const bad = [], need = (ok, what) => { if (ok !== true) bad.push(what + ': ' + JSON.stringify(ok ?? null).slice(0, 300)); };
  const go = async (url, until) => { await send('Page.navigate', { url: 'about:blank' }); await sleep(200); await send('Page.navigate', { url: SITE + url });
    for (let i = 0; i < 80; i++) { await sleep(200); if (await run(until) === true) return; } bad.push('never ready: ' + url); };
  const pickWords = (sel) => `(() => { const p = ${sel}, w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT), t = []; while (w.nextNode()) t.push(w.currentNode);
    const r = document.createRange(), a = t.find(n => n.nodeValue.trim().length > 12), z = t.filter(n => n.nodeValue.trim()).pop(); r.setStart(a, a.nodeValue.search(/\\S/)); r.setEnd(z, Math.min(z.nodeValue.length, 60)); const s = getSelection(); s.removeAllRanges(); s.addRange(r); return s.toString(); })()`;
  const plainly = "const plain = s => s.replace(/\\s+/g, ' ').trim();";
  const IDLE = "!!document.querySelector('.nb-menu') && !!document.querySelector('.lr-section')";
  const paras = "[...document.querySelectorAll('.lr-section p, .lr-section div')].filter(p => !p.querySelector('p, div') && p.textContent.trim().length > 80)";

  // the Bible: part of two verses, in one version; another version keeps its own words; "Just read" shows none
  const V = "document.querySelectorAll('.reader-verse').length > 10 && !!document.querySelector('.nb-menu')";
  await go('/read/?ref=John+3&v=BSB', V); await run("localStorage.setItem('bsw_version', 'BSB')"); await go('/read/?ref=John+3&v=BSB', V); await sleep(800);
  await run(`(() => { const t = n => { const v = document.querySelector('.reader-verse[data-v="' + n + '"]'), w = document.createTreeWalker(v, NodeFilter.SHOW_TEXT); let x; while ((x = w.nextNode())) if (!x.parentElement.closest('sup') && x.nodeValue.trim().length > 6) return x; };
    const r = document.createRange(), a = t(16), z = t(17); r.setStart(a, 8); r.setEnd(z, 5); const s = getSelection(); s.removeAllRanges(); s.addRange(r); })()`); await sleep(500);
  await run("document.querySelector('.nb-dot--pink').click()"); await sleep(400);
  need(await run("(() => { const v = new Set([...document.querySelectorAll('mark.nb--pink')].map(m => m.closest('.reader-verse').dataset.v)); return [...v].join() === '16,17' || [...v]; })()"), 'Bible: words of John 3:16-17 are not marked');
  need(await run("(() => { const g = window.__m = document.querySelector('mark.nb--pink').dataset.nb; return /John 3:16.17/.test(document.getElementById('reader-panel-notes').textContent); })()"), 'Bible: the mark is not in the notes panel');
  const bibleMark = await run('window.__m');
  await go('/read/?ref=John+3&v=BSB#' + bibleMark, "!!document.querySelector('mark.nb--pink')"); await sleep(900);
  need(await run("(() => { const m = document.querySelector('mark.nb--pink').getBoundingClientRect(); return m.top > 0 && m.bottom < innerHeight; })()"), 'Bible: a link to a mark does not bring it into view');
  await run("localStorage.setItem('bsw_version', 'KJV')"); await go('/read/?ref=John+3&v=KJV', V); await sleep(900);
  need(await run("!document.querySelector('mark.nb') && !!document.querySelector('.reader-verse[data-v=\"16\"] .nb-elsewhere')"), 'Bible: in another version the verse number alone should show the mark');
  await run("localStorage.setItem('bsw_version', 'BSB'); localStorage.setItem('bsw_reader_mode', '1')"); await go('/read/?ref=John+3&v=BSB', V); await sleep(900);
  need(await run("document.body.classList.contains('bsw-reader-mode') && !document.querySelector('mark.nb')"), 'Bible: marks show in Just read'); await run("localStorage.removeItem('bsw_reader_mode')");

  // the two-version table: the BSB mark shows in the BSB column only; words chosen in the KJV column are marked in the KJV
  const T = "document.querySelectorAll('.reader-compare-cell--b[data-v]').length > 10 && !!document.querySelector('.nb-menu')";
  await run("localStorage.setItem('bsw_version', 'BSB'); localStorage.setItem('bsw_compare', 'KJV')"); await go('/read/?ref=John+3&v=BSB', T); await sleep(900);
  need(await run("(() => { const m = [...document.querySelectorAll('mark.nb--pink')].map(m => m.closest('.reader-compare-cell')); return m.length > 0 && m.every(c => c.classList.contains('reader-compare-cell--a')) && [...new Set(m.map(c => c.dataset.v))].join() === '16,17' || m.map(c => c && c.className + ' ' + c.dataset.v); })()"), 'Table: the BSB mark is not in the BSB column at 16-17');
  await run(`(() => { const v = document.querySelector('.reader-compare-cell--b[data-v="3"]'), w = document.createTreeWalker(v, NodeFilter.SHOW_TEXT); let x; while ((x = w.nextNode())) if (!x.parentElement.closest('sup') && x.nodeValue.trim().length > 20) break;
    const r = document.createRange(); r.setStart(x, 4); r.setEnd(x, 20); const s = getSelection(); s.removeAllRanges(); s.addRange(r); })()`); await sleep(500);
  need(await run("!document.querySelector('.nb-menu').hidden"), 'Table: the menu does not open on words in the second column');
  await run("document.querySelector('.nb-dot--green').click()"); await sleep(500);
  need(await run("(() => { const m = [...document.querySelectorAll('mark.nb--green')].map(m => m.closest('.reader-compare-cell')); return m.length > 0 && m.every(c => c.classList.contains('reader-compare-cell--b') && c.dataset.v === '3') || m.map(c => c && c.className); })()"), 'Table: words chosen in the KJV column are not marked there');
  await run("localStorage.setItem('bsw_version', 'KJV'); localStorage.setItem('bsw_compare', 'BSB')"); await go('/read/?ref=John+3&v=KJV', T); await sleep(900);
  need(await run("!!document.querySelector('.reader-compare-cell--a[data-v=\"3\"] mark.nb--green') && !!document.querySelector('.reader-compare-cell--b[data-v=\"16\"] mark.nb--pink') && !document.querySelector('.reader-compare-cell--a mark.nb--pink')"), 'Table: with the columns swapped each mark does not follow its version');
  await run("localStorage.removeItem('bsw_compare')"); await go('/read/?ref=John+3&v=KJV', V); await sleep(900);
  need(await run("!!document.querySelector('.reader-verse[data-v=\"3\"] mark.nb--green')"), 'Table: the mark made in the KJV column is not a KJV mark');
  // In the reader a tap on marked words opens the word popover, which offers the mark (it needs a real click, with a place).
  const at = await run("(() => { const m = document.querySelector('mark.nb--green'); m.scrollIntoView({ block: 'center' }); const r = m.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()");
  for (const type of ['mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type, x: at[0], y: at[1], button: 'left', clickCount: 1 });
  await sleep(800); await run("[...document.querySelectorAll('button, a')].find(b => b.offsetParent && /Your mark on these words/.test(b.textContent))?.click()"); await sleep(600);
  await run("[...document.querySelectorAll('.nb-ed .nb-menu__btn')].find(b => b.textContent === 'Remove')?.click()"); await sleep(600);
  need(await run("!document.querySelector('mark.nb--green')"), 'Table: the check could not remove its KJV mark');
  await run("localStorage.setItem('bsw_version', 'BSB')");

  // a work of many sections: mark words in the third section's second paragraph
  await go('/library/read/?doc=westminster-confession&section=2', IDLE);
  const said = await run(pickWords(paras + '[0]')); await sleep(500);
  need(await run("!document.querySelector('.nb-menu').hidden"), 'the menu does not open on a selection');
  await run("document.querySelector('.nb-dot--green').click()"); await sleep(300);
  need(await run(`(() => { ${plainly} const m = [...document.querySelectorAll('mark.nb--green')]; const got = plain(m.map(x => x.textContent).join('')), said = plain(${JSON.stringify(said)}); return got.length > 60 && got.slice(0, 40) === said.slice(0, 40) && said.length - got.length < 12 && got.includes(said.slice(-15).split(' ').slice(1, -1).join(' ')) || m.map(x => x.textContent); })()`), 'the marked words are not the chosen words');
  await run("document.querySelector('mark.nb').click()"); await sleep(200);
  await run("(() => { const t = document.querySelector('.nb-ed textarea'); t.value = 'a note from the check'; t.dispatchEvent(new Event('input')); document.querySelector('.nb-ed__x').click(); })()"); await sleep(400);
  need(await run("document.querySelector('#nb-here')?.textContent.includes('a note from the check')"), 'the note is not in the list beside the text');
  await run("document.getElementById('nb-place').click()"); await sleep(300);

  // the Bible's own notes beside it, then the notebook
  await go('/about/', "!!window.BibleUI");
  await run("localStorage.setItem('bsw_notes', JSON.stringify({ 'John 3:16': { highlight: 'yellow', note: '', tags: ['love'] } }))");
  await go('/notes/', "document.getElementById('nb-page')?.dataset.ready === '1'");
  const cards = "[...document.querySelectorAll('.nb-card')]";
  need(await run(cards + ".length === 4 || document.getElementById('nb-list').innerText"), 'My Study does not show the four things saved');
  need(await run(cards + ".some(c => /John 3:16/.test(c.textContent) && /#love/.test(c.textContent)) && " + cards + ".some(c => /Westminster/.test(c.textContent) && /a note from the check/.test(c.textContent))"), 'My Study lacks the verse in John or the words in the Library work');
  await run("(() => { const q = document.getElementById('nb-q'); q.value = 'note check'; q.dispatchEvent(new Event('input')); })()"); await sleep(400);
  need(await run(cards + ".length === 1"), 'searching the notes'); await run("document.getElementById('nb-clear').click()");
  await run("window.prompt = () => 'Lesson one'; document.querySelectorAll('.nb-card input[type=checkbox]').forEach(c => c.click()); (() => { const s = document.querySelector('.nb-pick select'); s.value = '+'; s.dispatchEvent(new Event('change')); })()"); await sleep(400);
  await run("(() => { const s = document.getElementById('nb-study'); s.selectedIndex = 1; s.dispatchEvent(new Event('change')); })()"); await sleep(300);
  const first = await run(cards + "[0].dataset.key"); await run("document.querySelector('.nb-card [aria-label=\"Move down\"]').click()"); await sleep(400);
  need(await run(`document.querySelector('.nb-study h2')?.textContent === 'Lesson one' && ${cards}.length === 4 && ${cards}[1].dataset.key === ${JSON.stringify(first)}`), 'a study, and moving a card in it');

  // the link in the notebook opens the work at the words, on another page of it
  const link = await run(cards + ".find(c => /a note from the check/.test(c.textContent)).querySelector('a').getAttribute('href')");
  await run("localStorage.setItem('bsw_lib_pos_westminster-confession', '5')");
  await go(link, "!!document.querySelector('mark.nb--green')"); await sleep(600);
  need(await run("(() => { const m = document.querySelector('mark.nb--green').getBoundingClientRect(); return m.top > 0 && m.bottom < innerHeight; })()"), 'the link does not bring the words into view');
  await run("document.querySelector('mark.nb--green').click()"); await sleep(200); await run("[...document.querySelectorAll('.nb-ed .nb-menu__btn')].find(b => b.textContent === 'Remove').click()"); await sleep(300);
  need(await run("!document.querySelector('mark.nb--green')"), 'removing a mark'); await run("document.querySelector('.nb-toast__btn').click()"); await sleep(300);
  need(await run("!!document.querySelector('mark.nb--green')"), 'undoing the removal');
  await run("new Promise(r => { localStorage.clear(); localStorage.setItem('bsw_onboarded', '1'); const q = indexedDB.deleteDatabase('kbs-notes'); q.onsuccess = q.onerror = q.onblocked = () => r(1); })");
  return bad;
}
async function checkNotes() {
  const bad = [], need = (ok, what) => { if (ok !== true) bad.push(what + (ok ? ': ' + JSON.stringify(ok).slice(0, 300) : '')); };
  const open = async (url) => { await send('Page.navigate', { url: 'about:blank' }); await sleep(200); await send('Page.navigate', { url: SITE + url });
    for (let i = 0; i < 60; i++) { await sleep(150); if (await run("document.readyState === 'complete' && !!window.BibleUI") === true) break; } await sleep(500); };
  const DBJS = "const db = await import('/assets/js/notes-db.js'); const store = await import('/assets/js/store.js'); await db.ready();";
  const at = (body) => run(`(async () => { ${DBJS} ${body} })()`);
  const OLD1 = { 'John 3:16': { highlight: 'green', note: 'first note', tags: ['love'] }, 'Psalms 23:1': { highlight: true }, 'Romans 8:28': { tags: ['hope'] } };
  const OLD2 = [{ id: 'n_1_0', bookId: 'john', ch: 1, v: 1, endCh: null, endV: null, display: 'John 1:1', text: 'in the beginning', created: 5, updated: 9 },
    { bookId: 'john', ch: 1, v: 14, endCh: 1, endV: 18, display: 'John 1:14–18', text: 'a note with no id', created: 5, updated: 5 }];
  const ALL = `const has = () => { const v = db.verses(), n = db.notes(), t = n.map(x => x.text); return (v['John 3:16']?.note === 'first note' && v['John 3:16'].highlight === 'green' && v['John 3:16'].tags[0] === 'love' && v['Psalms 23:1']?.highlight === true && v['Romans 8:28']?.tags[0] === 'hope'
    && ['in the beginning', 'a note with no id'].every(x => t.filter(y => y === x).length === 1) && n.length === 2) || { v, t }; };`;
  const MARK = `{ id: 'm_test1', what: 'highlight', src: { t: 'l', work: 'x', sec: 0 }, quote: 'some words', color: 'blue', note: 'on a work', tags: ['t'] }`;
  const wipe = `await new Promise(r => { const q = indexedDB.deleteDatabase('kbs-notes'); q.onsuccess = q.onerror = q.onblocked = r; }); localStorage.clear(); localStorage.setItem('bsw_onboarded', '1');`;

  await open('/about/');
  await run(`(async () => { ${wipe} localStorage.setItem('bsw_notes', ${JSON.stringify(JSON.stringify(OLD1))}); localStorage.setItem('bsw_notes_v2', ${JSON.stringify(JSON.stringify(OLD2))});
    localStorage.setItem('bsw_gratitude_test', '[{"id":"g1"}]'); })()`);
  await open('/about/');
  need(await at(ALL + 'return has();'), 'old notes are not all there after the first load');
  need(await at(`return JSON.stringify(JSON.parse(localStorage.getItem('bsw_notes'))) === ${JSON.stringify(JSON.stringify(OLD1))} || localStorage.getItem('bsw_notes');`), 'the old copy was changed by loading');
  need(await at(`return (await db.save(${MARK})) === true;`), 'a mark was not saved');
  await at(`localStorage.removeItem('bsw_notes'); localStorage.removeItem('bsw_notes_v2');`);
  await open('/about/');
  need(await at(ALL + `return has() === true && db.marks().length === 1 && !!localStorage.getItem('bsw_notes') && !localStorage.getItem('bsw_marks') || has();`), 'notes did not come back from the database after localStorage was cleared');

  // a full localStorage
  need(await at(`let s = 'x'.repeat(1 << 20), i = 0; for (; s.length > 8;) { try { localStorage.setItem('zz' + i++, s); } catch { s = s.slice(s.length / 2); } }
    const a = await db.save({ id: 'n_1_0', bookId: 'john', ch: 1, v: 1, display: 'John 1:1', text: 'longer '.repeat(3000) }), b = await db.save({ ...${MARK}, id: 'm_test2' }); return a === true && b === true;`), 'saving failed when localStorage was full');
  await open('/about/');
  need(await at(`return db.item('n_1_0').text.length === 21000 && db.marks().length === 2 && db.notes().length === 2 || { n: db.notes().length, m: db.marks().length, l: db.item('n_1_0').text.length };`), 'what was saved with localStorage full is gone after a reload');
  await at(`Object.keys(localStorage).filter(k => k.startsWith('zz')).forEach(k => localStorage.removeItem(k)); await db.save({ ...db.item('n_1_0'), text: 'in the beginning' }); await db.remove('m_test2');`);

  // backup, empty browser, restore, restore again, an older backup over a newer note
  need(await at(`window.name = JSON.stringify(await store.exportAll()); const b = JSON.parse(window.name); return b.marks.length === 1 && b.notes_v2.length === 2 && !!b.other.bsw_gratitude_test;`), 'the backup does not hold everything');
  const back = await run('window.name');
  await run(`(async () => { ${wipe} })()`); await open('/about/');
  need(await at(`return !db.notes().length && !db.marks().length && !Object.keys(db.verses()).length;`), 'the test browser was not empty before the restore');
  need(await at(ALL + `const b = ${back}; await store.importAll(b, { mode: 'merge' }); await store.importAll(b, { mode: 'merge' }); return has() === true && db.marks().length === 1 && localStorage.getItem('bsw_gratitude_test') === '[{"id":"g1"}]' || has();`), 'restoring a backup lost or doubled something');
  need(await at(`const b = ${back}; await new Promise(r => setTimeout(r, 5)); await db.save({ ...db.item('n_1_0'), text: 'newer words' }); await store.importAll(b, { mode: 'merge' }); const n = db.item('n_1_0');
    const ok = n.text === 'newer words' && n.earlier.join() === 'in the beginning'; await store.importAll(b, { mode: 'replace' }); return ok && db.item('n_1_0').text === 'in the beginning' && db.notes().length === 2 || n;`), 'an older backup over a newer note');
  await open('/about/');
  need(await at(ALL + 'return has() === true && db.marks().length === 1 || has();'), 'the restored notes are gone after a reload');
  need(await at(`await db.remove('m_test1'); return true;`), 'removing');
  await open('/about/');
  need(await at(`return db.marks().length === 0 || db.marks();`), 'a removed mark came back');
  await at(`await db.save(${MARK});`);

  // another tab
  need(await at(`const f = document.createElement('iframe'); f.src = '/about/?tab=2'; document.body.append(f); await new Promise(r => { f.onload = r; });
    f.contentWindow.eval("import('/assets/js/notes-db.js').then(d => d.save({ id: 'm_tab', what: 'snippet', quote: 'from the other tab' }))");
    for (let i = 0; i < 30 && !db.item('m_tab'); i++) await new Promise(r => setTimeout(r, 100)); const ok = db.item('m_tab')?.quote === 'from the other tab'; await db.remove('m_tab'); f.remove(); return ok;`), 'a note saved in another tab does not arrive');

  // A sync folder: a stand-in that keeps its one file in sessionStorage, like a folder another computer also writes to.
  const FOLDER = `(() => { const file = { name: 'kbs-study.json', getFile: async () => ({ text: async () => sessionStorage.getItem('folder') }),
      createWritable: async () => { let t = ''; return { write: async (x) => { t += x; }, close: async () => { sessionStorage.setItem('folder', t); } }; } };
    window.__kbsSyncFolder = { name: 'Test folder', queryPermission: async () => 'granted',
      getFileHandle: async (n, o) => { if (sessionStorage.getItem('folder') === null && !(o && o.create)) throw new DOMException('none', 'NotFoundError'); return file; } }; })()`;
  const fake = await send('Page.addScriptToEvaluateOnNewDocument', { source: FOLDER });
  const click = async (id, until) => { await run(`document.getElementById('${id}')?.click()`); for (let i = 0; i < 50; i++) { await sleep(200); if (await run(until) === true) return true; } return String(await run("document.getElementById('sync-status')?.textContent || document.getElementById('sync-body')?.textContent || 'no status'")); };
  const synced = "/^Synced/.test(document.getElementById('sync-status')?.textContent || '')";
  const inFile = (what) => run(`(sessionStorage.getItem('folder') || '').includes(${JSON.stringify(what)})`);
  await open('/settings/');
  await at(`localStorage.setItem('bsw_test_plan', 'kept here');`);
  need(await click('fs-choose', synced), 'sync folder: choosing a folder');
  need(await inFile('m_test1') && await inFile('kept here'), 'sync folder: the file lacks the mark or a plan');
  // another computer: its own browser, the same folder
  await at(wipe);
  await open('/settings/');
  await at(`await db.save({ id: 'm_local', what: 'snippet', quote: 'written here since', note: '' }); localStorage.setItem('bsw_theme_test', 'here');`);
  need(await click('fs-choose', "/^Synced/.test(document.getElementById('sync-status')?.textContent || '') || document.readyState !== 'complete'"), 'sync folder: choosing it on the other computer');
  for (let i = 0; i < 50; i++) { await sleep(200); if (await run("document.readyState === 'complete' && !!window.BibleUI && !!document.getElementById('fs-now')") === true) break; }
  await sleep(500);
  need(await at(ALL + `return has() === true && !!db.item('m_test1') && !!db.item('m_local') && localStorage.getItem('bsw_test_plan') === 'kept here' || { h: has(), m: db.marks().length, p: localStorage.getItem('bsw_test_plan') };`), 'sync folder: joining lost something');
  need(await inFile('written here since'), 'sync folder: the other computer\'s note is not in the file');
  // the first computer changes a plan in the file; this one changed nothing there, so it takes it
  await run(`(() => { const f = JSON.parse(sessionStorage.getItem('folder')); f.data.bsw_test_plan = 'changed there'; f.data.bsw_theme_test = 'there'; sessionStorage.setItem('folder', JSON.stringify(f)); })()`);
  await at(`localStorage.setItem('bsw_theme_test', 'changed here');`);
  await click('fs-now', "document.readyState !== 'complete' || " + synced);
  for (let i = 0; i < 50; i++) { await sleep(200); if (await run("document.readyState === 'complete' && !!window.BibleUI") === true) break; }
  await sleep(500);
  need(await run("localStorage.getItem('bsw_test_plan') === 'changed there' && localStorage.getItem('bsw_theme_test') === 'changed here' || [localStorage.getItem('bsw_test_plan'), localStorage.getItem('bsw_theme_test')]"), 'sync folder: a change on one side was lost');
  await at(`localStorage.removeItem('bsw_test_plan'); localStorage.removeItem('bsw_theme_test'); localStorage.removeItem('bsw_sync_folder'); sessionStorage.removeItem('folder');`);
  await send('Page.removeScriptToEvaluateOnNewDocument', { identifier: fake.identifier });

  // a browser that has no database, then has one again
  const none = await send('Page.addScriptToEvaluateOnNewDocument', { source: "Object.defineProperty(window, 'indexedDB', { value: undefined })" });
  await open('/about/');
  need(await at(ALL + `const ok = await db.save({ ...${MARK}, id: 'm_nodb' }); return has() === true && ok === true || has();`), 'without a database, notes are missing or a mark cannot be saved');
  await open('/about/');
  need(await at(`return db.item('m_nodb')?.quote === 'some words';`), 'without a database, a mark is gone after a reload');
  await send('Page.removeScriptToEvaluateOnNewDocument', { identifier: none.identifier });
  await open('/about/');
  need(await at(ALL + `return has() === true && !!db.item('m_nodb') && !!db.item('m_test1') && !localStorage.getItem('bsw_marks') || { h: has(), m: db.marks() };`), 'a mark saved without the database did not move into it');
  await run(`(async () => { ${wipe} })()`);
  return bad;
}

/* ── Step 4: from reading John 3 to a note in My Study, and the Desk's linked panels ─────────── */
const clearAll = "new Promise(r => { localStorage.clear(); localStorage.setItem('bsw_onboarded', '1'); sessionStorage.clear(); const q = indexedDB.deleteDatabase('kbs-notes'); q.onsuccess = q.onerror = q.onblocked = () => r(1); })";
async function checkStudyPath() {
  const bad = [], need = (ok, what) => { if (ok !== true) bad.push(what + (ok ? ': ' + JSON.stringify(ok).slice(0, 300) : '')); };
  const go = async (url, until) => { await send('Page.navigate', { url: 'about:blank' }); await sleep(200); await send('Page.navigate', { url: SITE + url });
    for (let i = 0; i < 80; i++) { await sleep(200); if (await run(until) === true) return true; } bad.push('never ready: ' + url); return false; };
  const wait = async (until) => { for (let i = 0; i < 50; i++) { await sleep(200); if (await run(until) === true) return true; } return String(await run(`(() => { try { return ${until}; } catch (e) { return e.message; } })()`)); };
  await go('/about/', '!!window.BibleUI'); await run(clearAll);
  await run("localStorage.setItem('bsw_study_notes_john_3', 'an old passage note')");     // as an earlier version kept it
  const BTN = "document.getElementById('reader-study-btn')";
  await go('/read/?ref=John+3', `!!${BTN} && document.querySelectorAll('.reader-verse').length > 10`);
  need(await run(`(() => { const b = ${BTN}, r = b.getBoundingClientRect(); return !b.closest('.reader-studytools-popover') && r.width > 0 && r.height >= 24 && /Study this chapter/.test(b.textContent) || b.outerHTML.slice(0, 120); })()`), 'the way to study the chapter is not a button in sight');
  await run(`${BTN}.click()`);
  need(await wait("!!document.getElementById('sd-notes-ta') && !document.getElementById('sd-notes-ta').disabled && document.getElementById('sd-notes-ta').value.includes('an old passage note')"), 'the old passage note is not in the notes box');
  need(await wait("localStorage.getItem('bsw_study_notes_john_3') === null"), 'the old copy of the note was not moved in');
  await run("document.getElementById('sd-to-notes').click()");
  need(await wait("document.activeElement && document.activeElement.id === 'sd-notes-ta'"), '"your notes" does not take the reader to the notes box');
  await run("(() => { const t = document.getElementById('sd-notes-ta'); t.value += '\\nBorn from above.'; t.dispatchEvent(new Event('input')); })()");
  need(await wait("/Saved in/.test(document.getElementById('sd-notes-said').textContent)"), 'writing a note does not say it was saved');
  // the side tabs name their tools in whole words, each inside its tab
  need(await wait("[...document.querySelectorAll('.study-rail__tab')].every(t => { const l = t.querySelector('.study-rail__label'), a = l.getBoundingClientRect(), b = t.getBoundingClientRect(); return a.left >= b.left && a.right <= b.right + 0.5 && a.height > 0; }) && /Commentary/.test(document.querySelector('.study-rail').textContent) && /Biblepedia/.test(document.querySelector('.study-rail').textContent) || [...document.querySelectorAll('.study-rail__label')].map(l => l.textContent)"), 'the side tabs are not whole words that fit their tabs');
  // key words lead with what this chapter is about, not the words every chapter uses
  need(await wait("(() => { const l = [...document.querySelectorAll('#sd-keywords .study-kw__lemma')].slice(0, 3).map(e => e.textContent); return l.includes('γεννάω') && l.includes('πιστεύω') && !l.includes('θεός') || l; })()"), 'John 3: the key words do not lead with born and believe');
  // the study path: seven stops; Observe asks its questions, puts them in the notes and is remembered for John 3
  need(await run("document.querySelectorAll('#sd-path .sp-step').length === 7 && /Read the whole chapter/.test(document.getElementById('sd-path').textContent) || document.getElementById('sd-path')?.textContent.slice(0, 200)"), 'the study path does not show seven stops, opening at Read');
  await run("document.querySelector('#sd-path .sp-step[data-step=\"1\"]').click()");
  need(await wait("document.querySelectorAll('#sd-path .sp-qs li').length === 4 && /Observe/.test(document.querySelector('#sd-path .sp-stop__name').textContent)"), 'the Observe stop does not show its questions');
  await run("document.getElementById('sd-path-add').click()");
  need(await wait("document.getElementById('sd-notes-ta').value.includes('What is repeated, contrasted or compared?') && document.getElementById('sd-notes-ta').value.includes('Born from above')"), 'the questions are not added to the notes, or the notes lost what was there');
  need(await wait("/Saved in/.test(document.getElementById('sd-notes-said').textContent)"), 'the notes with the questions are not saved');
  await run("document.querySelector('#sd-path .sp-act[data-act=\"sec:sd-outline\"]').click()");
  need(await wait("!document.getElementById('sd-outline').hidden"), 'the Outline button of the path does not open the outline');
  await go('/notes/', "document.getElementById('nb-page')?.dataset.ready === '1'");
  const card = "[...document.querySelectorAll('.nb-card')].find(c => /Born from above/.test(c.textContent))";
  need(await run(`!!${card} && /John 3/.test(${card}.textContent) && /panel=study/.test(${card}.querySelector('a[href*="/read/"]')?.getAttribute('href') || '') || document.getElementById('nb-list').innerText.slice(0, 300)`), 'the note is not in My Study as John 3, with a way back to the study panel');
  const back = await run(`${card}.querySelector('a[href*="/read/"]').getAttribute('href')`);
  await go(back, "!!document.getElementById('sd-notes-ta') && !document.getElementById('sd-notes-ta').disabled");
  need(await run("document.getElementById('sd-notes-ta').value.includes('Born from above') && localStorage.getItem('bsw_reader_comm_mode') !== '1' || document.getElementById('sd-notes-ta').value"), 'back from My Study: the note is not there, or the reader turned on other tools');
  need(await wait("/Observe/.test(document.querySelector('#sd-path .sp-stop__name')?.textContent || '')"), 'back at John 3: the study path does not open at the stop the reader left it');
  // a phone: the button is there and the notes box can be reached
  await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
  // the reader's bar is folded under Tools on a phone; the chip row at the chapter's head carries the way in
  const CHIP = "document.querySelector('.reader-rail__chip--study')";
  await go('/read/?ref=John+3', `!!${CHIP} && document.querySelectorAll('.reader-verse').length > 10`);
  need(await run(`(() => { const b = ${CHIP}, r = b.getBoundingClientRect(); return r.width > 0 && r.height >= 24 && r.right <= innerWidth && r.top < innerHeight || [r.width, r.height, r.right, r.top]; })()`), 'phone: the study chip is not in sight');
  await run(`${CHIP}.click()`); await sleep(400);
  need(await run(`${BTN}.getAttribute('aria-pressed') === 'true'`), 'phone: the study chip did not open Passage Study');
  need(await wait("[...document.querySelectorAll('.study-rail__tab')].every(t => { const l = t.querySelector('.study-rail__label'), a = l.getBoundingClientRect(), b = t.getBoundingClientRect(); return a.left >= b.left && a.right <= b.right + 0.5 && a.height > 0; }) && /Commentary/.test(document.querySelector('.study-rail').textContent) && /Biblepedia/.test(document.querySelector('.study-rail').textContent)"), 'phone: the side tabs do not fit');
  await run("document.getElementById('sd-to-notes')?.click()");
  need(await wait("(() => { const t = document.getElementById('sd-notes-ta'), r = t && t.getBoundingClientRect(); return !!r && r.width > 200 && r.top >= 0 && r.bottom <= innerHeight; })()"), 'phone: the notes box cannot be reached');
  await send('Emulation.clearDeviceMetricsOverride', {});
  await go('/about/', '!!window.BibleUI'); await run(clearAll);
  return bad;
}

// Step 4, improvement 3: the four layouts in the Desk's toolbar
async function checkReadyLayouts() {
  const bad = [], need = (ok, what) => { if (ok !== true) bad.push(what + (ok ? ': ' + JSON.stringify(ok).slice(0, 300) : '')); };
  const wait = async (until, n = 75) => { for (let i = 0; i < n; i++) { await sleep(200); if (await run(`(() => { try { return ${until}; } catch (e) { return false; } })()`) === true) return true; }
    return String(await run(`(() => { try { return JSON.stringify(${until}); } catch (e) { return e.message; } })()`)); };
  const paths = "[...document.querySelectorAll('.desk-panel iframe')].map(f => { try { return f.contentWindow.location.pathname; } catch (e) { return '?'; } }).sort().join(' ')";
  const linked = "[...document.querySelectorAll('.desk-panel')].filter(p => !p.querySelector('.desk-panel__btn--link').hidden).every(p => p.querySelector('.desk-panel__btn--link').getAttribute('aria-pressed') === 'true')";
  await send('Emulation.setDeviceMetricsOverride', { width: 1360, height: 900, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: SITE + '/about/' }); await sleep(1500); await run(clearAll);
  await run(`localStorage.setItem('bsw_history', JSON.stringify(['Romans 8', 'John 3']))`);
  await send('Page.navigate', { url: SITE + '/desk/' });
  need(await wait("document.querySelectorAll('.desk-ready__btn').length === 4"), 'the Desk does not offer four ready-made layouts');
  await run("document.querySelector('.desk-ready__btn[data-ready=\"word\"]').click()");
  need(await wait(`${paths} === '/ol/verse/ /ol/word/ /read/'`), 'Word study is not the Bible, the Word Dossier and the Original Language');
  need(await wait(linked), 'Word study: its panels are not linked');
  const bible = "[...document.querySelectorAll('.desk-panel iframe')].find(f => f.contentWindow.location.pathname === '/read/').contentWindow";
  need(await wait(`${bible}._readerNavState && ${bible}._readerNavState.bookId === 'romans' && ${bible}._readerNavState.ch === 8`), 'Word study: the Bible does not open at the last passage read');
  await run("document.getElementById('desk-layouts-btn').click()");
  need(await wait("document.querySelectorAll('.desk-lay-ready').length === 4"), 'the Layouts menu does not list the ready-made layouts');
  await run("document.querySelector('.desk-lay-ready[data-ready=\"sermon\"]').click()");
  need(await wait(`${paths} === '/notes/ /read/ /study/passage/'`), 'Sermon or lesson is not the Bible, Passage Study and My Notes');
  need(await wait("/Romans 8/.test([...document.querySelectorAll('.desk-panel iframe')].find(f => f.contentWindow.location.pathname.startsWith('/study/')).contentWindow.document.querySelector('.study-desk__ref')?.textContent || '')"), 'Sermon or lesson: Passage Study is not at the last passage read');
  await send('Page.navigate', { url: SITE + '/about/' }); await sleep(1200); await run(clearAll);
  await send('Emulation.clearDeviceMetricsOverride', {});
  return bad;
}

async function checkDesk() {
  const bad = [], need = (ok, what) => { if (ok !== true) bad.push(what + (ok ? ': ' + JSON.stringify(ok).slice(0, 300) : '')); };
  const P = (url, link) => ({ t: 'p', id: 'x', url, title: '', link });
  const tree = { t: 's', id: 'x', d: 'row', r: 0.5,
    a: { t: 's', id: 'x', d: 'col', r: 0.5, a: P('/read/?ref=John+3', true), b: P('/read/?ref=Genesis+1', true) },
    b: { t: 's', id: 'x', d: 'col', r: 0.4, a: P('/study/passage/?ref=Genesis+1', true),
         b: { t: 's', id: 'x', d: 'row', r: 0.5, a: P('/ol/word/', true), b: P('/maps/', true) } } };
  // the Desk shows one panel at a time below 900px wide, so this check runs on a computer-sized window
  await send('Emulation.setDeviceMetricsOverride', { width: 1360, height: 900, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: SITE + '/about/' }); await sleep(1500); await run(clearAll);
  await run(`localStorage.setItem('bsw_desk_layout_v1', ${JSON.stringify(JSON.stringify(tree))}); localStorage.setItem('bsw_desk_linkhint', '1')`);
  await send('Page.navigate', { url: SITE + '/desk/' });
  const F = (path) => `[...document.querySelectorAll('iframe')].find(f => { try { return f.contentWindow.location.pathname.startsWith('${path}'); } catch (e) { return false; } })`;
  const W = (path) => `${F(path)}.contentWindow`;
  const two = `[...document.querySelectorAll('iframe')].filter(f => { try { return f.contentWindow.location.pathname === '/read/'; } catch (e) { return false; } }).map(f => f.contentWindow)`;
  const wait = async (until, n = 75) => { for (let i = 0; i < n; i++) { await sleep(200); if (await run(`(() => { try { return ${until}; } catch (e) { return false; } })()`) === true) return true; }
    return String(await run(`(() => { try { return JSON.stringify(${until}); } catch (e) { return e.message; } })()`)); };
  need(await wait(`document.querySelectorAll('iframe').length === 5 && [...document.querySelectorAll('iframe')].every(f => f.contentDocument && f.contentDocument.readyState === 'complete' && (!['/read/', '/study/'].some(p => f.contentWindow.location.pathname.startsWith(p)) || !!f.contentWindow.BibleUI))`, 150), 'the Desk did not open its five panels');
  await sleep(2500);
  need(await wait(`${two}.every(w => w.document.querySelectorAll('.reader-verse').length > 10)`), 'a Bible panel on the Desk is empty');
  // linked Bible panels agree as the Desk opens, so either may lead. One goes to John 4: the other Bible panel,
  // Passage Study and the map follow
  await run(`(() => { const w = ${two}[0], i = w.document.getElementById('reader-lookup-input'); i.value = 'John 4'; w.document.getElementById('reader-lookup-btn').click(); })()`);
  need(await wait(`${two}.every(w => w._readerNavState && w._readerNavState.bookId === 'john' && w._readerNavState.ch === 4)`), 'a linked Bible panel did not follow to John 4');
  need(await wait(`/John 4/.test(${W('/study/')}.document.querySelector('.study-desk__ref')?.textContent || '') && /About John/.test(${W('/study/')}.document.getElementById('sd-book-btn')?.textContent || '')`), 'Passage Study did not follow the linked Bible to John 4');
  need(await wait(`${W('/maps/')}.document.querySelectorAll('path.leaflet-interactive[stroke="#c0392b"]').length > 0`), 'the linked map did not show the places of John 4');
  // a word from a linked panel opens in the linked Word Dossier
  // the message a word tap in a reader panel sends (desk-frame.js emitDeskWord; the built site renames that module)
  await run(`${two}[0].eval("parent.postMessage({ type: 'bsw-desk-word', code: 'G4102', lang: 'greek' }, location.origin)")`);
  need(await wait(`/πίστις/.test(${W('/ol/')}.document.body.innerText)`), 'the linked Word Dossier did not show the word sent to it');
  // a panel whose link is off does not follow
  await run(`(() => { const b = [...document.querySelectorAll('.desk-panel')].find(p => { const f = p.querySelector('iframe'); try { return f.contentWindow.location.pathname.startsWith('/study/'); } catch (e) { return false; } }).querySelector('.desk-panel__btn--link'); b.click(); })()`);
  await sleep(400);
  await run(`(() => { const w = ${two}[0], i = w.document.getElementById('reader-lookup-input'); i.value = 'John 5'; w.document.getElementById('reader-lookup-btn').click(); })()`);
  need(await wait(`${two}.every(w => w._readerNavState && w._readerNavState.ch === 5)`), 'the linked Bible panels did not go to John 5');
  await sleep(1500);
  need(await run(`/John 4/.test(${W('/study/')}.document.querySelector('.study-desk__ref')?.textContent || '') || ${W('/study/')}.document.querySelector('.study-desk__ref')?.textContent`), 'a panel whose link is off still followed');
  await send('Page.navigate', { url: SITE + '/about/' }); await sleep(1200); await run(clearAll);
  await send('Emulation.clearDeviceMetricsOverride', {});
  return bad;
}

// Offline (Step 12): once the site has been opened, pages already visited and the pages kept for offline open without a
// connection, a Bible chapter not yet read opens from the background download, a page downloaded on the Settings page opens,
// and a page never seen shows the offline page.
async function checkOffline() {
  const shell = fs.readFileSync(path.join(DIST, 'sw.js'), 'utf8').match(/var SHELL_URLS = \[([\s\S]*?)\];/)[1].match(/'\.\/[^']*'/g).map((u) => u.slice(3, -1)).filter(Boolean);
  const gone = shell.filter((u) => !fs.existsSync(path.join(DIST, u)) && !fs.existsSync(path.join(ROOT, u)));   // the deploy copies data/ and a few forwarding pages in from the repository
  const bad = gone.length ? ['the offline list names files that do not exist: ' + gone.slice(0, 6).join(', ')] : [], wait = async (until, n = 100) => { for (let i = 0; i < n; i++) { await sleep(250); if (await run(`(() => { try { return ${until}; } catch (e) { return false; } })()`) === true) return true; } return false; };
  const open = async (url, until, what) => { errors = []; await send('Page.navigate', { url: SITE + url }); if (!(await wait(`${until} && (${/q\/prayer/.test(url)} || !/^Offline/.test(document.title))`, 60))) bad.push(what + ' (' + url + '): ' + String(await run("document.title + ' · ' + document.body.innerText.slice(0, 120).replace(/\\s+/g, ' ')")) + (errors.length ? ' · errors: ' + [...new Set(errors)].slice(0, 3).join(' | ') : '')); };
  await send('Emulation.clearDeviceMetricsOverride', {});
  await send('Network.setBypassServiceWorker', { bypass: false });   // the other checks skip the offline helper; this one is about it
  await send('Page.navigate', { url: SITE + '/about/' }); await sleep(1200);
  await run(`Promise.all([navigator.serviceWorker.getRegistrations().then(r => Promise.all(r.map(x => x.unregister()))), caches.keys().then(k => Promise.all(k.map(x => caches.delete(x))))])`);
  await run(clearAll);
  await send('Page.navigate', { url: SITE + '/read/?ref=John+3' });
  if (!(await wait(`!!navigator.serviceWorker.controller && document.querySelectorAll('.reader-verse').length > 10`))) bad.push('the offline helper never took charge of the page');
  const kept = `caches.keys().then(k => Promise.all(k.map(x => caches.open(x).then(c => c.keys())))).then(a => { window._kc = a.flat().map(r => new URL(r.url).pathname); })`;
  if (!(await wait(`${kept} && (window._kc || []).includes('/discipline/index.html')`, 120))) bad.push('the pages kept for offline were not saved within 30 seconds');
  if (!(await wait(`${kept} && (window._kc || []).includes('/data/bible/BSB/john.json')`, 480))) bad.push('John in the BSB, the reader\'s Bible, was not in the background download within 2 minutes: ' + String(await run(`(window._kc || []).filter(p => p.startsWith('/data/bible/')).slice(0, 5).join(' ')`)));
  await open('/biblepedia/paul/', `document.querySelector('h1')?.textContent.trim() === 'Paul'`, 'an article did not open online');
  // the offline helper saves a page and its data after handing them over, and the heading is there before the script asks
  // for the article: go offline only once the page and every data file it read are saved (N - Bible Study saw a race, 2026-12-20)
  const saved = `${kept} && (window._kc || []).includes('/biblepedia/paul/') && performance.getEntriesByType('resource').filter((e) => e.name.includes('/data/') && e.responseStatus === 200).every((e) => window._kc.includes(new URL(e.name).pathname))`;
  if (!(await wait(`document.querySelectorAll('#bp-strongs, .bp-src-section').length > 0`, 80) && await wait(saved, 80))) bad.push('the article and its data were not saved for offline within 20 seconds');
  // the Settings page downloads a category, its pages too: the lessons, three pages never opened here
  await send('Page.navigate', { url: SITE + '/settings/' });
  if (!(await wait(`!!document.getElementById('grp-dl-lessons') && /page/.test(document.getElementById('grp-dl-lessons').closest('.set-grp').textContent)`, 60))) bad.push('the Settings page does not offer the lessons with their pages');
  else {
    await run(`document.getElementById('grp-dl-lessons').click()`);
    if (!(await wait(`document.getElementById('grp-dl-lessons').textContent === 'Stored'`, 240))) bad.push('downloading the lessons on the Settings page did not finish within a minute');
  }
  offline = true;
  try {
    await open('/learn/hebrew/', `!!document.querySelector('main h1')`, 'a page downloaded on the Settings page did not open offline');
    await open('/read/?ref=John+3', `document.querySelectorAll('.reader-verse').length > 10`, 'a chapter already read did not open offline');
    await open('/read/?ref=John+4', `document.querySelectorAll('.reader-verse').length > 10`, 'a chapter not yet read did not open offline');
    await open('/biblepedia/paul/', `document.querySelector('h1')?.textContent.trim() === 'Paul'`, 'an article already read did not open offline');
    await open('/discipline/?tab=journal', `!!document.querySelector('main h1')`, 'a page kept for offline did not open offline');
    await open('/biblepedia/q/prayer/', `/offline/i.test(document.body.innerText)`, 'a page never seen did not show the offline page');
  } finally { offline = false; }
  await send('Page.navigate', { url: SITE + '/about/' }); await sleep(1200);
  await run(`Promise.all([navigator.serviceWorker.getRegistrations().then(r => Promise.all(r.map(x => x.unregister()))), caches.keys().then(k => Promise.all(k.map(x => caches.delete(x))))])`);
  await send('Network.setBypassServiceWorker', { bypass: true });
  return bad;
}

async function reportNotes() {
  let n = 0;
  const only = process.argv.includes('--study');
  for (const [name, check] of [['Notes are never lost: loading, cleared and full storage, backup, restore, sync folder, no database', checkNotes], ['Marking words in the Bible and in a Library work, and My Study', checkMarks],
    ['From reading John 3 to a note in My Study, on a computer and a phone', checkStudyPath], ['The Desk: linked Bible panels, Passage Study, map and Word Dossier follow; an unlinked one does not', checkDesk],
    ['The Desk: ready-made layouts open at the last passage read, their panels linked', checkReadyLayouts]].slice(only ? 2 : 0)) {
    errors = []; const bad = await check(); if (errors.length) bad.push('script errors: ' + [...new Set(errors)].slice(0, 3).join(' | '));
    console.log((bad.length ? 'FAIL  ' : 'ok    ') + name); bad.forEach((b) => console.log('        ' + b)); n += bad.length ? 1 : 0;
  }
  return n;
}
async function reportOffline() { errors = []; const bad = await checkOffline(); console.log((bad.length ? 'FAIL  ' : 'ok    ') + 'Offline: pages read and pages kept open without a connection; a page never seen shows the offline page'); bad.forEach((b) => console.log('        ' + b)); return bad.length ? 1 : 0; }
if (process.argv.includes('--offline')) { const r = await reportOffline(); ws.close(); chrome.kill(); server.close(); await tidy(); process.exit(r); }
// Step 12: menus, dialogs and panels measured open, at phone size in dark and at computer size in light. Each must meet the
// standard and stay on the screen, starting from a reader's first visit (fresh: no settings left by earlier checks, such as Just read)
// (the phone Study Tools and Just read Aa menus once opened off its left edge). A closed drawer wholly off the screen is fine.
const OPEN_ALL = `(() => { document.querySelectorAll('details').forEach((d) => { d.open = true; }); document.querySelectorAll('main [aria-expanded="false"]').forEach((b) => b.click()); })()`;
const READER_TOOLS = "(async () => { const t = document.getElementById('reader-tools-btn'); if (t && t.getBoundingClientRect().width > 1 && t.getAttribute('aria-expanded') !== 'true') { t.click(); await new Promise(r => setTimeout(r, 600)); } ";
const ON_SCREEN = `(() => { const out = new Set(); for (const e of document.querySelectorAll('body *')) { const s = getComputedStyle(e); if (!/absolute|fixed/.test(s.position) || s.visibility === 'hidden' || !e.innerText || !e.innerText.trim()) continue;
  const r = e.getBoundingClientRect(); if (r.width > 1 && r.height > 1 && r.bottom > 0 && r.top < innerHeight && ((r.left < -1 && r.right > 1) || (r.right > innerWidth + 1 && r.left < innerWidth - 1))) out.add('.' + String(e.className).split(' ')[0] + ' ' + Math.round(r.left) + '..' + Math.round(r.right)); }
  return out.size ? ['off the screen: ' + [...out].slice(0, 4).join(', ')] : []; })()`;
for (const [what, url, ready, open, phoneOnly] of [
  ["site menu", "/read/?ref=John+3", "!!document.querySelector('#reader-results .reader-verse')", "(() => { const h = document.querySelector('.mobile-topbar__hamburger'); (h && h.getBoundingClientRect().width > 1 ? h : document.querySelector('.sidebar-tab')).click(); })()", true],
  ["site menu", "/biblepedia/paul/", "!!document.querySelector('.bp-article__title')", "(() => { const h = document.querySelector('.mobile-topbar__hamburger'); (h && h.getBoundingClientRect().width > 1 ? h : document.querySelector('.sidebar-tab')).click(); })()", true],
  ["reader tools bar", "/read/?ref=John+3", "!!document.querySelector('#reader-results .reader-verse')", READER_TOOLS + '})()'],
  ['reader view options in Just read', '/read/?ref=John+3', "!!document.getElementById('reader-mode-btn')", READER_TOOLS + "document.getElementById('reader-mode-btn').click(); await new Promise(r => setTimeout(r, 900)); document.getElementById('reader-view-btn').click(); })()", true],
  ["reader view options", "/read/?ref=John+3", "!!document.querySelector('#reader-results .reader-verse')", READER_TOOLS + "document.getElementById('reader-view-btn').click(); })()"],
  ["reader study tools", "/read/?ref=John+3", "!!document.querySelector('#reader-results .reader-verse')", READER_TOOLS + "document.getElementById('reader-studytools-btn').click(); })()"],
  ["reader connections", "/read/?ref=John+3", "!!document.querySelector('.reader-echo-marker')", "document.querySelector('.reader-echo-marker').click()"],
  ["reader word", "/read/?ref=John+3", "!!document.querySelector('#reader-results .term-link')", "document.querySelector('#reader-results .term-link').click()"],
  ["reader place", "/read/?ref=Acts+16", "!!document.querySelector('#reader-results .map-place')", "document.querySelector('#reader-results .map-place').click()"],
  ["reader other languages", "/read/?ref=John+3", "!!document.querySelector('#reader-results .reader-verse')", "(() => { const s = [...document.querySelectorAll('select')].find(s => [...s.options].some(o => /Other languages/.test(o.text))); s.value = [...s.options].find(o => /Other languages/.test(o.text)).value; s.dispatchEvent(new Event('change')); })()"],
  ["reader Biblical Illustrator", "/read/?ref=John+3", "!!document.querySelector('#reader-results .reader-verse') && [...document.querySelectorAll('button')].some(b => b.textContent === 'Biblical Illustrator')", "[...document.querySelectorAll('button')].find(b => b.textContent === 'Biblical Illustrator').click()"],
  ["all opened", "/biblepedia/paul/", "!!document.querySelector('.bp-src-section')", OPEN_ALL],
  ["all opened", "/answers/faith/", "!!document.querySelector('main h1')", OPEN_ALL],
  ["all opened", "/library/", "!!document.querySelector('main h1')", OPEN_ALL],
  ["all opened", "/ol/word/?s=G26", "!!document.querySelector('main h1')", OPEN_ALL],
  ["all opened", "/learn/hebrew/", "!!document.querySelector('main h1')", OPEN_ALL],
  ["all opened", "/settings/", "!!document.querySelector('main h1')", OPEN_ALL],
  ["all opened", "/library/westminster-confession/", "!!document.querySelector('main h1')", OPEN_ALL],
  ["tab plans", "/discipline/", "!!document.getElementById('disc-tab-plans')", "document.getElementById('disc-tab-plans').click()"],
  ["tab devotionals", "/discipline/", "!!document.getElementById('disc-tab-devotionals')", "document.getElementById('disc-tab-devotionals').click()"],
  ["tab memory", "/discipline/", "!!document.getElementById('disc-tab-memory')", "document.getElementById('disc-tab-memory').click()"],
  ["tab journal", "/discipline/", "!!document.getElementById('disc-tab-journal')", "document.getElementById('disc-tab-journal').click()"],
  ["tab worship", "/discipline/", "!!document.getElementById('disc-tab-worship')", "document.getElementById('disc-tab-worship').click()"],
  ["more menu", "/discipline/", "!!document.getElementById('disc-more-btn')", "document.getElementById('disc-more-btn').click()"],
  ["find bar", "/library/read/augustine-confessions/", "!!document.getElementById('lr-find-btn')", "document.getElementById('lr-find-btn').click()"],
]) for (const v of phoneOnly ? [{ phone: true, dark: true }, { phone: true }] : [{ phone: true, dark: true }, { wide: true }])
  CHECKS.push({ name: 'Opened, ' + (v.dark ? 'dark phone' : v.phone ? 'light phone' : 'light wide') + ': ' + what + ' on ' + url, url, ...v, open, fresh: true,
    ready: `document.readyState === 'complete' && performance.now() > 2500 && ${ready}`, test: ON_SCREEN });
// Step 12: pages of the big kinds that failed once (note signs under 11px).
for (const url of ['/library/westminster-larger-catechism/', '/library/read/westminster-confession/', '/library/read/'])
  for (const v of [{ phone: true, dark: true }, { wide: true }])
    CHECKS.push({ name: 'Standard, ' + (v.dark ? 'dark phone' : 'light') + ': ' + url, url, ...v, ready: `document.readyState === 'complete' && !!document.querySelector('main h1') && performance.now() > 2500`, test: '[]' });
const only = process.argv.includes('--only') ? new RegExp(process.argv[process.argv.indexOf('--only') + 1], 'i') : null;
if (only) CHECKS.splice(0, CHECKS.length, ...CHECKS.filter((c) => only.test(c.name)));
if (process.argv.includes('--notes') || process.argv.includes('--study')) { const r = await reportNotes(); ws.close(); chrome.kill(); server.close(); await tidy(); process.exit(r); }

let failed = 0;
// The test browser now and then drops a request (2 of 75 map pages, 2026-12-16), so a page that fails is opened once more
// and the line says so. A real fault fails both times.
// One page in one tab; its lines are returned, not printed, so the report keeps the order of CHECKS.
const checkPage = async (t, c) => {
  const lines = [];
  for (let attempt = 1; attempt <= 2; attempt++) {
    await t.send('Page.navigate', { url: 'about:blank' });
    await sleep(300);
    if (c.fresh) { await t.send('Page.navigate', { url: SITE + '/offline.html' }); await sleep(500); await t.run('localStorage.clear()'); }   // no settings left by earlier checks in this tab
    t.st.errors = []; t.st.outside = []; t.st.missing = [];
    await t.send(c.phone || c.wide ? 'Emulation.setDeviceMetricsOverride' : 'Emulation.clearDeviceMetricsOverride', c.phone ? { width: 390, height: 844, deviceScaleFactor: 1, mobile: true } : c.wide ? { width: 1366, height: 850, deviceScaleFactor: 1, mobile: false } : {});
    await t.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: c.dark ? 'dark' : 'light' }] });
    await t.send('Page.navigate', { url: SITE + c.url });
    let ok = false;
    for (let i = 0; i < 80 && !ok; i++) { await sleep(250);
      if (i % 12 === 11 && (await t.run('location.protocol')) === 'about:') await t.send('Page.navigate', { url: SITE + c.url });   // the browser dropped the request
      ok = (await t.run(c.ready)) === true;
    }
    const seen = ok ? '' : String(await t.run("location.pathname + location.search + ' · ' + document.readyState + ' · ' + document.body.innerText.slice(0, 160).replace(/\\s+/g, ' ')"));
    await sleep(600);
    let shut = []; if (ok && c.open) { const r = await t.run(c.open); if (Array.isArray(r) && r.length) shut = ['could not open it: ' + r]; await sleep(1500); }
    const bad = ok ? [...shut, ...(await t.run(STANDARD)) || [], ...(await t.run(c.test)) || []] : ['never finished loading (waited 20 seconds): ' + seen];
    if (t.st.errors.length) bad.push('script errors: ' + [...new Set(t.st.errors)].slice(0, 3).join(' | '));
    if (t.st.outside.length) bad.push('asks another server: ' + [...new Set(t.st.outside)].join(', '));
    if (t.st.missing.length) bad.push('missing files: ' + [...new Set(t.st.missing)].slice(0, 5).join(', '));
    if (bad.length && attempt === 1) { lines.push('again ' + c.name + ': ' + bad.join(' | ').slice(0, 200)); continue; }
    lines.push((bad.length ? 'FAIL  ' : 'ok    ') + c.name + (attempt === 2 ? ' (second try)' : ''));
    bad.forEach((b) => lines.push('        ' + b));
    return { lines, failed: bad.length ? 1 : 0 };
  }
};
// The search is measured in the first tab while the other tabs check the pages; the notes and offline checks wait for
// both, because the offline check stops the server.
await send('Emulation.clearDeviceMetricsOverride'); await send('Emulation.setEmulatedMedia', { features: [] });
const searchDone = only ? null : measureSearch();
const siteDone = only ? null : searchDone.then(() => measureSite());
const tabs = await Promise.all(Array.from({ length: TABS }, openTab));
const results = new Array(CHECKS.length);
let next = 0, shown = 0;
await Promise.all(tabs.map(async (t) => {
  for (let i = next++; i < CHECKS.length; i = next++) {
    results[i] = await checkPage(t, CHECKS[i]);
    for (; shown < CHECKS.length && results[shown]; shown++) { results[shown].lines.forEach((l) => console.log(l)); failed += results[shown].failed; }
  }
}));
tabs.forEach((t) => t.ws.close()); browserWs.close();
if (!only) {
  const found = await searchDone, good = found >= SEARCH_LEAST;
  console.log(`${good ? 'ok    ' : 'FAIL  '}Search: ${found} of 100 questions find a right answer in the first three results (at least ${SEARCH_LEAST})`);
  failed += good ? 0 : 1;
  const site = await siteDone, siteGood = site.found >= SITE_LEAST;
  console.log(`${siteGood ? 'ok    ' : 'FAIL  '}Search window: ${site.found} of ${site.n} whole-site questions find their page in the first three rows (at least ${SITE_LEAST})`);
  failed += siteGood ? 0 : 1;
  const deadRows = await checkSiteRows();
  console.log(`${deadRows.length ? 'FAIL  ' : 'ok    '}Every row of the site search leads to a page that exists`);
  if (deadRows.length) console.log(deadRows.slice(0, 10).map((m) => '        ' + m).join('\n'));
  failed += deadRows.length ? 1 : 0;
  const slips = await measureSlips();
  for (const [k, label] of [['cut', 'cut short while typing'], ['typo', 'misspelt']]) {
    const good = slips[k].top3 >= SLIP_LEAST[k];
    console.log(`${good ? 'ok    ' : 'FAIL  '}Search window: ${slips[k].top3} of ${slips[k].n} whole-site questions ${label} find their page in the first three rows (at least ${SLIP_LEAST[k]})`);
    if (!good) console.log(slips[k].miss.map((m) => '        ' + m).join('\n'));
    failed += good ? 0 : 1;
  }
}
if (!only) { failed += await reportNotes(); failed += await reportOffline(); }
ws.close(); chrome.kill(); server.close();
await tidy();
console.log(failed ? `\n${failed} of ${CHECKS.length} pages failed` : `\nAll ${CHECKS.length} pages pass`);
process.exit(failed ? 1 : 0);

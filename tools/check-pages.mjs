#!/usr/bin/env node
/**
 * Page check — opens key pages of the built site in a real browser and fails on faults that the
 * data and HTML checks cannot see: a map with no background, an empty word page, black words in red.
 *
 * Run after `npm run build`:   node tools/check-pages.mjs
 * Just serve the built site:   node tools/check-pages.mjs --serve [port]
 * Measure the search:          node tools/check-pages.mjs --search [--all]   (tools/search-questions.json)
 * The browser is Chrome or Edge from its usual place, or the program named in CHROME_PATH.
 *
 * CHANGE? Each entry in CHECKS is one page: `ready` is polled until true, then `test` must return an
 *   empty list of complaints. `phone: true` opens the page at phone size. Both run inside the page. Keep them about what a reader would notice.
 * VERIFY: block data/maps/base/base.json (rename it) and the map checks fail by name.
 */
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIST = path.join(ROOT, 'dist');
const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json',
  svg: 'image/svg+xml', webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', woff2: 'font/woff2', webmanifest: 'application/manifest+json', xml: 'application/xml', txt: 'text/plain' };

if (!fs.existsSync(DIST)) { console.error('dist/ not found — run `npm run build` first.'); process.exit(1); }

// dist/ holds the pages; data/ is deployed beside it and is read straight from the repository here.
const server = http.createServer((req, res) => {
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

const SEARCH_LEAST = 86;   // raise it when the search improves; never lower it to let a change through
const CHECKS = [
  { name: 'Search, a question', url: '/search/?q=should+christians+keep+the+sabbath', ready: `document.querySelectorAll('[data-explore-section="notes"] .omni-note').length > 0`,
    test: `(() => { const bad = [], open = [...document.querySelectorAll('[data-explore-section]')].filter(s => !s.hidden);
      if (!document.querySelector('.search-lead a[href="/answers/sabbath/"]')) bad.push('the Sabbath topic does not lead');
      if (open.some(s => !+s.dataset.n)) bad.push('a group that found nothing is shown');
      if (document.getElementById('bsw-search-input').clientWidth < 400) bad.push('the search box is too narrow for a question');
      return bad; })()` },
  { name: 'Search, a Greek word', url: '/search/?q=agape', ready: `!!document.querySelector('.bsw-search-result')`,
    test: `[...(document.querySelector('.search-lead a[href="/ol/word/?s=G26"]') ? [] : ['agape does not lead with the Greek word']), ...(/Exodus/.test(document.getElementById('bsw-search-output').textContent) ? ['agape was corrected to agate'] : [])]` },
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
  { name: 'Interlinear, John 1', url: '/read/?ref=John+1', ready: `(() => { const v = document.querySelector('.reader-verse[data-ch="1"][data-v="1"]'), b = document.getElementById('reader-interlinear-btn');
      if (v?.nextElementSibling?.querySelectorAll('.ri-tile').length > 4) return true;
      if (b && v && !window.__on) { window.__on = 1; if (b.getAttribute('aria-pressed') !== 'true') b.click(); } return false; })()`,
    test: `(() => { const bad = [], row = document.querySelector('.reader-verse[data-ch="1"][data-v="1"]').nextElementSibling, tiles = [...row.querySelectorAll('.ri-tile')];
      const greek = tiles.slice(0, 5).map(t => t.querySelector('.ri-tile__lemma').textContent).join(' ').normalize('NFC');
      if (greek !== 'Ἐν ἀρχῇ ἦν ὁ Λόγος'.normalize('NFC')) bad.push('John 1:1 does not begin as the Greek does: ' + greek);
      tiles[2].dispatchEvent(new MouseEvent('mouseenter')); const lit = document.querySelector('.ri-word-hl')?.textContent;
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
      if (!/called and commissioned by God/.test(document.getElementById('bp-article-body').textContent)) bad.push('our own article is missing'); return bad; })()` },
  { name: 'Biblepedia, a subject inside a larger article', url: '/biblepedia/?a=pentecost', ready: `!!document.querySelector('#bp-article-body details[open]')`,
    test: `/Pentecost/.test(document.querySelector('#bp-article-body details[open]').textContent) ? [] : ['the Pentecost section did not open']` },
  { name: 'Biblepedia place', url: '/biblepedia/?a=bethlehem', ready: `document.body.innerText.includes('Bethlehem') && (${MAP_READY})`, test: MAP_TEST },
  { name: 'Apocrypha', url: '/apocrypha/', ready: `!!document.querySelector('.apoc-chapter-title')`,
    test: `(() => { const t = document.querySelector('.apoc-chapter-title').textContent; return t === 'Tobit 1' ? [] : ['opens at ' + t + ', not at Tobit']; })()` },
  { name: 'Compare, John 3:16', url: '/compare/?ref=John+3:16', ready: `document.querySelectorAll('.cmp-row').length > 3`,
    test: `document.getElementById('site-sidebar')?.offsetWidth ? [] : ['the site menu is missing']` },
  { name: 'Reader on a phone', phone: true, url: '/read/?ref=1+Thessalonians+3', ready: `!!document.querySelector('.reader-verse') && !!document.querySelector('.reader-rail')`,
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

/* ── Browser ───────────────────────────────────────────────── */
const exe = [process.env.CHROME_PATH, '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
  'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].find((p) => p && fs.existsSync(p));
if (!exe) { console.error('No Chrome found. Set CHROME_PATH.'); process.exit(1); }

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'kbs-pages-'));
const chrome = spawn(exe, ['--headless=new', '--disable-gpu', '--no-sandbox', '--no-first-run', `--user-data-dir=${profile}`, '--remote-debugging-port=0', 'about:blank'], { stdio: 'ignore' });
const portFile = path.join(profile, 'DevToolsActivePort');
let port = 0;
for (let i = 0; i < 120 && !port; i++) { await sleep(250); try { port = Number(fs.readFileSync(portFile, 'utf8').split('\n')[0]); } catch { /* not started yet */ } }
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

/* ── The search: how many real questions find a right answer in the first three results ──
   Every link in the results counts as one result, from the top. A verse is right when it falls inside a passage
   the list expects. A page is right when the list names it; a topic page must also show a right verse beside it.
   The "held-back" questions are never used to tune the search, so their score shows whether a change is general. */
const SEARCH_READ = `(() => { const out = document.getElementById('bsw-search-output'), h = []; if (!out) return null;
  const top = out.getBoundingClientRect().top;
  for (const e of out.querySelectorAll('a[data-ref], a[href]')) { if (e.closest('[hidden]') || !e.getClientRects().length || e.closest('.bsw-search-result__text, blockquote, .search-answers-more')) continue;
    if (e.dataset.ref) h.push({ ref: e.dataset.ref }); else { const u = new URL(e.href), q = u.searchParams;
      const id = q.get('entry') || q.get('strongs') || q.get('s') || q.get('doc') || u.pathname.split('/').filter(Boolean).pop();
      h.push({ page: id, topic: u.pathname.startsWith('/answers/') }); }
    if (h.length >= 12) break; }
  return { busy: !!out.querySelector('.omni-loading'), hits: h, text: out.innerText.length }; })()`;
async function measureSearch() {
  const questions = JSON.parse(fs.readFileSync(path.join(ROOT, 'tools/search-questions.json'), 'utf8'));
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
    const s = (score[q.set] ||= { n: 0, top3: 0, verse5: 0, nothing: 0 });
    s.n++; s.top3 += at > 0 && at <= 3; s.verse5 += hits.slice(0, 8).filter((h) => h.ref).slice(0, 5).some(okVerse); s.nothing += !hits.length;
    if (process.argv.includes('--all') || !(at > 0 && at <= 3)) lines.push(`${at || '-'}\t${q.set}\t${q.q}\t${hits.slice(0, 5).map((h) => h.ref || '[' + h.page + ']').join(', ')}`);
  }
  console.log(lines.join('\n'));
  for (const [k, s] of Object.entries(score)) console.log(`${k}: ${s.top3} of ${s.n} right in the first three results; ${s.verse5} show a right verse among the first five verses; ${s.nothing} find nothing`);
  return Object.values(score).reduce((a, s) => a + s.top3, 0);
}
if (process.argv.includes('--search')) { console.log(`Total: ${await measureSearch()} of 100`); ws.close(); chrome.kill(); server.close(); process.exit(0); }

let failed = 0;
// The test browser now and then drops a request (2 of 75 map pages, 2026-12-16), so a page that fails is opened once more
// and the line says so. A real fault fails both times.
for (const c of CHECKS) for (let attempt = 1; attempt <= 2; attempt++) {
  await send('Page.navigate', { url: 'about:blank' });
  await sleep(300);
  errors = []; outside = []; missing = [];
  await send(c.phone ? 'Emulation.setDeviceMetricsOverride' : 'Emulation.clearDeviceMetricsOverride', c.phone ? { width: 390, height: 844, deviceScaleFactor: 1, mobile: true } : {});
  await send('Page.navigate', { url: SITE + c.url });
  let ok = false;
  for (let i = 0; i < 80 && !ok; i++) { await sleep(250);
    if (i % 12 === 11 && (await run('location.protocol')) === 'about:') await send('Page.navigate', { url: SITE + c.url });   // the browser dropped the request
    ok = (await run(c.ready)) === true;
  }
  const seen = ok ? '' : String(await run("location.pathname + location.search + ' · ' + document.readyState + ' · ' + document.body.innerText.slice(0, 160).replace(/\\s+/g, ' ')"));
  await sleep(600);
  const bad = ok ? [...(await run(c.test)) || []] : ['never finished loading (waited 20 seconds): ' + seen];
  if (errors.length) bad.push('script errors: ' + [...new Set(errors)].slice(0, 3).join(' | '));
  if (outside.length) bad.push('asks another server: ' + [...new Set(outside)].join(', '));
  if (missing.length) bad.push('missing files: ' + [...new Set(missing)].slice(0, 5).join(', '));
  if (bad.length && attempt === 1) { console.log('again ' + c.name + ': ' + bad.join(' | ').slice(0, 200)); continue; }
  console.log((bad.length ? 'FAIL  ' : 'ok    ') + c.name + (attempt === 2 ? ' (second try)' : ''));
  bad.forEach((b) => console.log('        ' + b));
  failed += bad.length ? 1 : 0;
  break;
}
await send('Emulation.clearDeviceMetricsOverride');
{
  const found = await measureSearch(), good = found >= SEARCH_LEAST;
  console.log(`${good ? 'ok    ' : 'FAIL  '}Search: ${found} of 100 questions find a right answer in the first three results (at least ${SEARCH_LEAST})`);
  failed += good ? 0 : 1;
}
ws.close(); chrome.kill(); server.close();
await sleep(500); try { fs.rmSync(profile, { recursive: true, force: true }); } catch { /* Chrome may still hold it; it is a temporary folder */ }
console.log(failed ? `\n${failed} of ${CHECKS.length} pages failed` : `\nAll ${CHECKS.length} pages pass`);
process.exit(failed ? 1 : 0);

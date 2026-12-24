/* build-site-index.mjs — one search index for the whole site (docs/plans/search-site-wide.md, step 2).
 *
 * Every answer, topic page, Biblepedia article, Library section, study, history event, place, lesson and tool page
 * becomes one document: a kind, a title, an address, and a short description. One word index covers them all.
 * The Bible's verses, the commentary and the Greek and Hebrew words keep their own index (build-search-index.mjs).
 *
 * Output: dist/assets/search-index/site/
 *   head.json        { kinds: {code: [label, plural]}, works: [title…], ranges: {code: [first id, count]},
 *                      split: [every prefix whose word piece was cut again] }: small, read first by every search
 *   d/<code>.json    one kind's documents, ids first … first+count-1: { d: [[title, address, work?, names?], …] }
 *                    (d/l.json, the Library's sections, by work instead: { l: [[work id, work?, [titles…]], …] }); a
 *                    site page's names are the phrases of its description, matched whole or as their start.
 *                    The documents are sorted by kind, so a search kept to some kinds reads only theirs
 *                    (Biblepedia's a + b: about 45 KB compressed of the whole site's 220).
 *   ds/<n>.json      the descriptions of documents n*100 … n*100+99: { d: [text…] }; a window of results reads
 *                    a few of these small files, not the 40-60 KB blocks of 1,000 they were.
 *   Every file has _v, the build's stamp.
 *   w/<pp>.json      word → [how many documents have it, id, weight, Δid, weight, …] for the words beginning pp;
 *                    a large piece is cut again by the next letter (w/<ppp>.json, w/<pppp>.json …), as head.json's split lists.
 * Words are stemmed with stemWord (search-index.js), so a query's forms meet the text's. A word keeps only its
 * best TOP documents: enough to find any document by its own words, and no piece grows large.
 *
 * Run by tools/build-assets.mjs after the pages are built (it reads dist/ for the pages that carry their text).
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { stemWord, wordsOf } from '../assets/js/search-index.js';
import { STOP } from '../assets/js/search-words.js';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIST = path.join(ROOT, 'dist');
const OUT = path.join(DIST, 'assets/search-index/site');
const read = (p) => JSON.parse(fs.readFileSync(path.join(ROOT, p), 'utf8'));
const TOP = 120, SPLIT_AT = 60 * 1024;
// Every file carries the build's stamp (_v), so site-search.js can tell a piece cached from an older build (the service
// worker answers .json from its cache first and refreshes it behind) and fetch the current one instead.
const V = Date.now();

// kind code → [label, plural]. The code is stored with each document; site-search.js holds the same list.
const KINDS = {
  a: ['Question', 'Questions'], t: ['Topic', 'Topics'], b: ['Biblepedia', 'Biblepedia'], w: ['Library work', 'Library'],
  l: ['Library', 'Library'], s: ['Study', 'Studies'], e: ['History', 'History'], p: ['Place', 'Places'],
  g: ['Lesson', 'Lessons'], x: ['Page', 'Site pages'],
};

const docs = [];   // { k, t, u, work?, d, title, head, body }
const works = [], workIdx = new Map();   // the titles shown beneath a document: a Library work, a study guide
function parentOf(title) { if (!workIdx.has('t:' + title)) { workIdx.set('t:' + title, works.length); works.push(title); } return workIdx.get('t:' + title); }
function add(k, t, u, d, fields, work) {
  const title = String(t).replace(/^[^\p{L}\p{N}"“‘(]+/u, '').trim();
  // A section's text often begins with its own heading: the line about it starts after that.
  let about = String(d || '').trim();
  if (title.length > 2 && about.toLowerCase().startsWith(title.toLowerCase())) about = about.slice(title.length).replace(/^[\s.,:;—–-]+/, '');
  // A tool page's other names, the phrases of its description ("verse of the day"), go with its title in d/x.json:
  // a phrase made of stop words ("verse", "bible") is found only whole.
  const names = fields.lead ? String(fields.lead).toLowerCase().split(/\s*[,.;:—–]\s*/).map((x) => x.replace(/^(and|or) /, '').trim()).filter((x) => x.split(' ').length >= 2) : null;
  docs.push({ k, t: title, u, d: clip(about), work, title: fields.title || t, head: fields.head || '', body: fields.body || '', lead: fields.lead || '', names: names && names.length ? names : null });
}
function text(html) {
  return String(html || '').replace(/<(script|style|nav|aside|footer|header)\b[\s\S]*?<\/\1>/gi, ' ').replace(/<[^>]+>/g, ' ')
    .replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;|&#x27;/g, "'")
    .replace(/&#(\d+);/g, (m, n) => String.fromCodePoint(+n)).replace(/&[a-z]+;/g, ' ').replace(/\s+/g, ' ').trim();
}
function clip(s, n = 150) { s = text(s); return s.length > n ? s.slice(0, n).replace(/\s\S*$/, '') + '…' : s; }

/* ── Pages that carry their own text (from the built site) ── */
const written = new Set(read('data/answers/written.json').answers.map((a) => a.slug));
function pageParts(html) {
  const title = (/<title>([^<]*)<\/title>/.exec(html) || [])[1] || '';
  const h1 = text((/<h1[^>]*>([\s\S]*?)<\/h1>/.exec(html) || [])[1] || '');
  const desc = (/<meta name="description" content="([^"]*)"/.exec(html) || [])[1] || '';
  const main = (/<main[\s\S]*?<\/main>/.exec(html) || [''])[0];
  const heads = [...main.matchAll(/<h[2-3][^>]*>([\s\S]*?)<\/h[2-3]>/g)].map((m) => text(m[1])).join(' ');
  return { title: text(title).replace(/\s+[—–|-]\s+Kingdom Bible Study$/, ''), h1, desc: text(desc), main, heads };
}
function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) { if (!['assets', 'data'].includes(e.name)) walk(p, out); }
    else if (e.name === 'index.html') out.push(p);
  }
  return out;
}
// The word cloud, the reader and bookmarks are found by their own pages, not by what each of them opens.
const SKIP_PAGE = /^\/(biblepedia|library|ol|translation|dictionary|offline|404|design|study\/passage|wordcloud\/.|read\/.)/;
for (const file of walk(DIST)) {
  const u = '/' + path.relative(DIST, path.dirname(file)).split(path.sep).join('/') + (path.dirname(file) === DIST ? '' : '/');
  if (SKIP_PAGE.test(u) && u !== '/library/' && u !== '/biblepedia/' && !/^\/biblepedia\/q\//.test(u)) continue;
  // A guide's every-session booklet (/study-guides/<slug>/all/) holds the whole guide, so it matched nearly any question
  // ("take up and read augustine" found Hosea, 2026-12-23); its sessions and its front page are found on their own.
  if (/^\/study-guides\/[^/]+\/all\/$/.test(u)) continue;
  // The opening page is the way in, never an answer: its heading "Read the Bible and study it, free" (UX review mockup B)
  // took "read the bible" from the reader's own page. /today/ holds the same daily cards and stays in.
  if (u === '/') continue;
  const html = fs.readFileSync(file, 'utf8');
  if (/<meta http-equiv="refresh"/i.test(html) || /name="robots" content="noindex"/i.test(html)) continue;
  const p = pageParts(html), name = p.h1 || p.title;
  if (!name) continue;
  const m = /^\/answers\/([^/]+)\/$/.exec(u);
  if (m && !written.has(m[1]) && !['reasons-for-faith', 'teachings'].includes(m[1])) {
    // A topic page: its body is its verses, which would match nearly any word. Its name alone finds it.
    add('t', name, u, p.desc, { title: name });
    continue;
  }
  // A Question (a written answer, /biblepedia/q/<slug>/, plan Step 14) and the two Question hubs.
  const kind = /^\/biblepedia\/q\/./.test(u) ? 'a' : /^\/(study-guides|studies|topics)\//.test(u) ? 's' : 'x';
  // "A Kingdom That Cannot Be Shaken (Hebrews 12:18–29) — Hebrews 8–13: Run with Endurance": the page's own name, then
  // the guide it belongs to, which is shown beneath it.
  const parts = p.title.split(' — '), own = parts[0], parent = parts.slice(1).filter((x) => !/^(Study Guide|A Comprehensive Study Guide|Biblepedia)$/.test(x)).join(' — ');
  const shown = own && (!p.h1 || own.indexOf(p.h1) === 0 || /^Leader/.test(own)) ? own : name;
  add(kind, shown, u, p.desc || text(p.main), { title: shown + ' ' + name + ' ' + parent, head: p.heads, body: text(p.main), lead: kind === 'x' ? p.desc : '' }, parent ? parentOf(parent) : undefined);
}

/* ── Biblepedia: from its articles, whose page draws part of the text after loading ── */
const bpIndex = read('data/biblepedia/index.json');
const bpLive = new Set(bpIndex.filter((e) => e.has_article !== false).map((e) => e.id));
for (const f of fs.readdirSync(path.join(ROOT, 'data/biblepedia/articles'))) {
  const a = read('data/biblepedia/articles/' + f);
  if (!bpLive.has(a.id)) continue;
  const secs = Array.isArray(a.sections) ? a.sections : [];
  // Its first sentence says who or what it is ("…the wife of Moses"): it counts with the headings.
  const first = text(a.intro).split(/(?<=[.!?])\s/)[0].slice(0, 300);
  const head = secs.map((s) => s.title || s.heading || '').join(' ') + ' ' + (a.aliases || []).join(' ') + ' ' + first;
  const body = [a.intro, ...secs.map((s) => s.html || s.text || s.body || '')].map(text).join(' ');
  // An id that is not safe in a path ("athanasian;-creed") has no page of its own: ?a=<id>, as biblepedia.js links it.
  const bpUrl = /^[a-z0-9.-]+$/.test(a.id) ? '/biblepedia/' + a.id + '/' : '/biblepedia/?a=' + encodeURIComponent(a.id);
  add('b', a.term, bpUrl, a.intro, { title: a.term + ' ' + (a.hitchcock_meaning || ''), head, body });
}

/* ── The Library: each work, and each of its sections with the whole of its text ── */
for (const w of read('data/library/index.json')) {
  workIdx.set(w.id, parentOf(w.title));
  // Its author beneath its title (as a study guide's name is beneath its pages), and with its words, so "augustine
  // confessions" or "calvin institutes" finds the work; not when the title names the author already ("Augustine of
  // Hippo — Overview"), which would count the name twice and lift the overview over the article on the man.
  const by = w.author && !w.title.toLowerCase().includes(w.author.toLowerCase()) ? w.author : '';
  add('w', w.title, '/library/read/?doc=' + w.id, w.desc || '', { title: [w.title, w.abbrev].filter(Boolean).join(' '), head: [by, w.type, w.tradition, w.era, w.series_title].filter(Boolean).join(' ') }, by ? parentOf(by) : undefined);
  const htmlFile = path.join(ROOT, 'data/library/html', w.id + '.html'), docFile = path.join(ROOT, 'data/library/docs', w.id + '.json');
  let sections = [];
  if (fs.existsSync(htmlFile)) {
    const html = fs.readFileSync(htmlFile, 'utf8');
    sections = [...html.matchAll(/<section data-heading="([^"]*)"[^>]*>([\s\S]*?)<\/section>/g)].map((m) => ({ heading: text(m[1]), html: m[2] }));
  } else if (fs.existsSync(docFile)) {
    sections = (read('data/library/docs/' + w.id + '.json').sections || []).map((s) => ({ heading: s.heading, html: s.html }));
  }
  if (sections.length < 2) { const d = docs[docs.length - 1]; d.body = sections.map((s) => text(s.html)).join(' '); continue; }
  sections.forEach((s, i) => {
    const body = text(s.html);
    add('l', s.heading || w.title, '/library/read/?doc=' + w.id + '&section=' + i, body, { title: s.heading, body }, workIdx.get(w.id));
  });
}

/* ── History, places and lessons: from their data ── */
for (const [file, page] of [['data/timeline/events.json', '/timeline/'], ['data/timeline/church-events.json', '/church-history/']]) {
  const d = read(file), list = Array.isArray(d) ? d : d.events || [];
  list.forEach((e) => add('e', e.label + (e.yearDisplay ? ' (' + e.yearDisplay + ')' : ''), page + '?event=' + encodeURIComponent(e.id), e.desc, { title: e.label, head: [e.era, e.ref].join(' '), body: e.desc }));
}
for (const p of read('data/maps/places.json')) {
  add('p', p.name, '/maps/?focus=' + p.lat + ',' + p.lon + ',11', p.desc, { title: p.name + ' ' + (p.aliases || []).join(' '), body: p.desc });
}
for (const lang of ['greek', 'hebrew', 'aramaic']) {
  const L = read('data/lessons/' + lang + '.json'), name = lang[0].toUpperCase() + lang.slice(1);
  // A lesson's own words: its line, its idea, its reading and story; the letter lessons also by "alphabet" and the
  // letters' names, which is how a reader asks for them.
  const md = (x) => (Array.isArray(x) ? x.join(' ') : String(x || '')).replace(/\*\*?|__?/g, '');
  (L.lessons || []).forEach((l) => add('g', name + ' ' + (l.n ? l.n + ': ' : '') + l.title, '/learn/' + lang + '/#' + l.id, l.sub || l.title, {
    title: name + ' ' + l.title,
    head: [l.sub, l.letters ? name + ' alphabet letters ' + l.letters.map((x) => x[2]).join(' ') : '', l.story && l.story.en].filter(Boolean).join(' '),
    body: [md(l.idea), l.readIntro, l.story && l.story.note].filter(Boolean).map(text).join(' '),
  }));
}

/* ── The word index ── */
// Ids by kind, in KINDS order (a stable sort keeps each kind's own order), so each kind is one range of ids.
const KIND_ORDER = Object.keys(KINDS);
docs.sort((a, b) => KIND_ORDER.indexOf(a.k) - KIND_ORDER.indexOf(b.k));
const terms = new Map();   // stem → Map(doc id → weight)
let totalLen = 0;
const lens = docs.map((d) => { const n = wordsOf(d.body).length; totalLen += n; return n; });
const avg = totalLen / docs.length || 1;
docs.forEach((d, id) => {
  const w = new Map();
  const count = (str, each) => { for (const x of wordsOf(str)) { if (x.length < 2 || STOP.has(x) || x.length > 24 || /\d/.test(x) && !/^\d{1,4}$/.test(x)) continue; const s = stemWord(x); w.set(s, (w.get(s) || 0) + each); } };
  const tf = new Map();
  for (const x of wordsOf(d.body)) { if (x.length < 2 || STOP.has(x) || x.length > 24) continue; const s = stemWord(x); tf.set(s, (tf.get(s) || 0) + 1); }
  const norm = 1.2 * (0.25 + 0.75 * lens[id] / avg);
  for (const [s, n] of tf) w.set(s, 2.2 * n / (n + norm));
  count(d.head, 1.5);
  // A tool page's description is how a reader names it ("verse of the day" is Today): nearly a title.
  count(d.lead, 4);
  count(d.title, 6);
  for (const [s, x] of w) { let m = terms.get(s); if (!m) terms.set(s, (m = new Map())); m.set(id, x); }
});
const shards = new Map();   // prefix → { stem: [df, id, w, Δid, w …] }
for (const [s, m] of terms) {
  const best = [...m].sort((a, b) => b[1] - a[1]).slice(0, TOP).sort((a, b) => a[0] - b[0]);
  const top = best.reduce((a, x) => Math.max(a, x[1]), 0) || 1;
  const list = [m.size]; let prev = 0;
  for (const [id, x] of best) { list.push(id - prev, Math.max(1, Math.round(99 * Math.min(1, x / 10)))); prev = id; }
  const key = s.slice(0, 2).padEnd(2, '_');
  if (!shards.has(key)) shards.set(key, {});
  shards.get(key)[s] = list;
  void top;
}

fs.rmSync(OUT, { recursive: true, force: true });
for (const dir of ['w', 'd', 'ds']) fs.mkdirSync(path.join(OUT, dir), { recursive: true });
const split = [];
let bytes = 0, files = 0;
// A piece over SPLIT_AT is cut again by the next letter, as often as needed; head.json's split lists every prefix that was cut.
function put(prefix, obj) {
  const json = JSON.stringify(Object.assign({ _v: V }, obj));
  if (json.length <= SPLIT_AT || prefix.length >= 6) { fs.writeFileSync(path.join(OUT, 'w', prefix + '.json'), json); bytes += json.length; files++; return; }
  split.push(prefix);
  const parts = {};
  for (const s in obj) { const k = s.slice(0, prefix.length + 1).padEnd(prefix.length + 1, '_'); (parts[k] ||= {})[s] = obj[s]; }
  for (const k in parts) put(k, parts[k]);
}
for (const [key, obj] of shards) put(key, obj);
const ranges = {}, byKind = {};
docs.forEach((d, id) => { if (!ranges[d.k]) ranges[d.k] = [id, 0]; ranges[d.k][1]++; byKind[d.k] = (byKind[d.k] || 0) + 1; });
fs.writeFileSync(path.join(OUT, 'head.json'), JSON.stringify({ _v: V, kinds: KINDS, works, ranges, split: split.sort() }));
let docBytes = 0;
// The Library's sections, the largest list (7,459 rows, about two thirds of the whole site's), are written by work:
// [[work id, the work's line beneath, [title of section 0, 1, …]], …]; site-search.js makes each row's address from
// them. A title is cut at 120 letters, which is more than a row shows; all its words stay in the word index.
function libraryRows(list) {
  const out = []; let cur = null;
  for (const d of list) {
    const m = /^\/library\/read\/\?doc=([^&]+)&section=(\d+)$/.exec(d.u);
    if (!m) return null;
    if (!cur || cur[0] !== m[1]) { if (out.some((w) => w[0] === m[1])) return null; cur = [m[1], d.work == null ? null : d.work, []]; out.push(cur); }
    if (+m[2] !== cur[2].length) return null;   // sections in order from 0, or the plain list is written
    cur[2].push(d.t.length > 120 ? d.t.slice(0, 120).replace(/\s\S*$/, '') + '…' : d.t);
  }
  return out;
}
for (const k in ranges) {
  const [first, n] = ranges[k], list = docs.slice(first, first + n), lib = k === 'l' ? libraryRows(list) : null;
  if (k === 'l' && !lib) console.warn('[site-index] Library sections out of order: written as a plain list');
  const json = JSON.stringify(lib ? { _v: V, l: lib } : { _v: V, d: list.map((d) => d.names ? [d.t, d.u, d.work == null ? null : d.work, d.names] : d.work == null ? [d.t, d.u] : [d.t, d.u, d.work]) });
  fs.writeFileSync(path.join(OUT, 'd', k + '.json'), json); docBytes += json.length;
}
for (let i = 0; i * 100 < docs.length; i++) fs.writeFileSync(path.join(OUT, 'ds', i + '.json'), JSON.stringify({ _v: V, d: docs.slice(i * 100, i * 100 + 100).map((d) => d.d) }));
console.log(`[site-index] ${docs.length} documents (${Object.entries(byKind).map(([k, n]) => KINDS[k][1] + ' ' + n).join(', ')}); ${terms.size} words in ${files} pieces, ${Math.round(bytes / 1024)} KB; documents ${Math.round(docBytes / 1024)} KB in ${Object.keys(ranges).length} files by kind`);

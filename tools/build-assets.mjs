/* tools/build-assets.mjs — Phase-3 asset pipeline (runs after `astro build`).
 *
 * Produces the deployable static-asset tree inside dist/:
 *
 *   1. Vite-bundles the 17 page entries (assets/js/entries/*.js):
 *        - entry URLs stay STABLE (entries/<name>.js) so Base.astro and the
 *          verbatim HTML (templates, topics/index.html, word/index.html) never
 *          need to know about hashes;
 *        - shared code goes into content-HASHED, minified chunks
 *          (assets/js/chunks/*-<hash>.js);
 *        - dynamic imports (terms/places/ol-companion/apocrypha-reader) become
 *          hashed lazy chunks automatically.
 *   2. Externalizes core.js and tracker.js to their stable root-absolute URLs.
 *      Both are ALSO imported by inline <script type=module> blocks in page
 *      HTML (home/discipline/tracker pages); bundling a copy would create two
 *      module instances and break their shared subscriber state. They ship as
 *      minified stable files instead, imported by the bundles at runtime.
 *   3. Ships minified stable copies of the classic scripts (main.js,
 *      settings.js) and the inline-only leaf modules (store.js, sg-progress.js).
 *   4. Minifies every assets/css file in place (same URLs) and copies fonts,
 *      icons, share-scenes verbatim.
 *   5. Rewrites sw.js: the precache list between the BUILD:ASSETS markers is
 *      regenerated from what was actually emitted, and APP_CACHE_V is stamped
 *      with a digest of the emitted bytes — no more manual version bumps for
 *      JS/CSS changes.
 *   6. Copies the root PWA statics (manifest.json, favicons, offline.html).
 *
 * `astro dev` is untouched: tools/root-statics.mjs keeps serving the raw
 * source tree, which works as native unbundled ESM.
 */
import { build } from 'vite';
import { transform } from 'esbuild';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { foldTarget } from '../src/lib/topic-fold.mjs';   // reads ./data: the build runs from the site's folder
import { buildFind } from '../assets/js/bp-find.js';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIST = path.join(ROOT, 'dist');
const SRC_JS = path.join(ROOT, 'assets', 'js');

// Modules that must keep their stable URL because inline page scripts import
// them directly. Bundles reference them as externals at these exact URLs.
const EXTERNAL_STABLE = ['core.js', 'tracker.js', 'plans-state.js', 'discipline-history.js', 'notes-db.js', 'version-languages.js']  // the last is imported by core.js;
// Stable files never reachable from bundles: classic scripts + inline-only leaves.
const COPY_STABLE = ['main.js', 'settings.js', 'store.js', 'sg-progress.js'];

if (!fs.existsSync(DIST)) {
  console.error('dist/ not found — run `astro build` first.');
  process.exit(1);
}

// ── 1+2. Bundle the entries ────────────────────────────────────────────────
const entryDir = path.join(SRC_JS, 'entries');
const entries = Object.fromEntries(
  fs.readdirSync(entryDir).filter(f => f.endsWith('.js'))
    .map(f => [f.replace(/\.js$/, ''), path.join(entryDir, f)])
);

await build({
  root: ROOT,
  logLevel: 'warn',
  configFile: false,
  build: {
    outDir: path.join(DIST, 'assets', 'js'),
    emptyOutDir: false,
    target: 'es2020',
    minify: 'esbuild',
    modulePreload: false, // GitHub Pages, no preload polyfill needed for stable graph
    rollupOptions: {
      input: entries,
      preserveEntrySignatures: 'allow-extension',
      output: {
        format: 'es',
        entryFileNames: 'entries/[name].js',
        // Chunks land at /assets/js/ depth (not a subdir): the source modules
        // were rewritten to resolve data URLs via core.js _resolve (stable
        // external), but keeping chunk depth == source depth is cheap defense
        // against any future import.meta.url-relative path sneaking in.
        chunkFileNames: '[name]-[hash].js',
      },
      external: (id) => EXTERNAL_STABLE.some(f => id === `/assets/js/${f}`),
    },
  },
  plugins: [{
    // Map any relative import that resolves to an EXTERNAL_STABLE file onto
    // its root-absolute URL and mark it external, so bundled code does
    // `import ... from '/assets/js/core.js'` at runtime — the same URL the
    // inline page scripts use → one module instance.
    name: 'stable-externals',
    resolveId(source, importer) {
      if (!importer || !source.startsWith('.')) return null;
      const resolved = path.resolve(path.dirname(importer), source.split('?')[0]);
      const base = path.basename(resolved);
      if (path.dirname(resolved) === SRC_JS && EXTERNAL_STABLE.includes(base)) {
        return { id: `/assets/js/${base}`, external: true };
      }
      return null;
    },
  }],
});

// ── 3. Stable minified JS files ────────────────────────────────────────────
async function minifyTo(rel, destRel) {
  const src = fs.readFileSync(path.join(ROOT, rel), 'utf8');
  const isCss = rel.endsWith('.css');
  const out = await transform(src, isCss ? { loader: 'css', minify: true }
                                         : { loader: 'js', minify: true });
  const dest = path.join(DIST, destRel);
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.writeFileSync(dest, out.code);
}
for (const f of [...EXTERNAL_STABLE, ...COPY_STABLE]) {
  await minifyTo(`assets/js/${f}`, `assets/js/${f}`);
}

// ── 4. CSS (minified, same URLs) + verbatim asset dirs ─────────────────────
for (const f of fs.readdirSync(path.join(ROOT, 'assets', 'css')).filter(f => f.endsWith('.css'))) {
  await minifyTo(`assets/css/${f}`, `assets/css/${f}`);
}
for (const dir of ['fonts', 'share-scenes', 'vendor']) {
  const from = path.join(ROOT, 'assets', dir);
  if (fs.existsSync(from)) fs.cpSync(from, path.join(DIST, 'assets', dir), { recursive: true });
}
for (const f of fs.readdirSync(path.join(ROOT, 'assets'))) {
  const from = path.join(ROOT, 'assets', f);
  if (fs.statSync(from).isFile()) fs.copyFileSync(from, path.join(DIST, 'assets', f));
}

// ── 5. sw.js: regenerate precache list + stamp APP_CACHE_V ────────────────
function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    e.isDirectory() ? walk(p, out) : out.push(p);
  }
  return out;
}
const emitted = walk(path.join(DIST, 'assets'))
  .map(p => './' + path.relative(DIST, p).split(path.sep).join('/'))
  .filter(p => p.endsWith('.js') || p.endsWith('.css') || p.endsWith('.woff2'))
  .sort();

const digest = createHash('sha256');
for (const p of emitted) digest.update(fs.readFileSync(path.join(DIST, p)));
const hash = digest.digest('hex').slice(0, 12);

// A Windows checkout has CRLF line ends, which the marker pattern below would not match.
let sw = fs.readFileSync(path.join(ROOT, 'sw.js'), 'utf8').replace(/\r\n/g, '\n');
sw = sw.replace(
  /(\/\/ ── BUILD:ASSETS-START ─+\n)[\s\S]*?(  \/\/ ── BUILD:ASSETS-END ─+\n)/,
  `$1  // (generated by tools/build-assets.mjs — bundled entries, hashed chunks,\n` +
  `  //  stable externals, minified CSS)\n` +
  emitted.map(p => `  '${p}',`).join('\n') + '\n$2'
);
sw = sw.replace(
  /var APP_CACHE_V {2}= 'bsw-app-[^']+';/,
  `var APP_CACHE_V  = 'bsw-app-${hash}';`
);
fs.writeFileSync(path.join(DIST, 'sw.js'), sw);

// ── 6. Root PWA statics ────────────────────────────────────────────────────
for (const f of ['manifest.json', 'favicon.ico', 'favicon.svg', 'offline.html', 'robots.txt']) {
  fs.copyFileSync(path.join(ROOT, f), path.join(DIST, f));
}

console.log(`[build-assets] ${emitted.length} JS/CSS assets emitted; APP_CACHE_V=bsw-app-${hash}`);

// ── 6.4 Lite biblepedia index ───────────────────────────────────────────────
// The hover-tooltip / word-tap layer needs only a subset of the 1.8 MB
// biblepedia index; assets/js/bp-lite.js fetches this instead.
{
  const full = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/biblepedia/index.json'), 'utf8'));
  // A merged article keeps its old address: /biblepedia/calvary/ forwards to /biblepedia/golgotha/.
  const byId = new Map(full.map(e => [e.id, e]));
  let forwards = 0;
  for (const e of full) {
    let to = e, anchor = '';
    for (let hop = 0; hop < 6 && to?.redirect; hop++) { anchor = to.anchor || anchor; to = byId.get(to.redirect); }
    if (to === e || !to?.has_article || !/^[a-z0-9.-]+$/.test(e.id + to.id)) continue;
    const dir = path.join(DIST, 'biblepedia', e.id);
    if (fs.existsSync(path.join(dir, 'index.html'))) continue;
    const url = `/biblepedia/${to.id}/${anchor ? '#' + anchor : ''}`;
    fs.mkdirSync(dir, { recursive: true });
    fs.writeFileSync(path.join(dir, 'index.html'), '<!doctype html><html lang="en"><meta charset="utf-8"><title>Moved</title>' +
      `<meta name="robots" content="noindex"><link rel="canonical" href="https://kingdombiblestudy.com/biblepedia/${to.id}/">` +
      `<meta http-equiv="refresh" content="0;url=${url}"><p>This article is now at <a href="${url}">${url}</a>.</p></html>`);
    forwards++;
  }
  console.log(`[build-assets] ${forwards} merged Biblepedia addresses forward to their article`);
  // w: 1 marks an article with word data (data/biblepedia/strongs/<id>.json), so a view opened in place asks
  // for that file only when it is there (biblepedia.js; the built page says it with data-bp-words).
  const withWords = new Set(fs.existsSync(path.join(ROOT, 'data/biblepedia/strongs'))
    ? fs.readdirSync(path.join(ROOT, 'data/biblepedia/strongs')).filter(f => f.endsWith('.json')).map(f => f.slice(0, -5)) : []);
  const lite = full.map(e => {
    const o = { id: e.id, term: e.term, category: e.category };
    if (withWords.has(e.id)) o.w = 1;
    if (e.brief) o.brief = e.brief;
    if (e.hitchcock_meaning) o.hitchcock_meaning = e.hitchcock_meaning;
    if (e.has_article !== undefined) o.has_article = e.has_article;
    if (e.redirect) o.redirect = e.redirect;
    if (e.anchor) o.anchor = e.anchor;   // a merged subject's section in its article (biblepedia.js _bpArticleUrl)
    if (e.aliases && e.aliases.length) o.aliases = e.aliases;
    return o;
  });
  const json = JSON.stringify(lite);
  fs.writeFileSync(path.join(DIST, 'assets', 'bp-lite.json'), json);
  console.log(`[build-assets] bp-lite.json: ${lite.length} entries, ${(json.length / 1024).toFixed(0)} KB (full: ${(fs.statSync(path.join(ROOT, 'data/biblepedia/index.json')).size / 1024).toFixed(0)} KB)`);

  // bp-tag.json (P11): the tagging layer needs term/id/link fields on nearly
  // every content page but briefs only on an actual hover/tap — dropping
  // brief + hitchcock_meaning cuts the on-load fetch to ~a third.
  // hm: 1 marks an entry with a name meaning, which the Names list keeps (biblepedia.js _getItemsByCategory).
  const tag = lite.map(({ brief, hitchcock_meaning, ...rest }) => (hitchcock_meaning ? { ...rest, hm: 1 } : rest));
  const tagJson = JSON.stringify(tag);
  fs.writeFileSync(path.join(DIST, 'assets', 'bp-tag.json'), tagJson);
  console.log(`[build-assets] bp-tag.json: ${(tagJson.length / 1024).toFixed(0)} KB`);

  // bp-brief/<first two letters of the id>.json: { id: brief }. Biblepedia's home, lists and search show the
  // descriptions of the few entries in view from these (biblepedia.js _bpBriefs), about 1 KB each compressed,
  // instead of loading index.json (460 KB compressed) for them. An id's file: its first two characters, '_' for none.
  const briefDir = path.join(DIST, 'assets', 'bp-brief');
  fs.rmSync(briefDir, { recursive: true, force: true });
  fs.mkdirSync(briefDir, { recursive: true });
  const briefs = {};
  for (const e of lite) if (e.brief) (briefs[e.id.slice(0, 2).padEnd(2, '_')] ||= {})[e.id] = e.brief;
  for (const [k, v] of Object.entries(briefs)) fs.writeFileSync(path.join(briefDir, `${k}.json`), JSON.stringify(v));
  console.log(`[build-assets] bp-brief: ${Object.keys(briefs).length} files`);

  // bp-find/<key>.json + split.json: the titles of the rest of Biblepedia (the reference encyclopedias, Nave's and
  // Torrey's topics, the diagrams), found by their words in Biblepedia's search (assets/js/bp-find.js). Before, its
  // results page read all five encyclopedia indexes (about 560 KB compressed) and the dropdown none of these.
  const readJson = (p) => JSON.parse(fs.readFileSync(path.join(ROOT, p), 'utf8'));
  const findEntries = [];
  // A Nave's topic opens where its verses are now (N - Bible Study's order, plan Step 14): its Question, else the
  // Verses section of the article it folded into (src/lib/topic-fold.mjs), else its own topic page when it was built,
  // else nothing here and the page opens ?nave=<slug> (biblepedia.js _bpFindHref).
  const writtenSlugs = new Set(readJson('data/answers/written.json').answers.map((a) => a.slug));
  const naveHref = (slug) => writtenSlugs.has(slug) ? `/biblepedia/q/${slug}/`
    : foldTarget(slug) || (fs.existsSync(path.join(DIST, 'answers', slug, 'index.html')) ? `/answers/${slug}/` : null);
  for (const t of readJson('data/topical/nave.json')) { const h = naveHref(t.slug); findEntries.push(h ? ['n', t.title, t.slug, h] : ['n', t.title, t.slug]); }
  for (const t of readJson('data/torrey/torrey.json')) findEntries.push(['t', t.title, t.slug]);
  for (const c of readJson('data/biblepedia/diagrams/index.json').catalog || []) findEntries.push(['d', c.title, c.id]);
  for (const w of readJson('data/encyclopedia/index.json')) {
    for (const e of readJson(`data/encyclopedia/${w.code}/index.json`)) findEntries.push(['e' + w.code, e.term, e.id]);
  }
  const find = buildFind(findEntries);
  const findDir = path.join(DIST, 'assets', 'bp-find');
  fs.rmSync(findDir, { recursive: true, force: true });
  fs.mkdirSync(findDir, { recursive: true });
  for (const [k, v] of Object.entries(find.files)) fs.writeFileSync(path.join(findDir, `${k}.json`), JSON.stringify(v));
  fs.writeFileSync(path.join(findDir, 'split.json'), JSON.stringify(find.split));
  console.log(`[build-assets] bp-find: ${findEntries.length} titles in ${Object.keys(find.files).length} files`);
}

// ── 6.4 Echo counts ─────────────────────────────────────────────────────────
// The reader draws each verse's connections chip (🔗 n) with the text, from this 12 KB table, instead
// of adding the chips when the book's echo file (100s of KB) arrives at idle, which re-flowed the
// chapter (layout shift 0.28). Same rule as parallels.js _markEchoVerses: entries with a target.
{
  const dir = path.join(ROOT, 'data/echoes');
  const counts = {};
  for (const f of fs.readdirSync(dir).filter((f) => f.endsWith('.json'))) {
    const d = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'));
    const book = {};
    for (const ch of Object.keys(d)) {
      if (!d[ch] || typeof d[ch] !== 'object' || Array.isArray(d[ch])) continue;
      for (const v of Object.keys(d[ch])) {
        const n = Array.isArray(d[ch][v]) ? d[ch][v].filter((e) => e && e.target).length : 0;
        if (n) (book[ch] ||= {})[v] = n;
      }
    }
    counts[f.replace(/\.json$/, '')] = book;
  }
  const json = JSON.stringify(counts);
  fs.writeFileSync(path.join(DIST, 'assets', 'echo-counts.json'), json);
  console.log(`[build-assets] echo-counts.json: ${Object.keys(counts).length} books, ${(json.length / 1024).toFixed(0)} KB`);
}

// ── 6.45 The daily page's small files ─────────────────────────────────────────
// The daily page (the phone home page and the Desk's first panel) fetched a whole devotional
// (265 KB gz for Spurgeon, 458 KB for Winslow) to show one day, and a whole book of the Bible
// (Genesis: 61 KB gz) for the verse of the day. Now:
//   /assets/devotionals/<slug>/<MM-DD>.json  one day's entry (daily.js falls back to the whole
//                                            file, which is what Settings → Offline keeps)
//   /assets/votd/<VERSION>.json              the text of every verse of the day, in the order of
//                                            data/votd/verses.json (first verse of a range, as
//                                            daily.js shows it); falls back to the book.
{
  const devDir = path.join(ROOT, 'data/devotionals');
  let days = 0;
  for (const f of fs.readdirSync(devDir).filter((f) => f.endsWith('.json'))) {
    const data = JSON.parse(fs.readFileSync(path.join(devDir, f), 'utf8'));
    const out = path.join(DIST, 'assets', 'devotionals', f.replace(/\.json$/, ''));
    fs.mkdirSync(out, { recursive: true });
    for (const [key, entry] of Object.entries(data)) {
      if (!/^\d\d-\d\d$/.test(key)) continue;
      fs.writeFileSync(path.join(out, key + '.json'), JSON.stringify(entry));
      days++;
    }
  }
  const refs = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/votd/verses.json'), 'utf8'));
  const bibleDir = path.join(ROOT, 'data/bible');
  fs.mkdirSync(path.join(DIST, 'assets', 'votd'), { recursive: true });
  let versions = 0;
  for (const ver of fs.readdirSync(bibleDir).filter((d) => fs.statSync(path.join(bibleDir, d)).isDirectory())) {
    const books = {};
    const texts = refs.map((ref) => {
      const m = /^(.+?) (\d+):(\d+)/.exec(ref);
      if (!m) return null;
      const id = m[1].toLowerCase().replace(/\s+/g, '').replace(/^psalm$/, 'psalms');
      const file = path.join(bibleDir, ver, id + '.json');
      if (!(id in books)) books[id] = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : null;
      const chs = books[id]?.chapters || books[id];   // { chapters: { ch: { v: text } } }, as loadBook reads it
      return chs?.[m[2]]?.[m[3]] ?? null;
    });
    if (texts.every((t) => t === null)) continue;
    fs.writeFileSync(path.join(DIST, 'assets', 'votd', ver + '.json'), JSON.stringify(texts));
    versions++;
  }
  console.log(`[build-assets] daily page: ${days} devotional days, verse of the day in ${versions} versions`);
}

// ── 6.5 Answers-page manifest ───────────────────────────────────────────────
// The slug list of built /answers/ pages, so the verse search can offer a
// topic's answer page without risking a 404 (fetched lazily by search.js).
{
  const ansDir = path.join(DIST, 'answers');
  const slugs = fs.existsSync(ansDir)
    ? fs.readdirSync(ansDir, { withFileTypes: true }).filter(e => e.isDirectory()).map(e => e.name).sort()
    : [];
  fs.writeFileSync(path.join(DIST, 'assets', 'answers-index.json'), JSON.stringify(slugs));
  console.log(`[build-assets] answers-index.json: ${slugs.length} topic pages`);
}

// ── 6.6 The search's topic list ──────────────────────────────────────────────
// The search needs slug, title and count, not the 1.4 MB nave.json. Covers Nave heads with verses plus the generated
// answer topics (title reconstructed from the slug; no count). search-index/topics.json holds what every search reads:
// slug, count, the words that ask for a written answer (w: 1 marks one), and the title only where it is not the slug in capitals
// (topicsFrom in assets/js/search-index.js puts it back). A written answer's question and short answer are read only
// for the topics a search picks: search-index/asked/<slug>.json. (This was topics-lite.json, 92 KB compressed.)
// b: the Biblepedia article whose Verses section now holds a topic's verses (1 when it has the topic's own name), so a
// search links /biblepedia/<id>/#verses and not the old page that forwards there (src/lib/topic-fold.mjs).
{
  const nave = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/topical/nave.json'), 'utf8'));
  const lite = nave.filter(e => (e.verses || []).length > 0)
    .map(e => ({ s: e.slug, t: e.title, n: e.verses.length }));
  const have = new Set(lite.map(e => e.s));
  const ansDir = path.join(DIST, 'answers');
  if (fs.existsSync(ansDir)) {
    for (const slug of fs.readdirSync(ansDir)) {
      if (have.has(slug) || !fs.statSync(path.join(ansDir, slug)).isDirectory()) continue;
      lite.push({ s: slug, t: slug.replace(/-/g, ' ').toUpperCase() });
    }
  }
  // bp-answers.json: for each Biblepedia article, the Questions (written answers, /biblepedia/q/<slug>/) that send the
  // reader to it: [slug, question], with a third item 1 when the article is the question's subject (src/lib/questions.mjs
  // subjectOf: the first article its "read" list names). "_moved": every slug whose /answers/ address is now a Question,
  // so the article view can point links in article text at the new address.
  const written = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/answers/written.json'), 'utf8')).answers, asked = {};
  const bpLive = new Set(fs.readdirSync(path.join(ROOT, 'data/biblepedia/articles')).map(f => f.replace(/\.json$/, '')));
  for (const a of written) {
    const ids = (a.read || []).map(([, href]) => /^\/biblepedia\/([a-z0-9.-]+)\/$/.exec(href)?.[1]).filter(Boolean);
    const subject = ids.find(id => bpLive.has(id));
    for (const id of ids) (asked[id] ||= []).push(id === subject ? [a.slug, a.question, 1] : [a.slug, a.question]);
  }
  asked._moved = [...written.map(a => a.slug), 'reasons-for-faith', 'teachings'];
  fs.writeFileSync(path.join(DIST, 'assets', 'bp-answers.json'), JSON.stringify(asked));
  // A written answer: its question, the short answer and the words that lead to it (assets/js/search-index.js).
  const bySlug = new Map(lite.map(e => [e.s, e]));
  for (const a of written) {
    const e = bySlug.get(a.slug);
    if (e) Object.assign(e, { t: a.title.toUpperCase(), q: a.question, a: a.short, k: a.asked });
  }
  const sdir = path.join(DIST, 'assets', 'search-index'), adir = path.join(sdir, 'asked');
  fs.rmSync(adir, { recursive: true, force: true }); fs.mkdirSync(adir, { recursive: true });
  let askedN = 0;
  const core = lite.map((e) => {
    const o = { s: e.s };
    if (e.n) o.n = e.n;
    if (e.t !== e.s.replace(/-/g, ' ').toUpperCase()) o.t = e.t;
    if (e.k) o.k = e.k;
    const to = foldTarget(e.s), id = to && /^\/biblepedia\/([^/]+)\//.exec(to)[1];
    if (id) o.b = id === e.s ? 1 : id;
    if (e.q || e.a) { o.w = 1; fs.writeFileSync(path.join(adir, e.s + '.json'), JSON.stringify({ q: e.q, a: e.a })); askedN++; }
    return o;
  });
  const json = JSON.stringify(core);
  fs.writeFileSync(path.join(sdir, 'topics.json'), json);
  // Torrey's topics for the Search page's Topics row: slug, title and verse count only (8 KB compressed, where the
  // whole data/torrey/torrey.json, verses and all, is 126 KB). Read by assets/js/search.js _loadTorreyTitles.
  const torrey = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/torrey/torrey.json'), 'utf8'));
  fs.writeFileSync(path.join(sdir, 'torrey-titles.json'), JSON.stringify(torrey.map((t) => [t.slug, t.title, (t.verses || []).length])));
  console.log(`[build-assets] search-index/topics.json: ${lite.length} topics, ${(json.length / 1024).toFixed(0)} KB; asked/: ${askedN} written answers (nave.json: ${(fs.statSync(path.join(ROOT, 'data/topical/nave.json')).size / 1024).toFixed(0)} KB)`);
}

// ── 7. Verse search index (H5) ─────────────────────────────────────────────
// Runs after the sw precache walk on purpose: the index JSON is fetched at
// runtime (and cached by the data strategy), never precached.
await import('./build-search-index.mjs');

// ── 8. Site index (docs/plans/search-site-wide.md, step 2) ─────────────────
// Every page of the site, for the search window and the Search page's "On the site" group (assets/js/site-search.js).
await import('./build-site-index.mjs');

// ── 8.5 Strong's dictionary in pieces ─────────────────────────────────────
// dist/assets/strongs/{book,part,extra}/ for pages that need a few entries (core.js loadStrongsBook,
// loadStrongsCodes, loadLexiconCodes). Before build-offline-pages, which lists them.
(await import('./build-strongs-split.mjs')).buildStrongsSplit();
// dist/assets/ch/<set>/<book>/<ch>.json: the interlinear, alignment, echoes and cross-references a chapter
// at a time (core.js loadChapters).
(await import('./build-chapter-split.mjs')).buildChapterSplit();
// dist/assets/ol/word/: one word's family, neighbours and authors for the Word Dossier (ol-data.js _loadWordData).
(await import('./build-word-data.mjs')).buildWordData();

// ── 9. Module preloads ─────────────────────────────────────────────────────
// Each page names the script files its entry imports, so they load with the page instead of
// after the entry has been parsed (tools/modulepreload.mjs). Last: the file names come from step 1.
(await import('./modulepreload.mjs')).writeModulePreloads();

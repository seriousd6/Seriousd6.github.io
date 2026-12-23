/**
 * build-offline-pages.mjs — lists every built page under the offline category that covers it, for the Settings page's
 * "download for offline use" (assets/js/settings.js). The data files of each category are in data/offline-manifest.json
 * (scripts/build-offline-manifest.py); its `pages` prefixes say which addresses each category covers. A page no category
 * claims goes to "Site pages", with the search index, so that downloading every category stores the whole site.
 *
 * Writes dist/assets/offline-pages.json: { groups: { <id>: { pages: [address...], bytes } } }. Addresses are folder
 * addresses ("biblepedia/paul/"), as the browser asks for them, so sw.js finds them offline. Runs last in `npm run build`.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIST = path.join(ROOT, 'dist');
const man = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/offline-manifest.json'), 'utf8'));

// Kept by sw.js on install or never wanted offline.
const SKIP = new Set(['', '404.html', 'offline.html']);
const rules = man.groups.flatMap((g) => (g.pages || []).map((p) => [p, g.id])).sort((a, b) => b[0].length - a[0].length);
const out = Object.fromEntries(man.groups.map((g) => [g.id, { pages: [], bytes: 0 }]));
if (!out.site) out.site = { pages: [], bytes: 0 };

const add = (id, url, file) => { out[id].pages.push(url); out[id].bytes += fs.statSync(file).size; };
const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
  const p = path.join(dir, e.name);
  return e.isDirectory() ? walk(p) : [p];
});

for (const file of walk(DIST)) {
  const rel = path.relative(DIST, file).split(path.sep).join('/');
  if (rel.startsWith('data/')) continue;                       // the deploy copies data/ in; the manifest lists it
  // The verses' text a chapter at a time is for a first visit only; offline the search reads the stored books.
  if (rel.startsWith('assets/search-index/text/')) continue;
  // Biblepedia's small files: an article's data for a move to it inside the page, the descriptions and other titles by first letters.
  if (out.biblepedia && (/^biblepedia\/[^/]+\/data\.json$/.test(rel) || rel.startsWith('assets/bp-brief/') || rel.startsWith('assets/bp-find/'))) { add('biblepedia', rel, file); continue; }
  // Strong's dictionary in pieces (tools/build-strongs-split.mjs): with the whole files, in "Original languages".
  if (out.interlinear && rel.startsWith('assets/strongs/')) { add('interlinear', rel, file); continue; }
  if (rel.startsWith('assets/search-index/') || /^assets\/[^/]+\.json$/.test(rel)) { if (rel !== 'assets/offline-pages.json') add('site', rel, file); continue; }
  if (!rel.endsWith('.html')) continue;
  const url = rel === 'index.html' ? '' : rel.replace(/(^|\/)index\.html$/, '$1');
  if (SKIP.has(url)) continue;
  const hit = rules.find(([p]) => url.startsWith(p));
  add(hit ? hit[1] : 'site', url, file);
}
for (const g of Object.values(out)) g.pages.sort();
fs.writeFileSync(path.join(DIST, 'assets/offline-pages.json'), JSON.stringify({ groups: out }));
const n = Object.values(out).reduce((s, g) => s + g.pages.length, 0);
console.log(`[offline-pages] ${n} pages and search files in ${Object.keys(out).length} categories, ` +
  Object.entries(out).filter(([, g]) => g.pages.length).map(([id, g]) => `${id} ${g.pages.length}`).join(', '));

/**
 * tools/modulepreload.mjs — after the bundles are built (tools/build-assets.mjs), tell each page
 * which script files its entry will import, so the browser asks for them with the page.
 *
 * Without this the browser learns a page's imports only once it has parsed the entry file, and on
 * a phone the main thread is busy with the page itself for about a second first: the Library
 * reader asked for its modules at 2.2 s although its entry had arrived at 1.4 s, and every page
 * that draws itself from data waited that much longer.
 *
 * For every dist/**.html with <script type="module" src="…/assets/js/entries/NAME.js"> it writes,
 * just before </head>, a <link rel="modulepreload"> for each file that entry imports statically
 * (all the way down; import() calls are left to load when wanted). The block sits between
 * <!--mp--> and <!--/mp--> and is replaced on each run, since the files' names change with their
 * contents. Run by build-assets.mjs; `node tools/modulepreload.mjs` runs it alone.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIST = path.join(ROOT, 'dist');
const JS = path.join(DIST, 'assets', 'js');

// Static imports in minified ES output: import{..}from"./x.js", import"./x.js", export{..}from"./x.js".
const STATIC_RX = /(?:\bimport|\bexport)\s*(?:[\w*{}\s,$]*?\bfrom\s*)?["']([^"']+\.js)["']/g;

const _deps = new Map();
function depsOf(file) {               // absolute path of a built file → absolute paths it imports, all the way down
  if (_deps.has(file)) return _deps.get(file);
  const out = new Set();
  _deps.set(file, out);               // set first: a cycle stops here
  let src = '';
  try { src = fs.readFileSync(file, 'utf8'); } catch { return out; }
  for (const m of src.matchAll(STATIC_RX)) {
    const spec = m[1];
    const dep = spec.startsWith('/') ? path.join(DIST, spec) : path.resolve(path.dirname(file), spec);
    if (!dep.startsWith(JS) || !fs.existsSync(dep)) continue;
    out.add(dep);
    for (const d of depsOf(dep)) out.add(d);
  }
  return out;
}

const ENTRY_RX = /<script type="module" src="([^"]*?)assets\/js\/entries\/([\w-]+)\.js"[^>]*><\/script>/g;
const BLOCK_RX = /<!--mp-->[\s\S]*?<!--\/mp-->/;

function* htmlFiles(dir) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) yield* htmlFiles(p);
    else if (e.name.endsWith('.html')) yield p;
  }
}

export function writeModulePreloads() {
  const t0 = Date.now();
  const linksFor = new Map();         // prefix + entry name → the link tags
  let pages = 0, changed = 0;
  for (const file of htmlFiles(DIST)) {
    pages++;
    const html = fs.readFileSync(file, 'utf8');
    const entries = [...html.matchAll(ENTRY_RX)];
    let links = '';
    const seen = new Set();
    for (const [, prefix, name] of entries) {
      const key = prefix + '\0' + name;
      if (!linksFor.has(key)) {
        const deps = [...depsOf(path.join(JS, 'entries', name + '.js'))];
        linksFor.set(key, deps.map((d) => prefix + 'assets/js/' + path.relative(JS, d).split(path.sep).join('/')));
      }
      for (const href of linksFor.get(key)) {
        if (seen.has(href)) continue;
        seen.add(href);
        links += `<link rel="modulepreload" href="${href}">`;
      }
    }
    const block = links ? `<!--mp-->${links}<!--/mp-->` : '';
    let next;
    if (BLOCK_RX.test(html)) next = html.replace(BLOCK_RX, block);
    else if (block && html.includes('</head>')) next = html.replace('</head>', block + '</head>');
    else continue;
    if (next !== html) { fs.writeFileSync(file, next); changed++; }
  }
  console.log(`[modulepreload] ${changed} of ${pages} pages updated, ${linksFor.size} entries, ${Date.now() - t0} ms`);
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) writeModulePreloads();

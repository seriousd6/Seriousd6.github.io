/* stamp-data-versions.mjs: sets dist/sw.js's data cache versions from the content itself.
 *
 * Runs last in `npm run build`, after build-assets.mjs has written dist/sw.js and
 * build-offline-pages.mjs has written dist/assets/offline-pages.json.
 *
 * Each data bucket in sw.js (bsw-data-{seg}-{ver}) used to have a version typed by hand in
 * DATA_VERSIONS; a forgotten bump left readers one visit behind, and two sessions bumping at
 * once clashed. Now:
 *   • data/<dir>/ and data/<file>.json: the version comes from git's own hash of that folder
 *     or file at HEAD (instant, no file reading), mixed with any uncommitted change under it
 *     so a local test build is right too. A folder and a root file with the same stem
 *     (data/red-letter/ and data/red-letter.json) share one bucket and one version.
 *   • misc (pages saved by Settings → Offline, and every .json outside data/) and anything
 *     else unlisted keep DATA_DEFAULT_V as typed: the misc bucket holds readers' saved pages,
 *     and its files are refreshed in the background on every use anyway.
 *   • tools/data-versions-baseline.json holds, for each dataset on 2026-12-21, the version
 *     readers already had (DATA_DEFAULT_V for the unlisted ones) and git's hash then. While a
 *     dataset is unchanged it keeps that version, so the switch caused no mass refetch. The
 *     file is never edited: a dataset that changes simply moves to a stamped version.
 *   sw.js keeps a changed dataset's old bucket as an offline fallback, so a new version
 *   never empties a reader's offline downloads (tools/test-sw-data-cache.mjs checks it).
 * Without git (a build from a plain copy) the hand values in sw.js are left as they are.
 */
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIST = path.join(ROOT, 'dist');
const SW = path.join(DIST, 'sw.js');
const sha = (s) => createHash('sha256').update(s).digest('hex');

function git(args) {
  return execFileSync('git', args, { cwd: ROOT, encoding: 'utf8', maxBuffer: 256 * 1024 * 1024 });
}

// Bucket name for a path under data/, as sw.js _dataSeg computes it.
function segOf(rel) {                       // rel: "bible/KJV/Gen.json" or "red-letter.json"
  const i = rel.indexOf('/');
  return i === -1 ? rel.replace(/\.json$/, '') : rel.slice(0, i);
}

function dataKeys() {
  const parts = {};                         // seg -> list of strings that identify its content
  const add = (seg, s) => (parts[seg] ||= []).push(s);
  // Committed state: one line per top-level entry, "<mode> <type> <oid>\t<path>".
  for (const line of git(['ls-tree', 'HEAD', 'data/']).split('\n')) {
    const m = /^\d+ (tree|blob) ([0-9a-f]+)\tdata\/(.+)$/.exec(line);
    if (!m) continue;
    const [, type, oid, name] = m;
    if (type === 'blob' && !name.endsWith('.json')) continue;   // SOURCES.md etc.: not a bucket
    add(segOf(name), name + ' ' + oid);
  }
  // Uncommitted changes (local builds only; CI and the box build from a clean commit).
  const dirty = git(['status', '--porcelain', '-uall', '-z', '--', 'data']).split('\0').filter(Boolean);
  for (const entry of dirty) {
    const rel = entry.slice(3).replace(/^data\//, '');
    if (!rel || rel === entry.slice(3)) continue;               // rename sources etc.
    const file = path.join(ROOT, 'data', rel);
    const body = fs.existsSync(file) && fs.statSync(file).isFile() ? sha(fs.readFileSync(file)) : 'gone';
    add(segOf(rel), 'dirty ' + rel + ' ' + body);
  }
  const keys = {};
  for (const [seg, list] of Object.entries(parts)) keys[seg] = sha(list.sort().join('\n'));
  return keys;
}

let keys;
try { keys = dataKeys(); }
catch (e) {
  console.warn('[stamp-data-versions] git not usable here (' + String(e.message).split('\n')[0] + '); data versions left as typed in sw.js');
  process.exit(0);
}

const baseline = JSON.parse(fs.readFileSync(path.join(ROOT, 'tools', 'data-versions-baseline.json'), 'utf8')).datasets;
const versions = {};
let kept = 0;
for (const seg of Object.keys(keys).sort()) {
  const b = baseline[seg];
  if (b && b.key === keys[seg]) { versions[seg] = b.v; kept++; }
  else versions[seg] = 'v' + keys[seg].slice(0, 10);
}

let sw = fs.readFileSync(SW, 'utf8');
const block = /var DATA_VERSIONS = \{[\s\S]*?\n\};\n/;
if (!block.test(sw)) throw new Error('[stamp-data-versions] DATA_VERSIONS block not found in dist/sw.js');
const body = Object.entries(versions).map(([k, v]) => `  ${JSON.stringify(k)}: '${v}'`).join(',\n');
sw = sw.replace(block, () => `var DATA_VERSIONS = {  // stamped by tools/stamp-data-versions.mjs\n${body}\n};\n`);
fs.writeFileSync(SW, sw);
console.log(`[stamp-data-versions] ${Object.keys(versions).length} data buckets stamped (${kept} unchanged since the baseline keep their old version)`);

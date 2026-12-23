/**
 * tools/build-strongs-split.mjs — Strong's dictionary in small pieces, for pages that need a few entries.
 *
 * data/strongs/greek.json (403 KB compressed) and hebrew.json (488 KB) were loaded whole by every page
 * that shows a word: the verse page, Passage Study, the reader's interlinear and word taps. Two cuts:
 *   dist/assets/strongs/book/<book>.json — every entry the book's interlinear uses (John: 1,018 words, 81 KB).
 *   dist/assets/strongs/part/<g|h><n>.json — entries by number, 25 to a file (G0-G24 is g0), for one-off lookups.
 *   dist/assets/strongs/extra/<g|h><n>.json — the same cut of greek-extra.json and hebrew-extra.json (the
 *     longer entries: 360 KB compressed each), read by core.js loadLexiconCodes for one word's panel.
 * Read by core.js loadStrongsBook / loadStrongsCodes; the whole files stay for the dictionary search and
 * as the fallback. Same entries, same fields as the whole files.
 *
 * Built, not kept in the repository (23 MB, and every change to the dictionary would rewrite hundreds of
 * them). Run by build-assets.mjs; build-offline-pages.mjs puts them in the "Original languages" download.
 * `node tools/build-strongs-split.mjs` runs it alone.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const S = path.join(ROOT, 'data', 'strongs');
const OUT = path.join(ROOT, 'dist', 'assets', 'strongs');
export const PART_SIZE = 25;   // keep in step with core.js _STRONGS_PART

const partName = (code) => code.charAt(0).toLowerCase() + Math.floor(parseInt(code.slice(1), 10) / PART_SIZE);

export function buildStrongsSplit() {
  const dict = {};
  for (const lang of ['greek', 'hebrew']) Object.assign(dict, JSON.parse(fs.readFileSync(path.join(S, lang + '.json'), 'utf8')));
  const want = new Map();   // relative path → JSON text
  const parts = {};
  for (const code of Object.keys(dict)) {
    const name = partName(code);
    (parts[name] = parts[name] || {})[code] = dict[code];
  }
  for (const [name, entries] of Object.entries(parts)) want.set('part/' + name + '.json', JSON.stringify(entries));
  const extra = {};
  for (const lang of ['greek', 'hebrew']) {
    const x = JSON.parse(fs.readFileSync(path.join(S, lang + '-extra.json'), 'utf8'));
    for (const code of Object.keys(x)) (extra[partName(code)] = extra[partName(code)] || {})[code] = x[code];
  }
  for (const [name, entries] of Object.entries(extra)) want.set('extra/' + name + '.json', JSON.stringify(entries));
  const idir = path.join(ROOT, 'data', 'interlinear');
  for (const f of fs.readdirSync(idir).filter((f) => f.endsWith('.json')).sort()) {
    const inter = JSON.parse(fs.readFileSync(path.join(idir, f), 'utf8'));
    const codes = new Set();
    for (const ch of Object.values(inter)) {
      if (!ch || typeof ch !== 'object') continue;
      for (const toks of Object.values(ch)) for (const t of toks || []) if (t && t.s && dict[t.s]) codes.add(t.s);
    }
    const out = {};
    for (const c of [...codes].sort()) out[c] = dict[c];
    want.set('book/' + f, JSON.stringify(out));
  }
  fs.rmSync(OUT, { recursive: true, force: true });
  for (const sub of ['part', 'book', 'extra']) fs.mkdirSync(path.join(OUT, sub), { recursive: true });
  for (const [rel, text] of want) fs.writeFileSync(path.join(OUT, rel), text);
  console.log(`[strongs-split] ${Object.keys(parts).length} parts, ${Object.keys(extra).length} extra parts, ${want.size - Object.keys(parts).length - Object.keys(extra).length} books`);
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) buildStrongsSplit();

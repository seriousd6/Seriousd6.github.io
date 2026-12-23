/**
 * tools/build-word-data.mjs — what the Word Dossier shows about one word, a few words to a file.
 *
 * The dossier's "Word Family", "Semantic Neighborhood" and "Who uses it" sections read one word's entry from
 * data/grammar/cognate-families-<lang>.json + cognate-index-<lang>.json (Greek 139 KB compressed, Hebrew
 * 200 KB), semantic-fields-<lang>.json (68 / 131 KB) and author-freq-<lang>.json (22 / 36 KB), loaded whole.
 * This writes dist/assets/ol/word/<g|h><n>.json, 25 codes to a file by number (as assets/strongs/part/):
 *   { "G26": { "fam": <its family from cognate-families>, "sem": [...], "freq": {...} }, ... }
 * with each part present only when the word has it. Read by ol-data.js _loadWordData(code), which fills the
 * same caches the whole files fill, and falls back to them.
 *
 * Built, not kept in the repository. Run by build-assets.mjs; build-offline-pages.mjs adds the files to
 * "Original languages". `node tools/build-word-data.mjs` runs it alone.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PART_SIZE } from './build-strongs-split.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const G = path.join(ROOT, 'data', 'grammar');
const OUT = path.join(ROOT, 'dist', 'assets', 'ol', 'word');
const read = (f, empty) => { try { return JSON.parse(fs.readFileSync(path.join(G, f), 'utf8')); } catch { return empty; } };

export function buildWordData() {
  fs.rmSync(OUT, { recursive: true, force: true });
  fs.mkdirSync(OUT, { recursive: true });
  const parts = {};
  const put = (code, field, value) => {
    const name = code.charAt(0).toLowerCase() + Math.floor(parseInt(code.slice(1), 10) / PART_SIZE);
    const part = parts[name] || (parts[name] = {});
    (part[code] || (part[code] = {}))[field] = value;
  };
  for (const lang of ['greek', 'hebrew']) {
    const fams = read(`cognate-families-${lang}.json`, []), index = read(`cognate-index-${lang}.json`, {});
    const byRoot = new Map(fams.map((f) => [f.root, f]));
    for (const [code, root] of Object.entries(index)) if (byRoot.has(root)) put(code, 'fam', byRoot.get(root));
    for (const [code, near] of Object.entries(read(`semantic-fields-${lang}.json`, {}))) put(code, 'sem', near);
    for (const [code, freq] of Object.entries(read(`author-freq-${lang}.json`, {}))) put(code, 'freq', freq);
  }
  for (const [name, part] of Object.entries(parts)) fs.writeFileSync(path.join(OUT, name + '.json'), JSON.stringify(part));
  console.log(`[word-data] ${Object.keys(parts).length} files`);
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) buildWordData();
